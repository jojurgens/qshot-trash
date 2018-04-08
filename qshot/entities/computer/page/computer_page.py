import os,sys, time
TM_TOTAL = TM_IMPORT = time.time()

# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import qshot.core
import qshot
from qshot.qt import QtGui,QtCore,Qt
from qshot.config import default_projects
import qshot.qt.spyder.icon_manager as ima


if __name__=='__main__':
	import  qshot
	qapp = QtGui.QApplication([])
	class Splash(QtGui.QSplashScreen):
		def showMessage(self, message):
			super(Splash, self).showMessage(message, QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeft, QtCore.Qt.blue)
	_splash_pix = QtGui.QPixmap(r"S:\splashscreens\early3d.jpg")

	SPLASH = Splash(_splash_pix)#, QtCore.Qt.WindowStaysOnTopHint)
	SPLASH.show()
	QtGui.QApplication.processEvents() # ok

import qshot.icons2 as qicons
#import qshot.api.db as db
import qshot.gui.pages.entity_page as entity_page
import qshot.gui.main_config as main_config
import qshot.qt.darkscheme as scheme
import qshot.entities.computer.page.computer_menu as computer_menu
TM_IMPORT = round(time.time()-TM_IMPORT, 3)
#import qshot.entities.config.page.config_menu as config_menu


##class LoadManager(qshot.gui.pages.entity_page.LoadManager):
##	def load(self, *args, **kwargs):
##		import qshot.programs.spiceworks as sp
##		users, machines = sp.main()
##		data = machines.workstations()._names.values()
##		data = machines._names.values()
##		data = [x.__dict__ for x in data]
##		self.page.pageGrid.LOADER._afte2rLoad(data)


class Page(entity_page.EntityPage):
	page_type = 'Computer'
	_refactor_page_constructor = True

	_config_overrides = { 'pageConfig2017': {
	        'hideSidePanelFuckYouVeryMuch': True
	    },
	    'classes': {
	        'GridContextMenuX': computer_menu.ViewContextMenu,
	        'GridContextMenuX_module': computer_menu
	    },
	}

	def megaLoadFromPage(self, caller='', *x, **xx):
		filters = {'qube_only': self.toolBar._qubeOnly.isChecked()}
		self.loadManager.megaLoad(filters=filters, load_secret='Qube.reloadGridFromPage')

	def reloadGridFromPage(self, caller='', *x, **xx):
		filters = {'qube_only': self.toolBar._qubeOnly.isChecked()}
		self.loadManager.megaLoad(filters=filters, load_secret='Qube.reloadGridFromPage')



class Window(QtGui.QMainWindow):
	def __init__(self):
		super(Window, self).__init__(None)#app_id = qshot.__id__)
		tm = time.time()
		self.DICT = self.__dict__

		self.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT = {'task_history':[],
				                                              'sm_schedule_board':[]}

	def bootstrap(self, APPX):
		self.app18 = qshot.core.connect_to_app2(self, APPX, 'Window')
		self.config_global = main_config.GuiConfig(self, app=self.app18,
		                                           standalone=True)
		self.app18.window = self


	def _build(self):
##		ARGS = {
##			'app_id': ['qshot', 'ComputerPage-1'],
##			'config_global': self.config_global}

		tm = TM = time.time()
		no_project = default_projects['NO_PROJECT']
		self.page = Page(None, self.app18,
		                 objectName2018='PuterPage',
		                 project = no_project,
		                 #projectname = no_project['code'],
				         #config_global = self.config_global,
				         #config_page = {'hideSidePanelFuckYouVeryMuch': True,
		                 #               'project': no_project,
		                 #               'projectname': no_project['code']},
		                #hideSidePanelFuckYouVeryMuch = True,
		                 #               'project': no_project,
		                 #               'projectname': no_project['code']}
				         gridConfig = {})
		self.page.buildPage()

		scheme.applyScheme(self)
		self.setCentralWidget(self.page.widget)
		self.setWindowTitle('QPuters')
		self.setWindowIcon(ima.icon2('desktop', color=QtGui.QColor(66, 66, 66)))

		# why is right tabs showing up. just fix it
		#self.GUI.mainSplitter_contentRight.hide()

	def view(self):
		return self.page.pageGrid.view2()


	def show(self):
		self.restoreSettings()
		super(Window, self).show()
		#SPLASH.hide()

	def closeEvent(self, event):
		qsettings = self.config_global.save()
		qsettings.setValue('Window_geo', self.saveGeometry())
		qsettings.setValue('Window_state', self.saveState())

	def restoreSettings(self):
		qsettings = QtCore.QSettings(*self.app18.__id__)
		if not qsettings.allKeys():
			self.resize(1500, 800)
		if qsettings.value('Window_geo'):
			self.restoreGeometry(qsettings.value('Window_geo'))
			self.restoreState(qsettings.value('Window_state'), 1)

def launch():
	appx = qshot.core.Application(id_2018=[qshot.__id2__,'QPuters'])
	gui = Window()
	gui.bootstrap(appx)
	appx.gui.apply_dark_scheme()
	gui._build()
	gui.show()
	qapp = appx.gui.qapplication()
	sys.exit(qapp.exec_())


if __name__=='__main__':
	launch()
