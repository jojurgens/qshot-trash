# -*- coding: utf-8-*-
__all__ = ['MsSyncApp', 'show_gui']

import os,sys,time
import datetime as dt
import weakref
_TM = time.time()
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

_tm = time.time()
import qshot.core
print 'Import qshot.core', round(time.time()-_tm, 3); _tm = time.time()
import qshot
print 'Import qshot', round(time.time()-_tm, 3); _tm = time.time()

import config as appconfig

if __name__=='__main__':
	from _qshot_bootstrap import _show_splashscreen
	qapp, _splashscreen = _show_splashscreen(appconfig._splashscreen)

import qshot.apps.ms_project_sync.msproject as msproject
import sync3 as ms_sync3
import config as appconfig
import gui as ms_gui

# ------------------------------------------------------------------------------

import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)


if appconfig.SEPARATE_APP:
	_base_class = qshot.core.BaseApplication
else:
	_base_class = qshot.core.Application

class MsSyncApp(_base_class):
	__id__ = qshot.__id__[0], qshot.__id__[1]+'-MsSync'
	#__name__ = 'MsSyncApp'
	__version__ = qshot.__id__
	_log = _loggers.register_logger(_LOGNAME+'.APP')

	_show_messages = {
	    'tasklist_qshot_id': qshot.DEV,
	}

	def __init__(self, test=False, window=None, *args, **kwargs):
		_tm = time.time()
		super(MsSyncApp, self).__init__(*args, **kwargs)
		self._test = test
		self._users = {}
		print 'Init app', round(time.time()-_tm, 3)

	#@appconfig.cache
	def get_qshot_users(self, what='users', refresh=False):
		self._log.debug('')
		if not self._users or refresh:
			users = self.api.find('User', [['ms_project_name','is_not','']])
			self._users = {'users': users,
			               'by_ms_name': dict((x.ms_project_name.lower(), x) for x in users),
			               'by_shortname': dict((x.shortname.lower(), x) for x in users)}
		return self._users[what]

	#@appconfig.cache
	def get_qshot_tasks(self, entity_type, projectname, task_ids=None):
		"""Get Qshot tasks for those tasks that are defined by the `Qshot Task Id`
		property on the Ms tasks."""
		# Todo: Use app.find/api for this
		self._log.debug('')
		tm = time.time()
		#self.log(1, 'Find Qshot tasks')
		from qshot.sql.model import Task, User
		task_ids = task_ids or self.tasklist.ms_tasks.keys()
		db_tasks = Task.find(Task.id.in_(task_ids),
		                     joinedload = ['users'],#,'asset'],
		                     precommit = True)
		db_tasks = dict((t.id, t) for t in db_tasks)
		#db_tasks = qshot.sdict(db_tasks)
		db_users = [] # dict((usr.name, usr) for usr in User.find(precommit=False))
		message = ('Found %i Qshot tasks/%i users in %s seconds'
		           % (len(db_tasks), len(db_users), round(time.time()-tm, 1)))
		#self.log(1, message)
		return db_tasks

	def load(self, entity_type, project, columns=None, lazy=True, visible_only=True,
	         active_only=appconfig.SKIP_INACTIVE, diff=True):
		"""
		**OUTDATED DOCS:**

		Get tasks from MsProject, and corresponding Qshot tasks. Find matches
		between the two, orphan Qshot tasks and orphan Ms tasks

		This should be refactored so that Qshot fetching is done separately, probably by app

		Sets bunch of properties:

		  * `ms_tasks` (dict) - All ms tasks that have a Qshot task id, as dict keyed by Qshot id
		  * `ms_task_orphans` (list) - Ms task that have no Qshot task id.
		  * `matches` (dict) - Ms and Qs tasks with matching Qshot task ids, as dict keyed by Qshot id
		  * `ms_retired_tasks` (list) - Ms tasks that *do* have a Qshot id, but no match
		     found in Qshot - most likely because the Qshot task has been retired.
		  * `orphans_db` - Qshot tasks with no matching task found in MsProject

		This method is called automatically by ``__init__`` unless ``lazy`` is False
		"""
		"""
		* Fetch user database records from Qshot db
		* Connect to MsProject and fetch all tasks that are visible and active.
		  Tasks that have no Qshot id set, are ignored.
		* Fetch Qshot tasks with ids matching those found in MsProject
		* Match the two to each other
		"""
		self._log.info('MsSyncApp.load > %s, %s' % (entity_type, project))
		self.gui.setBusyCursor(10000)
		self._load_args = locals().copy();  del(self._load_args['self'])

		# get cached users, or fetch from db if that hasn't been done yet
		users = {
		    'users': self.get_qshot_users(),
		    'by_shortname': self.get_qshot_users('by_shortname'),
		    'by_ms_name': self.get_qshot_users('by_ms_name')}
		##self._unresolved = {'ms_user':[], 'qs_user': []}

		# Get all visible tasks from MsProject, and all tasks and users from Qshot
		# Match the two sets of tasks to each other, and identify matches,
		# Qshot orphans and MsProject orphans

		if appconfig.SYNC == 3:
			self._log.debug('Using ms_sync3')
			self.ms = msproject.MsProject(lazy=True)
			# fixme: Gui options for visible_only, active_only
			self.ms.load(visible_only=True, active_only=True)

			# Fixme: This fails if NO visible tasks have Qshot id
			task_ids = self.ms.ms_tasks_w_qs_id.keys()
			qshot_tasks = self.get_qshot_tasks(entity_type, project, task_ids)

			self.tasklist = ms_sync3.TaskSync3(entity_type, project,
			                                   self.ms.ms_tasks_w_qs_id, qshot_tasks, users)
##		elif appconfig.SYNC == 2:
##			self._log.debug('Using ms_sync2')
##			import sync2 as ms_sync2
##			self.tasklist = ms_sync2.TaskSync2(entity_type, project, lazy=True, APPX=self)
##			self.tasklist.main()
##
##		else:
##			self._log.debug('Using ms_sync1')
##			import sync as ms_sync1
##			self.tasklist = ms_sync1.TaskSync1(entity_type, project, lazy=True, APPX=self)
##			self.tasklist.main()
##			self.tasklist.connect()

		self.ms_tasks_w_qs_id = self.tasklist.ms_tasks
		self.qs_tasks = self.tasklist.qs_tasks
		# FIXME: Maybe we should do diffing later, scripts that use this may not need it
		if diff:
			self.tasklist.diff(columns=columns, error_callback=self._on_fail)

##		if self.window: # todo improve
		self.gui.setArrowCursor()
		if self.tasklist.warnings and self._show_messages['tasklist_qshot_id']:
			self.showBigMessage('Fetched MsProject tasks, but got %i warnings' % len(self.tasklist.warnings),
					                '\n'.join(sorted(self.tasklist.warnings)))
		if diff:
			return self.tasklist.changes
		else:
			return self.tasklist

	def reload(self):
		self.load(**self._load_args)

	def _on_fail(self, message, error):
		self._log.debug('')
		self.show_error(message, title='Goddamnit')

	if not appconfig.SEPARATE_APP:
		def build_gui(self):
			self._log.debug('')
			self._log.debug('')
			self.window = ms_gui.MsSyncWindow(self._parent_widget, self)
			self.window._closed.connect(self.shutdown)
			self.window.signal_command.connect(lambda *x: self.execute_command(*x))

		def _install_commands(self):
			pass

		def set_project(self, project):
			pass

	def sync_to_project(self, changes=None, callback=None):
		self._log.debug('')
		result = self.tasklist.sync_to_project(changes=changes)
		if callback:
			callback(self.tasklist._messages, 'qs2ms')
		return result

	def sync_to_qshot(self, changes=None, callback=None):
		self._log.debug('')
		self.tasklist.sync_to_qshot(changes=changes)
		if callback:
			callback(self.tasklist._messages, 'ms2qs')
		return self.tasklist._messages

	if not appconfig.SEPARATE_APP:
		def _something_happened(self, operation, data):
			self._log.debug('')
			window = self.window
			if operation == 'log':
				self.window.logEntry(data.pop('operation'), data)
				return

		def restart(self, **swallow):
			self._log.debug('')
			self._log.debug('')
			self.setBusyCursor()
##			QtCore.QTimer.singleShot(1000, lambda: window.setCursor(Qt.ArrowCursor))
##			QtGui.QApplication.processEvents() # ok
##			self.window.settingsWrite()
			pyfile = __file__.replace('.pyc','.py')
			os.startfile(pyfile)
			sys.exit(0)

	def page(self):
		"""Simply returns the Task page in the right panel, so that various
		Task page functionality works. This method is needed when the Task page
		accesses App.page(), for eample for context menus"""
		return getattr(self.window, 'taskPage', None)

	def showBigMessage(self, text, details):
		# Todo: Implement this on main app - too many ways of doing this
		if getattr(self, 'window', None):
			import qshot.qt.window as qtwin
			win = qtwin.MessageDialog(self.window,
				                      title = 'Qshot Rulez',
				                      message = text,
				                      height = 500,
				                      width = 600,
				                      text = details,
				                      showOk = True,
				                      showCancel = False,
				                      offerRestart = False,
				                      showDetails = True)
		else:
			print text
			print details


if __name__=='__main__':
	app = MsSyncApp()
	app.load('Asset', 'kutoppen')
	app