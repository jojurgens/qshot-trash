from __future__ import absolute_import, print_function
from qshot.qsix import basestring, reload, map2

import time
import qshot
import qshot.api
from qshot.api import taskwork
from qshot.lib import qdebug
from qshot import loggers
import qshot.sql.helpers as sqh
from .. import config

LOG = loggers.getLogger(__name__)

class Api(object):
	_log = loggers.getLogger(__name__+'.Api')

	def __init__(self, report=None):
		if report:
			self.report = report
		else:
			self.report = lambda *x, **xx: x

	def find(self, *args, **kwargs):
		self._log.debug('')
		return qshot.api._gui_find(*args, **kwargs)

	def find_one(self, *args, **kwargs):
		self._log.debug('')
		return qshot.api._gui_find_one(*args, **kwargs)

	def set_column_value(self, entity_type, ids, column, value, return_type):
		"""
	    Sets the value of a column in the database for the specified objects.
	    ``entity_type``: The type of objects to update.
		``ids``: A list of the IDs of the objects to update.
		``column``: The name of the column to update.
		``value``: The new value to set for the column.
		``return_type``: The type of data to return.
		Returns: The result of the update operation.
		"""# ai docs
		qshot.RAISE_HELL('set_column_value')
		self._log.info('set_column_value %s %s %s %s' % (entity_type, ids, column, value))
		sqh.replace_sessions()
		args = locals().copy(); del args['self'], args['return_type']
		from qshot.api import db
		result = db.set_column_value(**args)

		ids = map2(str, ids)
		self.report('set_column_value',
					{'column': column, 'value': value,
					 'ids': ','.join(ids),
					 'result': result})
		return result

	# Qore Activities .........................................................
	def get_weekview_entries(self, user, week, hide_empty=False):
		self._log.debug('%s %i' % (user['shortname'], week))
		"""
		Fetch data formatted the way it will be displayed in the grid. This is currently
		used for the week view. Skips empty entries if ``hide_empty`` is True
		""" # ai docs
		from . import reader
		data = reader.get_weekview_hours(user = user,
										 week = week,
										 hide_empty = hide_empty)
		return data

	def save_weekview_entries(self, what, user, day, value, rows, callback=None):
		# only supporting single rows for now
		result = {'work': None}
		row = rows[0]
		sqh.replace_sessions()
		work = taskwork.find_or_create(user = user,
									   task = row['qqq_task'],
									   date = row['days'][day]['qq_date'],
									   add_to_session = True,
									   return_type = 'declarative',
									   commit = False
									   ) # type: qshot.sql.model.TaskWork
		if row['qq_data_type'] in ('Asset Tasks', 'Sequence Tasks'):
			result['message'] = u"Saved {qq_project_name} / {qqq_task[code]}".format(**row)
		else:
			result['message'] = u"Saved {qq_project_name} / {qq_taskgroup_label}".format(**row)

		if what=='hours':
			self._log.info('Set hours=%s on %s' % (value, work))
			# Callback is usually app._weekview_edited_callback
			work.hours = value
		else:
			self._log.info('Set comment on %s' % work)
			work.comment = value
		work.commit()
		result['work'] = work
		return result

	def get_recent_tasks(self, user_id):
		#self._log.debug(str(user_id))
		from .old import qshot_readers
		return qshot_readers.recent_tasks(user_id,
										  query_name='App.api.get_recent_tasks')

	def get_user_tasks(self, user_id):
		#self._log.debug(str(user_id))
		from .old import qshot_readers
		return qshot_readers.user_tasks(user_id, query_name='App.api.get_user_tasks')