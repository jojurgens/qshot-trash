from __future__ import print_function, absolute_import, division

import os, sys, time
import datetime as dt


import qshot
import qshot.lib.helpers as h
from . import app as app_new
from . import config
from . import __version__, __minor_version__

from qshot import loggers
LOG = loggers.getLogger(__name__)


class QClockOld(app_new.QClock):
	"""The main app"""
	_name = 'QClock'
	_version = __version__
	_minor_version = __minor_version__
	_log = loggers.getLogger(__name__ + '.QClockOld')

	def set_taskwork_value(self, ids, column, value, return_type):
		LOG.info('Old app set_taskwork_value')
		self.api.set_column_value('TaskWork', ids, column, value, return_type)
		self.refresh_context(tasks=True)

	def update_fm_activities(self, entities, column, value):
		LOG.info('Old app update_fm_activities')
		self.api._update_fm_activities(entities, column, value)
		self.refresh_context(activities=True)

	def create_work_entry(self, entity, step,
						  success_callback=None, warn_callback=None,
						  error_callback=None):
		args = {
			'user': qshot._entity_hash(self.user),
			'entity': qshot._entity_hash(entity),
			'step': step,
			'date': self.date
		}
		LOG.info('Old app create_work_entry for {user[code]}/{step}/{date} on {entity[code]}'
				 .format(**args))

		try:
			work, new = self.api.create_work_entry(**args)
		except Exception as err:
			if error_callback:
				# This is usually a gui callback that will display a QMessageBox
				error_callback('Create hours entry failed', err)
			raise type(err), err, sys.exc_info()[2]

		if success_callback:
			success_callback(work=work, new=new)
		self.refresh_context(tasks=True)
		return work, new

	def copy_previous_tasks(self, warn_callback):
		LOG.info('Old app copy_previous_tasks')
		# Qclock 1 old style
		from qshot.api.taskwork import copy_previous_day
		new_entries, messages = copy_previous_day(self.user, self.date)

		if new_entries:
			self.refresh_context(tasks=True)
		message_text = ''
		if messages.get('ended'):
			ended = ['%s/%s' % ac for ac in messages['ended']]
			message_text = ('Could not copy some tasks. The corresponding\n'
							'Qore activit{ies} {has} been locked:\n   {activities}'
							).format(ies = 'y' if len(ended)==1 else 'ies',
									 has = 'has' if len(ended)==1 else 'have',
									 activities = '\n   '.join(ended))
			if warn_callback:
				warn_callback('Closed Activities', message_text)
		elif messages.get('nothing_found'):
			message_text = messages['nothing_found']
			if warn_callback:
				warn_callback('Found No Fun', message_text)
		if message_text:
			print(message_text)
		return new_entries