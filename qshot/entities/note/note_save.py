# This file ought to be called note_save.py - or contents should be merged
# back into note_application.py. But don't want to loose Git Blame

from __future__ import print_function

import datetime as dt
import qshot
from qshot import api
from qshot import loggers
from qshot.sql.model import Reply, Note
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
NULL = qshot.NULL
from qshot.entities.note import CSS
import qshot.entities.note.__init__ as note_init

LOG = loggers.getLogger(__name__)

def APP_save(self,
             id = None,
             link_type = NULL,
             link_ids = None,
             save_reply = False,
             auto_create_tasks  =  True,
             all_steps_hack = None,
             callback  =  None,
             refresh_context = True,
             caller = '',
             commit = True,
             **kwargs):
	kwargs = dict((k,v) for k, v in kwargs.items() if v != NULL)

	if qshot.LoggedInUser._userdata['code']=='unknown_user':
		raise Exception('Unknown user')

	caller = " - caller: '%s'" if caller else ''
	if save_reply:
		self._log.debug(u'Save reply on note {id}{caller}'.format(**locals()))
		action = 'save reply'
	elif id:
		self._log.debug(u'Update note {id}{caller}'.format(**locals()))
		action = 'update reply'
	else:
		self._log.debug(u'Create note on {link_type}  {link_ids}'.format(**locals()))
		action = 'create note'

	NOTE = None
	SAVED_ENTITY = None

	if action=='save reply':
		if list(kwargs.keys()) != ['content']:
			qshot.RAISE_HELL('passed something other than content')

		reply = Reply(code = str(dt.datetime.now()),
			          content = kwargs['content'],
			          author = qshot.LoggedInUser.name.capitalize())

		NOTE = self.find_one(id, joinedload=['replies'])
		NOTE.replies.append(reply)
		_note_replies =  Note.replies
		NOTE.commit()

		# send reply mail
		from qshot.api import mail
		mail.send_reply_mail(reply, qthread=True,
							 qt_widget=self._parent_widget)

		if 'replies' not in NOTE.__dict__:
			# 2017-03-09 strange new bug - suddenly replies are removed from
			# note after it has been committed.
			# No, wait. Is it stupid replace_session?
			if 'replies' not in NOTE.__dict__:
				qshot.RAISE_HELL('NOTE.replies')
		SAVED_ENTITY = NOTE

	elif action=='create note':
		assert id is None
		CREATE_ARGS = kwargs.copy()
		CREATE_ARGS.update({
	        'subject': _strip_step_from_subject(self, kwargs['subject'],
	                                            all_steps_hack),
	        'project': {'type':'Project',
		                'id':self.context.project['id']}, # ID isnt set on task page,
	        'commit': commit,
	        'auto_create_tasks': auto_create_tasks
	    })

		# Add entity we're creating note on - for example `shots`, `assets`
		CREATE_ARGS[link_type.lower()+'s'] = link_ids

		# Do it!
		SAVED_ENTITY = api._create_note(**CREATE_ARGS)
		self._log.debug('api created note')

	else:
		# Update existing note
		print('UPDATE NOTE', kwargs)
		SAVED_ENTITY = api.note._update_note(id, **kwargs)
		print('updated note', [SAVED_ENTITY[k] for k in kwargs.keys()])

		self._log.debug('SqlAlchemy updated note')

	if callback:
		callback(SAVED_ENTITY)

	if note_init.REFRESH_CONTEXT_REFACTOR_1:
		# refactoring this piss
		if refresh_context:
			self.refresh_context(current_note=SAVED_ENTITY)
		return SAVED_ENTITY
	# -------------------------------------------------------------------------
	# Deprecated - but keep it until we're sure refreshing context after adding
	# replies and such works as it should
	if action=='save reply':
		##if not refresh_context:
		# Oh man, if you had any idea how long it took to get this to work...
		# We're simply resetting the context for now, in order to add the reply
		# to the gui. Also have to manually add the reply to the note data. Fix later
		# 2022 comment: The above was written in May 2018.
		reply_data = reply.extract()
		self.context._append_reply_to_note(None, reply_data)
		self.set_context(self.context.entity, self.context.current_note)
	else:
		if refresh_context:
			if note_init.REFRESH_CONTEXT_REFACTOR_2:
				self.refresh_context()
			else:
				notedata = SAVED_ENTITY.extract()
				self.set_context(self.context.entity, notedata)
		else:
			qshot.RAISE_HELL('why not')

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