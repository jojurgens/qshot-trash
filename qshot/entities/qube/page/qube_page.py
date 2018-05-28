import time

# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

import qshot.core
from qshot.qt import QtGui,QtCore, Qt
import qshot.gui.pages.entity_page as entity_page
import qshot.entities.qube.page.qube_menu as qube_menu
#import qshot.entities.qube.page._testdata as _testdata


class Page(entity_page.EntityPage):
	page_type = 'Qube'
	_refactor_page_constructor = True

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': qube_menu.ViewContextMenu,
	        'GridContextMenuX_module': qube_menu
	    },
		'pageConfig2017': {
		    'has_toolbar': True,
		    'has_right_sidebar': True,
		    'has_subtabs': False,
	        'gridViews-2017': ['grid']
		}
	}

	def reloadGridFromPage(self, caller='', load_secret='',
	                       loadRowLimit = None,
	                       clear = False,
	                       filters = None,
	                       force_load = None, # decrepating
	                       include_ids = None,
	                       select_rows = None,
	                       busyCursor = True,
	                       emit_selection_changed = False):
		filters = self.toolBar.getToolbarFilters()
		#args = locals().copy(); del(args['self'],args['loadRowLimit'])
		#if loadRowLimit is not None:
		#	self.pageConfig.loadRowLimit = loadRowLimit
		#	args['limit'] = self.pageConfig.loadRowLimit
		#
		self.widget.setCursor(Qt.BusyCursor)
		#isinstance(self.page.pageGrid.LOADER, entity_gridX_load.GridLoader)
		self.pageGrid.LOADER.reload17(filters=filters)
		self.widget.setCursor(Qt.ArrowCursor)


	def _after_grid_selection_changed_DATA(self, view, rows,
	                                       thisSuckerIsCalledByDetailsTab=False):
		# TODO: Right subtabs have no automatic loading
		if not rows\
		   or not rows[0].sourcedata['job_id']:
			self.rightPane.tabs['QubeFramesTab'].clear()
		else:
			import qshot.programs.qube.qube_jobinfo3 as qube_jobinfo3
			agendas = qube_jobinfo3.get_agenda(rows[0].sourcedata['job_id'])
			for i, ag in enumerate(agendas):
				del(ag['job'])
				ag['entity_type'] = 'Agenda'
				ag['state'] = ag['status']
				if ag['timetotal']==0:
					ag['time_cumulative_min'] = 0
				else:
					ag['time_cumulative_min'] = '%s min' % (ag['timetotal'].seconds / 60)
			for i, ag in enumerate(agendas):
				for k,v in ag.items():
					ag[k] = str(v)
			self.rightPane.tabs['QubeFramesTab'].load(agendas)
			self.rightPane.tabs['ZabbixTab'].load(rows[0].sourcedata)


import qshot.gui.main_config as main_config
from qshot.config import default_projects
import qshot.qt.spyder.icon_manager as ima
import qshot.qt.darkscheme as scheme

class Window(QtGui.QMainWindow):
	def __init__(self, APPX):
		super(Window, self).__init__(None)#app_id = qshot.__id__)
		tm = time.time()
		self.DICT = self.__dict__
		self.app18 = qshot.core.connect_to_app2(self, APPX, 'QubeWindow')
		self.config_global = main_config.GuiConfig(self, self.app18, standalone=True)
		self.buildWindow()
		self.setWindowTitle('Kuk')
		#self.setWindowIcon(qicons.launcher.tools.QIcon)
		self.setWindowIcon(ima.icon2('desktop', color=QtGui.QColor(66, 66, 66)))
		self.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT = {'task_history':[],
				                                              'sm_schedule_board':[]}

	def buildWindow(self):
		tm = TM = time.time()
		no_project = default_projects['no_project']
		self.page = Page(self, self.app18,
		                 project = no_project,
		                 projectname = no_project['code'],
				         config_global = self.config_global,
				         config_page = {'hideSidePanelFuckYouVeryMuch': True,
		                                'project': no_project,
		                                'projectname': no_project['code']},
				         gridConfig = {})
		self.page.buildPage()
		#self.applyColorScheme()
		scheme.applyScheme(self)
		self.setCentralWidget(self.page.widget)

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

##def window():
##	tm_build = time.time()
##	#
##	tm_build = time.time()
##	gui = Window(self)
##	#gui.show()
##	QtGui.QApplication.processEvents() # ok
##	#tm_build = round(time.time()-TM_TOTAL, 3)
##
##	tm_load = time.time()
##	gui.page.loadManager.load()
##	gui.show()
##
##	print '-'*80
##	print 'Imports    ', TM_IMPORT
##	print 'Built in   ', tm_build
##	print 'Load in    ', round(time.time()-tm_load, 3)
##	print 'Total      ', round(time.time()-TM_TOTAL, 3)
##	return gui

class QMachinesApp(qshot.core.Application):
	id_2018 = ('qScripts','QMachines')

	name = 'QMachines'
	PAGES_COMPLETE = {}

	def build_gui(self):
		self.window = Window(self)
		self.window.page.loadManager.load()

if __name__=='__main__':
	appx = QMachinesApp()
	#app.apply_dark_scheme()
	appx.gui.qapplication().exec_()
