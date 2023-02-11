from __future__ import absolute_import, print_function
from qshot.qsix import basestring, reload, map2

import time
import qshot
import qshot.api
from qshot.api import taskwork
from qshot.lib import qdebug
from qshot import loggers
import qshot.sql.helpers as sqh
if not qshot._DEPRECATE_QORE:
	from qshot.apps.qclock_old import qshot_readers
	from . import filemaker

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

	if not qshot._DEPRECATE_QORE:
		def sync_tasks(self, user_id=None, date=None,
					   callback=None, ignore_errors=False):
			"""
			Syncs tasks to Qore.
			``user_id``: The ID of the user whose tasks should be synced.
			``date``: The date to sync tasks for.
			``callback``: A function to call after the tasks have been synced.
			``ignore_errors``: Whether to ignore errors that occur during the sync.
			Returns: The syncer object
			""" # ai docs
			sqh.replace_sessions()
			self._log.debug('Sync tasks for user %i on %s' % (user_id, date))
			from qshot.apps.qclock_old import sync_hours
			tm = time.time()
			syncer = sync_hours.ShitShakerSync(user_id, date) # Evil code warning!
			syncer.sync()
			self.report('sync_tasks', {
				'time': time.time()-tm,
				'data': syncer.report(return_data=True)
			})
			if not ignore_errors:
				errors = []
				for sync in syncer.syncers:
					errors.extend(sync.errors)
				if errors:
					# extract some data so that we have access to it in RollBar
					_SYNCER_DICT = syncer.__dict__
					_SYNCERS = []
					for x in syncer.syncers:
						_SYNCERS.append(x.__dict__)
						_SYNCERS[-1]['fm'] = x.fm.__dict__
					raise RuntimeError(' - '.join(errors))
			if callback:
				callback(syncer)
			return syncer

	# Qore Activities .........................................................
	def get_weekview_entries(self, user, week, hide_empty=False):
		self._log.debug('%s %i' % (user['shortname'], week))
		"""
		Fetch data formatted the way it will be displayed in Qclock 2. This is currently
		used for the week view. Skips empty entries if ``hide_empty`` is True
		""" # ai docs
		sqh.replace_sessions()
		from . import merge_hours
		#if qshot._DEPRECATE_QORE:
		data = merge_hours.get_weekview_hours(user=user, week=week,
											  hide_empty=hide_empty)
		return data

	def save_weekview_entries(self, what, user, day, value, rows, callback=None):
		# only supporting single rows for now
		result = {'message': '', 'work': None}
		row = rows[0]
		if row['source']=='qore':
			if qshot._DEPRECATE_QORE:
				qshot.RAISE_HELL('raisin')

			day_entry = row['days'][day]
			day_number = day_entry['date'].day

			if what=='hours' and isinstance(value, basestring):
				if value=='':
					value = 0
				elif all([x in list('01234567890,') for x in value]):
					value = float(value.replace(',', '.'))

			statement = [u'UPDATE qa_hours SET']
			if what=='comment':
				value = value.replace('"', "'") # type: ignore
				statement.append(u'sheet_day_{0}_text="{1}"'.format(day_number, value))
			else:
				if not value:
					statement.append(u"sheet_day_{0}=NULL".format(day_number, value))
				else:
					statement.append(u"sheet_day_{0}={1}".format(day_number, value))
			statement.append(u'WHERE id=%i' % day_entry['qa_hours_id'])

			qdebug.stupid_unicode_printer(u' '.join(statement)+' # 83ae3f919')
			self._log.info(u' '.join(statement))
			filemaker.execute_fm_query(' '.join(statement), commit=True)
			print(' '.join(statement) + ' #W0281')
			result['message'] = (' '.join(statement)) if qshot.DEBUGMODE else 'Saved to Qore'
		else:
			sqh.replace_sessions()
			work = taskwork.find_or_create(user = user,
										   task = row['task'],
										   date = row['days'][day]['date'],
										   add_to_session = True,
										   return_type = 'declarative',
										   commit = False) # type: qshot.sql.model.TaskWork
			if what=='hours':
				self._log.info('Set hours=%s on %s' % (value, work))
				# Callback is usually app._weekview_edited_callback
				result['message'] = ('Set hours=%s on %s' % (value, work))
				work.hours = value
			else:
				self._log.info('Set comment on %s' % work)
				result['message'] = ('Set comment=%s on %s' % (value, work))
				work.comment = value
			work.commit()
			result['work'] = work
		return result

	def get_recent_tasks(self, user_id):
		#self._log.debug(str(user_id))
		return qshot_readers.recent_tasks(user_id,
										  query_name='App.api.get_recent_tasks')

	def get_user_tasks(self, user_id):
		#self._log.debug(str(user_id))
		return qshot_readers.user_tasks(user_id, query_name='App.api.get_user_tasks')
