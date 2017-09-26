#!/usr/bin/python
# -*- coding: utf-8-*-

from datetime import datetime
import weakref

import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.icons2 as qicons2
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.entities.user.find as user_find
from qshot.gui.pages.page_layout import _DEBUG_COLORS, _DEBUG
import qshot.api.note as api_note
import qshot.entities.note.note_edit_scratch as scratch
import qshot.entities.note.note_widgets as note_widgets
import qshot.entities.note.note_widgets_scratch as widget_scratch
import qshot.lib.debug

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)

RELOAD = CONFIG.debug['reload_notes']
SET_STATUS = False
SHOW_RECIPIENTS = False


def _hideEvent_(class_, slef, event):
	# Silly debug hack
	if class_ is None:
		class_ = slef.__class__
	event.ignore()
##	super(class_, slef).hideEvent(event)


class NoteEditArea(QtGui.QScrollArea):
	__debug = register_logger(_LOGNAME+'.NoteEditArea').debug

	subject_max_length = 40

	signal_request_reload = QtCore.Signal(int)
##	signal _note_saved = QtCore.Signal(list, str)
##	signal _note_closed = QtCore.Signal(list, str)
##	signal _note_opened = QtCore.Signal(list, str)
	signal_reply_saved = QtCore.Signal(int, int, str)

	def __init__(self, parent, config_page, daddy, DEMO=False):
		super(NoteEditArea, self).__init__(parent)
		self.setObjectName('NoteEditArea')

		self.__debug('')

		self.box = box = self
		self.DADDY = daddy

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

		if CONFIG.NOTE_HORIZONTAL:
			import qshot.entities.note.ui.noteEditor_horizontal_ui as ui
			self.gui = gui = ui.Ui_Form()
		else:
			import qshot.entities.note.ui.note2_ui as ui # avoid cirtcular
			self.gui = gui = ui.Ui_ScrollArea()
		gui.setupUi(box)
		box.gui = gui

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

		gui.frame_edit_note.receivedDrop.connect(self._on_received_drop)
		gui.frame_edit_note.hideEvent = lambda e: _hideEvent_(None, gui.frame_edit_note, e)


		gui.frame_edit_note.hide()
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
		gui.button_screenGrab.setIcon(qicons2.film.camera_negative.getQIcon())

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
		gui.button_tools.setMenu(menu)
		gui.button_tools.setFlat(True)
		#gui.button_tools.setStyleSheet('QPushButton::menu-indicator{ image: url(:ice.png);}')
		#gui.button_tools.setIcon(qicons2.actions.copy.getQIcon())
		gui.button_tools.setIcon(qicons2.actions.hammer_wrench.getQIcon())
		gui.button_tools.hide()

		gui.button_save.clicked[bool].connect(lambda x: self.save_note())
		gui.button_revert.clicked[bool].connect(lambda x: self.revert_note())
		gui.button_cancel.clicked[bool].connect(lambda x: self.cancel_create_note())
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
		    lambda x,y: scratch.shitty_height_hack(self))

		self._monkeypatch(self.gui.f_content, self.gui.f_subject)
		self._emailer = Emailer(self)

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
			self.gui.scrollAreaWidgetContents.layout().insertWidget(0, debugLabel)
			debugLabel.setStyleSheet('background-color:lightGray;color:darkMagenta;')
		if _DEBUG_COLORS:
			self.gui.scrollAreaWidgetContents.setStyleSheet('background-color:darkMagenta;')


	def __gui(): pass

	def copy_note(self):
		import socket
		alvaro = socket.gethostname().lower() in ('sm01', 'stasjon70')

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

			scratch.m.Note.commit()
			debughack.append(5); DEBUG['paste_note']=locals()

			step = ''
			if hasattr(self, '_copied_note'):
				step = self._copied_note['step']
			scratch.NOTEEDIT_reload_grid_after_save(self, True, note, step)
			debughack.append(6); DEBUG['paste_note']=locals()

			if attachments:
				for att in attachments:
					path = att[-1]['thumbnail_source']
					scratch.DATA_save_dropped_attachment(self, path)
					debughack.append(7); DEBUG['paste_note']=locals()

			scratch.set_create_note_mode(self, False, hide_reply_boxes=True)
			debughack.append(8); DEBUG['paste_note']=locals()

		try:
			do_it()
		except Exception as err:
			qshot.lib.debug.show_stacktrace(self, err)

##			('old_name',     ['Old Name','Metadata'][projectname=='knutsen'], 'str',  True,
##		                                             {'visible': projectname=='solan2'}),




	def set_create_note_mode(self, on_off):
		if RELOAD:reload(scratch)
		scratch.set_create_note_mode(self, on_off)


	def _monkeypatch(self, *textedits):
		self.__debug('')
		for textedit in textedits:
			textedit.CREATING_NOTE_HACK = False
			textedit.textChanged.connect(lambda: scratch.NOTEEDIT_set_dirty(self))

		def check_subject_text():
			scratch.NOTEEDIT_check_subject_text(self)

		self.gui.f_subject.textChanged.connect(check_subject_text)


	def _refresh_step_combo(self, entity):
		if self.config_page['page_type'] == 'Ticket':
			return
		import qshot.config_tasks as config_tasks
		entity_type = entity['entity_type']
		if entity_type=='Cut': # 2.37 CutPage
			entity_type = 'Shot'
		projectname = entity['project']['code']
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


	def NOTEEDIT_set_mode(self, what, state):
		if RELOAD:reload(scratch)
		scratch.NOTEEDIT_set_mode(self, what, state)


	def __load(): pass


	def load_note_in_form(self, note):
		if RELOAD:reload(scratch)
		scratch.NOTEEDIT_load_note_in_form(self, note)

	def load_note_in_form(self, note):
		if RELOAD:reload(scratch)
		## always clear before loading next note, so we can save any changes in time
		##scratch.NOTEEDIT_clear(self)
		self.gui._row7_sendMail.hide()
		scratch.NOTEEDIT_load_note_in_form(self, note)

	def load_replies(self, replies):
		if RELOAD:reload(scratch)
		scratch.NOTEEDIT_load_replies(self, replies)

	def is_dirty(self):
		if RELOAD:reload(scratch)
		return scratch.NOTEEDIT_is_dirty(self)

	def set_dirty(self):
		if RELOAD:reload(scratch)
		return scratch.NOTEEDIT_set_dirty(self)

	def clear(self, totally=True):
		if RELOAD:reload(scratch)
		return scratch.NOTEEDIT_clear(self, totally)

	def _on_received_drop(self, path):
		if RELOAD:reload(scratch)
		return scratch.DATA_save_dropped_attachment(self, path)


	def check_for_unsaved_changes(self, **kwargs):
		if RELOAD:reload(scratch)
		return scratch.NOTEEDIT_check_for_unsaved_changes(self, **kwargs)

	def __create(): pass

	def add_note(self):
##		self.set_create_note_mode(True)
		if RELOAD:reload(scratch)
		scratch.set_create_note_mode(self, True)

	def add_reply(self):
		if RELOAD:reload(scratch)
		scratch.add_reply(self)

	def cancel_add_reply(self):
		if RELOAD:reload(scratch)
		scratch.NOTEEDIT_reply_cancel(self)

	def __save(): pass

	def save_note(self, **kwargs):
		if RELOAD:reload(scratch)
		return scratch.NOTEEDIT_save_note(self, creating_new=True)#, **kwargs)

	def save_reply(self):
		if RELOAD:reload(scratch)
		scratch.NOTEEDIT_save_reply(self)

	def save_annotated_image(self, scribbleWindow, attachment):
		if RELOAD:reload(scratch)
		scratch.NOTEEDIT_save_annotated_image(self, scribbleWindow, attachment)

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

	def revert_note(self):
		if RELOAD:reload(scratch)
		scratch.NOTEEDIT_revert_note(self)

	def cancel_create_note(self):
		if RELOAD:reload(scratch)
		scratch.NOTEEDIT_cancel_create_note(self)

	def __misc(): pass

	def screenGrab(self, *x):
		if RELOAD:reload(scratch)
		scratch.NOTEEDIT_screenGrab(self)


	def is_writing_note(self):
		dirty = self.is_dirty()
		if not dirty and self.gui.button_save.isVisible():
			print 'not dirty and self.gui.button_save.isVisible'
		return dirty

	def is_writing_reply(self):
		return self.gui.frame_add_reply.isVisible()


	def setDisabled(self, state):
		self.gui.widget.setDisabled(state)
		self.gui.noteSaveButtonsWidget.setDisabled(state)
		self.gui.noteCreateButtonsWidget.setDisabled(state)
		self.gui.replySaveButtonsWidget.setDisabled(state)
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
		# Add current user to list of recipients
		if qshot.LoggedInUser.user.shortname not in names:
			names.append(qshot.LoggedInUser.user.shortname)
		self.gui.email_recipients.setValue(names)
		#mail.send_note_mail(self._note_values)

	def sendMail(self):
		import qshot.api.mail as mail
		try:
			recipients = self.gui.email_recipients.getValue(error_level='crritical')
		except Exception as err:
			QtGui.QMessageBox.warning(self.parent,
				                       'Error', err.message,
			                           QtGui.QMessageBox.Ok)
			return

		if not recipients: # merge to notes
			QtGui.QMessageBox.critical(self.parent,
				                       'Error', 'Please add recipients',
				                       QtGui.QMessageBox.Ok)
			return

		self._sendingMail(True)
		self._restoreTimer = QtCore.QTimer.singleShot(5000, lambda: self._sendingMail(False))

		comment = self.gui.email_comment.text()
		obj = mail.send_note_mail(self.parent._note_values,
		                          recipients,
		                          qt_widget = self.parent,
	                              callback=lambda *x: self._onMailSent(obj),
		                          error_callback = lambda x: self._onMailSendError(x), # merge to notes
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

	def _onMailSendError(self, obj): # merge to notes
		self._sendingMail(False)
		QtGui.QMessageBox.critical(self.parent,
		                           'Error', repr(err),
		                           QtGui.QMessageBox.Ok)


if __name__=='__main__':
	import qshot.entities.note.note_sidepanel as panel
	panel._demo()