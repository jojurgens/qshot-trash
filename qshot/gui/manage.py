import os, sys

# Uncomment this to run Qshot with Sqlite
## os.environ['QSHOT_SQLITE'] = 'True'

# Uncomment to run with a saved database file, rather than a blank session in memory.
# The default location is the qshot root directory - set QSHOT_SQLITE_FILE to change it
## os.environ['QSHOT_SQLITE_IN_MEMORY'] = 'False'
## os.environ['QSHOT_SQLITE_FILE'] = 'c:/qshite.sqlite'

if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

	from _qshot3_bootstrap import _show_splashscreen
	_qapp, _splashscreen = _show_splashscreen()
else:
	_splashscreen = None

import qshot
import qshot.application
import qshot.qt
import main
import misc


def launch(parent=None, splashscreen=None):
	if not misc.test_database_connection('noparent'):
		return None, None

	if parent is None:
		parent = qshot.qt.getWindowParent()

	# First initialize the application
	appi = qshot.application.QshotApp(parent, name='qshot')

	# Initialize the gui
	gui = main.QshotWindow(parent=None)

	# Connect appi and gui
	gui.bootstrap(appi)

	# Build the gui
	gui._build()
	appi.gui.apply_dark_scheme()

	# Show it
	if splashscreen is not None:
		splashscreen.hide()
		splashscreen.deleteLater()

	gui.show()
	return appi, gui

_QSHOT2_APP = None
class Qshot2Compat(object):
	APP = None
	def __init__(self, parent):
		if not self.APP:
			appi = qshot.application.QshotApp(parent, name='qshot')
			Qshot2Compat.APP = appi

			import qshot.gui.main_config as main_config
			conf = main_config.GuiConfig(self, appi)

			conf.mainwindow_instance = self
			#self.config_global.junior = False

	def add_page(self, parent, entity_type, project):
		self.APP.set_project(project)
		import qshot
		module = qshot._get_page_module(entity_type, project['code'], 'page')
		module.Page._QSHOT3 = True
		page = module.Page(parent, self.APP, project)
		return page

##			self.appx = APPX
##			APPX.window = self
##			APPX.register_widget('PublishedWindow', self)
##			import qshot.application
##			isinstance(self.appx, qshot.application.QshotApp)
##
##			class App(QshotApp):
##			__id__ = ('qScripts','AssetWindow')
##			name = 'AssetWindow'
##		self.appx = qshot.core.connect_to_app2(self, App(), 'EntityWindow')
##
##		from qshot.gui.main_config import GuiConfig
##		self.config_global = GuiConfig(self, self.appx)
##		self.config_global.mainwindow_instance = self
##		project = self.appx.set_project('kutoppen')



if __name__=='__main__':
	launch(None, _splashscreen)
	sys.exit(_qapp.exec_())
