"""`EntityPage` is responsible for setting up and managing a specific page in Qshot.

It handles the creation and configuration of the user interface, including
grids, panels, and toolbars.

The page interacts with data through filters and user input, and it
provides methods for loading, refreshing, and displaying data in response
to these actions. ::


   | Class      | Property name             | Type                         |
   |----------- |---------------------------|------------------------------|
   | EntityPage | DICT                      | dict                         |
   | EntityPage | app                       | QshotApp                     |
   | EntityPage | objectName2018            | str                          |
   | EntityPage | _pageWindows              | dict                         |
   | EntityPage | project                   | ProjectEntity or None        |
   | EntityPage | projectname               | str                          |
   | EntityPage | _parentPage               | EntityPage or None           |
   | EntityPage | _mainWindow               | QshotWindow or None          |
   | EntityPage | _internal                 | dict                         |
   | EntityPage | config_global             | GuiConfig or None            |
   | EntityPage | config_page               | PageConfig or None           |
   | EntityPage | loadManager               | LoadManager or None          |
   | EntityPage | widget                    | EntityPage_mainWidget or None|
   | EntityPage | gui                       | EntityPage_Gui or None       |
   | EntityPage | GUI                       | EntityPage_Gui or None       |
   | EntityPage | pageGrid                  | PageGrid or None             |
   | EntityPage | toolBar                   | ToolBar or None              |
   | EntityPage | sub_tabs                  | EntityTabWidget or None      |
   | EntityPage | sidebar                   | SideBar or None              |
   | EntityPage | detailsTab                | Unknown (from GUI)           |
   | EntityPage | PANELS                    | PanelManager or None         |
   | EntityPage | rightPane                 | EntityTabWidget or None      |
   | EntityPage | bottomPane                | EntityTabWidget or None      |
   | EntityPage | _loadFromSubtabsKaboohm   | bool                         |

"""

__all__ = ['EntityPage', 'LoadManager']

import sys, time
import datetime as dt
import warnings
import sys, time
import warnings
ttm = time.time

import qshot
from qshot import loggers, _CRASHPRINT
from qshot.qsix import map2
from qshot import constants as c, icons2 as qicons
from qshot.qt import QtCore, QtGui, Qt, _import_qtest, qthelpers as qth
from qshot.core import _timing
import qshot.application
import qshot.gui.menus
from qshot.qgrid import constants as qgconst
from qshot.lib import qdebug
from qshot.gui.tests.test_pages import CRASHPRINT
from . import _stuff
from . import page_config
from . import entity_grid
from . import entity_grid_save_refactor

if qshot.TYPE_CHECKING:
	from typing import Optional as opt                          # type: ignore # noqa
	import qshot.qt                                             # type: ignore # noqa
	import qshot.gui.main_config                                # type: ignore # noqa
	import qshot.gui.pages.entity_page_gui                      # type: ignore # noqa
	from qshot.api.typehint_helpers import ProjectObject        # type: ignore # noqa
	from qshot.entities.note.note_application import NoteGuiApp # type: ignore # noqa
	from . import entity_page_gui                               # type: ignore # noqa
	from PySide2.QtCore import SignalInstance                   # type: ignore # noqa
	from qshot.gui.pages.page_layout import PageLayout          # type: ignore # noqa
	from qshot.gui.pages._stuff import EntityPage_mainWidget    # type: ignore # noqa
	from qshot.entities.shot.page.shot_sidebar import SideBar   # type: ignore # noqa
	from qshot.entities.shot.page.shot_toolbar import ToolBar   # type: ignore # noqa
	from qshot.gui.pages.entity_grid import PageGrid            # type: ignore # noqa
	from qshot.gui.pages.entity_grid_load import GridLoader     # type: ignore # noqa
	from qshot.gui.pages.tabs.tabwidget import EntityTabWidget  # type: ignore # noqa
	from qshot.gui.main_config import GuiConfig                 # type: ignore # noqa
	from qshot.gui.pages.page_config import PageConfig          # type: ignore # noqa
	from qshot.application import QshotApp                      # type: ignore # noqa
	from qshot.api.entitylist import ProjectEntity              # type: ignore # noqa
	from qshot.gui.main import QshotWindow                      # type: ignore # noqa
	from qshot.qgrid2.data import DisplayData                   # type: ignore # noqa

# todo:
# REMOVE signal_set_task_value, set_task_multiple_values, etc
# RENAME _pageSelectedEntities
# MOVE selectRows
class LoadManager(object):
	"""
	Responsible for handling data loading operations for an `EntityPage`.
    It manages the process of loading, reloading, and refreshing data in the grid,
    as well as updating related UI components like panels and subtabs.

    Attributes:
        `page`: The `EntityPage` instance associated with this LoadManager.
        `PAGEDADDY`: Alias for the associated `EntityPage` instance.
        `pageConfig`:  `page_config.PageConfig` configuration specific to the page.
        `globalConfig`: `qshot.gui.main_config.GuiConfig` - global gui settings.
	"""
	_logload = loggers.getLogger(loggers.EXTRA_LOGGERS_NAMES['load']+'.LoadManager')

	def __init__(self, page):
		# type: (EntityPage) -> None
		self.page = page  # type: EntityPage
		self.PAGEDADDY = page

		self.pageConfig = self.page.config_page  # type: page_config.PageConfig | None
		self.globalConfig = self.page.config_global  # type: qshot.gui.main_config.GuiConfig

	gigaLoad = lambda slf, *args, **kwargs: slf.load(*args, **kwargs)
	def load(
		    self,
		    filters = None, # type: dict
		    clear = True,
		    force = False, # deprecate?
		    inject = None, # deprecate?
		    select_rows = None, # type: list[int]
		    caller = '',
		    injectRows2018 = False, # deprecate?
		    **swallow
		):
		"""
        Load data into the page's grid based on the provided filters and options.

		- `clear`: Whether to clear the grid before loading new data.
		- `force`: Force loading data even if filters haven't changed.
		- `inject`: Data to inject into the grid.
		- `select_rows`: List of ids of row to select after loading.
        """
		for arg in ('force', 'inject', 'injectRows2018'): # 'clear',
			if locals()[arg]:
				qshot.RAISE_HELL('arg IS used: ' + arg)
		if swallow:
			qshot.RAISE_HELL('Swallowed something')
		loggers.shortenedLog(
		    self._logload, loggers.DEBUG, "gigaLoad %s - caller: %s" % (filters, caller)
		)
		caller += 'gigaLoad > '
		if swallow:
			qshot.RAISE_HELL('swallow')
		h = self.page.pageGrid.VIEW.header()
		h.setStyleSheet('color:grey')

		if self.pageConfig.page_type=='Note':
			# hackbang, should happen in derived class
			if not filters:
				self._logload.warn('LoadManager not getting Note filters')
				filters = self.page.sidebar.getSidebarFilters('load')

			import qshot.entities.note.page.note_page_scratch as note_page_scratch
			result = note_page_scratch.find_notes(filters)
			self.page.pageGrid.LOADER.fillGrid(result, caller='note_page_scratch.load')
		else:
			if hasattr(self.page, 'step'):
				self.page.pageGrid.STEPSTEPSTEP = getattr(self.page, 'step')

			if not filters:
				filters = self.page.getPageFilters('load')

			self.page.pageGrid.LOADER.load17(
				filters,
				clear = clear,
				force = force,
				inject = inject,
				select_rows = select_rows,
				injectRows2018 = injectRows2018
			)

		self.page.widget.setCursor(Qt.ArrowCursor)
		h.setStyleSheet('')
		if not self.pageConfig.is_subtab and hasattr(self.page._mainWindow, 'statusbar_contents'):
			self.page._mainWindow.statusbar_contents.setStatusbarInfo(self.page, None)
		self._logload.nag(self.__class__.__name__+".load() done")

	def managerReload(
		    self, caller='',
		    clear = False,
		    filters = None,     # type: dict | list | None
		    force_load = None,  # type: bool | None # decrepating
		    include_ids = None, # type: list | None
		    select_rows = None, # type: list | None
		    busyCursor = True,
		    emit_selection_changed = False
		):
		"""
        Reload the data in the grid with optional filters and parameters.

        Args:
            `clear`: Whether to clear the grid before reloading.
            `force_load`: Deprecated?
            `include_ids`: Specific IDs to include in the reload.
            `select_rows`: List of ids of row to select after loading.
        """
		args = qdebug.locals_to_dict(locals())

		self.page.widget.setCursor(Qt.BusyCursor)
		self.page.pageGrid.LOADER.reload17(**args)
		self.page.widget.setCursor(Qt.ArrowCursor)

	def delayedLoadPanels(self, rows): # 3i93jd QuickScrub
		"""Delay the loading of panels Used primarily by the Shot Details page and possibly deprecated"""
		# this is still in use 2024-10
		if isinstance(rows, (list, tuple)):
			# bug on qshot.entities.shot.form.shotform.DetailsPanel.signal_detailsPageLoaded
			# and maybe other places as well
			rows = rows[0]
		elif isinstance(rows[0], (list, tuple)):
			rows = rows[0]
		self.page.afterGridSelectionChangedSlot(rows)

	def loadSubtabs(self, rows):
		"""Load data into subtabs based on the provided rows."""
		if not rows:
			self.clearSubtabs()
		else:
			for pane in (self.page.sub_tabs, self.page.rightPane):
				if pane:
					pane.loadVisibleTabs(rows)

	def clearSubtabs(self):
		"""Clear all data from subtabs."""
		self._logload.nag('')
		for pane in (self.page.sub_tabs, self.page.rightPane):
			if pane:
				pane.clearTabs()

	def loadNotes(self, sourcedata):
		"""Load notes into the note panel based on the source data."""
		# BUG 2022: Seems note panel may be loaded by both
		#           NoteTab.loadPanel() and by LoadManager.loadNotes()

		# TODO: Better testing of whether it's visible (not working w subtabs)
		noteApp = self.page.noteApp()
		if noteApp:
			self._logload.debug('call load on NotePanel')
			if sourcedata:
				noteApp.set_context(sourcedata)
			else:
				self._logload.debug('Clear NoteApp context')
				self.page.noteApp().clear_context()

	def loadMoviePanel(self, sourcedata):
		"""Load movie information into the info panel based on the source data."""
		if sourcedata is None:
			self.page.infoPanel.clear()
		else:
			if sourcedata:
				noteApp = self.page.noteApp()
				noteApp.set_context(sourcedata, refresh_gui=False)
				notes = noteApp.context.notes
			else:
				notes = []
			self.page.infoPanel.load(sourcedata, notes)

	def _debug_info(self):
		return {'-page': self.page._debug_info()}


class EntityPage(object):
	""" The main base class for managing a Qshot page.

	The class handles page creation by setting up the main widget and
	applying configuration settings. It builds the user interface by
	initializing components like grids, sidebars, and panels, which display
	and manage data.

	Once built, the page loads and reloads data based on user input, such as
	filter changes in the toolbar or sidebar. Data is fetched, and the page
	is updated accordingly. It manages events, such as selection changes and
	commands triggered by user actions, keeping the grid and other UI
	components synchronized.

	`EntityPage` provides many commands related to data manipulation,
	playback, and exporting, allowing the user to interact with and manage
	data through the interface.

	This class can be used directly, but is usually implemented as subclasses
	- for example `qshot.entities.shot.page.shot_page.Page` and similar for
	asstes, sequences, tasks, etc.
	"""
	_logbuild = loggers.getLogger(loggers.EXTRA_LOGGERS_NAMES['build']+'.EntityPage')
	_logload = loggers.getLogger(loggers.EXTRA_LOGGERS_NAMES['load']+'.EntityPage')
	_log = loggers.getLogger(__name__+'.EntityPage')

	_loadManagerClass = LoadManager
	_config_overrides  = {
	    c.PAGE_CLASSES: {c.QGRID_DEFAULT_MENU: qshot.gui.menus.ViewContextMenu},
	}

	def __init__(
		    self,
		    parent,  # type: QtGui.QWidget
		    app = None,  # type: QshotApp # type: ignore
		    project = None,  # type: ProjectObject # type: ignore
		    app_id = None,  # type: tuple[str, str] # type: ignore
		    config_page = None,  # type: PageConfig # type: ignore
		    gridConfig = None,  # type: dict # type: ignore
		    subTab = None,
		    parentPage = None,  # type: EntityPage # type: ignore
		    objectName2018 = '',  #

		    # Additional arguments that may also be passed through config_page
		    # The argument passed here takes precedence over values set in comfig_page
		    initialView = '',
		    viewLayout_box = True,
		    viewLayout_card = True,
		    has_toolbar = True,
		    has_toolBar = True,

		    # Various settings whose defaults will be set based on entity type
		    # (for example, the Shot page has notes, while other pages may not)

		    sidebar_width = None,  # type: int  | None
		    auto_load = None,           # type: bool | None
		    has_sidebar = None,         # type: bool | None
		    has_details = None,         # type: bool | None
		    has_subtabs = None,         # type: bool | None
		    has_right_sidebar = None,   # type: bool | None
		    has_movie = None,           # type: bool | None
		    has_text_search = None,     # type: bool | None
		    has_add_entity = None,      # type: bool | None
		    has_edit_entity = None,     # type: bool | None
		    has_open_dir = None,        # type: bool | None
		    has_tabs = None,            # type: bool | None
		    hasDetailsForm = None,      # type: bool | None
		    has_retire = None,          # type: bool | None
		    has_editMenu = None,        # type: bool | None
		    side_tabs = None,  # type: list | None

		    thumbnailRatio = None,  # type: float | None
		    **deprecatedArgs
		):
		"""
        Initialize the EntityPage with the given parameters.

        Args:
            - `parent`: The parent `QWidget`.
            - `app`: The Qshot application instance.
            - `project`:: The project object (a `ProjectEntity` or a placeholder dict for pages that aren't linked to any project).
            - `app_id`: `tuple[str, str]`
            - `config_page`: `page_config.PageConfig`
            - `gridConfig`: Grid configuration dict.
            - `subTab`
            - `parentPage`: The parent `EntityPage`, if any, when this page resides in a subpanel for another page.
            - `objectName2018`
            - `initialView`: The initial grid view setting (grid, box or card).
            - `viewLayout_box`: Enable box view layout.
            - `viewLayout_card`: Enable card view layout.
            - `has_toolbar`
            - `has_toolBar` Duplicate of has_toolbar, maintained for compatibility.
            - `sidebar_width`: The width of the sidebar.
            - `auto_load`: Automatically load data on page initialization.
            - `has_sidebar` (bool): Page has a sidebar.
            - `has_details` (bool): Page has a details panel.
            - `has_subtabs` (bool): Page has subtabs.
            - `has_right_sidebar` (bool): Page has a right sidebar.
            - `has_movie` (bool): Page has a movie panel.
            - `has_text_search` (bool): Page has text search functionality.
            - `has_add_entity` (bool): Page allows adding new entities.
            - `has_edit_entity` (bool): Page allows editing entities.
            - `has_open_dir` (bool): Page has an open directory function.
            - `has_tabs` (bool): Page has tabs.
            - `hasDetailsForm` (bool): Page has a details form.
            - `has_retire` (bool): Page has a retire function.
            - `has_editMenu` (bool): Page has an edit menu.
            - `side_tabs`: List of side tabs.
            - `thumbnailRatio`: Aspect ratio for thumbnails.
        """
		### Refactoring the EntityPage constructor. Only here for now, since this is where I need it"""
		# Renaming some arguments that have silly old debug names
		if not app:
			if 'APPX' in deprecatedArgs:
				app = deprecatedArgs.pop('APPX')
			else:
				raise qshot.exc.ArgumentError('Missing app argument')
		if deprecatedArgs:
			qshot.RAISE_HELL('deprecated args passed to page')
		"""
		if not objectName:
			if 'objectName2018' in kwargs:
				objectName = kwargs.pop('objectName2018')
			else:
				raise qshot.exc.ArgumentError('Missing objectName argument')
		"""

		pageArguments = {
		    k: v for k, v in locals().copy().items() if k not in (
		        'self', 'parent', 'app', 'project', 'app_id', 'config_page', 'gridConfig',
		        'subTab', 'initialView', 'parentPage', 'objectName2018'
		    )
		}
		tm = time.time()
		self._log.debug('EntityPage init')
		self.DICT = self.__dict__

		# We register each page as widgets in the app, even though they're not
		# actually QWidgets. Doesn't matter (for now)
		self.app = qshot.core.connect_app2018(self, app, 'Page')  # type: QshotApp

		self.objectName2018 = qshot.qt.setStrictObjectName(self, objectName2018) # type: str

		# Store references to windows that are children of this page
		self._pageWindows = {}
		self.project = project  # type: ProjectEntity | None
		self.projectname = project['code'] if project else ''
		self._parentPage = parentPage # type: EntityPage | None

		# aggg - this may not have been set on app yet, at least not in QClock.
		# Make this a property method!
		self._mainWindow = app.window # type: QshotWindow


		# _internal['built'] will be set to True when page contents
		# are built, upon selecting the page
		self._internal = {
		    'built': False,
		    'is_loading': False,
		    'initialLoadDone': False
		}

		# ----------------------------------------------------------------------
		# this is passed to all children
		self.config_global = self._pageApp.global_config # type: qshot.gui.main_config.GuiConfig
		self._setPageConfig(gridConfig, config_page, initialView,
		                    subTab, pageArguments)
		self.loadManager  = self._loadManagerClass(self) # type: LoadManager

		# ----------------------------------------------------------------------

		self.widget = _stuff.EntityPage_mainWidget(
			parent, self, self.objectName2018 + '/MainWidget-38d'
		) # type: EntityPage_mainWidget
		self.widget.daddy = self
		self._loadFromSubtabsKaboohm = False

		self._internal['built'] = False
		_timing.timing('Built', 'Init page %s' % self.page_type, tm)

		if qshot.TYPE_CHECKING:
			self.projectname = ''
			self.widget = None # type: QtGui.QWidget # type: ignore
			self.sidebar_right = None
			self.page_type = ''
			self.project = None

	@property
	def _pageApp(self):
		# type: () -> qshot.application.QshotApp
		"""Alias to self.app. Makes locating usage easier"""
		return self.app

	@property
	def app18(self):
		# type: () -> qshot.application.QshotApp
		# too soon:
		qshot.RAISE_HELL('begone, stupid attribute name')
		return self.app

	def _setPageConfig(
		    self,
		    gridConfig,  # type: dict
		    config_page,  # type: page_config.PageConfig
		    initialView,  # type: str
		    subTab,
		    pageArguments  # type: dict
		):
		"""
        Inits `page_config.PageConfig` by combining global settings, overrides, and page-specific parameters.
        """
		# type: (...) -> None
		self.config_page = page_config.PageConfig(
		    owner = self,
		    config_page_passed = config_page,
		    subTab = subTab,
		    gridConfig = gridConfig,
		    config_global = self.config_global,
		    config_overrides = self._config_overrides,
		    pageArguments = pageArguments
		)

	def parent(self):
		# type: () -> QtGui.QWidget
		return self.widget.parent()

	def objectName(self):
		# type: () -> str
		try:
			return self.objectName2018
		except:
			return 'Page: %s' % self.page_type

	def buildPage(self, subtabNameHack=False):
		# type: (bool) -> None
		if getattr(self._mainWindow, 'BUILDING_WINDOW', False):
			# Catch errors while windows is opening, so that we actually
			# manage to create the windows
			try:
				self._doBuildPage(subtabNameHack)
			except Exception as err:
				qshot.report_exception()
				if qshot.DEV2022:
					import six
					six.reraise(*sys.exc_info())
		else:
			# The rest of the time, we'll just let it fail
			self._doBuildPage(subtabNameHack)

	def _doBuildPage(self, subtabNameHack=False):
		# type: (bool) -> None
		if qshot.debug.DEBUGGERI.split_entpage_gui:
			from qshot.gui.pages import entity_page_gui_split as entity_page_gui
		else:
			from qshot.gui.pages import entity_page_gui

		guiClass = (
			self._config_overrides.get(c.PAGE_CLASSES, {}).get('gui')
			or entity_page_gui.EntityPage_Gui
		)

		self.GUI = guiClass(
			self,
			app = self._pageApp,
			parentName2018 = self.objectName2018
		) # type: EntityPage_Gui
		self.gui = self.GUI # type: EntityPage_Gui
		self.GUI.buildGui()

		self.pageGrid = self.GUI.guiGrid # type: PageGrid

		self.toolBar = self.GUI.toolBar  # type: ToolBar
		self.sub_tabs = self.GUI.sub_tabs  # type: EntityTabWidget
		self.sidebar = self.GUI.sidebar  # type: SideBar

		# rename stuff to this
		self.rightPane = self.GUI.rightPane  # type: EntityTabWidget
		self.bottomPane = self.GUI.sub_tabs  # type: EntityTabWidget
		self.detailsTab = self.GUI.details

		self.PANELS = entity_page_gui.PanelManager(self, self.GUI)

		self._init_slots_after_build()
		self._internal['built'] = True
		self.restoreSettings()
		self._afterBuild()
		self.widget.signal_pageBuilt.emit(self)

	def _afterBuild(self): # type: () -> None
		pass

	def _onShow(self): # type: () -> None
		pass

	def _init_slots_after_build(self): # type: () -> None
		self._log.debug('')
		# connect to contextMenu signal on view

		if self.pageGrid:
			# A lot of filthy old mess here. Putting verified signal/slots first
			grid = self.pageGrid
			grid.finishedLoadingAllSignal.connect(self.finishedLoadingGrid)
			grid._dataSavedSignalFromPageGrid.connect(lambda *x: self.gridSaved(*x))
			grid.signal_doubleClick.connect(self.onDoubleClicked)

			# todo 2.0: move to subpage
			for view in grid.viewManager.views():
				view.showingContextMenu.connect(
					lambda *x: self._on_show_contextmenu(*x))

				if hasattr(view, 'showingTaskMenu'):
					# removed in 2.7
					view.showingTaskMenu.connect(
						lambda *x: self._on_show_taskmenu(*x)) # type: ignore

			grid.signal_dataLoaded.connect(
				lambda *x: self.widget.signal_data_loaded.emit(*x)
			)

			grid.signal_reload_no_limit_for_fucks_sake.connect(
				lambda *x: self.reloadGridFromPage('Controller.signal_reload_no_limit_for_fucks_sake'))

			def emitSelectionChangedSignal(signal, gridSelectionData):
				# type: (SignalInstance, dict) -> None
				gridSelectionData[qgconst.SL_PAGE] = self
				signal.emit(gridSelectionData)
				if qshot.DEBUGMODE:
					self._setPageContextTest(gridSelectionData['selectedRowsData'])

			# Emit gridSelectionChanged and afterGridSelectionChanged signals
			# These will be picked up by the MainWindow
			grid.signal_gridSelectionChanged.connect(
			    lambda x: emitSelectionChangedSignal(self.widget.signal_gridSelectionChanged, x)
			)
			grid.signal_afterGridSelectionChanged.connect(
			    lambda x: emitSelectionChangedSignal(self.widget.signal_afterGridSelectionChanged, x))

			# Connect signals to corresponding methods on this page
			grid.signal_afterGridSelectionChanged.connect(lambda x: self.afterGridSelectionChangedSlot(x))

			grid.signal_command_view.connect(
			    lambda *x: self._command_delegator(*x))

			self.pageGrid.signal_mouseReleased.connect(self._onGridMouseReleased)

		if self.sidebar:
			self.sidebar.sidebar_filters_changed.connect(
			    lambda: self._on_sidebar_filters_changed(
			        caller='Page._init_slots_after_build')
			)
			if hasattr(self.sidebar, 'signal_from_sidebar'):
				self.sidebar.signal_from_sidebar.connect(
					lambda *x: self._command_delegator(*x))

		self.pageGrid.viewManager.gridView.receivedDropShit.connect(self.receivedDrop)
		self.pageGrid.viewManager.boxView.receivedDropShit.connect(self.receivedDrop)

		if hasattr(self, '_mixin__init_slots_after_build'):
			# PlaybackMixin._mixin__init_slots_after_build()
			self._mixin__init_slots_after_build() # type: ignore

	def _grid____________________(self): pass

	def gridSaved(self, grid, args):
		# type: (PageGrid, dict) -> None
		pass

	reloadGridFromPage = lambda slf, *x, **xx: slf.reload(*x, **xx)
	def reload(
		    self,
		    caller = '',
		    clear = False,
		    filters = None,  # type: dict | None
		    force_load = None, # type: bool | None
		    include_ids = None, # type: list | None
		    select_rows = None, # type: list | None
		    busyCursor = True,
		    emit_selection_changed = False
		):
		# type: (...) -> None
		"""
		Unless filters passed, this will do a straight reload with the current filters
		in order to get filters over again, call self.sidebar.getSidebarFilters()
		"""
		args = qdebug.locals_to_dict(locals())

		if qshot._NAVIGATION_HELPER:
			# This will call the following:
			from . import entity_grid_load       # noqa
			self.loadManager.managerReload       # noqa
			LoadManager.managerReload            # noqa
			# which then calls...
			self.pageGrid.LOADER.reload17        # noqa
			entity_grid_load.GridLoader.reload17 # noqa

		self.loadManager.managerReload(**args)

		# Once load is done, finishedLoadingGrid will be called. This reselects
		# any still visible rows, which then causes grid.viewManager.currentView._emitSelectionChange
		# to be emitted. When that happens, self.loadSubtabs gets called, which
		# ensures all visible subpanels are reloaded as well.

	def finishedLoadingGrid(self): # type: () -> None
		# FIXME: Combine afterGridSelectionChangedSlot and finishedLoadingGrid

		if self.pageGrid.sourceData() != self.ENTITY_LIST2:
			qshot.RAISE_HELL('self.pageGrid.sourceData() != self.ENTITY_LIST2')

		""" waaaaat
		self.__grid_rows = self._gridRowObjects()
		self.__grid_sourcedata = self._gridSourceData()
		self._loadDetailsPanel()

		if self.toolBar:
			self.toolBar._refreshAfterGridLoaded(
				self._gridSourceData(), self._gridSelectedSourceData()
			)
		if qshot._CENTER_TABWIDGET:
			# Seems _CENTER_TABWIDGET is part of some refactor of the spaghetti
			# nightmare that is loading of Details panel, but I have no recollection
			# of what exactly it was meant for - and it completely broke Details loading,
			# so shame on it in all eternity
			pass

	def _loadDetailsPanel(self):
		function = None
		if self.GUI.mainTabs.get('entityForm'):
			function = self.GUI.mainTabs['entityForm']._loadSameAsMainPanel

		elif (
			self.GUI.hasMainTabs()
			and hasattr(self.PANELS.detailsTab, '_loadSameAsMainPanel')
		):
			function = self.PANELS.detailsTab._loadSameAsMainPanel

		if function:
			function(
				parentRows = self.ENTITY_LIST2,
				parentSelection = self.selectedEntities(),
				parentFilters = self.pageGrid.LOADER._currentFilters,
				caller = 'Page.finishedLoadingGrid'
			)
		"""

		slected = self.pageGrid.selectedData()

		if not qshot._CENTER_TABWIDGET or self.page_type=='Shot':
			# `qshot._CENTER_TABWIDGET` is the new way of things, but not woerking with Shot Details
			# Load the same content into details panels/forms as in the main tab.
			#
			# Seems _CENTER_TABWIDGET is part of some refactor of the spaghetti nightmare
			# that is loading of Details panel, but I have no recollection of what exactly
			# that means.
			# Anyway, seems this code isn't getting called, but leaving it here until I figure it out
			##qshot.RAISE_HELL('What now...')
			loadDetailsPanel = None
			if self.GUI.mainTabs.get('entityForm'):
				loadDetailsPanel = self.GUI.mainTabs['entityForm']._loadSameAsMainPanel

			elif (
				self.GUI.hasMainTabs()
				and hasattr(self.PANELS.detailsTab, '_loadSameAsMainPanel')
				):
				loadDetailsPanel = self.PANELS.detailsTab._loadSameAsMainPanel

			if loadDetailsPanel:
				loadDetailsPanel(parentRows = self.ENTITY_LIST2,
								 parentSelection = self.selectedEntities(),
								 parentFilters = self.pageGrid.LOADER._currentFilters,
								 caller = 'Page.finishedLoadingGrid')

		if self.toolBar:
			self.toolBar._refreshAfterGridLoaded(self.ENTITY_LIST2, slected)


	def subTabBuilt2018(
		    self,
		    tabLayout, # type: qshot.gui.pages.page_layout._MainSplitterRight
		    tabName, # type: str
		    tabLabel,  # type: str
		    lazyWidget, # type: qshot.gui.pages.tabs.tabwidget.LazyWidget
		    tabWidget # type: QWidget
		):
		# Call App. Qload uses this - not sure if we need it
		args = qdebug.locals_to_dict(locals())
		self._pageApp.execute_command('subTabs_lazyWidgetBuilt', args)
		args['parentPage'] = self
		self.widget.signal_subTabBuilt.emit(args)

		# Connect the formSaved signal from forms to grid's _onDataChanged(),
		# so that we can update data in grid when it is canged in form.
		# ToDo: Make things go the other way as well.
		if hasattr(tabWidget, 'widget') and hasattr(tabWidget.widget, 'formSaved'):
			tabWidget.widget.formSaved.connect(lambda x: self.pageGrid._onDataChanged(x))

	def getPageFilters(self, caller='?'):
		# type: (str) -> dict
		self._log.debug('')
		self._logload.nag('EntityPage.getPageFilters')
		caller += '/EntityPage.getPageFilters'
		if self.sidebar:
			return self.sidebar.getSidebarFilters(caller)
		elif hasattr(self.GUI.toolBar, 'get_filters'):
			return self.GUI.toolBar.get_filters(caller)

	def hasFilters(self):
		# type: () -> bool
		"""Returns True if either SideBar or ToolBar has filters"""
		self._logload.nag('EntityPage.hasFilters')
		filters = self.getPageFilters('Page.hasFilters')
		return filters != {}

	def clear(self, clearSubtabs=True):
		# type: (bool) -> None
		'''Tells the ViewManager to clear all views belonging to page'''
		self._log.nag('')

		if not self._internal['built']:
			return

		# Normally, GridLoader._currentFilters is used by GridLoader.load() to
		# figure out that filters haven't changed, in order to avoid reloading the
		# exact same data. Set to None to make sure we do load stuff if calling
		# it next time with the same filters as before.
		self.pageGrid.LOADER._setCurrentFilters(None, caller='EntityPage.clear')

		self.pageGrid._clearGrid()

		if hasattr(self, 'clearSubtabs'):
			self.clearSubtabs() # type: ignore
		if self.GUI.detailsTabActive() and self.GUI.detailsTab():
			self.GUI.detailsTab().clear()
			self.GUI.detailsTab().clearGrid()
	_clearPage = clear

	@property
	def ENTITY_LIST2(self):
		# type: () -> list[qgrid.RowDataX]
		qshot.qgrid.data.RowDataX
		data = self.pageGrid.DATA
		if data:
			return data.gridRows18
		else:
			return []

	def entities(self, secret=''):
		# type: () -> list[qgrid.RowDataX]
		if not secret:
			qshot._BREAKPOINT # print('unsolicited call to page.entities() - this is a stupid debug message')
		return self.ENTITY_LIST2

	def _pageGridData(self):
		# type: () -> list[qgrid.RowDataX]
		return self.ENTITY_LIST2

	def _pageEntities(self):
		# type: () -> list[dict]
		return [x._rowSourceData18 for x in self.ENTITY_LIST2]

	def selectedEntities(self):
		# type: () -> list[dict]
		if not self.ENTITY_LIST2:
			return []
		rows = self.pageGrid.view3().getSelected() # something selected signal
		return [row.sourcedata for row in rows]
	_pageSelectedEntities = lambda slf: slf.selectedEntities()

	def hideRows(self, ids=None, selected=False):
		# type: (list | None, bool) -> None
		selected_ids =  [x['id'] for x in self._pageSelectedEntities()]
		unselected_ids = [x['id'] for x in self.ENTITY_LIST2\
		                  if x['id'] not in selected_ids]

		if selected:
			self.setCustomSearch('id:%s' % ','.join(map2(str, unselected_ids)),
			                     'Selected Hidden')
		else:
			self.setCustomSearch('id:%s' % ','.join(map2(str,selected_ids)),
			                     'Show Selected Only')

	def setCustomSearch(self, text, label='Custom Search'):
		# type: (str, str) -> None
		"""
		Normally, this will activate the custom search functionality on the
		sidebar, but if text is ``selectSequences``, we select the specified sequences in
		the sidebar's seqlist instead."""
		self._logload.debug(text)
		searchWidget = self.sidebar.customSearch
		import qshot.gui.sidebar.sidebar as sb
		isinstance(searchWidget, sb.CustomSearchWidget)
		searchWidget.setActive(state=True, text=text, label=label)

	def setTextSearch(self, text):
		# type: (str) -> None
		self.sidebar.gui.clearGuiFilters(blockSignals=True)
		textSearchWidget = self.sidebar.SEARCH_FIELD_UGLY_HACK
		textSearchWidget.setDefaultText('')
		textSearchWidget.setText(text)
		textSearchWidget.updateClearButton(text)
		self.sidebar._emit_filters_changed()

	def setSelectedSequences(self, sequences, shot_ids=None, **swallow):
		# type: (list[dict], list[int] | None, **dict) -> None

		# Todo: Cleanup this mess - emitSelectionChanged isnt working properly
		# Todo: When page is selected, firstRow is selected by default and THEN this method is called
		self.sidebar.gui.clearGuiFilters()
		self.sidebar.accordions['seqlist'].setShowClearButton(True, repaint=True)

		seqlist = self.sidebar.boxes['seqlist'].content
		seqlist.selectSequences(sequences, forceReload=True)
		self.loadManager.gigaLoad(caller='setSelectedSequences')
		if shot_ids:
			self.pageGrid._slectRowsById(shot_ids, emitSelectionChanged=True,
			                             highlight=1000, highlightColor=(56,132,54))

		# emitSelectionChanged isnt working properly, so reload panels manually here
		self.loadManager.loadSubtabs(self.selectedEntities())

	def _setPageContextTest(self, entities):
		# type: (list) -> None
		# Testing this for now to figure out how to use it
		if qshot.DEBUGMODE:
			if entities and self.page_type not in (
			    'Skattefunn', 'Work', 'TaskGroupDefault', 'QoreEntry', 'TaskWork',
			    'DeadTask', 'ProjectService', c.QCLOCK_DATA, c.DEADLINE_PAGETYPE,
			    'SoftwareAssignment', 'TaskWorkPivot'
			    ):
				from qshot.core.context import Context
				self.context = Context(entities[0])
				if qshot.DEV2022 and not qshot._RUNNING_QCLOCK:
					self._pageApp.window.setWindowTitle(self.context.shortname())
			else:
				if qshot.DEV2022 and not qshot._RUNNING_QCLOCK:
					self._pageApp.window.setWindowTitle('')
				self.context = None

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __view_signals(self):pass

	def onDoubleClicked(self, view, index):
		# type: (qgrid.TreeView|qgrid.ListView, QtCore.QModelIndex) -> None

		#qshot.RAISE_HELL('This method doesnt belong here at all!')
		## happens when double clicking Sequence/Title
		#self._log.nag('%i/%i' % (index.row(),index.column()))
		if not index.isValid():
			# The index may be invalid if page has reloaded in the meantime
			return

		if index.internalPointer().isGroupingRow:
			# if isCollapsed blablabla - oh and move this to grid
			view.collapse(index)
			return

		if hasattr(self, '_mixin_onDoubleClick'):
			# _mixin_onDoubleClick() adds functionality when double clicking
			# certain cells. Pages that inherit gui.pages.playback.PlaybackMixin,
			# for example, use this to launch playback when double clicking thumbnails
			if self._mixin_onDoubleClick(view, index): # type: ignore
				return

	def _emptyFilters(self, filters):
		# type: (dict) -> bool
		"""ONLY USED ONCE"""
		for v in filters.values():
			if isinstance(v, dict) and 'conditions' in v:
				if v['conditions'] != []:
					result = False
			elif v not in ('',None,[]):
				result = False
		result = True
		if result != self.hasFilters():
			self._log.info("result != self.hasFilters()")
		return result

	def _on_sidebar_filters_changed(self, caller='', filters=None):
		# type: (str, dict | None) -> None
		self._logload.debug("%s page _on_sidebar_filters_changed() - caller: %s" \
		                    % (self.page_type, caller))
		caller += '/_on_sidebar_filters_changed'

		if self.config_page.is_subtab:
			qshot.RAISE_HELL("_on_sidebar_filters_changed isn't supposed to be called on subtabs, I think...")

		# Set isLoading to True, to avoid multiple loads. Use a timer to
		# reset this, in case something goes wrong.
		# TODO: This is used on task_sidebar AND shot_page, needs to be cleaned up a bit
		if self.page_type == 'Shot':
			if self._internal['is_loading']:
				self._log.warn('Page is already loading')
				return
			self._internal['is_loading'] = True
			def self_loading_false():
				self._internal['is_loading'] = False
			QtCore.QTimer.singleShot(1000, self_loading_false)

		if filters is None:
			filters = self.sidebar.getSidebarFilters('EntityPage._on_sidebar_filters_changed')
		if filters=={'conditions': {'conditions': [{'conditions': [], 'operator': 'all'}]},
		             'qshot_activities': True}:
			self._clearPage()
			return

		# Clear all panels before loading new stuff
		if self.GUI.mainTabs.get('entityForm'):
			self.GUI.mainTabs['entityForm'].clear()
		if getattr(self, 'sub_tabs', None):
			self.sub_tabs.clearTabs()
		if self.notePanel():
			self.loadManager.loadNotes('NO_NOTES_CLEAR_PANEL') # breakpoint 2018-03-09

		if ((not filters or not self._emptyFilters(filters))
		    and not self.config_page.get('show_all_when_no_filters')):
			self._logload.debug('clear page')
			self.clear()
		else:
			if hasattr(self, '__mainWindow'):
				self._mainWindow.setBusyCursor(3000)

			if hasattr(self.pageGrid.view3(), 'header'):
				self.pageGrid.view3().header().setDisabledStyleSHeet(True)

			QtGui.QApplication.processEvents()
			self.loadManager.gigaLoad(filters=filters,
			                          caller=caller)

			if hasattr(self, '__mainWindow'):
				self._mainWindow.setArrowCursor()

			if hasattr(self.pageGrid.view3(), 'header'):
				self.pageGrid.view3().header().setDisabledStyleSHeet(False)

		if self.page_type in ('Shot','Task'):
			self._internal['is_loading'] = False

	def _on_show_contextmenu(self, menu):
		# type: (QtGui.Qmenu) -> None
		self._log.nag('')

		if hasattr(menu, 'signal_set_task_value'):
			menu.signal_set_task_value.connect(
				lambda *x: self.set_task_value(*x)) # type: ignore
			menu.signal_set_task_multiple_values.connect(
				lambda x: self.set_task_multiple_values(**x)) # type: ignore

		if hasattr(menu, 'signal_reloadData'):
			menu.signal_reloadData.connect(
				lambda: self.reloadGridFromPage(clear=True))

			menu.signal_reloadData.connect(
				lambda: self.reloadGridFromPage(clear=True))

		if hasattr(menu, 'appCommand'):
			menu.appCommand.connect(
				lambda *x: self.appCommand(*x))

		if hasattr(menu, 'signal_thumbnail_command'):
			menu.signal_thumbnail_command.connect(self.thumbnailCommand)

		if hasattr(self, '_mixin__on_show_contextmenu'):
			self._mixin__on_show_contextmenu(menu) # type: ignore

	def _onSubTabSelectionChanged(self, subtab, subpage, view, entities):
		# type: (object, object, object, list) -> None FIX HINT
		self._loadFromSubtabsKaboohm = True
		if entities:
			self.loadManager.loadNotes(entities[0]) # breakpoint 2018-03-09
		else:
			self.loadManager.loadNotes(None) # breakpoint 2018-03-09

	def _onGridMouseReleased(self, view, indexes):
		if self._loadFromSubtabsKaboohm:
			self._loadFromSubtabsKaboohm = False
			view = self.pageGrid.viewManager.currentView
			rows = view.getSelected()
			if hasattr(self.pageGrid, 'signal_afterSelectionChanged_DATA'):
				self.pageGrid.signal_afterSelectionChanged_DATA.emit(view, rows)

	def afterGridSelectionChangedSlot(self, gridSelectionData):
		# type: (dict[str, EntityPage | list[dict]]) -> None
		# FIXME: Combine afterGridSelectionChangedSlot and finishedLoadingGrid

		# Auto switch project (just updating header.entityBar and projectMenu
		# when changing selection on supported pages)
		from qshot.gui import main_pages # avoid circular import

		if self.page_type in main_pages.PAGES['autoSwitchProject']:
			if qshot._NAVIGATION_HELPER:
				qshot.gui.main.PageLoader._setProject
				self.app.window.pageLoader._setProject
			self.widget.signal_command.emit(
				'setProjectFromSelection', {'selected': self.selectedEntities()[:1]}
			)

		if isinstance(gridSelectionData, list):
			# stupid bugfix for Shot Details page 3i93jd
			qshot.RAISE_HELL('Fix this bug, its from 2018!')
			gridSelectionData = gridSelectionData[0]

		self._log.debug('_after_grid_selection_changed_DATA start')
##		if isinstance(gridSelectionData, list):
##			gridSelectionData = gridSelectionData[0] # da fuck - bug on qshot.entities.shot.form.shotform.DetailsPanel.signal_detailsPageLoaded
		rows = gridSelectionData[qgconst.SL_ROWDATA]
		if _CRASHPRINT: self._log.debug('crashBoom 0398039')

		if self.GUI.sub_tabs or self.rightPane:
			if self.page_type == 'PublishFile':
				return
			if _CRASHPRINT: self._log.debug('crashBoom 322233 - start loadSubtabs')
			self.loadManager.loadSubtabs(rows)
			if _CRASHPRINT: self._log.debug('crashBoom 322234 - finished loadSubtabs')

		# Populate note and info panels in the right panel. This should be done somewhere else
		notePanel = self.notePanel()
		if _CRASHPRINT: self._log.debug('crashBoom 24322')
		infoPanel = self.infoPanel()
		if _CRASHPRINT: self._log.debug('crashBoom 424424')
		notesVisible = notePanel and notePanel.isVisible() and notePanel.width() > 30
		if _CRASHPRINT: self._log.debug('crashBoom 3223e4')
		infoVisible = infoPanel and infoPanel.isVisible() and infoPanel.width() > 30
		if _CRASHPRINT: self._log.debug('crashBoom 3232')
		firstrow = rows[0] if rows else {}
		if _CRASHPRINT: self._log.debug('crashBoom 34563265')

		if notesVisible or infoVisible:
			if _CRASHPRINT: self._log.debug('start loadNotes') # possible crashiness here
			self.loadManager.loadNotes(firstrow)
			if _CRASHPRINT: self._log.debug('end loadNotes') # possible crashiness here
		if infoVisible:
			if _CRASHPRINT: self._log.debug('start infoPanel load') # possible crashiness here
			infoPanel.load(firstrow, notePanel.NoteApp.context.notes)
			if _CRASHPRINT: self._log.debug('end infoPanel load') # possible crashiness here
		if _CRASHPRINT:
			self._log.debug('HEY! I didnt crash!')
		else:
			self._log.nag('_after_grid_selection_changed_DATA end')


	def receivedDrop(self, view, rowData, dropped):
		# type: (qgrid.TReeVIew|qgrid.ListView, list[dict], list[dict]) -> None  FIX HINT
		"""
		Signalled from view (receivedDropShit);  Page.addImage()
		Overidden by Gallery page to add images to gallery."""
		self._log.debug('')
		from .qgrid_dragdrop import pageHandleDrop
		pageHandleDrop(self, view, rowData, dropped)

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __pages(self): pass

	def _after_page_selected(self, **kwargs): # type: (**dict) -> None
		"""
		Called by PageManager.setPageXXX(). Page has already been switched to and built when this is called.

		If a page is supposed to load data after having been built, that is done from here.
		"""
		self._log.debug('')
		if not self.widget.children():
			tm = ttm()
			self.buildPage(subtabNameHack=False)

			_timing.timing(
				'Build', '%s %s' % (self.projectname, self.config_page['page_type']), tm
			)

		# ----------------------------------------------------------------------
		# Do initial load (if needed)
		initial_load_ok = True
		if kwargs.get('cancel_initial_load'):
			initial_load_ok = False
		if self._internal['initialLoadDone']:
			initial_load_ok = False

		# oh my god:
		window = self.widget.parent().parent().parent()

		if hasattr(window, 'BUILDING_WINDOW'):
			initial_load_ok = False # breakpoint 2018-10-15

		if initial_load_ok:
			self._logload.debug('Do initial load')
			self.widget.setCursor(Qt.BusyCursor)
			QtCore.QTimer.singleShot(5000, lambda: self.widget.setCursor(Qt.ArrowCursor))

			# Very cheap hack to have all ui elements in place immediately,
			# not after grid loading has finished
			tm = ttm()
			self.widget.hide()
			QtGui.QApplication.processEvents() # ok
			self.widget.show()
			QtGui.QApplication.processEvents() # ok

			self._initialLoad()

		# Emitting `page_selected` will make Qshot save preferences.
		self.widget.signal_command.emit('page_selected', {})

		# ----------------------------------------------------------------------

	@qshot.catch_errors
	def _initialLoad(self, force=False):
		"""Called by _after_page_selected() and by MainWindow._afterShow()"""
		# FixMe 2019-11-06: auto_load and show_all_when_no_filters arguments are confusing. Which does what?
		if self.config_page['auto_load']  == -1:
			self._logload.debug('EntityPage._initialLoad - already loaded; abort')
		else:
			self._logload.debug('EntityPage._initialLoad')
			if force or self.config_page.auto_load:
				if self.config_page.page_without_filters:
					# We don't have any pages without filters now, so maybe this should be
					# option to load everything when no filters selected. at least on
					# asset and seq pages
					filters = {'conditions': [['project_id', 'is', self.project['id']]],
							   'operator': 'all'}
				else:
					filters = None
				self.loadManager.gigaLoad(filters, caller='_initialLoad>')
				self.config_page['auto_load'] = -1
			elif hasattr(self, 'sidebar') and self.sidebar and self.sidebar.hasFilters():
				self.loadManager.gigaLoad(None, caller='_initialLoad() - hasFilters')
				self.config_page['auto_load'] = -1

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __commands(self):pass

	def _on_hotkey_pressed(self, hotkey):
		if self.notePanel() and hotkey in (
		    'Ctrl+S', 'Ctrl+R', 'Ctrl+N', 'Ctrl+D', 'Ctrl+K'
		    ):
			if hotkey=='Ctrl+N':
				self.gui._ensureNotepanelVisible()
			self.notePanel()._on_hotkey_pressed(hotkey)

		elif hotkey in ('Escape', 'Esc', 'esc'):
			customFilters = self.sidebar and hasattr(self.sidebar.gui, 'customSearch')
			if customFilters:
				self.sidebar.gui.customSearch.clearCustomSearch(blockSignals=False)
			elif hasattr(self, 'pageGrid'):
				self.pageGrid._qg_clearSelection(True)

		elif hotkey=='Backspace':
			self.hideRows(selected=True)

		elif hotkey=='Ctrl+Backspace':
			self.hideRows(selected=False)

		elif hotkey == 'Ctrl+E':
			self._command_delegator(qshot.C.EXPORT_CSV, {})

		elif hotkey == 'Ctrl+M':
			self._command_delegator(c.EXPORT_MOV, {'entities': self.selectedEntities()})

	def _command_delegator2(self, operation):
		# type: (str) -> None
		args = {'entities': self._pageSelectedEntities(),
				'page': self,
				'command2': True,
				'project': self.project}
		self.widget.signal_command.emit(operation, args)

	def runCommand(self, name, args=None):
		# type: (str, dict | None) -> None

		# New Command thing that includes entities and stuff with args and
		# auto discovers what action to run.
		# Don't think this is used much yet
		import qshot
		import qshot.actions

		args = args or {}
		args = {
		    'entities': self.entities(),
		    'selected': self._pageSelectedEntities(),
		    'page': self,
		    'app': self._pageApp,
		    'project': self.project
		}
		if name=='show_shot_editor':
			if qshot._NAVIGATION_HELPER:
				qshot.gui.main.CreateEntityDialogs.showCreateShot
			self.widget.signal_command.emit('showCreateShot', args)
		else:
			qshot.RAISE_HELL(name)
			func = getattr(qshot.actions, name)
			func(self.widget, **args)

	def _signal_from_subtab_2019(self, what, args):
		# type: (str, dict) -> None
		if what=='explorerOpen':
			from qshot.filesys.launch_files import launch_files
			launch_files(projectname = self.project['code'],
			             parent = self.widget, **args)
		else:
			raise NotImplementedError('signal_from_subtab_2019')

	def _command_delegator(self, what, args):
		# type: (str, dict) -> None
		import qshot

		self._log.debug(what)
		if 'tm' in args:
			self._log.info('_command_delegator {0:.3f} sec: {1}, {2}'
			               .format(time.time()-args['tm'], what, args))

		elif what=='reloadPage':
			self.reloadGridFromPage(**args)

		elif what == 'open_dir':
			self.cmd_open_dir(args)

		elif what == 'open_dir_signalBanana':
			self.cmd_open_dir(args)

		elif what == 'open_dir_2018':
			entities = args.pop('entities', self._pageSelectedEntities())
			if not entities:
				self._mainWindow.showWarning('Nothing selected.')
				return
			self._pageApp.open_dir(entities, **args)

		elif what=='pageOpenDir2021':
			# Time for another refactor!
			self._pageOpenDir2021(**args)

		elif what == 'reload_subtab':
			if hasattr(self, 'PARENT_DETAILS_PAGE'):
				# hack, if this is called from SHotForm grid
				self.PARENT_DETAILS_PAGE.DADDY.sub_tabs\
					.tabs[args['tab']].reloadGridFromPage('reload_subtab') # type: ignore
			else:
				self.GUI.sub_tabs.tabs[args['tab']].reloadGridFromPage('reload_subtab')

		elif what == 'play':
			self.play(**args) # type: ignore

		elif what=='copyUrl':
			import urllib
			rv, session = self.getRvSession()  # type: ignore
			url = 'rvlink://%s' % urllib.quote('-l -play ' +  session) # py 3!
			self._pageApp.report_message('copyUrl', extra_data={'url': url})
			clipboard = QtGui.QApplication.clipboard()
			clipboard.setText(url)

		elif what in (
		    'save_multiple',
		    'save_multiple_sep2014',
		    'save_multiple_jan2017',
		    'gridSave2018',
		    c.grSave_saveTask  # gridSaveTask2018
		    ):
			return entity_grid_save_refactor.PAGE_command_delegator(self, what, args)

		# Old SM
		##elif what == 'create_xsheet':
		##	import qshot.entities.shot.page.shot_actions as ac
		##	ac.create_xsheets(self, args)
		##elif what == 'take_created':
		##	import qshot.entities.shot.page.shot_actions as ac
		##	ac.on_take_created(self, args['take'])

		elif what in (c.THUMBNAIL_SCREENGRAB, c.GALLERY_SCREENGRAB, c.PASTE_IMAGE):
			self.addImage(what, **args)

		elif what == 'push_priority_to_tasks':
			from qshot.api import task as api_task
			api_task.push_priority_to_tasks(self._pageSelectedEntities())
			from .tabs.circlejerk import TABNAMES
			self.sub_tabs.tabs[TABNAMES.task].reloadShitHack()

		elif what == 'push_priority_to_shots':
			from qshot.api import shot as api_shot
			api_shot.push_priority_to_shots(self._pageSelectedEntities(), **args)
			for x in ('Shot','Task'):
				try:
					self.sub_tabs.tabs[x].reloadShitHack()
				except:
					pass # yes, really

		elif what == c.CUSTOM_COLUMN_ADD:
			import qshot.gui.create_entities as cr
			gui = cr.show_dialog(
				self.widget, self._pageApp, 'ColumnSchema',
				project = self.projectname,
				entityData = {'link_type': self.page_type}
			)

		elif what == c.CUSTOM_COLUMNS_EDIT:
			# Embedding page in dialog causes some issues with saving main window
			# geometry, so just show the ColumnSchema page for now
			##import qshot.entities.columnschema.page.columnschema_page as page
			##dlg = page.ColumnSchemaWindow(self.widget, s-
			#+++++++++++++++++++++++++++++++++++++++++++++++++++++++++elf.app18)
			##dlg.buildWindow(self.project, 'entity_type')
			##dlg.page.toolBar.projectButton.setProject(self.project)
			##label = QtGui.QLabel('Changes made here sometimes only take effect after restarting Qshot')
			##label.setStyleSheet('color:lightgrey;font-size:11px')
			##dlg.page.gui.page_layout.grid_mainLayout.insertWidget(1, label)
			##dlg.show()
			##self._pageWindows[c.EDIT_CUSTOM_COLUMNS] = dlg
			page = self._mainWindow.setPage('ColumnSchema')
			page.toolBar.projectButton.setProject(self.project)

		elif what == c.EXPORT_CSV:
			self.pageGrid.exportGridData(visibleOnly = True,
			                             selectedOnly = args.get('useSelectedRows'),
			                             setClipboard = True)

		elif what == c.EXPORT_MOV:
			import qshot.apps.export_versions_to_mov.gui as gui
			import qshot.apps.export_versions_to_mov.page_actions as page_actions

			dlg = gui.SubmitDialog(self.widget, self)
			dlg.submitSessionDialogAccepted.connect(
			    lambda x: page_actions.exportMovie(self, **x)
			)
			dlg.showRvioCommand.connect(
			    lambda x: page_actions.showRvioCommand(self, **x)
			)
			dlg.show()

		elif what == c.EXPORT_EDITORIAL_MOV:
			import qshot.apps.export_versions_to_mov.submit_version as sub

			if self.page_type=='Version':
				versions = [x['id'] for x in self.selectedEntities()]
			else:
				versions = []
				for shot in self.selectedEntities():
					if shot['version_latest'] != 'deferred_load':
						versions.append(shot['version_latest']['id'])

			name = 'QShot Editorial Movs (%s)' % dt.datetime.now().strftime('%b %d, %H:%M')
			result = sub.run(None, versions=versions, batch_name=name, force=True)

			if result:
				import qshot.qt.widgets.dialogs as dlgs
				joblines = []
				for job in result:
					joblines.append('<br><font color=lightgrey>{_id}:</font> '
					                '<br><font color=lightblue>{Props[Name]}</font>'
					                .format(**job))
				message = ('Submitted {count} Deadline jobs to batch'
				           ' <font color=yellow>{batchname}</font>'
				           '<br>{jobs}').format(count=len(result),
				                                batchname=job['Props']['Batch'],
				                                jobs='<br>'.join(joblines))
				dlg = dlgs.TextDialog2(self.widget,
				                       title='How very efficient Qshot can be',
						               text=message,
				                       icon=qicons.apps.deadline.QIcon,
						               html=True, width=666, height=230)
				dlg.exec_()

		elif what=='showAddEntitiesWindow':
			self.__dict__.setdefault('entityPageDialogs', {})
			key = (args['entity_type'].lower(), self.project['code'])

			if key not in self.entityPageDialogs:# type: ignore #  or qshot.DEBUGMODE:
				tm = time.time()
				self._log.debug('Showing %s window' % args['entity_type'])
				import qshot.application
				func = getattr(qshot.application.EntityWindow, args['entity_type'].lower())
				if qshot._NAVIGATION_HELPER:
					qshot.application.EntityWindow.shot
					qshot.application.EntityWindow.launch

				dlg = func(
					parent=self.widget,
					projectname=self.project['code'],
					has_sidebar=True,
					auto_load=True,
					hideOnClose=True,
					width=900,
				    height=1000,
				    dark=False,
					exec_=False,
					parentApp=self._pageApp
				)
				self._log.debug('Window built in %.2f sec' % (time.time()-tm))
				tm = time.time()
				if args.get('guiMessage'):
					label = QtGui.QLabel(args['guiMessage'])
					label.setStyleSheet('color:yellow;font-size:12px')
					dlg.page.gui.page_layout.grid_mainLayout.insertWidget(0, label)

				#dlg.setModal(True)
				#dlg.setWindowTitle('Add %ss' % args['entity_type'].lower())
				self.entityPageDialogs[key] = dlg
				self._log.debug('Window shown in %.3f sec' % (time.time()-tm))
			self.entityPageDialogs[key].show()

		elif what == 'showBurndown':
			if sys.version_info.major==3:
				from qshot.apps.burndown.plotly_chart import dialog
				dialog(self.widget, self.project['code'])
			else:
				self.showAppMessage('warn', 'Py2old', 'Python 3 only!')

		elif hasattr(self, what):
			# A method with matching name exist on this window class
			method = getattr(self, what)
			method(**args)

		else:
			self._mainWindow._command_delegator(what, args)

	#--------------------------------------------------------------------------
	def __commands(self): pass

	def appCommand(self, what, args):
		# type: (str, dict) -> None
		args['page'] = self
		self._pageApp.app_command(what, args)

	def showAppMessage(self, what, title, message):
		# type: (str, str, str) -> None
		"""what = info, warning, critical - or popup"""
		if what=='popup':
			self._mainWindow.showPopup(message)
		else:
			self._pageApp.app_command(
				c.signal_showAppMessage,
				{'level': what, 'title': title, 'message': message},
			)

	def addImage(self, operation, paths=None): # perhaps move to app
		# type: (str, list | list[str] | None) -> None
		"""
		Handles various ways of adding images - by displaying a screengrab
		dialog or when pasting an image. Both will save the image as a thumbnail
		to selected entity.
		"""
		self._log.info(u"EntityPage.addImage(what='%s', paths=%s)" % (operation, operation))
		if self.config_page.is_subtab:
			selected = self.HACKSHIT_EntityTabWidget_Page.pageGrid.view3().getSelected() or [None] # type: ignore
		else:
			selected = self.pageGrid.view3().getSelected() or [None]

		if operation in (c.THUMBNAIL_SCREENGRAB, c.GALLERY_SCREENGRAB):
			import qshot.qt.tank.screen_grab as tankthumb
			if str(self.config_page.gridConfig.get('thumbnailRatio',0)).startswith('1.7'):
				ratio = '16:9'
			else:
				ratio = '1:1'

			dlg = tankthumb.ScreenGrabDialog(self.widget, aspectRatio=ratio)
			def callback(sel, images):
				self.receivedDrop(None, sel, images[-1])
			dlg.grabbedImages.connect(
			    lambda images, sel=selected[0]['sourcedata']: callback(sel, images))
			dlg.capture()
			dlg.exec_()

		elif operation in ('addImage-dragDrophack',):# DEPRECATE!
			self.receivedDrop(None, selected[0], paths)

		elif operation==c.PASTE_IMAGE:
			paths = []
			clipboard = QtGui.QApplication.clipboard()
			mimedata = clipboard.mimeData()
			if mimedata.hasImage():
				from qshot import Path
				paths = Path(
					Path().tempdir(), 'qshot_pasted_images/img.png'
					).append_date(now=True) # type: Path

				paths.parent.mkdir()
				clipboard = QtGui.QApplication.clipboard()
				image = clipboard.image()
				image.save(paths)
			elif mimedata.hasUrls():
				paths = [url.toLocalFile() for url in mimedata.urls()]
			else:
				self._mainWindow.showWarning('No image found in memory')
				return

			# Add the image to Qshot. This just uses the same code as the drag'n drop
			# functionality. A bit ugly, but gets the job done
			self.receivedDrop(None, selected[0].sourcedata, paths)

	def thumbnailCommand(self, operation, **kwargs):
		# type: (str, **dict) -> None
		if operation=='add':
			entity = kwargs['entity']
			paths = kwargs['paths']

			if isinstance(paths, (list, tuple)):
				qshot.RAISE_HELL('SHoulda been str')
				paths = paths[0]
			qshot._DND
			if self.page_type in ('Asset', 'User'):
				w,h, fit = 320, 320, 'square' # Get this from config, AND set it in qshot.thumbnail
			else:
				w,h, fit = 320, 180, '16:9'

			self._log.debug('Create thumbnail')
			import qshot.thumbnail as thm

			thumbnail_data = thm.create_from_drop(
				projectname = self.projectname,
				entity_type = self.page_type,
				entity_id = entity['id'],
				source = paths,
				fit = fit,
				error_callback = lambda *x: self._mainWindow.showError(*x),
				target_width = w,
				target_height = h
			)
			self.pageGrid.gridUpdater.updateThumbnail(entity['id'],  thumbnail_data)
		else:
			self._log.info('Thumbnail command: %s' % operation)
			entities = self._pageSelectedEntities()
			try:
				for ent in entities:
					callback = (self.pageGrid.gridUpdater.updateThumbnail
								if operation=='crop' else None)
					result = self._pageApp.thumbnail_command(operation, [ent], callback)
					self.pageGrid.gridUpdater.updateThumbnail(
						ent['id'], result[0] if result else None
					)
			except Exception as err:
				self._mainWindow.showError(err)
				self._pageApp.raise_exception(err)

	_pageOpenDir2021 = lambda slf, *x, **xx: slf.openDir(refactor2021=True, *x, **xx)
	def openDir(self, entities=None, selectedTaskStep='', movie=False, **kwargs):
		# type: (list[dict] | None, str, bool, **dict) -> None

		# FixMe: Is this used at all?
		qshot.RAISE_HELL('Well, HELLO theeere')
		c.actions.openDir
		import qshot.filesys.open_dir_2021 as ac

		entities = entities or self.selectedEntities()
		not_found = ac.open_dir_2021(
			entities = entities,
			selected_task_step = selectedTaskStep,
			movie = movie
		)
		if not_found:
			self.showAppMessage(
				'warn',
				"Dude, where's my file?",
				'Cannot find %s' % ', '.join(not_found),
			) # fixme: Use text dialog with copyable text


	def cmd_open_dir(self, paths='', use_view_under_mouse=False):
		# type: (str, bool) -> None

		# Used by version toolbar Open Folder button at least!
		#### qshot.RAISE_HELL('please go away 2014')
		self._log.debug(u"EntityPage.cmd_open_dir(paths=%s)" % paths)
		if self.page_type=='Asset':
			self._command_delegator('open_dir_2018', {})
			return
		if paths:
			raise qshot.exc.ArgumentError('Okay, paths ARE being passed to cmd_open_dir')

		if use_view_under_mouse:
			rows = self.pageGrid.viewUnderMouse().getSelected()
			raise Exception('not Implemented')
		else:
			rows = self.pageGrid.viewManager.currentView.getSelected()

		if not rows:
			self.showAppMessage('warn', '', 'Nothing selected.')
			return

		if len(rows) > 10 and not self._pageApp.gui.show_question(
			'Are you sure you want to open %i folders?' % len(rows),
			'Lots of folders'):
			return

		entities = [x.sourcedata for x in rows]
		not_found = self._pageApp.open_dir(entities, secret='ieujw9eu')
		if not_found:
			self.showAppMessage(
				'warn',
				"Dude, where's my file?",
				'Cannot find %s' % ', '.join(not_found),
			) # fixme: Use text dialog with copyable text

	def cmd_create(self): # type: () -> None

		if self.page_type in ('User', 'Asset'):
			if qshot._NAVIGATION_HELPER:
				qshot.gui.main.CreateEntityDialogs.showCreateAsset

			self.widget.signal_command.emit('showCreate'+self.page_type, {})
		else:
			# Add Sequence page in toolbar
			if self.page_type!='Sequence':
				qshot.RAISE_HELL('foo')

			def callback(records):
				self._log.debug('After save callback')
				self._mainWindow.create.entitiesCreated(records)

			import qshot.gui.create_entities as cr
			gui = cr.show_dialog(
				self.widget, self._pageApp, self.page_type,
				project=self.projectname
			)
			gui.after_save.connect(callback)
			self._pageWindows.setdefault('createEntity',[])
			self._pageWindows['createEntity'].append(gui)

	def notePanel(self, lazy=False):
		# type(bool) -> qshot.gui.pages.tabs.tabpanels.NoteTab
		if lazy:
			warnings.warn('notePanel lazy not implemented')
		if getattr(self, 'rightPane', None):
			panel = self.rightPane.tabs.get('NotePanelXYZ')
			if panel:
				if 'LazyWidget' not in str(panel):
					return panel.content
				elif lazy:
					return panel

	def infoPanel(self, lazy=False):
		# type: (bool) -> QWidget
		if lazy:
			warnings.warn('infoPanel lazy not implemented')
		if self.rightPane:
			return self.rightPane.tabs.get('Movie')

	def noteApp(self):
		# type: () -> NoteGuiApp | None
		panel = self.notePanel()
		app = None
		if 'LazyWidget' not in str(panel):
			app = getattr(panel, 'NoteApp', None)
		return app

	def _debug_info(self, detailed=True):
		# type: (bool) -> dict
		errlog = {
		    '# page': {
				'pageType': self.page_type,
				'projectname': self.projectname,
				'isSubTab/isFormTab': (self.GUI.isSubTab(), self.GUI.isFormTab())
			}
		}
		if detailed:
			errlog.update({
				'# page current_filters': self.pageGrid.LOADER._currentFilters,
				'# page entities': [
					(int(x['id']), x['code']) for x in self.pageGrid.ENTITY_LIST2
				][:30],
				'# page selected': [
					(int(x['id']), x['code']) for x in self._pageSelectedEntities()
				][:30],
				}
			)
		return errlog

	def _debug_pageinfo(self, detailed=True):
		# type: (bool) -> dict
		return self._debug_info(detailed)

	def saveSettings(self): # type: () -> None
		if hasattr(self, 'PANELS') and self.PANELS.centerTabWidget:
			mainTabIndex = self.PANELS.centerTabWidget.currentIndex()

			QtCore.QSettings(*self._pageApp._app_id_2018).setValue(
				self.objectName() + '-mainTabIndex', mainTabIndex
			)

	def restoreSettings(self): # type: () -> None
		if hasattr(self._pageApp, '_app_id_2018'):
			qsettings = QtCore.QSettings(*self._pageApp._app_id_2018)
			if self.PANELS.centerTabWidget:
				# Guess this belongs on centerTabWidget, but we're implementing this on Page first
				mainTabIndex = qsettings.value(self.objectName() + '-mainTabIndex')
				if mainTabIndex is not None:
					self.PANELS.centerTabWidget.setCurrentIndex(mainTabIndex)

	def _qtTest_createButton(self): # type: () -> None
		import qshot.gui.tests
		QTest = _import_qtest()
		if getattr(self, 'toolBar', None):
			button = (
			    getattr(self.toolBar, 'createButton', None)
			    or getattr(self.toolBar, 'button_create', None)
			)
			if button:
				QTest.mouseClick(button, Qt.LeftButton)
				QtGui.QApplication.processEvents() # ok
				time.sleep(qshot.gui.tests.DIALOG_SLEEP)
				dlg = self._mainWindow.create.dialogs.get(self.page_type.lower())
				if dlg:
					dlg.close()
