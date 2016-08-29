# -*- coding: utf-8-*-

import os
import datetime as dt
from datetime import datetime
import weakref

import qshot
from qshot import Path
from qshot.qt import QtCore, QtGui, Qt
import qshot._shameful_hacks as shame
import qshot.config as CONFIG
import qshot.config_tasks as config_tasks
import qshot.entities.note as _note
import qshot.entities.note.note_widgets as note_widgets
import qshot.entities.note.note_scratch as note_scratch
import qshot.entities.note.page.note_cell as note_cell
import qshot.gui.widgets as entity_widgets
import qshot.icons2 as qicons
import qshot.lib.debug
import qshot.qt.qthelpers as qth
import qshot.qt.widgets.dialogs as qt_dialogs
import qshot.entities.note.notepanel_vis as vis
import qshot.entities.note.note_sidepanel__refactor as note_sidepanel__refactor
import qshot.entities.note._base_classes as _base_classes

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)


def _hideEvent_(class_, slef, event):
	# Silly debug hack
	if class_ is None:
		class_ = slef.__class__
	event.ignore()


class NoteEditArea(_base_classes._NoteEditArea_base):
	_log = register_logger(_LOGNAME+'.NoteEditArea')
	_log.debug2 = _log.debug if _note.LOTSALOG else lambda x: x

	def __init__(self, parent, daddy, config_page, MEGA, widgets, DEMO=False):
		super(NoteEditArea, self).__init__(parent)
		self._log.debug('')
		self.setObjectName('NoteEditArea')
		# stupid: widgets = grid and show_closed_notes_checkbox
		#if widgets:
		#	raise DeprecationWarning('widgets')

		self.APP = MEGA
		self.config_page = config_page
		self.DADDY = daddy
		self.DEMO = DEMO
		self.widgets = widgets
		self.DICT = self.__dict__
		del(MEGA, config_page, parent, daddy, DEMO, widgets)

		self.popups = {'step': None,
		               'subject_length_warning': None}

		import qshot.application
		import qshot.entities.note.note_sidepanel as note_sidepanel
		self.is_note_page = not isinstance(self.DADDY, note_sidepanel.NoteWidget)
		isinstance(self.APP, qshot.application.QshotApp)

		self.creating_something = None
		self.editing_something = None
		self.reply_boxes = []
		self._note_values = {}
		self._last_shown_note_values = None
		self.DICT = self.__dict__
		self.JUST_SHUT_THE_FUCK_UP = False
		self.linked_entity = None
		self.build()
		self._emailer = Emailer(self)
		self._connectSignals()

	def _connectSignals(self):
		gui = self.gui
		gui.button_save_edited_note.clicked.connect(
		    lambda *x: self.save_note(set_focus_to_grid=True))
		gui.button_save_new_note.clicked.connect(  lambda *x: self.save_note(creating_new=True))
		gui.button_cancel_edit_note.clicked.connect(lambda *x: self.cancelWriting())
		gui.button_cancel.clicked.connect(lambda *x: self.cancelWriting())
		gui.button_reply_save.clicked[bool].connect(self.saveReply)
##		gui.button_reply_add.clicked[bool].connect(self.add_reply)
		gui.button_reply_cancel.clicked[bool].connect(self.cancel_add_reply)
		gui.button_close_note.clicked[bool].connect(self.DADDY.closeNote)
		gui.button_reopen_note.clicked[bool].connect(self.DADDY.openNote)
		gui.button_screenGrab.clicked[bool].connect(self.screenGrab)

	def build(self):
		import qshot.entities.note.ui.note4_ui as ui # avoid circular
		self.gui = gui = ui.Ui_Form()
		gui.setupUi(self)
		self.setContentsMargins(0,0,0,0)

		self.picture_boxes = []
		gui.noteAttachmentsWidget_placeholder.hide()
		gui._replyBoxes_placeholder.hide()

		for i in range(5):
			self._addAttachmentButton(i+1)

		# Set up button menus (status, type, step, to)
		ty, prj = self.config_page['page_type'], self.config_page['projectname']
		self.gui.menu_status = note_widgets.ButtonMenu(self, 'status', gui.button_status, ty, prj)
		self.gui.menu_type   = note_widgets.ButtonMenu(self, 'type',   gui.button_type, ty, prj)
		self.gui.menu_step   = note_widgets.ButtonMenu(self, 'step',   gui.button_step, ty, prj)
		#self.gui.menu_to     = note_widgets.ButtonMenu(self, 'to',     gui.button_to, ty, prj)

		gui.button_status.setMenu(self.gui.menu_status)
		gui.button_type.setMenu(self.gui.menu_type)
		gui.button_step.setMenu(self.gui.menu_step)
		#gui.button_to.setMenu(self.gui.menu_to)
		gui.button_to.setIcon(qicons.qshot.User.getQIcon())
		gui.button_screenGrab.setIcon(qicons.film.camera_negative.getQIcon())

		self._addCopyPasteButton()

		def resizeThumbnailBanana():
			for box in self.picture_boxes:
				box.resizeThumbnail()
		gui._row4_noteTextWidgets.requestResize.connect(
		    lambda: resizeThumbnailBanana())
		gui._row4_noteTextWidgets.receivedDrop.connect(self._on_received_drop)
		gui._row4_noteTextWidgets.hideEvent = \
		    lambda e: _hideEvent_(None, gui._row4_noteTextWidgets, e)

		# Call self._onEditingStuff when editing existing note
		for textEdit in [gui.f_subject_edit, gui.f_content_edit]:
			textEdit.CREATING_NOTE_HACK = False
			#textEdit.textChanged.connect(lambda *x: self._set_dirty())
			textEdit.textChanged.connect(lambda: self._onEditingStuff('note'))
			textEdit.enterKeyPressed.connect(lambda: self.save_note(creating_new=False))
		gui.add_reply_textedit.textChanged.connect(lambda: self._onEditingStuff('reply'))
		gui.add_reply_textedit.enterKeyPressed.connect(lambda: self.saveReply())
		gui.add_reply_textedit.setPlaceholderText('Add Reply')

		for typ in ('info','sticky','todo'):
			icon = QtGui.QIcon()
			icon.addPixmap(QtGui.QPixmap(os.path.dirname(__file__)+'/ui/%s.png'%typ))
			getattr(gui, 'button_type_'+typ).setIcon(icon)

		# not implemented: self._setup_user_menu()
		gui.combo_state.currentIndexChanged.connect(
			lambda x: self.set_create_note_mode(state = qth.getComboValue(gui.combo_state),
				                                caller = 'gui.combo_state.currentIndexChanged'))

		gui.button_reload = self.APP.build_reload_button()
		gui._scrollAreaWidgetContents3.layout().insertWidget(0, gui.button_reload)

		gui.button_wing = self.APP.build_wing_button()
		gui._scrollAreaWidgetContents3.layout().insertWidget(1, gui.button_wing)

		fuckyouButt = QtGui.QPushButton('x')
		fuckyouButt.setFixedSize(16,16)
		gui._scrollAreaWidgetContents3.layout().insertWidget(2, fuckyouButt)
		def fuckyou():
			self.DADDY.headerWidget.hide()
			self.parent().parent().parent().tocWidget.hide()
			fuckyouButt.hide()
		fuckyouButt.clicked.connect(fuckyou)


		# make dicts of all widgets in gui
		self.widgets = {}
		not_widgets = {}
		for name,widget in gui.__dict__.items():
			if type(widget) not in (note_widgets._NoteWidget, QtGui.QWidget, QtGui.QFrame)\
			   and not name.startswith('xx_')\
			   and not isinstance(widget, (QtGui.QScrollArea,
			                               QtGui.QHBoxLayout, QtGui.QVBoxLayout,
			                               note_widgets._NoteScrollArea,
			                               note_widgets.DroppableFrame,
			                               )):
				self.widgets[name] = widget
			else:
				not_widgets[name] = widget

		# set colors
		gui._row4_noteTextWidgets.setStyleSheet(_note.INPUT_WIDGETS_STYLE)
		gui._frame_add_reply.setStyleSheet(_note.INPUT_WIDGETS_STYLE)



	def __copypaste(): pass

	def _addCopyPasteButton(self):
		self._log.debug2('')
		class CopyPasteMenu(QtGui.QMenu):
			copy_note = QtCore.pyqtSignal()
			paste_note = QtCore.pyqtSignal()
			def __init__(self, parent):
				super(CopyPasteMenu, self).__init__(parent)
				qth.makeAction(self, 'Copy Note', self.copy_note)
				qth.makeAction(self, 'Paste as New Note', self.paste_note)

		menu = CopyPasteMenu(self)
		menu.copy_note.connect(self.copy_note)
		menu.paste_note.connect(self.paste_note)
		self.gui.button_toolsMenu.setMenu(menu)
		self.gui.button_toolsMenu.setFlat(True)
		self.gui.button_toolsMenu.setIcon(qicons.actions.hammer_wrench.getQIcon())


	def copy_note(self):
		self._log.info('')
		import socket
		alvaro = socket.gethostname().lower() in ('sm05', 'stasjon70')

		def do_it():
			if not self._note_values:
				QtGui.QMessageBox.information(self, 'Nope', 'No note selected',
								              QtGui.QMessageBox.Ok)
				return
			self._copied_note = {
				'subject': self.gui.f_subject_edit.text(),
				'content': self.gui.f_content_edit.toPlainText(),
				'type':   'todo',
				'author': qshot.LoggedInUser.name.capitalize(),
				'step':   self.gui.combo_step.get_value(),
				'attachments': self._note_values['attachment']}

			if self.gui.button_type_sticky.isChecked():
				self._copied_note['type'] = 'sticky'
			elif self.gui.button_type_info.isChecked():
				self._copied_note['type'] = 'comment'

			try:
				clipboard = QtGui.QApplication.clipboard()
				text = u'{subject}\n{content}'.format(**self._copied_note)
				clipboard.setText(text)
			except:
				if alvaro:
					QtGui.QMessageBox.information(self, 'Goddamn',
										          'Tell Jo that the clipboard error ocurred',
										          QtGui.QMessageBox.Ok)

			from qshot import Path
			copied_note = self._copied_note.copy()
			if copied_note['step'] and not isinstance(copied_note['step'], basestring):
				# FIXED THAT GODDAMN COPY/PASTE BUG (i hope)
				copied_note['step'] = copied_note['step'].code
			pastefile = Path.gettempdir().mkfile('qshot_note_paste')\
				.write(copied_note, pickle=True)

			check_paste = pastefile.read(pickle=True)
			if check_paste != copied_note:
				qshot.DEBUG['copy_note'] = copied_note
				print Exception('saved paste doesnt match copied note')
		try:
			do_it()
		except Exception as err:
			if alvaro:
				qshot.lib.debug.show_stacktrace(self, err)

	def paste_note(self):
		self._log.info('')
		import qshot.sql.model as m # lazy import

		def do_it():
			from qshot import Path, DEBUG
			debughack = []

			paste = Path.gettempdir() / 'qshot_note_paste'
			debughack.append(0)
			if not paste.exists():
				QtGui.QMessageBox.warning(self, 'Paste what?',
								          'Could not find any paste data',
								          QtGui.QMessageBox.Ok)
				return
			data = paste.read(pickle=True)
			debughack.append(1); DEBUG['paste_note']= locals()

			import qshot.api.note as api_note
			attachments = data.pop('attachments')
			debughack.append(2); DEBUG['paste_note']=locals()

			data[self.linked_entity['entity_type'].lower()+'s'] = [self.linked_entity]
			debughack.append(3); DEBUG['paste_note']=locals()

			note = api_note.create(**data)
			debughack.append(4); DEBUG['paste_note']=locals()

			m.Note.commit()
			debughack.append(5); DEBUG['paste_note']=locals()

			step = ''
			if hasattr(self, '_copied_note'):
				step = self._copied_note['step']
			self._reload_grid_after_save(True, note, step)
			debughack.append(6); DEBUG['paste_note']=locals()

			if attachments:
				for att in attachments:
					path = att[-1]['thumbnail_source']
					self._on_received_drop(path)
					debughack.append(7); DEBUG['paste_note']=locals()

			self.set_create_note_mode(False, 'paste_note', hide_reply_boxes=True)
			debughack.append(8); DEBUG['paste_note']=locals()

		try:
			do_it()
		except Exception as err:
			qshot.lib.debug.show_stacktrace(self, err)

	def __gui():pass

	def set_create_note_mode(self, state, caller='', hide_reply_boxes=False):
		"""Renamed from scratch.set_create_note_mode"""
		if isinstance(caller, bool):
			raise TypeError('caller')
		self._log.debug("state='%s', caller='%s'" % (state, caller))
		reload(vis)
		if not state:
			if self._note_values:
				state = 'read_note'
			elif self.linked_entity:
				state = 'no_notes'
			else:
				state = 'no_entity'
		vis.set_create_note_mode(self, state, hide_reply_boxes)


	def _onEditingStuff(self, note_or_reply):
		"""	This is *usually* called when user edits an existing note, but it may
		also be called when user selects another note while previous note has
		unsaved changes - or when user has been editing note, but value is reset
		to default. Needs some cleaning"""
		self._log.debug('')
		assert self.isCreating() is False
##		if note:
##			isEditing = not _equal(subject, note['subject'])\
##						 or not _equal(content, note['content'])
##		elif subject or content:
##			isEditing = True
##		else:
##			isEditing = False
		if note_or_reply.lower()=='note':
			if self.isEditing():
				self.set_create_note_mode('edit_note', 'NoteEditArea._onEditingStuff 1')
			else:
				self.set_create_note_mode('read_note', 'NoteEditArea._onEditingStuff 2')
		else:# self.gui.add_reply_textedit.hasFocus():
			self.set_create_note_mode('add_reply', 'NoteEditArea._onEditingStuff 3')



	def fillStepCombo(self, entity):
		"""
		Populate the StepCombo with the steps for current entity (for example
		Model, Texture, Rig etc for assets; Anim, Light, Comp etc for shots.
		Entity steps are project dependent, so the combo will show different steps
		for a shot from a 3d movie amd a stop motion movie."""
		self._log.debug2('')
		if self.config_page['page_type'] == 'Ticket':
			return

		projectname = entity['projectname']
		entity_type = entity['entity_type']
		if entity_type=='Cut':
			entity_type = 'Shot'
		if entity_type=='Task':
			entity_type = entity['link_type']

		steps3 = config_tasks.get_steps3(entity_type, projectname)

		current_combo_value = self.gui.combo_step.get_value()
		self.gui.combo_step.add_items(steps3, 'name', True)

		if current_combo_value \
		   and current_combo_value['code'] in [st.code for st in steps3]:
			self.gui.combo_step.set_value(current_combo_value['code'])

		CONFIG._set_tooltip(self.gui.combo_step, '223238')


	#not implemented
	##def _setup_user_menu(self):
	##	self._log.debug2('')
	##	users = user_find.CachedQueries()
	##	self.gui.combo_to.add_items(users.active, 'shortname', True)
	##	self.gui.combo_to.view().setMinimumHeight(100)


	def _addAttachmentButton(self, index):
		self._log.debug2('')
		butt = note_widgets.ThumbnailButton(self)
		self.gui.noteAttachmentsWidget.layout().addWidget(butt)
		self.picture_boxes.append(butt)
		butt.signal_delete_attachment.connect(self.delete_attachment)
		butt.signal_revert_annotations.connect(self.revert_annotations)
		butt.signal_save_annotated_image.connect(self.save_annotated_image)
		butt.hide()
		butt.setToolTip('pictureBox_%i'%index)
		butt.setObjectName('pictureBox_%i'%index)


	def __gui_state(): pass

	def set_mode(self, what, state):
		"""Renamed from NOTEEDIT_set_mode"""
		self

	def isCreating(self):
		self._log.debug('')
		if self.DADDY.newNoteBox.f_subject.text() != ''\
		   or self.DADDY.newNoteBox.f_content.toPlainText() != '':
			self.gui.xx_label_dirty.setText('dirty')
			return True
		else:
			self.gui.xx_label_dirty.setText('')
			return False

	def isEditing(self):
		self._log.debug('')
		gui, note = self.gui, self._note_values
		if note and (not _equal(gui.f_subject_edit.text(), note['subject'])  \
		             or not _equal(gui.f_content_edit.toPlainText(), note['content'])):
			gui.xx_label_dirty.setText('dirty')
			return True
		else:
			gui.xx_label_dirty.setText('')
			return False


	def check_for_unsaved_changes(self, **kwargs):
		"""Renamed from NOTEEDIT_check_for_unsaved_changes"""
		self._log.debug('')
		if self.JUST_SHUT_THE_FUCK_UP:
			return
		self.isCreating()
		self.isEditing()
		if self.isCreating() or self.isEditing():
			reply = QtGui.QMessageBox.question(self,
						                       'Unsaved changes',
						                       'Do you want to save your current note?',
						                       QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
						                       QtGui.QMessageBox.Yes)
			if reply==QtGui.QMessageBox.Yes:
				self.JUST_SHUT_THE_FUCK_UP = True
				def resetShutUp():
					self.JUST_SHUT_THE_FUCK_UP = False
				QtCore.QTimer.singleShot(2000, resetShutUp)

				self.save_note(set_focus_to_grid=False, **kwargs) # creating_new?

				# saving after something else is selected just turns into an endless mess
				# so just clear selection and force user to reselect whatever note he just selected
				########
				####self.clearNoteWidget()
				####
				##
				#
				self.clearNoteEdit()
				self.JUST_SHUT_THE_FUCK_UP = False
				return True
			else:
				self.DADDY.newNoteBox.cancelEdit('editBox.check_for_unsaved_changes')


	def cancelWriting(self):
		self._log.info('')
		is_creating = self.isCreating()
		self.load_note_in_form(self._note_values, 'cancelWriting')
		if is_creating:
			self.DADDY.GRID.select_default_row()



##	def cancel_create_note(self):
##		self._log.info('')
##		self.load_note_in_form(self._note_values,'cancel_create_note')
##		self.DADDY.GRID.select_default_row()

# Apr 4, 2016
##		qth.setValue(self.gui.f_subject_edit, '', True)
##		qth.setValue(self.gui.f_content_edit, '', True)
##		if self._last_shown_note_values:
##			# TODO: Also select grid bang
##			self.load_note_in_form(self._last_shown_note_values)
##		else:
##			self.hi de()
##		self.set_create_note_mode(False)
##		if _note.SET_FOCUS_NOTE_GRID:
##			self.DADDY.set_focus_to_grid()
##		self.DADDY.newNoteBox.cancelEdit('cancel_create_note')

	def _setStepFromSubject(self, text):
		self._log.info('')
		stepCombo = self.gui.combo_step
		firstword, step = note_scratch.get_step_from_text(text, stepCombo.data)

		if step and stepCombo.currentText().lower() != step['code']:
			stepCombo.set_value(step['code'], blockSignals=True)
			originalPalette = stepCombo.palette()

# bug #993823: can't position stepCombo popup correctly
##			#self.pipup = note_widgets.show_popup_message2(
##			   self, 'step', 'Auto-set step', timeout=750, move_to2=stepCombo)
			self.gui._label_step.setStyleSheet('color:yellow')
			stepCombo.setStyleSheet('color:yellow')
			QtCore.QTimer.singleShot(1000, lambda: self.gui._label_step.setStyleSheet(''))
			QtCore.QTimer.singleShot(1000, lambda: stepCombo.setStyleSheet(''))


	def __load(): pass

	def load_note_in_form(self, note, caller=''):
		"""Renamed from NOTEEDIT_load_note_in_form"""
		self._log.info('')
		self.gui._row7_sendMail.hide()
# Dec 2, 2015
##		self.gui._row4_noteTextWidgets.setStyleSheet('border: solid 1px red; background-color:yellow')
##		self.gui.noteAttachmentsWidget.setStyleSheet('border: solid 1px blue; background-color:pink')
#		always clear before loading next note, so we can save any changes in time
##		scratch.NOTEEDIT_clear(self)
##		self.hi de()

		if not note:
			# todo: Should we check if any notes exist in grid and select one of them
			# or should we assume that handles upstream
			self.clearNoteEdit()
			return

		if _note.ENABLE_DISABLE_FORM:
			if _note.DISABLE_INACTIVE_PROJECTS \
			   and 'project' in note \
			   and note['project']['status'].lower() not in ('active', 'test'):
				self._log.debug('   Project is inactive; disable form')
				#self.setDisabled(True)
			elif not note or note['closed']:
				self._log.debug('   Note is closed; disable form')
				#self.setDisabled(True)
			else:
				if not self.isEnabled():
					self._log.debug('   Note is open; enable form')
				#self.setEnabled(True)

		if note.get('reply_count') and 'replies' not in note:
			reply_count = note['reply_count']
			note = self.APP.notes.find_one(note['id'], joinedload=['replies'])
			note = note.extract()
			note['reply_count'] = reply_count

		self._note_values = note
		self._last_shown_note_values = note
# Dec 2, 2015
##		self.check_for_unsaved_changes()

		if self.creating_something=='note':
			# put warning here
			self.set_create_note_mode('create_note', 'load_note_in_form 1')
		else:
			self.gui.f_note_id.setText(str(note['id'])) # QtGui.QApplication.processEvents()
		self.set_create_note_mode('read_note', caller='NoteEditArea.load_note_in_form 1') # uh

		# set imput widgets text
		for k, v in note.items():
			if k=='created_at' and isinstance(v, dt.datetime):
				v = v.strftime('%a, %b %d')

			field = getattr(self.gui, 'f_'+k, None)
			if k =='subject':
				field = self.gui.f_subject_edit
			if k =='content':
				field = self.gui.f_content_edit
			if field:
				qth.setValue(field, v, blockSignals=True)
		# set ste[p/type button icons
		icon_type, icon_status, icon_step = None, None, None
		if note:
			icon_type = note_cell._ICONS['type'].get(note['type'])
			icon_status = note_cell._ICONS['status'].get(note['status'])
			if note['step']:
				icon_step = qicons.qshot.get(note['step'])
				if not icon_step:
					icon_step = qicons.shotgun.get(note['step'])
		else:
			icon_type, icon_status, icon_step = None, None, None

		if icon_type:
			self.gui.button_type.setIcon(icon_type.getQIcon())
		else:
			self.gui.button_type.setIcon(QtGui.QIcon())

		if _note.SET_NOTE_STATUS:
			if icon_status:
				self.gui.button_status.setIcon(icon_status.getQIcon())
			else:
				self.gui.button_status.setIcon(QtGui.QIcon())

			# only todo notes have status for now
			self.gui.button_status.setVisible(note['type'] == 'todo')
# Dec 2, 2015
##		if icon_step:
##			self.gui.button _step.setIcon(icon_step.getQIcon())
##		else:
##			self.gui.button _step.setIcon(QtGui.QIcon())
		self._refresh_step_menu(note)

##		#if note.get('replies'):
		self.load_replies(note.get('replies',[]))
##		else:
##			for box in self.reply_boxes:
##				box.hide()

		self.gui.f_subject_edit.CREATING_NOTE_HACK = False

		self._load_images(note)

		self.setUpdatesEnabled(True)


	def load_replies(self, replies):
		"""Renamed from NOTEEDIT_load_replies"""
##		if not replies:
##			self._log.debug('no replies;cancel load_replies()')
##			#self.set_mode('replies', False)
##			return
		self._log.info('')
##		self.set_mode('replies', True)

		# -------------------------------------------------------------
		def _add_replybox(self):
			self._log.debug('')
			replybox = note_sidepanel__refactor.ReplyWidget(self)

		# Add reply boxes as needed, depending on the number of replies to
		# currently loaded note. From this point on, those boxes will be reused,
		# and we'll ionly add more boxes when we get a not ethat has ane ven larger
		# number of replies.
		if len(replies)>len(self.reply_boxes):
			for i in range(len(replies)-len(self.reply_boxes)):
				#_add_replybox(self)
				box = note_sidepanel__refactor.ReplyWidget(self)
				box.gui.f_content.setStyleSheet(_note.INPUT_WIDGETS_STYLE)
				lay = self.gui._row8_replyBoxes.layout()
				lay.addWidget(box)
				self.reply_boxes.append(box)

		# first hide and clear reply boxes
		for box in self.reply_boxes:
			box.hide()
			box.gui.f_content.setPlainText('')

		# then show those that we need and fill
		for i, reply in enumerate(replies):
			self.reply_boxes[i].show()
			gui = self.reply_boxes[i].gui
			gui.f_author.setText(reply['author']+'   ')
			gui.f_created_at.setText(reply['created_at'].strftime('%b %d'))
			gui.f_note_id.setText(str(reply['note_id']))
			gui.f_id.setText(str(reply['id']))
			gui.f_content.setPlainText(reply['content'])


	def clearNoteEdit(self, totally=True):
		self._log.debug('')
##		if not self.JUST_SHUT_THE_FUCK_UP:
##			self.check_for_unsaved_changes()
		self._note_values = {}
		if totally:
			self._last_shown_note_values = {}
		else:
			raise Exception('totally')
		for k, v in self.gui.__dict__.items():
			if k.startswith('f_'):
				qth.setValue(v, None)

		if self.linked_entity:
			qth.setValue(self.gui.f_task_id, self.linked_entity['id'])
			self.set_create_note_mode('no_notes', 'NoteEditArea.clearNoteEdit 1')
		else:
			qth.setValue(self.gui.f_task_id, '')
			self.set_create_note_mode('no_entity', 'NoteEditArea.clearNoteEdit 1')


	def _refresh_step_menu(self, note):
		##	entity_ = note['step']
		if not note:
			# User probably cancelled writing new note
			return
		if 'project' in note:
			projectname = note['project']['code']
		else:
			projectname = note['projectname']

		steps = config_tasks.get_steps3(note['linked_entity_type'],
				                        projectname)
		current_step = [st for st in steps if st.code == note['step']]
		if current_step:
			current_step = current_step[0]

		menu = entity_widgets.EntityMenu(self.gui.button_step)
		menu.add_items(steps, 'name', True, current_step)
		self.gui.button_step.setMenu(menu)
		note_scratch._set_step_button_icon(self, steps, current_step)

		menu.signal_entitymenu_changed.connect(lambda step: note_scratch.set_step(self, note, step))
		menu.signal_entitymenu_changed.connect(lambda step: note_scratch._set_step_button_icon(self, steps, step))


	def __create(): pass

	def add_note(self):
		self._log.debug('')
		self.set_create_note_mode('create_note', 'NoteEditArea.add_note')


	def add_reply(self):
		"""Renamed from scratch.add_reply"""
		self._log.debug('')
		self.set_mode('add_reply', True)
		self.gui.add_reply_textedit.setFocus(True)
		scroll = self.gui._scrollArea.verticalScrollBar()
		scroll.setSliderPosition(scroll.maximum())

	def __save(): pass

	def save_note(self,
		          creating_new='WHAT THE FUCK',
		          type = qshot.NULL,
		          status = qshot.NULL,
		          step = qshot.NULL,
	              set_focus_to_grid = None,
	              set_focus_to_new_note = True):
		self._log.info('')
		import qshot.sql.model as m # lazy import
		DEBUG = []
		DEBUG_LOCALS = locals()

		gui = self.gui
		# Get available steps for current note. This changes depending on what linked entity is.Shoyuld move this to app
		steps = gui.combo_step.data
		def strip_step_from_subject(subject):
			# 2.6 autostep - doing this here is absurd
			firstword, step = note_scratch.get_step_from_text(subject, steps)
			if step:
				if subject.lower().startswith(firstword+':'):
					subject = subject[len(firstword)+1:].strip()
			return subject

		if creating_new in (True, False):
			# we shouldnt actually need the creating_new argument, so this is just for double checking
			if creating_new != self.isCreating():
				raise Exception('creating_new')
		else:
			creating_new = self.isCreating()

		if not creating_new:
			# Update existing note
			DEBUG.append(1)
			# MOVE THIS!
			# get the Note record
			note = self.APP.notes.find_one(self._note_values.get('id'))
			DEBUG.append(2)

			# this method may be called when user changes the type, status or
			# step menus, or when editing the subject and/or content
			if type is not qshot.NULL:
				note.type = type
			elif status is not qshot.NULL:
				note.status = status
			elif step is not qshot.NULL:
				note.step = step
			else:
				DEBUG.append(3)
				note.subject = self.gui.f_subject_edit.text()
				note.content = self.gui.f_content_edit.toPlainText()
			DEBUG.append(4)

		else:
			subject = self.DADDY.newNoteBox.f_subject.text()
			subject = strip_step_from_subject(subject)
			content = self.DADDY.newNoteBox.f_content.toPlainText()


			if not subject and not content:
				QtGui.QMessageBox.warning(self, "Nothing to save",
								          "Please enter some text", QtGui.QMessageBox.Ok)
				DEBUG.append(6)
				return
			DEBUG.append(5)


			ARGS = {'subject': subject,
					'content': content,
					'author': qshot.LoggedInUser.name.capitalize(),
			        # Dec 2, 2015
			        ##	'linked_entity': self.linked_entity['id'],
			        'auto_create_tasks': True,
			        'commit': False}
			DEBUG.append(7)

			# Get status, type, step from gui combo/radioButtons
			# These widgets are only visible when creating new notes
			if gui.button_type_sticky.isChecked():
				ARGS['type'] = 'sticky'
			elif gui.button_type_info.isChecked():
				ARGS['type'] = 'comment'
			else:
				ARGS['type'] = 'todo'
			DEBUG.append(8)
# Dec 2, 2015
## Set ARGS['assets/shots/tasks']
## 3.0 DIFF, DONT KNOW WHAT IT WAS FOR
##			if self.linked_entity['entity_type']:
##				ARGS['shots'] = [self.linked_entity['shot']]
##			else:

			ARGS[self.linked_entity['entity_type'].lower()+'s'] = [self.linked_entity]
			DEBUG.append(9)

# Dec 2, 2015
##			if self.linked_entity['entity_type'] == 'Asset':
##				ARGS['assets'] = [self.linked_entity]
##			elif self.linked_entity['entity_type'] == 'Shot':
##				ARGS['shots'] = [self.linked_entity]
##			elif self.linked_entity['entity_type'] == 'Task':
##				ARGS['tasks'] = [self.linked_entity]

			step = gui.combo_step.get_value()
			DEBUG.append(10)

			if step:
				ARGS['step'] = step['code']

			import qshot.api.note as api_note
			DEBUG.append(11)
			note = api_note.create(**ARGS)
			DEBUG.append(12)

			# hide reply box
##			gui._frame_add_reply.hi de()
##			DEBUG.append(13)

		if not self.DEMO:
			m.Note.commit()
			DEBUG.append(14)

		DEBUG.append(15)

# Dec 2, 2015
##		# Usually we always load the saved note, but if user is leaving...
##		if inject:
##			note_data = note.extract()
##			self.DADDY.GRID.inject2([
##			    (note.id, 'subject', note.subject),
##			    (note.id, 'content', note.content),
##			    (note.id, 'step', note.step),
##			    (note.id, 'created_at', note.created_at),
##			    (note.id, 'author', note.author)])
##			return
##
##		if not refresh:
##			return


		self.setUpdatesEnabled(False)
		self._reload_grid_after_save(creating_new, note, step)
		DEBUG.append(16)

		#self.signal
		self.set_create_note_mode(False, 'NoteEditArea.save_note', hide_reply_boxes=True)

##		if _note.SET_FOCUS_NOTE_GRID or set_focus_to_grid:
##			self.DADDY.set_focus_to_grid()
##		elif set_focus_to_new_note:
##			self.DADDY.newNoteBox.f_subject.setFocus()
		if creating_new:
			self.DADDY.newNoteBox.f_subject.setFocus()
		else:
			self.DADDY.set_focus_to_grid()


		self.setUpdatesEnabled(True)
		DEBUG.append(17)


	def _reload_grid_after_save(self, creating_new, note, step):
		"""
		Renamed from NOTEEDIT_reload_grid_after_save

		Add the note that was created to those displayed
		TODO: Should use standardized inject method"""
		self._log.info('')
		current_notes = self.DADDY.GRID.ENTITY_LIST2
		if creating_new:
			# add new note to grid
			if current_notes:
				current_notes.append(note.extract())
			else:
				current_notes = [note.extract()]
			self._note_values = current_notes[-1]
		else:
			for i, note_data in enumerate(current_notes):
				if note_data['id'] == note.id:
					current_notes[i] = note.extract()
					self._note_values = current_notes[i]
# Dec 2, 2015
##		if self.is_note_page or self.config_page['page_type']=='Note':
##		 reload notes in main grid
##		self.DADDY.GRID.reload()
##		self.signal_note_saved.emit([note.id], '_reload_grid_after_save')
##	else:
##			 reload notes sin Note Panel's grid
##			if self.config_page['page_type']=='Note':
##				self.signal_request_parentgrid_reload.emit(note.id)
##			else:
		self.DADDY.GRID.load_notes(current_notes, selectRows=[note.id])
##		if not self.JUST_SHUT_THE_FUCK_UP:
##			self.DADDY.GRID.select_rows_by_id([note.id])

		if creating_new and not note.step:
			self._highlightStepNotSet(note)


		if step not in (None, -1):
			# hide step warning if it happens to be showing
			if self.popups['step']\
			   and self.popups['step'].text()=='Warning: Pipeline step (task) not set':
				self.popups['step'].hide()
				self.popups['step'].deleteLater()
				self.popups['step'] = None

		# no need, this is done when self.DADDY.GRID.load_notes selects
		# a note and signal is emitted:
		##self.load_note_in_form(note.extract())


	def _highlightStepNotSet(self, note):
		self._log.debug('')
		note_widgets.show_popup_message(self, 'step',
				                        'Pipeline step not set')
		def highlightStepButton():
			menu = self.gui.button_step
			menu.setFlat(True)
			menu.setStyleSheet('')
			menu.parent().setStyleSheet('')


			# can't get highlight to show on stepButton. Verry annoying
##			menu.setIcon(qicons.balls.red.QIcon)
##			menu.parent().setStyleSheet('background-color:darkMagenta;')
			menu.setFlat(False)
			menu.setStyleSheet(('background-color: rgb(1,222,0);'
						                        'border: 1px solid red;'))
			QtCore.QTimer.singleShot(1000, highlightStepButton)

			# highlight new rows
			rows = self.DADDY.GRID.view().getRows()
			for row in self.DADDY.GRID.view().getRows():
				#try:
				if row.internalPointer().getCell('id').get('value')==note.id:
					self.DADDY.GRID.data().highlightRows([row])
				#except AttributeError as err:
				#	print repr(err),'02e02i92'


	def saveReply(self):
		"""Renamed from NOTEEDIT_saveReply"""
		self._log.info('')
		import qshot.sql.model as m # lazy import
		self.DADDY.setBusy(True)
		self.setUpdatesEnabled(False)

		current_node_id = self._note_values['id']
		reply_text = self.gui.add_reply_textedit.toPlainText()
		if not reply_text:
			#raise Exception('fisk i farta')
			return

		self.gui.add_reply_textedit.setText('')
		self.DADDY.set_focus_to_grid()

		def do_save(note_id, reply_text):
			"""Renamed from DATA_saveReply"""
			import qshot.sql.model as m # lazy import
			reply = m.Reply(code = str(dt.datetime.now()),
						    content = reply_text,
						    author = qshot.LoggedInUser.name.capitalize())

			note = self.APP.notes.find_one(note_id)
			note.replies.append(reply)
			reply.commit()
			return reply.id

		reply_id = do_save(self._note_values['id'], reply_text)

		self.signal_request_reload.emit(current_node_id)

		# dont think this does anything
		self.signal_reply_saved.emit(self._note_values['id'],
				                     reply_id, 'NOTEEDIT_saveReply')

		# this isnt working properly
		scroll = self.gui._scrollArea.verticalScrollBar()
		scroll.setSliderPosition(scroll.maximum())

		self.setUpdatesEnabled(True)

		self.send_reply_mail(reply_text, reply_id)

		#if _note.SET_FOCUS_NOTE_GRID:

	def cancel_add_reply(self):
		self.gui.add_reply_textedit.setText('')
		self.set_create_note_mode(False, 'cancel_add_reply')
		self.DADDY.GRID.view2().setFocus()

	def send_reply_mail(self, reply_text, reply_id):
		self._log.info('')
		import qshot.entities.user.find as find_user
		users = dict((usr['shortname'], usr)
				     for usr in find_user.CachedQueries().users)
		note_author = users.get(self._note_values['author'])
		if not note_author:
			return
		note_author_mail = 'jojurgens@gmail.com'

		SUBJECT = '%s repli2ed to note on %s %s - %s' % (qshot.LoggedInUser.name.capitalize(),
				                                         self._note_values['linked_entity_type'],
				                                         self._note_values['link_code'],
				                                         self._note_values['subject'])

		data = self._note_values.copy()
		data.update({
			'reply_text': reply_text,
			'reply_id': reply_id})

		BODY = u"""
			{reply_text}<br>
			<br>
			<hr>
			<br>
			<h3>Original Note:</h3>
			{subject}<br>
			{author}, {created_at}<br>
			<br>
			<br>
			{content}
			<hr>
			<font color=grey><i>Don't delete this line when replying:<br>
			note.id:{id},reply.id:{reply_id}</i></font>

			""".format(**data)

		mail = {
			'recipient':  note_author_mail,
			'author':     qshot.LoggedInUser.name.capitalize(),
			#'attachments': attachments,
			'subject':    SUBJECT,
			'text':       BODY,
			'data':       BODY
		}
		from qshot.apps.bug_report.bug_report_scratch import SendMailThread
		self.send_mail_thread = SendMailThread(self, **mail)
		self.send_mail_thread.start()

	def __attachments(): pass


	def _load_images(self, note):
		"""Renamed from NOTEEDIT_load_images"""
		self._log.debug('')
		for box in self.picture_boxes:
			box.hide()

		if note and note['attachment']:
			if isinstance(note['attachment'], basestring):
				try:
					note['attachment'] = eval(note['attachment'])
				except:
					# only happened during debug
					pass
			for i, attached in enumerate(note['attachment']):
				if i == len(self.picture_boxes):
					# we've run out of boxes; add another one
					self._addAttachmentButton(i)
				button = self.picture_boxes[i]
				#print i, Path(attached[-1]['thumbnail_path']).exists(), str(button).split(' ')[-1][:-1], attached[-1]['thumbnail_path']
				pixmap = QtGui.QPixmap(attached[-1]['thumbnail_path'])
				button.THUMBNAIL = attached
				button.THUMBNAILSSSS = note['attachment']
				button.PIXMAP = pixmap
				button.resizeThumbnail()
				button.setIcon(QtGui.QIcon(pixmap))
				button.show()
				button.setToolTip(attached)


	def _on_received_drop(self, path):
		"""Renamed from DATA_save_dropped_attachment"""
		self._log.debug('')
		import qshot.thumbnail_party as thumbnail_party # lazy import

		if not self._note_values or not self._note_values['id']:
			QtGui.QMessageBox.information(self, 'Note not saved',
						                  'Notes must be saved before images can be added to them',
						                  QtGui.QMessageBox.Ok)
			return

		note_id = self._note_values['id']
		if not qt_dialogs.filepath_unicode_check(self, path):
			return

		self.setCursor(Qt.BusyCursor)

		note = self.APP.notes.find_one(note_id)

		attachment = note.attachment or []
		if attachment: # if note has existing attachments, add this one to the list
			if isinstance(attachment, basestring):
				attachment = eval(attachment)

		for i, attach in enumerate(attachment):
			if Path(attach[0]['thumbnail_origin']).exists():
				if Path(path).same(attach[0]['thumbnail_origin']):
					print 'Image already added:',path

		thumb = thumbnail_party.create_note_thumbnail(note, path)
		attachment.append([thumb])
		note.attachment = str(attachment)
		note.commit()

		self.signal_request_reload.emit(note_id)
		self.setCursor(Qt.ArrowCursor)


	def save_annotated_image(self, scribbleWindow, attachment):
		"""Renamed from NOTEEDIT_save_annotated_image"""
		self._log.debug('')
		# Each note may have multiple attachments; match the one we've annotated by
		# filename. Each attachment is a list, starting with the original, followed
		# by each annotated version. When we find the matching attachment, we
		# append it to the end of the list
		self.setCursor(Qt.BusyCursor)
		note_id = self._note_values['id']
		note = self.APP.notes.find_one(note_id)

		all_attachments = eval(note.attachment)
		specific_attachment_to_update = attachment
		attachment = None

		for attached in all_attachments:
			if (attached[0]['thumbnail_source'] \
				== specific_attachment_to_update[0]['thumbnail_source']):
				attachment = attached
		if not attachment:
			self.setCursor(Qt.ArrowCursor)
			raise Exception('dkslkdlsdlk')

		# save the attachment
		tpaths = shame.thumbnail_path_2015('Note',
				                           self._note_values['projectname'],
				                           self._note_values['id'],
				                           attached[0]['thumbnail_source'],
				                           annotated = True)
		path = tpaths['cache']
		path.parent.mkdir()
		scribbleWindow.scribbleArea.saveImage(path, 'png')

		thumb = thumbnail_party.create_note_thumbnail(note, path)
		thumb['annotated'] = True

		attachment.append(thumb)
		note.attachment = str(all_attachments)
		note.commit()

		self.signal_request_reload.emit(note_id)
		self.setCursor(Qt.ArrowCursor)


	def delete_attachment(self, attachment):
		self._log.info('')
		import qshot.api.note as api_note

		self.setCursor(Qt.BusyCursor)
		note_id = self._note_values['id']
		api_note.modify_attachments(note_id, attachment, delete=True)
		self.signal_request_reload.emit(note_id)
		self.setCursor(Qt.ArrowCursor)


	def revert_annotations(self, attachment):
		self._log.info('')
		import qshot.api.note as api_note

		self.setCursor(Qt.BusyCursor)
		note_id = self._note_values['id']
		api_note.modify_attachments(note_id, attachment, remove_annotations=True)
		self.signal_request_reload.emit(note_id)
		self.setCursor(Qt.ArrowCursor)


	def screenGrab(self, *x):
		"""Renamed from NOTEEDIT_screenGrab"""
		self._log.debug('')
		def callback(slef, what, path):
			slef._on_received_drop(path)

		import qshot.qt.tank.thumbnail_widget as tankthumb
		self.tankthumb = tankthumb.main(self,
				                        callback=lambda what, path: callback(self, what, path),
				                        noteButton=True)


	def __misc(): pass

	def is_writing_reply(self):
		self._log.debug('')
		return self.gui.add_reply_textedit.isVisible()


	def __shit():pass

	def _debug_info(self, detailed=True):
		#note = self._note_values.copy()
		#del(note['project'], note['thumbnail'])
		errlog = {'ERRLOG:current_note':    self._note_values['ID'],
				  #'ERRLOG:current_note_id': self._note_values['id'],
				  'ERRLOG:noteBox_subject': self.gui.f_subject.toPlainText(),
				  'ERRLOG:noteBox_content': self.gui.f_content.toPlainText()}
		if detailed:
			errlog.update(self.DADDY._debug_info(detailed=False))
		return errlog

class Emailer(object):
	def __init__(self, parent):
		self.parent = parent
		self.gui = parent.gui
		self.gui.button_show_mail.setIcon(qicons.actions.mail.QIcon)
		self.mailWidget = self.gui._row7_sendMail
		self.emailThreads = []

		self.mailWidget.hide()
		self.gui.spinnerWidget.hide()

		self.gui.button_show_mail.clicked.connect(self.showMailWidget)
		self.gui.button_send_mail.clicked.connect(self.sendMail)

	def showMailWidget(self):
		self.mailWidget.show()
		self.mailWidget.setEnabled(True)

		from qshot.api._base import resolve_one_entity

		note = resolve_one_entity('Note', self.parent._note_values)
		recipients = {}
		for t in note.tasks:
			recipients.update(dict((usr.id,usr) for usr in t.users))
		recipients = sorted(recipients.values(), key=lambda x: x.shortname)
		names = [usr.shortname for usr in recipients if usr.email]
		self.gui.email_recipients.setValue(names)
		#mail.send_note_mail(self._note_values)

	def sendMail(self):
		import qshot.api.mail as mail
		reload(mail)

		self._sendingMail(True)
		self._restoreTimer = QtCore.QTimer.singleShot(5000, lambda: self._sendingMail(False))

		recipients = self.gui.email_recipients.getValue()
		comment = self.gui.email_comment.text()
		obj = mail.send_note_mail(self.parent._note_values,
		                          recipients,
		                          qt_widget = self.parent,
	                              callback=lambda *x: self._onMailSent(obj),
		                          comment=comment)
		self.emailThreads.append(weakref.proxy(obj))

	def _sendingMail(self, state):
		for widget in ('label_email_to', 'email_recipients', 'email_comment',
		               'button_send_mail'):
			getattr(self.gui, widget).setDisabled(state)
		if state:
			self.gui.spinnerWidget.show()
			self.gui.spinnerWidget.startAnimation()
		else:
			self.gui.spinnerWidget.hide()
			self.gui.spinnerWidget.stopAnimation()

	def _onMailSent(self, obj):
		self.mailWidget.hide()
		self.gui.email_comment.setText('')
		self._sendingMail(False)
	a = a or ''
	b = b or ''
	return a==b

if __name__=='__main__':
	import qshot.entities.note.note_sidepanel as panel
	panel._demo()