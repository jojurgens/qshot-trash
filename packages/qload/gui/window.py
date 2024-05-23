# -*- coding: utf-8-*-
from __future__ import division, print_function as _print_function

import sys
import time

_TM = time.time()
TIME_TOTAL = time.time()

import qshot
import qshot.core
import qshot.context
import qshot.qt
from qshot.qt import QtCore, Qt

import qshot.icons2 as qicons
import qshot.qt.window as qtwindow
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtw

from .. import __version__ as _qload_version
from .. import settings
from .. import paths
from .. import actions
from .. import constants as c
from . import sidebar
from . import toolbar
from . import filelist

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
##		self.page_type = 'Asset'
##		self.currentEntity = None
		self._customSelection = None

		## auto completion helper
		import qshot.context
		self.ctx = None
		isinstance(self.ctx, qshot.context.Context)

	def bootstrap(self, APPX):
		self._app_id_refactor = APPX.__id__ # damnit

		import qshot.gui.main_config as main_config
		self.config_global = main_config.GuiConfig(self, APPX) # bootstrap

		self.app = qshot.core.connect_app(self, APPX, 'PublishedWindow')
		APPX.window = self
		isinstance(self.app, qshot.core.Application)

	# some silly debug, to ensure no other classes try to set context here:
	@property
	def context(self):
		#qshot.RAISE_HELL('piss')
		return self.app.context

	def setProject(self, project):
		# Called by app.set_project
		self.app.set_context(None)
		self._customSelection = None
		if settings.MAINPANEL_QGRID:
			self.fileList.clear() # type: ignore
		actions._set_actions_enable(self, None, None)
		self.mainTab.setProject(project)

	def _BUILD_____________________________________________________(self): pass

	def _build(self):
		testdb = (' - TEST DATABASE' if qshot.database_config().test_db\
		          else '')
		version = '%s (qshot %s)' % (_qload_version, qshot.__version__)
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
		layout.setContentsMargins(0,5,0,15)
		layout.setSpacing(10)

		self.sidebar = self._buildSidebar() # ads self.projectButton, self.sidebar.assetList
		layout.addWidget(self.sidebar)

		# ===============================================================================
		# FileList (main gui area)
		self.mainTab = filelist.MainWidget(self, self.app)
		layout.addWidget(self.mainTab)

		self.mainTab.itemDoubleClicked.connect(lambda *x: self._onFileListDoubleClick(*x))
		self.mainTab.slectionChanged.connect(lambda *x: self.fileSelectionChanged(*x))
		self.mainTab.filtersChanged.connect(lambda *x: self._onFileListFiltersChanged(*x))

		if settings.MAINPANEL_QGRID:
			self.fileList = self.mainTab.fileList
		#else:
		#	self.fileList = None

		self.groupedView = self.mainTab.groupedView

		# ===============================================================================

		self._buildToolBar()
		if settings.MAINPANEL_QGRID and not settings.SHOW_SUBTABS:
			self.fileList.bottomPane.hide()# type: ignore
		self._log.debug('build done')

	def _buildToolBar(self):
		def toolbarCommand(what):
			if what=='pleaseReloadDearSir':
				self.app.execute_command('reload20298', {})
			else:
				self.app.execute_command(what, {'entities': self.mainTab.slectedFiles(),
					                             'caller': 'toolbar'})
		self._toolBar = toolbar.QLoadToolBar(self, self.app._gui_settings)

		# set toolbar orientation to saved or default (top with icons+text, or on the left with icons only)
		orientation = self.app.preferences2018.toolbar_orientation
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

		if qshot.DEV and settings.MAINPANEL_QGRID and hasattr(self.fileList.toolBar, 'debugButton'):
			self._debugMenu = toolbar.DebugMenu(self)
			self._debugMenu.signal_command.connect(
				lambda *x: self.app.execute_command(*x)
			)
			self.fileList.toolBar.debugButton.setMenu(self._debugMenu)

		actions._set_actions_enable(self, None)

	def _buildSidebar(self):
		self._log.debug('_buildSidebar start')
		bar = sidebar.SideBar(self, self.app)
		#if sidebar.OLD_SIDEBAR:
		#	bar.projectButton.changed.connect(lambda prj: self.app.set_project(prj))

		return bar

	def _setupHotkeys(self):
		if settings.MAINPANEL_QGRID:
			def showExplorer():
				self.fileList.sub_tabs.expandPanel(200)
			qth.makeAction(self, 'Show Explorer', showExplorer, shortcut='Alt+E')

	def keyPressEvent(self, event):
		if event.key() == Qt.Key_Escape:
			if getattr(self._toolBar, 'launcher', None) is not None:
				self._toolBar.launcher.hide()
		super(PublishedWindow, self).keyPressEvent(event)

	def _onFileListFiltersChanged(self):
		self._log.debug('')
		# filter hack @9e4901
		# todo: Maybe just filter displayed stuff, not do full reload,
		# but this is less work at this point
		qshot.RAISE_HELL('mainTab.loadShit')

	def _onFileListDoubleClick(self, item):
		"""Run the OpenFile command"""
		self._log.debug('_onFileListDoubleClick')
		filepath = item['code']

		self.app.execute_command(c.OPEN_FILE, {})
		#self.fileList.reloadGridFromPage()
		self._log.debug('_onFileListDoubleClick done')

	def fileSelectionChanged(self, entities):
		self._log.debug('')
		if not entities:
			self.app.set_context(None)
			for widget in self._toolBar._actions.values():
				widget.setEnabled(False)
			return

		self.app.update_context(current_variations = entities)
		if settings.MAINPANEL_QGRID:
			try:
				actions._set_actions_enable(self, entities[0])
			except:
				pass
		else:
			actions._set_actions_enable(self, entities[0])

		##if settings.EXPLORER_PANEL:
		##	if self.panelVisible('explorer'):
		##		panel = self.getPanel('explorer')
		##		paths.setExplorerWidgetPath(panel, self.ctx,
		##		                            gridSelectionData['selectedRowsData'])
		self._afterSetContext()

	def _afterSetContext(self):
		self._log.debug('')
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
	##		import qshot.context
	##		tm = time.time()
	##		context = qshot.context.context_from_path(self.ctx.filepath)
	##		print('{:.3f}\n{}'.format(time.time()-tm, context))
    ##
	##	if hasattr(self.mainTab, 'contextLabel'):
	##		if self.ctx:
	##			self.mainTab.contextLabel.setText(self.ctx.info(html=False))
	##			self.mainTab.contextLabel.setToolTip(self.ctx.info(html=True))
	##		else:
	##			self.mainTab.contextLabel.setText('None')
	##			self.mainTab.contextLabel.setToolTip('')


	if qshot._NAVIGATION_HELPER:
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
			self.app.shutdown(_savePreferencesOnShitdonw2020=True)
			super(PublishedWindow, self).closeEvent(event)

	def getTab(self, name):
		"""Returns the tab widget for given panel.
		Use ``getPanel()`` to get the actual panel widget."""
		try:
			from qload.projectfile.projectfile_entity_tabs import TABNAMES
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
		except:
			return None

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
		if tabName == 'log' and hasattr(self, '_logEntriesHACK') and settings.MAINPANEL_QGRID:
			for entry in self._logEntriesHACK:
				self.fileList.sub_tabs.tabs['log'].load(entry)
			del(self._logEntriesHACK)

	def __misc(self): pass

	def logEntry(self, operation, data):
		if not settings.MAINPANEL_QGRID:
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

	# new style prefs saving. deprecated
	"""
	def getPrefs2020(self):
		return {
		    'window_width': self.width(),
		    'window_height': self.height(),
		    'toolbar_orientation': int(self._toolBar.orientation())
		}
	"""