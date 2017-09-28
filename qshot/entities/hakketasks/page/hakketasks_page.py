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


class HakkeLoadManager(qshot.gui.pages.entity_page.LoadManager):
	def load(self, *args, **kwargs):
		import qshot.entities.hakketasks.page.hakketasks_read as read
		data = read.read()
		self.page.GRID.LOADER._afterLoad(data)

class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'hakketasks'
	_loadManagerClass = HakkeLoadManager

	def __init__(self, *args, **kwargs):
		kwargs['gridConfig'] = kwargs.get('gridConfig', {})
		kwargs['gridConfig']['grouping_NEW_CONFIG'] = 'link'
		kwargs['config_page'] = kwargs.get('config_page') or {}
		kwargs['config_page']['hideSidePanelFuckYouVeryMuch'] = True
		super(Page, self).__init__(*args, **kwargs)


class HakkeWindow(QtGui.QMainWindow):
	def __init__(self, parent, app2017, config_global):
		super(HakkeWindow, self).__init__(None)#app_id = qshot.__id__)
		tm = time.time()
		self.DICT = self.__dict__
		self.appx = app2017
		self._app_id = ('Qshot HakkeWindow', '2.4')
		self.config_global = config_global
		print 'load config', round(time.time()-tm, 3)
		#self.build()
		self.setWindowTitle('QConfig')
		#self.setWindowIcon(qicons.launcher.tools.QIcon)
		self.setWindowIcon(qicons.actions.config_dark.QIcon)
		self.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT = {'task_history':[],
				                                              'sm_schedule_board':[]}

	def build(self):
		ARGS = {
			'app_id': qshot.__id__,
			'config_global': self.config_global}

		tm = TM = time.time()
		self.page = Page(None, self.appx,
		                 project=self.appx.project,
		                 projectname=self.appx.project.code,
				         config_global = self.config_global,
				         config_page = {'hideSidePanelFuckYouVeryMuch': True,
		                                'projec': self.appx.project},
				         gridConfig = {'defaultGrouping': 'link'})
		self.page.build()
		#self.applyColorScheme()
		scheme.applyScheme(self)
		self.setCentralWidget(self.page.widget)

		# why is right tabs showing up. just fix it
		self.page.GUI.hidePane(editPaneX=True)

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

##	def applyColorScheme(self):
##		#scheme.applyScheme(self.page.widget)
##		w = 55
##		b = 50
##		colorScheme = scheme.DarkScheme(style='plastique',
##		                                window = (w,w,w),
##		                                base = (b,b,b),
##		                                spread = 1.4)
##		colorScheme.applyStyle(self.page.widget)




def _updateTaskPanelOnSelectionChanged(mainPage, selected):
	"""Update the task tab when selection is changed in pivot grid. Need custom
	solution, since there is no correspondence between assets and rows"""
	selected = dict((x.sourcedata['asset_id'],x.sourcedata) for x in selected)
	if selected:
		assets = [{'entity_type': 'Project',
				   'id': task['asset_id'],
				   'code': task['code'].split(':')[0],
				   'project': task['project']}
				  for task in selected.values()]
		#assets = set(assets)
		mainPage.loadManager.loadSubtabs(assets)
	else:
		mainPage.sub_tabs.clearTabs()

def window():
	tm_build = time.time()
	#
	tm_build = time.time()
	gui = HakkeWindow()
	#gui.show()
	QtGui.QApplication.processEvents() # ok
	#tm_build = round(time.time()-TM_TOTAL, 3)

	tm_load = time.time()
	gui.page.load()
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