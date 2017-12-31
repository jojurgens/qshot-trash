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
             #subject = NULL,
             #content = NULL,
             #status = NULL,
             #step = NULL,
             #type = NULL,
             #author = NULL,
             save_reply = False,
             auto_create_tasks  =  True,
             all_steps_hack = None,
             callback  =  None,
             refresh_context = True,
             caller = '',
             commit = True,
             **kwargs):
	if caller:
		caller = " - caller: '%s'"
	kwargs = dict((k,v) for k,v in kwargs.items() if v != NULL)
	action = ('save reply' if save_reply
	          else ('update note' if id else 'create note'))

	if action=='create note':
		self._log.debug(u'App save new note%s' % caller)
	else:
		self._log.debug(u'App %s on note: %i%s' % (action, id, caller))

	#import qshot # stupid Python
	from qshot.sql.model import Reply, Note
	import qshot.api.note as api_note

	NOTE = None
	SAVED_ENTITY = None

	if action=='save reply':
		if kwargs.keys() != ['content']:
			raise qshot.DebugError('passed something other than content')

		reply = Reply(code = str(dt.datetime.now()),
			          content = kwargs['content'],
			          author = qshot.LoggedInUser.name.capitalize())

		NOTE = self.find_one(id, joinedload=['replies'])
		NOTE.replies.append(reply)
		_note_replies =  Note.replies
		NOTE.commit()

		if 'replies' not in NOTE.__dict__:
			# 2017-03-09 strange new bug - suddenly replies are removed from
			# note after it has been committed.
			NOTE.replies
			if 'replies' not in NOTE.__dict__:
				raise qshot.DebugError('NOTE.replies')
		SAVED_ENTITY = NOTE

	elif action=='create note':
		assert id is None
		CREATE_ARGS = kwargs.copy()
		CREATE_ARGS.update({
	        'subject': _strip_step_from_subject(self, kwargs['subject'],
	                                            all_steps_hack),
	        'project': self.context.project['_ID'],
	        'commit': commit,
	        'auto_create_tasks': auto_create_tasks
	    })

		# Add entity we're creating note on - for example `shots`, `assets`
		CREATE_ARGS[link_type.lower()+'s'] = link_ids

		# Do it!
		SAVED_ENTITY = api_note.create_note(**CREATE_ARGS)
		self._log.debug('api created note')

	else:
		# Update existing note
		print('UPDATE NOTE', kwargs)
		SAVED_ENTITY = api_note.update_note(id, **kwargs)
		print('updated note', [SAVED_ENTITY[k] for k in kwargs.keys()])

		self._log.debug('SqlAlchemy updated note')

	if callback:
		callback(SAVED_ENTITY)

	if action=='save reply':
		##if not refresh_context:
		# Oh man, if you had any idea how long it took to get this to work...
		# We're simply resetting the context for now, in order to add the reply
		# to the gui. Also have to manually add the reoky to the note data. Fix later
		reply_data = reply.extract()
		self.context._append_reply_to_note(None, reply_data)
		self.set_context(self.context.entity, self.context.current_note)
	else:
		if refresh_context:
			notedata = SAVED_ENTITY.extract()
			self.set_context(self.context.entity, notedata)
		else:
			raise qshot.DebugError('why the fuck not')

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
	self._log.debug('Set step: %s' % step)
	import qshot.api.note as note_api
	note_api.set_step(note, step)
	self.signal_request_reload.emit(note['id'])

def set_step_multi(menu, notes, step):
	self._log.debug(step)
	assert isinstance(notes, (list,tuple))
	import qshot.api.note as note_api
	note_api.set_step(notes, step)
	menu.signal_entitymenu_saved.emit(notes)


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
####		self._log.debug('isCreating:%s, isEditing:%s' % (__isCreating, __isEditing))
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