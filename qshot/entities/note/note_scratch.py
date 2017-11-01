# -*- coding: utf-8-*-
from __future__ import print_function

import datetime as dt
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
NULL = qshot.NULL
from qshot.entities.note import CSS

def APP_save(self,
             id = None,
             link_type = NULL,
             link_ids = None,
             subject = NULL,
             content = NULL,
             status = NULL,
             step = NULL,
             type = NULL,
             author = NULL,
             save_reply = False,
             auto_create_tasks  =  True,
             all_steps_hack = None,
             callback  =  None,
             refresh_context = True,
             caller = ''):
	if caller:
		caller = " - caller: '%s'"

	if save_reply:
		self.log.debug(u'App save reply on note: %i%s' % (id,caller))
	elif id:
		self.log.debug(u'App save note: %i %s' %  (id,caller))
	else:
		self.log.debug(u'App save new note%s' % caller)

	import qshot # stupid Python
	from qshot.sql.model import Reply, Note
	import qshot.api.note as api_note

	NOTE = None
	SAVED_ENTITY = None
	if save_reply:
		reply = Reply(code = str(dt.datetime.now()),
				      content = content,
				      author = qshot.LoggedInUser.name.capitalize())

		NOTE = self.find_one(id, joinedload=['replies'])
		NOTE.replies.append(reply)
		NOTE.commit()
		if 'replies' not in NOTE.__dict__:
			# 2017-03-09 strange new bug - suddenly replies are removed from note when committing
			NOTE.replies
		SAVED_ENTITY = NOTE

		if not refresh_context:
			# Oh man, if you have any idea how long it took to get all this to work...
			reply_data = reply.extract()
			self.context._append_reply_to_note(None, reply_data)
	else:
		creating_new = id is None
		loc = locals()
##		args = dict((x, loc[x]) for x in loc
##			        if x not in ('creating_new','self', 'id', 'link_type', 'all_steps_hack',
##		                         'loc', 'SAVED_ENTITY', 'refresh_context', 'caller', 'link_ids',
##		                         'auto_create_tasks', '_strip_step_from_subject'))
		if link_ids: # If given link_ids create a new note
			##args[link_type.lower()+'s'] = link_ids
			##args['subject'] = _strip_step_from_subject(self, args['subject'],
			##                                           all_steps_hack)

			#SAVED_ENTITY = api_note.create_note(**args)
			CREATE_ARGS = dict(
				subject        = _strip_step_from_subject(self, subject, all_steps_hack),
				content        = content,
				#author         = '',
				#written_by     = '',
				#data           = None,
				#status         = '',
				#closed         = False,
				type           = type,
				step           = step,
				project        = self.context.project['ID'],
				#assets         = None,
				#sequences      = None,
				#shots          = None,
				#takes          = None,
				#versions       = None,
				##movies         = None,
				#assetfiles     = None,
				#tasks          = None,
				#
				#ticket         = False,
				auto_create_tasks = True, # project, shot, asset, task
				commit = True)
			# Add entity we're creating note on - for example `shots`, `assets`
			CREATE_ARGS[link_type.lower()+'s'] = link_ids

			"""For example:
			CREATE_ARGS = {'auto_create_tasks': True,
			               'commit': True,
			               'content': '',
			               'project': {'code': ''},
			               'step': None,
			               'subject': u'asdasdasd',
			               'type': 'todo',
			               'versions': 18338}"""

			# Do it!
			SAVED_ENTITY = api_note.create_note(**CREATE_ARGS)
			self.log.debug('api created note')
		else:
			args = locals().copy()
			del(args['loc'])
			SAVED_ENTITY = Note.find_one(Note.id==id)
			for k, v in args.items():
				if v is not qshot.NULL:
					SAVED_ENTITY[k] = v
			SAVED_ENTITY.commit()
			self.log.debug('SqlAlchemy updated note')
		NOTE = SAVED_ENTITY

	if callback:
		callback(SAVED_ENTITY)

	if refresh_context:
		notedata = NOTE.extract()
		self.set_context(self.context.entity, notedata)

	return SAVED_ENTITY


def _strip_step_from_subject(self, subject, steps):
	try:
		firstword, step = self._get_step_from_text(subject, steps)
		if step:
			if subject.lower().startswith(firstword+':'):
				subject = subject[len(firstword)+1:].strip()
		return subject
	except:
		return subject

def set_step(self, note, step):
	self.log.debug('Set step: %s' % step)
	import qshot.api.note as note_api
	note_api.set_step(note, step)
	self.signal_request_reload.emit(note['id'])

def set_step_multi(menu, notes, step):
	self.log.debug(step)
	assert isinstance(notes, (list,tuple))
	import qshot.api.note as note_api
	note_api.set_step(notes, step)
	menu.signal_entitymenu_saved.emit(notes)


def _set_step_button_icon(self, steps, current_step):
	self.log.debug(current_step)
	if not current_step:
		self.gui.button_step.setIcon(qicons.gui.transparent.getQIcon())
	else:
		icons = [st.icon for st in steps if st.code == current_step['code']]
		if icons:
			self.gui.button_step.setIcon(icons[0].getQIcon())
		else:
			self.gui.button_step.setIcon(qicons.gui.transparent.getQIcon())


import qshot.qt.qthelpers as qth

def form_isCreating(self, breakpoint=False):
	subject = self.DADDY.newNoteBox.f_subject.text()
	content = self.DADDY.newNoteBox.f_content.toPlainText()

	if subject != '' or content != '':
		self.gui.xx_label_dirty.setText('dirty')
		return True
	else:
		self.gui.xx_label_dirty.setText('')
		return False


def form_isEditing(self, breakpoint=False):
	gui, note = self.gui, self.NoteApp.context.current_note

	if not note:
		if gui._row4_noteContent.isVisible():
			raise Exception('fuck you')
		gui._row3_saveCancel_newNote.setStyleSheet(CSS['_row3_saveCancel_newNote1'])
		return False

	if qth.getComboValue(gui.combo_state) in ('no_entity','no_note','no_visible'):
		if gui._row4_noteContent.isVisible():
			raise Exception('fuck you')
		gui._row3_saveCancel_newNote.setStyleSheet(CSS['_row3_saveCancel_newNote1'])
		return False

	subject_gui  = gui.f_subject_edit.text()
	content_gui  = gui.f_content_edit.toPlainText()
	subject_note = note['subject']
	content_note = note['content']
	if breakpoint: # debug hack
		breakpoint

	if note and (not _equal(subject_gui, subject_note)  \
		         or not _equal(content_gui, content_note)):
		gui.xx_label_dirty.setText('dirty')
		# When is this set?
		gui._row3_saveCancel_newNote.setStyleSheet(CSS['_row3_saveCancel_newNote2'])
		return True
	else:
		gui.xx_label_dirty.setText('')
		gui._row3_saveCancel_newNote.setStyleSheet(CSS['_row3_saveCancel_newNote1'])
		return False



##def form_checkForUnsavedChanges(self, **kwargs):
##	if self.fuckDirty:
##		return False
##		reply = QtGui.QMessageBox.question(self,
##		                'New note not saved' if isCreating else 'Unsaved changes FUCK YOU',
##		                'Do you want to save your current note?',
##		                QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
##		                QtGui.QMessageBox.Yes)
##		return reply==QtGui.QMessageBox.Yes
##	return False
##
##	if self.JUST_SHUT_THE_FUCK_UP:
##		return False
##	if self.isCreating() or self.isEditing():
##		isCreating = form_isCreating(self, breakpoint=True) # debug
##		isEditing = form_isEditing(self, breakpoint=True) # debug
##
####		self.log.debug('isCreating:%s, isEditing:%s' % (__isCreating, __isEditing))
##		reply = QtGui.QMessageBox.question(self,
##	                                       'New note not saved' if isCreating else 'Unsaved changes FUCK YOU',
##	                                       'Do you want to save your current note?',
##	                                       QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
##	                                       QtGui.QMessageBox.Yes)
##
##		return reply==QtGui.QMessageBox.Yes
##	return False
##	return True
##		##self.DADDY.setBusy(True) # this not working?
##			self.JUST_SHUT_THE_FUCK_UP = True
##			def resetShutUp():
##				self.JUST_SHUT_THE_FUCK_UP = False
##			QtCore.QTimer.singleShot(2000, resetShutUp)
##
##		self.save_note(set_focus_to_grid=False, **kwargs) # creating_new?
##
##		# saving after something else is selected just turns into an endless mess
##		# so just clear selection and force user to reselect whatever note he just selected
##		##self.clearNoteEdit()
##		self.JUST_SHUT_THE_FUCK_UP = False
##		##self.DADDY.setBusy(False)
##		return False
##	else:
##		#self.DADDY.newNoteBox.cancelEdit('editBox.hasUn savedChanges')
##		#return True

def _equal(a,b):
	a = a or ''
	b = b or ''
	return a==b


RV_THUMBNAIL = {'thumbnail_sizes': [(320, 320)],
                'thumbnail_origin': 'C:/qvisten_pipeline/qshot-dev/icons/logos/rv-127x111.png',
                'thumbnail_source_date': '2017-10-19 03:25:25',
                'thumbnail_source': 'S:/pipeline/qshot_storage2/attachments/qvisten_archive/Assetfile/17576/rv_127x111.png',
                'thumbnail_source_filesize': 26.68, 'thumbnail_fit': 'square',
                'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/qvisten_archive/Assetfile/17576/rv_127x111_320.png',
                'thumbnail_date': '2017-10-19 04:08:47',

                'thumbnail_source_dimensions': (127, 111)}