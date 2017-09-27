import os, sys, time
timing = {'tm': time.time(), 'total': time.time()}


if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

	from _qshot_bootstrap import _show_splashscreen
	_qapp, _splashscreen = _show_splashscreen('georg_syncomatic.jpg')
else:
	_splashscreen = None

import qshot
import qshot.application
import qshot.qt
import qshot.gui.misc
import app
import config as appconfig
import gui as _gui

timing['import'] = round(time.time()-timing['tm'], 2)
timing['tm'] = time.time()

def launch(parent=None, splashscreen=None):
	if not qshot.gui.misc.test_database_connection('noparent'):
		return None, None

	if parent is None:
		parent = qshot.qt.getWindowParent()

	# First initialize the application
	APPX = app.MsSyncApp(parent)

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

	# Build the gui
	gui.build()		
	timing['build'] = round(time.time()-timing['tm'], 2)	
	APPX.gui.apply_dark_scheme()
	


	timing['tm'] = time.time()
	gui.load()
	gui.show()
	# Show it
	if splashscreen is not None:
		splashscreen.hide()
		splashscreen.deleteLater()
	timing['load'] = round(time.time()-timing['tm'], 2)	
	timing['total'] = timing['import'] + timing['build'] + timing['load']
	timing['text'] = 'import: {import}, build: {build}, load: {load}, total: {total}'.format(**timing)
	gui.setWindowTitle('%s 2.0 - Qshot %s - %s' % (gui.name, qshot.__detailed_version__, timing['text']))
	return APPX, gui

if __name__=='__main__':
	appx, gui = launch(None, _splashscreen)
	appx.exec_()
