# FIXME: columnschema_page.py & config_page.py are mainly the same code and should be combined
from __future__ import print_function
import time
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
import qshot.api.duplicate
import qshot.gui.pages.entity_page
import qshot.gui.main_config as main_config
import qshot.qt.darkscheme as scheme
import qshot.entities.columnschema.page.columnschema_menu as columnschema_menu
from qshot.entities.columnschema.page.__init__ import _SHOW_ALL_PROJECTS_HACK

import qshot.loggers2 as _loggers
_LOGNAME = _loggers.getLogName(__file__)

class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'ColumnSchema'
	_log = _loggers.getLogger(_LOGNAME+'.ConfigPage')

	_config_overrides = {
	    'pageConfig2017': {
	        'has_right_sidebar': True,
	        'auto_load': True
	        },
	    'classes': {
	        'GridContextMenuX': columnschema_menu.ViewContextMenu,
	        'GridContextMenuX_module': columnschema_menu
	    },
	}
	def _afterBuild(self):
		self.toolBar.filters_changed.connect(self.filterData)

	def editPanel(self):
		return self.rightPane.tabs.get('edit')

	def reloadGridFromPage(self, *args, **kwargs):
		cond = self.toolBar.getCondition()
		self.filterData(cond)

	def filterData(self, filters):
		self._log.debug(filters)
		self.pageGrid.LOADER.load17(filters)

	def afterGridSelectionChangedSlot(self, gridSelectionData):
		self._log.debug('config_page.Page._afterGridSelectionChangedSlot()')
		editPanel = self.editPanel()
		if editPanel is None or 'LazyWidget' in str(editPanel):
			return
		if rows:
			data = rows[0].sourcedata
			if data['datatype'] == 'list':
				editPanel.load(data['value'].split(','))
				return
		self.editPanel().clear()

	def _command_delegator(self, what, args):
		self._log.debug(what)
		if what == 'duplicate_entry':
			new = qshot.api.duplicate.duplicate(args['firstSelected'])
			# This used to call self.pageGrid.insertGridRows()
			# but that method has been deprecated. Changed to using updateRows(),
			# but will test later
			self.pageGrid._gridUpdateRows([new.extract()], insertNew=True)
		elif what == 'delete_entry':
			import qshot.api.retire as retire
			retire.retire('ColumnSchema', args['selected'])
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
	# 3.0 1:
	"""
	def cmd_create(self):
		self._log.debug('')
		project = self.toolBar.projectButton.project()

		#import qshot.gui.create_entities as cr
		#project = self.projectButton.project()
		if project['code']=='All':
			from qshot.config import default_projects
			project = default_projects['default']

		def dialogCreatedCallback(dialog):
			dialog.after_save.connect(self.createdConfig)

		args = {
	        'page': self,
	        'entity_type': 'ColumnSchema',
	        'project': project,
		    'entityData': {'link_type': 'Shot'},
	        'callback': dialogCreatedCallback
	        }
		self.widget.signal_pageShowDialog.emit(
	        qshot.constants.dialogs.CREATE_ENTITY, args)
	"""
	def createdConfig(self, entities):
		# This used to call self.pageGrid.insertGridRows()
		# but that method has been deprecated. Changed to using updateRows(),
		# but will test later
		self.pageGrid._gridUpdateRows(entities, insertNew=True)

class ColumnSchemaWindow(QtGui.QMainWindow):
	def __init__(self, parent, APPX):
		super(ColumnSchemaWindow, self).__init__(None)#app_id = qshot.__id__)
		tm = time.time()
		self.DICT = self.__dict__
		self.app18 = qshot.connect_app2018(self, APPX, 'ColumnSchemaWindow')
		self._app_id = self.app18.__id__
		self.config_global = main_config.GuiConfig(self, self.app18, standalone=True)
		print('load config in %s sec', round(time.time()-tm, 3))
		self.setWindowTitle('QConfig')
		self.setWindowIcon(qicons.actions.config_dark.QIcon)

	def buildWindow(self):
		ARGS = {
		    'app_id': qshot.__id__,
		    'config_global': self.config_global}

		tm = TM = time.time()
		self.page = Page(self, self.app18,
		                 objectName2018 = 'ConfigGrid',
		                 project = _SHOW_ALL_PROJECTS_HACK,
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
##		super(ColumnSchemaWindow, self).show()
##		#_SPLASHSCREEN.hide()

	def closeEvent(self, event):
		qsettings = self.config_global.save()
		qsettings.setValue('ColumnSchemaWindow_geo', self.saveGeometry())
		qsettings.setValue('ColumnSchemaWindow_state', self.saveState())

##	#@qshot.catch_errors
##	def restoreSettings(self):
##		qsettings = QtCore.QSettings(*self._app_id)
##		if not qsettings.allKeys():
##			self.resize(1500, 800)
##		if qsettings.value('ColumnSchemaWindow_geo'):
##			self.restoreGeometry(qsettings.value('ColumnSchemaWindow_geo'))
##			self.restoreState(qsettings.value('ColumnSchemaWindow_state'), 1)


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
	id_2018 = ('Qshot ColumnSchemaWindow', '2.4')

	def build_gui(self, parent=None):
		"""Implement in subclass"""
		self.window = ColumnSchemaWindow(parent, self)
		self.window.buildWindow()
		self.gui.apply_dark_scheme()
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
	qapp.exec_()
