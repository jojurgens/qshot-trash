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
print 'Import qshot', round(time.time()-_tm, 3); _tm = time.time()
qshot.NO_SPLASHSCREEN = True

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
		print 'Init app', round(time.time()-_tm, 3)

	def load(self, entity_type, project, lazy=True):
		import msproject_sync
		self.tasklist = msproject_sync.MsToQshot(entity_type, project, lazy=True)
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
		import qshot.apps.schedule.msproject_sync_gui as gui
		self.window = gui.ChangeList(self._parent_widget, self)
		self.window._closed.connect(self.shutdown)
		self.window.signal_command.connect(self.execute_command)

	def _install_commands(self):
		pass

	def set_project(self, project):
		pass

	def execute_command(self, operation, args=None):
		if operation == 'sync_to_project':
			result = self.sync_to_project(args['filteredRows'])
		if 'callback' in args:
			args['callback'](result)

	def sync_to_project(self, filteredRows):
		tasklist = self.window.tasklist
		result = tasklist.sync_to_project(filteredRowsHack=filteredRows)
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