# -*- coding: utf-8-*-
from __future__ import division, print_function as _print_function

# TODO 2020
# context not always set
# toolbar use new gui


# OLD FRODE TODO:
u"""TODO

Project-config for steps

ja hei

Her er en ønskeliste sålangt, sikkert mer men jeg har notert ting etterhvert som jeg har oppdaga de, deler av det her trenger sikkert mer forklaring.

- Sammsvar mellom thumbnails i publish og thumbnails i qload.
- Virker ikke som qshot blir oppdatert når man publisher assets.
- Screengrab har en tendens til å forvirre, kan vi bare bruke thumbnails?
- check boxes for model light og rig, og hvis man åpner qload i en anim scene så blir bare rig huka av, ellers reffer de feil scene.
- Det ønskes at rekkefølge på model, rig og look bestandig er den samme.
- når man bruker piltastene opp og ned når man har valgt en asset, oppdateres ikke lista til høyre over model, look og rig.
- Hadde vært fint med status på model, rig og look.

FIXED
- Raskere startup (dette er beta - skru på qmenu>scripts>Fast Qload Startup)
- Søke felt over asset lista, slik at man slipper å bruke tid på å lete i lista, ofte er lista så lang at man bruker lang tid.
- Hadde vært fint med shapes i tillegg til model, rig og look.
- Refferencing funker ikke, hvis man høyreklikker på model, look eller rig, fint hvis det hadde funka.
- Det ønskes at registrering av assets skjer "behind the scenes", dette er noe artister burde slippe å tenke på.
- at create knappen funker, nå ser den ut til å ikke gjøre noe.

Frodo:
Ingenting som haster, men jeg savner 2 ting, 1: hvis man starter qload, og
qload vinduet allerede fins, at det popper opp. nå hvis det vinduet liger
bak 100 andre vinduer, så må man lete til man finner det, hadde vært
fint om det poppa opp hvis det var minimert, og at det kom til fronten av
alle vinduene. 2: det at man kan unreffe references, jeg reffer utrolig
mange ganger fra qload daglig, hadde vært fint om kan kunne høyreklikka
og unreference i stedet for å finne tak i refference editorn hver gang man
skal fjerne en refference.
"""
# bugs 2018:
# Snapshot fails and window hangs when registering currently open file
# Hide stupid tools iconButton in SnapShot dialog

# Run in Maya:
"""
import sys
sys.path.append(r'c:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\packages')
sys.path.append(r'c:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev')
import qload.manage
qload.manage.launch()
"""
import os,sys,time
import datetime as dt
_TM = time.time()
TIME_TOTAL = time.time()
import qshot
import qshot.core
from qshot.qt import QtGui, QtCore, QtWebKit, Qt, set_windows_app_id

import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.qt.widgets.stateful as stateful
import qshot.qt.window
import qshot.qt.qtwidgets as qtw
import qshot.gui.misc
import qshot.qt.tank.debug as qtdb
import qshot.ui.icons.qrc
import qshot.ui.icons_gui.gui_qrc
from qshot.gui.pages import tabs

from qload import __version__
import projectfile.projectfile_page as projectfile_page
import load
import sidebar
import toolbar
import paths
import actions
import requests
import __init__ as qload
from constants import HOOKS

import qshot.loggers2 as loggers

SHOW_SUBTABS = False
_LOGNAME = 'qload.gui'

class PublishedWindow(qshot.qt.window.MainWindow):
	_log = loggers.getLogger(_LOGNAME+'.PublishedWindow')
	requestUpdate = QtCore.Signal(str, dict)

	def __init__(self, parent, project=None):
		super(PublishedWindow, self).__init__(parent)
		self._log.info('')
		set_windows_app_id('PublishedWindow')

		self.DICT = self.__dict__
		self.page_type = 'Asset'
		self.currentEntity = None

		## auto completion helper
		import qshot.context
		self.ctx = None
		isinstance(self.ctx, qshot.context.Context)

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

	def _set_context(self, context):
		self.ctx = context
		self._onContextChanged()

	def __BUILD(self): pass

	def _build(self):
		testdb = (' - TEST DATABASE' if qshot.database_config.test_db\
		          else '')
		version = '%s (qshot %s)' % (__version__, qshot.__version__)
		title = ('QLoad %s%s' % (version, testdb))
		if qshot.USERNAME=='jo':
			title += ' '+qshot.QT_VERSION
		self.setWindowTitle(title)

		self.setWindowIcon(qicons.qshot.load4.QIcon)
		# http://icons.iconarchive.com/icons/designbolts/thin-download/512/Download-Button-icon.png

		self.widget = qtw.qWidget(self, 'centralWidget')
		self.setCentralWidget(self.widget)
		self.resize(1000, 600)
		self.restoreSettings()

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
		self.mainTab = MainWidget(self, self.appx)
		layout.addWidget(self.mainTab)

		self.mainTab.itemDoubleClicked.connect(self._onFileListDoubleClick)
		self.mainTab.selectionChanged.connect(self.fileSelectionChanged)
		self.mainTab.filtersChanged.connect(self._onFileListFiltersChanged)
		#self.mainTab.selectionChanged.connect(
		#    lambda sel, old: self.fileSelectionChanged(sel, old))


		self.fileList = self.mainTab.fileList
		self.groupedView = self.mainTab.groupedView

		# ===============================================================================

		if qshot.DEBUGMODE:
			self.contextLabel = qtw.EllideLabel(self)
			self.contextLabel.setText('Context:')
			self.contextLabel.setMaximumHeight(20)
			self.fileList.GUI.page_layout.mainContentLayout.addWidget(self.contextLabel)

		self._buildToolBar()
		if not qload.SHOW_SUBTABS:
			self.fileList.bottomPane.hide()
		self._log.debug('build done')

	def _buildToolBar(self):
		def toolbarCommand(what):
			self.appx.execute_command(what, {'entities': self.slectedFiles(),
			                                 'caller': 'toolbar'})
		self._toolBar = toolbar.ToolBar(self, self.appx._gui_settings)

		# set toolbar orientation to saved or default (on the left, icons only)
		##orientation = QtCore.QSettings(*self._app_id_refactor)\
		##    .value('mainWindow_toolBar_orientation')
		orientation = 2
		if not orientation:
			orientation = 2 # default vertical
		if orientation==2:
			self.addToolBar(Qt.LeftToolBarArea, self._toolBar)
			self._toolBar._onOrientationChanged(2)
			self._toolBar.setStyleSheet('background-color: rgb(50,50,50)')
		else:
			self.addToolBar(self._toolBar)
			self._toolBar._onOrientationChanged(1)

		self._toolBar.signal_command.connect(lambda x: toolbarCommand(x))

		if qshot.DEV and hasattr(self.fileList.toolBar, 'debugButton'):
			self._debugMenu = toolbar.DebugMenu(self)
			self._debugMenu.signal_command.connect(
				lambda *x: self.appx.execute_command(*x))
			self.fileList.toolBar.debugButton.setMenu(self._debugMenu)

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
		def showExplorer():
			self.fileList.sub_tabs.expandPanel(200)
		qth.makeAction(self, 'Show Explorer', showExplorer, shortcut='Alt+E')

	def keyPressEvent(self, event):
		if event.key() == Qt.Key_Escape:
			if getattr(self._toolBar, 'launcher', None) is not None:
				self._toolBar.launcher.hide()
		super(PublishedWindow, self).keyPressEvent(event)

	def clearContext(self):
		self.currentEntity = None
		self.appx.clear_context()
		self.fileList.clear()

	def setContext(self, what, **kwargs):
		"""All context changing and filelist loading happens starts here"""
		if what=='assetListSelectionChanged':
			entities = kwargs['entities']
			if entities:
				self._log.debug('Selected %s' % entities[0]['code'])
				if len(entities)==1:
					self.currentEntity = requests.find_one(entities[0]['entity_type'],
						                                   id=entities[0]['id'])
					self.appx.set_context(None, secret_argument=666)
					self.mainTab.loadShit([self.currentEntity], self.ctx)
				else:
					self.clear_context()
			else:
				self.clear_context()

		elif what=='assetListClicked':
			requests.find_one('Asset', id=kwargs['ent_id'])
			self.appx.set_context(self.currentEntity, self.currentEntity['project'])
			self.mainTab.loadShit([self.currentEntity], self.ctx)

		elif what=='assetListClicked-clear':
			self.clear_context()

	def _onAssetListSelectionChanged(self, entities):
		"""
		Called when selection is changed in the sidebar's Asset list. Clears or
		loads the FileList and subtabs"""
		self._log.debug('')
		self._multiLoad_entitities_refactor = entities

	def _onFileListFiltersChanged(self):
		self._log.debug('')
		# filter hack @9e4901
		# todo: Maybe just filter displayed stuff, not do full reload,
		# but this is less work at this point
		self.mainTab.loadShit(self._multiLoad_entitities_refactor, self.ctx)

	def _onFileListDoubleClick(self, item):
		"""Run the OpenFile command"""
		self._log.debug('_onFileListDoubleClick')
		self.appx.set_context(secret_argument=666, **item['context_data'])
		filepath = item['code']

		self.appx.execute_command(HOOKS.open_file, {})
		#self.fileList.reloadGridFromPage()
		self._log.debug('_onFileListDoubleClick done')

	def fileSelectionChanged(self, entities):
		self._log.debug('')

		if self.panelVisible('publishEvents'):
			snapshotPanel = self.getTab('publishEvents')
			snapshotPanel.clear()
		else:
			snapshotPanel = None

		if not entities:
			self.appx.clear_context()
			for widget in self._toolBar._actions.values():
				widget.setEnabled(False)
			return

		self.appx.set_context(secret_argument=666, **entities[0]['context_data'])

		actions._set_actions_enable(self, entities[0])

		if snapshotPanel:
			files = load.loadSnapshotList(self, entities[0],
			                              fuckingHackOhMyGod=entities[0]['id'])
			snapshotPanel.content.pageGrid.LOADER.fillGrid(files,
			                                               emit_selection_changed=True,
			                                               caller='_onFileListClicked_old/load snapshots')

		if self.panelVisible('explorer'):
			panel = self.getPanel('explorer')
			paths.setExplorerWidgetPath(panel, self.ctx, gridSelectionData['selectedRowsData'])

	def _onPublishEventSelected(self, view, rowdata):
		self._log.debug('')

	def _onContextChanged(self):
		self._log.debug('')
		if qshot.DEV and self.ctx and self.ctx.filepath:
			import qshot.context
			tm = time.time()
			context = qshot.context.context_from_path(self.ctx.filepath)
			print('{:.3f}\n{}'.format(time.time()-tm, context))

		if hasattr(self, 'contextLabel'):
			if self.ctx:
				self.contextLabel.setText(self.ctx.info(html=False))
				self.contextLabel.setToolTip(self.ctx.info(html=True))
			else:
				self.contextLabel.setText('None')
				self.contextLabel.setToolTip('')
	def __settings(self): pass

	def settingsWrite(self):
		self._log.warn('settingsWrite not implemented')
		return

	def restoreDefaults(self):
		self._log.warn('restoreDefaults not implemented')

	def _MISC_GUI(self): pass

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
			self.appx.shutdown()
			super(PublishedWindow, self).closeEvent(event)
	def getTab(self, name):
		"""Returns the tab widget for given panel.
		Use ``getPanel()`` to get the actual panel widget."""
		from projectfile.projectfile_entity_tabs import TABNAMES
		if name=='notes':
			return  self.fileList.rightPane.tabs[TABNAMES.notes]
		if name=='publishEvents':
			return  self.fileList.rightPane.tabs[TABNAMES.publishEvents]
		elif name == 'explorer':
			return self.fileList.sub_tabs.tabs[TABNAMES.explore]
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
		if name in ('publishEvents','notes'):
			return panel.isVisible() and panel.width() > 20 and panel.width() > 20
		if name in ('explorer','childFiles','log'):
			return panel.isVisible() and panel.height() > 20 and panel.height() > 20
	def _addWidgetToolTips(self):
		qth._addWidgetToolTips(self)

	def _onSubtabBuilt(self, tabLayout, tabName, tabLabel, lazyWidget, tabWidget):
		# @8474874 goddamm laziness: Connect signals later
		self._log.debug('')
		if tabName == 'log' and hasattr(self, '_logEntriesHACK'):
			for entry in self._logEntriesHACK:
				self.fileList.sub_tabs.tabs['log'].load(entry)
			del(self._logEntriesHACK)

	def __misc(self): pass

	def logEntry(self, operation, data):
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

##
##class _GroupedViewWidget(QtGui.QMainWindow):
##	def __init__(self, parent):
##		super(_GroupedViewWidget, self).__init__(parent)
##		widget = QtGui.QWidget(self)
##		lay = QtGui.QHBoxLayout(self)
##		widget.setLayout(lay)
##		self.settoolba

class _GroupedViewWidget(QtGui.QWidget):
	def __init__(self, parent):
		super(_GroupedViewWidget, self).__init__(parent)
		self.mainLayout = QtGui.QVBoxLayout(self)
		self.setLayout(self.mainLayout)
		#toolBar
		# new ShotGun widget. Hopefully won't crash!
		import qshot.qt.tank.grouped_view2 as grview
		w = self.groupedView = grview.ShitGunView(None)

		w._default_item_delegate = grview.ShittyDelegate(w)
		model = grview.ShitGunModel(w)
		w.setModel(model)

		import projectfile.projectfile_toolbar as prf_toolbar
		self.toolBar = prf_toolbar.GroupedViewToolBar(self)

		self.mainLayout.addWidget(self.toolBar)
		self.mainLayout.addWidget(QtGui.QPushButton('Puling'))
		self.mainLayout.addWidget(w)

class MainWidget(QtGui.QTabWidget):
	_log = loggers.getLogger(__name__+'.MainWidget')
	itemDoubleClicked = QtCore.Signal(list) # entities
	selectionChanged = QtCore.Signal(list) # entities
	filtersChanged = QtCore.Signal()

	def __init__(self, parent, app):
		super(MainWidget, self).__init__(parent)
		self.app = qshot.core.connect_to_app2(self, app, 'MainWidget')

		# Old QGrid widget. This may crash with PySide2 - so dangerous too use.
		self.fileList = projectfile_page.Page(self, self.app,
		                                      objectName2018 = 'fileList',
		                                      project = self.app.project,
		                                      gridConfig = {'enableDragXXX': 1,
		                                                    'acceptDropXXX': 123,})
		self.fileList.buildPage()
		app.register_widget('fileList', self.fileList)
		app.connect_signal(self.fileList.widget.signal_command)

		# -------------------------------------------------------------------------
		self.groupedViewWidget = _GroupedViewWidget(self)
		self.groupedView = self.groupedViewWidget.groupedView

		self.app.register_widget('groupedView', self.groupedView)
		self.app.connect_signal(self.groupedView.signal_command)

		# -------------------------------------------------------------------------
		self.addTab(self.groupedViewWidget, ' New Gui ')
		self.addTab(self.fileList.widget, ' Old Gui ')

		# -------------------------------------------------------------------------
		self.fileList.pageGrid.signal_doubleClick.connect(self.onDoubleClick)
		self.groupedView.itemDoubleClicked.connect(self.onDoubleClick)

		self.groupedView.itemsSelected.connect(
		    lambda slection: self.onSelectionChanged(slection))

		self.fileList.pageGrid.signal_afterGridSelectionChanged.connect(
		    lambda slection: self.onSelectionChanged(slection))

		self.fileList.toolBar.filtersChanged.connect(self.filtersChanged)
		self.groupedViewWidget.toolBar.filtersChanged.connect(self.filtersChanged)

	def slectedFiles(self):
		if self.currentIndex()==0:
			return self.groupedView.slected()
		else:
			return self.fileList.content.selectedEntities()

	def loadShit(self, entities, context):
		self._log.debug('')
		if self.currentIndex()==0:
			files = self.fileList.pageLoadFiles(entities, context,
			                                    self.groupedViewWidget.toolBar.getFilters(),
			                                    actuallyLoadGridYouShithead=False)
			self.groupedView.pageLoadFiles(files)
		elif qload.QGRID in (True, 'whenVisible'):
			page = self.fileList
			files = self.fileList.pageLoadFiles(entities, context,
			                                    self.fileList.toolBar.getFilters(),
			                                    actuallyLoadGridYouShithead=True)

	def onSelectionChanged(self, fuckyou):
		if self.currentIndex()==0:
			self.selectionChanged.emit(fuckyou)
		else:
			self.selectionChanged.emit(fuckyou['selectedRowsData'])

	def onDoubleClick(self, *args):
		if self.currentIndex()==0:
			self.itemDoubleClicked.emit(args[0])
		else:
			index = args[1]
			item = index.internalPointer()
			data = item.sourceData
			self.itemDoubleClicked.emit(data)

