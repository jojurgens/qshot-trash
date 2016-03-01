__all__ = [ 'EntityPage' , 'LoadManager' , 'EntityPage_mainWidget' ]

import sys, os, time, datetime
import imp
ttm = time.time
from copy import deepcopy
_now = datetime.datetime.now
import socket

from qshot.qt import QtCore, QtGui#, QtWebKit
Qt, pyqtSignal = QtCore.Qt, QtCore.pyqtSignal

from qshot.gui.splashscreen import SPLASH
SPLASH.showMessage('Loading entity_page ', True)
import qshot
SPLASH.showMessage('Loaded qshot', True)
import qshot.config_tasks
SPLASH.showMessage('Loaded config_tasks', True)
from qshot import _get_page_module
SPLASH.showMessage('Loaded _get_page_module', True)
import qshot.lib.helpers as h
SPLASH.showMessage('Loaded helpers', True)
import qshot.qt.qthelpers as qth
SPLASH.showMessage('Loaded qthelpers', True)
from qshot.qt.color import Color2
SPLASH.showMessage('Loaded color', True)
import qshot.configg.gui as config2
SPLASH.showMessage('Loaded config2', True)

import qshot.loggers as loggers
import qshot.loggers as _loggers
_LOGNAME = loggers.get_logname(__file__)
SPLASH.showMessage('Loaded loggers', True)

import qshot.qgrid.controller
SPLASH.showMessage('Loaded qgrid.controller', True)

import qshot.gui.menus
SPLASH.showMessage('Loaded gui.menus', True)
import qshot.gui.toolbar3 as toolbar
SPLASH.showMessage('Loaded toolbar', True)
import qshot.qt.widgets.stateful
SPLASH.showMessage('Loaded toolbar', True)

LABELS = False
if qshot.__version__.startswith('2'):
	from qshot import Path
	compatibilityshit = Path(qshot.ROOT, 'gui/widgets/__init__.pyc')
	if compatibilityshit.exists():
		[p.delete() for p in compatibilityshit.parent.files('*.pyc')]
		compatibilityshit.parent.rmdir()
		raise Exception('An error occurred. Please restart')
from qshot.gui.widgets import RotatedLabel

SPLASH.showMessage('Loaded qshot.gui.widgets')

from qshot.lib.qpath import Path
import qshot.config as CONFIG
import qshot.configg.gui as CONFIG2
import qshot.icons2 as qicons
import qshot.gui.pages.entity_page_SCRATCH as SCRATCH
import qshot.gui.pages.entity_page_gui as entity_page_gui

if 'qshot-dev' in __file__:
	RELOAD = reload
else:
	RELOAD = lambda x: x



class SignalSlotManager(object): # deprecate
	__log = loggers.register_logger(_LOGNAME+'.SignalSlotManager')
	def __init__(self, daddy):
		self.__log.debug('')
		self.daddy = daddy
		self.connections = {}

	def connect(self, sender, signal, receiver, slot, lambda_=None):
		self.__log.debug('')
		if lambda_:
			getattr(sender, signal).connect(lambda_)
		else:
			getattr(sender, signal).connect(getattr(receiver, slot))

		sender_name = sender.__class__.__name__
		receiver_name = receiver.__class__.__name__

		self.connections[(sender_name, signal, receiver_name, slot)] \
		    = (sender, signal, receiver, slot)

		return 'Connect %s.%s > %s.%s' \
		       % (sender_name, signal, receiver_name, slot)





class LoadManager(object):
	__log    = loggers.register_logger(_LOGNAME+'.LoadManager')
	def __init__(self, page):
		self.page = page

	def delayedLoadPanels(self, rows): # 3i93jd QuickScrub
		if isinstance(rows[0], list):
			rows = rows[0]
		self.page._after_grid_selection_changed_DATA(None, rows,
	                                       thisSuckerIsCalledByDetailsTab=True)

	def loadSubtabs(self, rows, LOAD_ID):
		self.__log.debug('call load on subtabs')
		if not rows:
			self.page.sub_tabs.clear()
			return

		if 'sourcedata' in rows[0]:
			rows = [r.sourcedata for r in rows]
		self.page.sub_tabs.load(rows,
		                        self.page.projectname, seqname='', what='',
		                        LOAD_ID = LOAD_ID)

	def loadNotes(self, sourcedata):
		# TODO: Better testing of whether it's visible
		import qshot.entities.note.note_sidepanel_scratch as note_sidepanel_scratch
		if CONFIG.debug['reload_notes']:
			reload(note_sidepanel_scratch)#

		self.__log.debug('call load on NotePanel')
		note_sidepanel_scratch.PANEL_load_notes(self.page.note_widget,
	                                            self.page.page_type,
	                                            sourcedata)
	def loadCutInfo(self, sourcedata):
		self.page.cutInfoPanel.load(sourcedata)# 2.37 load refactor

	def loadMoviePanel(self, sourcedata):
		self.page.movie_view.load(sourcedata)# 2.37 load refactor


_DEFAULT_CLASSES = {
    'GridContextMenuX': qshot.gui.menus.ViewContextMenu,
    'GridContextMenuX_module': qshot.gui.menus,
    'fistFUCK': 123
}



class EntityPage(entity_page_gui.EntityPage_Gui):
	__log = _loggers.register_logger(_LOGNAME+'.EntityPage')
	_loadlog = _loggers.LOADLOG
	_loadlog2 = _loggers.LOADLOG2

	_config_overrides = {}
	_defaults = {}
	_column_config = None
	_PAGE_IDS = {}
	_loadManagerClass = LoadManager
	_PAGES_BY_NAMES = {}

	# def _setCustomTabOrder(self):
	# def focused(self):


	def __init__(self, parent,
	             project = None,
	             projectname = '',
	             app_id = None,
	             beta = None,
	             config_page = None,
	             config_global = None,
	             initialView = '',
	             widget_name = '',
	             parentPage = None, # PARENT GRID HACK
	             select_initial_entity = None,
	             is_subtab = False,
	             **swallow):
		tm = ttm()
		self.__log.critical('%s.__init__()' % self.__class__.__name__)
		self.DICT = self.__dict__
		self._PAGE_IDS[len(self._PAGE_IDS)] = self
		self._PAGE_ID = len(self._PAGE_IDS)
		self._parentPage = parentPage
		self._initial_load_done = False
		self._loadManager  = self._loadManagerClass(self)
		self._pageWindows = {}

		self._setObjectName(project, projectname, widget_name)

		if not app_id:
			raise ValueError('app_id')
		if project and not isinstance(project, dict):
			raise TypeError('project')

		# ----------------------------------------------------------------------
		# this is passed to all children
		self.config_page = {}
		self.config_page.update(self._config_overrides.get('config', {}))

		self.config_page.update({
		    'page_type':    self.page_type,
		    'app_id':       app_id,
		    'name':         self._NAME,
		    'project':      project,
		    'projectname':  projectname,
		    'config_global':config_global,
		    'initialView': initialView,
		    'is_subtab':   is_subtab,
		    'select_initial_entity': select_initial_entity
		})


		try:
			if project['code']=='solan2' and self.page_type == 'Shot':
				self.config_page['gridConfig']['enableDragXXX'] = True
		except:
			pass

		self._current_filters = qshot.NO_VALUE
		self.note_widget = None
		self.movie_view = None
		self._is_loading = False
		#self.DADDY = parent

		self._app_id = app_id
		self.project = project
		self.projectname = projectname
		self.args = locals().copy()
		del(self.args['self'], self.args['projectname'])
		self.SIGNALS = SignalSlotManager(self)

		self.config_page['classes2'] = _DEFAULT_CLASSES.copy()
		self.config_page['classes2'].update(self._config_overrides.get('classes', {}))

		self._set_config(config_global, config_page)

		import _stuff
		self.widget = _stuff.EntityPage_mainWidget(parent, self)
		self.widget.setContentsMargins(1,1,0,1) # ltrb
		self.widget.daddy = self

		# will be set to True when page contents are built, upon selecting the page
		self._built = False
##		print 'INIT PAGE', self.page_type, round(ttm()-tm, 3)

	def _debug_info(self):
		self


	def sourceDataX(self, grid=None):
		"""Used by 2.4 only"""
		id_grid = id(self.ENTITY_LIST2)
		id_page = id(self.GRID.ENTITY_LIST2)
		id_cont = id(self.CONTROLLER.DATA.sourceData)
		self.CONTROLLER.sourceData
		if not id_grid == id_page and id_page is id_cont:
			print 'sourcedata mismatch'
		if grid:
			return self.GRID.ENTITY_LIST2
		return self.ENTITY_LIST2


	def _set_config(self, config_global, config_page):
		self.config_global = config_global

		for k, v in self._defaults.items():
			if self.args.get(k) is None:
				print 'HEY, its in use after all'
				self.args[k] = self.config_page['page_type'] in values

		for key, pages in config2.pages.items():
			if key not in self.config_page:
				self.config_page[key] = self.config_page['page_type'] in pages

		for k, v in self._defaults.items():
			if k not in self.config_page:
				self.config_page[k] = v

		for k, v in config2.default_page_config.items():
			if k not in self.config_page:
				self.config_page[k] = v

		if config_page:
			# configs that are passed explicitely to this constructor trump everything else
			for k, v in config_page.items():
				if isinstance(v, dict):
					if self.config_page.get(k, -38837837) is None:
						# hmmm... how did this happen? bug 2014-08-21 qshot 2.2.6
						self.config_page[k] = v
					else:
						# eh, so should we update the dict if values not present or what?
						self.config_page.setdefault(k, {})
						for kk, vv in v.items():
							self.config_page[k][kk] = vv
				else:
					self.config_page[k] = v

		if 'gridConfig' not in self.config_page:
			self.config_page['gridConfig'] = {}

		for k, v in config2.grids.items():
			if k not in self.config_page['gridConfig']:
				self.config_page['gridConfig'][k] = \
				    self.config_page['page_type'] in config2.grids[k]


	# def _get_module(self, projectname, what):

	# def _build_pagelayout(self):

	def _hacky_sidebar_right_tabs(self, pg):
		"""Make NoteWidget tearoffable"""
		self.__log.debug('')
		sillyHackFrame = QtGui.QWidget(self.widget)
		pg._layout_right.addWidget(sillyHackFrame)
		layout = QtGui.QVBoxLayout(sillyHackFrame)
		sillyHackFrame.setContentsMargins(0,0,0,0)
		layout.setContentsMargins(0,0,0,0)
		pg._layout_right.setContentsMargins(5,0,0,0) # ltrb

		from qshot.gui.pages.entity_tabs import TearOffableTabWidget
		TAB = TearOffableTabWidget(self.widget,
		                           self.objectName()+'/rightSidebarBaby',
		                           paintTearoffButton=False)
		TAB.setTabPosition(QtGui.QTabWidget.East)
		TAB.setDocumentMode(config2.look['documentMode'])
		CONFIG._set_tooltip(TAB, 'right side QTabWidget 023302')
		layout.addWidget(TAB)

		def restoreNoteWidget(*x):
			layout.addWidget(TAB)
			self.page_layout._widget_right.show()
		TAB.signal_window_torn_off.connect(lambda: self.page_layout._widget_right.hide())
		TAB.signal_restore_panel.connect(restoreNoteWidget)

		return layout, TAB

	# def build(self):


	# def _build_sidebar_details_form(self):


	# def _build_details_tab(self):


	def _on_switch_tabs(self, tabnum):
		self.__log.debug('')
		if tabnum == 1:
			if isinstance(self.tab_details, entity_page_gui.LazyWidget):
				#self._lazy_widget_detailsTab = self.tab_details # preserve refer
				self.tab_details = self.tab_details.build()

			selected = self.get_selected_entities(quiet=True)
			if selected:
				self.tab_details.set_entity(selected[0])
			elif self.ENTITY_LIST2:
				self.tab_details.set_entity(self.ENTITY_LIST2[0])
			else:
				self.tab_details.clear()
		elif tabnum==0:
			if hasattr(self, 'tab_details') and self.tab_details.__dict__.get('DIRTY'):
				self.tab_details.clear()
				if self.tab_details.DIRTY:
					self.reloadGrid(caller='_on_switch_tabs')
					self.tab_details.DIRTY = False


	# def _build_note_panel(self):


	# def _set_toolbar(self):#, width=None, height=None):


	# def _add_view(self):


	# def _after_build(self): # signal?


	def _init_slots_after_build(self):
		self.__log.debug('')
		# connect to contextMenu signal on view

		if hasattr(self, 'CONTROLLER'):
			# todo 2.0: move to subpage
			for view in self.CONTROLLER.views.views():
				self.__log.debug(self.SIGNALS.connect(
				    view, 'showingContextMenu', self, '_on_show_contextmenu'))

				#for view in self.CONTROLLER.views.views():
				if hasattr(view, 'showingTaskMenu'):
					self.__log.debug(self.SIGNALS.connect(
					    view, 'showingTaskMenu', self, '_on_show_taskmenu'))

			self.__log.debug(self.SIGNALS.connect(
			    self.CONTROLLER.VIEW.header(), 'sectionResized', self, '_on_view_changed'))

			self.__log.debug(self.SIGNALS.connect(
			    self.CONTROLLER.VIEW.header(), 'sectionCountChanged', self, '_on_view_changed'))

			def emit_data_loaded(x):
				self.__log.debug('EntityPage emit data_loaded')
				self.widget.signal_data_loaded.emit(x)
			self.CONTROLLER.signal_dataLoaded.connect(emit_data_loaded)


			# selection changed signals:
			# controller.selectionChanged routes all selectionChanged from grids
			# through one signal. Passes view and list of a selection dicts
			if CONFIG.EMIT_DATA:
				self.CONTROLLER.signal_selectionChanged_DATA.connect(
				    self._on_grid_selection_changed_DATA)
				self.CONTROLLER.signal_selectionChanged_DATA.connect(
				    lambda *x: self.widget.signal_view_selection_changed_DATA.emit(self, *x))
				self.CONTROLLER.signal_afterSelectionChanged_DATA.connect(
				    lambda *x: self.widget.signal_after_view_selection_changed_DATA.emit(self, *x))
			if CONFIG.EMIT_INDEXES:
				self.CONTROLLER.signal_selectionChanged_INDEXES.connect(
				    lambda *x: self.widget.signal_view_selection_changed_INDEXES.emit(self, *x))
				#self.CONTROLLER.signal_afterSelectionChanged_INDEXES.connect(
				#    lambda *x: self.widget.signal_after_view_selection_changed_INDEXES.emit(self, *x))
			self.CONTROLLER.signal_command.connect(lambda *x: self._command_delegator(*x))

			self.CONTROLLER.signal_doubleClick.connect(
			    lambda *x: self.widget.signal_view_doubleclicked.emit(*x))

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
			self.widget.signal_got_sequence_list.connect(self.sidebar.fill_seqlist) # breakpoint 2015-09-11

		self.views().gridView.receivedDropShit.connect(self._on_received_drop)
		self.views().boxView.receivedDropShit.connect(self._on_received_drop)

		def _afterLoad(*x):
			self.__log.debug('EntityPage > call self.GRID._afterLoad')
			self.GRID._afterLoad(*x)
		self.widget.data_loaded.connect(_afterLoad) # when is this used?

		if hasattr(self, '_mixin__init_slots_after_build'):
			self._mixin__init_slots_after_build()

	def tear_off_grid(self, parent=None):
		if parent:
			parent.addWidget(self.view().parent())
	def __query_gui(): pass

	def hasMainTabs(self):
		return self.page_type=='Shot'\
			   and not self.config_page['is_subtab']\
		       and self.projectname in ('solan2','hakkebakke', 'odd',
		                                'hakkebakke_purgatory')

	def isMainTab(self):
		return not hasattr(self, 'PARENT_DETAILS_PAGE')

	def isSubTab(self):
		return hasattr(self, 'HACKSHIT_EntityTab')

	def subTabParent(self):
		if not self.isSubTab():
			return
		return self.HACKSHIT_EntityTabWidget_Page

	def currentMainTab(self, errors='ignore'):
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

	def detailsTabActive(self):
		if hasattr(self, 'PARENT_DETAILS_PAGE'):
			return self.PARENT_DETAILS_PAGE.DADDY.detailsTabActive()
		if hasattr(self, 'tab_details'):
			return self.currentMainTab(errors='ignore') is self.tab_details
		return False

	def detailsTab(self):
		if hasattr(self, '_parentPage'):
			return self
		if self.hasMainTabs():
			return self.tab_details

	def _setObjectName(self, project, projectname, widget_name):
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
	         maintain_selection=True, caller='EntityPage'):
		self.__log.critical("%s.load() - caller: %s" % (self.__class__.__name__, caller))
		self.CONTROLLER.signal_load_called.emit(self, filters or {})

		if hasattr(self, 'step'):
			self.GRID.STEPSTEPSTEP = self.step
		filters = filters or self.get_filters('load')

		self.GRID.load(filters,
		               clear=clear,
		               force=force,
		               inject=inject,
		               caller=caller)
		self.widget.setCursor(Qt.ArrowCursor)

	def reloadGrid(self, *args, **kwargs):
		self.GRID.reload(*args, **kwargs)

	def _onDataLoaded(self, sourceData):
		# TODO: DONT RECEIVE SOURCEDATA?
		if CONFIG.TASK_TOTAL and self.config_page['page_type']=='Task':
			sourceData = self.CONTROLLER.sourceData()
			bottomBar = self.CONTROLLER.viewManager.bottomBar
			bottomLabel = self.CONTROLLER.viewManager.bottomLabel
			if sourceData.count == sourceData.total_count:
				bottomBar.hide()
			elif sourceData.limit:
				bottomLabel.setText(('Showing %i of %i items - '
				                     '<a href="bah" style="color:lightBlue"> Load All</a>') \
				                    % (sourceData.count,sourceData.total_count))
				bottomBar.show()
			else:
				bottomBar.hide()

		if self.hasMainTabs():
			try:
				self.tab_details._load_shot_grid
			except: # TypeError
				# probably not built yet
				return
			self.tab_details._load_shot_grid(self.ENTITY_LIST2,
			                                 self.GRID._current_filters)
		#self.get_sequences(self.projectname)


	def clear_subtabs(self):
		# this only affects bottom subtabs, or what?
		self.__log.debug('')
		if self.sub_tabs:
			self.sub_tabs.clear()

	def reloadSubtabs(self):
		# Cheap hack
		v = self.GRID.view2()
		rows = self.ENTITY_LIST2
		self._after_grid_selection_changed_DATA(v, rows)


	def get_filters(self, caller='?'):
		self.__log.debug('')
		caller += '/EntityPage.get_filters'
		if self.sidebar:
			return self.sidebar.get_filters(caller)
		elif hasattr(self.toolBar, 'get_filters'):
			return self.toolBar.get_filters(caller)


	@property
	def ENTITY_LIST2(self):
		#try:
		return self.GRID.ENTITY_LIST2
##		except:
##			print '-'*80
##			print 'enity_list FAIL', self, self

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
			self.__log.debug("SIGNAL: Page.get_sequences > emit got_sequences([%s])" \
			              % len(self.sequences))
			self.widget.signal_got_sequence_list.emit(self.sequences)

		return self.sequences


	def get_info(self):
		if not hasattr(self, 'GRID') or not self.GRID.ENTITY_LIST2:
			return ''
		count_all = len(self.GRID.ENTITY_LIST2)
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


	def set_task_value(self, entities, step, key, value):
		# entities is eg (entity.id, Task), eg Shot.id, Asset.id
		# this wont work with multiple tasks
		# NOOO. entity id if not task exists, huh?
		self.__log.debug('')
		self.widget.setCursor(Qt.BusyCursor)

		import qshot.api.task as api_task
		kwargs = {str(key): value}
		tasks = api_task.create_or_update(step, entities, **kwargs)
		tasks = [t.extract() for t in tasks]

		if CONFIG.INJECT:
			self.GRID.inject_task(tasks, step, key, value)
		else:
			self.reloadGrid('after task saved', busyCursor=False)
		self.widget.setCursor(Qt.ArrowCursor)


	def set_task_multiple_values(self, entities, step, values):
		self.widget.setCursor(Qt.BusyCursor)
		assert isinstance(values, dict)

		import qshot.api.task as api_task
		for k, v in values.items():
			values[str(k)] = v
		api_task.create_or_update(step, entities, **values)

		self.reloadGrid('after task saved', busyCursor=False)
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

			if hasattr(self, 'clear_subtabs'):
				try:
					self.clear_subtabs()
				except Exception as err:
					print 'ERROR: self.clear_subtabs', err
			self.widget.signal_set_window_title.emit('CLEAR') # todo: not if subtab

			if self.detailsTabActive() and self.isMainTab():
				self.tab_details.clear()
				self.tab_details.clearGrid()


	def new_rows(self, ids):
		self.__log.debug('maintain selection: %s'%ids) # breakpoint 2015-09-11

		indexes = []
		view = self.view()
		for index in view.getRows(indexes=True):
			item = index.internalPointer()
			if item.isGroupingRow:
				continue
			id = item.get('id')['value']
			if id in ids:
				indexes.append(index)
		view.selectRows(indexes)


	def get_selected_entities(self, quiet=False): # refactored version, ugly one in Page
		self.__log.debug('')
		if not self.ENTITY_LIST2:
			if quiet:
				return []
			err = CONFIG.UserError('No %ss loaded' % self.page_type.lower())
			self.show_error(err)
			if 'qshot-dev' in __file__:
				raise err # dangerous to raise this
			else:
				print err

		rows = self.view2().getSelected() # something selected signal
		return [row.sourcedata for row in rows]

	def selectedEntities(self):
		return self.get_selected_entities(quiet=True)

	def custom_filter(self):
		if hasattr(self, 'sidebar') and hasattr(self.sidebar, 'custom_search'):
			return self.sidebar.custom_search.text()

	def hide_rows(self, ids=None, selected=False):
		bar = self.sidebar
		if not bar or not hasattr(bar, 'custom_search_checkbox'):
			return
		if ids:
			print 'hide_rows() sksdkjskjskjskjf'
		selected_ids =  [x['id'] for x in self.get_selected_entities()]
		unselected_ids = [x['id'] for x in self.ENTITY_LIST2\
		                  if x['id'] not in selected_ids]
		bar.custom_search_checkbox.setVisible(True)
		#bar.custom_search.setVisible(False)
		if selected:
			bar.custom_search.setText('id:%s' % ','.join(map(str,unselected_ids)))
			bar.custom_search_checkbox.setText('Selected Hidden')
		else:
			bar.custom_search.setText('id:%s' % ','.join(map(str,selected_ids)))
			bar.custom_search_checkbox.setText('Show Selected Only')
##		bar.custom_search.show()
		bar.custom_search_checkbox.setChecked(True)
		bar.accordion_widget.setEnabled(False)
		bar._emit_filters_changed()

	def setUrl(self, url):
		bar = self.sidebar
		if not bar or not hasattr(bar, 'custom_search_checkbox'):
			return
		bar.custom_search_checkbox.setVisible(True)
		bar.custom_search.setVisible(True)
		bar.custom_search.setText(url)
		bar.custom_search_checkbox.setChecked(True)
		bar.accordion_widget.setEnabled(False)
		bar._emit_filters_changed()


	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __view_signals():pass


	def on_double_clicked(self, view, index):
		self.__log.debug('%i/%i' % (index.row(),index.column()))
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


	def _on_sidebar_filters_changed(self):
		self.__log.debug('')
		if self.page_type in ('Take','Version','Movie')\
		   and not self.sidebar.has_filters():
			# suddenly got this bug 2015-02-03
			self.__log.debug('no filters - clear grid')
			self.clear()
			return
		try:
			filters = self.sidebar.get_filters('EntityPage._on_sidebar_filters_changed')
		except:
			filters = self.sidebar.get_filters('EntityPage._on_sidebar_filters_changed')
		if not filters or self.empty_filters(filters):
			if self.config_page['auto_load']:
				# clean up this: supposed to show ALL assets etc on load
				# ie show everything when no filters
				# Shot Task Version NO.
				# Asset yes
				self.__log.critical('no filters - show everything')
				self.load(filters=None, caller='_on_sidebar_filters_changed')
			else:
				self.views().clear()
		else:
			self.load(filters=filters, caller='_on_sidebar_filters_changed')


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

		if hasattr(menu, 'signal_set_dirty'):
			def emit_set_dirty(x):
				self.widget.signal_set_dirty.emit(x)
			menu.signal_set_dirty.connect(emit_set_dirty)
		else:
			print 'menus has no signal_set_dirty'

		if hasattr(self, '_mixin__on_show_contextmenu'):
			self._mixin__on_show_contextmenu(menu)


	def _on_view_changed(self):
		self.__log.debug('')
		if CONFIG.BETA_DELAYED_BUILD:
			self.__log.debug('delayed build')
			if self.page_type=='Shot' and not self.sidebar.BUILT:
				QtGui.QApplication.processEvents()
				self.sidebar.build_widgets()
		return


	def _on_grid_selection_changed_DATA(self, view, rows):
		self.__log.debug('_on_grid_selection_changed_DATA start')
		if self.details and self.details.isVisible()\
		  and self.page_type!='Project':
			# This probably is never reached - project switching is done in
			# entity_scratch._after_grid_selection_changed_DATA, and should be done in project_page
			# Project form has same name as newer Shot Details
			# should do this in _after_grid_selection_changed()
			# if details loading loads more data from db
			self.__log.debug('call self.details.set_values')
			self.details.set_values([r.sourcedata for r in rows])
		self.__log.debug('_on_grid_selection_changed_DATA done')


	def set_load_id(self):
		selected = self.get_selected_entities()
		if not selected:
			self.LOAD_ID = str(ttm())
			return
		selected = selected[0]
		page_or_tab = ['page','subtab'][self.sub_tabs is not None]
		self.LOAD_ID = '%s/%i(%s) %s/%s/%s %s' % (self.config_page['page_type'],
		                                       self._PAGE_ID, page_or_tab,
		                                       selected['entity_type'],
		                                       selected['id'],
		                                       selected['code'],
		                                       datetime.datetime.now())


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
				self.reloadGrid(caller='_on_received_drop')
				return
			elif Path(dropped[0]).isdir():
				from qshot.sql.model import Asset
				ass = Asset.find_one(Asset.id==id)
				ass.path_root = Path(dropped[0])
				Asset.commit()
				self.reloadGrid(caller='_on_received_drop')
				return

		if any([Path(f).filetype!='image' for f in dropped]):
			if self.page_type in ('Sequence', 'Shot', 'Asset'):
				reload(qshot.gui.thumbnail.thumbnail)
				try:
					qshot.gui.thumbnail.thumbnail.SAVE_MOVIE(self.page_type, id, dropped[0])
				except Exception as err:
					self.show_error(err.message)
					return
				# show message
				self.widget.signal_show_info_popup.emit("Added %s to %s '%s'"\
				                                        % (Path(dropped[0]).name, sourcedata['entity_type'].lower(),
				                                           sourcedata['code']), 3000)
				self.reloadGrid(caller='_on_received_drop')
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
		self.reloadGrid(caller='_on_received_drop')

	def _on_hotkey_pressed(self, hotkey):
		# this method exists below as well
		if hotkey in ('Ctrl+S', 'Ctrl+N', 'Ctrl+R', 'Ctrl+D', 'Ctrl+E', 'Ctrl+K')\
		   and self.note_widget:
			self.note_widget._on_hotkey_pressed(hotkey)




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
			self._view_settings_apply()


	def _on_deselected(self):
		'''Called by StackedLayout.set_page > on_page_selected'''
		pass


	def _after_page_selected(self, previous_page, setUrl=None, **kwargs):
		'''Called by Main.set_page. Page has already been switched when we get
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

			loggers.time_build(tm, '%s %s' % (self.projectname,
			                                  self.config_page['page_type']))

		if kwargs.get('names'):
			raise Exception('That wasnt supposed to happen')
			self.__log.debug('syncing Shot/Take page; set toolbar stuff')
			self.toolBar.clear(blockSignals=True)
			self.toolBar.custom.setChecked(True)
			self.toolBar.custom.show()
			qth.setValue(self.toolBar.custom, True, True)
			qth.setValue(self.toolBar.shotnames, ','.join(kwargs['names']), True)

			# unset seqname - maybe we could have synced that, but keep it simple
			# TODO: seriously, is seqname actually used anywhere?
			self.__log.debug("self.seqname=''")
			self.seqname = ''

		if setUrl:
			self.setUrl(setUrl)
		elif self._initial_load_ok(**kwargs):
			print 'do initial load'
			self.widget.setCursor(Qt.BusyCursor)
			QtCore.QTimer.singleShot(5000, lambda: self.widget.setCursor(Qt.ArrowCursor))

			# very very cheap hack to have all ui elements in place immediately,
			# not after load has finished
			tm = ttm()
			self.widget.hide()
			QtGui.QApplication.processEvents()
			self.widget.show()
			QtGui.QApplication.processEvents()
			print 'force widget position hack', round(ttm()-tm, 3)

			self._initialLoad()
			if CONFIG.debug['print_build_timing']:
				print 'initial load done'

		# emitting this will make Qshot save preferences. This makes Qshot
		# crash on some machines
		if CONFIG.CRASH_BANG_BOOM and self._initial_load_done:
			self.widget.signal_command.emit('page_selected', {})
		self._initial_load_done = True

	def _initial_load_ok(self, **kwargs):
		if kwargs.get('cancel_initial_load'):
			return False
		if self._initial_load_done:
			return False
		try:
			window = self.widget.parent().parent().parent()
			if not window._shown:
				return False
		except:
			print '_initialLoad: window._shown failed'
		return True


	def _initialLoad(self):
		"""Called by _after_page_selected() and SOMETIMES by MainWindow.show()
		(signal_window_shown signal)"""
		if self.page_type=='Assetfile' \
		   and 'qshot.gui.main_pages.PageManager' in str(self.widget.parent()):
			print 'Gallery load - ugliest hack of the week'
			self.load(None, projectname=self.projectname,
			          caller='_initialLoad()')

		if self.config_page['auto_load'] \
		   or self.config_page.get('auto_load123') is True \
		   or (self.config_page.get('auto_load_if_filters') is True\
		       and self.sidebar.has_filters()):# or self.page_type=='Sequence': # SEQUENCE HACK 2014 1 28
			self.load(None, caller='_initialLoad()')
			self.config_page['auto_load'] = -1 # deprecate?


	def _toggle_views(self, which):
		self.__log.debug('')
		if not self.widget.isVisible():
			self.__log.debug('cancelled; page not visible')
		else:
			self.__log.debug('call controller.views.setLayout')
			self.CONTROLLER.views.setLayout(which)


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

	def show_error2(self, title, err):
		self.show_error(err, title)

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __settings():pass

	def _view_Qsettings(self, etype='', projectname=''):
		self.__log.debug('')
		etype = etype or self.page_type
		projectname = projectname or getattr(self, 'projectname', '')
		settings = QtCore.QSettings(*self._app_id)
		settings.beginGroup('views')
		settings.beginGroup('%s/%s' % (etype, projectname))
		return settings

	def get_setting(self, what):
		self.__log.debug('')
		settings = QtCore.QSettings(*self._app_id)
		settings.beginGroup(self.page_type)

		if what=='seqname':
			self.__error('storing seqname disabled')
			return ''
			return QtCore.toString(settings.value(self.projectname+'/seqname', default))
		elif what=='step':
			default_steps = qshot.config_tasks.get_steps('Shot', self.projectname)
			step = settings.value(self.projectname+'/step') # hmm
			if not step:
				step = default_steps[0]
			return step
		raise ValueError('Unknown QSettings key: %s' % what)


	def settings_save(self):
		self.__log.debug('')
		settings = QtCore.QSettings(*self._app_id)
		settings.beginGroup(self.page_type)

		if hasattr(self, 'step'):
			prefix = self.projectname+'/step'
			settings.setValue(prefix, self.step)
			self.__log.debug("    %s: '%s'" \
			             % (prefix , settings.value(prefix, '')))
		else:
			self.__log.debug("%sPage has no steps" % self.page_type)

	def _after_build__apply_settings(self):
		self.__log.debug('')
		SPLASH.showMessage('Loading settings 1')
		settings = QtCore.QSettings(*self._app_id)
		settings.beginGroup(self.page_type)
		SPLASH.showMessage('Loading settings')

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
		bar = self.sidebar
		if hasattr(self, 'note_widget') \
		   and hotkey in ('Ctrl+S','Ctrl+R','Ctrl+N','Ctrl+D','Ctrl+K'):
			# todo: ensure note_widget is visible when pressing Control-N
			self.note_widget._on_hotkey_pressed(hotkey)
		elif hotkey in ('Escape','Esc','esc'):
			if self.custom_filter():
				bar.clear_custom_search()
			else:
				self.GRID.CONTROLLER.clearSelection(True)

		elif hotkey=='Backspace':
			self.hide_rows(selected=True)

		elif hotkey=='Ctrl+Backspace':
			self.hide_rows(selected=False)

	def _command_delegator(self, what, args):
		self.__log.debug(what)
		if what == 'jump_to':
			self.widget.signal_command.emit(what, args)

		elif what == 'hiero:build_reel':# 2.37 CutPage
			import qshot.programs.hiero.build_reel as build_reel
			reload(build_reel)
			build_reel.build_reel(self.ENTITY_LIST2)

		elif what == 'open_dir':
			self.cmd_open_dir(args)

		elif what == 'open_dir_signalBanana':
			self.cmd_open_dir(args)

		elif what == 'reload_subtab':
			if hasattr(self, 'PARENT_DETAILS_PAGE'):
				# hack, if this is called from SHotForm grid
				self.PARENT_DETAILS_PAGE.DADDY.sub_tabs.tabs[args['tab']].reload()
			else:
				self.sub_tabs.tabs[args['tab']].reload()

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

		elif what == 'show_qtake__called_from_takepage':
			# BUG 3920: signal isnt passed upstairs when called from subtab
			self.show_qtake()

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
		else:
			# suckbug:
			# Signals emitted from subtabs arent sent up to MainWindow.
			# Not sure if we won't get double calls in places, if we just fix it,
			# so only do it for stuff we really need
			if self.isSubTab() \
			   and what in ('copyLink','popupMessage', 'show_info_popup'):
				mainWindow = self.config_global['mainwindow_instance']
				mainWindow._command_delegator(what, args)
			else:
				self.widget.signal_command.emit(what, args)

##		elif what == 'open_dir_calledFromVersionMenu_2015-11-25':
##			self.cmd_open_dir()


	def cmd_refresh_thumbnails(self, fit=None):
		self.__log.debug('')
		entities = self.get_selected_entities()
		import qshot.thumbnail.modify_thumbnail as modify_thumbnail
		modify_thumbnail.refresh_thumbnails2(self.page_type, entities, fit)
		self.reloadGrid('cmd_refresh_thumbnails')

	def cmd_thumbnail_command(self, what):
		self.__log.debug(u"EntityPage.cmd_thumbnail_command(what='%s')" % what)
		import qshot.thumbnail.modify_thumbnail as modify_thumbnail
		entities = self.get_selected_entities()
		"""
		if what == 'refresh_filmstrip_only':
			entities = self.get_selected_entities()
			import qshot.thumbnail.thumbnail_25 as thumbnail_25
			thumbnail_25.refresh_thumbnails(self.page_type, entities,
			                                refresh_thumbnail=False, refresh_filmstrip=True)
			self.reloadGrid('refresh_filmstrip_only')
		"""

		if what in ('clear', 'clear_thumbnail'):
			modify_thumbnail.clear_thumbnails(entities)
			SELF.GRID.reload(caller='cmd_thumbnail_command>clear_thumbnail')
		elif what=='clear_filmstrip':
			modify_thumbnail.clear_filmstrip(entities)
			SELF.GRID.reload(caller='cmd_thumbnail_command>clear_filmstrip')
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
				take_actions.open_shot_folder(self.widget, self.get_selected_entities())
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
				takedata = r.sourcedata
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
			ids = [r.id for r in records]
			self.reloadGrid(filters=qshot.NO_VALUE, force_load=ids, select_rows=ids)
		import qshot.gui.create_entities as cr
		gui = cr.show_dialog(self.widget, self.page_type, project=self.projectname)
		gui.after_save.connect(after_save)
		self._pageWindows.setdefault('createEntity',[])
		self._pageWindows['createEntity'].append(gui)


	def set_focus_searchfield(self):
		self.__log.debug('')
		self.page_layout.search_lineedit_UGLY.setFocus()

	def _debug_info(self):
		self


from qshot.qt.widgets.tearoffWidget import TearoffWidget

# DEPRECATE
class SolanAnimaticTab(QtGui.QWidget):
	def __init__(self, parent, parent_page, other_project):
		super(SolanAnimaticTab, self).__init__(parent)
		self.DICT = self.__dict__
		self.page = None
		self.parent_page = parent_page
		self.other_project = other_project
		layout = QtGui.QVBoxLayout(self)
		self.setLayout(layout)
		self.setContentsMargins(0,0,0,0)
		layout.setContentsMargins(0,0,0,0)

		self.tearoff_widget = TearoffWidget(self, iconMargin_y=5)
		lay = QtGui.QVBoxLayout(self.tearoff_widget)
		self.tearoff_widget.setContentsMargins(0,0,0,0)
		lay.setContentsMargins(0,0,0,0)

		layout.addWidget(self.tearoff_widget)

	def showEvent(self, event):
		super(SolanAnimaticTab, self).showEvent(event)
		if not self.page:
			args = {
			    'app_id': self.parent_page._app_id,
			    'project': self.other_project,
			    'projectname': self.other_project['code'],
			    'config_page': {'is_subPage_solan_hack': True},
			    'config_global': self.parent_page.config_global}
			self.page = self.parent_page.__class__(None, **args)
			self.page.build()
			self.page.tab_details._JUNIOR_SOLAN_HACK = True
			for name in ('_splitter_center__bottom_frame', '_widget_right'):
				self.page.page_layout[name].hide()
			self.page.sidebar.hide()
			self.page.page_layout.sidebar_widget.hide()
			self.tearoff_widget.layout().addWidget(self.page.widget)

			self.parent_page.CONTROLLER.signal_dataLoaded.connect(self.load_shitbang)
##					self.parent_page.CONTROLLER.signal_selectionChanged_INDEXES.connect(self.sync_selection)

		seqs = list(set([s['seqname'] for s in self.parent_page.ENTITY_LIST2]))
		if seqs:
			filters = {'sequences': seqs}
			self.page.load(filters)
		else:
			self.page.clear()

	def load_shitbang(self, data):
		import qshot.gui.pages.details_scratch as details_scratch
		details_scratch.load_shitbang(self, data)


##			def sync_selection(self, view, indexes):
##				import qshot.gui.pages.entity_page_scratch as scratch
##				relo ad(s cratch)
##				scratch.sync_selection(self, view, indexes)
# dd678faae9ac167bc83abf78e5cb2f3f0688d3a3
