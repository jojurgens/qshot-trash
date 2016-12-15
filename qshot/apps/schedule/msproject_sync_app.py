# -*- coding: utf-8-*-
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
import _qshot_core
print 'Import _qshot_core', round(time.time()-_tm, 3); _tm = time.time()
import qshot
qshot.NO_SPLASHSCREEN = True
print 'Import qshot', round(time.time()-_tm, 3); _tm = time.time()

def _show_splashscreen():
	x,y,z, qapp = _qshot_core._init_qt()
	del(x,y,z)
	_splashscreen  = _qshot_core._show_splashscreen('schedule.jpg')
	return qapp, _splashscreen

if __name__=='__main__':
	qapp, _splashscreen = _show_splashscreen()

_tm = time.time()
import qshot.loggers as loggers
print 'Import qshot.loggers', round(time.time()-_tm, 3)

if 'schedule' in __file__:
	import msproject_sync as ms_sync
	import msproject_sync_config as appconfig
	import msproject_sync_gui as ms_gui

# ------------------------------------------------------------------------------

_LOGNAME = loggers.get_logname(__file__)

class MsSyncApp(_qshot_core.Application):
	__id__ = qshot.__id__[0], qshot.__id__[1]+'-MsSync'
	__version__ = qshot.__id__
	_log = loggers.register_logger(_LOGNAME+'.APP')

	def __init__(self, test=False, *args, **kwargs):
		_tm = time.time()
		super(MsSyncApp, self).__init__(*args, **kwargs)
		self._test = test
		self._users = {}
		print 'Init app', round(time.time()-_tm, 3)

	#@appconfig.cache
	def get_qshot_users(self, what='users', refresh=False):
		import qshot.api as api
		#from qshot.api._base import resolve_entity
		if not self._users or refresh:
			self._users = {
			    'users': api.find('User', [['ms_project_name','is_not','']])}
			self._users['by_ms_name'] = self._users['users'].to_dict('ms_project_name')
			self._users['by_shortname'] = self._users['users'].to_dict('shortname')
		return self._users[what]


	#@appconfig.cache
	def get_qshot_tasks(self, entity_type, projectname):
		tm = time.time()
		#self.log(1, 'Find Qshot tasks')
		from qshot.sql.model import Task, User
		task_ids = self.tasklist.ms_tasks.keys()
		db_tasks = Task.find(Task.id.in_(task_ids),
		                     joinedload = ['users'],#,'asset'],
		                     precommit = False)
		db_tasks = dict((t.id, t) for t in db_tasks)
		db_tasks = qshot.sdict(db_tasks)
		db_users = [] # dict((usr.name, usr) for usr in User.find(precommit=False))
		message = 'Found %i Qshot tasks/%i users in %s seconds' % (len(db_tasks), len(db_users), round(time.time()-tm, 1))
		#self.log(1, message)
		return db_users, db_tasks

	#@appconfig.cache
	def load(self, entity_type, project, lazy=True):
		import msproject_sync
		self.tasklist = ms_sync.MsToQshot(entity_type, project, lazy=True, MEGA=self)
		self.tasklist.connect()

		#if 'qshot-dev' in __file__:
		self.tasklist.main()
		self.tasklist.diff()

		changes = []
		for change in self.tasklist.changes:
			#row = change.__s
			changes.append(change)
		"""
		data = [x.__dict__ for x in changes]
		for x in data:
			del(x['qs_task'], x['ms_task'])
			"""
		return changes

	def build_gui(self):
		self._log.debug('')
		self.window = ms_gui.ChangeList(self._parent_widget, self)
		self.window._closed.connect(self.shutdown)
		self.window.signal_command.connect(self.execute_command)

	def _install_commands(self):
		pass

	def set_project(self, project):
		pass

	def sync_to_project(self, changes=None, callback=None):
		result = self.tasklist.sync_to_project(changes=changes)
		if callback:
			callback(result)
		return result

	def __slots(self): pass

	def _something_happened(self, operation, data):
		window = self.window
		if operation == 'log':
			self.window.logEntry(data.pop('operation'), data)
			return

	def restart(self, **swallow):
		self._log.debug('')
		self.setBusyCursor()
		#QtCore.QTimer.singleShot(1000, lambda: window.setCursor(Qt.ArrowCursor))
		#QtGui.QApplication.processEvents() # ok
		#self.window.settingsWrite()
		pyfile = __file__.replace('.pyc','.py')
		os.startfile(pyfile)
		sys.exit(0)


if __name__=='__main__':
	app = MsSyncApp()
	app.show()
	if _splashscreen:
		_splashscreen.hide()
		_splashscreen.deleteLater()
	print 'Showed Publish window in %s seconds' % round(time.time()-_TM, 3)
	_tm = time.time()
	import qshot.api
	print 'Import api: %s' % round(time.time()-_tm, 3); _tm = time.time()
	qshot.api.find('Project', code='pelle2')
	print 'Find stuff: %s seconds' % round(time.time()-_tm, 3)
	app.exec_()
	print 'Total balooba: %s seconds' % round(time.time()-_TM, 3)