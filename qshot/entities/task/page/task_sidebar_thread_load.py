import time
import qshot
from qshot import constants as c
from qshot.qt import QtGui, QtCore, Qt
import qshot.api as api
import qshot.icons2 as qicons
import qshot.config_tasks as config_tasks
from task_sidebar_load import _add_timing
from qshot.entities.task.page import BOXNAMES
import qshot.loggers as _loggers
import task_sidebar_load

PROJECTCACHE = api.cache.ProjectCache()

class QueryThread(QtCore.QThread):
	gotResult = QtCore.Signal(list)

	def __init__(self, parent, query_string):
		super(QueryThread, self).__init__(parent)
		self._query_string = query_string

	def run(self):
		result = api.execute(self._query_string,
		                     query_name='BoxLoader',
		                     scoped_session=True)
		self.gotResult.emit(result)


class BoxLoader(QtCore.QObject):
	_log = _loggers.register_logger('qshot.SIDEBAR.taskbox.BoxLoader')
	gotData = QtCore.Signal(list)

	def __init__(self, parent, what, taskSidebarGuiValues,
	             restoringSettings, debug_printing):#, parent_sidebar, parent_box, _debug_printing=True):#, projectnames):
		super(BoxLoader, self).__init__(parent)
		assert '2' not in what
		assert isinstance(what, str)
		assert isinstance(taskSidebarGuiValues, dict)
		assert isinstance(restoringSettings, bool)
		assert isinstance(debug_printing, bool)

		self.DICT = self.__dict__
		self._what = what
		self._parent = parent
		self._taskSidebarGuiValues = taskSidebarGuiValues
		self._restoringSettings = restoringSettings
		self._debug_printing = debug_printing
		self._log.debug_printing = debug_printing

		self._query = task_sidebar_load.BuildBoxQuery__FIND(self, self._taskSidebarGuiValues,
		                                                   scoped_session=True)

	def execute(self):
		querystr =  self._query.format_query() # print querystr
		result = api.execute(querystr, query_name='BoxLoader', scoped_session=False)

		# Call the cleanup methods - _entry_user, _entry_project, _entry_step, etc.
		# Which ones get called depend on what we're currently loading. These are
		# normally called by the `thread.gotResult` callback when running in
		# threaded mode.
		result = self._cleanup_results(result)
		return result

	def start(self):
		# This is a bit clunky, I know, but we've never bothered with threaded
		# calls to api and scoped sessions before. We must call api.find and get
		# the TaskList object in the main thread, then we execute the actual query
		# in the thread
		self._query = task_sidebar_load.BuildBoxQuery__FIND(self, self._taskSidebarGuiValues,
		                                                   scoped_session=True)

##		print '\nLOADER', self._what, self, self._query

		querystr =  self._query.format_query()
		thread = QueryThread(self.parent(), querystr)
		thread.gotResult.connect(self.thread_callback)
		thread.start()

	def thread_callback(self, result):
		#self.gotData.emit
		result = self._cleanup_results(result)
		self.gotData.emit(result)

	def _cleanup_results(self, records):
		#self._log.debug3('')
		entries = []
		nada = 0
		#if not RAW_TASK_QUERY:
		for rec in records:
			if 'count_1' in rec:
				rec['count'] = int(rec.pop('count_1'))
			for k,v in rec.items():
				if k.startswith('count(Task.'):
					rec['count'] = rec.pop(k)
				elif k.startswith('Task.'):
					rec[k.split('.')[1]] = rec.pop(k)

		if self._what==c.t_users:
			records = sorted(records, key=lambda x: x['usernames'])

		for i, r in enumerate(records):
			if self._what==c.t_status:
				nada, entries = self._entry_status(i, r, nada, entries)
			elif self._what==c.t_users:
				nada, entries = self._entry_user(i, r, nada, entries)
			elif self._what==c.t_project:
				nada, entries = self._entry_project(i, r, nada, entries)
			elif self._what.startswith('step'):
				nada, entries = self._entry_step(i, r, nada, entries)

		if nada:
			self._add_none(entries, nada)

		entries = sorted(entries, key=lambda x: x['weight'])
		return entries


	def _entry_status(self, i, record, nada, entries):
		"""Return grid data entry, with weight (for sorting) and icon"""
		#self._log.debug3('')
		if record['status'] in (None, '', '-1'):
			nada += record['count']
		else:
			if record['status'] not in config_tasks.STATUSES:
				print 'giga ERROR: Unknown Task status: %s' % record['status']
				return nada, entries
			status = config_tasks.STATUSES[record['status']]

			entries.append({
				'id': status.code, # silly, this was probably used by some sort hack. SHou ld just be same as weight
				'code': status.code,
				'name': status.name,
				'icon': status.icon,
				'weight': status.weight,
				'count': int(record['count']),
				c.HASH_TYPE: 'Status',
				'hello': '3st1'
			})
		return nada, entries


	def _entry_step(self, i, record, nada, entries):
		"""Return grid data entry, with weight (for sorting) and icon"""
		#self._log.debug3('')
		if record['step'] in (None, '', '-1'):
			nada += record['count']
		else:
			step_code = record['step']
			entity_type = self._what.split('_')[1].capitalize()
			step = config_tasks.STEPS3[entity_type].get(step_code, {})

			if not step:
				entries.append({
					'id': 0,
					'code': step_code, # cheap sort hack
					'name': step_code,
					'weight': 0,
					'count': int(record['count']),
					c.HASH_TYPE: 'Step',
					'hello': 'f2ga'
				})
			else:
				entries.append({
					'id': step.id,
					'code': step.code, # cheap sort hack
					'name': step.name,
					'icon': step.icon,
					'weight': step.weight,
					'count': int(record['count']),
					c.HASH_TYPE: 'Step',
					'hello': 'on42'
				})
		return nada, entries


	def _entry_user(self, i, record, nada, entries):
		"""Return grid data entry, with weight (for sorting) and icon"""
		#self._log.debug3('')
		ent = record['usernames']
		if ent in (None, '', '-1'):
			nada += record['count']
		else:
			entries.append({
				'id': ent,
				'code': ent,
				'name': ent,
				'icon': qicons.qshot.User,
				'weight': i,
				'count': int(record['count']),
				c.HASH_TYPE: 'User',
				'hello': 'bv78'
			})
		return nada, entries


	def _entry_project(self, i, record, nada, entries):
		"""Return grid data entry, with weight (for sorting) and icon"""
		#self._log.debug3('')
		if not record['project_id']:
			return nada, entries
		prj = PROJECTCACHE.get(record['project_id'])
		if prj:
			entries.append({
				'id': prj['id'],
				'code': prj['code'],
				'name': prj['name'],
				'icon': qicons.getProjectIcon('project_type', prj['project_type']),
				'weight': i,
				'count': int(record['count']),
				c.HASH_TYPE: 'Project',
				'hello': 'k301'
			})
		return nada, entries


	def _add_none(self, entries, count):
		"""Return grid data entry, with weight (for sorting) and icon"""
		#self._log.debug3('')
		entries.append({
			'id': 'none',
			'code': 'none',
			'name': '(none)',
			'icon': None,
			'weight': -1,
			'count': count,
			c.HASH_TYPE: 'nOnEpLaCeHoLdEr',
			'hello': 'k401'
		})



"""
``filters`` is kind of a mess, containing both actual filters and
various gui data. Obviously this ought to be cleaned up, but I'm not entirely
certain about side effects.

Currently, filters may look like this...
{c.t_showType_asset: False,
 c.t_steps_asset: [],
 'conditions': {'conditions': [['projectname', 'is', [u'big_buck_bunny']],
							  ['status', 'is_not', ['omt', 'hld', 'fin', 'cmpt', '-1', 'none', '$NULL']],
							  ['link_type', 'is_not', ['Sequence']],
							  ['usernames', 'is', [u'Jo']],
							  ['step', 'is_not',  ['breakdown', 'editorial', 'shoot', 'xsheet']]],
			   'operator': 'and'},
 c.t_dates: {},
 c.t_default_projects: False,
 'my_tasks': True,
 c.t_showType_other: False,
 c.t_project: [u'big_buck_bunny'],
 c.t_showType_shot: False,
 c.t_steps_asset: [],
 c.t_steps_shot: [],
 c.t_status: [],
 'text_search': u'',
 c.t_users: [u'Jo'],
 'workStatusesOnly': True}

And args passed to api.find look like this:
{'columns': [<sqlalchemy.sql.functions.count at 0xbb123c8; count>,
			 <sqlalchemy.orm.attributes.InstrumentedAttribute object at 0x00000000057756D0>],
 'conditions': {'conditions': [['projectname', 'is', [u'big_buck_bunny']],
							   ['status', 'is', ['rev']],
							   ['link_type', 'is_not', ['Sequence']],
							   ['usernames', 'is', [u'Jo']],
							   ['step',
								'is_not',
								['breakdown',
								 'editorial',
								 'shoot',
								 'xsheet']]],
				'operator': 'and'},
 'dates': {},
 'qq_group_by': [<sqlalchemy.orm.attributes.InstrumentedAttribute object at 0x00000000057756D0>],
 'query_name': 'q::task.sidebar.BuildBoxQuery (UserBox)',
 'text_search': u''}
"""