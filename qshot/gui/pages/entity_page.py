__all__ = [ 'EntityPage' , 'LoadManager' , 'EntityPage_mainWidget' ]
Q2 = False
Q3 = True

import sys, os, time
import datetime as dt
ttm = time.time

import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)
_time_load = _loggers._time_load

from qshot.qt import QtCore, QtGui
Qt, pyqtSignal = QtCore.Qt, QtCore.pyqtSignal

import qshot
import qshot.config_tasks
import qshot.lib.helpers as h
import qshot.qt.qthelpers as qth
from qshot.qt.color import Color2
import qshot.configg.gui as gui_config
import qshot.qgrid.controller
import qshot.gui.menus
import qshot.gui.toolbar3 as toolbar
import qshot.qt.widgets.stateful
from qshot.lib.qpath import Path
import qshot.config as CONFIG
import qshot.configg.gui as CONFIG2
import qshot.icons2 as qicons
import qshot.api.cache as api_cache
import qshot.gui.pages.entity_grid as entity_grid
import qshot.gui.pages.entity_grid_load as entity_grid_load
import qshot.gui.pages._stuff as _stuff
import qshot.gui.pages.entity_page_gui as entity_page_gui
import qshot.gui.pages.entity_page_SCRATCH as SCRATCH
LABELS = False

if 'qshot-dev' in __file__:
	RELOAD = reload
else:
	RELOAD = lambda x: x


class LoadObject(object):
	def __init__(self,
	             filters=None,
	             clear = False,
	             force = False,
	             inject = None,
	             maintain_selection = True,
	             clear_subtabs = True,
	             caller = '',
	             select_rows = None,
	             emit_selection_changed = False,
	             #SECRET_ARGUMENT = '',
	             #MEGALOAD = None,
	             limit = None):
		args = locals().copy();del(args['self'])
		self.__dict__ = args

	def do_query_ding_dong(self, what, **kwargs):
		print 'ding dong DO QUERY', what

	def	did_query_ding_dong(self, what, **kwargs):
		print 'ding dong DID QUERY'

	def grid_got_thing(self, what, *args, **kwargs):
		print 'ding dong grid_got_thing'




class LoadManager(object):
	__log    = _loggers.register_logger(_LOGNAME+'.LoadManager')
	_loadlog = _loggers.LOADLOG
	_loadlog2= _loggers.LOADLOG2
	LOADS = {}

	def __init__(self, page):
		self.page = page
		self.PAGEDADDY = page
		self.pageConfig = self.page.config_page
		self.globalConfig = self.page.config_global

	@property
	def grid(self):
		return self.page.GRID

	@property
	def gridLoader(self):
		isinstance(self.page.GRID.LOADER, entity_grid_load.GridLoader)
		return self.page.GRID.LOADER

	def setLoadId(self, what):
		now = dt.datetime.now()
		self.loadId = '%s/%s/%s ' % (self.pageConfig.page_type, what,
		                             now.strftime('%H:%M:%S.%f'))

		self.LOADS[self.loadId] = {'date': now,
		                           'time': time.time()}
		mainWindow = self.globalConfig.get('mainwindow_instance',
		                                   self.page.widget.topLevelWidget())
		windowTitle = mainWindow.windowTitle().split(' #')[0]
		mainWindow.setWindowTitle(windowTitle+' # '+self.loadId)
		#QtGui.QApplication.processEvents()


	def megaLoad(self, *args, **kwargs):
		h = self.page.CONTROLLER.VIEW.header()
		h.setStyleSheet('color:grey')
		self.setLoadId('main')
		self.page.CONTROLLER.VIEW.LOADING_SHABABAB  = True
		self.page.widget.signal_command.emit('megaLoad', {'id': self.loadId})
		if self.pageConfig.page_type=='Note':
			# hackbang, should happen in derrived class
			import qshot.entities.note.page.note_page_scratch as skratsj
			skratsj.load(self.page, *args, **kwargs)
			h.setStyleSheet('')
			return

		self.load(MEGALOAD=self.loadId, *args, **kwargs)
		h.setStyleSheet('')

	def load(self, filters=None, clear=True, force=False, inject=None,
	         caller='', LOAD_ID=None, MEGALOAD=None, SECRET_ARGUMENT='', **swallow):
		self._loadlog2("%s.load() - caller: %s" % (self.__class__.__name__, caller))
		caller += 'EntityPage.load > '
		if LOAD_ID:
			print Exception('LOAD_ID')
		if SECRET_ARGUMENT:
			print Exception('SECRET_ARGUMENT')
		if not MEGALOAD:
			print 'NOt MEGALOAD'

		if hasattr(self.page, 'step'):
			self.page.GRID.STEPSTEPSTEP = self.page.step
		filters = filters or self.page.getPageFilters('load')

		args = dict(filters=filters,
		            clear=clear,
		            force=force,
		            inject=inject,
		            caller=caller,
		            MEGALOAD = MEGALOAD,
		            SECRET_ARGUMENT = SECRET_ARGUMENT,
		            limit = self.pageConfig.loadRowLimit)

		import qshot.gui.pages.entity_grid_load as egl
		isinstance(self.page.GRID.LOADER, entity_grid_load.GridLoader)

		self.page.GRID.LOADER.load(filters,
		                           loadObject = LoadObject(args),
		                           clear=clear,
		                           force=force,
		                           inject=inject,
		                           caller=caller,
		                           MEGALOAD = MEGALOAD,
		                           SECRET_ARGUMENT = SECRET_ARGUMENT,
		                           limit = self.pageConfig.loadRowLimit)
		self.page.widget.setCursor(Qt.ArrowCursor)
		self._loadlog(self.__class__.__name__+".load() done")


	def reloadGrid(self, caller='',
	           loadRowLimit = None,
	           clear = False,
	           filters = None,
	           force_load = None, # decrepating
	           include_ids = None,
	           select_rows = None,
	           busyCursor = True,
	           emit_selection_changed = False,
	           SECRET_ARGUMENT = ''):
		args = locals().copy(); del(args['self'],args['loadRowLimit'])
		if loadRowLimit is not None:
			self.pageConfig.loadRowLimit = loadRowLimit
			args['limit'] = self.pageConfig.loadRowLimit

		self.page.widget.setCursor(Qt.BusyCursor)
		isinstance(self.page.GRID.LOADER, entity_grid_load.GridLoader)
		self.page.GRID.LOADER.reload(**args)
		self.page.widget.setCursor(Qt.ArrowCursor)

	def delayedLoadPanels(self, rows): # 3i93jd QuickScrub
		if isinstance(rows[0], list):
			rows = rows[0]
		self.page._after_grid_selection_changed_DATA(None, rows,
	                                       thisSuckerIsCalledByDetailsTab=True)

	def loadSubtabs(self, rows):
		self.__log.info('call load on subtabs')
		self._loadlog('call load on subtabs')
		if not rows:
			self.page.sub_tabs.clearTabs()
			return
		#if doMegaLoad:
		#	print 'loadSubtabs megaLoad
		self.setLoadId('loadSubtabs')
		#self.page.widget.signal_command.emit('megaLoad', {'id': self.loadId})

		print '---- subtabs load %s %s' % (self.pageConfig.page_type, self.loadId)

		if 'sourcedata' in rows[0]:
			rows = [r.sourcedata for r in rows]

		self.page.sub_tabs.clearTabs()
		self.page.sub_tabs.load(rows,
		                        self.page.projectname, seqname='', what='')

		try:
			self.page.sidePanel.load(rows)
		except:
			pass

	def loadNotes(self, sourcedata):
		# TODO: Better testing of whether it's visible
		import qshot.entities.note.note_sidepanel_scratch as note_sidepanel_scratch
		if CONFIG.debug['reload_notes']:
			reload(note_sidepanel_scratch)#
		if not sourcedata:
			self.page.notePanel().clearNotes()
##			note_sidepanel_scratch.PANEL_clear(self.page.notePanel())
			return

		self.__log.info('call load on NotePanel')
		self._loadlog('call load on NotePanel')
		if self.page.page_type == 'Task':
			print 'TaskPage note linked_entity HACK'
			sourcedata['linked_entity'] = {}
			if sourcedata['shot_id']:
				sourcedata['linked_entity'] = {
				    'entity_type': 'Shot',
				    'id': sourcedata['shot_id']}
			elif sourcedata['asset_id']:
				sourcedata['linked_entity'] = {
				    'entity_type': 'Asset',
				    'id': sourcedata['asset_id']}

		note_sidepanel_scratch.PANEL_load_notes(self.page.notePanel(),
		                                        self.page.page_type,
		                                        sourcedata)
	def loadCutInfo(self, sourcedata):
		self.__log.info('loadCutInfo')
		self._loadlog('loadCutInfo')
		if 'cutInfo' in  self.page.panels:
			self.page.panels['cutInfo'].load(sourcedata)# 2.37 load refactor

	def loadMoviePanel(self, sourcedata):
		self.__log.info('loadMoviePanel')
		self._loadlog('loadMoviePanel')
		self.page.panels['movieView'].load(sourcedata)# 2.37 load refactor

	def loadWhatever(self, sourcedata):
		pass





##	def onControllerLoaded(self, sourceData):
##		"""Called when Controller emits ``signal_dataLoaded`` - sets same data in
##		entityForm's gid, if it exists"""
##		# This is a goddamn mess - does some page/gui stuff, and some loading stuff.
##		# But we'll keep it all here in one place until we xcan clean it better
##
##		# Receiving sourceData from Grid, which is just list, not queryresult.
##		# Need to use queryResult

	def onControllerLoaded(self, sourcedata):
		page = self.page
		if page.GUI.mainTabs.get('entityForm'):
			page.GUI.mainTabs['entityForm']._load_shot_grid(page.ENTITY_LIST2,
			                                                page.GRID.LOADER._current_filters)

_DEFAULT_CLASSES = {
    'GridContextMenuX': qshot.gui.menus.ViewContextMenu,
    'GridContextMenuX_module': qshot.gui.menus,
}



class EntityPage(object):
	__log = _loggers.register_logger(_LOGNAME+'.EntityPage')
	_loadlog = _loggers.LOADLOG
	_loadlog2 = _loggers.LOADLOG2

	_config_overrides = {}
	#_defaults = {}
	_column_config = None
##	_PAGE_IDS = {}
	_loadManagerClass = LoadManager
	_guiClass = entity_page_gui.EntityPage_Gui
	_PAGES_BY_NAMES = {}

	def __init__(self, parent,
	             project = None,
	             projectname = '',
	             app_id = None,
	             beta = None,
	             config_page = None,
	             config_global = None,
	             initialView = '',
	             pageObjectName = '',
	             parentPage = None, # PARENT GRID HACK
	             select_initial_entity = None,
	             is_subtab = False,
	             gridConfig = None,
	             objectName = '',
	             **swallow):
		tm = ttm()
		self.__log.info('-----------------------------------------')
		self.__log.info('%s.__init__()' % self.__class__.__name__)
		self.DICT = self.__dict__
##		self._PAGE_IDS[len(self._PAGE_IDS)] = self
##		self._PAGE_ID = len(self._PAGE_IDS)
		self._pageWindows = {}

		self._initialLoadDone = False
		if 'widget_name' in swallow:
			raise qshot.ArgumentError('widget_name')
		if objectName:
			objectName # breakpoint 2016-02-02
		if pageObjectName:
			self._NAME = pageObjectName # breakpoint 2016-02-02
			if self._NAME in self._PAGES_BY_NAMES:
				raise Exception('pageObjectName %s already registered') # breakpoint 2015-06-18
		elif project:
			#self._NAME_REALLY_REALLY = '%s-%s' % (projectname, self.page_type)
			self._NAME = '%s-%s' % (projectname, self.page_type)
			if self._NAME in self._PAGES_BY_NAMES:
				print 'widget name %s already registered' # breakpoint 2016-02-02
			else:
				self._PAGES_BY_NAMES[self._NAME] = self
		else:
			self._NAME = 'x-%s' % (self.page_type)

		self._app_id = app_id or config_global['app_id']
		self.project = project
		self.projectname = projectname
		self._is_loading = False
		self._parentPage = parentPage

		self.args = locals().copy()
		del(self.args['self'], self.args['projectname'])

		# ----------------------------------------------------------------------
		# this is passed to all children
		self.config_global = config_global
		self.config_page = PageConfig(self, config_page, initialView, is_subtab,
		                              gridConfig, config_global, self._config_overrides)
		self.loadManager  = self._loadManagerClass(self)

		# ----------------------------------------------------------------------

		self.widget = _stuff.EntityPage_mainWidget(parent, self)
		self.widget.setContentsMargins(1,1,0,1) # ltrb
		self.widget.daddy = self

		# will be set to True when page contents are built, upon selecting the page
		self._built = False
		_loggers.timing('Built', 'Init page %s' % self.page_type, tm)


	def build(self):
		self.GUI = self._guiClass(self)
		self.GUI.build()
		self.GRID = self.GUI.GRID
		self.CONTROLLER = self.GUI.CONTROLLER
		self.toolBar = self.GUI.toolBar
		self.sub_tabs = self.GUI.sub_tabs
		self.sidePanel = self.GUI.sidePanel
		self.sidebar = self.GUI.sidebar
		self.details = self.GUI.details
		self.panels = self.GUI.panels
		self._init_slots_after_build()
		self._afterBuild()
		self._built = True
		self.wrapper = Wrapper(self)

	def _debug_info(self):
		self

	def _afterBuild(self):
		# this belongs on gui class, but keep one here to make subclassing easier
		pass


	def sourceDataX(self, grid=None):
		id_grid = id(self.ENTITY_LIST2)
		id_page = id(self.GRID.ENTITY_LIST2)
		id_cont = id(self.CONTROLLER.DATA.sourceData)
		self.CONTROLLER.sourceData
		if not id_grid == id_page and id_page is id_cont:
			print 'sourcedata mismatch'
		if grid:
			return self.GRID.ENTITY_LIST2
		return self.ENTITY_LIST2


	def objectName(self):
		return self._NAME


	def allThemPanels(self):
		panels = {}
		if self.notePanel():
			panels['Note'] = self.notePanel()
		if self.sidebar:
			panels['sideBar'] = self.sidebar
		if self.GUI.sidePanel:
			panels['sideBar_right_tabWidget'] = self.GUI.sidePanel.tabs
			panels.update(self.GUI.sidePanel.tabs)
##			if self.GUI.sidePanel.m:
##				panels['Movie'] = self.panels['movieView']
##		if hasattr(self, 'cutInfoPanel'):
##			panels['cutInfo'] = self.panels['cutInfo']
		if self.GUI.sub_tabs:
			panels['subTabs'] = self.GUI.sub_tabs
			panels.update(self.GUI.sub_tabs.tabs)
		if self.GUI.tab_details:
			panels['tab_details'] = self.GUI.tab_details

	def __signal(): pass

	def _init_slots_after_build(self):
		self.__log.debug('')
		# connect to contextMenu signal on view

		if hasattr(self, 'CONTROLLER'):
			# todo 2.0: move to subpage
			for view in self.CONTROLLER.views.views():
				view.showingContextMenu.connect(
				    lambda *x: self._on_show_contextmenu(*x))

				#for view in self.CONTROLLER.views.views():
				if hasattr(view, 'showingTaskMenu'):
					view.showingTaskMenu.connect(
				    lambda *x: self._on_show_taskmenu(*x))

			self.CONTROLLER.signal_dataLoaded.connect(
			    lambda *x: self.widget.signal_data_loaded.emit(*x))

			self.CONTROLLER.signal_reload_no_limit_for_fucks_sake.connect(
			    lambda *x: self.reloadGrid('Controller.signal_reload_no_limit_for_fucks_sake',
			                               loadRowLimit=0))

			# selection changed signals:
			# controller.selectionChanged routes all selectionChanged from grids
			# through one signal. Passes view and list of a selection dicts
			if CONFIG.EMIT_DATA:
				self.CONTROLLER.signal_selectionChanged_DATA.connect(
				    lambda *x: self._on_grid_selection_changed_DATA(*x))
				self.CONTROLLER.signal_selectionChanged_DATA.connect(
				    lambda *x: self.widget.signal_view_selection_changed_DATA.emit(self, *x))
				self.CONTROLLER.signal_afterSelectionChanged_DATA.connect(
				    lambda *x: self.widget.signal_after_view_selection_changed_DATA.emit(self, *x))
			if CONFIG.EMIT_INDEXES:
				self.CONTROLLER.signal_selectionChanged_INDEXES.connect(
				    lambda *x: self.widget.signal_view_selection_changed_INDEXES.emit(self, *x))

			if qshot.SIGCMD_FROM_VIEW:
				self.CONTROLLER.signal_command_view.connect(
				    lambda *x: self._command_delegator(*x))

			self.CONTROLLER.signal_doubleClick.connect(self.widget.signal_view_doubleclicked)

			# selection changed slots in this class
			if CONFIG.EMIT_DATA:
				self.CONTROLLER.signal_afterSelectionChanged_DATA.connect(
				    self._after_grid_selection_changed_DATA)

			self.CONTROLLER.signal_afterSelectionChanged_delayed.connect(
			    self._after_grid_selection_changed_DATA)

			self.CONTROLLER.signal_doubleClick.connect(self.on_double_clicked)

		self.widget._sig_recv_detailpage_save_new.connect(
		    self.GRID.INJECT_NEW_PROJECT_LALALA)
		self.widget._sig_recv_detailpage_updated.connect(
		    self.GRID.INJECT_PROJECT_CHANGES_LALALA)

		if self.sidebar:
			self.sidebar.sidebar_filters_changed.connect(
			    lambda: self._on_sidebar_filters_changed())

		if hasattr(self.sidebar, 'fill_seqlist'):
			# used by Shot, Version, Task, Take etc
			self.widget.signal_got_sequence_list.connect(self.sidebar.fill_seqlist)

		self.views().gridView.receivedDropShit.connect(self._on_received_drop)
		self.views().boxView.receivedDropShit.connect(self._on_received_drop)

		if hasattr(self, '_mixin__init_slots_after_build'):
			# PlaybackMixin._mixin__init_slots_after_build()
			self._mixin__init_slots_after_build()


	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------
	def isSubTab(self):
		return hasattr(self, 'HACKSHIT_EntityTab')

	def subTabParent(self):
		if not self.isSubTab():
			return
		return self.HACKSHIT_EntityTabWidget_Page


	def __currentMainTab(self, errors='ignore'):
		if hasattr(self, 'PARENT_DETAILS_PAGE'):
			return self.PARENT_DETAILS_PAGE.DADDY.currentMainTab()
		if not self.hasMainTabs():
			if errors=='ignore':
				return self
			else:
				print('This page has no mainTabs')
			if errors=='strict':
				raise qshot.UserError('This page has no mainTabs')
		else:
			curr = self.page_layout.shitTab.currentIndex()
			if curr==0:
				return self
			else:
				return self.tab_details

	def __detailsTabActive(self):
		if hasattr(self, 'PARENT_DETAILS_PAGE'):
			return self.PARENT_DETAILS_PAGE.DADDY.detailsTabActive()
		if hasattr(self, 'tab_details'):
			return self.currentMainTab(errors='ignore') is self.tab_details
		return False

	def __detailsTab(self):
		if hasattr(self, '_parentPage'):
			return self
		if self.hasMainTabs():
			return self.tab_details
	def __setObjectName(self, project, projectname, widget_name): # FROM 2.5
		if project:
			self._NAME = '%s-%s' % (projectname, self.page_type)
		else:
			self._NAME = 'x-%s' % (self.page_type)
		#if widget_name:
		#	print 'widget_name passed',widget_name

		if self._NAME in self._PAGES_BY_NAMES:
			print 'widget name %s already registered'
		else:
			self._PAGES_BY_NAMES[self._NAME] = self

	def objectName(self):
		return self._NAME


	def __data():pass


	def load(self, filters=None, clear=True, force=False, inject=None,
	         caller='', LOAD_ID=None):
		raise Exception('DONT CALL THIS METHOD')

	def reloadGrid (self, *args, **kwargs):
		self.loadManager.reloadGrid(*args, **kwargs)

	def loadGrid (self, *args, **kwargs):
		self.loadManager.megaLoad(*args, **kwargs)

	def reloadPanel(self, pageType, force=False):
		"Do a reload of any right side or bottom panel. Not fully implemented yet"""
		print "self.GUI.sub_tabs.reloadPanel(pageType)"

	@property
	def ENTITY_LIST2(self):
		return self.GRID.ENTITY_LIST2


	def length(self, entity_list=None):
		if Q2:
			return len(self.GRID.ENTITY_LIST2)
		else:
			entity_list = entity_list or self.ENTITY_LIST2
			if isinstance(entity_list, list):
				return len(entity_list)
			else:
				return len(entity_list._raw) # query iter


	def iter(self, entity_list=None):
		entity_list = entity_list or self.ENTITY_LIST2
		if isinstance(entity_list, list):
			return iter(entity_list)
		else:
			return iter(entity_list._raw) # query iter


	def onControllerLoaded(self, sourceData):
		"""Called when Controller emits ``signal_dataLoaded`` - sets same data in
		entityForm's gid, if it exists"""
		# Receiving sourceData from Grid, which is just list, not queryresult.
		# Need to use queryResult
		self._loadlog('')

		self.loadManager.onControllerLoaded(sourceData)
		if self.GUI.hasMainTabs():
			try:
				self.GUI.tab_details._load_shot_grid
			except: # TypeError
				# probably not built yet
				return
			self.GUI.tab_details._load_shot_grid(self.ENTITY_LIST2,
			                                     self.GRID.LOADER._current_filters)
		if self.toolBar:
			self.toolBar.gridLoaded(sourceData)



	def clearSubtabs(self):
		# this only affects bottom subtabs, or what?
		self.__log.debug('')
		if self.GUI.sub_tabs:
			self.GUI.sub_tabs.clearTabs()
		if self.GUI.detailsTabActive() and self.gui.isMainTab():
			self.GUI.detailsTab().clear()
			self.GUI.detailsTab().clearGrid()

	def reloadSubtabs(self):
		# Cheap hack
		v = self.GRID.view2()
		rows = self.ENTITY_LIST2
		self._after_grid_selection_changed_DATA(v, rows)


	def getPageFilters(self, caller='?'):
		self.__log.debug('')
		self._loadlog('EntityPage.getPageFilters')
		caller += '/EntityPage.getPageFilters'
		if self.sidebar:
			return self.sidebar.getSidebarFilters(caller)
		elif hasattr(self.GUI.toolBar, 'get_filters'):
			return self.GUI.toolBar.get_filters(caller)

	def hasFilters(self):
		self._loadlog('EntityPage.hasFilters')
		if self.sidebar:
			return self.sidebar.getSidebarFilters('Page.hasFilters')
		elif hasattr(self.toolBar, 'get_filters'):
			return self.toolBar.get_filters('Page.hasFilters')





	def get_url_data(self, items=None):
		return {
		    'project': self.projectname,
		    'seqs': sorted(set([s.seqname for s in self.ENTITY_LIST2]))
		}


	def get_sequences(self, projectname, emit=True):
		'''Returns list of sequence names for current project.
		Used by Shot, Task, Version pages.
		Fills the sidebar seqlist'''
		return
		# Note: we end up here in a rather roundabout weay. Check the trace
		if not projectname:
			self.__log.debug('get_sequences > no projectname')
			return
		self.__log.debug('')
		tm = ttm()

		import qshot.reader2
		self.sequences = qshot.reader2.get_seqnames(projectname, status=True,
		                                            title=True, caller='Shotpage.get_sequences')

		message = 'Fetched %i sequences from db in %s seconds' % (len(self.sequences), round(ttm()-tm, 4))
		self.__log.critical(message)
		print message

		if emit:
			self.__log.debug("Page.get_sequences > emit got_sequences([%s])" \
			                 % len(self.sequences))
			self.widget.signal_got_sequence_list.emit(self.sequences)

		return self.sequences


	def get_info(self):
		if not hasattr(self, 'GRID') or not self.sourceDataX(True):
			return ''
		count_all = self.length()
		items = self.get_selected_entities()
		count_selected = len(items)

		what = self.page_type.lower()
		if count_all==0:
			text = ''
		elif items and count_all!=count_selected:
			text = '%i/%s %ss' % (count_selected, count_all, what)
		else:
			text = '%i %ss' % (count_all, what)
		self.__log.debug(text)
		return text


	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __save(): pass


	def set_task_value(self, args):
		"""Usually called from taskmenu"""
		self.__log.debug('')
		self.widget.setCursor(Qt.BusyCursor)
		import qshot.api.task as api_task
		tasks = api_task.create_or_update(args['step'],
		                                  args['entities'], **args['values'])
		tasks = [t.extract() for t in tasks]

		if tasks:
			self.GRID.inject_task(tasks, tasks[0]['step'],
			                      args['key'], args['value'])
		self.widget.setCursor(Qt.ArrowCursor)


	def set_task_multiple_values(self, column, step, entities, values):
		self.widget.setCursor(Qt.BusyCursor)
		assert isinstance(values, dict)

		for k, v in values.items():
			values[str(k)] = v

		import qshot.api.task as api_task
		api_task.create_or_update(column, step, entities, **values)

		self.reloadGrid('set_task_multiple_values', busyCursor=False)
		self.widget.setCursor(Qt.ArrowCursor)

	def __controller():pass

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def views(self): return self.CONTROLLER.views
	def view(self): return self.CONTROLLER.VIEW
	def data(self):
		data = self.CONTROLLER.DATA
		isinstance(data, qshot.qgrid.data.DisplayData)
		return data

	def model(self): return self.CONTROLLER.MODEL
	def columns(self): return self.CONTROLLER.COLUMNS
	def view2(self):
		return self.CONTROLLER.views.currentView


	def clear(self):
		'''Tells the ViewManager to clear all views belonging to page'''
		self.__log.debug('')

		if self._built:
			self.views().clear()
			self.view2().setCursor(Qt.ArrowCursor)

			if hasattr(self, 'clearSubtabs'):
				self.clearSubtabs()
			self.widget.signal_set_window_title.emit('CLEAR') # todo: not if subtab

			#detailsTab = self.GUI.detailsTab()
			if self.GUI.detailsTabActive() and self.GUI.detailsTab():
				self.GUI.detailsTab().clear()
				self.GUI.detailsTab().clearGrid()

	def __grid_rows_selected():pass

	# dont think this is used
##	def __new_rows(self, ids):
##		self.__log.debug('maintain selection: %s'%ids) # breakpoint 2015-09-11
##
##		indexes = []
##		view = self.view()
##		for index in view.getRows(indexes=True):
##			item = index.internalPointer()
##			if item.isGroupingRow:
##				continue
##			id = item.get('id')['value']
##			if id in ids:
##				indexes.append(index)
##		view.selectRows(indexes)

	def selectRows(self, entities, scrollTo=True):
		"""3.0 only - not tested with 2.5"""
		ids, codes = [],[]
		if isinstance(entities[0], (int,long)):
			ids = map(int, entities)
		elif isinstance(entities[0], basestring):
			codes = entities
		else:
			ids = [e['id'] for e in entities]

		self.__log.debug('selectRows: %s'%ids)
		indexes = []
		view = self.view()
		for index in view.getRows(indexes=True):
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


	def get_selected_entities(self, quiet=True): # refactored version, ugly one in Page
		self.__log.debug('')
		#tm = ttm()
		if not self.ENTITY_LIST2:
			if quiet:
				return []
			err = qshot.UserError('No %ss loaded' % self.page_type.lower())
			self.show_error(err)
			return []

		rows = self.view2().getSelected() # something selected signal
		return [row.sourcedata for row in rows]

	def selectedEntities(self):
		return self.get_selected_entities(quiet=True)

	def custom_filter(self):
		if hasattr(self, 'sidebar') and hasattr(self.sidebar, 'custom_search'):
			return self.sidebar.custom_search.text()

	def hide_rows(self, ids=None, selected=False):
		bar = self.sidebar
		if not bar or not hasattr(bar, 'customSearch'):
			return
		if ids:
			print 'hide_rows() sksdkjskjskjskjf'
		selected_ids =  [x['id'] for x in self.get_selected_entities()]
		unselected_ids = [x['id'] for x in self.ENTITY_LIST2\
		                  if x['id'] not in selected_ids]
		bar.customSearch.setVisible(True)
		#bar.customSearch.setVisible(False)
		if selected:
			bar.customSearch.lineEdit.setText('id:%s' % ','.join(map(str,unselected_ids)))
			bar.customSearch.checkBox.setText('Selected Hidden')
		else:
			bar.customSearch.lineEdit.setText('id:%s' % ','.join(map(str,selected_ids)))
			bar.customSearch.checkBox.setText('Show Selected Only')
##		bar.customSearch.show()
		bar.customSearch.checkBox.setChecked(True)
		bar.accordion_widget.setEnabled(False)
		bar._emit_filters_changed()

	def setUrl(self, url):
		bar = self.sidebar
		if not bar or not hasattr(bar, 'customSearch'):
			return
		bar.customSearch.checkBox.setVisible(True)
		bar.customSearch.lineEdit.setVisible(True)
		bar.customSearch.lineEdit.setText(url)
		bar.customSearch.checkBox.setChecked(True)
		bar.accordion_widget.setEnabled(False)
		bar._emit_filters_changed()

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __view_signals():pass


	def on_double_clicked(self, view, index):
		self.__log.debug('%i/%i' % (index.row(),index.column()))
		if not index.isValid():
			return # may be invalid if page has reloaded in the meantime
		if index.internalPointer().isGroupingRow:
			# if isCollapsed lalalal, oh and move this to grid
			view.collapse(index)
			return
		if hasattr(self, '_mixin__on_double_clicked'):
			self._mixin__on_double_clicked(view, index)

	def empty_filters(self, filters=None):
		filters = filters or self.sidebar.get_filters('empty_filters')
		for v in filters.values():
			if isinstance(v, dict) and 'conditions' in v:
				if v['conditions'] != []:
					return False
			elif v not in ('',None,[]):
				return False
		return True

	def _on_sidebar_filters_changed(self, caller=''):
		#self.__log.info('_on_sidebar_filters_changed (caller: %s)'%caller)
		self._loadlog("%s page _on_sidebar_filters_changed() - caller: %s" \
		              % (self.page_type, caller))
		caller += '/_on_sidebar_filters_changed'

		#caller += 'shot.Page._on_sidebar_filters_changed > '
		# Set self._is_loading to True, to avoid multiple loads. Use a timer to
		# reset this, in case something goes wrong.
		# TODO: This is used on task_sidebar AND shot_page, needs to be cleaned up a bit
		if self.page_type == 'Shot':
			if self._is_loading:
				return
			self._is_loading = True
			def self_loading_false():
				self._is_loading = False
			QtCore.QTimer.singleShot(1000, self_loading_false)

		if self.page_type in ('Take','Version','Movie')\
		   and not self.sidebar.hasFilters():
			# suddenly got this bug 2015-02-03
			self._loadlog('no filters - clear grid')
			self.clear()
			return

		filters = self.sidebar.getSidebarFilters('EntityPage._on_sidebar_filters_changed')

		if self.GUI.mainTabs.get('entityForm'):
			self.GUI.mainTabs['entityForm'].clear()
		if self.sub_tabs:
			self.sub_tabs.clearTabs()
		if self.notePanel():
			self.notePanel().clearNotes()

		if not filters or self.empty_filters(filters):
			#raise Exception('yeah okay, so that happened')
			if self.config_page['auto_load'] in (True,1):
				# Clean up this: supposed to show ALL assets etc on load
				# ie show everything when no filters
				# Shot Task Version NO.
				# Asset yes
				raise Exception('we not here')
				self._loadlog("no filters - show everything")
				self.load(filters=None, caller='_on_sidebar_filters_changed')
			else:
				self._loadlog('call views clear()')
				self.views().clear()
		else:
			self.loadManager.megaLoad(filters=filters,
			                          caller=caller)

		if self.page_type in ('Shot','Task'):
			self._is_loading = False

	def _on_show_contextmenu(self, menu):
		self.__log.debug('')

		#if hasattr(menu, 'signal_command'): # no no, already emitted from view
		#	menu.signal_command.connect(lambda *x: self._command_delegator(*x))

		if hasattr(menu, 'signal_set_task_value'):
			menu.signal_set_task_value.connect(
			    lambda *x: self.set_task_value(*x))
			menu.signal_set_task_multiple_values.connect(
			    lambda *x: self.set_task_multiple_values(*x))

		if hasattr(menu, 'signal__reload_data'):
			menu.signal__reload_data.connect(
			    lambda: self.reloadGrid(clear=True))

		if hasattr(menu, 'signal_show_message'):
			menu.signal_show_message.connect(
			    lambda *x: self.widget.signal_show_message.emit(*x))

		if hasattr(menu, 'show_panel'):
			menu.show_panel.connect(lambda x: self.widget.show_panel.emit(x)) # decr

		if hasattr(menu, 'show_error'):
			menu.show_error.connect(lambda t, m: self.show_error(m, t))

		if hasattr(menu, 'signal_refresh_thumbnails'):
			menu.signal_refresh_thumbnails.connect(self.cmd_refresh_thumbnails)
		if hasattr(menu, 'signal_thumbnail_command'):
			menu.signal_thumbnail_command.connect(self.cmd_thumbnail_command)

		if hasattr(self, '_mixin__on_show_contextmenu'):
			self._mixin__on_show_contextmenu(menu)

		if not qshot.SIGCMD_FROM_VIEW and hasattr(menu, 'signal_command'):
			menu.signal_command.connect(lambda *x: self._command_delegator(*x))


	def _on_grid_selection_changed_DATA(self, view, items):
		"""Called when Controller.signal_selectionChanged_DATA is emitted.
		Loads the DetailsTab if required, The same signal is picked up by
		MainWindow.on_view_selection_changed_DATA"""
		self.__log.debug('_on_grid_selection_changed_DATA start')
		sourceRows = [r.sourcedata for r in items if r.sourcedata]
		if self.GUI.details and self.GUI.details.isVisible()\
		  and self.page_type!='Project': # Project form has same name as newer Shot Details
			# This probably is never reached - project switching is done in
			# entity_scratch._after_grid_selection_changed_DATA, and should be done in project_page
			# Project form has same name as newer Shot Details
			# should do this in _after_grid_selection_changed()
			# if details loading loads more data from db
			# should do this in _after_grid_selection_changed() if details loading loads more data from db
			self.__log.debug('call self.GUI.details.set_values')
			self.GUI.details.set_values(sourceRows)
		if self.toolBar:
			self.toolBar.gridSelectionChanged(sourceRows)
		#if self.loadManager.loadSubtabs(sourceRows)


	def set_load_id(self):
		selected = self.get_selected_entities()
		if not selected:
			self.LOAD_ID = str(ttm())
			return
		selected = selected[0]
		page_or_tab = ['page','subtab'][self.GUI.sub_tabs is not None]
		self.LOAD_ID = '%s/%i(%s) %s/%s %s' % (self.config_page['page_type'],
		                                       self._PAGE_ID, page_or_tab,
		                                       selected['entity_type'],
		                                       selected['id'],
		                                       ttm())

	def _after_grid_selection_changed_DATA(self, view, rows,
	                                       thisSuckerIsCalledByDetailsTab=False):
		self.__log.debug('_after_grid_selection_changed_DATA start')
		SCRATCH._after_grid_selection_changed_DATA(self, view, rows,
		                                           thisSuckerIsCalledByDetailsTab)


	def _on_received_drop(self, view, cell, dropped):
		"""Handle dropped thumbnail"""
		print 'EntityPage received drop:',dropped
		if self.page_type == 'Version'\
		   and hasattr(self, 'SUBTAB_PARENT_ENTITIES_HACK'):
			import qshot.entities.version.scan_folders4 as scan
			reload(scan)
			for thing in scan._VERSION_DROP_HACK_(self.SUBTAB_PARENT_ENTITIES_HACK[0]['id'],
			                                      dropped):
				self.reloadGrid('Version _on_received_drop')
			return

		self.__log.debug('')
		if hasattr(cell, '_rowSourceData'):
			sourcedata = cell._rowSourceData
		else:
			sourcedata = cell.sourcedata
		id = sourcedata['id']

		print '_on_received_drop', id, dropped
		import qshot.gui.thumbnail
		print 'reload qshot.gui.thumbnail'
		reload(qshot.gui.thumbnail)

		if dropped[0].startswith('qshot_drag'):
			dropped[0] = eval(dropped[0].split('|')[-1])
			dropped[0] = dropped[0][0]['path']

		if self.page_type=='Asset':
			if any([dropped[0].endswith(x) for x in ('.ma','.mb','.blend','.obj','.ztl')]):
				from qshot.sql.model import Asset
				ass = Asset.find_one(Asset.id==id)
				ass.path_ref = Path(dropped[0]).name
				if not ass.path_root:
					ass.path_root = Path(dropped[0]).parent
				Asset.commit()
				self.reloadGrid('_on_received_drop')
				return
			elif Path(dropped[0]).isdir():
				from qshot.sql.model import Asset
				ass = Asset.find_one(Asset.id==id)
				ass.path_root = Path(dropped[0])
				Asset.commit()
				self.reloadGrid('_on_received_drop')
				return

		if any([Path(f).filetype!='image' for f in dropped]):
			if self.page_type in ('Sequence', 'Shot', 'Asset'):
				try:
					qshot.gui.thumbnail.thumbnail.SAVE_MOVIE(self.page_type, id, dropped[0])
				except Exception as err:
					self.show_error(err.message)
					return
				# show message
				self.widget.signal_show_info_popup.emit("Added %s to %s '%s'"\
				                                        % (Path(dropped[0]).name, sourcedata['entity_type'].lower(),
				                                           sourcedata['code']), 3000)
				self.reloadGrid('_on_received_drop')
				return
			else:
				self.show_error('Images only, thank you')
				return
		# all types support thumbnail, yes?
		if self.page_type in ('Asset','User','AssetFile'):
			w,h, fit = 320, 320, 'square'
		else:
			w,h, fit = 320, 180, '16:9'


		import qshot._shameful_hacks as shame
		# qshot.gui.thumbnail.save_thumbnail
		shame.thumbnail_route_saves_hackbang('EntityPage__on_received_drop',
		                                     projectname = self.projectname,
		                                     entity_type = self.page_type,
		                                     entity_id = id,
		                                     source = dropped[0],
		                                     fit = fit,
		                                     error_callback = lambda *x: self.show_error(*x),
		                                     target_width = w,
		                                     target_height = h,
		                                     secret_argument = '2398238')
		self.reloadGrid(_caller='_on_received_drop')

	def _on_hotkey_pressed(self, hotkey):
		# this method exists below as well
		if hotkey in ('Ctrl+S', 'Ctrl+N', 'Ctrl+R', 'Ctrl+D', 'Ctrl+E', 'Ctrl+K')\
		   and self.notePanel():
			self.notePanel()._on_hotkey_pressed(hotkey)




	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __pages(): pass

	def set_projectname(self, projectname):
		# this should be deprecated
		self.__log.debug('')
		projectname = str(projectname) # sip
		self.__log.debug("EntityPage.set_projectname('%s')" % projectname)

		self.clear()
		self.projectname = projectname

		if self._built:
			# save current project's view settings???
			self.load("%s.set_projectname('%s')" % (self.__class__.__name__, projectname))
			self._view_settings_apply() # this not exist


	def _on_deselected(self):
		'''Called by StackedLayout.setPage > on_page_selected'''
		pass


	def _after_page_selected(self, previous_page, setUrl=None, **kwargs):
		'''Called by Main.setPage. Page has already been switched when we get
		here.

		Automatic loading of data when showing a page for the first time is
		usually done from here.

		:param EntityPage previous_page: The previously shown page. NOT IN USE
		This may be used to synchronize selection/entities between pages.'''
		self.__log.debug('')

		#self.widget.set_debug_text.emit('')

		if not self.widget.children():
			# TODO: DO WE WANT TO CALL BUILD HERE OR FROM SELF.ADD_PAGE
			# this messes up with load - initial load is always a pain
			# todo: autoload yeah no
			tm = ttm()
			self.build()

			_loggers.timing('Build', '%s %s' % (self.projectname,
			                                    self.config_page['page_type']), tm)

		if kwargs.get('names'):
			raise Exception('That wasnt supposed to happen')
			self.__log.debug('syncing Shot/Take page; set toolbar stuff')
			self.GUI.toolBar.clear(blockSignals=True)
			self.GUI.toolBar.custom.setChecked(True)
			self.GUI.toolBar.custom.show()
			qth.setValue(self.GUI.toolBar.custom, True, True)
			qth.setValue(self.GUI.toolBar.shotnames, ','.join(kwargs['names']), True)

			# unset seqname - maybe we could have synced that, but keep it simple
			# TODO: seriously, is seqname actually used anywhere?
			self.__log.debug("self.seqname=''")
			self.seqname = ''

		# ----------------------------------------------------------------------
		# Do initial load (if needed)

		if setUrl:
			self.setUrl(setUrl)

		else:
			initial_load_ok = True
			if kwargs.get('cancel_initial_load'):
				initial_load_ok = False
			if self._initialLoadDone:
				initial_load_ok = False

		window = self.widget.parent().parent().parent()
		if hasattr(window, 'BUILDING_WINDOW'):
			initial_load_ok = False

		if initial_load_ok:
			print 'do initial load'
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

		self.SAVE_PREFERENCES_AND_MAYBE_CRASH()
		self._initialLoadDone = True
		# ----------------------------------------------------------------------


	def SAVE_PREFERENCES_AND_MAYBE_CRASH(self):
		"""Emitting `page_selected` will make Qshot save preferences. This made Qshot
		# crash on some machines with 2.3.7 - possibly caused by saving state/geometry.
		Let's see how it goes."""
		if CONFIG.CRASH_BANG_BOOM:
			self.widget.signal_command.emit('page_selected', {})
	def _initialLoad(self, force=False):
		"""Called by _after_page_selected() and by MainWindow._afterShow()"""
		self._loadlog('EntityPage._initialLoad')
		if self.page_type=='Assetfile' \
		   and 'qshot.gui.main_pages.PageManager' in str(self.widget.parent()):
			print 'Gallery load - ugliest hack of the week'
			self.loadManager.megaLoad(None, projectname=self.projectname,
			                          caller='_initialLoad()')

		if force or self.config_page['auto_load'] \
		   or self.config_page.get('auto_load123') is True:
			self.loadManager.megaLoad(None, caller='_initialLoad()')
			self.config_page['auto_load'] = -1 # deprecate?
		if self.sidebar and self.sidebar.hasFilters():
			self.loadManager.megaLoad(None, caller='_initialLoad() - hasFilters')
			self.config_page['auto_load'] = -1 # deprecate?


	def _toggle_views(self, which):
		self.__log.debug('')
		if not self.widget.isVisible():
			self.__log.debug('cancelled; page not visible')
		else:
			self.__log.debug('call controller.views.setLayout')
			self.CONTROLLER.views.setLayout(which)

	if Q3:
		def _setCustomTabOrder(self):
			if hasattr(self.sidebar, 'SEARCH_FIELD_UGLY_HACK') \
			   and self.page_type == 'Shot':
				self.widget.setTabOrder(self.sidebar.SEARCH_FIELD_UGLY_HACK,
				                        self.sidebar.boxes['seqlist'].content)
				self.widget.setTabOrder(self.sidebar.boxes['seqlist'].content,
				                        self.GRID.view())
				subTabWhat = self.sub_tabs.mainShitWidget()
				if subTabWhat:
					kuk = self.GRID.view()
					fitte = self.sub_tabs.mainShitWidget()
					self.widget.setTabOrder(self.GRID.view(),
					                        self.sub_tabs.mainShitWidget())

		def focused(self):
			mainShit = self.sub_tabs.mainShitWidget()
			if mainShit and mainShit.hasFocus():
				return mainShit
			elif hasattr(self.sidebar, 'SEARCH_FIELD_UGLY_HACK')\
			     and self.sidebar.SEARCH_FIELD_UGLY_HACK.hasFocus():
				return self.sidebar.SEARCH_FIELD_UGLY_HACK
			elif self.GRID.view().hasFocus():
				return self.GRID.view()
			else:
				mainShit = self.sub_tabs.mainShitWidget()
				if mainShit and mainShit.hasFocus():
					return self.sub_tabs.mainShitWidget()

	def _set_thumbnail_size(self, value):
		self.__log.debug('')
		self.CONTROLLER.views.setThumbSize(value)

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __load_subPanels(): pass

	def __show_stuff():pass


	def show_error(self, err, title='Error'):
		self.__log.debug('')

		if isinstance(err, Exception):
			title = err.__class__.__name__
			message = str(err)
		else:
			message = err

		QtGui.QMessageBox.critical(self.widget, title,  message,
		                           QtGui.QMessageBox.Ok)



	def __commands():pass

	def _on_hotkey_pressed(self, hotkey):
		# this method exists above as well
		if hotkey in ('Ctrl+C', 'Ctrl+V') and self.GRID.view().isEditing:
			return
		if hotkey == 'Ctrl+C':
			self.widget.signal_command.emit('copyLink',
			                                {'page': self,
			                                 'time_called': time.time(),
			                                 'secretArgument':2309309})
		if hotkey == 'Ctrl+V':
			self.widget.signal_command.emit('pasteLink',
			                                 {'secretArgument':2309309})

		if not hasattr(self, 'sidebar'):
			return
		if self.notePanel() \
		   and hotkey in ('Ctrl+S','Ctrl+R','Ctrl+N','Ctrl+D','Ctrl+K'):
			# todo: ensure note_widget is visible when pressing Control-N
			self.notePanel()._on_hotkey_pressed(hotkey)
		elif hotkey in ('Escape','Esc','esc'):
			if hasattr(self, 'custom_filter') and self.custom_filter():
				self.sidebar.clear_custom_search()
			elif hasattr(self, 'GRID'):
				self.GRID.CONTROLLER.clearSelection(True)

		elif hotkey=='Backspace':
			self.hide_rows(selected=True)

		elif hotkey=='Ctrl+Backspace':
			self.hide_rows(selected=False)

	def _command_delegator(self, what, args):
		self.__log.debug(what)
		if what == 'jump_to':
			self.widget.signal_command.emit(what, args)

		elif what=='rename_shots':
			import qshot.gui.pages.details_scratch as details_scratch
			details_scratch.rename_shots(self)
		elif what=='move_shots':
			import qshot.gui.pages.details_scratch as details_scratch
			details_scratch.move_shots(self)

		elif what == 'open_dir':
			self.cmd_open_dir(args)

		elif what == 'open_dir_signalBanana':
			self.cmd_open_dir(args)

		elif what == 'reload_subtab':
			if hasattr(self, 'PARENT_DETAILS_PAGE'):
				# hack, if this is called from SHotForm grid
				self.PARENT_DETAILS_PAGE.DADDY.sub_tabs\
				    .tabs[args['tab']].reloadGrid('reload_subtab')
			else:
				self.GUI.sub_tabs.tabs[args['tab']].reloadGrid('reload_subtab')

		elif what == 'play':
			self.cmd_play(**args)

		elif what=='save_multiple':
			if self.page_type=='Shot':
				import qshot.gui.pages.details_scratch as scratch
				scratch.save_MULTI_SHITBANG(self, **args)
			else:
				data = []
				for id in args['ids']:
					data.append({'entity_type': self.page_type, 'id': id})

				self.GRID._on_data_edited(column = {'code': args['colname']},
				                          rowdata = data,
				                          value = args['value'],
				                          bugfixwhore = None,
				                          MULTI_SAVE = True)

		elif what=='save_multiple_sep2014':
			# [(entity_type, id), (entity_type, id)]
			entities = args['entities']
			key = args['key']
			if not all([e[0]==entities[0][0] for e in entities]):
				raise Exception('only one entity type at a time')
			from qshot.sql.save import set_multi_value
			changed_records = set_multi_value(entities[0][0],
					                          [e[1] for e in entities], key, args['value'])
			if self.page_type == 'Take' and key=='main':
				self.reloadGrid('saved Take.main')
				if self.subTabParent():
					self.subTabParent().reloadGrid()

			else:
				self.GRID.inject_update_records(key, changed_records)


		elif what == 'create_xsheet':
			import qshot.entities.shot.page.shot_actions as ac
			reload(ac)
			ac.create_xsheets(self, args)

		elif what == 'show_qtake_called_from_takepage':
			# BUG 3920: signal isnt passed upstairs when called from subtab
			#self.show_qtake()
			raise Exception('this isnt supposed to be in use')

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
			reload(ac)
			ac.on_take_created(self, args['take'])

		elif what in ('thumbnail_screengrab', 'gallery_screengrab'):
			selected = self.view2().getSelected()
			import qshot.qt.tank.thumbnail_widget as tankthumb
			def grabbed(slef, what, path):
				selected = self.view2().getSelected()
				if selected:
					selected = selected[0]
				slef._on_received_drop(None, selected, [path])
			self.tankthumb = tankthumb.main(None,
			                                callback=lambda what, path: grabbed(self, what, path),
			                                thumbnailButton=what=='thumbnail_screengrab',
			                                galleryButton=what=='gallery_screengrab')

		elif what.startswith('copyLink'):
			self.copyLink(what == 'copyLink_selected')

		elif what=='updateStatusColumn':
			import qshot.entities.hakketasks.page.hakketasks_cell as cell
			reload(cell);print 'reload hakketasks_cell'
			cell.updateStatusColumn(self, **args)
			self.reloadPanel('Task')
		else:
			self.widget.signal_command.emit('snarke-telefon', args)
			window = self.config_global['mainwindow_instance']
			window._command_delegator(what, args)

##		elif what == 'open_dir_calledFromVersionMenu_2015-11-25':
##			self.cmd_open_dir()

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
		#except:
		#	pass

##		from qshot import Path
##		copied_note = self._copied_note.copy()
##		if copied_note['step'] and not isinstance(copied_note['step'], basestring):
##			# FIXED THAT GODDAMN COPY/PASTE BUG (i hope)
##			copied_note['step'] = copied_note['step'].code
##		#for k,v in copied_note.items():
##		#	#if v is not None and not isinstance(v, (basestring,int,float,long)
##		pastefile = Path.gettempdir().mkfile('qshot_note_paste')\
##	        .write(copied_note, pickle=True)
##
##		check_paste = pastefile.read(pickle=True)
##		if check_paste != copied_note:
##			qshot.DEBUG['copy_note'] = copied_note
##			print Exception('saved paste doesnt match copied note')

		return text

##		filters, valid = QtGui.QInputDialog(self.widget)
##		dialog.setMinimumWidth(254)
##		dialog.setLabelText('Cut your cunt')
##		x = dialog.exec_()
##		print x

	def cmd_refresh_thumbnails(self, fit=None):
		self.__log.debug('')
		entities = self.get_selected_entities()
		import qshot.thumbnail.thumbnail_25 as thumbnail_25
		thumbnail_25.refresh_thumbnails(self.page_type, entities, fit)
		self.reloadGrid('cmd_refresh_thumbnails')


	def cmd_thumbnail_command(self, what):
		self.__log.debug(u"EntityPage.cmd_thumbnail_command(what='%s')" % what)
		if what == 'refresh_filmstrip_only':
			entities = self.get_selected_entities()
			import qshot.thumbnail.thumbnail_25 as thumbnail_25
			thumbnail_25.refresh_thumbnails(self.page_type, entities,
			                                refresh_thumbnail=False, refresh_filmstrip=True)
			self.reloadGrid('refresh_filmstrip_only')

		if what in ('clear', 'clear_thumbnail'):
			entities = self.get_selected_entities()
			import qshot.gui.thumbnail.thumbnail_scratch as thumbnail_scratch
			print 'RELOAD thumbnail_scratch'
			reload(thumbnail_scratch)
			thumbnail_scratch.clear_thumbnails(self, entities)

		if what=='clear_filmstrip':
			entities = self.get_selected_entities()
			import qshot.gui.thumbnail.thumbnail_scratch as thumbnail_scratch
			print 'RELOAD thumbnail_scratch'
			reload(thumbnail_scratch)
			thumbnail_scratch.clear_filmstrip(self, entities)

		elif what=='refresh':
			self.cmd_refresh_thumbnails()


	def cmd_open_dir(self, paths=''):
		self.__log.debug(u"EntityPage.cmd_open_dir(paths='%s')" % paths)
		if paths and isinstance(paths, basestring):
			paths = paths,

		if not paths or paths==('',):
			if CONFIG.use_view_under_mouse:
				view = self.CONTROLLER.viewUnderMouse()
			else:
				view = self.views().currentView
			rows = view.getSelected()

			if not rows:
				QtGui.QMessageBox.warning(self.widget,
				                          'Angry man says:', 'Nothing selected.',
				                          QtGui.QMessageBox.Ok)
				return

		if len(rows) > 10:
			reply = QtGui.QMessageBox.question(self.widget,
			                                   "That's a lot",
			                                   'Are you sure you want to open %i folders?' % len(rows),
			                                   QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
			                                   QtGui.QMessageBox.No)
			if reply==QtGui.QMessageBox.No:
				return

		if self.page_type in ('Shot', 'Version'):
			if self.page_type == 'Shot' \
			   and self.project['technique'] == 'Stop Motion':
				import qshot.entities.take.page.take_actions as take_actions
				take_actions.open_shot_folder(self.widget, self.selectedEntities())
				return
			missing = []
			def callback(missing, entity_type, entity, projectpaths, path, result):
				if not result:
					missing.append(path)

			import qshot.commands as cmd
			for r in rows:
				cmd.open_dir(self.page_type, r.sourcedata,
				             callback = lambda *x: callback(missing, *x))
			if missing:
				if len(missing)==1:
					self.show_error('Could not find folder\n' + missing[0])
				else:
					self.show_error('Could not find folders\n' + '\n'.join(missing))
			return


		if self.page_type == 'Sequence':
			paths = []
			for r in rows:
				paths.append('%s/footage/%s' % (r.sourcedata['project']['path_root'],
				                                r.sourcedata['code']))

		elif self.page_type == 'Take':
			import qshot.programs.dragon.paths as dragon_paths
			paths = []
			for r in rows:
				takedata = r.sourcedata.__dict__
				takedir = dragon_paths.get_paths(**takedata)['take_dir']
				paths.append(takedir)

		else:
			paths = [r.sourcedata['path_root'] for r in rows]
			paths = [p for p in paths if p]

		if not paths:
			QtGui.QMessageBox.critical(self.widget,
			                           'Can\'t do that!',
			                           'The root folder has not been set for any of the selected items',
			                           QtGui.QMessageBox.Ok)
			return

		missing = []
		for path in paths:
			if os.path.exists(path):
				if path.startswith('//'):
					path = path.replace('/','\\')
				os.startfile(path)
			else:
				missing.append(path)

		if missing:
			QtGui.QMessageBox.critical(self.widget, u'Error',
			                           ('Could not find\n.%s') % '\n'.join(missing),
			                           QtGui.QMessageBox.Ok)

	def cmd_create(self):
		self.__log.debug('')
		def after_save(records):
			ids = [r['id'] for r in records]
			self.reloadGrid(caller='cmd_create', filters=qshot.NO_VALUE,
			                force_load=ids, select_rows=ids)
		import qshot.gui.create_entities as cr
		gui = cr.show_dialog(self.widget, self.page_type, project=self.projectname)
		gui.after_save.connect(after_save)
		self._pageWindows.setdefault('createEntity',[])
		self._pageWindows['createEntity'].append(gui)


	def set_focus_searchfield(self):
		self.__log.debug('')
		self.GUI.page_layout.sidebar_widget.search_lineedit_UGLY.setFocus()

	selectedEntities = get_selected_entities

	def notePanel(self, lazy=False):
		if self.GUI.sidePanel:
			panel = self.GUI.sidePanel.tabs.get('NotePanelXYZ')
			if panel:
				if 'LazyWidget' not in str(panel):
					return panel.content
				elif lazy:
					return panel


from qshot.lib.dicts import sdict
class PageConfig(sdict):
	def __init__(self, owner, config_page_passed, initialView, is_subtab,
	             gridConfig, config_global, config_overrides):
		self._config_overrides = config_overrides
		self._page = owner

		gridConfig = gridConfig or {}
		config_page_passed = config_page_passed or {}

		# ----------------------------------------------------------------------
		# Preserving backwards compatibility - gridConfig can be passed several ways.

		# gridConfig can be passed both through `gridConfig` and `config_page`
		# arguments, which of course is stupid, buit we won't fix that just yet
		if 'gridConfig' in config_page_passed:
			dupe_keys = []
			for k,v in config_page_passed['gridConfig'].items():
				if k in gridConfig.keys():
					dupe_keys.append(k)
				else:
					gridConfig[k] = v
			if dupe_keys:
				raise qshot.ArgumentError(('Received multiple gridConfigs with '
				                           'identical keys: %s') % ', '.join(dupe_keys))

		# gridConfig can also be set in `Page._config_overrides['gridConfig']`.
		# Configs that are passed to __init__ take precedense
		if 'gridConfig' in config_overrides \
		   and 'gridConfig' in config_overrides.get('config',{}):
			raise qshot.ArgumentError('thats just too many gridConfigs, man')

		default_gridConfig_overrides = config_overrides.pop('gridConfig', {})\
		    or config_overrides.get('config',{}).pop('gridConfig', {})
		h.dict_update(gridConfig, default_gridConfig_overrides)

		self.gridConfig = gridConfig
		gridConfig['config_page'] = self
		# ----------------------------------------------------------------------

		if config_page_passed:
			if owner.page_type != 'Version':
				print 'config_page_passed: Aha, so you ARE passing shit there' # breakpoint 2016-02-02
			self.update(config_page_passed)

		config_page = self.__dict__

		config_page['gridConfig'] = gridConfig
		gridConfig['config_page'] = config_page

		h.dict_update(config_page, self._config_overrides.get('config', {}))
		#for k,v in self._config_overrides.get('config', {}).items():
		#	if k not in config_page:
		#		config_page[k] = v

##		# this sucks:
##		if 'gridConfig' in self._config_overrides.get('config', {}):
##			h.dict_update(gridConfig, self._config_overrides['config']['gridConfig'])
##			#for k,v in self._config_overrides['config']['gridConfig'].items():
##			#	if k not in gridConfig:
##			#		gridConfig[k] = v
##		elif 'gridConfig' in self._config_overrides:
##			print 'WARNING: gridConfig should be passed through config_page' # breakpoint 2015-06-13
##			h.dict_update(gridConfig, self._config_overrides['config']['gridConfig'])
##			#for k,v in self._config_overrides.items():
##			#	if k not in gridConfig:
##			#		gridConfig[k] = v

		config_page.update({
		    'page_type':    owner.page_type,
		    'app_id':       owner._app_id,
		    'name':         owner._NAME,
		    #'name':         widget_name or ('%s-%s' % (projectname, self.page_type) \
		    #                                if projectname else self.page_type),
		    'project':      owner.project,
		    'projectname':  owner.projectname,
		    'config_global':owner.config_global,
		    'initialView':  initialView,
		    'is_subtab':    is_subtab,
		    #'select_initial_entity': select_initial_entity,
		    'hello':       'dkjsiw3u'
		})

		config_page['classes2'] = _DEFAULT_CLASSES.copy()
		config_page['classes2'].update(self._config_overrides.get('classes', {}))

	##		for k, v in self._defaults.items():
	##			if self.args.get(k) is None:
	##				print 'HEY, its in use after all'
	##				self.args[k] = config_page['page_type'] in values

		for key, pages in gui_config.pages.items():
			# Some gui settings are stored in qshot.configg.gui
			#   has_retire has_details_tabXXX has_text_search has_notes has_edit_entity
			#	has_add_entity has_tabs has_movie has_open_dir
			# Add thse if they haven't been passed or set in page override
			if key not in config_page:
				config_page[key] = config_page['page_type'] in pages

		if hasattr(owner, '_defaults'):
			print Exception('oh, so you do have')
			for k, v in owner._defaults.items():
				if k not in config_page:
					config_page[k] = v

		# default page config
		# textsearch_minimumLength has_toolbar has_sidebar has_notes viewLayout_box
		# has_details has_subtabs viewLayout_card sidebar_width auto_load textsearch_delay
		# These are often overridden in Page._config_overrides
		for k, v in gui_config.default_page_config.items():
			if k not in config_page:
				config_page[k] = v

		if config_page:
			# configs that are passed explicitely to this constructor trump everything else
			for k, v in config_page.items():
				if isinstance(v, dict):
					if config_page.get(k, -38837837) is None:
						# hmmm... how did this happen? bug 2014-08-21 qshot 2.2.6
						raise Exception('bug 2014-08-21 qshot 2.2.6')
						config_page[k] = v # breakpoint 2015-06-13
					else:
						# eh, so should we update the dict if values not present or what?
						config_page.setdefault(k, {})
						for kk, vv in v.items():
							config_page[k][kk] = vv
				else:
					config_page[k] = v

		# enableDragXXX, acceptDropXXX
		for k, v in gui_config.grids.items():
			if isinstance(v, dict):
				gridConfig[k] = v.get(owner.page_type, v['default'])
			elif k not in gridConfig:
				gridConfig[k] = \
				    config_page['page_type'] in gui_config.grids[k]

		#gridConfig = config_page['gridConfig']
		if ('enableDragXXX' not in gridConfig and config_page['has_notes'])\
		   or (self.project and self.project['code']=='solan2' \
		       and self.page_type == 'Shot'):
			print 'WARNING: Forcing dragEnabled on page with Notes'
			gridConfig['enableDragXXX'] = True

		self.setLoadLimit()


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


class Wrapper(object):
	def __init__(self, page):
		p = self.page = page
		self.pageWidget = page.widget
		self.pageConfig = page.config_page
		self.project = p.project
		self.selectedEntities = p.selectedEntities
		self.panels = page.allThemPanels()
		self.sidePanel = page.GUI.sidePanel
		self.sideBar = page.sidebar
		self.subTabs = page.sub_tabs
		self.grid = page.GRID
		self.controller = page.CONTROLLER
		self.toolBar = page.toolBar

		self.sidePanelLayout = page.GUI.page_layout.mainSplitter_rightLayout

##		self.notePanel = None
##		self.notePanelParent = None
##
##		if p.GUI.sidePanel:
##			panel = self.GUI.sidePanel.tabs.get('NotePanelXYZ')
##			if panel:
##				if 'LazyWidget' in str(panel):
##					self.notePanelParent = panel
##					self.GUI.sidePanel.lazyTabs.get('NotePanelXYZ')
##
##					return panel.content
##				elif lazy:
##					return panel
