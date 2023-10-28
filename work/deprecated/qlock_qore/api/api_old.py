"""
This isn't actually an old api, but it includes queries used by the
old QClock gui only. If you can think of a better name, let me know
"""
import time
import qshot
import qshot.api
from qshot import loggers
from qshot.apps.qproject.qore_sync.qcock
 import qshot_readers
from . import filemaker
from . import api
from qshot.qsix import map2


class Api(api.Api):
	_log = loggers.getLogger(__name__+'.Api')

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

	def sync_tasks(self, user_id=None, date=None, **xx):
		"""Old api"""
		self._log.debug('sync_tasks old')
		from qshot.apps.qproject.qore_sync.qcock
 import sync_hours
		tm = time.time()
		syncer = sync_hours.ShitShakerSync(user_id or context.user['id'],
										   date or context.date) # Evil code warning!
		syncer.sync()
		self.report('sync_tasks', {
			'time': time.time()-tm,
			'data': syncer.report(return_data=True)
		})
		return syncer

	def get_task_hours(self, user, date):
		self._log.debug('%s %s' % (user['shortname'], date))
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
		from qshot.apps.qproject.qore_sync.qcock
.qshot_readers import get_fmhours_normalized
		shithack = get_fmhours_normalized(filters, query_name='App.api.get_activitity_hours')
		return shithack

	def _update_fm_activities(self, entities, column, value):
		self._log.debug('%s = %s' % (column, value))
		"""Save data back to Qore"""
		from qshot.apps.qproject.qore_sync.qcock
 import update_fm_activities
		update_fm_activities.shitball(entities, column, value)

		ids = map2(str, [x['id'] for x in entities])
		self.report('update_fm_activities',
					{'column': column, 'value': value,
					 'ids': ','.join(ids)})

	# Qshot stuff..............................................................
	def get_task_steps(self, entity_type, project, asset_type):
		self._log.debug('get_task_steps %s %s %s' % (entity_type, project['code'], asset_type))
		return qshot_readers.taskwork_steps(entity_type, project, asset_type,
											query_name='App.api.get_task_steps')

	def get_recent_tasks(self, user_id):
		self._log.debug(str(user_id))
		return qshot_readers.recent_tasks(user_id,
										  query_name='App.api.get_recent_tasks')

	def get_user_tasks(self, user_id):
		self._log.debug(str(user_id))
		return qshot_readers.user_tasks(user_id, query_name='App.api.get_user_tasks')