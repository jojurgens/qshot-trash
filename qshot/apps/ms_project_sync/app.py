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
import _qshot_core
print 'Import _qshot_core', round(time.time()-_tm, 3); _tm = time.time()
import qshot
qshot.NO_SPLASHSCREEN = True
print 'Import qshot', round(time.time()-_tm, 3); _tm = time.time()

import config as appconfig
def _show_splashscreen():
	x,y,z, qapp = _qshot_core._init_qt()
	del(x,y,z)
	_splashscreen  = _qshot_core._show_splashscreen(appconfig._splashscreen)
	return qapp, _splashscreen

if __name__=='__main__':
	qapp, _splashscreen = _show_splashscreen()

_tm = time.time()
import qshot.loggers as loggers
print 'Import qshot.loggers', round(time.time()-_tm, 3)

import sync as ms_sync
import config as appconfig
import gui as ms_gui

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
			users = api.find('User', [['ms_project_name','is_not','']])
			self._users = {'users': users,
			               'by_ms_name': dict((x.ms_project_name.lower(), x) for x in users),
			               'by_shortname': dict((x.shortname.lower(), x) for x in users)}
		return self._users[what]


	#@appconfig.cache
	def get_qshot_tasks(self, entity_type, projectname):
		tm = time.time()
		#self.log(1, 'Find Qshot tasks')
		from qshot.sql.model import Task, User
		task_ids = self.tasklist.ms_tasks.keys()
		db_tasks = Task.find(Task.id.in_(task_ids),
		                     joinedload = ['users'],#,'asset'],
		                     precommit = True)
		db_tasks = dict((t.id, t) for t in db_tasks)
		db_tasks = qshot.sdict(db_tasks)
		db_users = [] # dict((usr.name, usr) for usr in User.find(precommit=False))
		message = 'Found %i Qshot tasks/%i users in %s seconds' % (len(db_tasks), len(db_users), round(time.time()-tm, 1))
		#self.log(1, message)
		return db_users, db_tasks


	def load(self, entity_type, project, lazy=True):
		self.tasklist = ms_sync.MsToQshot(entity_type, project, lazy=True, MEGA=self)
		self.tasklist.connect()

		self.tasklist.main()
		self.tasklist.diff(error_callback=self._on_fail)
		changes = [x for x in self.tasklist.changes]
		return changes

	def _on_fail(self, message, error):
		self.show_error(message, title='Goddamnit')


	def build_gui(self):
		self._log.debug('')
		self.window = ms_gui.ChangeList(self._parent_widget, self)
		self.window._closed.connect(self.shutdown)
		self.window.signal_command.connect(lambda *x: self.execute_command(*x))


	def _install_commands(self):
		pass


	def set_project(self, project):
		pass


	def sync_to_project(self, changes=None, callback=None):
		result = self.tasklist.sync_to_project(changes=changes)
		if callback:
			callback({'tasklist': self.tasklist,
			          'result': result,
			          'result_text': self.tasklist._changes_text})
		return result


	def sync_to_qshot(self, changes=None, callback=None):
		result = self.tasklist.sync_to_qshot(changes=changes)
		if callback:
			callback({'tasklist': self.tasklist,
			          'result': result,
			          'result_text': self.tasklist._changes_text})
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


def show_gui(_splashscreen=None):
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

if __name__=='__main__':
	show_gui(_splashscreen)