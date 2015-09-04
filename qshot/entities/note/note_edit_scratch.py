#!/usr/bin/python
# -*- coding: utf-8-*-
33
import os
import datetime
import datetime as dt
import qshot
from qshot.qt import QtCore, QtGui,Qt
import qshot.icons2 as qicons
from qshot import Path
import qshot.sql.helpers as sqh
import qshot.sql.model as m
import qshot.config as CONFIG
Note, Reply = m.Note, m.Reply

import qshot.qt.qthelpers as qth
from qshot.entities.note.page.note_columns import _ICONS
import qshot.config_tasks as config_tasks

import qshot.entities.note.note_widgets as note_widgets
import qshot.entities.note.note_widgets_scratch as widget_scratch


from qshot.loggers import get_logname, register_logger
_logger = register_logger(get_logname(__file__))
LOG = _logger.debug
INFO = LOG
CRITICAL = _logger.critical
WARN = _logger.warn

STYLESHEET_BORDER = 1
SET_STATUS = CONFIG.IS_DEV
SHOW_RECIPIENTS = False

def NOTEEDIT_screenGrab(self):
	LOG('')
	def callback(slef, what, path):
		slef._on_received_drop(path)

	import qshot.qt.tank.thumbnail_widget as tankthumb
	self.tankthumb = tankthumb.main(None,
	                                callback=lambda what, path: callback(self, what, path),
	                                noteButton=True)


def find_note(*args, **kwargs):
	LOG('')
	return m.Note.find_one(*args, **kwargs)

def DATA_save_dropped_attachment(self, path):
	LOG('')
	if not self._note_values or not self._note_values['id']:
		QtGui.QMessageBox.information(self, 'Note not saved',
		                              'Notes must be saved before images can be added to them',
		                              QtGui.QMessageBox.Ok)
		return

	note_id = self._note_values['id']
	if not filepath_unicode_check(self, path):
		return

	self.setCursor(Qt.BusyCursor)

	note = find_note(m.Note.id==note_id)

	attachment = note.attachment or []
	if attachment:
		if isinstance(attachment, basestring):
			attachment = eval(attachment)

	for i, attach in enumerate(attachment):
		if Path(attach[0]['thumbnail_origin']).exists():
			if Path(path).same(attach[0]['thumbnail_origin']):
				print 'Image already added:',path

	thumb = save_thumbnail(note_id, self, path)

	attachment.append([thumb])
	note.attachment = str(attachment)
	note.commit()

	self.signal_request_reload.emit(note_id)
	self.setCursor(Qt.ArrowCursor)


def save_thumbnail(note_id, self, path):
	LOG('')
	import qshot.gui.thumbnail.thumbnail as thumbnail
	reload(thumbnail)
	thumb = thumbnail.save_thumbnail(self, 'Note', note_id, path,
	                                 fit='none', fancy_return=True,
	                                 save_to_database = False)

	# copy sourcefile
	# todo: handle cases where sourcefiles have same stem
	source_copy = thumbnail.copy_source_image('Note', note_id,
	                                          thumb['thumbnail_origin'])
	thumb['thumbnail_source'] = str(source_copy).replace('//','/')

	# hacky rename thumbnail - fix in thumbnail function
##	if 'thumbnail_path' in thumb:
	thumbfile = Path(thumb['thumbnail_path'])
	sourcename = Path(thumb['thumbnail_source']).stem
##	else:
##		thumbfile, sourcename = Path(thumb['thumbnail']), Path(thumb['source']).stem

	thumbfile_modified = thumbfile.modified()
	new_name = ('%s_%s.%s' % (sourcename, thumbfile_modified, thumbfile.ext[1:]))
	import qshot.lib.helpers as h
	new_name = h.str_safe(new_name)
	thumbfile_new_name = thumbfile.parent / new_name

	if thumbfile_new_name.exists():
		try:
			thumbfile_new_name.delete()
		except Exception as err:
			print err
	try:
		thumbfile.rename(thumbfile_new_name)
		thumb['thumbnail_path'] = thumbfile_new_name
	except Exception as err:
		print err
	return thumb


def filepath_unicode_check(self, path):
	LOG('')
	try:
		str(path)
	except:
		if any([x in path.lower() for x in (u'æ',u'ø',u'å')]):
			message =  u'The imågæ ør følder påth cøntåins illægål chåråctærs'
		else:
			message =  (u'The image or folder path contains illegal characters.<br>'
			            'Only use A to Z, underscore, hyphen and numbers')

		try:
			chars = []
			for x in path:
				try:
					str(x)
					chars.append(x)
				except:
					chars.append(u'<font color=orange>%s</font>'%x)
			message += '<br><br>' + ''.join(chars)
		except:
			pass

		QtGui.QMessageBox.critical(self, "You KNOW that's not allowed!",
	                               message, QtGui.QMessageBox.Ok)
		return False
	return True



def NOTEEDIT_load_note_in_form(self, note):
	LOG('')
##	self.hide()
	if 'project' in note and note['project']['status'].lower()!='active':
		INFO('   Project is inactive; disable form')
		self.setDisabled(True)
	elif note['closed']:
		INFO('   Note is closed; disable form')
		self.setDisabled(True)
	else:
		if not self.isEnabled():
			INFO('   Note is open; enable form')
		self.setEnabled(True)

	# Usually, content field height is set dynamically by ``contentsChanged``
	# signal, but wait until done while loading, as we need to refresh in order
	# to figure out height correctly
	self.gui.f_content.hide()
	self.gui.f_subject.hide()
##	self.gui.f_content.blockSignals(True)
##	self.gui.f_content._autoFitHeight = False # wtf

	if note.get('reply_count') and 'replies' not in note:
		reply_count = note['reply_count']
		note = find_note(m.Note.id==note['id'],
		                       joinedload=['replies'])
		note = note.extract()
		note['reply_count'] = reply_count
	WARN('')
##	self.check_for_unsaved_changes()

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

##	# get that goddamn textbox to set its height properly

	icon_type, icon_status, icon_step = None, None, None
	if note:
		icon_type = _ICONS['type'].get(note['type'])
		icon_status = _ICONS['status'].get(note['status'])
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

##	if icon_step:
##		self.gui.step_button.setIcon(icon_step.getQIcon())
##	else:
##		self.gui.step_button.setIcon(QtGui.QIcon())
	widget_scratch.STEP_MENU_refresh(self, note)

	if note.get('replies'):
		self.load_replies(note['replies'])
	else:
		for box in self.reply_boxes:
			box.hide()
##		self.gui.separator1.hide()
##		self.gui.separator2.hide()

	self.gui.f_subject.CREATING_NOTE_HACK = False
##	self.gui.f_subject.fitHeight()
##	self.gui.f_content.fitHeight()

	self.NOTEEDIT_set_mode('view', True)

	NOTEEDIT_load_images(note, self)
##	self._setup_user_menu(note)

	self.gui.f_content.show()
	self.gui.f_subject.show()

	self.gui.f_content._autoFitHeight = True # wtf
	self.gui.f_content.fitHeight()
	self.gui.f_content.blockSignals(False)



def NOTEEDIT_load_images(note, self):
	LOG('')
	for box in self.picture_boxes:
		box.hide()

	if note['attachment']:
		if isinstance(note['attachment'], basestring):
			note['attachment'] = eval(note['attachment'])

		for i, attached in enumerate(note['attachment']):
			if i == len(self.picture_boxes):
				self._add_picturebox()
			button = self.picture_boxes[i]
			#print i, Path(attached[-1]['thumbnail_path']).exists(), str(button).split(' ')[-1][:-1], attached[-1]['thumbnail_path']
			pixmap = QtGui.QPixmap(attached[-1]['thumbnail_path'])
			button.THUMBNAIL = attached
			button.THUMBNAILSSSS = note['attachment']
			button.PIXMAP = pixmap
			button.resizeThumbnail()
			button.setIcon(QtGui.QIcon(pixmap))
			button.show()
	shitty_height_hack(self)


def set_create_note_mode(self, on_off, hide_reply_boxes=False):
	LOG('')
	gui = self.gui

	self.creating_note = on_off
	self.state = ('read','create_note')[on_off]
	self.gui.f_subject.CREATING_NOTE_HACK = on_off
	self.DADDY.openClose_buttonsWidget.setVisible(not on_off)

	if on_off:
		self.setEnabled(True)
		self.creating_something = 'note'
		self.show()
		self.clear(totally=False)
##		self._note_values = {}
		gui.f_subject.setFocus()
		if STYLESHEET_BORDER:
			gui.f_subject.setStyleSheet('border: 1px solid grey')
			gui.f_content.setStyleSheet('border: 1px solid grey')
		gui.verticalLayout.setSpacing(6)
		gui.f_task_id.setText(str(self.linked_entity['id']))
		self.DADDY.button_close_note.setVisible(False)

		document = self.gui.f_content.document()
		document.contentsChanged.connect(lambda: widget_scratch.TEXTEDIT_on_textedit_sizechange(gui.f_content))

		for pix in self.picture_boxes:
			pix.hide()
		shitty_height_hack(self)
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
		if STYLESHEET_BORDER:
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


	if CONFIG.COLOR_WIDGETS:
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
		self.DADDY.button_add_note.setVisible(not on_off)
		self.DADDY.button_tools.setVisible(not on_off)
	else:
		print 'no _set_show_closed_notes_visibility'

	if not SHOW_RECIPIENTS:
		for widget in (gui.to_button, gui.to_combo, gui.to_label):
			widget.hide()

	if hide_reply_boxes:
		for box in self.reply_boxes:
			box.hide()


def NOTEEDIT_save_note(self,
                       creating_new='WHAT THE FUCK',
                       type=-1,
                       status=-1,
                       step=-1):
	LOG('')
	gui = self.box.gui
##	field_with_focus = 'subject'
##	if gui.f_content.hasFocus():
##		field_with_focus = 'content'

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
##		if not creating_new:
##			creating_new # akk og ve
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
##		        'linked_entity': self.linked_entity['id'],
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
		ARGS[self.linked_entity['entity_type'].lower()+'s'] = [self.linked_entity]
		DEBUG.append(9)
##		if self.linked_entity['entity_type'] == 'Asset':
##			ARGS['assets'] = [self.linked_entity]
##		elif self.linked_entity['entity_type'] == 'Shot':
##			ARGS['shots'] = [self.linked_entity]
##		elif self.linked_entity['entity_type'] == 'Task':
##			ARGS['tasks'] = [self.linked_entity]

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
##	if inject:
##		note_data = note.extract()
##		self.DADDY.GRID.inject2([
##		    (note.id, 'subject', note.subject),
##		    (note.id, 'content', note.content),
##		    (note.id, 'step', note.step),
##		    (note.id, 'created_at', note.created_at),
##		    (note.id, 'author', note.author)])
##		return

##	if not refresh:
##		return

	NOTEEDIT_reload_grid_after_save(self, creating_new, note, step)
	DEBUG.append(16)
	#self.signal
	set_create_note_mode(self, False, hide_reply_boxes=True)
	DEBUG.append(17)


def NOTEEDIT_reload_grid_after_save(self, creating_new, note, step):
		"""Add the note that was created to those displayed
		TODO: Should use standardised inject method"""
		LOG('')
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
##		self.signal_note_saved.emit([note.id], 'NOTEEDIT_reload_grid_after_save')
##	else:
##			 reload notes sin Note Panel's grid
##			if self.config_page['page_type']=='Note':
##				self.signal_request_parentgrid_reload.emit(note.id)
##			else:
		self.DADDY.GRID.load(current_notes, select_row=False)
		if not self.JUST_SHUT_THE_FUCK_UP:
			self.DADDY.GRID.select_rows_by_id([note.id])

		if creating_new and not note.step:
##			if show_error_messages:
			show_popup_message(self, 'step', 'Warning: Pipeline step (task) not set')
##			if not self.JUST_SHUT_THE_FUCK_UP:
			self.gui.step_button.setStyleSheet('border: 1px solid red')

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
		NOTEEDIT_load_note_in_form(self, note.extract())

##def link_to_task(linked_type, note):
##	if linked_type=='Task':
##		return
##	elif linked_type=='Shot':
##		linked_entitities = [x.id for x in note.shots]
##	elif linked_type=='Asset':
##		linked_entitities = [x.id for x in note.assets]
##
##
##	if not note.step and linked_type != 'Task':
##		note.tasks = []
##	else:
##		link_attr = getattr(m.Task, '%s_id'%linked_type.lower())
##		tasks = m.Task.find(m.Task.link_type==linked_type,
##	                        link_attr.in_(linked_entitities),
##	                        m.Task.step==note.step)
##		if not tasks:
##			prinxt 'WARNING: No tasks exist for parent entity'
##		else:
##			note.tasks = tasks
##	prinxt note.tasks
##	return note.tasks




def NOTEEDIT_revert_note(self):
	LOG('')
	self.load_note_in_form(self._note_values)
	NOTEEDIT_set_dirty(self)


def NOTEEDIT_cancel_create_note(self):
	LOG('')
	qth.setValue(self.gui.f_subject, '', True)
	qth.setValue(self.gui.f_content, '', True)
	if self._last_shown_note_values:
		# TODO: Also select grid bang
		self.load_note_in_form(self._last_shown_note_values)
	else:
		self.hide()
##	self.set_dirty()
##	self.DADDY.button_add_note.show()
	self.set_create_note_mode(False)
	if CONFIG.SET_FOCUS_NOTE_GRID:
		self.DADDY.set_focus_to_grid()



def add_reply(self):
	LOG('')
	self.NOTEEDIT_set_mode('add_reply', True)
	scroll = self.verticalScrollBar()
	self.gui.add_reply_textedit.setPlainText('')
	scroll.setSliderPosition(scroll.maximum())


def NOTEEDIT_reply_cancel(self):
	LOG('')
	self.NOTEEDIT_set_mode('view', False)


def NOTEEDIT_save_reply(self, creating_new=False, close=-1, delete=-1):
	LOG('')
	self.NOTEEDIT_set_mode('view', False)
	current_node_id = self._note_values['id']
	reply_text = self.gui.add_reply_textedit.toPlainText()
	if not reply_text:
		raise Exception('fisk i farta')

	reply_id = DATA_save_reply(self._note_values['id'], reply_text)
	self.signal_request_reload.emit(current_node_id)
	# dont think this does anything
	self.signal_reply_saved.emit(self._note_values['id'], reply_id, 'NOTEEDIT_save_reply')

	scroll = self.verticalScrollBar()
	scroll.setSliderPosition(scroll.maximum())
	if CONFIG.SET_FOCUS_NOTE_GRID:
		self.DADDY.set_focus_to_grid()

def DATA_save_reply(note_id, reply_text):
	LOG('')
	reply = Reply(code = str(dt.datetime.now()),
	              content = reply_text,
	              author = qshot.LoggedInUser.name.capitalize())

	note = find_note(m.Note.id==note_id)
	note.replies.append(reply)
	reply.commit()
	return reply.id



def NOTEEDIT_load_replies(self, replies):
	LOG('')
	if not replies:
		self.NOTEEDIT_set_mode('replies', False)
		return
	self.NOTEEDIT_set_mode('replies', True)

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
		widget_scratch.TEXTEDIT_on_textedit_sizechange(gui.f_content)


def _add_replybox(self):
	LOG('')
	import qshot.entities.note.ui.reply_ui as reply_ui
	replybox = QtGui.QWidget(self)
	replybox.gui = reply_ui.Ui_Form()
	replybox.gui.setupUi(replybox)
	self.box.gui.frame_replies.children()[0].addWidget(replybox)
	self.reply_boxes.append(replybox)

	replybox.gui.label.hide()
	replybox.gui.label_2.hide()
	replybox.gui.f_note_id.hide()
	replybox.gui.f_id.hide()

	if CONFIG.COLOR_WIDGETS:
		replybox.gui.verticalLayout.insertWidget(0, QtGui.QLabel('replyBox'))
		replybox.setStyleSheet('background-color:orange')


def NOTEEDIT_check_for_unsaved_changes(self, **kwargs):
	LOG('')
	if self.JUST_SHUT_THE_FUCK_UP:
		return
	if self.is_writing_note():
		self.is_writing_note()
		reply = QtGui.QMessageBox.question(self,
		                        'Unsaved changes',
		                        'Do you want to save your current note?',
		                        QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                        QtGui.QMessageBox.Yes)
		if reply==QtGui.QMessageBox.Yes:
##			self.DADDY.GRID.view().blockSignals(True)
			self.JUST_SHUT_THE_FUCK_UP = True
			self.save_note(select_note=False, **kwargs)

			# saving after something else is selected just turns into an endless mess
			# so just clear selection and force user to reselect whatevr note he just selected
##			self.DADDY.GRID.view().clearSelection()
			self.clear()
##			self.DADDY.GRID.view().blockSignals(False)
			self.box.clear()
			self.JUST_SHUT_THE_FUCK_UP = False
			return True




def NOTEEDIT_is_dirty(self):
	LOG('')
	if not self._note_values:
		return self.gui.f_subject.toPlainText() not in ('','{f_subject}')\
		       or self.gui.f_content.toPlainText() not in ('a\nb\nc\nd', '')

	def equal(a, b):
		if a in ('',None) and b in ('',None):
			return True
		return a == b

	if not equal(self.gui.f_subject.toPlainText(), self._note_values['subject'])\
	   or not equal(self.gui.f_content.toPlainText(), self._note_values['content']):
##		 print unicode error
##		 print self.gui.f_subject.toPlainText() , self._note_values['subject']
##		 print self.gui.f_content.toPlainText() , self._note_values['content']
		return True
	return False


def NOTEEDIT_set_dirty(self, force=False):
	LOG('')
	if self.creating_something=='note':
		return None
	dirty = force or self.is_dirty()
	if dirty:
		self.box.gui.noteSaveButtonsWidget.show()
		self.box.gui.button_save.show()
		self.box.gui.button_revert.show()
	else:
		self.box.gui.noteSaveButtonsWidget.hide()
		self.box.gui.button_save.hide()
		self.box.gui.button_revert.hide()


def NOTEEDIT_check_subject_text(self):
	"""clean up contents of subject line. Applies color warning when text is too long. I think"""
	LOG('')
	text = self.gui.f_subject.toPlainText() # stupid: make it QLineEdit
	if '\n' in text or '\t' in text or text.startswith(' '):
		text = text.replace('\n', ' ').replace('\t', ' ').replace('  ', ' ')

		textCursor = self.gui.f_subject.textCursor()
		textCursor_position = textCursor.position()
##		print 'textCursor_position', textCursor_position

		if text.startswith(' '):
			if textCursor_position==1:
				textCursor_position = 0
			text = text[1:]

		self.gui.f_subject.setPlainText(text)

		textCursor.setPosition(textCursor_position)#, QtGui.QTextCursor.KeepAnchor)
		self.gui.f_subject.setTextCursor(textCursor)

		return

	if len(text)>self.subject_max_length:
		self.gui.f_subject.setStyleSheet('color: red}')
		show_popup_message(self, 'subject_length_warning',
		                   "Subject line shouldn't be more than %i characters"%self.subject_max_length,
		                   timeout = 2000,
		                   move_to = self.gui.f_subject)
	else:
		self.gui.f_subject.setStyleSheet('')
		if self.popups['subject_length_warning']:
			self.popups['subject_length_warning'].hide()

def NOTEEDIT_is_writing_reply(self):
	LOG('')
	return self.gui.frame_add_reply.isVisible()


def NOTEEDIT_set_mode(self, what, state):
	LOG('')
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
##	self.gui.replySaveButtonsWidget.hide(add_reply)
##	self.gui.button_reply_save.hide()
##	self.gui.button_reply_cancel.hide()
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


def set_replyButtons_visiblity(self, on_off=False):
	LOG('')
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



def NOTEEDIT_clear(self, totally=True):
	LOG('')
##	if not self.JUST_SHUT_THE_FUCK_UP:
##		self.check_for_unsaved_changes()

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



def shitty_height_hack(self):
	LOG('')
	textedit_height = (self.box.gui.f_subject.height()
	                   + self.box.gui.f_content.height())

	image_heights = 0
	for box in self.picture_boxes:
		if box.isVisible():
			image_heights += box.height()

	margin = 40
	self.box.gui.frame_edit_note.setFixedHeight(
	                                  textedit_height + image_heights + margin)


def _on_double_clicked(self, parent, view, index):
	#if not self.imageViewer:
	LOG('')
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

##	widget_scratch.IMAGEVIEWER_do_load_shitbang(self, startAt, images)
def _load_imageViewer(self, images, startAt):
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


# which - the new annotated attachment thumbnail thing
def NOTEEDIT_save_annotated_image(self, scribbleWindow, which):
	LOG('')
	# Each note may have multiple attachments; match the one we've annotated by
	# filename. Each attachment is a list, starting with the original, followd
	# by each annotated version. When we find the matching attachment, we
	# append it to the end of the list

	self.setCursor(Qt.BusyCursor)
	note_id = self._note_values['id']
	note = find_note(m.Note.id==note_id)
	attachments = eval(note.attachment)
	attachment = None
	for attached in attachments:
		if which[0]['thumbnail_source'] == attached[0]['thumbnail_source']:
			attachment = attached
	if not attachment:
		self.setCursor(Qt.ArrowCursor)
		raise Exception('dkslkdlsdlk')



##	if isinstance(self._note_values['attachment'], basestring):
##		attachment = eval(self._note_values['attachment'])
##	else:
##	if not filepath_unicode_check(self, path):
##		return
##	self.setCursor(Qt.BusyCursor)

##	#thumbnail_%i.png|320
##	#thumb = thumb.split('|')[0]# % 320
####	{
####		    'thumb_template': thumb_tpl,
####		    'source': source,
####		    'thumbnail': target,
####		    'width': width,
####		    'height': height
####		}
##

##attachment = self._note_values['attachment']
	# save the attachment
	path = Path('S:/pipeline/qshot_storage/attachments/Note/%i/%s_annotated.png' \
	            % (note_id, Path(attachment[0]['thumbnail_path']).stem))
	path = Path('C:/qvisten_pipeline/Note/%i/%s_annotated.png' \
	            % (note_id, Path(attachment[0]['thumbnail_path']).stem))
	path.parent.mkdir()
	scribbleWindow.scribbleArea.saveImage(path, 'png')


##	import qshot.gui.thumbnail.thumbnail as thumbnail
##	reloax(thumbnail)
##	thumb = thumbnail.save_thumbnail(self, 'Note', note_id, path,
##	                                 fit='none', fancy_return=True)
##	thumbfile, sourcename = Path(thumb['thumbnail']), Path(thumb['source']).stem
##	thumbfile_modified = thumbfile.modified()
##	new_name = ('%s_%s.%s' % (sourcename, thumbfile_modified, thumbfile.ext[1:]))
##	import qshot.lib.helpers as h
##	new_name = h.str_safe(new_name)
##	thumbfile_new_name = thumbfile.parent / new_name

	thumb = save_thumbnail(note_id, self, path)

	thumb['annotated'] = True
##	    'annotated':       True,
##	    #'original_source': str(self.THUMBNAIL['source']),
##	    #'source':          attachment[0]['source'],
##	    #'source_date':     attachment[0]['source_date'],
##	    #'path':            path.str,
##	    #'ext':             source.ext,
##	    'thumbnail_path':  thumbfile_new_name,
##	    'thumbnail_sizes': [320],
##	    'entity_type':     'Note',
##	    'id':              note_id,
##	    #'source_date':     source.modified().str,
##	    'created_at':      dt.datetime.now(),
##	    #'source_size':     thumb['source_size'],
##	    'thumbnail_size':  thumb['thumbnail_size']
##	}
	attachment.append(thumb)
	note.attachment = str(attachments)
	note.commit()

	self.signal_request_reload.emit(note_id)
	self.setCursor(Qt.ArrowCursor)


def NOTEEDIT_delete_attachment(self, delete_attachment):
	LOG('')
	# Each note may have multiple attachments; match the one we've annotated by
	# filename. Each attachment is a list, starting with the original, followd
	# by each annotated version. When we find the matching attachment, we
	# append it to the end of the list

	self.setCursor(Qt.BusyCursor)
	note_id = self._note_values['id']
	note = find_note(m.Note.id==note_id)

	edited_attachments = eval(note.attachment)
	edited_attachments = []
	delete = delete_attachment[0]['thumbnail_path']
	for existing_attach in edited_attachments:
		if existing_attach[0]['thumbnail_path'] != delete:
			edited_attachments.append(existing_attach)
	else:
		edited_attachments

##	attachments = attachments = dict((str(x[0]['thumbnail_path']), x) for x in attachments)
##	attachments.pop(str(attachment[0]['thumbnail_path']))

##	for attached in attachments:
##		if which[0]['thumbnail_source'] == attached[0]['thumbnail_source']:
##			attachment = attached
##	if not attachment:
##		self.setCursor(Qt.ArrowCursor)
##		raise Exception('dkslkdlsdlk')
##
##	# save the attachment
##	path = Path('S:/pipeline/qshot_storage/attachments/Note/%i/%s_annotated.png' \
##	            % (note_id, Path(attachment[0]['thumbnail_path']).stem))
##	path = Path('C:/qvisten_pipeline/Note/%i/%s_annotated.png' \
##	            % (note_id, Path(attachment[0]['thumbnail_path']).stem))
##	path.parent.mkdir()
##	scribbleWindow.scribbleArea.saveImage(path, 'png')
##
##	thumb = save_thumbnail(note_id, self, path)
##
##	thumb['annotated'] = True
##
##	attachment.append(thumb)
	note.attachment = str(edited_attachments)
	note.commit()

	self.signal_request_reload.emit(note_id)
	self.setCursor(Qt.ArrowCursor)

def show_popup_message(self, what, lines, timeout=4000, move_to=None):
	LOG('')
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