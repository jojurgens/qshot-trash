# -*- coding: utf-8-*-
__all__ = ['MsSyncApp']

import os,sys,time
import datetime as dt
import weakref
_TM = time.time()

_tm = time.time()
import qshot.core
print 'Import qshot.core {0:.2f}'.format(time.time()-_tm); _tm = time.time()
import qshot
print 'Import qshot {0:.2f}'.format(time.time()-_tm); _tm = time.time()

import config as appconfig
from qshot import C
import qshot.apps.ms_project_sync.msproject as msproject
import sync as ms_sync
import config as appconfig
import gui as ms_gui
from __init__ import __version__


# ------------------------------------------------------------------------------

import qshot.loggers2 as _loggers
_LOGNAME = _loggers.getLogName(__file__)
LOG = _loggers.getLogger(_LOGNAME)


if appconfig.SEPARATE_APP:
	import app_base
	_base_class = app_base.BaseApplication
else:
	_base_class = qshot.core.Application

class MsSyncApp(_base_class):
	id_2018 = ['MsSync', __version__]
	_log = _loggers.register_logger(_LOGNAME+'.APP')

	_show_messages = {
        'tasklist_qshot_id': qshot.DEV,
    }
	_preference_defaults = {
	    'hours_per_day': appconfig.HOURS_PER_DAY,
	    'round_digits': appconfig.ROUND_DIGITS,
	    'decimal_point': appconfig.DOT,
	    'show_questions': appconfig.SHOW_QUESTIONS
	}

	def __init__(self, test=False, window=None, *args, **kwargs):
		_tm = time.time()
		super(MsSyncApp, self).__init__(*args, **kwargs)
		self._test = test
		self._users = {}
		print 'Init app {0:.2f}'.format(time.time()-_tm)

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
                             precommit = C.precommit_true)
		db_tasks = dict((t.id, t) for t in db_tasks)
		#db_tasks = qshot.sdict(db_tasks)
		db_users = [] # dict((usr.name, usr) for usr in User.find())
		message = ('Found {0} Qshot tasks/{1} users in {2:.1f} seconds'
                   .format(len(db_tasks), len(db_users), round(time.time()-tm, 1)))
		#self.log(1, message)
		return db_tasks

	def load(self, entity_type, project, columns=None, lazy=True, visible_only=True,
             active_only=appconfig.SKIP_INACTIVE, diff=True):
		# """
		# **OUTDATED DOCS:**
		#
		# Get tasks from MsProject, and corresponding Qshot tasks. Find matches
		# between the two, orphan Qshot tasks and orphan Ms tasks
		#
		# This should be refactored so that Qshot fetching is done separately, probably by app
		#
		# Sets bunch of properties:
		#
		#   * `ms_tasks` (dict) - All ms tasks that have a Qshot task id, as dict keyed by Qshot id
		#   * `ms_task_orphans` (list) - Ms task that have no Qshot task id.
		#   * `matches` (dict) - Ms and Qs tasks with matching Qshot task ids, as dict keyed by Qshot id
		#   * `ms_retired_tasks` (list) - Ms tasks that *do* have a Qshot id, but no match
		#      found in Qshot - most likely because the Qshot task has been retired.
		#   * `orphans_db` - Qshot tasks with no matching task found in MsProject

		# * Fetch user database records from Qshot db
		# * Connect to MsProject and fetch all tasks that are visible and active.
		#   Tasks that have no Qshot id set, are ignored.
		# * Fetch Qshot tasks with ids matching those found in MsProject
		# * Match the two to each other
		# """
		self._log.info('MsSyncApp.load > %s, %s' % (entity_type, project))
		self.gui.setBusyCursor(10000)
		self._load_args = locals().copy();  del(self._load_args['self'])

		# get cached users, or fetch from db if that hasn't been done yet
		users = {
            'users': self.get_qshot_users(),
            'by_shortname': self.get_qshot_users('by_shortname'),
            'by_ms_name': self.get_qshot_users('by_ms_name')}
		##self._unresolved = {'ms_user':[], 'qs_user': []}

		"""
		 * Get all visible tasks from MsProject, and all tasks and users from Qshot
		 * Match the two sets of tasks to each other, and identify matches,
		   Qshot orphans and MsProject orphans
		"""
		# Connect to MsProject and read visible rows
		self.ms = msproject.MsProject(lazy=True)
		# fixme: Gui options for visible_only, active_only
		self.ms.load(visible_only=True, active_only=active_only)

		# For those Ms rows that have Qshot task id set, fetch corresponding tasks from Qshot
		#  Fixme: This fails if NO visible tasks have Qshot id
		task_ids = self.ms.ms_tasks_w_qs_id.keys()
		qshot_tasks = self.get_qshot_tasks(entity_type, project, task_ids)

		# Match up Ms and Qs data
		self.tasklist = ms_sync.TaskSync(entity_type, project,
                                         self.ms.ms_tasks_w_qs_id, qshot_tasks, users)

		self.ms_tasks_w_qs_id = self.tasklist.ms_tasks
		self.qs_tasks = self.tasklist.qs_tasks

		# Get differences between the two data sets
		# FIXME: Maybe we should do diffing later, scripts that use this may not need it
		if diff:
			self.tasklist.diff(columns=columns,
                               error_callback=self._on_fail)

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
			self.gui.setBusyCursor()
##			QtCore.QTimer.singleShot(1000, lambda: window.setCursor(Qt.ArrowCursor))
##			QtGui.QApplication.processEvents() # ok
##			self.window.settingsWrite()
			pyfile = __file__.replace('.pyc','.py')
			os.startfile(pyfile)
			sys.exit(0)

	def page(self):
		"""
		Simply returns the Task page in the right panel, so that various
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


class MsGuiApp(qshot.core.Application):
	"""Experiment with NOT having the whole App/gui shebang on the main MsSync class"""
	id_2018 = ['MsSync', '%s/gui' % __version__]

	__version__ = qshot.__id__
	_log = _loggers.register_logger(_loggers.get_logname(__file__)+'.MsGuiApp')

	if appconfig.APP_PREFS:
		_preference_defaults = {
			'hours_per_day': appconfig.HOURS_PER_DAY,
			'round_digits': appconfig.ROUND_DIGITS,
			'decimal_point': appconfig.DOT,
			'show_questions': appconfig.SHOW_QUESTIONS,
			'show_changes_only': True,
			'zero_negative_remaining': appconfig.IGNORE_NEGATIVE_REMAINING,
			'fuckdolly': False,
			'_meta': [
			    {'code': 'show_changes_only'},
			    {'code': 'zero_negative_remaining',
			     'name': 'Set negative remaining/duration to 0',
			     'tip': "Set RemainingWork and Duration to 0 when the Qshot tasks's remaing value negative"},
			    {'code': 'hours_per_day', 'datatype': 'str'},
			    {'code': 'hours_per_day', 'name': 'Test!'},
			]
		}
	_show_messages = {
	    'tasklist_qshot_id': qshot.DEV,
	}

	def __init__(self, test=False, *args, **kwargs):
		self._log.debug('')
		_tm = time.time()
		super(MsGuiApp, self).__init__(*args, **kwargs)
		#self._test = test
		#self._users = {}
		self.syncApp = MsSyncApp() # ehhh...
		self.syncApp.gui = self.gui
		self.syncApp.window = self.window
		print 'Init app', round(time.time()-_tm, 3)

	def page(self):
		"""Simply returns the Task page in the right panel, so that various
		Task page functionality works. This method is needed when the Task page
		accesses App.page(), for eample for context menus"""
		self._log.nag('')
		return getattr(self.window, 'taskPage', None)

	def sync_to_project(self, *args, **kwargs):
		self._log.nag('')
		return self.syncApp.sync_to_project(*args, **kwargs)

	def sync_to_qshot(self, *args, **kwargs):
		self._log.nag('')
		return self.syncApp.sync_to_qshot(*args, **kwargs)

	def load(self, *args, **kwargs):
		self._log.nag('')
		return self.syncApp.load(*args, **kwargs)

	def reload(self):
		print 'NotImplemented: reload'
		#self._log.nag('')
		#return self.syncApp.reload()


_timing = {'tm': time.time(), 'total': time.time()}

def launch(parent=None, splashscreen=None):
	LOG.info('Launch gui')
	import qshot.gui.main_config as main_config
	import qshot.gui.misc
	import gui
	if not qshot.gui.misc.test_database_connection('noparent'):
		return None, None

	_timing['import'] = time.time()-_TM

	if parent is None:
		parent = qshot.qt.getWindowParent()

	# First initialize the application
	errorlogger = None if qshot.DEV else 'rollbar'
	if appconfig.SEPARATE_APP:
		APPX = MsGuiApp(parent, errorlogger=errorlogger)
	else:
		APPX = MsSyncApp(parent, errorlogger=errorlogger)

	# TODO: Dont use classmethods on ErrorLogger class.
	if errorlogger:
		APPX._errorlogger.__class__.environment = 'MsSync-%s' % __version__

	# Initialize the gui
	gui = gui.MsSyncWindow(parent=None)

	gui.config_global = main_config.GuiConfig(gui, APPX)

	gui.config_global.mainwindow_instance = gui

	gui.appx = APPX
	APPX.window = gui
	APPX.register_widget('MsProjectSync', gui)
	if appconfig.SEPARATE_APP:
		APPX.syncApp.window = gui # showBigMessage needs it, damn

	##APPX.connect_signal(gui.sync_to_project, 'sync_to_project)
	##APPX.connect_signal(gui.sync_to_qshot, APPX.sync_to_qshot)

	# TODO 2017: This wont work when restarting app. Neeed to figure out way of doing this
	gui.sync_to_project.connect(APPX.sync_to_project)
	gui.sync_to_qshot.connect(APPX.sync_to_qshot)

	# Build the gui
	gui.buildMainGui()
	_timing['build'] = round(time.time()-_timing['tm'], 2)
	APPX.gui.apply_dark_scheme()

	_timing['tm'] = time.time()
	try:
		gui.load()
	except Exception as err:
		# Don't worry as long as we're still developing this - we just want the
		# gui to show even if load isn't working
		print 'Initial load failed'
		LOG.exception(err)

	gui.show()
	# Show it
	if splashscreen is not None:
		splashscreen.hide()
		splashscreen.deleteLater()

	_timing['load'] = round(time.time()-_timing['tm'], 2)
	_timing['total'] = _timing['import'] + _timing['build'] + _timing['load']
	_timing['text'] = 'import: {import}, build: {build}, load: {load}, total: {total}'.format(**_timing)
	gui.setWindowTitle('%s - %s' % (gui.windowTitle(), _timing['text']))

	if hasattr(gui, '_errorMessage'):
		APPX.gui.show_error(gui._errorMessage, 'Nope, Sorry...')
		del(gui._errorMessage)
	return APPX, gui

if __name__=='__main__':
	appx, gui = launch(None, _splashscreen)
	import qshot.lib.debug
	qshot.lib.debug.show_logwindow()
	appx.gui._GUI_exec_()