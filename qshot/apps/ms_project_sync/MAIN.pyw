import os, sys, time
import datetime as dt
from __init__ import __version__

timing = {'tm': time.time(), 'total': time.time()}

"""
TODO:

FuckFail on unresolved users
Are we clearing cache when reloading?
"""
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

import _qshot_bootstrap
_qshot_bootstrap.LOGGING = True
import qshot
import qshot.core
import config as appconfig

if __name__=='__main__':
	from _qshot_bootstrap import _show_splashscreen
	_splashscreen = qshot.ROOT_PACKAGE+'/splashscreens/georg/georgs_happy_helper.jpg'
	_qapp, _splashscreen = _show_splashscreen(_splashscreen)
else:
	_splashscreen = None

import qshot.application
import qshot.qt
import qshot.gui.misc
import qshot.loggers as _loggers
import app
import gui as _gui

timing['import'] = round(time.time()-timing['tm'], 2)
timing['tm'] = time.time()


class MsGuiApp(qshot.core.Application):
	"""Experiment with NOT having the whole App shebang on the main MsSync class"""
	__id__ = qshot.__id__[0], qshot.__id__[1]+'-MsSync'
	__name__ = 'MsSyncApp'
	__version__ = qshot.__id__
	_log = _loggers.register_logger(_loggers.get_logname(__file__)+'.MsGuiApp')

	_show_messages = {
	    'tasklist_qshot_id': qshot.DEV,
	}

	def __init__(self, test=False, *args, **kwargs):
		self._log.debug('')
		_tm = time.time()
		super(MsGuiApp, self).__init__(*args, **kwargs)
		#self._test = test
		#self._users = {}
		self.syncApp = app.MsSyncApp() # ehhh...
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



def launch(parent=None, splashscreen=None):
	if not qshot.gui.misc.test_database_connection('noparent'):
		return None, None

	if parent is None:
		parent = qshot.qt.getWindowParent()

	# First initialize the application
	errorlogger = None if qshot.DEV else 'rollbar'
	if appconfig.SEPARATE_APP:
		APPX = MsGuiApp(parent,
		                app_id_2018=['MsSync', qshot.__id2__],
		                errorlogger=errorlogger)
	else:
		APPX = app.MsSyncApp(parent, errorlogger=errorlogger)

	# TODO: Dont use classmethods on ErrorLogger class.
	if errorlogger:
		APPX._errorlogger.__class__.environment = 'MsSync-%s' % __version__

	# Initialize the gui
	gui = _gui.MsSyncWindow(parent=None)

	import qshot.gui.main_config as main_config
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
	gui.build()
	timing['build'] = round(time.time()-timing['tm'], 2)
	APPX.gui.apply_dark_scheme()

	timing['tm'] = time.time()
	try:
		gui.load()
	except:
		# Don't worry as long as we're still developing this - we just want the
		# gui to show even if load isn't working
		print 'Initial load failed'
	gui.show()
	# Show it
	if splashscreen is not None:
		splashscreen.hide()
		splashscreen.deleteLater()

	timing['load'] = round(time.time()-timing['tm'], 2)
	timing['total'] = timing['import'] + timing['build'] + timing['load']
	timing['text'] = 'import: {import}, build: {build}, load: {load}, total: {total}'.format(**timing)
	gui.setWindowTitle('%s - %s' % (gui.windowTitle(), timing['text']))

	if hasattr(gui, '_errorMessage'):
		APPX.gui.show_error(gui._errorMessage, 'Nope, Sorry...')
		del(gui._errorMessage)
	return APPX, gui

if __name__=='__main__':
	appx, gui = launch(None, _splashscreen)
	import qshot.lib.debug
	qshot.lib.debug.show_logwindow()
	appx.gui._GUI_exec_()
