import time
import qshot
import qshot.api
from qshot import loggers
import qshot.sql.helpers as sqh
from qshot.apps.qclock_old import qshot_readers
from . import filemaker


class Api(object):
	_log = loggers.getLogger(__name__+'.Api')

	def __init__(self, report):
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
		self._log.info('set_column_value %s %s %s %s' % (entity_type, ids, column, value))
		sqh.replace_sessions()
		args = locals().copy(); del args['self'], args['return_type']
		from qshot.api import db
		result = db.set_column_value(**args)

		ids = map(str, ids)
		self.report('set_column_value',
					{'column': column, 'value': value,
					 'ids': ','.join(ids),
					 'result': result})
		return result
	"""
	def create_work_entry(self, **kwargs):
		from qshot.api.taskwork import find_or_create
		work, new = find_or_create(return_type='entdict',
								   debug={'return_new': True}, **kwargs)
		self.report('create_taskwork_entry',
					{'record': qshot._entity_hash(work),
					 'new': new, 'args': kwargs})
		return work, new

	def _copy_previous_tasks(self, user, date):
		from qshot.api.taskwork import copy_previous_day
		new_entries, messages = copy_previous_day(user, date)
		return new_entries, messages
	"""
	def sync_tasks(self, context, user_id=None, date=None, callback=None):
		sqh.replace_sessions()
		self._log.debug(str(context))
		from qshot.apps.qclock_old import sync_hours
		tm = time.time()
		syncer = sync_hours.ShitShakerSync(user_id or context.user['id'],
										   date or context.date) # Evil code warning!
		syncer.sync()
		self.report('sync_tasks', {
			'time': time.time()-tm,
			'data': syncer.report(return_data=True)
		})
		if callback:
			callback(syncer)
		else:
			errors = []
			for sync in syncer.syncers:
				errors.extend(sync.errors)
			if errors:
				raise RuntimeError(' - '.join(errors))
		return syncer
	"""
	def get_task_hours(self, user, date):
		self._log.debug('%s %s' % (user['shortname'], date))
		'''
		Get task work entries from Qshot's database. This is more or less what
		QClock 2 will work with.
		'''
		filters = {
	        'conditions': {
	            'conditions': [
	                {'_hello': u'qcock/e729',
	                 'conditions': [['user_id', 'is', user['id']],
	                                ['date', 'is', date]],
	                 'operator': 'all'}]}}
		result = self.find('TaskWork', filters, map_entity=False)
		result.execute()
		return result._raw or []
	"""
	# Qore Activities .........................................................
	def get_weekview_entries(self, user, week, hide_empty=False):
		self._log.debug('%s %i' % (user['shortname'], week))
		"""
		Fetch data formatted the way it will be in Qclock 2. This is currently
		used for the week view.
		"""
		sqh.replace_sessions()
		from . import merge_hours
		reload(merge_hours)
		data = merge_hours.get_weekview_hours(user=user, week=week,
											  hide_empty=hide_empty)
		return data

	def save_weekview_entries(self, what, user, day, value, rows, callback):
		sqh.replace_sessions()
		# only supporting single rows for now
		row = rows[0]
		if row['source']=='qore':
			day_entry = row['days'][day]
			day_number = day_entry['date'].day

			if what=='hours' and isinstance(value, basestring):
				if value=='':
					value = 0
				elif all([x in list('01234567890,') for x in value]):
					value = float(value.replace(',', '.'))

			statement = [u'UPDATE qa_hours SET']
			if what=='comment':
				statement.append(u"sheet_day_{0}_text='{1}'".format(day_number, value))
			else:
				statement.append(u"sheet_day_{0}={1}".format(day_number, value))
			statement.append(u'WHERE id=%i' % day_entry['qa_hours_id'])
			print(' '.join(statement)+' # 83ae3f919')
			self._log.info(' '.join(statement))
			filemaker.execute_fm_query(' '.join(statement), commit=True)
			if callback:
				callback(' '.join(statement))
		else:
			work = qshot.api.taskwork.find_or_create(user = user,
													 task = row['task'],
													 date = row['days'][day]['date'],
													 add_to_session = True,
													 return_type = 'declarative',
													 commit = False)
			if what=='hours':
				self._log.info('Set hours=%s on %s' % (value, work))
				callback('Set hours=%s on %s' % (value, work))
				work.hours = value
			else:
				self._log.info('Set comment on %s' % work)
				callback('Set hours=%s on %s' % (value, work))
				work.comment = value
			work.commit()
			self.sync_tasks(None, row['user_id'],
							row['days'][day]['date'], None)


##	def save_comment(self, user, day, text, rows, **xx):#Wqore_id, qshot_id, text):
##		self.save_weekview_entries('comment', user, day, text, rows, callback=None)

	"""
	def _activity_hours_filters(self, user, date):
		filters = {
		    'add_missing_days': True,
		    'filter_days': [date.day],
		    'conditions': {
		        'conditions': [
		            {'_hello': u'qcock/12w1',
		             'conditions': [['sheet_employee_id', 'is', user['fm']],
		                            ['sheet_year', 'is', date.year],
		                            ['sheet_month', 'is', date.month],
		                            {'conditions': [
		                                ['sheet_day_%i' % date.day, 'is_not', (None, 0)],
		                                ['sheet_day_%i_text' % date.day, 'is_not', (None, '')]],
		                             'operator': 'any'
		                             }],
		             'operator': 'all',
		             'HACK__DAY': date.day,
		             'FILTERHACK2021':[
		                 ['sheet_employee_id', 'is', user['fm']],
		                 ['sheet_year', 'is', date.year],
		                 ['sheet_month', 'is', date.month],
		                 {'conditions': [
		                     ['sheet_day_%i' % date.day, 'is', (None, 0)],
		                     ['sheet_day_%i_text' % date.day, 'is', (None, '')]],
		                  'operator': 'all'
		                  }],
		             'operator': 'all'
		             }
		        ]}}
		return filters

	def get_activitity_hours(self, filters, user=None, date=None):
		self._log.debug('')
		if not filters:
			filters = self._activity_hours_filters(user, date)
		from qshot.apps.qclock_old.qshot_readers import get_fmhours_normalized
		shithack = get_fmhours_normalized(filters, query_name='App.api.get_activitity_hours')
		return shithack

	def _update_fm_activities(self, entities, column, value):
		self._log.debug('%s = %s' % (column, value))
		'''Save data back to Qore'''
		from qshot.apps.qclock_old import update_fm_activities
		update_fm_activities.shitball(entities, column, value)

		ids = map(str, [x['id'] for x in entities])
		self.report('update_fm_activities',
					{'column': column, 'value': value,
					 'ids': ','.join(ids)})

	# Qshot stuff..............................................................
	def get_task_steps(self, entity_type, project, asset_type):
		self._log.debug('%s %s %s' % (entity_type, project['code'], asset_type))
		return qshot_readers.taskwork_steps(entity_type, project, asset_type,
											query_name='App.api.get_task_steps')

	def get_recent_tasks(self, user_id):
		self._log.debug(str(user_id))
		return qshot_readers.recent_tasks(user_id,
										  query_name='App.api.get_recent_tasks')

	def get_user_tasks(self, user_id):
		self._log.debug(str(user_id))
		return qshot_readers.user_tasks(user_id, query_name='App.api.get_user_tasks')
	"""