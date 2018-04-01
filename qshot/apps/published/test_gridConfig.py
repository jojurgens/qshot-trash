import os,sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

#os.environ['QSHOT_SQLITE'] = 'True'

import qshot
import qshot.core
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.gui.main_config as main_config
import qshot.gui.widgets.projectmenu as projectmenu
import qshot.qt.widgets.stateful as stateful
import qshot.qt.window
import qshot.qt.projexui.xtreewidget as xtreewidget
from qshot.config import default_projects
#import qshot.entities.publishevent.page.publishevent_page as publishevent_page
#import qshot.entities.publishfile.page.publishfile_page as publishfile_page

def app_factory(name, app_id_2018, window):
	app = qshot.core.Application(parent_widget=window,
	                             app_id_2018 = app_id_2018)
	app.__id__ = app_id_2018 # @app-id-mess

	conf = main_config.GuiConfig(None, app)
	if window:
		qshot.core.connect_app2018(window, app, name)
		app.window = window
	return app

class ConfigTestWindow(qshot.qt.window.MainWindow):
	_app_id_2018 = ['Qshot', 'ConfigTestWindow'] # @app-id-mess

	def __init__(self, parent, pageConfig, gridConfig=None, project=None):
		super(ConfigTestWindow, self).__init__(parent, _refactor_restoreSettings = True)
		self.app18 = app_factory('ConfigTestWindow', self._app_id_2018, self)

		self.config_page = pageConfig or {}
		self.gridConfig = gridConfig or {}
		self.config_page = {
		    'gridConfig': {'hello_1': 'ConfigTestWindow.config_page.gridConfig'}
		}
		self.gridConfig = {
		    'hello_2': 'ConfigTestWindow.gridConfig',
		    'columnOverrides': {
		        'widthOverride': {'code':10},
		        'privateOverride': ['thumbnail','summary']}
		    }
		self.build()


	def build(self):
		self.widget = QtGui.QWidget(self)
		self.setCentralWidget(self.widget)
		layout = QtGui.QHBoxLayout(self.widget)

		from qshot.apps.published.projectfile.projectfile_page import Page
		page = Page(self.widget, self.app18,
		            project = default_projects['NO_PROJECT'],
		            objectName2018 = 'BobbyBanana',
		            #{'code': 'HappyProject', 'id': 0},
		            #app_id = self.__id__,
		            #project = DEFAULT_PROJECTS['NO_PROJECT'],
		            #projectname = DEFAULT_PROJECTS['NO_PROJECT']['code'],
		            #config_page = self.config_page,
		            #config_global = self.app18.global_config,
		            gridConfig = self.gridConfig)

		layout.addWidget(page.widget)
		page.build()

##	def settingsWrite(self):
##		qsettings = super(ConfigTestWindow, self).settingsWrite()
##		qsettings.setValue('project', self.project['code'])
##		self.config_global.save_widgets(qsettings)
##		self.config_global.save_grids(qsettings)
##		self.assetList.saveSettings(qsettings)


def gui(run=False):
	if run:
		qapp = QtGui.QApplication([])

	stupidHack = ConfigTestWindow(None, None)#, pageConfig)
	stupidHack.resize(1800, 750)

	import qshot.qt.darkscheme as dar
	dar.applyScheme(stupidHack)

	stupidHack.show()

	if run:
		qapp.goddamnWidget = stupidHack
		sys.exit(qapp.exec_())
	else:
		return stupidHack

if __name__=='__main__':
	gui(True)