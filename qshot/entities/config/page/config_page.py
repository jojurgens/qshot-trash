from __future__ import print_function
# FIXME: columnschema_page.py & config_page.py are mainly the same code and should be combined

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
	qapp = QtGui.QApplication([])
	class Splash(QtGui.QSplashScreen):
		def showMessage(self, message):
			super(Splash, self).showMessage(message, QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeft, QtCore.Qt.blue)
	_splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot_beta\splashscreens\plunkert_config.jpeg")

	_SPLASHSCREEN = Splash(_splash_pix)#, QtCore.Qt.WindowStaysOnTopHint)
	_SPLASHSCREEN.show()

import qshot.application
import qshot.config as CONFIG
import qshot.icons2 as qicons
import qshot.api.db as db
import qshot.gui.pages.entity_page
import qshot.gui.main_config as main_config
import qshot.qt.darkscheme as scheme
import qshot.entities.config.page.config_menu as config_menu
import qshot.loggers2 as _loggers
_LOGNAME = _loggers.getLogName(__file__)

TM_IMPORT = round(time.time()-TM_IMPORT, 3)
TM_QUERY  = 0

class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'Config'
	_log = _loggers.getLogger(_LOGNAME+'.ConfigPage')

	_config_overrides = {
	    'pageConfig2017': {
	        'has_right_sidebar': True,
	        },
	    'classes': {
	        'GridContextMenuX': config_menu.ViewContextMenu,
	        'GridContextMenuX_module': config_menu
	    },
	}
	def _afterBuild(self):
		self.toolBar.filters_changed.connect(self.filterData)

	def editPanel(self):
		return self.rightPane.tabs['edit']

	def filterData(self, filters):
		self._log.debug(filters)
		self.pageGrid.LOADER.load17(filters)

	def afterGridSelectionChangedSlot(self, gridSelectionData):
		self._log.debug('config_page.Page._afterGridSelectionChangedSlot()')
		editPanel = self.editPanel()
		if not editPanel or 'LazyWidget' in str(editPanel):
			return
		if (gridSelectionData['selectedRowsData']
		    and gridSelectionData['selectedRowsData'][0]['datatype'] == 'list'):
			editPanel.load(gridSelectionData['selectedRowsData'])

			# Bug somewhere makes right panel/editor disabled
			self.rightPane.setEnabled(True)
			editPanel.setEnabled(True)
		else:
			editPanel.clear()

	def _command_delegator(self, what, args):
		self._log.debug(what)
		if what == 'duplicate_entry':
			new = db.duplicate(args['firstSelected'])
			# This used to call self.pageGrid.insertGridRows()
			# but that method has been deprecated. Changed to using updateRows(),
			# but will test later
			self.pageGrid._gridUpdateRows([new.extract()], insertNew=True)
		elif what == 'delete_entry':
			import qshot.api.retire as retire
			retire.retire('Config', args['selected'])
			self.reloadGridFromPage('delete_entry')
		else:
			super(Page, self)._command_delegator(what, args)

	def cmd_create(self):
		self._log.debug('')
		import qshot.gui.create_entities as cr
		gui = cr.show_dialog(self.widget, self.app18, self.page_type,
				             project=self.projectname)
		gui.after_save.connect(self.createdConfig)
		self._pageWindows.setdefault('createEntity',[])
		self._pageWindows['createEntity'].append(gui)

	def createdConfig(self, entities):
		# This used to call self.pageGrid.insertGridRows()
		# but that method has been deprecated. Changed to using updateRows(),
		# but will test later
		self.pageGrid._gridUpdateRows(entities, insertNew=True)

class ConfigWindow(QtGui.QMainWindow):
	def __init__(self, parent, APPX):
		super(ConfigWindow, self).__init__(None)#app_id = qshot.__id__)
		tm = time.time()
		self.DICT = self.__dict__
		self.app18 = qshot.connect_app2018(self, APPX, 'ConfigWindow')
		self._app_id = self.app18.__id__
		self.config_global = main_config.GuiConfig(self, self.app18, standalone=True)
		print('load config', round(time.time()-tm, 3))
		#self.build()
		self.setWindowTitle('QConfig')
		#self.setWindowIcon(qicons.launcher.tools.QIcon)
		self.setWindowIcon(qicons.actions.config_dark.QIcon)

	def buildWindow(self):
		ARGS = {
		    'app_id': qshot.__id__,
		    'config_global': self.config_global}

		tm = TM = time.time()
		self.page = Page(self, self.app18,
		                 objectName2018 = 'ConfigGrid',
		                 project = CONFIG.default_projects['kutoppen'],
		                 gridConfig = {'defaultGrouping': 'category'}
		                 )
		self.page.buildPage()
##		self.applyColorScheme()
		self.setCentralWidget(self.page.widget)

		import qshot.gui.header as header
		self.statusbar_contents = header.StatusBarContents(self, self.statusBar())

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
		return self.page.pageGrid.view3()

##	def show(self):
##		self.restoreSettings()
##		super(ConfigWindow, self).show()
##		#_SPLASHSCREEN.hide()

	def closeEvent(self, event):
		qsettings = self.config_global.save()
		qsettings.setValue('ConfigWindow_geo', self.saveGeometry())
		qsettings.setValue('ConfigWindow_state', self.saveState())

##	#@qshot.catch_errors
##	def restoreSettings(self):
##		qsettings = QtCore.QSettings(*self._app_id)
##		if not qsettings.allKeys():
##			self.resize(1500, 800)
##		if qsettings.value('ConfigWindow_geo'):
##			self.restoreGeometry(qsettings.value('ConfigWindow_geo'))
##			self.restoreState(qsettings.value('ConfigWindow_state'), 1)


from qshot.gui.pages.tabs import tabpanel
from qshot.qt.widgets.editDataTable import DataTableDialog
class EditTab(tabpanel.PagePanel):
	def buildPanel(self):
		self.content = DataTableDialog(self)
		self.addWidget(self.content)
		self.content.HACKSHIT_EntityTabWidget_Page = self.HACKSHIT_EntityTabWidget_Page
		self.content.HACKSHIT_EntityTabWidget = self.HACKSHIT_EntityTabWidget
		self.content.HACKSHIT_EntityTab = self

	def loadPanel(self, parentPageData, secretArg=''):
		if secretArg!='strutsetryne':qshot.RAISE_HELL('strutsetryne')
		datatype = parentPageData[0]['datatype']
		value = parentPageData[0]['value']
		if datatype=='list':
			self.content.load(value.split(','))
		else:
			self.content.load('')


class ConfigEditorApp(qshot.application.QshotApp):
	id_2018 = ('Qshot ConfigWindow', '2.4')

	def build_gui(self, parent=None):
		"""Implement in subclass"""
		self.window = ConfigWindow(parent, self)
		self.window.buildWindow()
		return self.window

	def show(self):
		self.window.show()
		self.window.page.loadManager.gigaLoad()


if __name__=='__main__':
	from _init_qt import _show_splashscreen
	qapp, splashcreen = _show_splashscreen('qconfig.jpg')
	import qshot
	appx = ConfigEditorApp()
	gui = appx.build_gui()
	gui.resize(1500, 1000)
	gui.move(100, 100)
	appx.show()
	splashcreen.hide()

	qapp = QtGui.QApplication.instance()
	sys.exit(qapp.exec_())
