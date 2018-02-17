import os,sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

#os.environ['QSHOT_SQLITE'] = 'True'

from qshot.qt import QtGui, QtCore, Qt
import qshot
import qshot.core
import qshot.icons2 as qicons
import qshot.gui.main_config as main_config
import qshot.gui.widgets.projectmenu as projectmenu
import qshot.qt.widgets.stateful as stateful
import qshot.qt.window
import qshot.qt.projexui.xtreewidget as xtreewidget
#import qshot.entities.publishevent.page.publishevent_page as publishevent_page
#import qshot.entities.publishfile.page.publishfile_page as publishfile_page

def app_factory(name, id, window):
	fuckApp = qshot.core.Application(parent_widget=window,
	                                 name='ConfigTestWindow',
	                                 id=ConfigTestWindow.__id__)


	conf = main_config.GuiConfig(None, fuckApp)
	if window:
		qshot.core.connect_to_app2(window, fuckApp, name)
		fuckApp.window = window
	return fuckApp

class ConfigTestWindow(qshot.qt.window.MainWindow):
	__id__ = qshot.__id__[0], qshot.__id__[1]+'-ConfigTestWindow'

	def __init__(self, parent, pageConfig, gridConfig=None, project=None):
		super(ConfigTestWindow, self).__init__(parent,
		                                      _refactor_restoreSettings = True,
		                                      app_id=self.__id__)
		self.app = app_factory('ConfigTestWindow', self.__id__, self)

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
		page = Page(self.widget, self.app,
		            {'code': 'HappyProject', 'id': 0},
		            app_id = self.__id__,
		            #project = DEFAULT_PROJECTS['NO_PROJECT'],
		            #projectname = DEFAULT_PROJECTS['NO_PROJECT']['code'],
		            config_page = self.config_page,
		            config_global = self.config_global,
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