# -*- coding: utf-8-*-
from __future__ import division, print_function as _print_function


import os,sys,time
import datetime as dt
from qshot.qsix import reload
_TM = time.time()
TIME_TOTAL = time.time()

import qshot
import qshot.core
import qshot.core.context
import qshot.qt
from qshot.qt import QtGui, QtCore, QtWebKit, Qt

import qshot.icons2 as qicons
import qshot.qt.window as qtwindow
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtw
import qshot.gui.ui.icons.qrc
from qshot import loggers
from qshot.gui.pages import tabs

# Old Qshot in Maya does a lot of stupid stuff, so we can't user relative imports here:
import qload_old
from qload_old import load
from qload_old import paths
from qload_old import actions
from qload_old import requests
from qload_old import constants
from qload_old.gui import sidebar
from qload_old.gui import toolbar
from qload_old.gui import filelist
from qload_old.constants import HOOKS

from qshot import loggers

SHOW_SUBTABS = False



class PublishedWindow(qtwindow.FunkyWindow):
	_log = loggers.getLogger(__name__+'.PublishedWindow')
	requestUpdate = QtCore.Signal(str, dict)

	def __init__(self, parent, project=None):
		super(PublishedWindow, self).__init__(parent)
		self._log.info('')
		import qshot.qt
		qshot.qt.set_windows_app_id('PublishedWindow')

		self.DICT = self.__dict__
		self.page_type = 'Asset'
		self.currentEntity = None
		self._customSelection = None

		## auto completion helper
		import qshot.core.context
		self.ctx = None
		isinstance(self.ctx, qshot.core.context.Context)

	def bootstrap(self, APPX):
		self._app_id_refactor = APPX.__id__ # damnit

		import qshot.gui.main_config as main_config
		self.config_global = main_config.GuiConfig(self, APPX) # bootstrap

		self.appx = qshot.core.connect_to_app2(self, APPX, 'PublishedWindow')
		APPX.window = self
		isinstance(self.appx, qshot.core.Application)

	# some silly debug, to ensure no other classes try to set context here:
	@property
	def context(self):
		return self.appx.context

	##def _set_context(self, context):
	##	self.ctx = context
	##	self._onContextChanged()

	def setProject(self, project):
		# Called by app.set_project
		self.appx.clear_context()
		self._customSelection = None
		if not filelist.DEPR_OLD:
			self.fileList.clear()
		actions._set_actions_enable(self, None, None)
		self.mainTab.setProject(project)

	def _BUILD_____________________________________________________(self): pass

	def _build(self):
		testdb = (' - TEST DATABASE' if qshot.database_config().test_db\
		          else '')
		version = '%s (qshot %s)' % (qload_old.__version__, qshot.__version__)
		title = ('QLoad %s%s' % (version, testdb))
		if qshot.DEBUGMODE:
			title += ' ' + qshot.qt.QT_VERSION
		self.setWindowTitle(title)

		self.setWindowIcon(qicons.qshot.load4.QIcon)
		# http://icons.iconarchive.com/icons/designbolts/thin-download/512/Download-Button-icon.png

		self.widget = qtw.qWidget(self, 'centralWidget')
		self.setCentralWidget(self.widget)
		self.resize(1000, 600)

		# Call the main gui building method
		self._buildGui()
		self._setupHotkeys()

	def _buildGui(self):
		"""Build the gui"""
		self._log.debug('build start')
		layout = qtw.qHBoxLayout(self.widget, 'mainLayout')
		layout.setContentsMargins(0,0,0,15)

		self.sidebar = self._buildSidebar() # ads self.projectButton, self.sidebar.assetList
		layout.addWidget(self.sidebar)

		# ===============================================================================
		# FileList (main gui area)
		self.mainTab = filelist.MainWidget(self, self.appx)
		layout.addWidget(self.mainTab)

		self.mainTab.itemDoubleClicked.connect(lambda *x: self._onFileListDoubleClick(*x))
		self.mainTab.slectionChanged.connect(lambda *x: self.fileSelectionChanged(*x))
		self.mainTab.filtersChanged.connect(lambda *x: self._onFileListFiltersChanged(*x))
		#self.mainTab.selectionChanged.connect(
		#    lambda sel, old: self.fileSelectionChanged(sel, old))


		self.fileList = self.mainTab.fileList
		self.groupedView = self.mainTab.groupedView

		# ===============================================================================

		self._buildToolBar()
		if not qload_old.SHOW_SUBTABS and not filelist.DEPR_OLD:
			self.fileList.bottomPane.hide()
		self._log.debug('build done')

	def _buildToolBar(self):
		def toolbarCommand(what):
			if what=='pleaseReloadDearSir':
				self._reloadWindow()
			else:
				self.appx.execute_command(what, {'entities': self.mainTab.slectedFiles(),
					                             'caller': 'toolbar'})
		self._toolBar = toolbar.QLoadToolBar(self, self.appx._gui_settings)

		# set toolbar orientation to saved or default (top with icons+text, or on the left with icons only)
		orientation = self.appx.preferences2018.toolbar_orientation
		if not orientation:
			orientation = 2 # default vertical
		if orientation==2: # Qt.Orientation.Vertical
			self.addToolBar(Qt.LeftToolBarArea, self._toolBar)
			self._toolBar._onOrientationChanged(2)
			self._toolBar.setStyleSheet('background-color: rgb(50,50,50)')
		else:
			self.addToolBar(self._toolBar)
			self._toolBar._onOrientationChanged(1)

		self._toolBar.signal_command.connect(lambda x: toolbarCommand(x))

		if qshot.DEV and not filelist.DEPR_OLD and hasattr(self.fileList.toolBar, 'debugButton'):
			self._debugMenu = toolbar.DebugMenu(self)
			self._debugMenu.signal_command.connect(
				lambda *x: self.appx.execute_command(*x))
			self.fileList.toolBar.debugButton.setMenu(self._debugMenu)

		actions._set_actions_enable(self, None)

	def _buildSidebar(self):
		self._log.debug('_buildSidebar start')
		bar = sidebar.SideBar(self, self.appx)
		bar.projectButton.changed.connect(lambda prj: self.appx.set_project(prj))

		if self.appx._gui_settings['multi_select']:
			bar.assetList.entitySelectionChanged.connect(
	            lambda x: self._onAssetListSelectionChanged(x))
		else:
			bar.assetList.itemClicked.connect(
	            lambda *x: self._onAssetListClicked(bar.assetList, *x))

		return bar

	def _setupHotkeys(self):
		if not filelist.DEPR_OLD:
			def showExplorer():
				self.fileList.sub_tabs.expandPanel(200)
			qth.makeAction(self, 'Show Explorer', showExplorer, shortcut='Alt+E')

	def keyPressEvent(self, event):
		if event.key() == Qt.Key_Escape:
			if getattr(self._toolBar, 'launcher', None) is not None:
				self._toolBar.launcher.hide()
		super(PublishedWindow, self).keyPressEvent(event)

	def _onAssetListSelectionChanged(self, entities):
		"""All context changing and filelist loading starts here"""
		# TODO: Context is ONLY set when switching assets, not when selecting steps.
		if entities and  entities[0] in ('Favorites', 'Recent', 'References'):
			self._customSelection = entities
			self.mainTab.loadShit(entities, None)
			self.appx.clear_context()
			if not filelist.DEPR_OLD:
				self.fileList.clear()
			actions._set_actions_enable(self, None, None)
			return

		self._customSelection = None
		self._multiLoad_entitities_refactor = entities # what's this?
		if entities and len(entities)==1:
			self._log.debug('Selected %s' % entities[0]['code'])
			self.currentEntity = requests.find_one(entities[0]['entity_type'],
		                                           id=entities[0]['id'])
			context_data = {'entity': {'code': self.currentEntity['code'],
			                           'entity_type': 'Asset',
			                           'id': self.currentEntity['id'],
			                           'path_ref': None,
			                           'path_root': None,
			                           'project':self.currentEntity['project'],
			                           'type': self.currentEntity['type']},
			                'filepath': None,
			                'project': self.currentEntity['project'],
			                'step': {'code': None, 'name': None}}
			self.ctx = self.appx.set_context(secret_argument=666, **context_data)
			self.mainTab.loadShit([self.currentEntity], self.ctx)
			actions._set_actions_enable(self, None, [constants.HOOKS.open_file])
		else:
			self.currentEntity = None
			self.appx.clear_context()
			self.mainTab.clear()
			actions._set_actions_enable(self, None, None)
		self._afterSetContext()

	def _onFileListFiltersChanged(self):
		self._log.debug('')
		# filter hack @9e4901
		# todo: Maybe just filter displayed stuff, not do full reload,
		# but this is less work at this point
		self.mainTab.loadShit(self._multiLoad_entitities_refactor, self.ctx)

	def _onFileListDoubleClick(self, item):
		"""Run the OpenFile command"""
		self._log.debug('_onFileListDoubleClick')
		self.ctx = self.appx.set_context(secret_argument=666, **item['context_data'])
		self._afterSetContext()
		filepath = item['code']

		self.appx.execute_command(HOOKS.open_file, {})
		#self.fileList.reloadGridFromPage()
		self._log.debug('_onFileListDoubleClick done')

	def fileSelectionChanged(self, entities):
		self._log.debug('')
		if not entities:
			self.appx.clear_context()
			for widget in self._toolBar._actions.values():
				widget.setEnabled(False)
			return

		self.ctx = self.appx.set_context(secret_argument=666, **entities[0]['context_data'])
		print(self.appx.context)
		actions._set_actions_enable(self, entities[0])

		if self.panelVisible('explorer'):
			panel = self.getPanel('explorer')
			paths.setExplorerWidgetPath(panel, self.ctx, gridSelectionData['selectedRowsData'])
		self._afterSetContext()

	def _afterSetContext(self):
		self._log.debug('')
		if qshot.DEBUGMODE and self.ctx and self.ctx.filepath:
			tm = time.time()
			context = qshot.core.context.context_from_path(self.ctx.filepath)
			print('{:.3f}\n{}'.format(time.time()-tm, context))

		if hasattr(self.mainTab.groupedViewWidget, 'contextLabel'):
			label = self.mainTab.groupedViewWidget.contextLabel
			if self.ctx:
				info = self.ctx.info(html=False) + ' - %s' % self.ctx.filepath
				label.setText(info)
				label.setToolTip(self.ctx.info(html=True))
			else:
				label.setText('None')
				label.setToolTip('')

	def _onPublishEventSelected(self, view, rowdata):
		self._log.debug('')

	##def _onContextChanged(self):
	##	self._log.debug('')
	##	if qshot.DEV and self.ctx and self.ctx.filepath:
	##		import qshot.core.context
	##		tm = time.time()
	##		context = qshot.core.context.context_from_path(self.ctx.filepath)
	##		print('{:.3f}\n{}'.format(time.time()-tm, context))
    ##
	##	if hasattr(self.mainTab, 'contextLabel'):
	##		if self.ctx:
	##			self.mainTab.contextLabel.setText(self.ctx.info(html=False))
	##			self.mainTab.contextLabel.setToolTip(self.ctx.info(html=True))
	##		else:
	##			self.mainTab.contextLabel.setText('None')
	##			self.mainTab.contextLabel.setToolTip('')


	if 0:
		def _MISC_GUI______________________________________________(self): pass

	def closeEvent(self, event):
		"""
		Hide window if running inside Maya, Nuke or similar. If running
		standalone, call App.shutdown() to remove references to Qt objects, then
		save preferences and exit
		"""
		self._log.debug('')
		if 'maya' in sys.executable:
			self.hide()
			event.ignore()
		else:
			self.appx.shutdown(_savePreferencesOnShitdonw2020=True)
			super(PublishedWindow, self).closeEvent(event)

	def getTab(self, name):
		"""Returns the tab widget for given panel.
		Use ``getPanel()`` to get the actual panel widget."""
		from qload_old.projectfile.projectfile_entity_tabs import TABNAMES
		if name=='notes':
			return  self.fileList.rightPane.tabs[TABNAMES.notes]
		if name=='publishEvents':
			return  self.fileList.rightPane.tabs[TABNAMES.publishEvents]
		elif name == 'explorer':
			return self.fileList.sub_tabs.tabs.get(TABNAMES.explore)
		elif name == 'childFiles':
			return self.fileList.sub_tabs.tabs[TABNAMES.qload_relatedFiles]
		elif name == 'log':
			return self.fileList.sub_tabs.tabs[TABNAMES.qload_eventLog]
		else:
			raise NotImplementedError(name)

	def getPanel(self, name):
		"""Returns the pane widget for given name.
		Use ``getTab()`` to get the parent tab widget."""
		if name=='notes':
			return self.getTab('notes').content
		if name=='publishEvents':
			return self.getTab('publishEvents').content
		elif name == 'explorer':
			return self.getTab('explorer').content
		elif name == 'childFiles':
			return self.getTab('childFiles').content
		elif name == 'log':
			return self.getTab('log').content
		else:
			raise NotImplementedError(name)

	def panelVisible(self, name):
		panel = self.getTab(name)
		if not panel:
			return False
		if name in ('publishEvents','notes'):
			return panel.isVisible() and panel.width() > 20 and panel.width() > 20
		if name in ('explorer','childFiles','log'):
			return panel.isVisible() and panel.height() > 20 and panel.height() > 20

	def _addWidgetToolTips(self):
		qth._addWidgetToolTips(self)

	def _onSubtabBuilt(self, tabLayout, tabName, tabLabel, lazyWidget, tabWidget):
		self._log.debug('')
		if tabName == 'log' and hasattr(self, '_logEntriesHACK') and not filelist.DEPR_OLD:
			for entry in self._logEntriesHACK:
				self.fileList.sub_tabs.tabs['log'].load(entry)
			del(self._logEntriesHACK)

	def __misc(self): pass

	def logEntry(self, operation, data):
		if filelist.DEPR_OLD:
			return
		pass
	"""

		self._log.nag2('logEntry %s' % operation)
		data = data or {}
		data = data.copy()
		data.update({'operation': operation,
		             'filepath': data.get('filepath',''),
		             'time': dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S')})
		logTab = self.getTab('log')
		if 'LazyWidget' not in str(logTab):
			logTab.load(data)
		else:
			# stupid hack - fill up a list with events, so that they will be
			# displayed if log panel is built
			if not hasattr(self, '_logEntriesHACK'):
				self._logEntriesHACK = []
			self._logEntriesHACK.append(data)
	"""

	def getPrefs2020(self):
		return {
		    'window_width': self.width(),
		    'window_height': self.height(),
		    'toolbar_orientation': int(self._toolBar.orientation())
		}

	def reload(self):
		self.mainTab.loadShit([self.currentEntity], self.ctx)
	_reloadWindow = reload