# pyright: reportGeneralTypeIssues=1

from __future__ import print_function, absolute_import
from qshot.qsix import map2

__all__ = ['EntityPage', 'EntityPage', 'LoadManager', 'EntityPage_mainWidget']

import sys, os, time
import datetime as dt
import warnings
import types # type: ignore
from typing import TYPE_CHECKING
ttm = time.time

import sys, time
import warnings
ttm = time.time

if TYPE_CHECKING:
	import qshot.qt
	import qshot.gui.main_config
	import qshot.gui.pages.page_config
	import qshot.gui.pages.entity_page_gui


from qshot.qgrid import constants as qgconst
import qshot.qgrid.controller as qgrid_controller

import qshot
from qshot import Path, constants as c, icons2 as qicons
from qshot.qt import QtCore, QtGui
import qshot.application
Qt, pyqtSignal = QtCore.Qt, QtCore.pyqtSignal
from qshot.lib.dicts import sdict
import qshot.gui.menus

from . import _stuff
from . import page_config
from . import entity_grid
from . import entity_grid_save_refactor

from qshot import loggers
import qshot._timing as _timing

# todo:
# REMOVE signal_set_task_value, set_task_multiple_values, etc
# RENAME _pageSelectedEntities
# MOVE selectRows
class LoadManager(object):
	_log    = loggers.getLogger(__name__+'.LoadManager')
	_logload = loggers.getLogger(loggers.EXTRA_LOGGERS_NAMES['load']+'.LoadManager')
	LOADS = {}

	def __init__(self, page):
		self.page = page
		self.PAGEDADDY = page

		self.pageConfig = self.page.config_page     # type: qshot.gui.pages.page_config.PageConfig | None
		self.globalConfig = self.page.config_global # type: qshot.gui.main_config.GuiConfig
		if hasattr(self, 'load'):
			qshot.RAISE_HELL('class has load method')

	def gigaLoad(self, filters=None, clear=True, force=False, inject=None,
	             caller='', injectRows2018=False, **swallow):
		self._logload.debug("gigaLoad %s - caller: %s" % (filters, caller))
		caller += 'gigaLoad > '
		if swallow:
			qshot.RAISE_HELL('swallow')
		h = self.page.pageGrid.VIEW.header()
		h.setStyleSheet('color:grey')

		if self.pageConfig.page_type=='Note':
			# hackbang, should happen in derrived class
			if not filters:
				self._logload.warn('LoadManager not getting Note filters')
				filters = self.page.sidebar.getSidebarFilters('load')

			import qshot.entities.note.page.note_page_scratch as note_page_scratch
			result = note_page_scratch.find_notes(filters)
			self.page.pageGrid.LOADER.fillGrid(result, caller='note_page_scratch.load')
		else:
			if hasattr(self.page, 'step'):
				self.page.pageGrid.STEPSTEPSTEP = getattr(self.page, 'step') # type: str

			if not filters:
				filters = self.page.getPageFilters('load')

			self.page.pageGrid.LOADER.load17(filters,
		                                     clear = clear,
		                                     force = force,
		                                     inject = inject,
		                                     injectRows2018 = injectRows2018,
			                                 )

		self.page.widget.setCursor(Qt.ArrowCursor)
		h.setStyleSheet('')
		if not self.pageConfig.is_subtab and hasattr(self.page.app18.window, 'statusbar_contents'):
			self.page.app18.window.statusbar_contents.setStatusbarInfo(self.page, None)
		self._logload.debug(self.__class__.__name__+".load() done")

	def managerReload(self, caller='',
	                  clear = False,
	                  filters = None,
	                  force_load = None, # decrepating
	                  include_ids = None,
	                  select_rows = None,
	                  busyCursor = True,
	                  emit_selection_changed = False):
		args = locals().copy(); del args['self']

		self.page.widget.setCursor(Qt.BusyCursor)
		#isinstance(self.page.pageGrid.LOADER, entity_gridX_load.GridLoader)
		self.page.pageGrid.LOADER.reload17(**args)
		self.page.widget.setCursor(Qt.ArrowCursor)

	def delayedLoadPanels(self, rows): # 3i93jd QuickScrub
		"""Used only by Shot Details page"""
		if isinstance(rows[0], list):
			rows = rows[0]
		self.page.afterGridSelectionChangedSlot(rows)

	def loadSubtabs(self, rows):
		if not rows:
			self.clearSubtabs()
		else:
			for pane in (self.page.sub_tabs, self.page.rightPane):
				if pane:
					pane.loadVisibleTabs(rows)

	def clearSubtabs(self):
		self._log.nag('')
		for pane in (self.page.sub_tabs, self.page.rightPane):
			if pane:
				pane.clearTabs()

	def loadNotes(self, sourcedata):
		# BUG 2022: Seems note panel may be loaded by both
		#           NoteTab.loadPanel() and by LoadManager.loadNotes()

		# TODO: Better testing of whether it's visible (not working w subtabs)
		noteApp = self.page.noteApp()
		if noteApp:
			self._log.debug('call load on NotePanel')
			if sourcedata:
				noteApp.set_context(sourcedata)
			else:
				self._log.debug('Clear NoteApp context')
				self.page.noteApp().clear_context()

	def loadWhatever(self, sourcedata):
		"""
		Generic loader method that can be used to load custom subtabs, without
		having to add overridden Page.afterGridSelectionChangedSlot() methods.
		"""
		pass

	def loadMoviePanel(self, sourcedata):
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
	_logbuild = loggers.getLogger(loggers.EXTRA_LOGGERS_NAMES['build']+'.EntityPage')
	_logload = loggers.getLogger(loggers.EXTRA_LOGGERS_NAMES['load']+'.EntityPage')
	_log = loggers.getLogger(__name__+'.EntityPage')

	_loadManagerClass = LoadManager
	_PAGES_BY_NAMES = {}
	_config_overrides  = {
	    c.PAGE_CLASSES: {c.QGRID_DEFAULT_MENU: qshot.gui.menus.ViewContextMenu},
	}

	def __init__(self,
	             parent,                     #
	             APPX,                       #
	             project,                    #
	             app_id = None,              #
	             config_page = None,         #
	             gridConfig = None,          #
	             subTab = None,              #
	             initialView = None,         #
	             parentPage = None,          #
	             objectName2018 = '',        #

	             # Additional arguments that may also be passed through config_page
	             # The argument passed here takes precedence over values set in comfig_page
	             viewLayout_box = True,
	             viewLayout_card = True,
	             has_toolbar = True,
	             has_toolBar = True,

	             # Various settings whose defaults will be set based on entity type
	             # (for example, the Shot page has notes, while other pages may not)

	             sidebar_width = None,       # type: int  | None
	             auto_load = None,           # type: bool | None
	             has_sidebar = None,         # type: bool | None
	             has_details = None,         # type: bool | None
	             has_subtabs = None,         # type: bool | None
	             has_right_sidebar = None,   # type: bool | None
	             has_movie = None,           # type: bool | None
	             has_text_search = None,     # type: bool | None
	             has_add_entity = None,      # type: bool | None
	             has_edit_entity = None,     # type: bool | None
	             has_open_dir =   None,      # type: bool | None
	             has_tabs = None,            # type: bool | None
	             hasDetailsForm = None,      # type: bool | None
	             has_retire = None,          # type: bool | None
	             has_editMenu = None,        # type: bool | None
	             side_tabs = None,           # type: list | None

	             # pageGrid ARGUMENTS.
	             # Normally, these are passed through gridConfig, but they *can* be passed here as well,
	             # in which case, this takes precedence
	             thumbnailRatio = None,      # type: float | None
	             ):
		"""Refactoring the EntityPage constructor. Only here for now, since this is where I need it"""
		pageArguments = \
		    dict((k,v) for k,v in locals().copy().items()
		         if k not in ('self','parent','APPX','project','app_id','config_page',
		                      'gridConfig','subTab',   'initialView','parentPage','objectName2018'))
		tm = time.time()
		self._log.debug('EntityPage init')
		self.DICT = self.__dict__

		for x in ('load','megaLoadFromPage','CONTROLLER','GRID','grid'):
			if 'qube_frames_panel' not in str(self) and 'candidate_page' not in str(self):
				if hasattr(self, x):
					qshot.RAISE_HELL('class has deprecated method: %s' % x)

		# We register each page as widgets in the app, even though they're not
		# actually QWidgets. Doesn't matter (for now)
		self.app18 = qshot.core.connect_app2018(self, APPX, 'Page')
		isinstance(self.app18, qshot.application.QshotApp)

		self.objectName2018 = qshot.qt.setStrictObjectName(self, objectName2018)

		# Store references to windows that are children of this page
		self._pageWindows = {}
		self.project = project
		self.projectname = project['code'] if project else ''
		self._parentPage = parentPage


		# _internal['built'] will be set to True when page contents
		# are built, upon selecting the page
		self._internal = {'built': False,
				          'is_loading': False,
				          'initialLoadDone': False}

		# ----------------------------------------------------------------------
		# this is passed to all children
		self.config_global = self.app18.global_config # type: qshot.gui.main_config.GuiConfig
		self._setPageConfig(gridConfig, config_page, initialView,
		                    subTab, pageArguments)
		self.loadManager  = self._loadManagerClass(self) # type: LoadManager

		# ----------------------------------------------------------------------

		self.widget = _stuff.EntityPage_mainWidget(parent, self,
		                                           self.objectName2018+'/MainWidget-38d')
		self.widget.daddy = self
		self._loadFromSubtabsKaboohm = False

		self._internal['built'] = False
		loggers.timing('Built', 'Init page %s' % self.page_type, tm)


		if TYPE_CHECKING:
			self.projectname = ''
			self.config_page = None   # type: qshot.gui.pages.page_config.PageConfig | None
			self.widget = None        # type: QtGui.QWidget | None
			self.sidebar_right = None
			self.page_type = ''
			#self.PARENT_DETAILS_PAGE = None
			self.project = None

	def _setPageConfig(self, gridConfig, config_page, initialView, subTab, pageArguments):
		self.config_page = page_config.PageConfig(owner = self,
		                                          config_page_passed = config_page,
		                                          subTab = subTab,
		                                          gridConfig = gridConfig,
		                                          config_global = self.config_global,
		                                          config_overrides = self._config_overrides,
		                                          pageArguments = pageArguments)

	def parent(self):
		return self.widget.parent()

	def objectName(self):
		return self.objectName2018

	def buildPage(self, subtabNameHack=False):
		if 1:
			from . import entity_page_gui
			guiClass = (self._config_overrides.get(c.PAGE_CLASSES,{}).get('gui')\
				        or entity_page_gui.EntityPage_Gui)

			self.GUI = guiClass(self, APPX=self.app18,
				                parentName2018=self.objectName2018)
			self.gui = self.GUI
			isinstance(self.gui, entity_page_gui.EntityPage_Gui)
			self.GUI.buildGui()

			self.pageGrid = self.GUI.guiGrid
			assert isinstance(self.pageGrid, entity_grid.PageGrid)

			self.toolBar = self.GUI.toolBar
			self.sub_tabs = self.GUI.sub_tabs
			self.sidebar = self.GUI.sidebar
			#self.details = self.GUI.details # BROKEN!

			# rename stuff to this
			self.rightPane = self.GUI.rightPane
			self.bottomPane = self.GUI.sub_tabs # oh, what a mess
			self.detailsTab = self.GUI.details

			self.PANELS = entity_page_gui.PanelManager(self)

			self._init_slots_after_build()
			self._internal['built'] = True
			self.restoreSettings()
			self._afterBuild()
##		except:
##			qshot.report_exception()
##			if qshot.DEV2022:
##				import six
##				six.reraise(*sys.exc_info())

	def _afterBuild(self):
		# this belongs on gui class, but keep one here to make subclassing easier
		pass

	def _onShow(self):
		pass

	def _init_slots_after_build(self):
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
				lambda *x: self.widget.signal_data_loaded.emit(*x))

			grid.signal_reload_no_limit_for_fucks_sake.connect(
				lambda *x: self.reloadGridFromPage('Controller.signal_reload_no_limit_for_fucks_sake'))

			def emitSelectionChangedSignal(signal, gridSelectionData):
				gridSelectionData[qgconst.SL_PAGE] = self
				signal.emit(gridSelectionData)
				if qshot.DEBUGMODE:
					self._setPageContextTest(gridSelectionData['selectedRowsData'])

			# Emit gridSelectionChanged and afterGridSelectionChanged signals
			# These will be picked up by the MainWindow
			grid.signal_gridSelectionChanged.connect(
			    lambda x: emitSelectionChangedSignal(self.widget.signal_gridSelectionChanged, x))
			grid.signal_afterGridSelectionChanged.connect(
			    lambda x: emitSelectionChangedSignal(self.widget.signal_afterGridSelectionChanged, x))

			# Connect signals to corresponding methods on this page
			grid.signal_afterGridSelectionChanged.connect(lambda x: self.afterGridSelectionChangedSlot(x))

			grid.signal_command_view.connect(
			    lambda *x: self._command_delegator(*x))

			self.pageGrid.signal_mouseReleased.connect(self._onGridMouseReleased)

		if self.sidebar:
			self.sidebar.sidebar_filters_changed.connect(
			    lambda: self._on_sidebar_filters_changed())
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
		pass

	def reloadGridFromPage(self, caller='',
	                       clear = False,
	                       filters = None,
	                       force_load = None, # decrepating
	                       include_ids = None,
	                       select_rows = None,
	                       busyCursor = True,
	                       emit_selection_changed = False):
		"""
		Unless filters passed, this will do a straight reload with the current filters
		in order to get filters over again, call self.sidebar.getSidebarFilters()
		"""
		args = locals().copy(); del args['self']

		# This will call the following:
		from . import entity_grid_load
		__helper = [
		    self.loadManager.managerReload,
		    LoadManager.managerReload,
		    # LoadManager.managerReload calls:
		    self.pageGrid.LOADER.reload17,
		    entity_grid_load.GridLoader.reload17
		]
		self.loadManager.managerReload(**args)

		# Once load is done, finishedLoadingGrid will be called. This reselects
		# any still visible rows, which then causes grid.viewManager.currentView._emitSelectionChange
		# to be emitted. When that happens, self.loadSubtabs gets called, which
		# ensures all visible subpanels are reloaded as well

	def finishedLoadingGrid(self):
		# FIXME: Combine afterGridSelectionChangedSlot and finishedLoadingGrid

		if self.pageGrid.sourceData() != self.ENTITY_LIST2:
			qshot.RAISE_HELL('self.pageGrid.sourceData() != self.ENTITY_LIST2')
		slected = self.pageGrid.selectedData()

		loadChildGrid = None # @2022_shotdetails_assetsave_fail
		if self.GUI.mainTabs.get('entityForm'):
			loadChildGrid = self.GUI.mainTabs['entityForm']._shotFormLoadSameAsMainGrid
			#	    currentRows = self.ENTITY_LIST2,
			#	    currentSelection = self.selectedEntities(),
			#	    daddyGrid_currentFilters = self.pageGrid.LOADER._currentFilters,
			#	    caller = 'Page.finishedLoadingGrid')

		if self.GUI.hasMainTabs() and hasattr(self.GUI.tab_details, '_shotFormLoadSameAsMainGrid'):
			loadChildGrid = self.GUI.tab_details._shotFormLoadSameAsMainGrid
			#        currentRows = self.ENTITY_LIST2,
			#        currentSelection = self.selectedEntities(),
			#        daddyGrid_currentFilters = self.pageGrid.LOADER._currentFilters)
		if loadChildGrid:
			loadChildGrid(parentRows = self.ENTITY_LIST2,
			              parentSelection = self.selectedEntities(),
			              parentFilters = self.pageGrid.LOADER._currentFilters,
			              caller = 'Page.finishedLoadingGrid')

		if self.toolBar:
			self.toolBar._refreshAfterGridLoaded(self.ENTITY_LIST2, slected)

	def subTabBuilt2018(self, tabLayout, tabName, tabLabel, lazyWidget, tabWidget):
		# Call App. Qload uses this - not sure if we need it
		args = locals().copy(); del args['self']
		self.app18.execute_command('subTabs_lazyWidgetBuilt', args)

		# Connect the formSaved signal from forms to grid's _onDataChanged(),
		# so that we can update data in grid when it is canged in form.
		# ToDo: Make things go the other way as well.
		if hasattr(tabWidget, 'widget') and hasattr(tabWidget.widget, 'formSaved'):
			tabWidget.widget.formSaved.connect(lambda x: self.pageGrid._onDataChanged(**x))

	def getPageFilters(self, caller='?'):
		self._log.debug('')
		self._logload.debug('EntityPage.getPageFilters')
		caller += '/EntityPage.getPageFilters'
		if self.sidebar:
			return self.sidebar.getSidebarFilters(caller)
		elif hasattr(self.GUI.toolBar, 'get_filters'):
			return self.GUI.toolBar.get_filters(caller)

	def hasFilters(self):
		"""Returns True if either SideBar or ToolBar has filters"""
		self._logload.debug('EntityPage.hasFilters')
		#if self.sidebar:
		#	filters = self.sidebar.getSidebarFilters('Page.hasFilters')
		#elif hasattr(self.toolBar, 'get_filters'):
		#	filters = self.toolBar.get_filters('Page.hasFilters')
		#if filters==123:
		#	pass
		filters = self.getPageFilters('Page.hasFilters')
		return filters != {}

	def clear(self, clearSubtabs=True):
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
		data = self.pageGrid.DATA
		if data:
			return data.gridRows18
		else:
			return []

	def entities(self):
		return self.ENTITY_LIST2

	def selectedEntities(self, *x, **xx):
		##tm = ttm()
		if not self.ENTITY_LIST2:
			return []
		rows = self.pageGrid.view3().getSelected() # something selected signal
		##self._log.nag('got selection in %s sec' % (ttm()-tm))
		return [row.sourcedata for row in rows]
	_pageSelectedEntities = selectedEntities

	def hideRows(self, ids=None, selected=False):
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
		self.sidebar.gui.clearGuiFilters(blockSignals=True)
		textSearchWidget = self.sidebar.SEARCH_FIELD_UGLY_HACK
		textSearchWidget.setDefaultText('')
		textSearchWidget.setText(text)
		textSearchWidget.updateClearButton(text)
		self.sidebar._emit_filters_changed()

	def setSelectedSequences(self, sequences, shot_ids=None, **swallow):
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
		# Testing this for now to figure out how to use it
		if qshot.DEBUGMODE:
			if entities and self.page_type not in ('Skattefunn', 'Work',
			                                       'QoreEntry', 'TaskWork', 'DeadTask',
			                                       c.QCLOCK_DATA, c.DEADLINE_PAGETYPE):
				from qshot.context import Context
				self.context = Context(entities[0])
				if qshot.DEV2022 and not qshot._RUNNING_QCLOCK2:
					self.app18.window.setWindowTitle(self.context.shortname())
			else:
				if qshot.DEV2022 and not qshot._RUNNING_QCLOCK2:
					self.app18.window.setWindowTitle('')
				self.context = None

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __view_signals(self):pass

	def onDoubleClicked(self, view, index):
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
		if self.sub_tabs:
			self.sub_tabs.clearTabs()
		if self.notePanel():
			self.loadManager.loadNotes('NO_NOTES_CLEAR_PANEL') # breakpoint 2018-03-09

		if ((not filters or not self._emptyFilters(filters))
		    and not self.config_page.get('show_all_when_no_filters')):
			self._logload.debug('clear page')
			self.clear()
		else:
			self.app18.gui.setBusyCursor(3000)
			##self.clear()
			if hasattr(self.pageGrid.view3(), 'header'):
				self.pageGrid.view3().header().setDisabledStyleSHeet(True)

			QtGui.QApplication.processEvents()
			self.loadManager.gigaLoad(filters=filters,
			                          caller=caller)
			#self.pageGrid.view3().setDisabled(False)
			self.app18.gui.setArrowCursor()

			if hasattr(self.pageGrid.view3(), 'header'):
				self.pageGrid.view3().header().setDisabledStyleSHeet(False)

		if self.page_type in ('Shot','Task'):
			self._internal['is_loading'] = False

	def _on_show_contextmenu(self, menu):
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
			menu.signal_thumbnail_command.connect(self.cmd_thumbnail_command)

		if hasattr(self, '_mixin__on_show_contextmenu'):
			self._mixin__on_show_contextmenu(menu) # type: ignore

	def _onSubTabSelectionChanged(self, subtab, subpage, view, entities):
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
		"""
		Expects data formatted like this (disgusting horror): ::

		   {'caller': 'slkdlskdlks',
		   'selectionInfo': [
		        {'getSelected_REFACTORING_index': QModelIndex,
				'kolumnConfig': <ColumnConfig>,
				'sourcedata',
				'treeItemx': <TreeItem>}
				],
			'selectedRowsData': [{}, {}, {}],
			'page': <Page>,
			'view': <View>
		   ]

		"""
		# FIXME: Combine afterGridSelectionChangedSlot and finishedLoadingGrid
		if isinstance(gridSelectionData, list):
			# stupid bugfix for Shot Details page 3i93jd
			gridSelectionData = gridSelectionData[0]

		self._log.debug('_after_grid_selection_changed_DATA start')
		rows = gridSelectionData[qgconst.SL_ROWDATA]

		if self.GUI.sub_tabs or self.rightPane:
			if self.page_type=='PublishFile':
				#print 'HACK: self.loadManager.loadSubtabs(rows)'
				return
			self.loadManager.loadSubtabs(rows)

		firstrow = rows[0] if rows else {}

		notePanel, infoPanel = self.notePanel(), self.infoPanel()
		if ((notePanel and notePanel.isVisible() and notePanel.width() > 30)
		    or (infoPanel and infoPanel.isVisible() and infoPanel.width() > 30)):
			self.loadManager.loadNotes(firstrow)

		self.loadManager.loadWhatever(firstrow)

		if (infoPanel and infoPanel.isVisible() and infoPanel.width() > 30):
			infoPanel.load(firstrow, notePanel.NoteApp.context.notes)

	def receivedDrop(self, view, rowData, dropped):
		"""
		Signalled from view (receivedDropShit);  Page.addImage()
		Overidden by Gallery page to add images to gallery."""
		self._log.debug('')
		from .qgrid_dragdrop import pageHandleDrop
		pageHandleDrop(self, view, rowData, dropped)

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __pages(self): pass

	def _after_page_selected(self, setUrl=None, **kwargs):
		"""
		Called by PageManager.setPageXXX(). Page has already been switched to and built when this is called.

		If a page is supposed to load data after having been built, that is done from here.
		"""
		self._log.debug('')
		if not self.widget.children():
			tm = ttm()
			self.buildPage(subtabNameHack=False)

			loggers.timing('Build', '%s %s' % (self.projectname,
			                                    self.config_page['page_type']), tm)

		# ----------------------------------------------------------------------
		# Do initial load (if needed)
		##if setUrl not in  (None, '', 'setUrl'):
		##	self.setUrl(setUrl)
		##else:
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

		# Emitting `page_selected` will make Qshot save preferences. This made Qshot
		# crash on some machines with 2.3.7 - possibly caused by saving state/geometry.
		# Let's see how it goes.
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
		if self.notePanel() \
		   and hotkey in ('Ctrl+S','Ctrl+R','Ctrl+N','Ctrl+D','Ctrl+K'):
			if hotkey=='Ctrl+N':
				self.gui._ensureNotepanelVisible()
			self.notePanel()._on_hotkey_pressed(hotkey)

		elif hotkey in ('Escape','Esc','esc'):
			hasCustomFilters =  self.sidebar and hasattr(self.sidebar.gui, 'customSearch')
			if hasCustomFilters:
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
		args = {'entities': self._pageSelectedEntities(),
				'page': self,
				'command2': True,
				'project': self.project}
		self.widget.signal_command.emit(operation, args)

	def runCommand(self, name, args=None):
		# New Command thing that includes entities and stuff with args and
		# auto discovers what action to run
		args = args or {}
		args = {
		    'entities': self.entities(),
		    'selected': self._pageSelectedEntities(),
		    'page': self,
		    'app': self.app18,
		    'project': self.project
		}
		#self.widget.signal_command.emit(operation, args)
		import qshot.actions
		func = getattr(qshot.actions, name)
		func(self.widget, **args)

	def _signal_from_subtab_2019(self, what, args):
		if what=='explorerOpen':
			from qshot.filesys.launch_files import launch_files
			launch_files(projectname = self.project['code'],
			             parent = self.widget, **args)
		else:
			raise NotImplementedError('signal_from_subtab_2019')

	def _command_delegator(self, what, args):
		self._log.debug(what)
		if 'tm' in args:
			self._log.info('_command_delegator {0:.3f} sec: {1}, {2}'
			               .format(time.time()-tm, what, args))

		if what in ('jump_to', 'jump_to2'):
			self.widget.signal_command.emit(what, args)

		elif what=='reloadPage':
			self.reloadGrid(**args)

		elif what == 'open_dir':
			self.cmd_open_dir(args)

		elif what == 'open_dir_signalBanana':
			self.cmd_open_dir(args)

		elif what == 'open_dir_2018':
			entities = args.pop('entities', self._pageSelectedEntities())
			if not entities:
				self.app18.gui.show_warning('Nothing selected.')
				return
			self.app18.open_dir(entities, **args)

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
			url = 'rvlink://%s' % urllib.quote('-l -play ' +  session)
			self.app18.report_message('copyUrl', extra_data={'url': url})
			clipboard = QtGui.QApplication.clipboard()
			clipboard.setText(url)

		elif what in ('save_multiple', 'save_multiple_sep2014',
		              'save_multiple_jan2017', 'gridSave2018', c.grSave_saveTask):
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
			import qshot.api.task as api_task
			api_task.push_priority_to_tasks(self._pageSelectedEntities())
			from .tabs.circlejerk import TABNAMES
			self.sub_tabs.tabs[TABNAMES.task].reloadShitHack()

		elif what == 'push_priority_to_shots':
			import qshot.api.shot as api_shot
			api_shot.push_priority_to_shots(self._pageSelectedEntities(), **args)
			for x in ('Shot','Task'):
				try:
					self.sub_tabs.tabs[x].reloadShitHack()
				except:
					pass # yes, really

		elif what == c.CUSTOM_COLUMN_ADD:
			import qshot.gui.create_entities as cr
			gui = cr.show_dialog(self.widget, self.app18, 'ColumnSchema',
		                         project = self.projectname,
		                         entityData={'link_type': self.page_type})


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
			page = self.app18.window.setPage('ColumnSchema')
			page.toolBar.projectButton.setProject(self.project)

		elif what == c.EXPORT_CSV:
			self.pageGrid.exportGridData(visibleOnly = True,
			                             selectedOnly = args.get('useSelectedRows'),
			                             setClipboard = True)

		elif what == c.EXPORT_MOV:
			import qshot.apps.export_versions_to_mov.gui as gui
			dlg = gui.SubmitDialog(self.widget, self)
			dlg.submitSessionDialogAccepted.connect(lambda x: exportMovie(self, **x))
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

			if key not in self.entityPageDialogs:
				import qshot.application
				app = qshot.core.application.get_app_from_parent(self)
				func = getattr(qshot.application.EntityWindow, args['entity_type'].lower())
				dlg = func(
					parent=self.widget,
					projectname=self.project['code'],
					has_sidebar=True,
					auto_load=True,
					hideOnClose=True,
					width=900, height=1000,
					exec_=False)
				if args.get('guiMessage'):
					label = QtGui.QLabel(args['guiMessage'])
					label.setStyleSheet('color:yellow;font-size:12px')
					dlg.page.gui.page_layout.grid_mainLayout.insertWidget(0, label)

				#dlg.setModal(True)
				#dlg.setWindowTitle('Add %ss' % args['entity_type'].lower())
				self.entityPageDialogs[key] = dlg
			self.entityPageDialogs[key].show()

		else:
			self.app18.window._command_delegator(what, args)

	#--------------------------------------------------------------------------
	def __commands(self): pass

	def appCommand(self, what, args):
		args['page'] = self
		self.app18.app_command(what, args)

	def showAppMessage(self, what, title='', message=''):
		"""what = info, warning, critical - or popup"""
		if what=='popup':
			self.app18.window.showPopupThing(message)
		else:
			self.app18.app_command(c.signal_showAppMessage,
				                 {'level':what, 'title':title, 'message':message})

	def addImage(self, operation, paths=None): # perhaps move to app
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
			mimedata = QtGui.QApplication.clipboard().mimeData()
			if mimedata.hasImage():
				paths = Path(Path().tempdir(),
				             'qshot_pasted_images/img.png').append_date(now=True) # type: Path
				paths.parent.mkdir()
				image = QtGui.QApplication.clipboard().image()
				image.save(paths)
			elif mimedata.hasUrls():
				paths = [url.toLocalFile() for url in mimedata.urls()]
			else:
				self.app18.gui.show_warning('No image found in memory')
				return

			# Add the image to Qshot. This just uses the same code as the drag'n drop
			# functionality. A bit ugly, but gets the job done
			self.receivedDrop(None, selected[0].sourcedata, paths)

	def cmd_thumbnail_command(self, operation):
		self._log.info('Thumbnail command: %s' % operation)
		entities = self._pageSelectedEntities()
		#if 'dev' in __file__.lower():
		#	if not hasattr(self, '_thumbnailProcess'):
		#		import qshot.thumbnail.create_thumbnail_thread as thr
		#		self._thumbnailProcess = thr.ThumbnailProcessWidget(self)
		#		self._thumbnailProcess.thumbnailCreated.connect(
		#			self.pageGrid.gridUpdater.updateThumbnail)
        #
		#	self._thumbnailProcess.addEntities(self._pageSelectedEntities())
		#else:
		try:
			for ent in entities:
				callback = (self.pageGrid.gridUpdater.updateThumbnail
			                if operation=='crop' else None)
				result = self.app18.thumbnail_command(operation, [ent], callback)
				if result:
					self.pageGrid.gridUpdater.updateThumbnail(ent['id'], result[0])
		except Exception as err:
			self.app18.gui.show_error(err)
			self.app18.raise_exception(err)

	_pageOpenDir2021 = lambda slf, *x, **xx: slf.openDir(refactor2021=True, *x, **xx)
	def openDir(self, entities=None, selectedTaskStep='', movie=False, **kwargs):
		c.actions.openDir
		import qshot.filesys.open_dir_2021 as ac

		entities = entities or self.selectedEntities()
		ac.open_dir_2021(entities = entities,
	                     selected_task_step = selectedTaskStep,
	                     movie = movie,
		                 # error_callback = self.app18.show_error,
		                 # warning_callback = self.app18.show_error
		                 )

	def cmd_open_dir(self, paths='', use_view_under_mouse=False):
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

		if len(rows) > 10 and not self.app18.gui.show_question(
			'Are you sure you want to open %i folders?' % len(rows),
			'Lots of folders'):
			return

		entities = [x.sourcedata for x in rows]
		self.app18.open_dir(entities)


	def cmd_create(self):
		self._log.debug('')
		def callback(records):
			self._log.debug('After save callback')
			new_ids = [r['id'] for r in records]
			self.reloadGridFromPage(include_ids=new_ids, select_rows=new_ids)

		import qshot.gui.create_entities as cr
		gui = cr.show_dialog(self.widget, self.app18, self.page_type,
							 project=self.projectname)
		gui.after_save.connect(callback)
		self._pageWindows.setdefault('createEntity',[])
		self._pageWindows['createEntity'].append(gui)

	def set_focus_searchfield(self):
		self._log.debug('')
		self.GUI.page_layout.sidebarParent.search_lineedit_UGLY.setFocus()

	def notePanel(self, lazy=False):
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
		if lazy:
			warnings.warn('infoPanel lazy not implemented')
		if self.rightPane:
			return self.rightPane.tabs.get('Movie')

	def noteApp(self):
		panel = self.notePanel()
		app = None
		if 'LazyWidget' not in str(panel):
			app = getattr(panel, 'NoteApp', None)
		import qshot.entities.note.note_application as napp
		isinstance(app, napp.NoteApplication) # Wing helper
		return app

	def _debug_info(self, detailed=True):
		errlog = {
		    '# pageType':    self.page_type,
		    '# projectname': self.projectname,
		    '# is_subtab':   self.GUI.isSubTab(),
		    '# is_subtab':   self.GUI.isFormTab()}
		if detailed:
			errlog.update({
			    '# current_filters': self.pageGrid.LOADER._currentFilters,
			    '# entities': [(int(x['id']), x['code'])
			                   for x in self.pageGrid.ENTITY_LIST2][:30],
			    '# selected': [(int(x['id']), x['code'])
			                   for x in self._pageSelectedEntities()][:30]})
		return errlog

	def saveSettings(self):
		if hasattr(self, 'PANELS') and self.PANELS.centerTabWidget:
			mainTabIndex = self.PANELS.centerTabWidget.currentIndex()

			QtCore.QSettings(*self.app18._app_id_2018)\
				.setValue(self.objectName() + '-mainTabIndex', mainTabIndex)

	def restoreSettings(self):
		if hasattr(self.app18, '_app_id_2018'):
			qsettings = QtCore.QSettings(*self.app18._app_id_2018)
			if self.PANELS.centerTabWidget:
				# Guess this belongs on centerTabWidget, but we're implementing this on Page first
				mainTabIndex = qsettings.value(self.objectName() + '-mainTabIndex')
				if mainTabIndex is not None:
					self.PANELS.centerTabWidget.setCurrentIndex(mainTabIndex)
"""

# From 2.7- right pane is kind'a broken in 3.0 at the moment, so leave this
# here and see if we'll need it
def __onSwitchTabsRight(self, tabnum):
	activeTab = self.sidebar_right_tabwidget.currentWidget()
	selected = self._pageSelectedEntities()
	className = activeTab.__class__.__name__
	if className == 'NoteWidget':
		if selected:
			# stupid ugly hack
			self.loadManager.loadNotes(selected[0])
		else:
			self.noteApp.clear_context()
			self.note_widget.box.clearNoteEdit() # breakpoint 2017-04-16
		#self.note_widget.headerWidget.titleLabel.show()
	elif className=='MoviePanel':
		if selected:
			self.loadManager.loadMoviePanel(selected[0])
		else:
			activeTab.clear()
	elif activeTab.__class__.__name__=='DetailsForm':
		self
	else:
		if 'project_details_form' in str(activeTab):
			warnings.warn('project_details_form.DetailsForm has no load method')
			return
		activeTab.load(selected)
		try:
			self.note_widget.headerWidget.titleLabel.setText('\n'+selected[0]['code'])
		except:
			pass
"""
if TYPE_CHECKING:
	from qshot.entities.shot.page import shot_page # type: ignore

# Move this!
def exportMovie(self,      # type: shot_page.Page
                what,      # type: str # all, selected
                codec,     # type: str # h264, dnxhd
                outputdir, # type: str | qshot.Path
                filename,  # type: str
                run_where, # type: str # local, deadline
                how        # type: str # all, single
                ):
	# FixMe: totally gotta merge _exportIndividualMovs and _exportSingleMov
	import qshot.apps.export_versions_to_mov.submit_rv_session as sub
	if how=='individual':
		_exportIndividualMovs(self, what, codec, outputdir, filename, run_where, how)
	else:
		_exportSingleMov(self, what, codec, outputdir, filename, run_where, how)

def _exportIndividualMovs(self,        # type: shot_page.Page
                          what,        # type: str
                          codec,       # type: str
                          outputdir,   # type: str | qshot.Path
                          filename,    # type: str
                          run_where,   # type: str
                          how          # type: str
                ):
	# FixMe: Maybe gotta merge _exportIndividualMovs and _exportSingleMov
	from qshot import Path
	import qshot.apps.export_versions_to_mov.submit_rv_session as sub_rv
	import qshot.gui.pages.playback as plb

	# This whole function is just a quick hack that uses the current grid
	# selection to build an Rv session that is then sent to Deadline.
	# So when exporting individual movs, we need to select one row at a time

	jobs, local_jobs, commands = [], [], []
	currentSelection = self.pageGrid.selectedItems()
	if what=='all':
		rows = self.ENTITY_LIST2
	else:
		rows = self.selectedEntities()
		if not rows:
			QtGui.QMessageBox.warning(self.widget, 'Warny Warn Warn', 'Nothing Selected')
			return

	rows = self.ENTITY_LIST2 if what=='all' else self.selectedEntities()
	for row in rows:
		self.pageGrid.viewManager.selectRowsById([row['id']]) # seriously? Is this really necessary?

		rv = plb.do_rv(self.page_type,
			           entities = [row],
			           step = self.step if self.page_type=='Shot' else '',
			           playback_settings = self.app18.preferences2018.playPrefs,
			           error_callback = self.app18.gui.show_error
			           )
		session = rv.playlist.get_input(rvpush=False)
		rvcut = rv.playlist.cuts[0]

		if rvcut['_entity']['entity_type']=='Shot':  # ixme slate element gallery take
			shot, version = rvcut['_entity'], rvcut['_version']
		else:
			shot, version = None, rvcut['_entity']

		if shot:  # fixme slate element gallery take
			filename = shot['code'] + '_' + version['step']
		else:
			filename = version['code'] # version

		if run_where=='deadline':
			# Submit right away if this is going to run in Deadline.
			jobname = ('%s - %s (Qshot Rvio)' % (self.projectname, filename))
			job =_do_mov_submit(sub_rv.submit_deadline,
			                    session,
			                    Path(outputdir, filename + '.mov'),
			                    jobname=jobname,
			                    codec=codec,
			                    width=version['width'],
			                    height=version['height'],
			                    fps=self.project.fps)
			jobs.append(job['_id'])
		else:
			# For local runs, we'll build a bat file with Rvio commands and execute that
			local_jobs.append({
			    'filename': filename + '.mov',
			    'sessionfile': session,
			    'width': version['width'],
			    'height': version['height'],
			    'fps': self.project.fps
			})

	self.pageGrid.viewManager.selectRowsById([it.itemData['id'] for it in currentSelection])

	if run_where=='deadline':
		_dialog1(self.widget, jobs, jobname, job, session)
	else:
		_do_mov_submit(sub_rv.batch_run_local,
		               local_jobs, outputdir, codec)


def _exportSingleMov(self,        # type: shot_page.Page
                     what,        # type: str
                     codec,       # type: str
                     outputdir,   # type: str | qshot.Path
                     filename,    # type: str
                     run_where,   # type: str
                     how          # type: str
                ):
	# FixMe: totally gotta merge _exportIndividualMovs and _exportSingleMov
	from qshot import Path
	import qshot.apps.export_versions_to_mov.submit_rv_session as sub
	import qshot.gui.pages.playback as plb

	entities = self.ENTITY_LIST2 if what=='all' else self.selectedEntities()
	playback_settings = self.app18.preferences2018.playPrefs.copy()
	playback_settings['play_mov_2022'] = False
	rv = plb.do_rv(self.page_type,
	               entities = entities,
	               step = self.step if self.page_type=='Shot' else '',
	               playback_settings = playback_settings,
	               error_callback = self.app18.gui.show_error
	               )
	session = rv.playlist.get_input(rvpush=False)

	# Make sure dimensions are divisible by 2, or conversion will fail
	# note that DNxHD aleays deaults to 1920x1080, so this is just for h264
	width = max([cut['_version']['width'] or 0 for cut in rv.playlist.cuts])
	height = max([cut['_version']['height'] or 0 for cut in rv.playlist.cuts])

	if run_where=='deadline':
		shotcount = len(self.ENTITY_LIST2 if what=='all' else self.selectedEntities())
		jobname = ('%s - %s (Qshot Rvio - %i shot%s)'
				   % (self.projectname, filename,
					  shotcount, 's' if shotcount>1 else ''))
		job = _do_mov_submit(sub.submit_deadline,
		                     session,
		                     Path(outputdir, filename.replace('.mov', '')+'.mov'),
		                     jobname=jobname, codec=codec,
		                     width=width, height=height, fps=self.project.fps)

		_dialog2(self.widget, session, job, jobname)
	else:
		_do_mov_submit(sub.run_local,
		               session, Path(outputdir, filename.replace('.mov', '')+'.mov'),
		               codec=codec, width=width, height=height, fps=self.project.fps)



def _do_mov_submit(func, *args, **kwargs):
	# All mov submits go through here, so that we can set breakpoint in one place
	return func(*args, **kwargs)

def _dialog1(parent, jobs, jobname, job, session):
	import qshot.qt.widgets.dialogs as dlgs
	dlg = dlgs.TextDialog2(parent,
		                   text=('Submitted %i Deadline job<br>'
		                         '<font color=lightblue>%s</font>'
		                         '<br>Job id: <font color=lightblue>%s</font> etc'
		                         '<br><br>Saved Rv session file <font color=lightblue>%s</font> etc'
		                         % (len(jobs), jobname, job['_id'], session)),
		                   html=True, width=450, height=230)
	dlg.exec_()

def _dialog2(parent, session, job, jobname):
	import qshot.qt.widgets.dialogs as dlgs
	dlg = dlgs.TextDialog2(parent,
						   text=('Submitted Deadline job<br>'
								 '<font color=lightblue>%s</font>'
								 '<br>Job id: <font color=lightblue>%s</font>'
								 '<br><br>Saved Rv session file <font color=lightblue>%s</font>'
								 % (jobname, job['_id'], session)),
						   html=True, width=450, height=230)
	dlg.exec_()