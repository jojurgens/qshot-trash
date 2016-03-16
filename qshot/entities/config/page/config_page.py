import time
TM_IMPORT = TM_TOTAL = time.time()
import os,sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

from qshot.qt import QtGui,QtCore,Qt
if __name__=='__main__':
	import qshot
	qshot.NO_SPLASHSCREEN = True
	qapp = QtGui.QApplication([])
	class Splash(QtGui.QSplashScreen):
		def showMessage(self, message):
			super(Splash, self).showMessage(message, QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeft, QtCore.Qt.blue)
	_splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot_beta\splashscreens\plunkert_config.jpeg")

	SPLASH = Splash(_splash_pix)#, QtCore.Qt.WindowStaysOnTopHint)
	SPLASH.show()

import _qshot_core
import qshot.config as CONFIG
import qshot.icons2 as qicons
import qshot.api.db as db
import qshot.gui.pages.entity_page
import qshot.gui.main_config as main_config
import qshot.qt.darkscheme as scheme
import qshot.entities.config.page.config_menu as config_menu

TM_IMPORT = round(time.time()-TM_IMPORT, 3)
TM_QUERY = 0

class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'Config'

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': config_menu.ViewContextMenu,
	        'GridContextMenuX_module': config_menu
	    },
	    'config': {
	        'auto_load': True
	    }
	}
	def _afterBuild(self):
		#super(Page, self).build(*args, **kwargs)
		self.toolBar.filters_changed.connect(self.filterData)

		self.config_page['project'] = {'project': {}} # hack
		self._sidePanelLalaalal = self.GUI._buildSidePanel()

	def editPanel(self):
		return None
		return self._sidePanelLalaalal.tabs['Edit']

	def filterData(self, filters):
		self.GRID.LOADER.load(filters)

	def _after_grid_selection_changed_DATA(self, view, rows,
	                                       thisSuckerIsCalledByDetailsTab=False):
		editPanel = self.editPanel()
		if not editPanel or 'LazyWidget' in str(editPanel):
			return
		if rows:
			data = rows[0].sourcedata
			if data['datatype'] == 'list':
				editPanel.load(data['value'].split(','))
				return
		self.editPanel().clear()


	def _command_delegator(self, what, args):
		if what == 'duplicate_entry':
			import qshot.api.config as config_api
			new = db.duplicate(args['firstSelected'])
			self.GRID.insertRows([new.extract()])
		elif what == 'delete_entry':
			import qshot.api.retire as retire
			retire.retire('Config', args['selected'])
			self.reloadGrid('delete_entry')
		else:
			super(Page, self)._command_delegator(what, args)

class ConfigEditorApp(_qshot_core.Application):
	__id__ = ('Qshot ConfigWindow', '2.4')

class ConfigWindow(QtGui.QMainWindow):
	def __init__(self):
		super(ConfigWindow, self).__init__(None)#app_id = qshot.__id__)
		tm = time.time()
		self.DICT = self.__dict__
		self.APP = ConfigEditorApp()
		self._app_id = self.APP.__id__
		self.config_global = main_config.Config(self, APP=self.APP, standalone=True)
		print 'load config', round(time.time()-tm, 3)
		self.build()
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
		self.page = Page(self,
		                 projectname='',
		                 project = CONFIG.default_projects['solan2'],
		                 MEGA = self.APP,
		                 app_id = self._app_id,
		                 config_global = self.config_global,
		                 gridConfig = {'grouping_NEW_CONFIG': 'category'})
		self.page.build()
##		self.applyColorScheme()
		self.setCentralWidget(self.page.widget)

##		self.view().doubleClicked.connect(self._onDoubleClicked)
##
##
##	def _onDoubleClicked(self, modelIndex):
##		item = modelIndex.internalPointer()
##		colConfig = item.columnConfig(modelIndex)
##		if colConfig.code == 'value' and item._sourceData_['datatype'] == 'list':
##			value = item.value(modelIndex).split(',')
##			from qshot.qt.widgets.editDataTable import GAbbaGabba
##			self.editWidget = GAbbaGabba(self.view(), value)
##			self.editWidget.show()

	def view(self):
		return self.page.GRID.view2()


	def show(self):
		self.restoreSettings()
		super(ConfigWindow, self).show()
		#SPLASH.hide()

	def closeEvent(self, event):
		qsettings = self.config_global.save()
		qsettings.setValue('ConfigWindow_geo', self.saveGeometry())
		qsettings.setValue('ConfigWindow_state', self.saveState())

	#@qshot.catch_errors
	def restoreSettings(self):
		qsettings = QtCore.QSettings(*self._app_id)
		if not qsettings.allKeys():
			self.resize(1500, 800)
		if qsettings.value('ConfigWindow_geo'):
			self.restoreGeometry(qsettings.value('ConfigWindow_geo'))
			self.restoreState(qsettings.value('ConfigWindow_state'), 1)


from qshot.qt.widgets.editDataTable import DataTableDialog
class EditDataWidget(DataTableDialog):
	def __init__(self, parent, **swallow):
		super(EditDataWidget, self).__init__(parent)
		self.okButton.hide()
		self.cancelButton.hide()

def standaloneCutlist():
	tm_build = time.time()
	#
	tm_build = time.time()
	gui = ConfigWindow()
	#gui.show()
	QtGui.QApplication.processEvents() # ok
	#tm_build = round(time.time()-TM_TOTAL, 3)

	tm_load = time.time()
	try:
		gui.page.loadManager.megaLoad(load_secret='asdasdasd')
	except:
		gui.page.load()
	gui.show()

	print '-'*80
	print 'Imports    ', TM_IMPORT
	print 'Built in   ', tm_build
	print 'Load in    ', round(time.time()-tm_load, 3)
	print 'Total      ', round(time.time()-TM_TOTAL, 3)
	return gui

if __name__=='__main__':
	gui = standaloneCutlist()
	scheme.CUSTOM_STYLESHEETS = True
	scheme.applyScheme(gui, applyNewStyleSheet_yesReally=True)
	qapp.exec_()