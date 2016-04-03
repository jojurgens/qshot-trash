#!/usr/bin/python
# -*- coding: utf-8-*-
"""
Renamed methods


"""
import datetime as dt
from datetime import datetime

import qshot
from qshot import Path
from qshot.gui.pages.page_layout import _DEBUG_COLORS, _DEBUG
from qshot.qt import QtCore, QtGui, Qt
import qshot._shameful_hacks as shame
import qshot.api.note as api_note
import qshot.config as CONFIG
import qshot.config_tasks as config_tasks
import qshot.entities.note.note_widgets as note_widgets
import qshot.entities.note.notepanel_scratch as notepanel_scratch
import qshot.entities.note.page.note_cell as note_cell
import qshot.entities.user.find as user_find
import qshot.gui.widgets as entity_widgets
import qshot.icons2 as qicons
import qshot.lib.debug
import qshot.qt.qthelpers as qth
import qshot.sql.model as m
import qshot.entities.note.notepanel_vis as vis


from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)

RELOAD = CONFIG.debug['reload_notes']
SET_STATUS = False
SHOW_RECIPIENTS = False
STYLESHEET_BORDER = 1


def _hideEvent_(class_, slef, event):
	# Silly debug hack
	if class_ is None:
		class_ = slef.__class__
	event.ignore()


def find_note(*args, **kwargs):
	return m.Note.find_one(*args, **kwargs)


class NoteEditArea(notepanel_scratch._NoteEditArea_base):
	__debug = register_logger(_LOGNAME+'.NoteEditArea').debug

	subject_max_length = 40

	def __init__(self, parent, config_page, daddy, widgets=None, DEMO=False):
		super(NoteEditArea, self).__init__(parent)
		self.__debug('')
		self.setObjectName('NoteEditArea')
		self.widgets = widgets or {}

		self.DADDY = daddy
		self.REDESIGN = daddy.REDESIGN
		self.UI4 = daddy.UI4
		self.DEMO = DEMO

		import qshot.entities.note.note_sidepanel
		self.is_note_page = not isinstance(daddy, qshot.entities.note.note_sidepanel.NoteWidget)

		self.DEMO = DEMO

		self.config_page = config_page
##		self.creating_note = False
		self.creating_something = None
		self.editing_something = None
		self.reply_boxes = []
		self._note_values = {}
		self._last_shown_note_values = None
		self.DICT = self.__dict__
		self.popups = {'step': None, 'subject_length_warning': None}
##		self.popup_subject_length = None
		self.JUST_SHUT_THE_FUCK_UP = False
		self.linked_entity = None
		self._emailThreads = []

		if CONFIG.NOTE_HORIZONTAL:
			import qshot.entities.note.ui.noteEditor_horizontal_ui as ui
			self.gui = gui = ui.Ui_Form()
		else:
			if self.REDESIGN:
				if self.DADDY.UI4:
					import qshot.entities.note.ui.note4_ui as ui # avoid circular
				else:
				import qshot.entities.note.ui.note3_ui as ui # avoid circular
			else:
				import qshot.entities.note.ui.note2_ui as ui # avoid circular
			if self.UI4:
				self.gui = gui = ui.Ui_Form()
			else:
			self.gui = gui = ui.Ui_ScrollArea()

		self.gui.setupUi(self)
		self.gui.authorStepWidget = self.gui.widget

		if not CONFIG.NOTE_HORIZONTAL:
##			self.gui.pictureBoxWidget.layout().addLayout(self.gui.pictureBox_verticalLayout)
			self.gui.pictureBox_verticalLayout = QtGui.QVBoxLayout()
			self.gui.pictureBox_verticalLayout.addWidget(gui.note_picture)
			self.gui.pictureBox_verticalLayout.setContentsMargins(0,0,0,0)
			self.gui.pictureBox_verticalLayout.setSpacing(10)
			self.gui.frame_edit_note.layout().addLayout(self.gui.pictureBox_verticalLayout)

		self.picture_boxes = [gui.note_picture]

		for i in range(5):
			self._add_picturebox(i+1)

		gui._row4_noteTextWidgets.receivedDrop.connect(self._on_received_drop)
		gui._row4_noteTextWidgets.hideEvent = lambda e: _hideEvent_(None, gui._row4_noteTextWidgets, e)

#gui.frame_edit_note.hide()
		gui.frame_add_reply.hide()
		gui.type_radioButtons.hide()
		gui.button_save.hide()

		ty, prj = self.config_page['page_type'], self.config_page['projectname']
		self.menu_status = note_widgets.MenuButton(self, 'status', gui.button_status, ty, prj)
		self.menu_type   = note_widgets.MenuButton(self, 'type',   gui.button_type, ty, prj)
		self.menu_step   = note_widgets.MenuButton(self, 'step',   gui.step_button, ty, prj)
		self.menu_to     = note_widgets.MenuButton(self, 'to',     gui.to_button, ty, prj)

		if not SHOW_RECIPIENTS:
			for widget in (self.gui.to_button, self.gui.to_combo, self.gui.to_label):
				widget.hide()

		gui.button_status.setMenu(self.menu_status)
		gui.button_type.setMenu(self.menu_type)
		gui.step_button.setMenu(self.menu_step)
		gui.to_button.setMenu(self.menu_to)
		gui.to_button.setIcon(qicons.qshot.User.getQIcon())
		gui.button_screenGrab.setIcon(qicons.film.camera_negative.getQIcon())

		self._addCopyPasteButton()

		gui.button_save.clicked.connect(  lambda *x: self.save_note())
		gui.button_revert.clicked.connect(lambda *x: self.revert_note())
		gui.button_cancel.clicked.connect(lambda *x: self.cancel_create_note())
		gui.button_reply_save.clicked[bool].connect(self.save_reply)
		gui.button_reply_add.clicked[bool].connect(self.add_reply)
		gui.button_reply_cancel.clicked[bool].connect(self.cancel_add_reply)
		gui.note_picture.signal_save_annotated_image.connect(self.save_annotated_image)
		gui.note_picture.signal_delete_attachment.connect(self.delete_attachment)
		gui.note_picture.signal_revert_annotations.connect(self.revert_annotations)
		gui.button_screenGrab.clicked[bool].connect(self.screenGrab)
##		gui.note_picture.clicked[bool].connect(self._on_picture_clicked)

		self.gui.f_content.setAutoSize(True)
		self.gui.f_content.resized.connect(
		    lambda x,y: self.shitty_height_hack())

		self._monkeypatch(self.gui.f_content, self.gui.f_subject)

		import os
		here = os.path.dirname(__file__)
		icons = here+'/ui'

		for typ in ('info','sticky','todo'):
			rb = getattr(gui, 'type_'+typ)
			icon = QtGui.QIcon()
			icon.addPixmap(QtGui.QPixmap(icons+'/%s.png'%typ))
			rb.setIcon(icon)

		self.gui.note_picture.hide()
		self.gui.button_status.hide()
##		self._setup_step_menu()
		self._setup_user_menu()

		if _DEBUG:
			debugLabel = QtGui.QLabel('NoteEditArea')
			self.gui._scrollAreaWidgetContents.layout().insertWidget(0, debugLabel)
			debugLabel.setStyleSheet('background-color:lightGray;color:darkMagenta;')
		if _DEBUG_COLORS:
			self.gui._scrollAreaWidgetContents.setStyleSheet('background-color:darkMagenta;')

		for k in ['add_reply_textedit',
		          'button_cancel',
		          'button_reply_add',
		          'button_reply_cancel',
		          'button_reply_save',
		          'button_revert',
		          'button_save',
		          'button_screenGrab',
		          'button_status',
		          'button_tools',
		          'button_type',
		          'f_author',
		          'f_content',
		          'f_created_at',
		          'f_subject',
		          'note_picture',
		          'step_button',
		          'step_combo',
		          'to_button',
		          'to_combo',
		          'type_info',
		          'type_sticky',
		          'type_todo',
		          '_row4_noteTextWidgets',
		          ]:
			self.widgets[k] = self.gui.__dict__[k]

	def __copypaste(): pass

	def _addCopyPasteButton(self):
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
		self.gui.button_tools.setMenu(menu)
		self.gui.button_tools.setFlat(True)
		self.gui.button_tools.setIcon(qicons.actions.hammer_wrench.getQIcon())
		self.gui.button_tools.hide()

	def copy_note(self):
		import socket
		alvaro = socket.gethostname().lower() in ('sm05', 'stasjon70')

		def do_it():
			if not self._note_values:
				QtGui.QMessageBox.information(self, 'Nope', 'No note selected',
					                          QtGui.QMessageBox.Ok)
				return
			self._copied_note = {
				'subject': self.gui.f_subject.toPlainText(),
				'content': self.gui.f_content.toPlainText(),
				'type': 'todo',
				'author': qshot.LoggedInUser.name.capitalize(),
				'step': self.gui.step_combo.get_value(),
				'attachments': self._note_values['attachment']
			}
			#qth.getValue(self.gui.step_combo)
			if self.gui.type_sticky.isChecked():
				self._copied_note['type'] = 'sticky'
			elif self.gui.type_info.isChecked():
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
			#for k,v in copied_note.items():
			#	#if v is not None and not isinstance(v, (basestring,int,float,long)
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
##		if not hasattr(self, '_copied_note'):
##			QtGui.QMessageBox.create(self, 'Paste what?',
##			                         'Couod not find any paste data. \n
##			                         'You can only paste beween shots/assets on the same page; not between Qshots or different pages.',
##			                         QtGui.QMessageBox.Ok)
##			return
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

			self.set_create_note_mode(False, hide_reply_boxes=True)
			debughack.append(8); DEBUG['paste_note']=locals()

		try:
			do_it()
		except Exception as err:
			qshot.lib.debug.show_stacktrace(self, err)

##			('old_name',     ['Old Name','Metadata'][projectname=='knutsen'], 'str',  True,
##		                                             {'visible': projectname=='solan2'}),

	def __gui():pass

	def set_create_note_mode(self, on_off, hide_reply_boxes=False):
		"""Renamed from scratch.set_create_note_mode"""
		self.__debug('')
		gui = self.gui

		def set_replyButtons_visiblity(self, on_off=False):
			self.__debug('')
		##	self.gui.button_reply_save.hide()
		##	self.gui.button_reply_cancel.hide()

		##	if what=='add_reply':
		##	add_reply = what == 'add_reply' and state
			self.gui.frame_add_reply.setVisible(on_off)
			self.gui.replySaveButtonsWidget.setVisible(on_off)
			self.gui.reply_label.setVisible(on_off)
			self.gui.button_reply_save.setVisible(on_off)
			self.gui.button_reply_cancel.setVisible(on_off)

			self.gui.noteCreateButtonsWidget.hide()
			self.gui.button_reply_add.hide()
			if on_off:
				self.gui.add_reply_textedit.setFocus()

		self.creating_note = on_off
		self.state = ('read','create_note')[on_off]
		self.gui.f_subject.CREATING_NOTE_HACK = on_off
		if not self.UI4:
		self.DADDY.openCloseButtons.setVisible(not on_off)

		if on_off:
			self.setEnabled(True)
			self.creating_something = 'note'
			self.show()
			self.clear(totally=False)
##			self._note_values = {}
			gui.f_subject.setFocus()
			if STYLESHEET_BORDER:
				gui.f_subject.setStyleSheet('border: 1px solid grey')
				gui.f_content.setStyleSheet('border: 1px solid grey')
			gui.verticalLayout.setSpacing(6)
			gui.f_task_id.setText(str(self.linked_entity['id']))
			if not self.UI4:
			self.DADDY.openCloseButtons.button_close_note.setVisible(False)

			document = self.gui.f_content.document()
			document.contentsChanged.connect(
			    lambda: notepanel_scratch.TEXTEDIT_on_textedit_sizechange(gui.f_content))

			for pix in self.picture_boxes:
				pix.hide()
			self.shitty_height_hack()
			set_replyButtons_visiblity(self)

			self._refresh_step_combo(self.linked_entity)
			if self.linked_entity['entity_type']=='Task':
				self.gui.step_combo.set_value(self.linked_entity['step'])
				self.gui.step_combo.setDisabled(True)
				self.gui.step_label.setDisabled(True)
			else:
				self.gui.step_combo.setDisabled(False)
				self.gui.step_label.setDisabled(False)
			self.parent().parent().parent().spacerWidgetXXXs.hide()

			if self.popups['step']:
				self.popups['step'].hide()
				self.popups['step'].deleteLater()
				self.popups['step'] = None
				self.gui.step_button.setStyleSheet('')

		else:
			self.creating_something = ''
			gui.f_subject.clearFocus()
			gui.f_content.clearFocus()
			if STYLESHEET_BORDER and not gui.f_subject.isReadOnly():
				gui.f_subject.setStyleSheet('border: 1px solid transparent')
				gui.f_content.setStyleSheet('border: 1px solid transparent')
			if hasattr(self.DADDY, '_set_close_reopen_button_visibility'):
				self.DADDY._set_close_reopen_button_visibility()
			# jes fuck this
			# just finding the parent page but going up to parent dosnt work with none default guis
			noteSidePanel = self.parent().parent().parent()
			if hasattr(noteSidePanel, 'GRID') and not noteSidePanel.GRID.ENTITY_LIST2:
				# todo: reselect last selected grid row
				noteSidePanel.spacerWidgetXXXs.show()


		if _DEBUG_COLORS:
			self.gui.add_reply_textedit.setStyleSheet('background-color:green')
		self.gui.frame_edit_note.show()
		self.gui.step_combo.setVisible(on_off)
		self.gui.step_label.setVisible(on_off)
		self.gui.to_combo.setVisible(on_off)
		self.gui.to_label.setVisible(on_off)
		self.gui.step_button.setVisible(not on_off)
		gui.frame_replies.setVisible(not on_off)
		gui.type_radioButtons.setVisible(on_off)
		gui.button_type.setVisible(not on_off)

	##	gui.button_reply_add.setVisible(not on_off)
	##	gui.button_close.setVisible(False)

		gui.to_button.setVisible(not on_off)
		if SET_STATUS:
			gui.button_status.setVisible(not on_off)

		gui.noteSaveButtonsWidget.setVisible(on_off)
		gui.button_save.setVisible(on_off)
		gui.button_revert.setVisible(False)
		gui.button_cancel.setVisible(on_off)

		if hasattr(self.DADDY, '_set_show_closed_notes_visibility'):
			self.DADDY._set_show_closed_notes_visibility(not on_off)
			self.DADDY.setCreateNoteMode(not on_off, 'NoteEdit.set_create_note_mode')
			self.widgets['button_tools'].setVisible(not on_off)
		else:
			print 'no _set_show_closed_notes_visibility'

		if not SHOW_RECIPIENTS:
			for widget in (gui.to_button, gui.to_combo, gui.to_label):
				widget.hide()

		if hide_reply_boxes:
			for box in self.reply_boxes:
				box.hide()

##		if self.REDESIGN:
##			self.DADDY.newNoteBox.setCreateMode(on_off)


	def _monkeypatch(self, *textedits):
		self.__debug('')
		#if self.REDESIGN
		for textedit in textedits:
			textedit.CREATING_NOTE_HACK = False
			textedit.textChanged.connect(lambda *x: self._set_dirty())

		self.gui.f_subject.textChanged.connect(
		    lambda *x: note_widgets._check_subject_text(self))


	def _refresh_step_combo(self, entity):
		if self.config_page['page_type'] == 'Ticket':
			return
		import qshot.config_tasks as config_tasks

		projectname = entity['project']['code']
		entity_type = entity['entity_type']
		if entity_type=='Cut':
			entity_type = 'Shot'
		if entity_type=='Task':
			entity_type = entity['link_type']

##		if self.config_page['page_type']=='Task':
##			if not note:
##				return
##			entity_type = note['link_entity_type']
##		else:
##			entity_type = self.config_page['page_type']

		steps3 = config_tasks.get_steps3(entity_type, projectname)

		current_combo_value = self.gui.step_combo.get_value()
		self.gui.step_combo.add_items(steps3, 'name', True)

		if current_combo_value \
		   and current_combo_value['code'] in [st.code for st in steps3]:
			self.gui.step_combo.set_value(current_combo_value['code'])

		CONFIG._set_tooltip(self.gui.step_combo, '223238')


	def _setup_user_menu(self):
		users = user_find.CachedQueries()
		self.gui.to_combo.add_items(users.active, 'shortname', True)
		self.gui.to_combo.view().setMinimumHeight(100)


	def _add_picturebox(self, index):
		self.__debug('')
		butt = note_widgets.ThumbnailButton(self)
		if CONFIG.NOTE_HORIZONTAL:
			self.gui.pictureBoxWidget.layout().insertWidget(index, butt)
		else:
			self.gui.pictureBox_verticalLayout.addWidget(butt)
		self.picture_boxes.append(butt)
		butt.signal_save_annotated_image.connect(self.save_annotated_image)

	def __gui_state(): pass

	def set_mode(self, what, state):
		"""Renamed from NOTEEDIT_set_mode"""
		self.__debug('')
		#self.display_state = what
		gui = self.gui
		if what=='view':
			self.show()
			self.gui.frame_edit_note.show()

		# reply boxes
		if what != 'add_reply':
			if hasattr(self.DADDY, '_set_close_reopen_button_visibility'):
				self.DADDY._set_close_reopen_button_visibility()
			if self._note_values:
				self.gui.noteCreateButtonsWidget.show()
				self.gui.button_reply_add.show()

			if self._note_values.get('replies'):
				pass

		# show reply save/cancel IF editing and text has changed
##		self.gui.replySaveButtonsWidget.hide(add_reply)
##		self.gui.button_reply_save.hide()
##		self.gui.button_reply_cancel.hide()
		self.box.gui.step_button.setStyleSheet('')

		add_reply = what == 'add_reply' and state
		self.gui.replySaveButtonsWidget.setVisible(add_reply)
		gui.frame_add_reply.setVisible(add_reply)
		gui.reply_label.setVisible(add_reply)
		gui.button_reply_save.setVisible(add_reply)
		gui.button_reply_cancel.setVisible(add_reply)

		if what=='add_reply':
			self.gui.noteCreateButtonsWidget.hide()
			self.gui.button_reply_add.hide()
			self.gui.add_reply_textedit.setFocus()


	def is_dirty(self):
		"""Renamed from NOTEEDIT_is_dirty
		Called by _set_dirty, is_writing_note"""
		self.__debug('')
		if self.REDESIGN:
			return self.DADDY.newNoteBox.f_subject.text() != ''\
			       or self.DADDY.newNoteBox.f_content.toPlainText() != ''

		subject = self.gui.f_subject.toPlainText()
		content = self.gui.f_content.toPlainText()

		if not self._note_values:
			# no note currently loaded, so just check if note edit widgets contain any text
			return subject != '' or content != ''

		def equal(a, b):
			if a in ('',None) and b in ('',None):
				return True
			return a == b

		if not equal(subject, self._note_values['subject'])\
		   or not equal(content, self._note_values['content']):
			return True
		return False

	def _set_dirty(self):
		"""Renamed from NOTEEDIT_set_dirty
		only called by cancel_create_note, _monkeypatch"""
		self.__debug('')
		if self.creating_something=='note':
			return None
		#dirty = force or self.is_dirty()
		if self.is_dirty():
			self.box.gui.noteSaveButtonsWidget.show()
			self.box.gui.button_save.show()
			self.box.gui.button_revert.show()
		else:
			self.box.gui.noteSaveButtonsWidget.hide()
			self.box.gui.button_save.hide()
			self.box.gui.button_revert.hide()


	def check_for_unsaved_changes(self, **kwargs):
		"""Renamed from NOTEEDIT_check_for_unsaved_changes"""
		self.__debug('')
		if self.JUST_SHUT_THE_FUCK_UP:
			return
		if self.is_writing_note():
			reply = QtGui.QMessageBox.question(self,
				                    'Unsaved changes',
				                    'Do you want to save your current note?',
				                    QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
				                    QtGui.QMessageBox.Yes)
			if reply==QtGui.QMessageBox.Yes:
				self.JUST_SHUT_THE_FUCK_UP = True
				self.save_note(select_note=False, **kwargs)

				# saving after something else is selected just turns into an endless mess
				# so just clear selection and force user to reselect whatevr note he just selected
				self.clear()
				self.box.clear()
				self.JUST_SHUT_THE_FUCK_UP = False
				return True
			else:
				if self.REDESIGN:
					self.DADDY.newNoteBox.cancelEdit('editBox.check_for_unsaved_changes')


	def revert_note(self):
		self.load_note_in_form(self._note_values)
		self._set_dirty()


	def cancel_create_note(self):
		self.load_note_in_form(self._note_values)
		self._set_dirty()
		if self.REDESIGN:
			self.DADDY.newNoteBox.cancelEdit('cancel_create_note')
##		LOG('')
##		qth.setValue(self.gui.f_subject, '', True)
##		qth.setValue(self.gui.f_content, '', True)
##		if self._last_shown_note_values:
##			# TODO: Also select grid bang
##			self.load_note_in_form(self._last_shown_note_values)
##		else:
##			self.hide()
##	##	self.set_dirty()
##	##	self.DADDY.openCloseButtons.button_ad d_note.show()
##		self.set_create_note_mode(False)
##		if CONFIG.SET_FOCUS_NOTE_GRID:
##			self.DADDY.set_focus_to_grid()


	def setDisabled(self, state):
		self.gui.widget.setDisabled(state)
		self.gui.noteSaveButtonsWidget.setDisabled(state)
		self.gui.noteCreateButtonsWidget.setDisabled(state)
		self.gui._replySaveCancel_buttonRow.setDisabled(state)
		self.gui.f_subject.setReadOnly(state)
		self.gui.f_content.setReadOnly(state)
		if state:
			self.gui.f_subject.setStyleSheet('border: 1px solid transparent; color:rgb(180,180,180);')
			self.gui.f_content.setStyleSheet('border: 1px solid transparent; color:rgb(180,180,180);')
		else:
			self.gui.f_subject.setStyleSheet('border: 1px solid transparent;')
			self.gui.f_content.setStyleSheet('border: 1px solid transparent;')


	def setEnabled(self, state):
		self.setDisabled(not state)

	def __load(): pass


	def load_note_in_form(self, note):
		"""Renamed from NOTEEDIT_load_note_in_form"""
		self.__debug('')
#		always clear before loading next note, so we can save any changes in time
##		scratch.NOTEEDIT_clear(self)
##		self.hide()

#		if not note:
##			self.clear()
##			self.hide()
##			return

		if 'project' in note and note['project']['status'].lower()!='active':
			self.__debug('   Project is inactive; disable form')
			self.setDisabled(True)
		elif not note or note['closed']:
			self.__debug('   Note is closed; disable form')
			self.setDisabled(True)
		else:
			if not self.isEnabled():
				self.__debug('   Note is open; enable form')
			self.setEnabled(True)

		# Usually, content field height is set dynamically by ``contentsChanged``
		# signal, but wait until done while loading, as we need to refresh in order
		# to figure out height correctly
		self.gui.f_content.hide()
#self.gui.f_subject.hide()
##		self.gui.f_content.blockSignals(True)
##		self.gui.f_content._autoFitHeight = False # wtf

		if note.get('reply_count') and 'replies' not in note:
			reply_count = note['reply_count']
			note = find_note(m.Note.id==note['id'],
			                         joinedload=['replies'])
			note = note.extract()
			note['reply_count'] = reply_count

##		self.check_for_unsaved_changes()

		if self.creating_something=='note':
			# put warning here
			self.set_create_note_mode(False)
		else:
			self.gui.f_note_id.setText(str(note['id']))
		self.set_create_note_mode(False) # uh

		self._note_values = note
		self._last_shown_note_values = note

		for k, v in note.items():
			if k=='created_at' and isinstance(v, dt.datetime):
				v = v.strftime('%a, %b %d')

			field = getattr(self.gui, 'f_'+k, None)
			if field:
				if k=='content' and note['type'] == 'bug':
					# todo: set richText here
					# Ticket HTML
					pass
				qth.setValue(field, v, blockSignals=True)

##		# get that goddamn textbox to set its height properly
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

		if SET_STATUS:
			if icon_status:
				self.gui.button_status.setIcon(icon_status.getQIcon())
			else:
				self.gui.button_status.setIcon(QtGui.QIcon())

			# only todo notes have status for now
			self.gui.button_status.setVisible(note['type'] == 'todo')

##		if icon_step:
##			self.gui.step_button.setIcon(icon_step.getQIcon())
##		else:
##			self.gui.step_button.setIcon(QtGui.QIcon())
		self._refresh_step_menu(note)

		if note.get('replies'):
			self.load_replies(note['replies'])
		else:
			for box in self.reply_boxes:
				box.hide()
##			self.gui.separator1.hide()
##			self.gui.separator2.hide()

		self.gui.f_subject.CREATING_NOTE_HACK = False
##		self.gui.f_subject.fitHeight()
##		self.gui.f_content.fitHeight()

		self.set_mode('view', True)

		self._load_images(note)
##		self._setup_user_menu(note)

		self.gui.f_content.show()
		self.gui.f_subject.show()

		self.gui.f_content._autoFitHeight = True # wtf
		self.gui.f_content.fitHeight()
		self.gui.f_content.blockSignals(False)


	def load_replies(self, replies):
		"""Renamed from NOTEEDIT_load_replies"""
		self.__debug('')
		if not replies:
			self.set_mode('replies', False)
			return
		self.set_mode('replies', True)

		# -------------------------------------------------------------
		def _add_replybox(self):
			import qshot.entities.note.ui.reply_ui as reply_ui
			replybox = QtGui.QWidget(self)
			replybox.gui = reply_ui.Ui_Form()
			replybox.gui.setupUi(replybox)
			self.gui._row6_replies.children()[0].addWidget(replybox)
			self.reply_boxes.append(replybox)

			replybox.gui.label.hide()
			replybox.gui.label_2.hide()
			replybox.gui.f_note_id.hide()
			replybox.gui.f_id.hide()

			if _DEBUG:
				replybox.gui._verticalLayout.insertWidget(
				    0, QtGui.QLabel('replyBox a971'))
			if _DEBUG_COLORS:
				replybox.setStyleSheet('background-color:orange')
		# -------------------------------------------------------------

		if len(replies)>len(self.reply_boxes):
			for i in range(len(replies)-len(self.reply_boxes)):
				_add_replybox(self)

		for box in self.reply_boxes:
			box.hide()
			box.gui.f_content.setPlainText('')

		for i, reply in enumerate(replies):
			self.reply_boxes[i].show()
			gui = self.reply_boxes[i].gui
			gui.f_author.setText(reply['author']+'   ')
			gui.f_created_at.setText(reply['created_at'].strftime('%b %d'))
			gui.f_content.setPlainText(reply['content'])
			gui.f_note_id.setText(str(reply['note_id']))
			gui.f_id.setText(str(reply['id']))
			notepanel_scratch.TEXTEDIT_on_textedit_sizechange(gui.f_content)


	def clear(self, totally=True):
		"""Renamed from NOTEEDIT_clear"""
		self.__debug('')
##		if not self.JUST_SHUT_THE_FUCK_UP:
##			self.check_for_unsaved_changes()

		self._note_values = {}
		if totally:
			self._last_shown_note_values = {}
		for k, v in self.box.gui.__dict__.items():
			if k.startswith('f_'):
				qth.setValue(v, None)

		if self.linked_entity:
			qth.setValue(self.box.gui.f_task_id, self.linked_entity['id'])
		else:
			qth.setValue(self.box.gui.f_task_id, '')


	def _refresh_step_menu(self, note):
		"""Renamed from STEP_MENU_refresh"""
		##	entity_ = note['step']
		if not note:
			# probably cancelled writing new note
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

		menu = entity_widgets.EntityMenu(self.gui.step_button)
		menu.add_items(steps, 'name', True, current_step)
		self.gui.step_button.setMenu(menu)
		notepanel_scratch._set_step_button_icon(self, steps, current_step)

		menu.signal_entitymenu_changed.connect(lambda step: notepanel_scratch.set_step(self, note, step))
		menu.signal_entitymenu_changed.connect(lambda step: notepanel_scratch._set_step_button_icon(self, steps, step))


	def __create(): pass

	def add_note(self):
		self.set_create_note_mode(True)


	def add_reply(self):
		"""Renamed from scratch.add_reply"""
		self.set_mode('add_reply', True)
		scroll = self.verticalScrollBar()
		self.gui.add_reply_textedit.setPlainText('')
		scroll.setSliderPosition(scroll.maximum())


	def cancel_add_reply(self):
		"""Renamed from NOTEEDIT_reply_cancel"""
		self.__debug('')
		self.set_mode('view', False)

	def __save(): pass

	def save_note(self,
	              creating_new='WHAT THE FUCK',
	              type = -1,
	              status = -1,
	              step = -1):
		"""Renamed from NOTEEDIT_save_note"""
		self.__debug('')
		gui = self.box.gui

		import qshot
		DEBUG = []
		qshot.DEBUG['save_note'] = locals()

		if self._note_values.get('id'):
			# update existing note
			creating_new = False
			DEBUG.append(1)
			note = find_note(m.Note.id==self._note_values.get('id'))
			DEBUG.append(2)

			if type != -1:
				note.type = type
			elif status != -1:
				note.status = status
			elif step != -1:
				note.step = step
			else:
				DEBUG.append(3)
				note.subject = gui.f_subject.toPlainText()
				note.content = gui.f_content.toPlainText()
			DEBUG.append(4)

		else:
			creating_new = True
			subject = gui.f_subject.toPlainText()
			content = gui.f_content.toPlainText()
			DEBUG.append(5)

			if not subject and not content:
				QtGui.QMessageBox.warning(self, "Nothing to save",
					                       "Please enter some text", QtGui.QMessageBox.Ok)
				DEBUG.append(6)
				return


			ARGS = {'subject': subject,
				    'content': content,
				    'author': qshot.LoggedInUser.name.capitalize(),
##			        'linked_entity': self.linked_entity['id'],
				    'auto_create_tasks': True,
				    'commit': False}
			DEBUG.append(7)

			# Get status, type, step from gui combo/radioButtons
			# These widgets are only visible when creating new notes
			if gui.type_sticky.isChecked():
				ARGS['type'] = 'sticky'
			elif gui.type_info.isChecked():
				ARGS['type'] = 'comment'
			else:
				ARGS['type'] = 'todo'
			DEBUG.append(8)

			# Set ARGS['assets/shots/tasks']
# 3.0 DIFF, DONT KNOW WHAT IT WAS FOR
##			if self.linked_entity['entity_type']:
##				ARGS['shots'] = [self.linked_entity['shot']]
##			else:
			ARGS[self.linked_entity['entity_type'].lower()+'s'] = [self.linked_entity]
			DEBUG.append(9)
##			if self.linked_entity['entity_type'] == 'Asset':
##				ARGS['assets'] = [self.linked_entity]
##			elif self.linked_entity['entity_type'] == 'Shot':
##				ARGS['shots'] = [self.linked_entity]
##			elif self.linked_entity['entity_type'] == 'Task':
##				ARGS['tasks'] = [self.linked_entity]

			step = gui.step_combo.get_value()
			DEBUG.append(10)
			if step:
				ARGS['step'] = step['code']

			import qshot.api.note as api_note
			DEBUG.append(11)
			note = api_note.create(**ARGS)
			DEBUG.append(12)

			# hide reply box
			gui.frame_add_reply.hide()
			DEBUG.append(13)

		if not self.DEMO:
			m.Note.commit()
			DEBUG.append(14)
		if CONFIG.SET_FOCUS_NOTE_GRID:
			self.DADDY.set_focus_to_grid()
		DEBUG.append(15)

		# Usually we always load the saved note, but if user is leaving...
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

		self._reload_grid_after_save(creating_new, note, step)
		DEBUG.append(16)
		#self.signal
		self.set_create_note_mode(False, hide_reply_boxes=True)
		DEBUG.append(17)


	def _reload_grid_after_save(self, creating_new, note, step):
		"""
		Renamed from NOTEEDIT_reload_grid_after_save

		Add the note that was created to those displayed
		TODO: Should use standardized inject method"""
		self.__debug('')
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

##		if self.is_note_page or self.config_page['page_type']=='Note':
##		 reload notes in main grid
##		self.DADDY.GRID.reload()
##		self.signal_note_saved.emit([note.id], '_reload_grid_after_save')
##	else:
##			 reload notes sin Note Panel's grid
##			if self.config_page['page_type']=='Note':
##				self.signal_request_parentgrid_reload.emit(note.id)
##			else:
		self.DADDY.GRID.load_notes(current_notes, select_row=False)
		if not self.JUST_SHUT_THE_FUCK_UP:
			self.DADDY.GRID.select_rows_by_id([note.id])

		if creating_new and not note.step:
##			if show_error_messages:
			show_popup_message(self, 'step', 'Warning: Pipeline step (task) not set')
##			if not self.JUST_SHUT_THE_FUCK_UP:
			def highlightStepButton():
				self.gui.step_button.setFlat(True)
				self.gui.step_button.setStyleSheet('')
				self.gui.step_button.parent().setStyleSheet('')


			# cant get highlight to show on stepButton. Verry annoying
##			self.gui.step_button.setIcon(qicons.balls.red.QIcon)
##			self.gui.step_button.parent().setStyleSheet('background-color:darkMagenta;')
			self.gui.step_button.setFlat(False)
			self.gui.step_button.setStyleSheet(('background-color: rgb(1,222,0);'
			                                    'border: 1px solid red;'))
			QtCore.QTimer.singleShot(4000, highlightStepButton)

			# highlight new rows
			rows = self.DADDY.GRID.view().getRows()
			for row in self.DADDY.GRID.view().getRows():
				#try:
				if row.internalPointer().getCell('id').get('value')==note.id:
					self.DADDY.GRID.data().highlightRows([row])
				#except AttributeError as err:
				#	print repr(err),'02e02i92'


		if step not in (None, -1):
			# hide step warning if it happens to be showing
			if self.popups['step'] and self.popups['step'].text()=='Warning: Pipeline step (task) not set':
				self.popups['step'].hide()
				self.popups['step'].deleteLater()
				self.popups['step'] = None
		self.load_note_in_form(note.extract())

	def save_reply(self):
		"""Renamed from NOTEEDIT_save_reply"""

		self.__debug('')
		self.set_mode('view', False)
		current_node_id = self._note_values['id']
		reply_text = self.gui.add_reply_textedit.toPlainText()
		if not reply_text:
			#raise Exception('fisk i farta')
			return

		def do_save(note_id, reply_text):
			"""Renamed from DATA_save_reply"""
			reply = m.Reply(code = str(dt.datetime.now()),
			                content = reply_text,
			                author = qshot.LoggedInUser.name.capitalize())

			note = find_note(m.Note.id==note_id)
			note.replies.append(reply)
			reply.commit()
			return reply.id
		reply_id = do_save(self._note_values['id'], reply_text)

		self.signal_request_reload.emit(current_node_id)

		# dont think this does anything
		self.signal_reply_saved.emit(self._note_values['id'],
		                             reply_id, 'NOTEEDIT_save_reply')

		scroll = self.verticalScrollBar()
		scroll.setSliderPosition(scroll.maximum())

		self.send_reply_mail(reply_text, reply_id)


		if CONFIG.SET_FOCUS_NOTE_GRID:
			self.DADDY.set_focus_to_grid()

	def send_reply_mail(self, reply_text, reply_id):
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
		self.__debug('')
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
					self._add_picturebox(i)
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

		self.shitty_height_hack()


	def _on_received_drop(self, path):
		"""Renamed from DATA_save_dropped_attachment"""
		self.__debug('')
		if not self._note_values or not self._note_values['id']:
			QtGui.QMessageBox.information(self, 'Note not saved',
				                          'Notes must be saved before images can be added to them',
				                          QtGui.QMessageBox.Ok)
			return

		note_id = self._note_values['id']
		if not notepanel_scratch.filepath_unicode_check(self, path):
			return

		self.setCursor(Qt.BusyCursor)

		note = find_note(m.Note.id==note_id)

		attachment = note.attachment or []
		if attachment: # if note has existing attachments, add this one to the list
			if isinstance(attachment, basestring):
				attachment = eval(attachment)

		for i, attach in enumerate(attachment):
			if Path(attach[0]['thumbnail_origin']).exists():
				if Path(path).same(attach[0]['thumbnail_origin']):
					print 'Image already added:',path

		thumb = shame.thumbnail_route_saves_hackbang('note_dropped_attachment',
			                                         note, self, path)

		attachment.append([thumb])
		note.attachment = str(attachment)
		note.commit()

		self.signal_request_reload.emit(note_id)
		self.setCursor(Qt.ArrowCursor)

	def save_annotated_image(self, scribbleWindow, attachment):
		"""Renamed from NOTEEDIT_save_annotated_image"""
		self.__debug('')
		# Each note may have multiple attachments; match the one we've annotated by
		# filename. Each attachment is a list, starting with the original, followed
		# by each annotated version. When we find the matching attachment, we
		# append it to the end of the list
		self.setCursor(Qt.BusyCursor)
		note_id = self._note_values['id']
		note = find_note(m.Note.id==note_id)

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


##		import qshot.gui.thumbnail.thumbnail as thumbnail
##		reloax(thumbnail)
##		thumb = thumbnail.save_thumbnail(self, 'Note', note_id, path,
##		                                 fit='none', fancy_return=True)
##		thumbfile, sourcename = Path(thumb['thumbnail']), Path(thumb['source']).stem
##		thumbfile_modified = thumbfile.modified()
##		new_name = ('%s_%s.%s' % (sourcename, thumbfile_modified, thumbfile.ext[1:]))
##		import qshot.lib.helpers as h
##		new_name = h.str_safe(new_name)
##		thumbfile_new_name = thumbfile.parent / new_name

		thumb = shame.thumbnail_route_saves_hackbang('note_annotated_attachment',
			                                         note, self, path)

		thumb['annotated'] = True
##		    'annotated':       True,
##		    #'original_source': str(self.THUMBNAIL['source']),
##		    #'source':          attachment[0]['source'],
##		    #'source_date':     attachment[0]['source_date'],
##		    #'path':            path.str,
##		    #'ext':             source.ext,
##		    'thumbnail_path':  thumbfile_new_name,
##		    'thumbnail_sizes': [320],
##		    'entity_type':     'Note',
##		    'id':              note_id,
##		    #'source_date':     source.modified().str,
##		    'created_at':      dt.datetime.now(),
##		    #'source_size':     thumb['source_size'],
##		    'thumbnail_size':  thumb['thumbnail_size']
##		}
		attachment.append(thumb)
		note.attachment = str(all_attachments)
		note.commit()

		self.signal_request_reload.emit(note_id)
		self.setCursor(Qt.ArrowCursor)


	def delete_attachment(self, attachment):
		self.setCursor(Qt.BusyCursor)
		note_id = self._note_values['id']
		api_note.modify_attachments(note_id, attachment, delete=True)
		self.signal_request_reload.emit(note_id)
		self.setCursor(Qt.ArrowCursor)


	def revert_annotations(self, attachment):
		self.setCursor(Qt.BusyCursor)
		note_id = self._note_values['id']
		api_note.modify_attachments(note_id, attachment, remove_annotations=True)
		self.signal_request_reload.emit(note_id)
		self.setCursor(Qt.ArrowCursor)


	def screenGrab(self, *x):
		"""Renamed from NOTEEDIT_screenGrab"""
		self.__debug('')
		def callback(slef, what, path):
			slef._on_received_drop(path)

		import qshot.qt.tank.thumbnail_widget as tankthumb
		self.tankthumb = tankthumb.main(None,
			                            callback=lambda what, path: callback(self, what, path),
			                            noteButton=True)


	def __misc(): pass


	def is_writing_note(self):
		dirty = self.is_dirty()
##		if not dirty and self.gui.button_save.isVisible():
##			raise Exception('not dirty and button_save.isVisible')
		return dirty

	def is_writing_reply(self):
		return self.gui.frame_add_reply.isVisible()


	def __shit():pass

	def shitty_height_hack(self):
		self.__debug('')
		textedit_height = (self.box.gui.f_subject.height()
	                       + self.box.gui.f_content.height())

		image_heights = 0
		for box in self.picture_boxes:
			if box.isVisible():
				image_heights += box.height()

		margin = 40
		self.gui._row4_noteTextWidgets.setFixedHeight(
	                                      textedit_height + image_heights + margin)
"""
def __NOTEEDIT_cancel_create_note(self):
	qth.setValue(self.gui.f_subject, '', True)
	qth.setValue(self.gui.f_content, '', True)
	if self._last_shown_note_values:
		# TODO: Also select grid bang
		self.load_note_in_form(self._last_shown_note_values)
	else:
		self.hide()
	self.set_create_note_mode(False)
	if CONFIG.SET_FOCUS_NOTE_GRID:
		self.DADDY.set_focus_to_grid()


def __NOTEEDIT_is_writing_reply(self):
	return self.gui.frame_add_reply.isVisible()


def __on_double_clicked(self, parent, view, index):
	current_selection = self.get_selected_entities()
	if str(current_selection[0]['format']) in ('movie, document'):
		os.startfile(current_selection[0]['path'])
		return

	if current_selection[0]['format'] == 'imseq':
		import qconfig.environment as qenv
		rv = qenv.get_rv()
		import subprocess
		subprocess.Popen('"%s" "%s"' % (rv, current_selection[0]['path']))
		return

	images, startAt = [], 0
	for i, row in enumerate(self.GRID.ENTITY_LIST2):
		img = row['path']
		if Path(img).filetype != 'image':
			continue
		if img==current_selection:
			startAt = i
		images.append(img)

##	IMAGEVIEWER_do_load_shitbang(self, startAt, images)
def __load_imageViewer(self, images, startAt):
	if not self.imageViewer:
		import qshot.qt.imageviewer as imageviewer

		self.imageViewer = imageviewer.MainWindow(None, images, startAt,
		                                          closeOnEscapePressed=True)
		self.imageViewer.show()
	else:
##		self.imageViewer.jumpTo(startAt)
		self.imageViewer.images = images
		self.imageViewer.startAt = startAt
		self.imageViewer.jumpTo(startAt)
		self.imageViewer.raise_()
		self.imageViewer._imageViewer.fitToWindow(force=True)
		self.imageViewer.show()

def IMAGEVIEWER_do_load_shitbang(self, startAt, images):
	LOG('')
	""Note: Just setting self.imageViewer=None after closing caused crashing. So we
	preserve the existing widget for reuse""

	if not self.imageViewer:
		import qshot.qt.imageviewer as imageviewer

		self.imageViewer = imageviewer.MainWindow(None, images, startAt,
		                                          closeOnEscapePressed=True)
		self.imageViewer.show()
	else:
##		self.imageViewer.jumpTo(startAt)
		self.imageViewer.images = images
		self.imageViewer.startAt = startAt
		self.imageViewer.jumpTo(startAt)
		self.imageViewer.raise_()
		self.imageViewer._imageViewer.fitToWindow(force=True)
		self.imageViewer.show()


"""

def show_popup_message(self, what, lines, timeout=4000, move_to=None):
	#LOG('')
	from qshot.qt.gpl.message import PopupMessageWidget
	popup = self.popups[what]
##	if what=='subject_length':
##		popup
	if popup:
		# todo: reset timer instead of hiding
		popup.hide()
		popup.deleteLater()

	if isinstance(lines, basestring):
		lines = [lines]

	self.popups[what] = PopupMessageWidget(self)
	self.popups[what].showMessage('<br>'.join(lines), timeout=timeout)

	pos_x = (self.width()/2) - (self.popups[what].width()/2)
	pos_y = self.height() - (self.popups[what].width()/2)

	if move_to:
		self.popups[what].updatePosition(QtCore.QPoint(move_to.x(), move_to.y() + move_to.height()+10))
	else:
		self.popups[what].updatePosition(QtCore.QPoint(pos_x, 0))
	return self.popups[what]