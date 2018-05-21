import time
import qshot
from qshot import constants as c
from qshot.qt import QtGui, QtCore, Qt
import qshot.api as api
import qshot.icons2 as qicons
import qshot.config_tasks as config_tasks
from qshot.entities.task.page import BOXNAMES
import qshot.loggers as _loggers
import task_sidebar_load

PROJECTCACHE = api.cache.ProjectCache()

class QueryThread(QtCore.QThread):
	gotResult = QtCore.Signal(list)
	_log = _loggers.register_logger('qshot.SIDEBAR.taskbox.QueryThread')

	def __init__(self, parent, query_string):
		super(QueryThread, self).__init__(parent)
		self._query_string = query_string

	def run(self):
		tm = time.time()
		result = api.execute(self._query_string,
		                     query_name='BoxLoader',
		                     scoped_session=True)
		tm = time.time()-tm
		log = self._log.info if tm>0.5 else self._log.debug
		log('Executed TaskBox query in {0:.2f}'.format(time.time()-tm))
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

	def buildQuery(self):
		self._QuErY = task_sidebar_load.BuildBoxQuery__FIND(self, self._taskSidebarGuiValues)
		return self._QuErY.format_query()

	def execute(self):
		self._log.debug('Execute TaskFilterBox query (not threaded)')
		tm = time.time()
		querystr =  self.buildQuery()
		result = api.execute(querystr, query_name='BoxLoader', scoped_session=False)

		# Call the cleanup methods - _entry_user, _entry_project, _entry_step, etc.
		# Which ones get called depend on what we're currently loading. These are
		# normally called by the `thread.gotResult` callback when running in
		# threaded mode.
		result = self._cleanup_results(result)
		msg = (('BuildBoxQuery__FIND/{what}'
	           '- finished executing query in {time:.2f} sec')
	           .format(what=self._what, time=time.time()-tm))
		print '-' *- 100
		print querystr
		print msg
		self._log.debug(querystr)
		self._log.notice(msg)
		return result

	def start(self):
		# This is a bit clunky, I know, but we've never bothered with threaded
		# calls to api and scoped sessions before. We must call api.find and get
		# the TaskList object in the main thread, then we execute the actual query
		# in the thread
		tm = time.time()
		querystr =  self.buildQuery()
		thread = QueryThread(self.parent(), querystr)
		thread.gotResult.connect(lambda x: self.thread_callback(x, tm))
		self._log.debug('Start TaskFilterBox thread')
		thread.start()

	def thread_callback(self, result, tm):
		#self.gotData.emit
		query_time = time.time()-tm
		print self._QuErY.format_query()
		print('Got TaskBox result {0:.2f} sec'.format(time.time()-tm))
		self._log.notice('Got TaskBox result {0:.2f} sec'.format(time.time()-tm))
		result = self._cleanup_results(result)
		self._log.info('Cleanup TaskBox result {0:.2f} sec'.format(time.time()-tm))
		self.gotData.emit(result)

	def _cleanup_results(self, records):
		#self._log.nag2('')
		entries = []
		nada = 0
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
		#self._log.nag2('')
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
		#self._log.nag2('')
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
		#self._log.nag2('')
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
		#self._log.nag2('')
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
		#self._log.nag2('')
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