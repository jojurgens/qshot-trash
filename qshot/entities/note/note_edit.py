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
import qshot.qt.qtwidgets as qtw
import qshot.qt.widgets.dialogs as qt_dialogs
import qshot.entities.note.notepanel_vis as vis
import qshot.entities.note.note_sidepanel__refactor as note_sidepanel__refactor
import qshot.entities.note._base_classes as _base_classes

from qshot.loggers import register_logger
import qshot.entities.note.__init__ as note_init
_LOGNAME = note_init.get_logname(__file__)


def _hideEvent_(class_, slef, event):
	# Silly debug hack
	if class_ is None:
		class_ = slef.__class__
	event.ignore()

class NoteFormController(object):
	log = register_logger(_LOGNAME+'.NoteFormController')
	log.debug2 = log.debug if _note.LOTSALOG else lambda x: x

	def __init__(self, parent, daddy, config_page, MEGA, widgets):
		self._form = NoteEditArea(parent, daddy, config_page, MEGA, widgets, CONTROLLER_HACK=self)
		form, gui = self._form, self._form.gui
		self.fuckDirty = False

		gui.f_subject_edit.textChanged.connect(lambda text: self._onEditingStuff('edit_subject'))
		gui.f_subject_edit.enterKeyPressed.connect(lambda: self.saveNote123(creating_new=False))

		gui.f_content_edit.textChanged.connect(lambda: self._onEditingStuff('edit_content'))
		gui.f_content_edit.enterKeyPressed.connect(lambda: self.saveNote123(creating_new=False))

		gui.add_reply_textedit.textChanged.connect(lambda: self._onEditingStuff('add_reply'))
		gui.add_reply_textedit.enterKeyPressed.connect(lambda: self.saveReply123())
		gui.add_reply_textedit.setPlaceholderText('Add Reply')


	def _onEditingStuff(self, what):
		self.log.debug(what)
		print "_onEditingStuff('%s')" % what
		self.fuckDirty = what
		if what in ('edit_subject','edit_content'):
			what = 'edit_note'
		self._form.set_create_note_mode(what, 'NoteEditArea._onEditingStuff')


##		if note_or_reply.lower()=='note':
##			if self.isEditing():
##				self.set_create_note_mode('edit_note', 'NoteEditArea._onEditingStuff 1')
##			else:
##				self.set_create_note_mode('read_note', 'NoteEditArea._onEditingStuff 2')
##		else:# self.gui.add_reply_textedit.hasFocus():
##			self.set_create_note_mode('add_reply', 'NoteEditArea._onEditingStuff 3')



	def loadNoteForm2(self, context, caller='', force_refresh_gui=False):
		form = self._form
		if not force_refresh_gui and self.fuckDirty:
			self.__get_your_shit_together_and_handle_unsaved_changes_properly()
		self.fuckDirty = False

		if context == 'CLEAR_GRID':
			# This was called from clearGrid, just so that we ONLY
			# check for changes in one place
			self._THIS_IS_THE_FUCKING_CONTEXT_YOU_MORON = None
			return

		self._THIS_IS_THE_FUCKING_CONTEXT_YOU_MORON = context
		form._doLoadForm(context.current_note)


	def __get_your_shit_together_and_handle_unsaved_changes_properly(self):
		form = self._form
		reply = QtGui.QMessageBox.question(form,
				                           self.fuckDirty,
				                           'Do you want to save your current note?',
				                           QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
				                           QtGui.QMessageBox.Yes)

		#'New note not saved' if isCreating else 'Unsaved changes FUCK YOU',
		if reply==QtGui.QMessageBox.Yes:
			form._dont_do_shit_after_saving_HACK = True
			form.window.box.save_note(set_focus_to_grid=False) # creating_new?
			del(form._dont_do_shit_after_saving_HACK)
			return False
		else:
			return True

	def formSaveNoteOrReply(self):
		self
		#if self.box.isEditing() or self.box.isCreating():
		#	self.box.save_note()
		#elif self.box.is_writing_reply():
		#	self.box.saveReply()
		#else:
		#	print 'Nothing to save'

	def saveNote123(self):
		self

	def saveReply123(self):
		self



class NoteEditArea(_base_classes._NoteEditArea_base):
	log = register_logger(_LOGNAME+'.NoteEditArea')
	log.debug2 = log.debug if _note.LOTSALOG else lambda x: x

	note_signal = QtCore.Signal(str, dict)

	def __init__(self, parent, daddy, config_page, MEGA, widgets, DEMO=False):
		super(NoteEditArea, self).__init__(parent)
		self.log.debug('')
		self.setObjectName('NoteEditArea')

		self.NoteApp = qshot.connect_to_app(self, MEGA)

		self.config_page = config_page
		self.DICT = self.__dict__
		self.DADDY = daddy
		#self.DEMO = DEMO
		self.widgets = widgets
		del(MEGA, config_page, parent, daddy, DEMO, widgets)

		self.popups = {'step': None,
		               'subject_length_warning': None}

		import note_application
		isinstance(self.NoteApp, note_application.NoteGuiApp)

		import qshot.entities.note.note_sidepanel as note_sidepanel
		self.is_note_page = not isinstance(self.DADDY, note_sidepanel.NoteWidget)

		self.creating_something = None
		self.editing_something = None
		self.reply_boxes = []
##		self._last_shown_note_values = None
		self.DICT = self.__dict__
		self.JUST_SHUT_THE_FUCK_UP = False
		self.build()
		self._emailer = Emailer(self)
		self._connectSignals()

	@property
	def context(self):
		return self.NoteApp.context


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
##		gui.button_close_note.clicked[bool].connect(self.DADDY.closeNote)

##		for signal, command in ((gui.button_reopen_note.clicked, 'openNote'),
##		                        (gui.button_close_note.clicked, 'closeNote')):
##			signal.connect(lambda c=command: self.note_signal.emit(c, {}))

		emit = self.note_signal.emit
		gui.button_reopen_note.clicked[bool].connect(lambda: emit('openNote', {}))
		gui.button_close_note.clicked[bool].connect(lambda: emit('closeNote', {}))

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

		gui.button_status.setMenu(self.gui.menu_status)
		gui.button_type.setMenu(self.gui.menu_type)
		gui.button_step.setMenu(self.gui.menu_step)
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

##		# Call self._onEditingStuff when editing existing note
##		for what, textEdit in [('edit_subject', gui.f_subject_edit),
##		                       ('edit_content', gui.f_content_edit)]:
####			textEdit.CREATING_NOTE_HACK = False

		for typ in ('info','sticky','todo'):
			icon = QtGui.QIcon()
			icon.addPixmap(QtGui.QPixmap(os.path.dirname(__file__)+'/ui/%s.png'%typ))
			getattr(gui, 'button_type_'+typ).setIcon(icon)

		gui.combo_state.currentIndexChanged.connect(
			lambda x: self.set_create_note_mode(state = qth.getComboValue(gui.combo_state),
				                                caller = 'gui.combo_state.currentIndexChanged'))

		fuckyouButt = QtGui.QPushButton('x')
		fuckyouButt.setFixedSize(16,16)
		gui._scrollAreaWidgetContents3.layout().insertWidget(2, fuckyouButt)

		# Debug: Remove stuff from gui, for use in Rv
		def fuckyou():
			self.DADDY.headerWidget.hide()
			self.parent().parent().parent().tocWidget.hide()
			fuckyouButt.hide()
		fuckyouButt.clicked.connect(fuckyou)

		# make dicts of all widgets in gui
		# We dont need this, but good for debugging (maybe)
		for name,widget in gui.__dict__.items():
			if type(widget) not in (note_widgets._NoteWidget, QtGui.QWidget, QtGui.QFrame)\
			   and not name.startswith('xx_')\
			   and not isinstance(widget, (QtGui.QScrollArea,
			                               QtGui.QHBoxLayout, QtGui.QVBoxLayout,
			                               note_widgets._NoteScrollArea,
			                               note_widgets.DroppableFrame,
			                               )):
				self.widgets[name] = widget

		# set colors
		gui._row4_noteTextWidgets.setStyleSheet(_note.INPUT_WIDGETS_STYLE)
		gui._frame_add_reply.setStyleSheet(_note.INPUT_WIDGETS_STYLE)

		if 'NoteDemoWindow' in str(self.parent().parent()):
			_debugWidget(self, self.NoteApp)


	def __copypaste(): pass

	def _addCopyPasteButton(self):
		self.log.debug2('')

		class CopyPasteMenu(QtGui.QMenu):
			def __init__(self, parent):
				super(CopyPasteMenu, self).__init__(parent)
				qth.makeAction(self, 'Copy Note',
				               lambda: parent.note_signal.emit('copy_note', {}))
				qth.makeAction(self, 'Paste as New Note',
				               lambda: parent.note_signal.emit('paste_note', {}))
				qth.makeAction(self, 'Refresh App',
				               lambda: parent.note_signal.emit('restart_app', {}))

		menu = CopyPasteMenu(self)
		self.gui.button_toolsMenu.setMenu(menu)
		self.gui.button_toolsMenu.setFlat(True)
		self.gui.button_toolsMenu.setIcon(qicons.actions.hammer_wrench.getQIcon())


	def set_create_note_mode(self, state, caller='', hide_reply_boxes=False):
		if isinstance(caller, bool):
			raise TypeError('caller')
		self.log.debug2("state='%s', caller='%s'" % (state, caller))
		reload(vis)
		if not state:
			if self._note_values:
				state = 'read_note'
			elif self.context.entity:
				state = 'no_notes'
			else:
				state = 'no_entity'
		vis.set_create_note_mode(self, state, hide_reply_boxes)


	def fillStepCombo(self, entity):
		"""
		Populate the StepCombo with the steps for current entity (for example
		Model, Texture, Rig etc for assets; Anim, Light, Comp etc for shots.
		Entity steps are project dependent, so the combo will show different steps
		for a shot from a 3d movie and a stop motion movie."""
		self.log.debug2('')
		if not entity:
			self.gui.combo_step.clear()
			return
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


	def _addAttachmentButton(self, index):
		self.log.debug2('')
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

	def __isCreating(self):
		self.log.debug2('')
		return note_scratch.form_isCreating(self)


	def __isEditing(self):
		self.log.debug2('')
		reload(note_scratch)
		print 'isEditing: reload note_scratch'
		return note_scratch.form_isEditing(self)


	def __hasUnsavedChanges(self, **kwargs):
		self.log.debug('')
		if self.fuckDirty is not False:
			reload(note_scratch)
			print 'hasUnsavedChanges: reload note_scratch'
			return note_scratch.form_hasUnsavedChanges(self)
		return False


	def cancelWriting(self):
		self.log.info('')
		is_creating = self.isCreating()
		self.load_note_in_form(self._note_values, 'cancelWriting')
		if is_creating:
			self.DADDY.GRID.selectLastRow()


	def _setStepFromSubject(self, text):
		self.log.debug2('')
		stepCombo = self.gui.combo_step
		firstword, step = self.NoteApp._get_step_from_text(text, stepCombo.data)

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

	def _doLoadForm(self, note):

##		if not note:
##			# todo: Should we check if any notes exist in grid and select one of them
##			# or should we assume that handles upstream
##			self.clearNoteEdit()
##			return
		#try:
		self.log.info(u"load_note_in_form: '%s'" % note['code'])
		#print u'load_note_in_form: %i' % note['STR']
		#except:
		#	self.log.info('loadNoteForm: %i' %(note['id']))
		#	print 'load_note_in_form: %i' %(note['id'])

		self.gui._row7_sendMail.hide()

# Dec 2, 2015
#		always clear before loading next note, so we can save any changes in time
##		scratch.NOTEEDIT_clear(self)
##		self.hi de()

		if _note.ENABLE_DISABLE_FORM:
			if _note.DISABLE_INACTIVE_PROJECTS \
			   and 'project' in note \
			   and note['project']['status'].lower() not in ('active', 'test'):
				self.log.debug('   Project is inactive; disable form')
				#self.setDisabled(True)
			elif not note or note['closed']:
				self.log.debug('   Note is closed; disable form')
				#self.setDisabled(True)
			else:
				if not self.isEnabled():
					self.log.debug('   Note is open; enable form')
				#self.setEnabled(True)

		if note.get('reply_count') and 'replies' not in note:
			reply_count = note['reply_count']
			note = self.NoteApp.find_one(note['id'], joinedload=['replies'])
			note = note.extract()
			note['reply_count'] = reply_count

##		self._last_shown_note_values = note
		"""

		self.NoteApp.context.set_current_note(note) # madness

		"""
# Dec 2, 2015
##		self.hasUnsavedChanges()

		if self.creating_something=='note':
			# put warning here
			self.set_create_note_mode('create_note', 'load_note_in_form 1')
			self.gui.f_note_id.setText('fuck no')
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

		# set step/type button icons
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

		# show/hide replies
		self.load_replies(note.get('replies',[]))

##		self.gui.f_subject_edit.CREATING_NOTE_HACK = False

		self._load_images(note)

		self.setUpdatesEnabled(True)

	@property
	def _note_values(self):
		return self.NoteApp.context.current_note

	def load_replies(self, replies):
		self.log.debug('')

		# -------------------------------------------------------------
		def _add_replybox(self):
			self.log.debug('')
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


	def clearNoteEdit(self):
		self.log.info('clearNoteEdit')
		# Call loadNoteForm which will check for unsaved changes first. It will no
		# do more, since we're not passing any context
		self.loadNoteForm('CLEAR_GRID')

		context = self.NoteApp.context
		if context._open_notes:
			raise Exception('context has notes')

##		self._last_shown_note_values = {}

		for k, v in self.gui.__dict__.items():
			if k.startswith('f_'):
				qth.setValue(v, None, blockSignals=True)

		if context.entity:
			qth.setValue(self.gui.f_task_id, context.id, blockSignals=True)
			if context._notes:
				# no notes shown in gui, but does in fact have closed notes
				self.set_create_note_mode('no_visible', 'NoteEditArea.clearNoteEdit 1')
			else:
				self.set_create_note_mode('no_notes', 'NoteEditArea.clearNoteEdit 1')
		else:
			qth.setValue(self.gui.f_task_id, '', blockSignals=True)
			self.set_create_note_mode('no_entity', 'NoteEditArea.clearNoteEdit 1')
		self.load_replies([])


	def _refresh_step_menu(self, note):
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
		self.log.debug('')
		self.set_create_note_mode('create_note', 'NoteEditArea.add_note')


	def add_reply(self):
		"""Renamed from scratch.add_reply"""
		self.log.debug('')
		self.gui.add_reply_textedit.setFocus(True)
		scroll = self.gui._scrollArea.verticalScrollBar()
		scroll.setSliderPosition(scroll.maximum())

	def __save(): pass

	def save_note(self,
		          creating_new = 'WHAT THE FUCK',
		          type = qshot.NULL,
		          status = qshot.NULL,
		          step = qshot.NULL,
	              set_focus_to_grid = None,
	              set_focus_to_new_note = True):
		self.log.debug('')
		self.JUST_SHUT_THE_FUCK_UP = True
##		# Reset shutup in case something fails and we nbever
##		# no, to cluky. need to iyt as part of exception handling
##		QtCore.QTimer.singleShot(2000, setattr(self, 'JUST_SHUT_THE_FUCK_UP', False))

##		import qshot.sql.model as m # lazy import
##		DEBUG = []
##		DEBUG_LOCALS = locals()
		data = {'type': type,
		        'step': step}

		gui = self.gui
		# Get available steps for current note. This changes depending on what
		# the linked entity is. (Should move this to app)
		all_steps_hack = gui.combo_step.data

		if creating_new != 'WHAT THE FUCK':
			# we shouldnt actually need the creating_new argument, so this
			# is just for double checking
			if creating_new != self.isCreating():
				raise Exception('creating_new')
		else:
			creating_new = self.isCreating()

		if not creating_new:
			# Update existing note
##			DEBUG.append(1)
##			# MOVE THIS!
##			# get the Note record
##			####note = self.NoteApp.find_one(self._note_values.get('id'))
			data['id'] = self._note_values['id']
##			DEBUG.append(2)

			# This method may be called when user changes the type, status or
			# step menus, or when editing the subject and/or content
			if type is not qshot.NULL:
				data['type'] = type
			elif status is not qshot.NULL:
				data['status'] = status
			elif step is not qshot.NULL:
				data['step'] = step
			else:
				data['subject'] = gui.f_subject_edit.text()
				data['content'] = gui.f_content_edit.toPlainText()

			self.log.debug('Call NoteApp.save - editing existing note')

			note = self.NoteApp.save(**data)

		else:
			data.update({'author':    qshot.LoggedInUser.name.capitalize(),
			             'link_type': self.context.entity_type,
			             'link_ids':  self.context['id'],
			             'subject':   self.DADDY.newNoteBox.f_subject.text(),
			             'content':   self.DADDY.newNoteBox.f_content.toPlainText(),
			             'step':      gui.combo_step.get_value()})

			if not data['subject'] and not data['content']:
				QtGui.QMessageBox.warning(self, "Nothing to save",
								          "Please enter some text", QtGui.QMessageBox.Ok)
				return

			# Get status, type, step from gui combo/radioButtons
			# These widgets are only visible when creating new notes
			if gui.button_type_sticky.isChecked():
				data['type'] = 'sticky'
			elif gui.button_type_info.isChecked():
				data['type'] = 'comment'
			else:
				data['type'] = 'todo'

			self.setUpdatesEnabled(False)

			self.log.debug('Call NoteApp.save - creating new note')
			note = self.NoteApp.save(auto_create_tasks=True,
			                         all_steps_hack=all_steps_hack, **data)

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


##		self._reload_grid_after_save(creating_new, note, step)
##		DEBUG.append(16)

		#self.signal
		self.set_create_note_mode(False, 'NoteEditArea.save_note', hide_reply_boxes=True)

##		if _note.SET_FOCUS_NOTE_GRID or set_focus_to_grid:
##			self.DADDY.set_focus_to_grid()
##		elif set_focus_to_new_note:
##			self.DADDY.newNoteBox.f_subject.setFocus()
		if creating_new:
			self.DADDY.newNoteBox.f_subject.setFocus()
			self._after_save_new_note(note)
		else:
			self.DADDY.set_focus_to_grid()

		self.setUpdatesEnabled(True)
		self.JUST_SHUT_THE_FUCK_UP = False


	def _after_save_new_note(self, note):
		"""
		Add the note that was created to those displayed
		TODO: Should use standardized inject method"""
		self.log.info('')
		current_notes = self.DADDY.GRID.ENTITY_LIST2

		for i, note_data in enumerate(current_notes):
			if note_data['id'] == note.id:
				current_notes[i] = note.extract()
				self.NoteApp.context.set_current_note(current_notes[i])
				break
		else:
			raise Exception('skjskdjskjd')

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
		self.DADDY.newNoteBox.reset()
		#self.DADDY.GRID.load_notes(current_notes, selectRows=[note.id])
##		if not self.JUST_SHUT_THE_FUCK_UP:
##			self.DADDY.GRID.select_rows_by_id([note.id])

		if not note.step:
			self._highlightStepNotSet(note)
		else:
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
		self.log.debug('')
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
				if row.internalPointer().getCell('id').get('value')==note.id:
					self.DADDY.GRID.data().highlightRows([row])
##				except AttributeError as err:
##					print repr(err),'02e02i92'


	def saveReply(self):
		"""Renamed from NOTEEDIT_saveReply"""
		self.log.info('')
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

			note = self.NoteApp.find_one(note_id)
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
		self.log.info('')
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
		self.log.debug('')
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
		self.log.debug('')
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

		note = self.NoteApp.find_one(note_id)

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
		self.log.debug('')
		# Each note may have multiple attachments; match the one we've annotated by
		# filename. Each attachment is a list, starting with the original, followed
		# by each annotated version. When we find the matching attachment, we
		# append it to the end of the list
		self.setCursor(Qt.BusyCursor)
		note_id = self._note_values['id']
		note = self.NoteApp.find_one(note_id)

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
		self.log.info('')
		import qshot.api.note as api_note

		self.setCursor(Qt.BusyCursor)
		note_id = self._note_values['id']
		api_note.modify_attachments(note_id, attachment, delete=True)
		self.signal_request_reload.emit(note_id)
		self.setCursor(Qt.ArrowCursor)


	def revert_annotations(self, attachment):
		self.log.info('')
		import qshot.api.note as api_note

		self.setCursor(Qt.BusyCursor)
		note_id = self._note_values['id']
		api_note.modify_attachments(note_id, attachment, remove_annotations=True)
		self.signal_request_reload.emit(note_id)
		self.setCursor(Qt.ArrowCursor)


	def screenGrab(self, *x):
		"""Renamed from NOTEEDIT_screenGrab"""
		self.log.debug('')
		def callback(slef, what, path):
			slef._on_received_drop(path)

		import qshot.qt.tank.thumbnail_widget as tankthumb
		self.tankthumb = tankthumb.main(self,
				                        callback=lambda what, path: callback(self, what, path),
				                        noteButton=True)


	def __misc(): pass

	def is_writing_reply(self):
		self.log.debug('')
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



def _debugWidget(parent, app):
	dbw = parent.debugWidget = QtGui.QWidget(parent)
	parent.gui._scrollAreaWidgetContents.layout().insertWidget(0, dbw)
	lay = QtGui.QHBoxLayout(dbw)
	dbw.setContentsMargins(0,0,0,0)
	lay.setContentsMargins(0,0,0,0)
	dbw.setFixedHeight(20)

	dbw.button_reload = parent.NoteApp.build_reload_button(dbw)
	lay.addWidget(dbw.button_reload)
	# parent.parent().parent() <qshot.gui.pages._stuff.EntityPage_mainWidget object at 0x0D1D87B0>
	dbw.button_wing = parent.NoteApp.build_wing_button(dbw)
	lay.addWidget(dbw.button_wing)

	#logqtw.FlatHoverButt2(parent, '',
	#                      clicked=lambda: app.execute_command('show_logwindow'),
	#                      icon=qshot.ROOT_EXTERNAL+ '/logview/atagar.com__section_devLog.png')
	dbw.button_logWindow = \
        qtw.PushButton(parent, flat=True, fixedSize=(22, 22),
	                   icon = qicons.Icon(qshot.ROOT_EXTERNAL+ '/logview/atagar.com__section_devLog.png').getQIcon(),
	                   clicked = lambda: parent.note_signal.emit('show_logwindow', {}),
	                   APP = app,
	                   parentLayout=lay)

	dbw.button_restart = \
        qtw.PushButton(parent, flat=True, fixedSize=(30, 16),
                       icon = qicons.actions.undo_grey_16.getQIcon(),
                       clicked = lambda: parent.note_signal.emit('restart_app', {}),
                       APP = app)
	lay.addWidget(dbw.button_restart)

	lay.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
                                  QtGui.QSizePolicy.Minimum))