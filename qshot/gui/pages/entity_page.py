__all__ = [ 'EntityPage', 'EntityPage', 'LoadManager', 'EntityPage_mainWidget' ]

import sys, os, time
import datetime as dt
import warnings
ttm = time.time

import sys, time
import warnings
ttm = time.time

from qshot.qgrid2 import constants as qgconst
import qshot.qgrid2.controller as qgrid_controller

import qshot
from qshot import constants as c
import qshot.core
from qshot import Path
from qshot.qt import QtCore, QtGui
import qshot.application
from qshot.config2.color import COLORCONFIG_STEP
Qt, pyqtSignal = QtCore.Qt, QtCore.pyqtSignal
from qshot.lib.dicts import sdict
import qshot.gui.menus
import _stuff as _stuff
import entity_page_gui as entity_page_gui
import entity_grid_save_refactor

import qshot.loggers as _loggers
import qshot._timing as _timing
_LOGNAME = _loggers.get_logname(__file__)
_time_load = _timing._time_load

# todo:
# REMOVE signal_set_task_value, set_task_multiple_values, etc
# RENAME get_selected_entities, custom_filter
# MOVE selectRows
class LoadManager(object):
	_log    = _loggers.register_logger(_LOGNAME+'.LoadManager')
	_loadlog = _loggers.LOADLOG
	LOADS = {}

	def __init__(self, page):
		self.page = page
		self.PAGEDADDY = page
		self.pageConfig = self.page.config_page
		self.globalConfig = self.page.config_global
		if hasattr(self, 'load'):
			qshot.RAISE_HELL('class has load method')

	def gigaLoad(self, filters=None, clear=True, force=False, inject=None,
	             caller='', injectRows2018=False, **swallow):
		self._loadlog.debug("gigaLoad()")
		caller += 'gigaLoad > '
		if swallow:
			qshot.RAISE_HELL('swallow')
		h = self.page.pageGrid.VIEW.header()
		h.setStyleSheet('color:grey')

		if self.pageConfig.page_type=='Note':
			# hackbang, should happen in derrived class
			if not filters:
				self._loadlog.warn('LoadManager not getting Note filters')
				filters = self.page.sidebar.getSidebarFilters('load')

			import qshot.entities.note.page.note_page_scratch as note_page_scratch
			result = note_page_scratch.find_notes(filters)
			self.page.pageGrid.LOADER.fillGrid(result, caller='note_page_scratch.load')
		else:
			if hasattr(self.page, 'step'):
				self.page.pageGrid.STEPSTEPSTEP = self.page.step

			if (not filters and '_initialLoad' not in caller
			    and self.pageConfig.page_type != 'User'):
				filters # breakpoint 2017-05-13

			filters = filters or self.page.getPageFilters('load')

			self.page.pageGrid.LOADER.load17(filters,
		                                     clear = clear,
		                                     force = force,
		                                     inject = inject,
		                                     injectRows2018 = injectRows2018,
		                                     limit = self.pageConfig.loadRowLimit)

		self.page.widget.setCursor(Qt.ArrowCursor)
		h.setStyleSheet('')
		if not self.pageConfig.is_subtab and hasattr(self.page.app18.window, 'statusbar_contents'):
			self.page.app18.window.statusbar_contents.setStatusbarInfo(self.page, None)
		self._loadlog.debug(self.__class__.__name__+".load() done")

	def managerReload(self, caller='',
	                  loadRowLimit = None,
	                  clear = False,
	                  filters = None,
	                  force_load = None, # decrepating
	                  include_ids = None,
	                  select_rows = None,
	                  busyCursor = True,
	                  emit_selection_changed = False):
		args = locals().copy(); del(args['self'],args['loadRowLimit'])
		if loadRowLimit is not None:
			self.pageConfig.loadRowLimit = loadRowLimit
			args['limit'] = self.pageConfig.loadRowLimit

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
		self._loadlog.debug('call load on subtabs')
		if not rows:
			self._loadlog.debug('call clear on subtabs')
			self.page.sub_tabs.clearTabs()
			return

##		if 'sourcedata' in rows[0]:
##			self._loadlog.debug('Cancel load on subtabs - no rows')
##			rows = [r.sourcedata for r in rows]

		if not self.page.GUI.isSubTab() and self.page.sub_tabs:
			self.page.sub_tabs.clearTabs()
			self.page.sub_tabs.loadVisibleTabs(
			    rows,self.page.projectname, seqname='', what='')

		if self.page.rightPane:
			self.page.rightPane.loadVisibleTabs(rows)

	def loadRightPane(self, sourcedata): # from 2.7 - not in use here yet
		if isinstance(sourcedata, (list,tuple)):
			sourcedata = sourcedata[0]
		if getattr(self.page, 'rightPane', None):
			self.page.rightPane.setContext(sourcedata)
##		rightPane = self.page.rightPane
##		visiblePanels = rightPane.visiblePanels()
##		if sourcedata:
##			ctx = rightPane.noteApp18.set_context(sourcedata,
##			                                      refresh_gui=True)
##			notes = ctx.notes
##			if 'Activity' in visiblePanels:
##				rightPane.activityPanel.load(sourcedata, notes)
##
##			rightPane.setTitle(sourcedata)
##		else:
##			rightPane.noteApp18.clear_context()
##			rightPane.activityPanel.clear()
##			rightPane.setTitle(None)

	# notebranch
	def loadNotes(self, sourcedata):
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
			if hasattr(self.page, 'noteApp') and sourcedata:
				self.page.noteApp.set_context(sourcedata, refresh_gui=False)
				notes = self.page.noteApp.context.notes
			else:
				notes = []
			self.page.infoPanel.load(sourcedata, notes)

	def _debug_info(self):
		return {'-page': self.page._debug_info()}

	def onControllerLoaded(self, sourcedata):
		# This is a goddamn mess - does some page/gui stuff, and some loading stuff.
		# But we'll keep it all here in one place until we can clean it better
		page = self.page
		if page.GUI.mainTabs.get('entityForm'):
			page.GUI.mainTabs['entityForm']._load_shot_grid(page.ENTITY_LIST2,
						                                    page.pageGrid.LOADER._current_filters)

_DEFAULT_CLASSES = {
    'GridContextMenuX': qshot.gui.menus.ViewContextMenu,
    'GridContextMenuX_module': qshot.gui.menus,
}

class EntityPage(object):
	#_log = _loggers.register_logger(_LOGNAME+'.EntityPage') # not here, man
	_loadlog = _loggers.LOADLOG
	_log = _loggers.register_logger(_LOGNAME+'.EntityPage')

	_loadManagerClass = LoadManager
	_PAGES_BY_NAMES = {}
	_refactor_page_constructor = True
	_config_overrides  = {
	    'classes': {
	        'GridContextMenuX': qshot.gui.menus.ViewContextMenu,
	        'GridContextMenuX_module': qshot.gui.menus
	    }
	}
	#_config_overrides = {
	#    'classes': {
	#        'GridContextMenuX': computer_menu.ViewContextMenu,
	#        'GridContextMenuX_module': computer_menu
	#    },
	#    'pageConfig2017': {
	#       'sidebar_width': 280
	#       'hideSidePanelFuckYouVeryMuch
	#       'sidebar_width': 280,
	#       'auto_load': True,
	#       'has_subtabs': False,
	#       'has_toolbar': True,
	#       'gridViews-2017': ['grid'],
	#       'has_subtabs': False,
	#        'side_tabs': [('CustomTabTest', {'class': CustomTabTest, 'code': 'CustomTabTest',
	#                                         'name': 'CustomTabTest', 'icon': qicons.actions.edit_document.QIcon,
	#                                         'args': {}})]
	#    },
	#    'gridConfig2017': { 'cardWidth': 300,
	#        'thumbnailRatio': 1,
	#        'defaultGrouping': 'category'

	# Controller options:
	##	'acceptDropXXX': acceptDropXXX,
	##	'enableDragXXX': enableDragXXX,
    ##
	##	#'grouping2016': grouping2016,
	##	'defaultGrouping': defaultGrouping,
	##	'sort2016': sort2016,
	##	'defaultSorting': defaultSorting,
    ##
	##	'config_page':config_page,
	##	'focusShit':  focusShit,
	##	'addCustomColumns': addCustomColumns,
    ##
	##	'delegates':  {
	##        'instaLoadThumbnail': instaLoadThumbnail,
	##        'cardWidth': cardWidth,
	##        'thumbnailRatio': thumbnailRatio,
	##        'alternatingRowColors': alternatingRowColors,
	##        'highlightSelectedRow': highlightSelectedRow,
	##        'hoverCells': hoverCells,
	##        'hoverRows': hoverRows,
	##        'showHorizontalLines': showHorizontalLines,
	##        'showVerticalLines': showVerticalLines,
	##        'minimumColumnWidth': minimumColumnWidth,
	##        'minimumRowHeight': minimumRowHeight,
	##        'maximumRowHeight': maximumRowHeight,
	##        'rowHeight': rowHeight or minimumRowHeight,
	##        'showGridLines': showGridLines,
	##        'showColumnBorders': showColumnBorders,
	##        'showTree': showTree,
	##        'showBottomBorder': showBottomBorder,
	## fuck no

	# Refactor Page.__init__ @934034
	def __init__(self, parent, APPX, project,
	             app_id = None,
	             config_page = None,
	             gridConfig = None,
	             subTab = None,
	             initialView = None,
	             parentPage = None,
	             objectName2018 = '',

	             # Additional arguments that may also be passed through config_page
	             # The argument passed here takes precedence over values set in comfig_page
	             viewLayout_box = True,
	             viewLayout_card = True,
	             has_toolbar = True,

	             # Various settings whose defaults will be set based on entity type
	             # (for example, the Shot page has notes, while other pages may not)
	             sidebar_width = None,
	             auto_load = None,
	             has_sidebar = None,
	             has_details = None,
	             has_subtabs = None,
	             has_movie = None,
	             has_notes = None,
	             has_text_search = None,
	             has_add_entity = None,
	             has_edit_entity = None,
	             has_open_dir =   None,
	             has_tabs = None,
	             hasDetailsForm = None,
	             has_retire = None,
	             has_editMenu = None,
	             side_tabs = None,

	             # pageGrid ARGUMENTS.
	             # Normally, these are passed through gridConfig, but they *can* be passed here as well,
	             # in which case, this takes precedence
	             thumbnailRatio = None
	             ):
		"""Refactoring the EntityPage constructor. Only here for now, since this is where I need it"""
		pageArguments = \
		    dict((k,v) for k,v in locals().items()
		         if k not in ('self','parent','APPX','project','app_id','config_page',
		                      'gridConfig','subTab',   'initialView','parentPage','objectName2018'))
		tm = time.time()
		self._log.debug('EntityPage init')
		self.DICT = self.__dict__

		for x in ('load','megaLoadFromPage','CONTROLLER','GRID','grid'):
			if 'qube_frames_tab' not in str(self) and 'candidate_page' not in str(self):
				if hasattr(self, x):
					qshot.RAISE_HELL('class has deprecated method: %s' % x)

		# We register each page as widgets in the app, even though they're not
		# actually QWidgets. Doesnt matter (for now)
		self.app18 = qshot.core.connect_app2018(self, APPX, 'Page')
		isinstance(APPX, qshot.application.QshotApp)

		self._app_id = app_id # deprecating
		self.objectName2018 = QtGui.setObjectName2018(self, objectName2018)

		# Don't think this matters - self.app18.global_config will have changed after restart
		##if config_global and config_global is not self.app18.global_config:
		##	warnings.warn(qshot.exc.ArgumentError('config_global'))

		#app_id = self.app18.__id__
		config_global = self.app18.global_config

		isinstance(self.app18, qshot.core.Application)

		# Store references to windows that are children of this page
		self._pageWindows = {}

		self.project = project
		self.projectname = project['code'] if project else ''

		self.app18.registry.pages_complete[self.objectName2018] = self
		self._parentPage = parentPage

		# _internal['built'] will be set to True when page contents
		# are built, upon selecting the page
		self._internal = {'built': False,
				          'is_loading': False,
				          'initialLoadDone': False}

		# ----------------------------------------------------------------------
		# this is passed to all children
		self.config_global = self.app18.global_config
		self._setPageConfig(gridConfig, config_page, initialView, subTab, pageArguments)
		self.loadManager  = self._loadManagerClass(self)

		# ----------------------------------------------------------------------

		self.widget = _stuff.EntityPage_mainWidget(parent, self,
		                                           self.objectName2018+'/MainWidget-38d')
		self.widget.setContentsMargins(1,1,0,1) # ltrb
		self.widget.daddy = self
		self._loadFromSubtabsKaboohm = False

		self._internal['built'] = False
		_loggers.timing('Built', 'Init page %s' % self.page_type, tm)

	def _setPageConfig(self, gridConfig, config_page, initialView, subTab, pageArguments):
		self.config_page = PageConfig(owner = self,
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
		guiClass = (self._config_overrides.get('classes',{}).get('gui')\
		            or entity_page_gui.EntityPage_Gui)

		self.GUI = guiClass(self, APPX=self.app18,
		                    parentName2018=self.objectName2018)
		self.gui = self.GUI
		self.GUI.buildGui()

		self.pageGrid = self.GUI.guiGrid
		assert isinstance(self.pageGrid, qgrid_controller.Controller)

		self.toolBar = self.GUI.toolBar
		self.sub_tabs = self.GUI.sub_tabs
		self.sidebar = self.GUI.sidebar
		self.details = self.GUI.details
		self.panels = self.GUI.panels

		# rename stuff to this
		self.rightPane = self.GUI.rightPane
		self.bottomPane = self.GUI.sub_tabs # oh, what a mess
		self.detailsTab = self.GUI.details

		self._init_slots_after_build()
		self._afterBuild()
		self._internal['built'] = True

	def build(self, *args, **kwargs):
		qshot.RAISE_HELL('buildPage')
		return self.buildPage(*args, **kwargs)

	def _afterBuild(self):
		# this belongs on gui class, but keep one here to make subclassing easier
		self.widget

	def _init_slots_after_build(self):
		self._log.debug('')
		# connect to contextMenu signal on view

		if self.pageGrid:
			# A lot of filthy old mess here. Putting verified signal/slots first
			grid = self.pageGrid
			grid.signal_dataLoaded.connect(self.onControllerLoaded)
			grid.signal_doubleClick.connect(self.onDoubleClicked)


			# todo 2.0: move to subpage
			for view in grid.views.views():
				view.showingContextMenu.connect(
					lambda *x: self._on_show_contextmenu(*x))

				if hasattr(view, 'showingTaskMenu'):
					# removed in 2.7
					view.showingTaskMenu.connect(
						lambda *x: self._on_show_taskmenu(*x))

			grid.signal_dataLoaded.connect(
				lambda *x: self.widget.signal_data_loaded.emit(*x))

			grid.signal_reload_no_limit_for_fucks_sake.connect(
				lambda *x: self.reloadGridFromPage('Controller.signal_reload_no_limit_for_fucks_sake',
			                                       loadRowLimit=0))

			def emitSelectionChangedSignal(signal, gridSelectionData):
				gridSelectionData[qgconst.SL_PAGE] = self
				signal.emit(gridSelectionData)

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

			# this is completely stupid:
			#grid.signal_somethingHappened.connect(
			#    lambda *x: self.somethingHappened(*x))
			self.pageGrid.signal_mouseReleased.connect(self._onGridMouseReleased)

		if self.sidebar:
			self.sidebar.sidebar_filters_changed.connect(
				lambda: self._on_sidebar_filters_changed())

		if hasattr(self.sidebar, 'fill_seqlist'):
			# used by Shot, Version, Task, Take etc
			self.widget.signal_got_sequence_list.connect(self.sidebar.fill_seqlist)

		self.pageGrid.views.gridView.receivedDropShit.connect(self._on_received_drop)
		self.pageGrid.views.boxView.receivedDropShit.connect(self._on_received_drop)

		if hasattr(self, '_mixin__init_slots_after_build'):
			# PlaybackMixin._mixin__init_slots_after_build()
			self._mixin__init_slots_after_build()

	def __loadGrid(self):pass

	def reloadGridFromPage(self, *args, **kwargs):
		self.loadManager.managerReload(*args, **kwargs)

	def reloadPanel(self, pageType, force=False):
		"Do a reload of any right side or bottom panel. Not fully implemented yet"""
		print "self.GUI.sub_tabs.reloadPanel(pageType)"

	if qshot.beta.SHARE_DATA:
		@property
		def ENTITY_LIST2(self):
			data = self.pageGrid.DATA
			if data:
				return data.gridRows18
			else:
				return []
	else:
		@property
		def ENTITY_LIST2(self):
			return self.pageGrid.ENTITY_LIST2

	def onControllerLoaded(self, sourceData):
		"""Called when Controller emits ``signal_dataLoaded`` - sets same data in
		entityForm's grid, if it exists"""
		# This is a goddamn mess - does some page/gui stuff, and some loading stuff.
		# But we'll keep it all here in one place until we can clean it better

		# Receiving sourceData from Grid, which is just list, not queryresult.
		# Need to use queryResult
		self._loadlog.debug('')

		self.loadManager.onControllerLoaded(sourceData)
		if self.GUI.hasMainTabs():
			try:
				self.GUI.tab_details._load_shot_grid
			except:
				# probably not built yet
				return
			self.GUI.tab_details._load_shot_grid(self.ENTITY_LIST2,
												 self.pageGrid.LOADER._current_filters)
		if self.toolBar:
			self.toolBar.gridLoaded(sourceData)

	def clearSubtabs(self):
		# this only affects bottom subtabs, or what?
		self._log.debug('')
		if self.GUI.sub_tabs:
			self.GUI.sub_tabs.clearTabs()
		if self.GUI.detailsTabActive() and self.gui.isMainTab():
			self.GUI.detailsTab().clear()
			self.GUI.detailsTab().clearGrid()

	def reloadSubtabs(self):
		# Cheap hack
		v = self.pageGrid.view3()
		rows = self.ENTITY_LIST2
		self.afterGridSelectionChangedSlot(rows) # this will fail 2017

	def subTabBuilt2018(self, tabLayout, tabName, tabLabel, lazyWidget, tabWidget):
		##self.app18.gui.showPopupThing('# x1923: Built %s' % tabLabel, 3000,
		##                             underMouse=True, closable=True,
		##                             dev=True)
		# @8474874 laziness: Connect signals later
		args = locals().copy(); del args['self']
		self.app18.execute_command('subTabs_lazyWidgetBuilt', args)


	def getPageFilters(self, caller='?'):
		self._log.debug('')
		self._loadlog.debug('EntityPage.getPageFilters')
		caller += '/EntityPage.getPageFilters'
		if self.sidebar:
			return self.sidebar.getSidebarFilters(caller)
		elif hasattr(self.GUI.toolBar, 'get_filters'):
			return self.GUI.toolBar.get_filters(caller)


	def hasFilters(self):
		"""Returns True if either SideBar or ToolBar has filters"""
		self._loadlog.debug('EntityPage.hasFilters')
		if self.sidebar:
			return self.sidebar.getSidebarFilters('Page.hasFilters')
		elif hasattr(self.toolBar, 'get_filters'):
			return self.toolBar.get_filters('Page.hasFilters')



	#--------------------------------------------------------------------------
	def __save(self): pass


	def set_task_value(self, args):
		raise DeprecationWarning('old task save system')

	def set_task_multiple_values(self, step, entities, values, **swallow):
		raise DeprecationWarning('old task save system')


	def __controller(self):pass

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def clear(self):
		'''Tells the ViewManager to clear all views belonging to page'''
		self._log.debug('')

		if not self._internal['built']:
			return

		# Normally, GridLoader._current_filters is used by GridLoader.load() to
		# figure out that filters haven't changed, in order to avoid reloading the
		# exact same data. Set to None to make sure we do load stuff if calling
		# it next time with the same filters as before.
		self.pageGrid.LOADER._current_filters = None

		self.pageGrid.views.clear()
		##self.pageGrid.view3().setCursor(Qt.ArrowCursor)

		if hasattr(self, 'clearSubtabs'):
			self.clearSubtabs()
		if self.GUI.detailsTabActive() and self.GUI.detailsTab():
			self.GUI.detailsTab().clear()
			self.GUI.detailsTab().clearGrid()

		self.widget.signal_set_window_title.emit('CLEAR') # todo: not if subtab

	def __grid_rows_selected(self):pass

	def selectRows(self, entities, scrollTo=True):
		"""3.0 only - not tested with 2.5"""
		ids, codes = [],[]
		if isinstance(entities[0], (int,long)):
			ids = map(int, entities)
		elif isinstance(entities[0], basestring):
			codes = entities
		else:
			ids = [e['id'] for e in entities]

		self._log.debug('selectRows: %s'%ids)
		indexes = []
		view = self.pageGrid.view3()
		for index in view.getIndexes():
			item = index.internalPointer()
			if item.isGroupingRow:
				continue
			if ids:
				id = item.get('id')['value']
				if id in ids:
					indexes.append(index)
			else:
				code = item.get('code')['value']
				if code in codes:
					indexes.append(index)
		view.selectRows(indexes)

	def selectedEntities(self, quiet=True): # refactored version, ugly one in Page
		self._log.nag('')
		tm = ttm()
		if not self.ENTITY_LIST2:
			if quiet:
				return []
			self.appCommand(c.signal_showAppMessage,
			                {'level': 'warn',
			                 'message': 'No %ss loaded' % self.page_type.lower()})
			return []

		rows = self.pageGrid.view3().getSelected() # something selected signal
		self._log.nag('got selection in %s sec' % (ttm()-tm))
		return [row.sourcedata for row in rows]
	get_selected_entities = selectedEntities

	def custom_filter(self):
		if hasattr(self, 'sidebar') and hasattr(self.sidebar, 'custom_search'):
			return self.sidebar.custom_search.text()

	def hide_rows(self, ids=None, selected=False):
		sbar = self.sidebar
		if not sbar or not hasattr(sbar, 'customSearch'):
			return
		if ids:
			print 'hide_rows() sksdkjskjskjskjf'
		selected_ids =  [x['id'] for x in self.get_selected_entities()]
		unselected_ids = [x['id'] for x in self.ENTITY_LIST2\
				          if x['id'] not in selected_ids]

		if selected:
			sbar.customSearch.lineEdit.setText('id:%s' % ','.join(map(str,unselected_ids)))
			sbar.customSearch.checkBox.setText('Selected Hidden')
		else:
			sbar.customSearch.lineEdit.setText('id:%s' % ','.join(map(str,selected_ids)))
			sbar.customSearch.checkBox.setText('Show Selected Only')

		sbar.customSearch.setVisible(True)
		sbar.customSearch.checkBox.setChecked(True)
		sbar.accordion_widget.setEnabled(False)
		sbar._emit_filters_changed()

	def setCustomSearch(self, text):
		bar = self.sidebar
		if not bar or not hasattr(bar, 'custom_search_checkbox'):
			return
		bar.custom_search_checkbox.setVisible(True)
		bar.custom_search.setText(text)
		bar.custom_search_checkbox.setText('Custom Filter')
		bar.custom_search_checkbox.setChecked(True)
		bar.accordion_widget.setEnabled(False)
		bar._emit_filters_changed()

	def setUrl(self, url):
		sbar = self.sidebar
		if not sbar or not hasattr(sbar, 'customSearch'):
			return
		sbar.customSearch.setVisible(True)
##		sbar.customSearch.checkBox.setVisible(True)
##		sbar.customSearch.lineEdit.setVisible(True)
		sbar.customSearch.lineEdit.setText(url)
		sbar.customSearch.checkBox.setChecked(True)
		sbar.accordion_widget.setEnabled(False)
		sbar._emit_filters_changed()

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __view_signals(self):pass

	def onDoubleClicked(self, view, index):
		self._log.nag('%i/%i' % (index.row(),index.column()))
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
			if self._mixin_onDoubleClick(view, index):
				return

	def _emptyFilters(self, filters):
		for v in filters.values():
			if isinstance(v, dict) and 'conditions' in v:
				if v['conditions'] != []:
					return False
			elif v not in ('',None,[]):
				return False
		return True

	def _on_sidebar_filters_changed(self, caller=''):
		self._loadlog.debug("%s page _on_sidebar_filters_changed() - caller: %s" \
				      % (self.page_type, caller))
		caller += '/_on_sidebar_filters_changed'
		if self.config_page.is_subtab:
			qshot.RAISE_HELL("_on_sidebar_filters_changed isn't supposed to be called on subtabs, I think...")

		# Set isLoading to True, to avoid multiple loads. Use a timer to
		# reset this, in case something goes wrong.
		# TODO: This is used on task_sidebar AND shot_page, needs to be cleaned up a bit
		if self.page_type == 'Shot':
			if self._internal['is_loading']:
				qshot.RAISE_HELL('Page is already loading')
				return
			self._internal['is_loading'] = True
			def self_loading_false():
				self._internal['is_loading'] = False
			QtCore.QTimer.singleShot(1000, self_loading_false)

		filters = self.sidebar.getSidebarFilters('EntityPage._on_sidebar_filters_changed')

		# Clear all panels before loading new stuff
		if self.GUI.mainTabs.get('entityForm'):
			self.GUI.mainTabs['entityForm'].clear()
		if self.sub_tabs:
			self.sub_tabs.clearTabs()
		if self.notePanel():
			self.loadManager.loadNotes('NO_NOTES_CLEAR_PANEL') # breakpoint 2018-03-09

		if ((not filters or self._emptyFilters(filters))
		    and not self.config_page.get('show_all_when_no_filters')):
			self._loadlog.debug('clear page')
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
				lambda *x: self.set_task_value(*x))
			menu.signal_set_task_multiple_values.connect(
				lambda x: self.set_task_multiple_values(**x))

		if hasattr(menu, 'signal__reload_data'):
			menu.signal__reload_data.connect(
				lambda: self.reloadGridFromPage(clear=True))

		if hasattr(menu, 'appCommand'):
			menu.appCommand.connect(
				lambda *x: self.appCommand(*x))

		if hasattr(menu, 'show_panel'):
			menu.show_panel.connect(lambda x: self.widget.show_panel.emit(x)) # decr

		if hasattr(menu, 'signal_thumbnail_command'):
			menu.signal_thumbnail_command.connect(self.cmd_thumbnail_command)

		if hasattr(self, '_mixin__on_show_contextmenu'):
			self._mixin__on_show_contextmenu(menu)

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
			self.pageGrid.signal_afterSelectionChanged_DATA.emit(view, rows)

	def afterGridSelectionChanged(self, gridSelectionData):
		"""
		Called when Controller.signal_afterGridSelectionChanged is emitted.
		Loads the DetailsTab if required, The same signal is picked up by MainWindow"""
		self._log.info('afterGridSelectionChanged start')
		sourceRows = gridSelectionData[qgconst.SL_ROWDATA]
		if not sourceRows and hasattr(self, 'PARENT_DETAILS_PAGE'):
			self.PARENT_DETAILS_PAGE.clear()
			return

		if self.GUI.isFormTab():
			# This probably is never reached - project switching is done in
			# entity_scratch.afterGridSelectionChangedSlot, and should be done in project_page
			# Project form has same name as newer Shot Details
			# should do this in _after_grid_selection_changed()
			# if details loading loads more data from db
			# should do this in _after_grid_selection_changed() if details loading loads more data from db
			self._log.debug('load form')
			qshot.RAISE_HELL('load form')
			if not hasattr(self, 'PARENT_DETAILS_PAGE'):
				warnings.warn('Page.GUI.isFormTab > PARENT_DETAILS_PAGE not set')
			else:
				self.PARENT_DETAILS_PAGE.load(sourceRows[0]) # breakpoint 2016-05-02

		if self.toolBar:
			self.toolBar.gridSelectionChanged(sourceRows)

		if not self.GUI.isSubTab() and self.sub_tabs:
			# todo: eventually implement loading in right panel when selecting stuff in bottom pabel
			self.loadManager.loadSubtabs(sourceRows)

		self.widget.signal_view_selection_changed_DATA.emit(self, view, items)
		self._log.info('afterGridSelectionChanged done')


	def set_load_id(self, selectedEntities):
		if not selectedEntities:
			self.LOAD_ID = str(ttm())
			return

		selectedEntities = selectedEntities[0]
		page_or_tab = ['page','subtab'][self.GUI.sub_tabs is not None]
		self.LOAD_ID = '%s/%s(%s) %s/%s %s' % (self.config_page['page_type'],
				                               self.objectName2018,
		                                       page_or_tab,
				                               selectedEntities['entity_type'],
				                               selectedEntities['id'],
				                               ttm())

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
		if isinstance(gridSelectionData, list):
			# stupid bugfix for Shot Details page 3i93jd
			gridSelectionData = gridSelectionData[0]

		self._log.info('_after_grid_selection_changed_DATA start')
		rows = gridSelectionData[qgconst.SL_ROWDATA]
		view = gridSelectionData[qgconst.SL_VIEW]

		if hasattr(self, '_afterGridSelectionChangedSlot'):
			# Reroute calls to another method - this is just so we can set
			# breakpoints in one place
			self._afterGridSelectionChangedSlot(gridSelectionData)
			return
		if self.GUI.detailsTabActive():#
			if not thisSuckerIsCalledByDetailsTab:
				# 3i93jd QuickScrub
				import qshot.sm.gui.shotform_scratch as details_scratch
				details_scratch._after_grid_selection_changed(self, view, rows)
				return
		try:
			self.set_load_id(rows)
		except Exception as err:
			print 'Failed to set load_id', repr(err)
			self.LOAD_ID = None

		if self.GUI.sub_tabs or self.rightPane:
			if self.page_type=='PublishFile':
				#print 'HACK: self.loadManager.loadSubtabs(rows)'
				return
			self.loadManager.loadSubtabs(rows)

		if rows:
			firstrow = rows[0]
		else:
			firstrow = {}

		notePanel, infoPanel = self.notePanel(), self.infoPanel()
		if ((notePanel and notePanel.isVisible() and notePanel.width() > 30)
		    or (infoPanel and infoPanel.isVisible() and infoPanel.width() > 30)):
			self.loadManager.loadNotes(firstrow)

		self.loadManager.loadWhatever(firstrow)

		if (infoPanel and infoPanel.isVisible() and infoPanel.width() > 30):
			infoPanel.load(firstrow, notePanel.NoteApp.context.notes)


	def _on_received_drop(self, view, cell, dropped):
		"""Signalled fom view (receivedDropShit);  Page.addImage()
		Overidden by Gallery page to add images to gallery."""
		self._log.debug('')
		import qshot._compat.qgrid_dragdrop
		qshot._compat.qgrid_dragdrop.entityPage_receiveDrop(self, view, cell, dropped)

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

			_loggers.timing('Build', '%s %s' % (self.projectname,
						                        self.config_page['page_type']), tm)

		# ----------------------------------------------------------------------
		# Do initial load (if needed)
		if setUrl:
			self.setUrl(setUrl)
		else:
			initial_load_ok = True
			if kwargs.get('cancel_initial_load'):
				initial_load_ok = False
			if self._internal['initialLoadDone']:
				initial_load_ok = False

		window = self.widget.parent().parent().parent()
		if hasattr(window, 'BUILDING_WINDOW'):
			initial_load_ok = False

		if initial_load_ok:
			self._loadlog.debug('Do initial load')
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

		# Set the color scheme for grids on this page. This can be set on a project
		# and user basis, so we do it each time to be on the safe side.
		# For the time being, we haven't implemented saving which color scheme
		# to use, so just load the defaults
		if self.project['technique'] == 'Stop Motion':
			COLORCONFIG_STEP.loadPROJECTSPECIFIC(None, None, 'Default (Stop Motion)')
		else:
			COLORCONFIG_STEP.loadPROJECTSPECIFIC(None, None, 'Default')

		# ----------------------------------------------------------------------

	def _initialLoad(self, force=False):
		"""Called by _after_page_selected() and by MainWindow._afterShow()"""
		if self.config_page['auto_load']  == -1:
			self._loadlog.debug('EntityPage._initialLoad - already loaded; abort')
		else:
			self._loadlog.debug('EntityPage._initialLoad')
			if force or self.config_page['auto_load'] is True:
				self.loadManager.gigaLoad(None, caller='_initialLoad>')
				self.config_page['auto_load'] = -1
			elif self.sidebar and self.sidebar.hasFilters():
				self.loadManager.gigaLoad(None, caller='_initialLoad() - hasFilters')
				self.config_page['auto_load'] = -1

	def _toggle_views(self, which):
		self._log.debug('')
		if not self.widget.isVisible():
			self._log.debug('cancelled; page not visible')
		else:
			self._log.debug('call controller.views.setLayout')
			self.pageGrid.views.setLayout(which)

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __commands(self):pass

	def somethingHappened(self, what, args):
		print "EntityPage.somethingHappened('%s' **%s)" % (what, args)
		args['page'] = self
		self.widget.signal_somethingHappened.emit(what, args)

	def _on_hotkey_pressed(self, hotkey):
		if hotkey == 'Ctrl+C' and not self.pageGrid.view3().isEditing:
			self.widget.signal_command.emit('copy_link',
						                    {'page': self,
						                     'time_called': time.time(),
						                     'secretArgument':2309309})

		elif hotkey == 'Ctrl+V' and not self.pageGrid.view3().isEditing:
			self.widget.signal_command.emit('paste_link',
						                    {'secretArgument':2309309})

			return
		#elif (hasattr(self, 'rightPane') and hotkey in ('Ctrl+S','Ctrl+R',
		if self.notePanel() \
		   and hotkey in ('Ctrl+S','Ctrl+R','Ctrl+N','Ctrl+D','Ctrl+K'):
			if hotkey=='Ctrl+N':
				self.gui._ensureNotepanelVisible()
			self.notePanel()._on_hotkey_pressed(hotkey)
		elif hotkey in ('Escape','Esc','esc'):
			if hasattr(self, 'custom_filter') and self.custom_filter():
				self.sidebar.clear_custom_search()
			elif hasattr(self, 'pageGrid'):
				self.pageGrid.clearSelection(True)

		elif hotkey=='Backspace':
			self.hide_rows(selected=True)

		elif hotkey=='Ctrl+Backspace':
			self.hide_rows(selected=False)

	def _command_delegator2(self, operation):
		args = {'entities': self.selectedEntities(),
				'page': self,
				'command2': True,
				'project': self.project}
		self.widget.signal_command.emit(operation, args)

	def __signal_from_subtab_2019(self, what, args):
		raise NotImplementedError('signal_from_subtab_2019')

	def _command_delegator(self, what, args):
		self._log.debug(what)
		if 'tm' in args:
			print '_command_delegator {0:.3f} sec: {1}, {2}'.format(time.time()-tm, what, args)

		if what in ('jump_to', 'jump_to2'):
			self.widget.signal_command.emit(what, args)
		elif what=='reloadPage':
			self.reloadGrid(**args)
		elif what=='rename_shots':
			import qshot.sm.gui.shotform_scratch as details_scratch
			details_scratch.rename_shots(self)
		elif what=='move_shots':
			import qshot.sm.gui.shotform_scratch as details_scratch
			details_scratch.move_shots(self)
		elif what == 'open_dir':
			self.cmd_open_dir(args)

		elif what == 'open_dir_2018':
			entities = args.pop('entities', self.selectedEntities())
			if not entities:
				self.app18.gui.show_warning('Nothing selected.')
				return
			self.app18.gui.open_dir(entities, **args)

		elif what == 'open_dir_signalBanana':
			self.cmd_open_dir(args)

		elif what == 'reload_subtab':
			if hasattr(self, 'PARENT_DETAILS_PAGE'):
				# hack, if this is called from SHotForm grid
				self.PARENT_DETAILS_PAGE.DADDY.sub_tabs\
					.tabs[args['tab']].reloadGridFromPage('reload_subtab')
			else:
				self.GUI.sub_tabs.tabs[args['tab']].reloadGridFromPage('reload_subtab')

		elif what == 'play':
			self.cmd_play(**args)

		elif what=='copyUrl':
			rv = self.cmd_play(slectedOnly=True, do_play=False)

			rv_session = rv.playlist.get_input(rvpush=False)
			import urllib
			url = 'rvlink://%s' % urllib.quote('-l -play ' +  rv_session)

			#rvlink = ('rvlink:// -play ' + rv_session).encode('hex')
			# 'rvlink://-l%20-play%20S%3A%5Cpipeline%5Cqshot_storage2%5Canimando%5Crv%5Crv_jo%5C2018-09-21%5C17%5C347162e1-bdb0-11e8-8022-1860247dfd52.rv'
			# ('rvlink:// -play ' + rv_session).encode('hex')
			# rvlink://72766c696e6b3a5c5c202d706c617920533a5c706970656c696e655c7173686f745f73746f72616765325c616e696d616e646f5c72765c72765f6a6f5c323031382d30392d32315c31375c33343731363265312d626462302d313165382d383032322d3138363032343764666435322e7276
			clipboard = QtGui.QApplication.clipboard()
			clipboard.setText(url)

		elif what in ('save_multiple', 'save_multiple_sep2014',
		               'save_multiple_jan2017', 'gridSave2018', c.grSave_saveTask):
			return entity_grid_save_refactor.PAGE_command_delegator(self, what, args)

		elif what == 'create_xsheet':
			import qshot.entities.shot.page.shot_actions as ac
			ac.create_xsheets(self, args)

		elif what == 'show_qtake__selected_shot':
			slected = self.get_selected_entities()
			if slected:
				shot = slected[0]
				what_was_passed = 'selected shot'
			elif self.ENTITY_LIST2:
				shot = self.ENTITY_LIST2[0]
				what_was_passed = 'first in list'
			else:
				shot = None
				what_was_passed = 'nada'
			args.update({'shot_record': shot, 'hello': 'sd203',
						 'what_was_passed':what_was_passed})
			self.widget.signal_command.emit('show_qtake', args)

		elif what == 'take_created':
			import qshot.entities.shot.page.shot_actions as ac
			ac.on_take_created(self, args['take'])

		elif what in (c.THUMBNAIL_SCREENGRAB, c.GALLERY_SCREENGRAB, c.PASTE_IMAGE):
			self.addImage(what, **args)

		elif what=='updateStatusColumn':
			raise DeprecationWarning('hakketasks')
			import qshot.entities.hakketasks.page.hakketasks_cell as cell
			cell.updateStatusColumn(self, **args)
			self.reloadPanel('Task')

		elif what == 'push_priority_to_tasks':
			import qshot.api.task as api_task
			api_task.push_priority_to_tasks(self.get_selected_entities())
			self.sub_tabs.tabs['Task'].reloadShitHack()

		elif what == 'push_priority_to_shots':
			import qshot.api.shot as api_shot
			api_shot.push_priority_to_shots(self.get_selected_entities())
			for x in ('Shot','Task'):
				try:
					self.sub_tabs.tabs[x].reloadShitHack()
				except:
					pass # yes, really

		elif what == 'addCustomColumn':
			if self.page_type=='Shot':
				import qshot.gui.create_entities as cr
				gui = cr.show_dialog(self.widget, self.app18, 'ColumnSchema',
				                     project = self.projectname,
				                     entityData={'link_type': self.pageType})
			else:
				self.app18.gui.show_warning(("Custom columns have only been implemented"
				                             " for shots\nCan't do much here. Sorry, dude"))
				return

		else:
			"""2.6

			# suckbug:
			# Signals emitted from subtabs arent sent up to MainWindow.
			# Not sure if we won't get double calls in places, if we just fix it,
			# so only do it for stuff we really need
			if self.GUI.isSubTab():
				if what in ('copyLink','popupMessage','import_take','set_task_value'):
					mainWindow = self.config_global['mainwindow_instance']
					mainWindow._command_delegator(what, args)
				else:
					qshot.RAISE_HELL("Cannot pass signal '%s' up to mainWindow" % what)

			"""
			self.app18.window._command_delegator(what, args)

	def appCommand(self, what, args):
		args['page'] = self
		self.app18.app_command(what, args)

	def showAppMessage(self, level, title, message):
		self.app18.app_command(c.signal_showAppMessage,
		                     {'level':level, 'title':title, 'message':message})

	def copyLink(self, slectedOnly=False):
		if slectedOnly:
			ids = [x['id'] for x in self.get_selected_entities()]
		else:
			ids = [x['id'] for x in self.ENTITY_LIST2]
		try:
			project_id = self.project['id']
		except:
			project_id = 0
		text = 'qshot://%s:%i/%s' % (self.page_type, project_id, '-'.join(map(str, ids)))

		#try:
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(text)
		return text

	def addImage(self, operation, paths=None): # perhaps move to app
		self._log.info(u"EntityPage.addImage(what='%s', paths=%s)" % (operation, operation))
		selected = self.pageGrid.view3().getSelected() or [None] ## self.selectedEntities()
		if operation in (c.THUMBNAIL_SCREENGRAB, c.GALLERY_SCREENGRAB):
			import qshot.qt.tank.screen_grab as tankthumb
			# hack alert!
			#if self.page_type in ('Shot','Sequence','Version','Project'):
				# thumbnailRatio
			if str(self.config_page.gridConfig.get('thumbnailRatio',0)).startswith('1.7'):
				ratio = '16:9'
			else:
				ratio = '1:1'
			dlg = tankthumb.ScreenGrabDialog(self.widget, aspectRatio=ratio)
			#dlg.grabbedImages.connect(
			#    lambda x: self._command_delegator('gallery_screengrab', {'paths': x}))
			def callback(sel, images):
				self._on_received_drop(None, sel, images[-1])
			dlg.grabbedImages.connect(lambda images, sel=selected[0]: callback(sel, images))
			dlg.capture()
			dlg.exec_()

		elif operation in ('addImage-dragDrophack',):# DEPRECATE!
			self._on_received_drop(None, selected[0], paths)

		elif operation==c.PASTE_IMAGE:
			paths = []
			mimedata = QtGui.QApplication.clipboard().mimeData()
			if mimedata.hasImage():
				paths = (Path().tempdir() / 'qshot_pasted_images/img.png').append_date(now=True)
				image = QtGui.QApplication.clipboard().image()
				image.save(paths)
			elif mimedata.hasUrls():
				paths = [url.toLocalFile() for url in mimedata.urls()]
				#self._on_received_drop(None, selected[0], paths)
			else:
				self.app18.gui.show_warning('No image found in memory')
				return

			# Add the image to Qshot. This just uses the same code as the drag'n drop
			# functionality. A bit ugly, but gets the job done
			self._on_received_drop(None, selected[0], paths)

	def cmd_thumbnail_command(self, operation):
		self._log.info('Thumbnail command: %s' % operation)
		entities = self.selectedEntities()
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
			rows = self.pageGrid.views.currentView.getSelected()

		if not rows:
			self.showAppMessage('warn', '', 'Nothing selected.')
			return

		if len(rows) > 10 and not self.app18.gui.show_question(
			'Are you sure you want to open %i folders?' % len(rows),
			'Lots of folders'):
			return

		entities = [x.sourcedata for x in rows]
		self.app18.gui.open_dir(entities)

	def cmd_create(self):
		self._log.debug('')
		def callback(records):
			self._log.debug('After save callback')
			if self.page_type in ('Asset', 'Shot', 'Sequence'):
				# Updating grid not supported on progressively loaded pages yet
				new_ids = [r['id'] for r in records]
				# Just reloading won't work in some cases, so make a new filter whereby we
				# load all currently loaded rows, plus the entity that was just created
				load_ids = [x['id'] for x in self.ENTITY_LIST2]
				load_ids.extend(new_ids)
				self.loadManager.gigaLoad(filters = {'conditions': {'conditions': [['id', 'is', load_ids]],
					                                    'operator': 'and'},
					                     'operator': 'and'},
					                  caller = 'cmd_create',
					                  select_rows = new_ids,
					                  emit_selection_changed = True)
			else:
				cond = {
					'conditions': {
					    'conditions': [['id', 'is', [x['id'] for x in records]]],
					    'operator': 'and'}}
				self.loadManager.gigaLoad(cond, injectRows2018=True)

				if self.page_type == 'Asset':
					# stupid hack
					import qshot.entities.asset.page.asset_columns as asscol
					asscol.refresh_sidebar_after_adding_new_asset_type(self)

		import qshot.gui.create_entities as cr
		gui = cr.show_dialog(self.widget, self.app18, self.page_type,
				             project=self.projectname)
		gui.after_save.connect(callback)
		self._pageWindows.setdefault('createEntity',[])
		self._pageWindows['createEntity'].append(gui)

	def set_focus_searchfield(self):
		self._log.debug('')
		self.GUI.page_layout.sidebarParent.search_lineedit_UGLY.setFocus(selectContents=True)

	selectedEntities = get_selected_entities

	def notePanel(self, lazy=False):
		if lazy:
			warnings.warn('notePanel lazy not implemented')
		if self.rightPane:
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

	def noteApp(self, lazy=False):
		panel = self.notePanel()
		if 'LazyWidget' not in str(panel):
			return getattr(panel, 'NoteApp', None)

	def _debug_info(self, detailed=True):
		errlog = {'# pageType':    self.page_type,
				  '# projectname': self.projectname,
				  '# is_subtab':   self.GUI.isSubTab(),
				  '# is_subtab':   self.GUI.isFormTab()}
		if detailed:
			errlog.update({'# current_filters': self.pageGrid._current_filters,
						   '# entitylist': [x.get('ID') for x in self.pageGrid.ENTITY_LIST2],
						   '# selected': [x['id'] for x in self.selectedEntities()]})
		return errlog

class PageConfig(sdict):
	_pageTypeSpecific = {
	    'has_sidebar':     'Task Shot Asset Cut Movie Note Playlist Project Take Version'.split(' '),

	    'has_subtabs':     ('Task Shot Asset Assetfile Computer Movie Note Playlist '
	                        'Project PublishFile Sequence Task Version').split(' '),


	    c.HAS_NOTES:       ['Asset', 'Sequence', 'Shot', 'Take', 'Version', 'Task', 'Note', 'Assetfile'], # 'Scene', 'Playlist', 'Cut', 'Movie',
	    'auto_load':       ('Asset Computer Config Note Project PublishEvent Candidate'
	                        ' PublishFile Qube Render Sequence Smcuts Task User').split(' '),
	    'has_movie':       ['Movie', 'Cut', 'Task'],
	    'has_text_search': ['Project', 'Asset', 'Shot', 'Task', 'Note', 'Version', 'Ticket'],
	    'has_add_entity':  ['Shot', 'User','Asset','Sequence','Take', 'Task'],
	    'has_edit_entity': ['Take'],
	    'has_open_dir':    ['Asset','Sequence','Take','Shot','Version'],
	    'has_tabs':        ['Shot'],
	    'has_retire':      ['Asset', 'Shot', 'Version', 'Task','Take'],
	    'has_editMenu':    ['Shot'],
	    #'has_gallery': ['Project', 'Asset', 'Sequence', 'Shot', 'Take'],
	    'grid': {
	        'enableDragXXX': ['Asset', 'Assetfile', 'Version', 'Shot', 'Note', 'Movie', 'Take'],
	        'acceptDropXXX': ['Asset', 'Assetfile','Sequence','Shot', 'Movie', 'Project', 'User'],
	        'thumbnailRatio': {
	            'default': 1,
	            'Project': 1.7777777,
	            'PublishEvent': 1.7777777,
	            'PublishFile': 1.7777777,
	            'Shot': 1.7777777,
	            'Scene': 1.7777777,
	            'Sequence': 1.7777777,
	            'Version': 1.7777777,
	            'Take': 1.7777777,
	            'Movie': 1.7777777,
	            'Cut': 1.7777777}
	    }
	}
	_hideInSubtabs = [k for k in _pageTypeSpecific.keys() if k not in ('has_retire','has_editMenu')]
	_defaultValues = {
	    'sidebar_width': 280,
	}
	#_log = _loggers.register_logger(_LOGNAME+'.PageConfig')

	def __init__(self, owner, config_page_passed, subTab,
		         gridConfig, config_global, config_overrides, pageArguments=None):
		if config_page_passed:
			# Why exactly aren't we allowing this? Are we using kwargs?
			qshot.RAISE_HELL('config_page_passed')
		del(config_page_passed)

		# Just grab some shit from parent page
		self.page_type = owner.page_type
		self.project = owner.project
		self.projectname = owner.projectname
		self.objectName2018 = owner.objectName2018
		self.config_global = owner.config_global

		pageArguments2 = {}
		pageArguments_novalue = {}
		for k, v in pageArguments.items():
			if v is None:
				pageArguments[k] = pageArguments.pop(k)
			else:
				pageArguments2[k] = v

		self.classes = config_overrides.get('classes', {})
		self.is_subtab = subTab

		pageConfig = config_overrides.get('pageConfig2017', {})
		self._getGridConfig(pageConfig, config_overrides, owner, gridConfig)
		del(owner, config_overrides, subTab, gridConfig)

		for k, v in pageArguments2.items():
			self[k] = v

		for k, v in pageConfig.items():
			if k not in self:
				self[k] = v

		# Apply entity_type specific overrides
		for k, types in self._pageTypeSpecific.items():
			if k not in self:
				override = pageArguments.pop(k, None)
				if override is None:
					self[k] = self.page_type in types
				else:
					self[k] = override

		for k, v in self._defaultValues.items():
			if k not in self:
				self[k] = v

		for k in pageArguments_novalue:
			if k not in self:
				raise Exception(k)
		del(pageArguments_novalue)

		self.setLoadLimit()

	def _getGridConfig(self, pageConfig, config_overrides, owner, gridConfig):
		if gridConfig:
			gridConfig # breakpoint 2018-09-11
		if 'gridConfig' in pageConfig:
			qshot.RAISE_HELL("'gridConfig' in pageConfig")
		if 'gridConfig' in config_overrides:
			qshot.RAISE_HELL('old gridConfig')

		self.gridConfig = PageGridConfig(**config_overrides.get('gridConfig2017', {}))
		self.gridConfig['gridConfig-HELLO'] = 'kedoe2'
		# Try to get rid of old trash:
		self.gridConfig['config_global-DISABLED!'] = owner.config_global
		self.gridConfig['config_page-DISABLED!'] = self

		if gridConfig:
			self.gridConfig.update(gridConfig)

		#	def __init__(self,
		#         initialView = '',
		#         junior = False,
        #
	    #         overrideSavedGrouping = False, # grouping branch only
	    #         defaultGrouping = None,
        #
	    #         sort2016 = None,
	    #         defaultSorting = None,
        #
		#         colors = None, # not implemented
	    #         dark = True,
	    #         focusShit = True,
		#         thumbnailRatio = 1,
	    #         addCustomColumns = False,
        #
		#         lazy = False,
	    #         objectName2018 = '',
	    #         logName = '',
	    #         **swallow
		#         ):
		grid = self._pageTypeSpecific['grid']
		self._setGridConfig('instaLoadThumbnails', self.is_subtab)
		self._setGridConfig('enableDragXXX', self.page_type in grid['enableDragXXX'], True)
		self._setGridConfig('acceptDropXXX', self.page_type in grid['acceptDropXXX'], True)
		self._setGridConfig('thumbnailRatio', grid['thumbnailRatio'].get(self.page_type, 1), False)

	def _setGridConfig(self, key, value, warnIfSet=False):
		if key in self.gridConfig:
			if warnIfSet:
				key # breakpoint 2018-09-11
		else:
			if key=='thumbnailRatio' and value is False:
				qshot.RAISE_HELL('thumbnailRatio')
				value = 1
			self.gridConfig[key] = value

	def setLoadLimit(self, limit=None):
		if limit is not None:
			self.loadRowLimit = limit
		elif self.page_type == 'Task':
			self.loadRowLimit = 666
		else:
			self.loadRowLimit = None

	def copy(self):
		# fuckit
		return self.__dict__.copy()

class PageGridConfig(sdict):
	pass


# From 2.7- right pane is kind'a broken in 3.0 at the moment, so leave this
# here and see if we'll need it
def __onSwitchTabsRight(self, tabnum):
	activeTab = self.sidebar_right_tabwidget.currentWidget()
	selected = self.get_selected_entities(quiet=True)
	className = activeTab.__class__.__name__
	if className == 'NoteWidget':
		if selected:
			# stupid ugly hack shit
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


def __currentMainTab(self, errors='ignore'):
	if hasattr(self, 'PARENT_DETAILS_PAGE'):
		return self.PARENT_DETAILS_PAGE.DADDY.currentMainTab()
	if not self.GUI.hasMainTabs():
		if errors=='ignore':
			return self
		else:
			print('This page has no mainTabs')
		if errors=='strict':
			raise qshot.exc.UserError('This page has no mainTabs')
	else:
		curr = self.page_layout.shitTab.currentIndex()
		if curr==0:
			return self
		else:
			return self.tab_details
