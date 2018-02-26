__all__ = [ 'EntityPage', 'EntityPage2', 'LoadManager', 'EntityPage_mainWidget' ]

import sys, os, time
import datetime as dt
import warnings
ttm = time.time

import qshot
import qshot.core
from qshot import Path
import qshot.application
import qshot.config as CONFIG
import qshot.configg.gui as CONFIG2
from qshot.config2.color import COLORCONFIG_STEP
from qshot.qt import QtCore, QtGui
from qshot.qt.color import Color2
import qshot.qt.qthelpers as qth
Qt, pyqtSignal = QtCore.Qt, QtCore.pyqtSignal
import qshot.icons2 as qicons

import qshot.lib.helpers as h
import qshot.configg.gui as GUI_CONFIG
import qshot.gui.menus
import qshot.gui.toolbar3 as toolbar
import qshot.qt.widgets.stateful

import _stuff as _stuff
import entity_grid as entity_grid
import entity_page_gui as entity_page_gui
import entity_grid_save_refactor

import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)
_time_load = _loggers._time_load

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
		         #load_secret = '',
		         #MEGALOAD = None,
		         limit = None):
		args = locals().copy();del(args['self'])
		self.__dict__ = args

	def do_query_ding_dong(self, what, **kwargs):
		print 'ding dong DO QUERY', what

	def	did_query_ding_dong(self, what, **kwargs):
		print 'ding dong DID QUERY'

	def grid_got_thing(self, what, *args, **kwargs):
		self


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
		#isinstance(self.page.GRID.LOADER, entity_gridX_load.Grid Loader)
		return self.page.GRID.LOADER

	def setLoadId(self, what):
		"""Deprecated"""
		now = dt.datetime.now()
		self.loadId = '%s/%s/%s ' % (self.pageConfig.page_type, what,
				                     now.strftime('%H:%M:%S.%f'))

		self.LOADS[self.loadId] = {'date': now,
				                   'time': time.time()}


	def megaLoad(self, *args, **kwargs):
		self._loadlog2("%s.megaLoad()" % (self.__class__.__name__))
		h = self.page.CONTROLLER.VIEW.header()
		h.setStyleSheet('color:grey')
		self.setLoadId('main')
		if not kwargs['load_secret']:
			raise Exception('raisin')
		##self.page.CONTROLLER.VIEW.LOADING_SHABABAB  = True

		# does emitting megaLoad serve any purpose?
		# not, not at the moment. Its just bumped all the way ip to App
		self.page.widget.signal_command.emit('megaLoad', {'id': self.loadId})

		if self.pageConfig.page_type=='Note':
			# hackbang, should happen in derrived class
			filters = kwargs.pop('filters', None)
			if not filters:
				warnings.warn('LoadManager not getting Note filters')
				filters = self.page.sidebar.getSidebarFilters('load')
			import qshot.entities.note.page.note_page_scratch as note_page_scratch
			result = note_page_scratch.loadNotes(widget=None, filters=filters, **kwargs)
			self.page.GRID.LOADER.fillGrid(result, caller='note_page_scratch.load')
		else:
			self.load(MEGALOAD=self.loadId, *args, **kwargs)
		h.setStyleSheet('')

	def load(self, filters=None, clear=True, force=False, inject=None,
		     caller='', LOAD_ID=None, MEGALOAD=None, load_secret='',
		     select_rows=None, **swallow):
		self._loadlog2("%s.load() - caller: %s" % (self.__class__.__name__, caller))
		caller += 'megaLoad > '
		if LOAD_ID:
			print Exception('LOAD_ID')
		if not load_secret:
			print Exception('load_secret')
		if not MEGALOAD:
			print 'NOt MEGALOAD'

		if hasattr(self.page, 'step'):
			self.page.GRID.STEPSTEPSTEP = self.page.step
		if not filters and not '_initialLoad' not in caller:
			filters # breakpoint 2017-05-13
		filters = filters or self.page.getPageFilters('load')

		args = dict(filters=filters,
				    clear=clear,
				    force=force,
				    inject=inject,
				    caller=caller,
				    MEGALOAD = MEGALOAD,
				    load_secret = load_secret,
				    limit = self.pageConfig.loadRowLimit)

		#isinstance(self.page.GRID.LOADER, entity_gridX_load.GridLoader)

		self._doLoadGrid(filters,
		                 loadObject = LoadObject(args),
		                 clear = clear,
		                 force = force,
		                 inject = inject,
		                 caller = caller,
		                 MEGALOAD = MEGALOAD,
		                 load_secret = load_secret,
		                 select_rows=select_rows,
		                 limit = self.pageConfig.loadRowLimit)
		self.page.widget.setCursor(Qt.ArrowCursor)
		self._loadlog(self.__class__.__name__+".load() done")

	def _doLoadGrid(self, *args, **kwargs):
		self.page.GRID.LOADER.load17(*args, **kwargs)

	def managerReload(self, caller='', load_secret='',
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
		#isinstance(self.page.GRID.LOADER, entity_gridX_load.GridLoader)
		self.page.GRID.LOADER.reload17(**args)
		self.page.widget.setCursor(Qt.ArrowCursor)

	def delayedLoadPanels(self, rows): # 3i93jd QuickScrub
		if isinstance(rows[0], list):
			rows = rows[0]
		self.page.afterGridSelectionChangedSlot(None, rows,
		                                        thisSuckerIsCalledByDetailsTab=True)

	def loadSubtabs(self, rows):
		self._loadlog('call load on subtabs')
		if not rows:
			self._loadlog('call clear on subtabs')
			self.page.sub_tabs.clearTabs()
			return
		self.setLoadId('loadSubtabs')
		#self.page.widget.signal_command.emit('megaLoad', {'id': self.loadId})

##		print '---- subtabs load %s %s' % (self.pageConfig.page_type, self.loadId)
		if 'sourcedata' in rows[0]:
			self._loadlog('Cancel load on subtabs - no rows')
			rows = [r.sourcedata for r in rows]

		if not self.page.GUI.isSubTab() and self.page.sub_tabs:
			self.page.sub_tabs.clearTabs()
			self.page.sub_tabs.load(rows,
						            self.page.projectname, seqname='', what='')

		try:
			self.page.sidePanel.load(rows)
		except:
			pass

	# notebranch
	def loadNotes(self, sourcedata):
		# TODO: Better testing of whether it's visible (not working w subtabs)
		noteApp = self.page.noteApp()
		if noteApp:
			self.__log.debug('call load on NotePanel')
			if sourcedata:
				noteApp.set_context(sourcedata)
			else:
				self.__log.debug('Clear NoteApp context')
				self.page.noteApp.clear_context()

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
						                                    page.GRID.LOADER._current_filters)

_DEFAULT_CLASSES = {
    'GridContextMenuX': qshot.gui.menus.ViewContextMenu,
    'GridContextMenuX_module': qshot.gui.menus,
}
class __PageDeprecated(object):

	def __length(self, entity_list=None):
		entity_list = entity_list or self.ENTITY_LIST2
		if isinstance(entity_list, list):
			return len(entity_list)
		else:
			return len(entity_list._raw) # query iter

	def __iter(self, entity_list=None):
		entity_list = entity_list or self.ENTITY_LIST2
		if isinstance(entity_list, list):
			return iter(entity_list)
		else:
			return iter(entity_list._raw) # query iter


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
		return panels

	def _setPageId(self, projectname=None):
		# FixMe: this is only used once
		if not projectname:
			self
		pageId = [self.page_type, projectname]
		siblingPages = [x for x in self.appx.registry.pages_complete.keys()
				        if x[0]==pageId[0] and x[1]==pageId[1]]
		pageId.append(len(siblingPages))
		self._pageId = tuple(pageId)
		return self._pageId


	def __get_url_data(self, items=None):
		return {
			'project': self.projectname,
			'seqs': sorted(set([s.seqname for s in self.ENTITY_LIST2]))
		}

	def __views(self):
		return self.CONTROLLER.views
	def __view(self):
		return self.CONTROLLER.VIEW
	def data(self):
		data = self.CONTROLLER.DATA
		isinstance(data, qshot.qgrid.data.DisplayData)
		return data
	def __model(self):
		return self.CONTROLLER.MODEL
	def __columns(self):
		return self.CONTROLLER.COLUMNS
	def __view2(self):
		return self.CONTROLLER.views.currentView

	def __set_thumbnail_size(self, value):
		self.__log.debug('')
		self.CONTROLLER.views.setThumbSize(value)


	def __set_projectname(self, projectname):
		# this should be deprecated
		self.__log.debug('')
		projectname = str(projectname) # sip
		self.__log.debug("EntityPage.set_projectname('%s')" % projectname)

		self.clear()
		self.projectname = projectname

		if self._internal['built']:
			# save current project's view settings???
			self.load("%s.set_projectname('%s')" % (self.__class__.__name__, projectname))
			self._view_settings_apply() # this not exist

class EntityPage(__PageDeprecated):
	__log = _loggers.register_logger(_LOGNAME+'.EntityPage')
	_loadlog = _loggers.LOADLOG
	_loadlog2 = _loggers.LOADLOG2

	_config_overrides = {}
	_loadManagerClass = LoadManager
	_PAGES_BY_NAMES = {}
	_refactor_page_constructor = False

	def __init__(self, parent, APPX,
		         project = None,
		         projectname = '', # redundant, should be taken from App, or that changes? PageApp something
		         app_id = None,
		         config_page = None,
		         config_global = None,
	             objectName2018 = '',
		         parentPage = None, # PARENT GRID HACK
		         select_initial_entity = None,
		         is_subtab = False,
		         gridConfig = None,
	             initialView = 'deprecated',
		         **swallow):
		# The `project` argument is still needed - in theory we could take it from
		# app or context, but too much hassle. And app.project may end up out of
		# sync with which page to show, in some obscure cases
		tm = ttm()
		self.__log.debug('-----------------------------------------')
		self.__log.info('%s.__init__()' % self.__class__.__name__)
		self.DICT = self.__dict__
		if swallow:
			warnings.warn('Unknown arguments to EntityPage: %s' % swallow)

		#if initialView:
		#	raise qshot.ArgumentError('initialView must be passed in gridConfig dict')

		# We register each page as widgets in the app, even though they're not
		# actually QWidgets. Doesnt matter (for now)
		self.appx = qshot.core.connect_to_app2(self, APPX, 'Page')
		isinstance(APPX, qshot.application.QshotApp)

		if app_id and app_id != self.appx.__id__:
			raise qshot.ArgumentError('app_id')

		# Don't think this matters - self.appx.global_config will have changed after restart
		##if config_global and config_global is not self.appx.global_config:
		##	warnings.warn(qshot.ArgumentError('config_global'))

		app_id = self.appx.__id__
		config_global = self.appx.global_config

		# WingIDE auto completion:
		isinstance(self.appx, qshot.core.Application) # WingIDE
		#import qshot.application
		#isinstance(self.appx, qshot.application.QshotApp) # WingIDE
		#-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-

		self._pageWindows = {}
		self._loadFromSubtabsKaboohm = False

		self.objectName2018 = QtGui.setObjectName2018(self, objectName2018)
		self._setPageId(projectname)

		self.appx.registry.pages_complete[self._pageId] = self
		self._app_id = app_id or config_global['app_id']
		self.project = project
		self.projectname = projectname
		self._parentPage = parentPage
		self.sidebar = None

		# self._internal['built'] will be set to True when page contents
		# are built, upon selecting the page

		self._internal = {'built': False,
				          'is_loading': False,
				          'initialLoadDone': False}

		# ----------------------------------------------------------------------
		# this is passed to all children
		self.config_global = config_global
		self.config_page = PageConfig(self, config_page_passed=config_page,
		                              subTab=is_subtab,
				                      gridConfig=gridConfig, config_global=config_global,
		                              config_overrides=self._config_overrides)
		self.loadManager  = self._loadManagerClass(self)

		# ----------------------------------------------------------------------

		self.widget = _stuff.EntityPage_mainWidget(parent, self, self.objectName2018+'/mainWidget-ef2')
		self.widget.setContentsMargins(1,1,0,1) # ltrb
		self.widget.daddy = self

		self._internal['built'] = False
		_loggers.timing('Built', 'Init page %s' % self.page_type, tm)

	def parent(self):
		return self.widget.parent()

	def objectName(self):
		return self.objectName2018

##	def _setObjectName(self, objectName2018, project, projectname):
##		# trashy merge mess SHIT
##		if object Name:
##			raise Exception('pageObjectName - not object Name')
##		if pageObjectName:
##			self._NAME = pageObjectName # breakpoint? 2016-02-02
##			if self._NAME in self._PAGES_BY_NAMES:
##				raise Exception('pageObjectName %s already registered')
##		elif project:
##			self._NAME = '%s-%s' % (projectname, self.page_type)
##			if self._NAME in self._PAGES_BY_NAMES:
##				print 'widget name %s already registered' # breakpoint 2016-02-02
##			else:
##				self._PAGES_BY_NAMES[self._NAME] = self
##		else:
##			self._NAME = 'x-%s' % (self.page_type)
##
####		# 2.6 _setObjectName(self, project, projectname, widget_name):
####		if project:
####			self._NAME = '%s-%s' % (projectname, self.page_type)
####			pageId = [self.page_type, projectname]
####		else:
####			self._NAME = 'x-%s' % (self.page_type)
####			pageId = [self.page_type, None]
####
####		siblingPages = [x for x in self.appx.registry.pages_complete.keys()
####		                if x[0]==pageId[0] and x[1]==pageId[1]]
####		pageId.append(len(siblingPages))
####		self._pageId = tuple(pageId)
####		self.appx.registry.pages_complete[self._pageId] = self


	def objectName(self):
		return self.objectName2018


	def build(self, subtabNameHack=False):
		guiClass = (self._config_overrides.get('classes',{}).get('gui')\
		            or entity_page_gui.EntityPage_Gui)
		self.GUI = guiClass(self, APPX=self.appx,
		                    parentName2018=self.objectName2018)
		self.gui = self.GUI
		self.GUI.build()

		self._widget = dict

		self.GRID = self.GUI.GRID

		self.CONTROLLER = self.GUI.CONTROLLER
		self.toolBar = self.GUI.toolBar
		self.sub_tabs = self.GUI.sub_tabs
		self.sidebar = self.GUI.sidebar
		self.details = self.GUI.details
		self.panels = self.GUI.panels

		# rename stuff to this
		self.sidePanel = self.GUI.sidePanel
		self.sidePane   = self.GUI.sidePanel
		self.bottomPane = self.GUI.sub_tabs
		self.detailsTab = self.GUI.details

		self._mainWidgets = dict((k, self.__dict__[k]) for k in ['GRID',
		                                                         'bottomPane',
		                                                         'details',
		                                                         'detailsTab',
		                                                         'sidePane',
		                                                         'sidebar',
		                                                         'toolBar'])
		for k, widget in self._mainWidgets.items():
			if not widget:
				print 'No %s widget' % k
			elif not widget.objectName():
				print 'no objectName', k
			elif widget.objectName() == self.objectName():
				print 'dupe objectName', k
			elif not widget.objectName().startswith(self.objectName()):
				print 'objectName mismatch', k

		self._init_slots_after_build()
		self._afterBuild()
		self._internal['built'] = True

	def _debug_info(self):
		return {
		    'isMainTab': self.gui.isMainTab(),
		    'page_type': self.page_type,
		}

	def _afterBuild(self):
		# this belongs on gui class, but keep one here to make subclassing easier
		pass


	def sourceDataX(self, grid=None):
		if not self.ENTITY_LIST2:
			assert not self.GRID.ENTITY_LIST2
			assert not self.CONTROLLER.DATA
			return None
		id_grid = id(self.ENTITY_LIST2)
		id_page = id(self.GRID.ENTITY_LIST2)
		id_cont = id(self.CONTROLLER.DATA.sourceData)
		self.CONTROLLER.sourceData
		if not id_grid == id_page and id_page is id_cont:
			print 'sourcedata mismatch'
		if grid:
			return self.GRID.ENTITY_LIST2
		return self.ENTITY_LIST2

	def __signal(): pass

	def _init_slots_after_build(self):
		self.__log.debug('')
		# connect to contextMenu signal on view

		if hasattr(self, 'CONTROLLER'):
			# A lot of filthy old mess here. Putting verified signal/slots first
			grid = self.CONTROLLER
			grid.signal_dataLoaded.connect(self.onControllerLoaded)
			grid.signal_doubleClick.connect(self.onDoubleClicked)


			# todo 2.0: move to subpage
			for view in grid.views.views():
				view.showingContextMenu.connect(
					lambda *x: self._on_show_contextmenu(*x))

				if hasattr(view, 'showingTaskMenu'):
					view.showingTaskMenu.connect(
						lambda *x: self._on_show_taskmenu(*x))

			grid.signal_dataLoaded.connect(
				lambda *x: self.widget.signal_data_loaded.emit(*x))

			grid.signal_reload_no_limit_for_fucks_sake.connect(
				lambda *x: self.reloadGridFromPage('Controller.signal_reload_no_limit_for_fucks_sake',
			                                       loadRowLimit=0))

			def emitSelectionChangedSignal(signal, data):
				data['page'] = self
				signal.emit(data)
			# Emit gridSelectionChanged and afterGridSelectionChanged signals
			# These will be picked up by the MainWindow
			grid.signal_gridSelectionChanged.connect(
		        lambda x: emitSelectionChangedSignal(self.widget.signal_gridSelectionChanged, x))
			grid.signal_afterGridSelectionChanged.connect(
		        lambda x: emitSelectionChangedSignal(self.widget.signal_afterGridSelectionChanged, x))

			# Connect signals to corresponding methods on this page
			grid.signal_gridSelectionChanged.connect(self.gridSelectionChangedSlot)
			grid.signal_afterGridSelectionChanged.connect(self.afterGridSelectionChangedSlot)

			grid.signal_command_view.connect(
		        lambda *x: self._command_delegator(*x))

			# this is completely stupid:
			#grid.signal_somethingHappened.connect(
			#    lambda *x: self.somethingHappened(*x))
			self.CONTROLLER.signal_mouseReleased.connect(self._onGridMouseReleased)
		self.widget._sig_recv_detailpage_save_new.connect(
			lambda entities: self.GRID.insertGridRows(entities,
				                                      scrollTo=True,
				                                      highlight=2000))
		self.widget._sig_recv_detailpage_updated.connect(
			lambda *x: self.GRID.INJECT_PROJECT_CHANGES_LALALA(*x))

		if self.sidebar:
			self.sidebar.sidebar_filters_changed.connect(
				lambda: self._on_sidebar_filters_changed())

		if hasattr(self.sidebar, 'fill_seqlist'):
			# used by Shot, Version, Task, Take etc
			self.widget.signal_got_sequence_list.connect(self.sidebar.fill_seqlist)

		self.GRID.CONTROLLER.views.gridView.receivedDropShit.connect(self._on_received_drop)
		self.GRID.CONTROLLER.views.boxView.receivedDropShit.connect(self._on_received_drop)

		if hasattr(self, '_mixin__init_slots_after_build'):
			# PlaybackMixin._mixin__init_slots_after_build()
			self._mixin__init_slots_after_build()


	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------



##	# notebranch
##	def __onSwitchTabsRight(self, tabnum):
##		activeTab = self.sidebar_right_tabwidget.currentWidget()
##		selected = self.get_selected_entities(quiet=True)
##		if activeTab.__class__.__name__ == 'NoteWidget':
##			if selected:
##				# stupid ugly hack shit
##				self._loadManager.loadNotes(selected[0])
##			else:
##				self.noteApp.clear_context()
##				self.note_widget.box.clearNoteEdit() # breakpoint 2017-04-16
##			#self.note_widget.headerWidget.titleLabel.show()
##		elif activeTab.__class__.__name__=='DetailsForm':
##			self
##		else:
##			if 'project_details_form' in str(activeTab):
##				warn2ings.warn('project_details_form.DetailsForm has no load method')
##				return
##			activeTab.load(selected)
##			try:
##				self.note_widget.headerWidget.titleLabel.setText('\n'+selected[0]['code'])
##			except:
##				pass

##	def __currentMainTab(self, errors='ignore'):
##		if hasattr(self, 'PARENT_DETAILS_PAGE'):
##			return self.PARENT_DETAILS_PAGE.DADDY.currentMainTab()
##		if not self.GUI.hasMainTabs():
##			if errors=='ignore':
##				return self
##			else:
##				print('This page has no mainTabs')
##			if errors=='strict':
##				raise qshot.UserError('This page has no mainTabs')
##		else:
##			curr = self.page_layout.shitTab.currentIndex()
##			if curr==0:
##				return self
##			else:
##				return self.tab_details

	def __loadGrid():pass


	def load(self, filters=None, clear=True, force=False, inject=None,
		     caller='', LOAD_ID=None):
		raise Exception('DONT CALL THIS METHOD')

	def reloadGridFromPage(self, *args, **kwargs):
		# 2.6.6 Grid reload BUG: `_current_filters` may not be set on page if it's a subtab.
		# It is also set on GridLoader. This caused Take subtab to load ALL takes ever!
		self.loadManager.managerReload(*args, **kwargs)

	def megaLoadFromPage(self, *args, **kwargs):
		self.loadManager.megaLoad(*args, **kwargs)

	def reloadPanel(self, pageType, force=False):
		"Do a reload of any right side or bottom panel. Not fully implemented yet"""
		print "self.GUI.sub_tabs.reloadPanel(pageType)"

	@property
	def ENTITY_LIST2(self):
		return self.GRID.ENTITY_LIST2

	def onControllerLoaded(self, sourceData):
		"""Called when Controller emits ``signal_dataLoaded`` - sets same data in
		entityForm's grid, if it exists"""
		# This is a goddamn mess - does some page/gui stuff, and some loading stuff.
		# But we'll keep it all here in one place until we can clean it better

		# Receiving sourceData from Grid, which is just list, not queryresult.
		# Need to use queryResult
		self._loadlog('')

		self.loadManager.onControllerLoaded(sourceData)
		if self.GUI.hasMainTabs():
			try:
				self.GUI.tab_details._load_shot_grid
			except:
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
		self.afterGridSelectionChangedSlot(v, rows) # this will fail 2017

	def subTabBuilt2018(self, tabLayout, tabName, tabLabel, lazyWidget, tabWidget):
		##self.appx.gui.showPopupThing('# x1923: Built %s' % tabLabel, 3000,
		##                             underMouse=True, closable=True,
		##                             dev=True)
		# @8474874 laziness: Connect signals later
		args = locals().copy(); del args['self']
		self.appx.execute_command('subTabs_lazyWidgetBuilt', args)




	def getPageFilters(self, caller='?'):
		self.__log.debug('')
		self._loadlog('EntityPage.getPageFilters')
		caller += '/EntityPage.getPageFilters'
		if self.sidebar:
			return self.sidebar.getSidebarFilters(caller)
		elif hasattr(self.GUI.toolBar, 'get_filters'):
			return self.GUI.toolBar.get_filters(caller)


	def hasFilters(self):
		"""Returns True if either SideBar or ToolBar has filters"""
		self._loadlog('EntityPage.hasFilters')
		if self.sidebar:
			return self.sidebar.getSidebarFilters('Page.hasFilters')
		elif hasattr(self.toolBar, 'get_filters'):
			return self.toolBar.get_filters('Page.hasFilters')


	def getInfoText(self, selectedRowsData=None):
		tm = time.time()
		if not hasattr(self, 'GRID') or not self.sourceDataX(True):
			return ''
		count_all = len(self.ENTITY_LIST2)#self.length()
		items = self.get_selected_entities()
		count_selected = len(items)

		what = self.page_type.lower()
		if count_all==0:
			text = ''
		elif items and count_all!=count_selected:
			text = '%i/%s %ss' % (count_selected, count_all, what)
		else:
			text = '%i %ss' % (count_all, what)
		self.__log.debug('Got info in {0:.3f} sec: {1}'.format(time.time()-tm, text))

		return text


	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __save(): pass


	def set_task_value(self, args):
		"""Usually called from taskmenu"""
		if CONFIG.debugging.grid_save_refactor:
			return entity_grid_save_refactor.PAGE_set_task_value(self, what, args)

		# Todo: Move this to app, merge with set_task_multiple_values()
		self.__log.debug('')
		import qshot.api.task as api_task # lazy import
		self.widget.setCursor(Qt.BusyCursor)

		saved_tasks = api_task.create_or_update(args['step'],
				                                args['entities'],
				                                return_entities = True,
				                                **args['values'])

		if saved_tasks:
			if self.page_type=='Task':
				if args['key']=='artist':
					args['key'] = 'usernames'
				self.GRID.gridUpdater.injectColumn2017(args['key'], saved_tasks,
				                                       'set_task_value')
			else:
				# todo 2017-05-13>
				# This method is getting both value and values as args
				#   {'entities': [('Task', 7700L)],
				#    'hello': '_TaskSummaryMenu_base.emit_signal() #484012',
				#    'key': 'status',
				#    'step': 'block',
				#    'value': 'rdy',
				#    'values': {'status': 'rdy'}}
				self.GRID.gridUpdater._injectTasksAfterSave(saved_tasks, args['step'],
				                                            args['key'], args['value'])

		from qshot.entities.note.create_task_status_notes import show_taskstatus_notes_dialog
		note = show_taskstatus_notes_dialog(self.widget, self.page_type,
		                                    args['step'], self.selectedEntities(),
		                                    args['values'])
		if note  and self.note_widget:
			# todo: Reload parent when this is called from subtab
			self.note_widget.reloadNotes()

		self.widget.setCursor(Qt.ArrowCursor)


	def set_task_multiple_values(self, step, entities, values, **swallow):
		if CONFIG.debugging.grid_save_refactor:
			return entity_grid_save_refactor.PAGE_set_task_multiple_values(self, what, args)

		# Todo: Move this to app, merge with set_task_value()
		self.widget.setCursor(Qt.BusyCursor)
		import qshot.api.task as api_task # lazy import
		assert isinstance(values, dict)

		for k, v in values.items():
			values[str(k)] = v
		api_task.create_or_update(step, entities, **values)

		import qshot.entities.note.create_task_status_notes as cr_notes
		create_status_note = \
		    cr_notes.show_taskstatus_notes_dialog(self.widget, self.page_type, step,
		                                          self.selectedEntities(), values)

		self.reloadGridFromPage('set_task_multiple_values', busyCursor=False)
		if create_status_note:
			self.note_widget.reloadNotes()
		self.widget.setCursor(Qt.ArrowCursor)

	def __controller():pass

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------


	def clear(self):
		'''Tells the ViewManager to clear all views belonging to page'''
		self.__log.debug('')

		if not self._internal['built']:
			return

		# Normally, GridLoader._current_filters is used by GridLoader.load() to
		# figure out that filters haven't changed, in order to avoid reloading the
		# exact same data. Set to None to make sure we do load stuff if calling
		# it next time with the same filters as before.
		self.GRID.LOADER._current_filters = None

		self.GRID.views.clear()
		self.GRID.view2().setCursor(Qt.ArrowCursor)

		if hasattr(self, 'clearSubtabs'):
			self.clearSubtabs()
		if self.GUI.detailsTabActive() and self.GUI.detailsTab():
			self.GUI.detailsTab().clear()
			self.GUI.detailsTab().clearGrid()

		self.widget.signal_set_window_title.emit('CLEAR') # todo: not if subtab


	def __grid_rows_selected():pass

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
		view = self.GRID.view()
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


	def selectedEntities(self, quiet=True): # refactored version, ugly one in Page
		self.__log.debug('')
		tm = ttm()
		if not self.ENTITY_LIST2:
			if quiet:
				return []
			self.appCommand('showAppMessage', {'level': 'warn',
			                                   'message': 'No %ss loaded' % self.page_type.lower()})
			return []

		rows = self.GRID.view2().getSelected() # something selected signal
		self.__log.debug('got selection in %s sec' % (ttm()-tm))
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

	def __view_signals():pass


	def onDoubleClicked(self, view, index):
		self.__log.debug('%i/%i' % (index.row(),index.column()))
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
		# Set isLoading to True, to avoid multiple loads. Use a timer to
		# reset this, in case something goes wrong.
		# TODO: This is used on task_sidebar AND shot_page, needs to be cleaned up a bit
		if self.page_type == 'Shot':
			if self._internal['is_loading']:
				raise Exception('Page is already loading')
			self._internal['is_loading'] = True
			def self_loading_false():
				self._internal['is_loading'] = False
			QtCore.QTimer.singleShot(1000, self_loading_false)

		# 2015-02-03 - avoid loading EVERYTHING when actually
		# nothing is selected in SideBar. Seems to have been fixed
		# at some point in the last 3 years, so try to disable this
		##if self.page_type in ('Take','Version','Movie')\
		##   and not self.sidebar.hasFilters():
		##	self._loadlog('no filters - clear grid')
		##	self.clear()
		##	return

		filters = self.sidebar.getSidebarFilters('EntityPage._on_sidebar_filters_changed')

		# Clear all panels before loading new stuff
		if self.GUI.mainTabs.get('entityForm'):
			self.GUI.mainTabs['entityForm'].clear()
		if self.sub_tabs:
			self.sub_tabs.clearTabs()
		if self.notePanel():
			self.loadManager.loadNotes('NO_NOTES_CLEAR_PANEL')

		if not filters or self.empty_filters(filters):
			#raise Exception('yeah okay, so that happened')
			if self.config_page['auto_load'] in (True,1):
				# Clean up this: supposed to show ALL assets etc on load
				# ie show everything when no filters
				# Shot Task Version NO.
				# Asset yes
				raise Exception('we not here')
##				self._loadlog("no filters - show everything")
##				self.load(filters=None, caller='_on_sidebar_filters_changed')
			else:
				self._loadlog('call views clear()')
				self.GRID.views.clear()
		else:
			self.loadManager.megaLoad(filters=filters,
						              caller=caller,
						              load_secret='e39uirejd')

		if self.page_type in ('Shot','Task'):
			self._internal['is_loading'] = False


	def _on_show_contextmenu(self, menu):
		self.__log.debug('')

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

##		if not qshot.SIGCMD_FROM_VIEW and hasattr(menu, 'signal_command'):
##			menu.signal_command.connect(lambda *x: self._command_delegator(*x))

	def gridSelectionChanging(self, gridSelectionData):
		raise Exception('whats this')

	def _onSubTabSelectionChanged(self, subtab, subpage, view, rows):
		self._loadFromSubtabsKaboohm = True
		if rows:
			self._loadManager.loadNotes(rows[0].sourcedata)
		else:
			self._loadManager.loadNotes(None)

	def _onGridMouseReleased(self, view, indexes):
		if self._loadFromSubtabsKaboohm:
			self._loadFromSubtabsKaboohm = False
			view = self.GRID.CONTROLLER.viewManager.currentView
			rows = view.getSelected()
			self.GRID.CONTROLLER.signal_afterSelectionChanged_DATA.emit(view, rows)


	def afterGridSelectionChanged(self, gridSelectionData):
		"""
		Called when Controller.signal_afterGridSelectionChanged is emitted.
		Loads the DetailsTab if required, The same signal is picked up by MainWindow"""
		self.__log.info('afterGridSelectionChanged start')
		sourceRows = gridSelectionData['selectedRowsData']
		if not sourceRows and hasattr(self, 'PARENT_DETAILS_PAGE'):
			self.PARENT_DETAILS_PAGE.clear()
			return
##		if self.GUI.details and self.GUI.details.isVisible()\
##		   and self.page_type!='Project': # Project form has same name as newer Shot Details
##			# This probably is never reached - project switching is done in
##			# entity_scratch.signal_afterGridSelectionChanged, and should be done in project_page
##			# Project form has same name as newer Shot Details
##			# should do this in _after_grid_selection_changed()
##			# if details loading loads more data from db
##			# should do this in _after_grid_selection_changed() if details loading loads more data from db
##			self.__log.debug('call self.GUI.details.set_values')
##			self.GUI.details.set_values(sourceRows) # breakpoint 2016-05-02

		if self.GUI.isFormTab():
			# This probably is never reached - project switching is done in
			# entity_scratch.afterGridSelectionChangedSlot, and should be done in project_page
			# Project form has same name as newer Shot Details
			# should do this in _after_grid_selection_changed()
			# if details loading loads more data from db
			# should do this in _after_grid_selection_changed() if details loading loads more data from db
			self.__log.debug('load form')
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
		self.__log.info('afterGridSelectionChanged done')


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

	def gridSelectionChangedSlot(self, gridSelectionData):
		self

	def afterGridSelectionChangedSlot(self, gridSelectionData):
		data = gridSelectionData
		rows = data['selectedRowsData']
		if hasattr(self, '_afterGridSelectionChangedSlot'):
			# Reroute calls to another method - this is just so we can set
			# breakpoints in one place
			self._afterGridSelectionChangedSlot(gridSelectionData)
			return
		if self.GUI.detailsTabActive():#
			if not thisSuckerIsCalledByDetailsTab:
				# 3i93jd QuickScrub
				import qshot.sm.gui.shotform_scratch as details_scratch
				details_scratch._after_grid_selection_changed(self, view, data['selected'])
				return
		try:
			self.set_load_id(rows)
		except Exception as err:
			print 'Failed to set load_id', repr(err)
			self.LOAD_ID = None

		if self.GUI.sub_tabs is not None:
			if self.page_type=='PublishFile':
				#print 'HACK: self.loadManager.loadSubtabs(rows)'
				return
			self.loadManager.loadSubtabs(rows)

		if rows:
			firstrow = rows[0]
		else:
			firstrow = {}
##			if hasattr(rows[0], 'sourcedata'):
##				sourcedata = rows[0].sourcedata
##			else:
##				sourcedata = rows[0]
##		else:
##			sourcedata = []

		notePanel, infoPanel = self.notePanel(), self.infoPanel()

		if ((notePanel and notePanel.isVisible() and notePanel.width() > 30)
		    or (infoPanel and infoPanel.isVisible() and infoPanel.width() > 30)):
			#if firstrow:
			self.loadManager.loadNotes(firstrow)
			#else:
			#	#self.note_widget.clearNotes()
			#	self.loadManager.loadNotes('NO_NOTES_CLEAR_PANEL')

		self.loadManager.loadWhatever(firstrow)

		if (infoPanel and infoPanel.isVisible() and infoPanel.width() > 30):
			infoPanel.load(firstrow, notePanel.NoteApp.context.notes)


	def _on_received_drop(self, view, cell, dropped):
		"""Signalled fom view (receivedDropShit);  Page.addImage()
		Overidden by Gallery page to add images to gallery."""
		self.__log.debug('')
		import qshot._compat.qgrid_dragdrop
		qshot._compat.qgrid_dragdrop.entityPage_receiveDrop(self, view, cell, dropped)

	def _on_hotkey_pressed(self, hotkey):
		# this method exists below as well
		if hotkey in ('Ctrl+S', 'Ctrl+N', 'Ctrl+R', 'Ctrl+D', 'Ctrl+E', 'Ctrl+K')\
		   and self.notePanel():
			self.notePanel()._on_hotkey_pressed(hotkey)




	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __pages(): pass


	def _after_page_selected(self, previous_page, setUrl=None, **kwargs):
		"""
		Called by PageManager.setPageXXX(). Page has already been switched to and built when this is called.

		If a page is supposed to load data after having been built, that is done from here.

		Also sets the

		The argument `previous_page` is not in use yet, but may be  The previously shown page. NOT IN USE
		This may be used to synchronize selection/entities between pages.
		"""
		self.__log.debug('')



		if not self.widget.children():



			tm = ttm()
			self.build(subtabNameHack=False)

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
			self._loadlog('Do initial load')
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
		self._initialLoadDone = True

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
		self._loadlog('EntityPage._initialLoad')
		if self.page_type==qshot.constants.GALLERY \
		   and 'qshot.gui.main_pages.PageManager' in str(self.widget.parent()):
			warnings.warn('Gallery load - ugliest hack of the week')
			self.loadManager.megaLoad(None, projectname=self.projectname,
						              caller='_initialLoad()',
						              load_secret='sdojwsdjs1')

		if force or self.config_page['auto_load'] \
		   or self.config_page.get('auto_load123') is True:
			# 2.6.6
			##or (getattr(self, 'sidebar', None)\
			##    and self.config_page.get('auto_load_if_filters') is True\
			self.loadManager.megaLoad(None, caller='_initialLoad>',
						              load_secret='sdojwsdjs2')
			self.config_page['auto_load'] = -1 # deprecate?
		if self.sidebar and self.sidebar.hasFilters():
			self.loadManager.megaLoad(None, caller='_initialLoad() - hasFilters',
						              load_secret='sdojwsdjs3')
			self.config_page['auto_load'] = -1 # deprecate?


	def _toggle_views(self, which):
		self.__log.debug('')
		if not self.widget.isVisible():
			self.__log.debug('cancelled; page not visible')
		else:
			self.__log.debug('call controller.views.setLayout')
			self.CONTROLLER.views.setLayout(which)

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __commands():pass

	def somethingHappened(self, what, args):
		print "EntityPage.somethingHappened('%s' **%s)" % (what, args)
		args['page'] = self
		self.widget.signal_somethingHappened.emit(what, args)

	def _on_hotkey_pressed(self, hotkey):
		if hotkey == 'Ctrl+C' and not self.GRID.view().isEditing:
			self.widget.signal_command.emit('copy_link',
						                    {'page': self,
						                     'time_called': time.time(),
						                     'secretArgument':2309309})
		if hotkey == 'Ctrl+V' and not self.GRID.view().isEditing:
			self.widget.signal_command.emit('paste_link',
						                    {'secretArgument':2309309})

		if not hasattr(self, 'sidebar'):
			return
		if self.notePanel() \
		   and hotkey in ('Ctrl+S','Ctrl+R','Ctrl+N','Ctrl+D','Ctrl+K'):
			if hotkey=='Ctrl+N':
				self.gui._ensureNotepanelVisible()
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

	def _command_delegator2(self, operation):
		args = {'entities': self.selectedEntities(),
				'page': self,
				'command2': True,
				'project': self.project}
		self.widget.signal_command.emit(operation, args)

	def signal_from_subtab_2019(self, what, args):
		raise NotImplementedError('signal_from_subtab_2019')

	def _command_delegator(self, what, args):
		self.__log.debug(what)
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
				self.APP.show_warning('Nothing selected.')
				return
			self.APP.open_dir(entities, page=self, **args)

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

		elif (what in ('save'+'_multiple', 'save'+'_multiple_sep2014', 'save'+'_multiple_jan2017')
		      and CONFIG.debugging.grid_save_refactor):
			entity_grid_save_refactor.PAGE_command_delegator(self, what, args)
			return

		elif what=='save'+'multiple':
			if self.page_type=='Shot':
				import qshot.sm.gui.shotform_scratch as scratch
				scratch.save_MULTI_SHITBANG(self, **args)
			else:
				data = []
				for id in args['ids']:
					data.append({'entity_type': self.page_type, 'id': id})

				self.GRID._onDataChanged(column = args['colname'],
				                         rowdata = data,
				                         value = args['value'],
				                         caller = '_command_delegator>save_multiple')

		elif what=='save'+'multiple_sep2014':
			self.GRID._onDataChanged(column = args['key'],
			                         rows = [{'entity_type': x[0], 'id': x[1]}
			                                 for x in args['entities']],
			                         value = args['value'],
			                         highlight = args.get('highlight'),
			                         caller = '_command_delegator>save_multiple_sep2014')

		elif what=='save'+'multiple_jan2017':
			##if self.page_type=='Shot':
			##	import qshot.sm.gui.shotform_scratch as scratch
			##	scratch.save_MULTI_SHITBANG(self, **args)
			self.GRID._onDataChanged(caller='save_multiple_jan2017', **args)
			if 'tm' in args:
				print '_command_delegator SAVE',round(time.time()-args['tm'], 3), 'sec:'
			# from save_multiple_sep2014
			##		if self.page_type == 'Take' and key=='main'
			#    or args.get('reloadGrid')):
			##			self.reloadGridFromPage('saved Take.main')
			##			if self.GUI.subTabParent():
			##				self.GUI.subTabParent().reloadGridFromPage()



		elif what == 'create_xsheet':
			import qshot.entities.shot.page.shot_actions as ac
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
			ac.on_take_created(self, args['take'])

		elif what in ('thumbnail_screengrab', 'gallery_screengrab', 'pasteImage'):
			self.addImage(what, **args)


		elif what=='updateStatusColumn':
			raise DeprecationWarning('hakketasks')
			import qshot.entities.hakketasks.page.hakketasks_cell as cell
			cell.updateStatusColumn(self, **args)
			self.reloadPanel('Task')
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
					raise qshot.FUCK_THIS_SHIT("Cannot pass signal '%s' up to mainWindow" % what)

			"""
			self.appx.window._command_delegator(what, args)

	def appCommand(self, what, args):
		args['page'] = self
		self.appx.app_command(what, args)

	def showAppMessage(self, level, title, message):
		self.appx.app_command('showAppMessage',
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
		self.__log.info(u"EntityPage.addImage(what='%s', paths=%s)" % (operation, operation))
		selected = self.view2().getSelected() or [None]

		if operation in ('thumbnail_screengrab', ):
			import qshot.qt.tank.screen_grab as tankthumb
			dlg = tankthumb.ScreenGrabDialog(self.widget, restrict_16_9=False)
			dlg.grabbedImages.connect(
			    lambda x: self._command_delegator('gallery_screengrab', {'paths': x}))
			dlg.capture()
			dlg.exec_()

		elif operation in ('gallery_screengrab',):
			self._on_received_drop(None, selected[0], paths)

		elif operation=='pasteImage':
			paths = []
			mimedata = QtGui.QApplication.clipboard().mimeData()
			if mimedata.hasImage():
				paths = (Path().tempdir() / 'pasted_image.png').append_date(now=True)
				image = QtGui.QApplication.clipboard().image()
				image.save(paths)
			elif mimedata.hasUrls():
				paths = [url.toLocalFile() for url in mimedata.urls()]
				#self._on_received_drop(None, selected[0], paths)
			else:
				self.APP.show_warning('No image found in memory')
				return

			# Add the image to Qshot. This just uses the same code as the drag'n drop
			# functionality. A bit ugly, but gets the job done
			self._on_received_drop(None, selected[0], paths)

	def cmd_thumbnail_command(self, operation):
		self.__log.debug(u"EntityPage.cmd_thumbnail_command(what='%s')" % operation)
		entities = self.selectedEntities()
		try:
			self.appx.thumbnail_command(operation, entities)
			self.reloadGrid(caller='cmd_thumbnail_command>%s'%operation)
		except Exception as err:
			self.appx.show_error(err)
			self.appx.raise_exception(err)


	def cmd_open_dir(self, paths='', use_view_under_mouse=False):
		self.__log.debug(u"EntityPage.cmd_open_dir(paths=%s)" % paths)
		if self.page_type=='Asset':
			self._command_delegator('open_dir_2018', {})
			return
		if paths:
			raise qshot.ArgumentError('Okay, paths ARE being passed to cmd_open_dir')

		if use_view_under_mouse:
			rows = self.CONTROLLER.viewUnderMouse().getSelected()
			raise Exception('not Implemented')
		else:
			rows = self.GRID.views.currentView.getSelected()

		if not rows:
			self.showAppMessage('warn', '', 'Nothing selected.')
			return

		if len(rows) > 10 and not self.appx.gui.show_question(
			'Are you sure you want to open %i folders?' % len(rows),
			'Lots of folders'):
			return

		entities = [x.sourcedata for x in rows]
		self.appx.gui.open_dir(entities)


	def cmd_create(self):
		self.__log.debug('')
		def after_save(records):
			new_ids = [r['id'] for r in records]
			# Just reloading won't work in some cases, so make a new filter whereby we
			# load all currently loaded rows, plus the entity that was just created
			load_ids = [x['id'] for x in self.ENTITY_LIST2]
			load_ids.extend(new_ids)

			self.megaLoadFromPage(filters = {'conditions': {'conditions': [['id', 'is', load_ids]],
						                            'operator': 'and'},
						             'operator': 'and'},
			                      caller = 'cmd_create',
			                      load_secret = 'asdkjaskdjakjd',
			                      select_rows = new_ids,
			                      emit_selection_changed = True)

			if self.page_type == 'Asset':
				# stupid hack
				import qshot.entities.asset.page.asset_columns as asscol
				asscol.refresh_sidebar_after_adding_new_asset_type(self)


		import qshot.gui.create_entities as cr
		gui = cr.show_dialog(self.widget, self.appx, self.page_type,
				             project=self.projectname)
		gui.after_save.connect(after_save)
		self._pageWindows.setdefault('createEntity',[])
		self._pageWindows['createEntity'].append(gui)


	def set_focus_searchfield(self):
		self.__log.debug('')
		self.GUI.page_layout.sidebarParent.search_lineedit_UGLY.setFocus()

	selectedEntities = get_selected_entities

	def notePanel(self, lazy=False):
		if lazy:
			warnings.warn('notePanel lazy not implemented')
		if self.GUI.sidePanel:
			panel = self.GUI.sidePanel.tabs.get('NotePanelXYZ')
			if panel:
				if 'LazyWidget' not in str(panel):
					return panel.content
				elif lazy:
					return panel

	def infoPanel(self, lazy=False):
		if lazy:
			warnings.warn('infoPanel lazy not implemented')
		if self.GUI.sidePanel:
			return self.GUI.sidePanel.tabs.get('Movie')

	def noteApp(self, lazy=False):
		panel = self.notePanel()
		if 'LazyWidget' not in str(panel):
			return panel.NoteApp

	def _debug_info(self, detailed=True):
		errlog = {'-pageType':    self.page_type,
				  '-projectname': self.projectname,
				  '-is_subtab':   self.GUI.isSubTab(),
				  '-is_subtab':   self.GUI.isFormTab()}
		if detailed:
			errlog.update({'-current_filters': self.GRID._current_filters,
						   '-entitylist': [x.get('ID') for x in self.GRID.ENTITY_LIST2],
						   '-selected': [x['id'] for x in self.selectedEntities()]})
		return errlog



class EntityPage2(EntityPage):
	__log = _loggers.register_logger(_LOGNAME+'.EntityPage2')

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

	             # GRID ARGUMENTS.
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
		self.__log.debug('-----------------------------------------')
		self.__log.info('%s.__init__()' % self.__class__.__name__)
		self.DICT = self.__dict__

		# We register each page as widgets in the app, even though they're not
		# actually QWidgets. Doesnt matter (for now)
		self.app = self.appx = qshot.core.connect_to_app2(self, APPX, 'Page')
		isinstance(APPX, qshot.application.QshotApp)

		self._app_id = app_id # deprecating
		self.objectName2018 = QtGui.setObjectName2018(self, objectName2018)


		# Don't think this matters - self.appx.global_config will have changed after restart
		##if config_global and config_global is not self.appx.global_config:
		##	warnings.warn(qshot.ArgumentError('config_global'))

		#app_id = self.appx.__id__
		config_global = self.appx.global_config

		isinstance(self.appx, qshot.core.Application)

		# Store references to windows that are children of this page
		self._pageWindows = {}

		self.project = project
		self.projectname = project['code']

		self.appx.registry.pages_complete[self.objectName2018] = self
		self._parentPage = parentPage

		# _internal['built'] will be set to True when page contents
		# are built, upon selecting the page
		self._internal = {'built': False,
				          'is_loading': False,
				          'initialLoadDone': False}

		# ----------------------------------------------------------------------
		# this is passed to all children
		self.config_global = self.app.global_config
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
		                              pageArguments = pageArguments,
		                              NEW_FUCKSTYLE = True)

	def _setPageId(self, *args, **kwargs):
		raise qshot.FUCK_THIS_SHIT('_setPageId')


from qshot.lib.dicts import sdict
class PageConfig(sdict):
	_pageTypeSpecific = {
	    'has_sidebar':     'Task Shot Asset Cut Movie Note Playlist Project Take Version'.split(' '),


	    'has_subtabs':     ('Task Shot Asset Assetfile Computer Movie Note Playlist '
	                        'Project PublishFile Sequence Task Version').split(' '),


	    'has_notes':       ['Asset',  'Sequence', 'Shot', 'Take', 'Version', 'Task', 'Note'], # 'Scene', 'Playlist', 'Cut', 'Movie', 'Assetfile',
	    'auto_load':       ('Asset Computer Config FileStructure Note Project PublishEvent'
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
	}
	_hideInSubtabs = [k for k in _pageTypeSpecific.keys() if k not in ('has_retire','has_editMenu')]

	_defaultValues = {
	    'sidebar_width': 280,
	}

	def __init__(self, owner, config_page_passed, subTab,
		         gridConfig, config_global, config_overrides, pageArguments=None,
	             NEW_FUCKSTYLE = False):
		if NEW_FUCKSTYLE:
			self.newFuckStyle(owner, config_page_passed, subTab,
			                  gridConfig, config_overrides, pageArguments)
			self._NEW_FUCKSTYLE = True
		else:
			self.oldFuckStyle(owner=owner, config_page_passed=config_page_passed,
			                  subTab=subTab, gridConfig=gridConfig,
			                  config_global=config_global,
			                  config_overrides=config_overrides)
			self._SHITTY_OLD_SHIT = True

	def __getattr__(self, key):
		if key=='name':
			# Debug hack: name property has been renamed for easier tracking.
			return self.objectName2018
		else:
			return self.__dict__[key]
	__getitem__ = __getattr__


	def newFuckStyle(self, owner, config_page_passed, subTab,
	                 gridConfig, config_overrides, pageArguments):
		if config_page_passed:
			raise qshot.FUCK_THIS_SHIT('config_page_passed')
		del(config_page_passed)

		pageArguments2 = {}
		pageArguments_novalue = {}
		for k, v in pageArguments.items():
			if v is None:
				pageArguments[k] = pageArguments.pop(k)
			else:
				pageArguments2[k] = v

		self.classes = config_overrides.get('classes', {})
		pageConfig       = config_overrides.get('pageConfig2017', {})
		self.is_subtab = subTab

		if 'gridConfig' in pageConfig:
			raise qshot.FUCK_THIS_SHIT("'gridConfig' in pageConfig")
		self.gridConfig = config_overrides.get('gridConfig2017', {})
		self.gridConfig['config_global'] = owner.config_global
		self.gridConfig['config_page'] = self
		if gridConfig:
			self.gridConfig.update(gridConfig)

		del(config_overrides, subTab, gridConfig)


		# Just grab some shit from parent page
		self.page_type = owner.page_type
		self.project = owner.project
		self.projectname = owner.projectname
		self.objectName2018 = owner.objectName2018
		self.config_global = owner.config_global
		del(owner)

		for k, v in pageArguments2.items():
			self[k] = v

		for k, v in pageConfig.items():
			if k not in self:
				self[k] = v

##		# Apply defaults or overrides
##		for k in ('auto_load', 'has_sidebar', 'has_subtabs', 'has_notes',
##		          'viewLayout_box', 'viewLayout_card', 'has_toolbar',
##		          'has_details', 'sidebar_width'):
##			if k in pageConfig:
##				self.__dict__[k] = pageConfig.pop(k)
##				pageArguments.pop(k)
##			else:
##				self[k] = pageArguments.pop(k)

		# Apply entity_type specific overrides
		for k, types in self._pageTypeSpecific.items():
			if k not in self:
				override = pageArguments.pop(k, None)
				if override is None:
					self[k] = self.page_type in types
					print 'default',k,self[k]
				else:
					self[k] = override
					print 'override',k,override

		for k, v in self._defaultValues.items():
			if k not in self:
				self[k] = v

		for k in pageArguments_novalue:
			if k not in self:
				raise Exception(k)
		del(pageArguments_novalue)

		self.setLoadLimit()
		self.has_details = self._setHasDetails()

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

	def _setHasDetails(self):
		if self['page_type']=='Shot'\
		   and not self['is_subtab']:
			if self['projectname'] in ('solan2','solan3','hakkebakke', 'odd',
			                           'hakkebakke_purgatory', 'solan3_purgatory'):
				return True
			else:
				return self['projectname']=='kutoppen' \
				       and qshot.USERNAME in ('jo','arnfinn','morten')


	def oldFuckStyle(self, owner, config_page_passed, subTab,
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

		default_gridConfig_overrides = config_overrides.get('gridConfig', {})\
			or config_overrides.get('config',{}).pop('gridConfig', {})
		h.dict_update(gridConfig, default_gridConfig_overrides)

		self.gridConfig = gridConfig
		gridConfig['config_page'] = self
		# ----------------------------------------------------------------------

		if config_page_passed:
			if owner.page_type != 'Version'\
			   and owner.page_type!='Shot':# and not hasattr(owner: # Details._build_entity_subpage passes config_page
				print 'config_page_passed: Aha, so you ARE passing shit there' # breakpoint 2016-02-02
			self.update(config_page_passed) # breakpoint 2017

		config_page = self.__dict__

		config_page['gridConfig'] = gridConfig
		gridConfig['config_page'] = config_page

		h.dict_update(config_page, self._config_overrides.get('config', {}))
		config_page.update({
			'page_type':    owner.page_type,
			'app_id':       owner._app_id,
			'objectName2018': owner.objectName2018,
			#'name':         widget_name or ('%s-%s' % (projectname, self.page_type) \
			#                                if projectname else self.page_type),
			'project':      owner.project,
			'projectname':  owner.projectname,
		    'project_id':   owner.project['id'],
			'config_global':owner.config_global,
			#'initialView':  initialView,
			'is_subtab':    subTab,
			#'select_initial_entity': select_initial_entity,
			'hello':       'dkjsiw3u'
		})

		config_page['classes'] = _DEFAULT_CLASSES.copy()
		config_page['classes'].update(self._config_overrides.get('classes', {}))

##		for key, pages in GUI_CONFIG.pages.items():
##			# Some gui settings are stored in qshot.configg.gui
##			#   has_retire has_details_tabXXX has_text_search has_notes has_edit_entity
##			#	has_add_entity has_tabs has_movie has_open_dir
##			# Add these if they haven't been passed or set in page override
##			if key not in config_page:
##				config_page[key] = config_page['page_type'] in pages

		if hasattr(owner, '_defaults'):
			print Exception('oh, so you do have')
			for k, v in owner._defaults.items():
				if k not in config_page:
					config_page[k] = v

		# default page config
		# textsearch_minimumLength has_toolbar has_sidebar has_notes viewLayout_box
		# has_details has_subtabs viewLayout_card sidebar_width auto_load textsearch_delay
		# These are often overridden in Page._config_overrides
		for k, v in GUI_CONFIG.default_page_config.items():
			if k not in config_page:
				config_page[k] = v

		if config_page:
			# configs that are passed explicitely to this constructor trump everything else
			for k, v in config_page.items():
				if isinstance(v, dict):
					# eh, so should we update the dict if values not present or what?
					config_page.setdefault(k, {})
					for kk, vv in v.items():
						config_page[k][kk] = vv
				else:
					config_page[k] = v

		# enableDragXXX, acceptDropXXX
		for k, v in GUI_CONFIG.grids.items():
			if isinstance(v, dict):
				gridConfig[k] = v.get(owner.page_type, v['default'])
			elif k not in gridConfig:
				gridConfig[k] = \
					config_page['page_type'] in GUI_CONFIG.grids[k]

		#gridConfig = config_page['gridConfig']
		if ('enableDragXXX' not in gridConfig and config_page['has_notes'])\
		   or (self.project and self.project['code']=='solan2' \
			   and self.page_type == 'Shot'):
			#qshot.PRINT('WARNING: Forcing dragEnabled on page with Notes', dev=True)
			warnings.warn('WARNING: Forcing dragEnabled on page with Notes')
			gridConfig['enableDragXXX'] = True

		self.setLoadLimit()
		self.has_details = self._setHasDetails()

		for k,v in self._pageTypeSpecific.items():
			#if k not in self:
			if k in self._hideInSubtabs and subTab:
				self[k] = False
			else:
				self[k] = self.page_type in self._pageTypeSpecific[k]

		#for k in ('has_sidebar','has_open_dir', 'has_subtabs'):
		#	self[k] = self.page_type in self._pageTypeSpecific[k]
		if 'sidebar_width' not in self:
			self.sidebar_width = 280



class __Wrapper(object):
	def __init__(self, page):
		p = self.page = page
		self.pageWidget = page.widget
		self.pageConfig = page.config_page
		self.project = p.project
		self.selectedEntities = p.selectedEntities
		#self.panels = page.allThemPanels()
		self.sidePanel = page.GUI.sidePanel
		self.sideBar = page.sidebar
		self.subTabs = page.sub_tabs
		self.grid = page.GRID
		self.gridController = page.CONTROLLER
		self.toolBar = page.toolBar
		self.sidePanelLayout = page.GUI.page_layout.mainSplitter_contentRightLayout

		if p.appx:
			key = '%s/%s' % (p.projectname, p.page_type)
			if p.GUI.isSubTab():
				p.appx.gui.registry.subpages[key] = p, self
			else:
				p.appx.registry.pages[key] = p, self


def __onSwitchTabsRight(self, tabnum):
	activeTab = self.sidebar_right_tabwidget.currentWidget()
	selected = self.get_selected_entities(quiet=True)
	className = activeTab.__class__.__name__
	if className == 'NoteWidget':
		if selected:
			# stupid ugly hack shit
			self._loadManager.loadNotes(selected[0])
		else:
			self.noteApp.clear_context()
			self.note_widget.box.clearNoteEdit() # breakpoint 2017-04-16
		#self.note_widget.headerWidget.titleLabel.show()
	elif className=='MoviePanel':
		if selected:
			self._loadManager.loadMoviePanel(selected[0])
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