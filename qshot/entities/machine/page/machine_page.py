import time
TM_TOTAL = TM_IMPORT = time.time()
from qshot.qt import QtGui,QtCore,Qt
import qshot.icons2 as qicons
import qshot.api.db as db
import qshot.gui.pages.entity_page
import qshot.gui.main_config as main_config
import qshot.qt.darkscheme as scheme
TM_IMPORT = round(time.time()-TM_IMPORT, 3)
#import qshot.entities.config.page.config_menu as config_menu


class LoadManager(qshot.gui.pages.entity_page.LoadManager):
	def load(self, *args, **kwargs):
		import qshot.programs.spiceworks as sp
		users, machines = sp.main()
		data = machines.workstations()._names.values()
		data = [x.__dict__ for x in data]
		self.page.GRID.LOADER._afterLoad(data)


class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'machine'
	_loadManagerClass = LoadManager


class HakkeWindow(QtGui.QMainWindow):
	def __init__(self):
		super(HakkeWindow, self).__init__(None)#app_id = qshot.__id__)
		tm = time.time()
		self.DICT = self.__dict__
		self._app_id = ('Qshot HakkeWindow', '2.4')
		self.config_global = main_config.Config(self, standalone=True)
		print 'load config', round(time.time()-tm, 3)
		self.build()
		self.setWindowTitle('Machines')
		#self.setWindowIcon(qicons.launcher.tools.QIcon)
		self.setWindowIcon(qicons.actions.config_dark.QIcon)
		self.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT = {'task_history':[],
				                                              'sm_schedule_board':[]}

	def build(self):
		ARGS = {
			'app_id': qshot.__id__,
			'config_global': self.config_global}

		tm = TM = time.time()
		project_hack = {'code': 'HACK SHIT',
		                'technique': 'HACK SHIT',
		                'config': {}}
		self.page = Page(None,
		                 project = project_hack,
		                 projectname='HACK SHIT',
				         app_id = self._app_id,
				         config_global = self.config_global,
				         config_page = {'hideSidePanelFuckYouVeryMuch': True,
		                                'project': project_hack,
		                                'projectname': 'HACK SHIT'},
				         gridConfig = {'grouping_NEW_CONFIG': 'link'})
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
		super(HakkeWindow, self).show()
		#SPLASH.hide()

	def closeEvent(self, event):
		qsettings = self.config_global.save()
		qsettings.setValue('HakkeWindow_geo', self.saveGeometry())
		qsettings.setValue('HakkeWindow_state', self.saveState())

	def restoreSettings(self):
		qsettings = QtCore.QSettings(*self._app_id)
		if not qsettings.allKeys():
			self.resize(1500, 800)
		if qsettings.value('HakkeWindow_geo'):
			self.restoreGeometry(qsettings.value('HakkeWindow_geo'))
			self.restoreState(qsettings.value('HakkeWindow_state'), 1)

def window():
	tm_build = time.time()
	#
	tm_build = time.time()
	gui = HakkeWindow()
	#gui.show()
	QtGui.QApplication.processEvents()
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
	app = QtGui.QApplication([])
	gui = window()
	app.exec_()