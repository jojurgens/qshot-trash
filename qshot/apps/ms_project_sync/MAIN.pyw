import os, sys, time
import datetime as dt
from __init__ import __version__

timing = {'tm': time.time(), 'total': time.time()}

if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

import _qshot_bootstrap
_qshot_bootstrap.LOGGING = True
import config as appconfig

if __name__=='__main__':
	from _qshot_bootstrap import _show_splashscreen
	_qapp, _splashscreen = _show_splashscreen(appconfig.NAME[1])
else:
	_splashscreen = None

import qshot
import qshot.application
import qshot.qt
import qshot.gui.misc
import app
import gui as _gui

timing['import'] = round(time.time()-timing['tm'], 2)
timing['tm'] = time.time()



def launch(parent=None, splashscreen=None):
	if not qshot.gui.misc.test_database_connection('noparent'):
		return None, None

	if parent is None:
		parent = qshot.qt.getWindowParent()

	# First initialize the application
	APPX = app.MsSyncApp(parent, errorlogger='rollbar')

	# TODO: Dont use classmethods on ErrorLogger class.
	APPX._errorlogger.__class__.environment = 'MsSync-%s' % __version__

	# Initialize the gui
	gui = _gui.ChangeList(parent=None)

	# BOOTSTRAP - Connect appi and gui
	#gui.bootstrap(appi)

	import qshot.gui.main_config as main_config
	gui.config_global = main_config.GuiConfig(gui, APPX)

	gui.config_global.mainwindow_instance = gui

	gui.appx = APPX
	APPX.window = gui
	APPX.register_widget('MsProjectSync', gui)
	#APPX.connect_signal(gui.sync_to_project, 'sync_to_project)
	#APPX.connect_signal(gui.sync_to_qshot, APPX.sync_to_qshot)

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
	gui.setWindowTitle('%s 2.0 - Qshot %s - %s' % (appconfig.NAME[0],
	                                               qshot.__detailed_version__, timing['text']))

	if hasattr(gui, '_errorMessage'):
		APPX.gui.show_error(gui._errorMessage, 'Nope, Sorry...')
		del(gui._errorMessage)
	return APPX, gui

if __name__=='__main__':
	appx, gui = launch(None, _splashscreen)
	appx.gui._GUI_exec_()
