#!/usr/bin/python
# -*- coding: utf-8-*-

import os
import datetime
import datetime as dt
import qshot
from qshot.qt import QtCore, QtGui,Qt
import qshot.qt.icons as qicons
from qshot import Path
import qshot.sql.helpers as sqh
import qshot.sql.model as m
Note, Reply = m.Note, m.Reply

import qshot.qt.qthelpers as qth
from qshot.entities.note.page.note_columns import _ICONS

from qshot.loggers import get_logname, register_logger
_logger = register_logger(get_logname(__file__))
LOG = _logger.debug
CRITICAL = _logger.critical
WARN = _logger.warn
STYLESHEET_BORDER = 1
SET_STATUS = False
SHOW_RECIPIENTS = False


def DATA_save_dropped_attachment(self, path):
	LOG('')
	note_id = self._note_values['id']
	if not filepath_unicode_check(self, path):
		return

	self.setCursor(Qt.BusyCursor)

	note = Note.find_one(Note.id==note_id)

	attachment = note.attachment or []
	if attachment:
		if isinstance(attachment, basestring):
			attachment = eval(attachment)

	for i, attach in enumerate(attachment):
		if Path(attach[0]['thumbnail_source_origin']).exists():
			if Path(path).same(attach[0]['thumbnail_source_origin']):
				print 'Image already added:',path
				#self.setCursor(Qt.ArrowCursor)
				#return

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
	                                          thumb['thumbnail_source_origin'])
	thumb['thumbnail_source_path'] = str(source_copy).replace('//','/')

	# hacky rename thumbnail - fix in thumbnail function
	#if 'thumbnail_path' in thumb:
	thumbfile = Path(thumb['thumbnail_path'])
	sourcename = Path(thumb['thumbnail_source_path']).stem
	#else:
	#	thumbfile, sourcename = Path(thumb['thumbnail']), Path(thumb['source']).stem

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
	if note.get('reply_count') and 'replies' not in note:
		reply_count = note['reply_count']
		note = m.Note.find_one(m.Note.id==note['id'],
		                       joinedload=['replies'])
		note = note.extract()
		note['reply_count'] = reply_count
	WARN('')
	#self.check_for_unsaved_changes()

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
			qth.setValue(field, v, blockSignals=True)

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

	if icon_step:
		self.gui.step_button.setIcon(icon_step.getQIcon())
	else:
		self.gui.step_button.setIcon(QtGui.QIcon())

	# only todo notes have status for now
	if SET_STATUS:
		self.gui.button_status.setVisible(note['type'] == 'todo')


	if note.get('replies'):
		self.load_replies(note['replies'])
	else:
		for box in self.reply_boxes:
			box.hide()
##		self.gui.separator1.hide()
##		self.gui.separator2.hide()

	self.gui.f_subject.CREATING_NOTE_HACK = False
	self.gui.f_subject.fitHeight()
	self.gui.f_content.fitHeight()

	self.NOTEEDIT_set_mode('view', True)

	NOTEEDIT_load_images(note, self)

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
			print i, Path(attached[-1]['thumbnail_path']).exists(), str(button).split(' ')[-1][:-1], attached[-1]['thumbnail_path']
			pixmap = QtGui.QPixmap(attached[-1]['thumbnail_path'])
			button.THUMBNAIL = attached
			button.THUMBNAILSSSS = note['attachment']
			button.PIXMAP = pixmap
			button.resizeThumbnail()
			button.setIcon(QtGui.QIcon(pixmap))
			button.show()
	shitty_height_hack(self)


def set_create_note_mode(self, on_off):
	LOG('')
	gui = self.gui

	self.creating_note = on_off
	self.gui.f_subject.CREATING_NOTE_HACK = on_off
	self.gui.f_content.CREATING_NOTE_HACK = on_off

	if on_off:
		self.creating_something = 'note'
		self.show()
		self.clear(totally=False)
		#self._note_values = {}
		gui.f_subject.setFocus()
		if STYLESHEET_BORDER:
			gui.f_subject.setStyleSheet('border: 1px solid grey')
			gui.f_content.setStyleSheet('border: 1px solid grey')
		gui.verticalLayout.setSpacing(6)
		gui.f_task_id.setText(str(self.linked_entity['id']))
		self.DADDY.button_close_note.setVisible(False)

		document = self.gui.f_content.document()
		document.contentsChanged.connect(lambda: TEXTEDIT_on_textedit_sizechange(gui.f_content))

		for pix in self.picture_boxes:
			pix.hide()
		shitty_height_hack(self)
		hide_reply_visibility(self)

	else:
		self.creating_something = ''
		gui.f_subject.clearFocus()
		gui.f_content.clearFocus()
		if STYLESHEET_BORDER:
			gui.f_subject.setStyleSheet('border: 1px solid transparent')
			gui.f_content.setStyleSheet('border: 1px solid transparent')
		if hasattr(self.DADDY, '_set_button_visibility'):
			self.DADDY._set_button_visibility('close/reopen')

	self.gui.frame_edit_note.show()
	self.gui.step_combo.setVisible(on_off)
	self.gui.step_label.setVisible(on_off)
	self.gui.to_combo.setVisible(on_off)
	self.gui.to_label.setVisible(on_off)
	self.gui.step_button.setVisible(not on_off)
	gui.frame_replies.setVisible(not on_off)
	gui.type_radioButtons.setVisible(on_off)
	gui.button_close.setVisible(False)
	gui.button_reply_add.setVisible(not on_off)
	gui.button_type.setVisible(not on_off)

	gui.to_button.setVisible(not on_off)
	if SET_STATUS:
		gui.button_status.setVisible(not on_off)
	gui.button_save.setVisible(on_off)
	gui.button_revert.setVisible(False)
	gui.button_cancel.setVisible(on_off)
	gui.button_reply_add.setVisible(not on_off)

	if hasattr(self.DADDY, 'show_closed_notes_checkBox'):
		self.DADDY.show_closed_notes_checkBox.setVisible(not on_off)
		self.DADDY.button_add_note.setVisible(not on_off)


	if not SHOW_RECIPIENTS:
		for widget in (gui.to_button, gui.to_combo, gui.to_label):
			widget.hide()


def NOTEEDIT_save_note(self,
                       creating_new='WHAT THE FUCK',
                       type=-1,
                       status=-1,
                       step=-1):
	#refresh=True,
	#inject = True,
	#highlight_errors=True,
	#show_error_messages=True,
	#select_note=True):
	LOG('')
	from qshot.sql.model import Note
	gui = self.box.gui
	field_with_focus = 'subject'
	if gui.f_content.hasFocus():
		field_with_focus = 'content'

	if self._note_values.get('id'):
		#if creating_new:
		creating_new = False
		# update existing note
		note = Note.find_one(Note.id==self._note_values.get('id'))

	else:
		creating_new = True
		if not creating_new:
			creating_new # akk og ve
		note = Note(code = 'whatever',
		            author = qshot.LoggedInUser.name.capitalize())
		Note.session.add(note)

		if self.config_page['page_type']=='Task':
			linked_entity = m.Task.find_one(m.Task.id==self.linked_entity['id'])
			note.tasks.append(linked_entity)

		elif self.config_page['page_type']=='Asset':
			linked_entity = m.Asset.find_one(m.Asset.id==self.linked_entity['id'])
			note.assets.append(linked_entity)

		else:
			self.linked_entity = None
		#note.status = 'unread'

		note.project = linked_entity.project

	if type != -1:
		note.type = type
	elif status != -1:
		note.status = status
	elif step != -1:
		note.step = step
	else:
		note.subject = gui.f_subject.toPlainText()
		note.content = gui.f_content.toPlainText()

	if creating_new:
		# Get status, type, step from gui combo/radioButtons
		# These widgets are only visible when creating new notes
		if gui.type_sticky.isChecked():
			note.type = 'sticky'
		elif gui.type_info.isChecked():
			note.type = 'comment'
		else:
			note.type = 'todo'

		step = gui.step_combo.get_value()
		if step:
			note.step = gui.step_combo.get_value()['code']
		else:# note.step is not None:
			note.step = None

	# auto link note to tasks if necessary
	link_to_task(self.config_page['page_type'], note)

	# commit to database
	Note.commit()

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

	# add the note that was created to those displayed
	# Should use standardised inject method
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


	self.DADDY.GRID.load(current_notes, select_row=False)
	if not self.JUST_SHUT_THE_FUCK_UP:
		self.DADDY.GRID.select_rows_by_id([note.id])

	if creating_new and not note.step:
		#if show_error_messages:
		show_popup_message(self, 'Warning: Pipeline step (task) not set')
		#if not self.JUST_SHUT_THE_FUCK_UP:
		self.gui.step_button.setStyleSheet('border: 1px solid red')

		# highlight new rows
		rows = self.DADDY.GRID.view().getRows()
		for row in self.DADDY.GRID.view().getRows():
			if row.internalPointer().get('id')['value']==note.id:
				self.DADDY.GRID.data().highlightRows([row])

	if step not in (None, -1):
		# hide step warning if it happens to be showing
		if self.popup and self.popup.text()=='Warning: Pipeline step (task) not set':
			self.popup.hide()
			self.popup.deleteLater()
			self.popup = None

def link_to_task(linked_type, note):
	if linked_type=='Task':
		return
	elif linked_type=='Shot':
		linked_entitities = [x.id for x in note.shots]
	elif linked_type=='Asset':
		linked_entitities = [x.id for x in note.assets]


	if not note.step and linked_type != 'Task':
		note.tasks = []
	else:
		link_attr = getattr(m.Task, '%s_id'%linked_type.lower())
		tasks = m.Task.find(m.Task.link_type==linked_type,
	                        link_attr.in_(linked_entitities),
	                        m.Task.step==note.step)
		if not tasks:
			print 'WARNING: No tasks exist for parent entity'
		else:
			note.tasks = tasks
	print note.tasks
	return note.tasks




def NOTEEDIT_save_reply(self, creating_new=False, close=-1, delete=-1):
	LOG('')
	self.NOTEEDIT_set_mode('view', False)
	current_node_id = self._note_values['id']
	reply_text = self.gui.add_reply_textedit.toPlainText()
	if not reply_text:
		raise Exception('fisk i farta')
	reply = Reply(code = str(dt.datetime.now()),
	              content = reply_text,
	              author = qshot.LoggedInUser.name.capitalize())

	note = Note.find_one(Note.id==self._note_values['id'])
	note.replies.append(reply)
	note.commit()

	self.signal_request_reload.emit(note.id)

	scroll = self.verticalScrollBar()
	QtGui.QApplication.processEvents()
	scroll.setSliderPosition(scroll.maximum())



def NOTEEDIT_revert_note(self):
	LOG('')
	self.load_note_in_form(self._note_values)
	NOTEEDIT_set_dirty(self)


def NOTEEDIT_cancel_create_note(self):
	LOG('')
	if self._last_shown_note_values:
		self.load_note_in_form(self._last_shown_note_values)
	else:
		self.hide()
	#self.set_dirty()
	#self.DADDY.button_add_note.show()
	self.set_create_note_mode(False)



def add_reply(self):
	LOG('')
	self.NOTEEDIT_set_mode('add_reply', True)
	scroll = self.verticalScrollBar()
	self.gui.add_reply_textedit.setPlainText('')
	#scroll.setValue(2222)
	QtGui.QApplication.processEvents()
	scroll.setSliderPosition(scroll.maximum())

def NOTEEDIT_reply_cancel(self):
	LOG('')
	self.NOTEEDIT_set_mode('view', False)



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
		TEXTEDIT_on_textedit_sizechange(gui.f_content)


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

def NOTEEDIT_check_for_unsaved_changes(self, **kwargs):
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
			#self.DADDY.GRID.view().blockSignals(True)
			self.JUST_SHUT_THE_FUCK_UP = True
			self.save_note(select_note=False, **kwargs)

			# saving after something else is selected just turns into an endless mess
			# so just clear selection and force user to reselect whatevr note he just selected
			#self.DADDY.GRID.view().clearSelection()
			self.clear()
			#self.DADDY.GRID.view().blockSignals(False)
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
		print self.gui.f_subject.toPlainText() , self._note_values['subject']
		print self.gui.f_content.toPlainText() , self._note_values['content']
		return True
	return False



def NOTEEDIT_set_dirty(self, force=False):
	LOG('')
	if self.creating_something=='note':
		return None
	dirty = force or self.is_dirty()
	if dirty:
		self.box.gui.button_save.show()
		self.box.gui.button_revert.show()
	else:
		self.box.gui.button_save.hide()
		self.box.gui.button_revert.hide()



def NOTEEDIT_is_writing_reply(self):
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
		if hasattr(self.DADDY, '_set_button_visibility'):
			self.DADDY._set_button_visibility('close/reopen')
		if self._note_values:
			self.gui.button_reply_add.show()

		if self._note_values.get('replies'):
			pass

	# show reply save/cancel IF editing and text has changed
	self.gui.button_reply_save.hide()
	self.gui.button_reply_cancel.hide()
	self.box.gui.step_button.setStyleSheet('')

	#if what=='add_reply':
	add_reply = what == 'add_reply' and state
	gui.frame_add_reply.setVisible(add_reply)
	gui.reply_label.setVisible(add_reply)
	gui.button_reply_save.setVisible(add_reply)
	gui.button_reply_cancel.setVisible(add_reply)

	if what=='add_reply':
		self.gui.button_reply_add.hide()
		self.gui.add_reply_textedit.setFocus()


def hide_reply_visibility(self, on_off=False):
	self.gui.button_reply_save.hide()
	self.gui.button_reply_cancel.hide()

	#if what=='add_reply':
	#add_reply = what == 'add_reply' and state
	self.gui.frame_add_reply.setVisible(on_off)
	self.gui.reply_label.setVisible(on_off)
	self.gui.button_reply_save.setVisible(on_off)
	self.gui.button_reply_cancel.setVisible(on_off)

	self.gui.button_reply_add.hide()
	if on_off:
		self.gui.add_reply_textedit.setFocus()



def NOTEEDIT_clear(self, totally=True):
	LOG('')
	print 'CLEAR'
	#if not self.JUST_SHUT_THE_FUCK_UP:
	#	self.check_for_unsaved_changes()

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
	textedit_height = self.box.gui.f_subject.height() + self.box.gui.f_content.height()

	image_heights = 0
	for box in self.picture_boxes:
		if box.isVisible():
			image_heights += box.height()

	margin = 40
	self.box.gui.frame_edit_note.setFixedHeight(
	                                  textedit_height + image_heights + margin)


def dropEvent(self, e):
	LOG('')
	print 'DROPEVENT',
	mime = e.mimeData()
	if mime.hasUrls():
		urls = map(unicode, [url.toLocalFile() for url in e.mimeData().urls()])
		print 'DROPEVENT', map(unicode, urls)
		for url in urls:
			self.receivedDrop.emit(url)
	elif mime.hasFormat('application/qgrid_dragdrop'):
		import cPickle
		sourcedata = cPickle.loads(mime.data('application/qgrid_dragdrop').data())
		import pprint
		print pprint.pformat(sourcedata)

		e.ignore()
	super(self.__class__, self).dropEvent(e)


def THUMBNAIL_onClicked(self):
	#if not self.imageViewer:
	LOG('')
	def dialog_closed():
		self.imageViewer = None
	if not self.imageViewer:
		images, startAt = [], 0
		for i, img in enumerate(self.THUMBNAILSSSS):
			if img == self.THUMBNAIL:
				startAt = i
			images.append(img[-1]['thumbnail_source_path'])

		import qshot.qt.imageviewer as imageviewer

		self.imageViewer = imageviewer.MainWindow(None, images, startAt,
		                                          closeOnEscapePressed=True)
		self.imageViewer.show()
		self.imageViewer.closed.connect(dialog_closed)
	else:
		# todo: set image in list
		self.imageViewer.switchImage(self.THUMBNAIL[-1]['path'])


def ASSETFILE_onClicked(self, parent, view, index):
	#if not self.imageViewer:
	LOG('')
	curentselection = index.internalPointer().get('path')['value']
	images, startAt = [], 0
	for i, row in enumerate(self.GRID.ENTITY_LIST2):
		img = row['path']
		if img==curentselection:
			startAt = i
		images.append(img)

	IMAGEVIEWER_do_load_shitbang(self, startAt, images)


def IMAGEVIEWER_do_load_shitbang(self, startAt, images):
	LOG('')
	def dialog_closed():
		self.imageViewer = None
	if not self.imageViewer:
		import qshot.qt.imageviewer as imageviewer

		self.imageViewer = imageviewer.MainWindow(None, images, startAt,
		                                          closeOnEscapePressed=True)
		self.imageViewer.show()
		self.imageViewer.closed.connect(dialog_closed)
	else:
		# todo: set image in list
		self.imageViewer.raise_()
		self.imageViewer.show()
		self.imageViewer.jumpTo(startAt)


def THUMBNAIL_resizeThumbnail(self):
	LOG('')
	if not hasattr(self, 'PIXMAP'):
		return
	pixmap = self.PIXMAP
	w, h = pixmap.width(), pixmap.height()
	if (w,h) == (0,0):
		print 'Image has no size'
		return
	aspect = w/h
	frame_width = self.parent().width()
	max_width = frame_width - 20
	scale_factor = float(w) / float(max_width)
	max_height = float(h) / scale_factor
	max_width, max_height = map(int, (max_width, max_height))
	#print max_width, max_height, '-', scale_factor
	#if w < 300:
	if max_width > 320:
		max_width = 320
	if max_height > 200:
		max_height = 200
	self.setFixedWidth(max_width)
	self.setFixedHeight(max_height)
	self.setIconSize(QtCore.QSize(max_width, max_height))
	#print max_height, max_height, os.path.basename(self.THUMBNAIL[-1]['path'])


def THUMBNAIL_mousePressEvent(self, event):
	LOG('')
	pos = event.pos()
	x, y = pos.x(), pos.y()
	rect = self.rect()
	w,y = rect.width(), rect.y()
##	print (pos.x(),  rect.width()-20, pos.x() >= rect.width()-20),\
##	      (pos.y(), rect.height()-20,  pos.y() >= rect.height()-20)

	if pos.x() >= rect.width()-20 and pos.y() <= rect.height()+20:
		self.scribble()
	else:
		THUMBNAIL_onClicked(self)


def THUMBNAIL_scribble(self):
	LOG('')
	import qshot.qt.scribble as scribble
	#reload(scribble)
	sourcefile = self.THUMBNAIL[-1]['thumbnail_source_path']#self.THUMBNAIL[-1].get('source', self.THUMBNAIL[-1]['path'])
	self.scribbleWindow = scribble.ScribbleWindow(None, sourcefile, doSaveFile=False)
	self.scribbleWindow.show()
	self.scribbleWindow.signal_saveFile.connect(self.save_annotated_image)


_textedit_grow = 15
def TEXTEDIT_on_textedit_sizechange(textedit):
	LOG('')
	doc_height = textedit.document().size().height()
	grow = 18
##		if doc_height==1:
##			doc_height = 2
##		elif doc_height < 4:
##			grow = 17
##		if doc_height > 10:
##			grow = 14
##		if doc_height > 30:
##			grow = 13
	if doc_height==1:
		doc_height = 2
	elif doc_height < 4:
		grow = 20
	if doc_height > 10:
		grow = 15
	if doc_height > 30:
		grow = 14
	new_height = doc_height * grow
	#if self.heightMin <= docHeight <= self.heightMax:
	#self.box.gui.f_created_at.setText(str('g:%i, d:%i, n:%i' % (grow, doc_height, new_height)))
	textedit.setFixedHeight(new_height + textedit.contentsMargins().top()*2)



def NOTEEDIT_save_annotated_image(self, scribbleWindow, which):
	LOG('')
	self.setCursor(Qt.BusyCursor)
	note_id = self._note_values['id']
	note = Note.find_one(Note.id==note_id)
	attachments = eval(note.attachment)
	attachment = None
	for attached in attachments: # hacky crap
		if which[0]['thumbnail_source_path']==attached[0]['thumbnail_source_path']:
			attachment = attached
	if not attachment:
		raise Exception('dkslkdlsdlk')



##	if isinstance(self._note_values['attachment'], basestring):
##		attachment = eval(self._note_values['attachment'])
##	else:
##	if not filepath_unicode_check(self, path):
##		return
	#self.setCursor(Qt.BusyCursor)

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

#attachment = self._note_values['attachment']
##	source = Path(path)
	path = Path('S:/pipeline/qshot_storage/attachments/Note/%i/%s_annotated.png' \
	            % (note_id, Path(attachment[0]['thumbnail_path']).stem))
	path = Path('C:/qvisten_pipeline/Note/%i/%s_annotated.png' \
	            % (note_id, Path(attachment[0]['thumbnail_path']).stem))
	path.parent.mkdir()
	scribbleWindow.scribbleArea.saveImage(path, 'png')


##	import qshot.gui.thumbnail.thumbnail as thumbnail
##	reload(thumbnail)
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


def show_popup_message(self, lines, timeout=4000):
	from qshot.qt.gpl.message import PopupMessageWidget
	if self.popup:
		self.popup.hide()
		self.popup.deleteLater()

	if isinstance(lines, basestring):
		lines = [lines]

	self.popup = PopupMessageWidget(self)
	self.popup.showMessage('<br>'.join(lines), timeout=timeout)

	pos_x = (self.width()/2) - (self.popup.width()/2)
	pos_y = self.height() - (self.popup.width()/2)

	self.popup.updatePosition(QtCore.QPoint(pos_x, 0))
	return self.popup