import time
TM_TOTAL = TM_IMPORT = time.time()
from qshot.qt import QtGui,QtCore,Qt
from qshot.config import default_projects



if __name__=='__main__':
	import  qshot
	qshot.NO_SPLASHSCREEN = True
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
import qshot.gui.pages.entity_page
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
##		self.page.GRID.LOADER._afterLoad(data)


class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'Computer'
	#_loadManagerClass = LoadManager
	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': computer_menu.ViewContextMenu,
	        'GridContextMenuX_module': computer_menu
	    },
	    'config': {
		        'auto_load': False,
		        'has_sidebar': False,
		        'has_details': False,
		        'has_subtabs': True,
	            #'gridConfig': {
	            #    'initialView': 'boxView'
	            #}
	    }
	}


class Window(QtGui.QMainWindow):
	def __init__(self):
		super(Window, self).__init__(None)#app_id = qshot.__id__)
		tm = time.time()
		self.DICT = self.__dict__
		self._app_id = ('Qshot Machines', '3.0')
		self.config_global = main_config.Config(self, standalone=True)
		self.config_global.app_id_REFACTOR_2015 = self._app_id
		print 'load config', round(time.time()-tm, 3)
		self.build()
		self.setWindowTitle('Machines')
		#self.setWindowIcon(qicons.launcher.tools.QIcon)
		self.setWindowIcon(qicons.actions.config_dark.QIcon)
		self.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT = {'task_history':[],
				                                              'sm_schedule_board':[]}

	def build(self):
##		ARGS = {
##			'app_id': ['qshot', 'ComputerPage-1'],
##			'config_global': self.config_global}

		tm = TM = time.time()
		no_project = default_projects['no_project']
		self.page = Page(None,
		                 project = no_project,
		                 projectname = no_project['code'],
				         app_id = self._app_id,
				         config_global = self.config_global,
				         config_page = {'hideSidePanelFuckYouVeryMuch': True,
		                                'project': no_project,
		                                'projectname': no_project['code']},
				         gridConfig = {})#'grouping_NEW_CONFIG': 'type'})
		self.page.build()
		#self.applyColorScheme()
		scheme.applyScheme(self)
		self.setCentralWidget(self.page.widget)

		# why is right tabs showing up. just fix it
		#self.GUI.mainSplitter_rightWidget.hide()

	def view(self):
		return self.page.GRID.view2()


	def show(self):
		self.restoreSettings()
		super(Window, self).show()
		#SPLASH.hide()

	def closeEvent(self, event):
		qsettings = self.config_global.save()
		qsettings.setValue('Window_geo', self.saveGeometry())
		qsettings.setValue('Window_state', self.saveState())

	def restoreSettings(self):
		qsettings = QtCore.QSettings(*self._app_id)
		if not qsettings.allKeys():
			self.resize(1500, 800)
		if qsettings.value('Window_geo'):
			self.restoreGeometry(qsettings.value('Window_geo'))
			self.restoreState(qsettings.value('Window_state'), 1)

def window():
	tm_build = time.time()
	#
	tm_build = time.time()
	gui = Window()
	#gui.show()
	QtGui.QApplication.processEvents() # ok
	#tm_build = round(time.time()-TM_TOTAL, 3)

	tm_load = time.time()
	gui.page.loadManager.load()
	gui.show()

	print '-'*80
	print 'Imports    ', TM_IMPORT
	print 'Built in   ', tm_build
	print 'Load in    ', round(time.time()-tm_load, 3)
	print 'Total      ', round(time.time()-TM_TOTAL, 3)
	return gui

if __name__=='__main__':
	gui = window()
	qapp.exec_()