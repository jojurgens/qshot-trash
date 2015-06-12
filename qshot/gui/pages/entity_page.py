import sys, os, time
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
import qshot._config as CONFIG
import qshot.configg.gui as CONFIG2
import qshot.icons2 as qicons
import qshot.gui.pages.entity_grid as entity_grid
LABELS = False


class LazyWidget(QtGui.QWidget):
	__log = _loggers.register_logger(_LOGNAME+'.LazyWidget')

	def __init__(self, parent, build_method):
		super(LazyWidget, self).__init__(parent)
		self.__log.debug('')
		self._built = False
		self._build_method = build_method
		self._JUNIOR_SOLAN_HACK = False

	def build(self, load=False):
		if not self._built:
			self.__log.debug('Build lazy widget')
			self.child_widget = self._build_method()
			self.__log.debug('Finished build lazy widget')
			self._built = True
			layout = QtGui.QVBoxLayout(self)
			self.setContentsMargins(0,0,0,0)
			layout.setContentsMargins(0,0,0,0)
			if isinstance(self.child_widget, QtGui.QWidget):
				layout.addWidget(self.child_widget)
			else:
				layout.addWidget(self.child_widget.widget)
			if load:
				self.child_widget._initial_load(force=True)

		return self.child_widget


class LoadManager(object):
	__log    = _loggers.register_logger(_LOGNAME+'.LoadManager')
	_loadlog = _loggers.LOADLOG
	def __init__(self, page):
		self.page = page

	def loadSubtabs(self, rows, LOAD_ID):
		self.__log.info('call load on subtabs')
		self._loadlog('call load on subtabs')
		try:
			rows = [r.sourcedata for r in rows]
		except:
			# hakke hack
			pass
		self.page.sub_tabs.load(rows,
			                   self.page.projectname, seqname='', what='',
			                   LOAD_ID = LOAD_ID)

	def loadNotes(self, sourcedata):
		# TODO: Better testing of whether it's visible
		import qshot.entities.note.note_sidepanel_scratch as note_sidepanel_scratch
		if CONFIG.debug['reload_notes']:
			reload(note_sidepanel_scratch)#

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

		note_sidepanel_scratch.PANEL_load_notes(self.page.note_widget,
	                                            self.page.page_type,
	                                            sourcedata)
	def loadCutInfo(self, sourcedata):
		self.__log.info('loadCutInfo')
		self._loadlog('loadCutInfo')
		self.page.cutInfoPanel.load(sourcedata)# 2.37 load refactor

	def loadMoviePanel(self, sourcedata):
		self.__log.info('loadMoviePanel')
		self._loadlog('loadMoviePanel')
		self.page.movie_view.load(sourcedata)# 2.37 load refactor

	def loadWhatever(self, sourcedata):
		pass

	def onControllerLoaded(self, sourcedata):
		page = self.page
		if page.mainTabs.get('entityForm'):
			page.mainTabs['entityForm']._load_shot_grid(page.ENTITY_LIST2,
			                                 page.GRID._current_filters)
##	if self.projectname in ('solan2','hakkebakke'):
##			self.page.sidePanel.addTakeTab()



class EntityPage_mainWidget(QtGui.QWidget):
	# these are used for sure
	# connected to slots on main window by QshotWindow.setup_pages
	signal_go_to_project = pyqtSignal(object, bool)
	signal_command = pyqtSignal(str, dict)

	signal_view_selection_changed_DATA          = QtCore.pyqtSignal(object, object, list)
	signal_after_view_selection_changed_DATA    = QtCore.pyqtSignal(object, object, list)
	signal_view_selection_changed_INDEXES       = QtCore.pyqtSignal(object, object, list)
	signal_after_view_selection_changed_INDEXES = QtCore.pyqtSignal(object, object, list)
	signal_view_selection_changed_VIEW          = QtCore.pyqtSignal(object)
	signal_after_view_selection_changed_VIEW    = QtCore.pyqtSignal(object)
	signal_view_doubleclicked                   = QtCore.pyqtSignal(object, object)
	signal_data_loaded = pyqtSignal(list)

	signal_set_window_title = QtCore.pyqtSignal(str)
	signal_set_url          = QtCore.pyqtSignal(dict)
	signal_show_message     = QtCore.pyqtSignal(str, str, str)
	signal_show_info_popup  = QtCore.pyqtSignal(str, int)

	# dont know anout these
	kuk = pyqtSignal()
	signal_got_sequence_list = pyqtSignal(list)
	data_loaded              = pyqtSignal(list)
	got_imseq                = pyqtSignal(unicode, unicode, unicode)
	restore_defaults         = pyqtSignal()
	show_panel               = pyqtSignal(str)
	model_sorted             = pyqtSignal(int, int, str) # does nothing
	switch_to = QtCore.pyqtSignal(str, list)

	# belongs to VersionPage
	load_media_from_versionpage   = QtCore.pyqtSignal(list)

	_sig_recv_detailpage_save_new = QtCore.pyqtSignal(list)
	_sig_recv_detailpage_updated  = QtCore.pyqtSignal(list)
	TISSEFANT = QtCore.pyqtSignal()


	def __init__(self, parent, page):
		super(EntityPage_mainWidget, self).__init__(parent)
		self.config_page = page.config_page# or self.__class__.__name__
		self.page = page
		self._NAME = page.objectName()+'/widget'
		self.setObjectName(self._NAME)



_DEFAULT_CLASSES = {
    'GridContextMenuX': qshot.gui.menus.ViewContextMenu,
    'GridContextMenuX_module': qshot.gui.menus,
    'fistFUCK': 123
}

class EntityPage(object):
	__log = _loggers.register_logger(_LOGNAME+'.EntityPage')
	_loadlog = _loggers.LOADLOG
	_loadlog2 = _loggers.LOADLOG2

	_config_overrides = {}
	#_defaults = {}
	_column_config = None
	_PAGE_IDS = {}
	_loadManagerClass = LoadManager


	if CONFIG.NEW_WIDGETNAME_HACKS:
		_PAGES_BY_NAMES = {}

	if CONFIG.TAB_NAVIGATION:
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
	             gridConfig = None,
	             **swallow):
		tm = ttm()
		self.__log.critical('%s.__init__()' % self.__class__.__name__)
		self.DICT = self.__dict__
		self._PAGE_IDS[len(self._PAGE_IDS)] = self
		self._PAGE_ID = len(self._PAGE_IDS)
		self._initial_load_done = False
		self._loadManager  = self._loadManagerClass(self)
		self.sidePanel = None
		self.mainTabs = {'main': self}
		self.lazyWidgets = {}

		if CONFIG.NEW_WIDGETNAME_HACKS:
			if project:
				self._NAME_REALLY_REALLY = '%s-%s' % (projectname, self.page_type)
				self._NAME = '%s-%s' % (projectname, self.page_type)
			else:
				self._NAME_REALLY_REALLY = 'x-%s' % (self.page_type)
				self._NAME = 'x-%s' % (self.page_type)
		if widget_name:
			print('widget_name passed: %s' % widget_name)

		if not app_id:
			app_id = config_global['app_id']
			#raise ValueError('app_id')
		if project and not isinstance(project, dict):
			raise TypeError('project')

		self._app_id = app_id
		self.project = project
		self.projectname = projectname
		self._current_filters = qshot.NO_VALUE
		self._is_loading = False
		self._parentPage = parentPage

		for k in ('note_widget','movie_view','sidebar_right_tabwidget',
		          'toolBar','sub_tabs','sidebar','sidebar_right','details','tab_details'):
			setattr(self, k, None)

		self.args = locals().copy()
		del(self.args['self'], self.args['projectname'])

		# ----------------------------------------------------------------------
		# this is passed to all children
		self.config_global = config_global
		self._set_config(config_page, initialView, is_subtab, gridConfig)
		# ----------------------------------------------------------------------


		self.widget = EntityPage_mainWidget(parent, self)
		self.widget.setContentsMargins(1,1,0,1) # ltrb
		self.widget.daddy = self

		# will be set to True when page contents are built, upon selecting the page
		self._built = False
		_loggers.timing('Built', 'Init page %s' % self.page_type, tm)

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


	def _set_config(self, config_page_passed, initialView, is_subtab, gridConfig):
		config_page_passed = config_page_passed or {}
		gridConfig = gridConfig or {}
		if not gridConfig and 'gridConfig' in config_page_passed:
			gridConfig = config_page_passed.pop('gridConfig')
		elif gridConfig and 'gridConfig' in config_page_passed:
			raise qshot.ArgumentError('gridConfig passed separately and in config_page')
		if config_page_passed:
			print 'config_page_passed: Aha, so you ARE passing shit there' # breakpoint 2015-06-09
		config_page = {'gridConfig': gridConfig or {}}

		for k,v in self._config_overrides.get('config', {}).items():
			if k not in config_page:
				config_page[k] = v

		# this sucks:
		if 'gridConfig' in self._config_overrides.get('config', {}):
			for k,v in self._config_overrides['config'].items():
				if k not in gridConfig:
					gridConfig[k] = v
		elif 'gridConfig' in self._config_overrides:
			for k,v in self._config_overrides.items():
				if k not in gridConfig:
					gridConfig[k] = v

		config_page.update({
		    'page_type':    self.page_type,
		    'app_id':       self._app_id,
		    'name':         self._NAME,
##		    'name':         widget_name or ('%s-%s' % (projectname, self.page_type) \
##		                                    if projectname else self.page_type),
		    'project':      self.project,
		    'projectname':  self.projectname,
		    'config_global':self.config_global,
		    'initialView':  initialView,
		    'is_subtab':    is_subtab,
		    #'select_initial_entity': select_initial_entity,
		    'hello':       'dkjsiw3u'
		})
		#if CONFIG.NEW_WIDGETNAME_HACKS: # always true
		config_page['widget_name__aug2014z'] = config_page['name'] # huh?
		if config_page['name'] in self._PAGES_BY_NAMES:
			print 'widget name %s already registered'
		else:
			self._PAGES_BY_NAMES[config_page['name']] = self

		for k in ('main_area_tabs_for_fucks_sake','solan_sidebar_hack'):
			config_page[k] = gui_config.get_gui_config(config_page['page_type'],
			                                             config_page['project'], k)

		if self.project and self.project['code']=='solan2' \
		   and self.page_type == 'Shot':
			# project specific gui config - allow drag dropping solan shots to nuke
			config_page['gridConfig']['enableDragXXX'] = True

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

		if hasattr(self, '_defaults'):
			print Exception('oh, so you do have')
			for k, v in self._defaults.items():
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
						config_page[k] = v
					else:
						# eh, so should we update the dict if values not present or what?
						config_page.setdefault(k, {})
						for kk, vv in v.items():
							config_page[k][kk] = vv
				else:
					config_page[k] = v

		# enableDragXXX, acceptDropXXX
		for k, v in gui_config.grids.items():
			if k not in config_page['gridConfig']:
				config_page['gridConfig'][k] = \
				    config_page['page_type'] in gui_config.grids[k]

		gridConfig = config_page['gridConfig']
		if 'enableDragXXX' not in gridConfig and self.config_page['has_notes']:
			print 'WARNING: Forcing dragEnabled on page with Notes'
			gridConfig['enableDragXXX'] = True
		gridConfig['config_page'] = config_page


##		# Some extra settings to make things easier to locate in the code
##		config_page.update({
##		    'subTabs_hideSidebar': config_page['has_sidebar'] and config_page['is_ subtab'],
##		    'subTabs_hideSubtabs': config_page['has_subtabs'] and config_page['is_ subtab'],
##		    'subTabs_hideDetails': config_page['has_details'] and config_page['is_ subtab']})

		self.config_page = config_page

	def _import_module(self, what, default=None):
		return self._get_module(self.projectname, what, default)

	def _get_module(self, projectname, what, default=None):
		"""Most imports of other modules are done through this method, to make it
		easy to override what modules should be used for different Page
		classes - eg change what EntityTabs or Sidebar class to use.

		Note that for project specific overrides, we use qshot.get_module() which
		will look in qshot/projects/projectname/gui for a corresponding script with
		the same name as the one we want to import."""
		# There are many ways to do this, but we want to delay importing until it
		# really is needed, in order to make initial loading as quick as possible.

		# 2015-06-09
		# Maybe this should be a central config, or per pageType config or something.
		# Really ough tto  be much moe automatic - at least for EntityTabs

		import qshot # wtf
		if what=='entity_tabs':
			module = qshot._get_page_module(self.page_type, projectname, what, default)
			if not module:
				import qshot.gui.pages.entity_tabs as module
			return module

		if self.page_type=='Shot' and what=='details':
			import qshot.gui.pages.details
			return qshot.gui.pages.details

		if what in self.config_page['classes2']:
			return self.config_page['classes2'][what]
		elif what.capitalize() in self.config_page['classes2']:
			print 'WARNING: Capitalized class name'
			return self.config_page['classes2'][what.capitalize()]

		return qshot._get_page_module(self.page_type, projectname, what, default)

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __build():pass

	def objectName(self):
		return self._NAME

	def _build_pagelayout(self):
		"""Build a whole lot of subtabs and right sidebar stuff. This will all be
		cleaned up and moved to the relevant entity classes and so on"""
		self.__log.debug('')
		import qshot.gui.pages.page_layout as page_layout
		self.page_layout = page_layout.PageLayout(self.widget, self.config_page)

		if self.config_page.get('main_area_tabs_for_fucks_sake')\
		   and not self.config_page['is_subtab']:
			self.page_layout.shitTab.blockSignals(True) # huh, why is _on_switch_tabs getting called
			self.page_layout.shitTab.currentChanged.connect(lambda *x: self._on_switch_tabs(*x))
			self.page_layout.shitTab.blockSignals(False)

		config = self.config_page
		pg = self.page_layout

# 2.3.8 conflict:
		if self.sidebar_right:
			pg._layout_left.insertWidget(2, self.sidebar_right)

		if self.config_page['solan_sidebar_hack']:
			self._solan_shot_sidebar_hack()

		if config['is_subtab']:
			pg.sidebar_widget.hide()
			pg._widget_right.hide()
			pg.kakkakak.setContentsMargins(5, 0, 0, 0)
			pg._splitter_center__bottom_frame.hide()
		else:
			if config['has_sidebar']:
				self.sidebar = self._build_sidebar()
				if self.sidebar:
					pg.sidebar_widget._sidebar_layout.addWidget(self.sidebar)

			if config['has_subtabs']:# and CONFIG.debug['build_subtabs']:
				self.sub_tabs = self._build_subtabs()
			else:
				pg._splitter_center__bottom_frame.hide()

			if (config['has_details']) \
		       or config.get('has_notes') \
			   or config.get('has_movie'):
				# build the right side panel that will contain notes, project details, etc
				self.sidePanel = self._buildSidePanel()


	def allThemPanels(self):
		panels = {}
		if self.note_widget:
			panels['Note'] = self.note_widget
		if self.sidebar:
			panels['sideBar'] = self.sidebar
		if self.sidePanel:
			panels['sideBar_right_tabWidget'] = self.sidePanel.tabWidget
			panels.update(self.sidePanel.tabs)
##			if self.sidePanel.m:
##				panels['Movie'] = self.movie_view
##		if hasattr(self, 'cutInfoPanel'):
##			panels['cutInfo'] = self.cutInfoPanel
		if self.sub_tabs:
			panels['subTabs'] = self.sub_tabs
			panels.update(self.sub_tabs.tabs)
		if self.tab_details:
			panels['tab_details'] = self.tab_details


	# DEPRECATE
	def _solan_shot_sidebar_hack(self):
		if self.config_page['projectname'] == 'solan2_animatic4':
			other_project = {
					'code': 'solan2_animatic35',
					'id': 906,
					'fitta_snubla': 65464564,
					'name': 'Solan og Ludvig 2 animatic 3.5',
					'project_type': 'Feature Film',
					'status': 'Active'}
			tabLabel = 'Animatic 3.5'
		else:
			other_project = {
					u'code': u'solan2_animatic4',
					u'id': 935,
					u'name': u'Solan og Ludvig 2 animatic 4',
					u'project_type': u'Feature Film',
					u'status': u'Active'}
			tabLabel = 'Animatic 2'

		self.solan_hacktab = SolanAnimaticTab(self.widget, self, other_project)
		self.sidePanel.tabWidget.addTab(self.solan_hacktab,
	                                        qicons.shotgun.Shot.getQIcon(),
	                                        tabLabel)


	def _buildSidePanel(self):
		self.__log.debug('')
		self.sidePanel = SidebarRight(self)
		self.page_layout._layout_right.setContentsMargins(5,0,0,0) # ltrb
		self.page_layout._layout_right.addWidget(self.sidePanel)

		config = self.config_page

		if config['has_details']:
			#self.sidePanel.addDetailsTab(self.details)
			self.details = self._build_sidebar_details_form()
			self.sidePanel.tabWidget.addTab(self.details,
			                                qicons.gui.form.getQIcon(),
			                                self.config_page['page_type'] + ' Details')

		if config.get('has_notes'):
			self.note_widget = self.sidePanel.addNoteTab()

		if config['has_movie'] and not config['is_subtab']:
			self.sidePanel.addMovieTab()

		if self.projectname in ('solan2','hakkebakke'):
			self.sidePanel.addTakeTab()

		return self.sidePanel


	@qshot.catch_errors # window load will die if initial page fails
	def build(self):
		tm = ttm()
		self.__log.critical('Build %sPage' % self.page_type)
		self.main_layoutX = QtGui.QHBoxLayout(self.widget)
		self.main_layoutX.setContentsMargins(0, 0, 10, 0) # ltrb
		self.main_layoutX.setSpacing(0)

		# add qgrid views
		self._add_view()

		self._build_pagelayout()
		self.page_layout_widget = self.page_layout
		self.main_layoutX.addWidget(self.page_layout_widget)

		self.view2().show()

		if self.config_page['has_toolbar']:
			self.toolBar = self._set_toolbar()

		self._init_slots_after_build()
		self._after_build() # this must be last
		self.page_layout.insert_grid(self.CONTROLLER)

		self._built = True
		self.__log.debug('parent views to layout')

		# we're inserting the toolbar into the grid's mainLayout, so do that last
		# todo: maybe we should do the toolbar WITH the grid? No, I think it needs stuff from page
		if not self.toolBar:
			if self.config_page['has_toolbar']:
				self.toolBar = self._set_toolbar()
				#self.page_layout.grid_mainLayout.insertWidget(0, self.toolBar)
				#self.page_layout._splitter_center__top_layout.addWidget(QtGui.QPushButton('deprecate _splitter_center__top_layout'))
			else:
				self.page_layout._splitter_center__top_frame.hide()

		if self.toolBar: # cocketi cock
			self.page_layout.grid_mainLayout.insertWidget(0, self.toolBar)

		# this too must be done after, which is silly and should be changed
		if self.page_type=='Asset' and self.projectname=='hakkebakke':
			tab = self._addShitTab()
		elif self.config_page.get('main_area_tabs_for_fucks_sake'):
			tab = self._build_details_tab()
		self._hide_stuff()
		self.__log.critical('Build %sPage done - %s sec' % (self.page_type, ttm()-tm))
		_loggers.timing('Build', 'Built page %s' % self.page_type, tm)
		self.allThemPanels()


	def _hide_stuff(self):
		"""Hide sidebar, subtabs parent widgets when page doesnt have it"""
		if not self.sidebar:
			self.page_layout.sidebar_widget.hide()
		if not self.sub_tabs:
			self.page_layout._splitter_center__bottom_frame.hide()


	def _build_subtabs(self):
		self.__log.debug('')
		if hasattr(self, 'HACKSHIT_EntityTab'):
			# this page already is IN a subtab
			return
		entity_tabs = self._import_module('entity_tabs')

		def on_subtabs_tearoff(parent_widget):
			parent_widget.hide()

		def on_subtabs_restore(parent_widget, parent_layout, widget):
			parent_layout.addWidget(widget)
			parent_widget.show()

		tm = ttm()
		parent_layout = self.page_layout._splitter_center__bottom_layout
		parent_widget = self.page_layout._splitter_center__bottom_frame
		if self.config_page['has_subtabs']:# in ('Project', 'Asset', 'Shot'):

			SUBTAB_ARGS = {'projectname': self.projectname,
				           'app_id':      self._app_id,
				           'page_type':   self.page_type,
				           'config_page': self.config_page,
				           'config_global': self.config_global}
			sub_tabs = entity_tabs.EntityTabWidget(self.widget, SUBTAB_ARGS,
			                                       HACK_SHIT_daddy_Page = self,
			                                       hideOnTearOff = parent_widget,
			                                       parentLayout = parent_layout,
			                                       positionInLayout = 0)
			parent_layout.addWidget(sub_tabs)

##			sub_tabs.signal_window_torn_off.connect(
##			    lambda: on_subtabs_tearoff(parent_widget))
##			sub_tabs.signal_restore_panel.connect(
##			    lambda: on_subtabs_restore(parent_widget, parent_layout, sub_tabs))
			if CONFIG.TAB_NAVIGATION:
				sub_tabs.currentChanged.connect(self._setCustomTabOrder)

			_loggers.timing('Build subtabs', 'EntityTabWidget done', tm)
			return sub_tabs


	def _build_sidebar(self):
		'''Todo: Make this page and project dependent'''
		self.__log.debug('')
		module = self._get_module(self.projectname, 'sidebar')
		if not module:
			return None
		tm = ttm()
		sidebar = module.SideBar(self.widget, config_page=self.config_page)


		# HACK $$af213: The search lineEdit and button are built by
		# page_layout.SideBarWidget, but then they're connected to the sidebar by
		# entity_page._build_sidebar()
		sidebar.SEARCH_FIELD_UGLY_HACK = self.page_layout.sidebar_widget.search_lineedit_UGLY
		if qshot.EXECUTABLE == 'rv': # possible conflict w 2.3.8
			sidebar.mainLayout.insertWidget(0, self.page_layout.sidebar_widget.search_frame)
		b = sidebar.SEARCH_BUTTON_UGLY_HACK = self.page_layout.sidebar_widget.searchButton_UGLY

		b.menu.copyLink_all.connect(
		    lambda: self._command_delegator('copyLink_all', {'caller': self}))
		b.menu.copyLink_selected.connect(
		    lambda: self._command_delegator('copyLink_selected', {'caller': self}))
		b.menu.pasteLink.connect(
		    lambda: self._command_delegator('pasteLink', {'caller': self}))

		saved_text = sidebar.get_saved_settings().get('text_search')
		if saved_text:
			qth.setValue(sidebar.SEARCH_FIELD_UGLY_HACK,
			             saved_text, True)
			sidebar.SEARCH_FIELD_UGLY_HACK.updateClearButton(saved_text)
		print 'BUILD SIDEBAR', round(ttm()-tm, 3)

		if CONFIG.IS_MAYA:
			sidebar.hide()

		# oh my GOD HOW HACKY. At least pass the search field to the sidebar
		if self.page_type=='Task':
			def doodah(text):
				import qshot.entities.task.page.task_sidebar_scratch as task_sidebar_scratch
				task_sidebar_scratch.on_searchfield_textChanged(sidebar, sidebar.SEARCH_FIELD_UGLY_HACK, text)

			sidebar.SEARCH_FIELD_UGLY_HACK.textChanged.connect(doodah)

		# sidebar.sidebar_filters_changed initiates reload of main grid
		sidebar.SEARCH_FIELD_UGLY_HACK.textEditedDelayed.connect(
		    sidebar.sidebar_filters_changed)
		sidebar.SEARCH_FIELD_UGLY_HACK.textEditedUndelayed.connect(
		    sidebar.sidebar_filters_changed)

		if self.page_type=='Task':
			sidebar.SEARCH_FIELD_UGLY_HACK.textEditedDelayed.connect(
			    sidebar.FILTERS_CHANGED)
			sidebar.SEARCH_FIELD_UGLY_HACK.textEditedUndelayed.connect(
			    sidebar.FILTERS_CHANGED)

		return sidebar


	def _build_sidebar_details_form(self):
		"""Only used to build the Project page details panel at the moment"""
		# Todo: Make this page and project dependent
		tm = ttm()
		self.__log.debug('')
		module = self._get_module(self.projectname, 'details_form')
		if not module:
			return None
		details = module.DetailsForm(self.widget, self.projectname)
		print '_build_details_tab', round(ttm()-tm, 2)
		return details


	def _build_details_tab(self):
		self.__log.debug('')

		def lazy_build(_JUNIOR_SOLAN_HACK=False):
			tm = ttm()
			module = self._get_module(self.projectname, 'details')
			tab_details = module.DetailsTab(self.widget, self.page_type,
			                                self.projectname, self,
			                                junior = _JUNIOR_SOLAN_HACK)
			self.mainTabs['entityForm'] = tab_details
			tab_details.TAB_NAME = 'entityForm'

			if hasattr(tab_details.gui, 'gridCombo'):
				import qshot.qgrid.gridCombo
				qshot.qgrid.gridCombo.connectComboToGrid(self.GRID.CONTROLLER,
				                                         tab_details.gui.gridCombo)

			_loggers.timing('Build', 'details_tab', tm)

			# @654587
			# stupid fix for bug where entity isn't selected on initial load if entity
			# is selected in main grid
##			slect = self.get_selected_entities(quiet=True)
##			if slect:
##				tab_details.set_entity(slect[0], force=True)

			selected = self.get_selected_entities(quiet=True)
			if selected:
				tab_details.set_entity(selected[0], force=True)
			elif self.ENTITY_LIST2:
				tab_details.set_entity(self.ENTITY_LIST2[0])
			else:
				tab_details.clear()

			return tab_details

		self.tab_details = LazyWidget(self.widget, lazy_build)
		self.lazyWidgets['entityForm'] = self.tab_details
		self.mainTabs['entityForm'] = None
		self.page_layout.insertMainTab(self.tab_details,
		                               self.page_type+' Details',
	                                   qicons.gui.form.QIcon)

		if 'maya' in sys.executable.lower():
			self.tab_details.hide()
		return self.tab_details


	def _addShitTab(self):
		self.__log.debug('')
		what = 'taskApproval'
		def on_hakkeTab_selectionChanged_hoho(mainTabPage, selected):
			import qshot.scratch as scratch; reload(scratch)
			return scratch.on_hakkeTab_selectionChanged_hoho(mainTabPage, selected)

		def lazy_build(what, _JUNIOR_SOLAN_HACK=False):
			tm = ttm()
			import qshot.entities.hakketasks.page.hakketasks_page as page
			widget = page.Page(self.widget, config_page = None,
			                   config_global = self.config_global)
			widget.build()
			widget.TAB_NAME = what
			self.mainTabs[what] = None
			widget.load()
			widget.widget.signal_after_view_selection_changed_DATA.connect(
			    lambda hakkePage, view, slected: on_hakkeTab_selectionChanged_hoho(self, slected))
			return widget

		lazy = LazyWidget(self.widget, lambda: lazy_build(what))
		self.lazyWidgets[what] = lazy
		self.mainTabs[what] = None
		lazy.TAB_NAME = what

		self.page_layout.insertMainTab(lazy, 'Task Approval',
	                                   qicons.qshot.sg_task.QIcon)
		return self.tab_details



	def _on_switch_tabs(self, tabnum):
		import qshot.scratch as scratch;reload(scratch)
		return scratch._on_switch_tabs(self, tabnum)
		self.__log.debug('switch to tab %s' % tabnum)
		# haha such a hack
		if tabnum==0:
			if self.tab_details and self.tab_details.__dict__.get('DIRTY'):
				# How can we know it hasnt been built?
				self.tab_details.clear()
				if self.tab_details.DIRTY:
					self.GRID.reload(_caller='_on_switch_tabs')
					self.tab_details.DIRTY = False
		elif tabnum == 1:
			if isinstance(self.tab_details, LazyWidget):
				# Call build first, in case tab hasnt been built
				self.tab_details = self.tab_details.build()
		elif tabnum == 2:
			if isinstance(self.lazyWidgets['taskApproval'], LazyWidget):
				# Call build first, in case tab hasnt been built
				self.mainTabs['taskApproval'] = self.lazyWidgets['taskApproval'].build(load=True)


	def _set_toolbar(self):#, width=None, height=None):
		self.__log.debug('')
		toolbar_module = self._get_module(self.projectname, 'toolbar')
		if toolbar_module:
			toolbar = toolbar_module.ToolBar(self.widget,
			                                 page_type = self.page_type,
			                                 project = {'code': self.projectname},
			                                 config_global = self.config_global,
			                                 config_page = self.config_page,
			                                 #is_subtab = self.is_subtab,
			                                 view_controller = self.CONTROLLER) # todo: self.classes
		else:
			import qshot.gui.toolbar3 as tb3
			toolbar = tb3.ToolBar(self.widget,
			                      config_page = self.config_page,
			                      view_controller=self.CONTROLLER)# todo: self.classes

		# set the view buttons state (grid, thumbs, cards)
		if hasattr(toolbar, 'view_buttons'):
			toolbar.view_buttons.setViewState(self.CONTROLLER.viewManager.currentViewType,
			                                  blockSignals=True)

		# PARENT GRID HACK
		# if this has a parent grid, reroute requests for refresh to the parent
		if self._parentPage:
			toolbar.signal_reload_grid.connect(lambda: \
			                                   self._parentPage.GRID.reload(_caller='button', busyCursor=False))
		else:
			# temp reload hack - gota use reload command on EntityPage 2015-04-09
			if self.page_type == 'Cut':
				toolbar.signal_reload_grid.connect(lambda: self.load())
			else:
				toolbar.signal_reload_grid.connect(lambda: \
				                                   self.GRID.reload(_caller='button', busyCursor=False))

		toolbar.signal_open_dir.connect(lambda *x: self.cmd_open_dir(*x))
		toolbar.signal_create.connect(  lambda *x: self.cmd_create(*x))
		toolbar.signal_command.connect( lambda *x: self._command_delegator(*x))
		return toolbar


	def _add_view(self):
		self.__log.debug('')
		module = self._get_module(self.projectname, 'grid', entity_grid)

		args = dict(DADDY = self,
		            page_type      = self.config_page['page_type'],
		            projectname    = self.config_page['projectname'],
		            name           = self.config_page['name'],
		            app_id_REFACTOR_2015 = self.config_global['app_id_REFACTOR_2015'],

		            parent_widget  = self.widget,
		            classes        = self.config_page['classes2'],
		            gridConfig     = self.config_page['gridConfig']
		            )
		self.GRID = module.Grid(**args)
		self.GRID.add_view()
		self.CONTROLLER = self.GRID.CONTROLLER
		self.CONTROLLER.signal_dataLoaded.connect(self.onControllerLoaded)


	def _after_build(self): # signal?
		self.__log.debug('')
		#self._after_build__apply_settings()
		#self._init_slots()
		if CONFIG.TAB_NAVIGATION:
			try:
				self._setCustomTabOrder()
			except:
				pass

	def _init_slots_after_build(self):
		self.__log.debug('')
		# connect to contextMenu signal on view

		if hasattr(self, 'CONTROLLER'):
			# todo 2.0: move to subpage
			for view in self.CONTROLLER.views.views():
				view.showingContextMenu.connect(self._on_show_contextmenu)

				#for view in self.CONTROLLER.views.views():
				if hasattr(view, 'showingTaskMenu'):
					view.showingTaskMenu.connect(self._on_show_taskmenu)

			self.CONTROLLER.signal_dataLoaded.connect(
			    lambda *x: self.widget.signal_data_loaded.emit(*x))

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
				#self.CONTROLLER.signal_afterSelectionChanged_INDEXES.connect(
				#    lambda *x: self.widget.signal_after_view_selection_changed_INDEXES.emit(self, *x))
			self.CONTROLLER.signal_command.connect(self._command_delegator)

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

		def _on_data_loaded(*x):
			self.__log.debug('EntityPage > call self.GRID._on_data_loaded')
			self.GRID._on_data_loaded(*x)
		self.widget.data_loaded.connect(_on_data_loaded) # when is this used?

		if hasattr(self, '_mixin__init_slots_after_build'):
			self._mixin__init_slots_after_build()

	def tear_off_grid(self, parent=None):
		if parent:
			parent.addWidget(self.view().parent())
	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __gui_stuff():pass


	def disable_toolbar(self, busycursor=True):
		'''Disable the toolbar. Run a QTimer that re-enables it after 5 seconds,
		just in case something goes south and the method that is supposeed to
		re-enable it is never called'''
		self.__log.debug('')
		if busycursor:
			self.widget.setCursor(Qt.BusyCursor)

		QtCore.QTimer.singleShot(5000, self.enable_toolbar)

	def enable_toolbar(self):
		self.widget.setCursor(Qt.ArrowCursor)

	def tear_off_grid(self, parent=None):
		if parent:
			parent.addWidget(self.view().parent())


	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __data():pass

	def load(self, filters=None, clear=True, force=False, inject=None,
	         _caller='', LOAD_ID=None):
		self._loadlog2("%s.load() - caller: %s" % (self.__class__.__name__, _caller))
		_caller += 'EntityPage.load > '

		if hasattr(self, 'step'):
			self.GRID.STEPSTEPSTEP = self.step
		filters = filters or self.get_filters('load')

		self.GRID.load(filters,
		               clear=clear,
		               force=force,
		               inject=inject,
		               LOAD_ID=LOAD_ID,
		               _caller=_caller)
		self.widget.setCursor(Qt.ArrowCursor)
		self._loadlog(self.__class__.__name__+".load() done")

	def reload(self, *args, **kwargs):
		self.GRID.reload(*args, **kwargs)

	def reloadPanel(self, pageType, force=False):
		"Do a reload of any right side or bottom panel. Not fully implemented yet"""
		print "self.sub_tabs.reloadPanel(pageType)"


	def length(self, entity_list=None):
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


		return
	def onControllerLoaded(self, sourceData):
		"""Called when Controller emits ``signal_dataLoaded`` - sets same data in
		entityForm's gid, if it exists"""
		# Receiving sourceData from Grid, which is just list, not queryresult.
		# Need to use queryResult
		self._loadlog('')
		if CONFIG.TASK_TOTAL and self.config_page['page_type']=='Task':
			# why i heaven's name is this done here
			sourceData == self.CONTROLLER.sourceData()
			sourceData = self.ENTITY_LIST2
			bottomBar = self.CONTROLLER.viewManager.bottomBar
			bottomLabel = self.CONTROLLER.viewManager.bottomLabel
			if hasattr(sourceData, 'total_count'):
				if sourceData.length() == sourceData.total_count:
					bottomBar.hide()
				else:#if sourceData.limit:
					bottomLabel.setText(('Showing %i of %i items - '
					                     '<a href="bah" style="color:lightBlue"> Load All</a>') \
					                    % (sourceData.length(),sourceData.total_count))
					bottomBar.show()
			else:
				bottomBar.hide()

		self._loadManager.onControllerLoaded(sourceData)
		if self.config_page['main_area_tabs_for_fucks_sake']:
			try:
				self.tab_details._load_shot_grid
			except: # TypeError
				# probably not built yet
				return
			self.tab_details._load_shot_grid(self.ENTITY_LIST2,
			                                 self.GRID._current_filters)


	def clear_subtabs(self):
		self.__log.debug('')
		if self.sub_tabs:
			self.sub_tabs.clear()


	def get_filters(self, called_from='?'):
		self.__log.debug('')
		self._loadlog('EntityPage.get_filters')
		called_from += '/EntityPage.get_filters'
		if self.sidebar:
			return self.sidebar.get_filters(called_from)
		elif hasattr(self.toolBar, 'get_filters'):
			return self.toolBar.get_filters(called_from)


	@property
	def ENTITY_LIST2(self):
		return self.GRID.ENTITY_LIST2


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
		count_all = self.length() # len(self.sourceDataX(True))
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

		self.GRID.reload('after task saved', busyCursor=False)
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
			if self.config_page['main_area_tabs_for_fucks_sake'] \
			   and hasattr(self.tab_details, 'entity_page'):
				self.tab_details.entity_page.clear()

	def __grid_rows_selected():pass

	def new_rows(self, ids):
		self.__log.debug('maintain selection: %s'%ids)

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

	def selectRows(self, entities, scrollTo=True):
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



	def get_selected_entities(self, quiet=False): # refactored version, ugly one in Page
		self.__log.debug('')
		#tm = ttm()
		if not self.ENTITY_LIST2:
			if quiet:
				return []
			err = qshot.UserError('No %ss loaded' % self.page_type.lower())
			self.show_error(err)
			if 'qshot-dev' in __file__:
				raise err # dangerous to raise this
			else:
				print err

		rows = self.view2().getSelected() # something selected signal
		#self.__log.debug('GOT SELECTED: %s sec' % round(ttm()-tm, 3))
		#print('GOT SELECTED: %s sec' % round(ttm()-tm, 3))
		return [row.sourcedata for row in rows]


	def custom_filter(self):
		if hasattr(self, 'sidebar') and hasattr(self.sidebar, 'custom_search'):
			return self.sidebar.custom_search.text()

	def hide_rows(self, ids=None, selected=False):
		if ids:
			print 'hide_rows() sksdkjskjskjskjf'
		selected_ids =  [x['id'] for x in self.get_selected_entities()]
		unselected_ids = [x['id'] for x in self.ENTITY_LIST2\
	                      if x['id'] not in selected_ids]
		bar = self.sidebar
		bar.custom_search_checkbox.setVisible(True)
		#bar.custom_search.setVisible(False)
		if selected:
			bar.custom_search.setText('id:%s' % ','.join(map(str,unselected_ids)))
		else:
			bar.custom_search.setText('id:%s' % ','.join(map(str,selected_ids)))
##		bar.custom_search.show()
		bar.custom_search_checkbox.setChecked(True)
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
		if self.page_type in ('Take','Version','Movie')\
		   and not self.sidebar.has_filters():
			# suddenly got this bug 2015-02-03
			self.__log.debug('no filters - clear grid')
			self.clear()
			return
		try:
			filters = self.sidebar.getFiltersNEW('EntityPage._on_sidebar_filters_changed')
		except:
			filters = self.sidebar.get_filters('EntityPage._on_sidebar_filters_changed')
		if not filters or self.empty_filters(filters):
			if self.config_page['auto_load']:
				# clean up this: supposed to show ALL assets etc on load
				# ie show everything when no filters
				# Shot Task Version NO.
				# Asset yes
				self._loadlog("no filters - show everything")
				self.load(filters=None, _caller='_on_sidebar_filters_changed')
			else:
				self._loadlogg('call views clear()')
				self.views().clear()
		else:
			if self.mainTabs.get('entityForm'):
				self.mainTabs['entityForm'].clear()
			self.load(filters=filters, _caller=caller)


	def _on_show_contextmenu(self, menu):
		self.__log.debug('')

		if hasattr(menu, 'signal_set_task_value'):
			menu.signal_set_task_value.connect(self.set_task_value)
			menu.signal_set_task_multiple_values.connect(self.set_task_multiple_values)

		if hasattr(menu, 'signal__reload_data'):
			menu.signal__reload_data.connect(
			    lambda: self.GRID.reload(clear=True))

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


	def _on_grid_selection_changed_DATA(self, view, rows):
		"""Called when Controller.signal_selectionChanged_DATA is emitted.
		Loads the DetailsTab if required, The same signal is picked up by
		MainWindow.on_view_selection_changed_DATA"""
		self.__log.debug('_on_grid_selection_changed_DATA start')
		if self.details and self.details.isVisible():
			# should do this in _after_grid_selection_changed() if details loading loads more data from db
			self.__log.debug('call self.details.set_values')
			self.details.set_values([r.sourcedata for r in rows])


	def set_load_id(self):
		selected = self.get_selected_entities()
		if not selected:
			self.LOAD_ID = str(ttm())
			return
		selected = selected[0]
		page_or_tab = ['page','subtab'][self.sub_tabs is not None]
		self.LOAD_ID = '%s/%i(%s) %s/%s %s' % (self.config_page['page_type'],
		                                       self._PAGE_ID, page_or_tab,
		                                       selected['entity_type'],
		                                       selected['id'],
		                                       ttm())


	def _after_grid_selection_changed_DATA(self, view, rows):
		self.__log.debug('_after_grid_selection_changed_DATA start')
		try:
			self.set_load_id()
		except Exception as err:
			print 'Failed to set load_id', repr(err)
			self.LOAD_ID = None
		if self.sub_tabs is not None:
			self._loadManager.loadSubtabs(rows, self.LOAD_ID)
		sourcedata = None
		if rows:
			sourcedata = rows[0].sourcedata

		if self.note_widget and self.note_widget.width() > 10:
			# how to know is visible ASK FOR CURRENT TAB BITCH
			self._loadManager.loadNotes(sourcedata)

		self._loadManager.loadWhatever(sourcedata)

		if self.page_type == 'Cut':# and self.cutInfoPanel.isVisible():
			self._loadManager.loadCutInfo(sourcedata)

		if self.movie_view and self.movie_view.isVisible():
			self._loadManager.loadMoviePanel(sourcedata)

		self.__log.debug('_after_grid_selection_changed_DATA done')

		if hasattr(self, 'PARENT_DETAILS_PAGE') \
		   and not self.config_page['main_area_tabs_for_fucks_sake']:
			# oh but what the fuck
			import qshot.gui.pages.details_scratch as details_scratch
			details_scratch._after_grid_selection_changed(self, view, rows)

		elif self.config_page['main_area_tabs_for_fucks_sake']\
		   or self.config_page['solan_sidebar_hack']:
			import qshot.gui.pages.details_scratch as details_scratch
			#reload(details_scratch)
			details_scratch._after_grid_selection_changed(self, view, rows)


	def _on_received_drop(self, view, cell, dropped):
		"""Handle dropped thumbnail"""
		print 'EntityPage received drop:',dropped
		if self.page_type == 'Version'\
		   and hasattr(self, 'SUBTAB_PARENT_ENTITIES_HACK'):
			import qshot.entities.version.scan_folders4 as scan
			reload(scan)
			for thing in scan._VERSION_DROP_HACK_(self.SUBTAB_PARENT_ENTITIES_HACK[0],
			                                      dropped):
				self.GRID.reload('Version _on_received_drop')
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
				self.GRID.reload(_caller='_on_received_drop')
				return
			elif Path(dropped[0]).isdir():
				from qshot.sql.model import Asset
				ass = Asset.find_one(Asset.id==id)
				ass.path_root = Path(dropped[0])
				Asset.commit()
				self.GRID.reload(_caller='_on_received_drop')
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
				self.GRID.reload(_caller='_on_received_drop')
				return
			else:
				self.show_error('Images only, thank you')
				return

# TODO 2015-04-12 save mkulti size thumbnails (o just do backgound batch?)
##		# all types support thumbnail, yes?
##		if self.page_type in ('Asset','User','AssetFile'):
##			qshot.gui.thumbnail.save_thumbnail(self, self.page_type, id, dropped[0],
##			                                   fit='square', widget=self, fancy_return=True,
##			                                   boinkboink=(64,128,240,320,512,720))
##		else:
##			qshot.gui.thumbnail.save_thumbnail(self, self.page_type, id, dropped[0],
##				                               fit='16:9', widget=self, fancy_return=True,
##				                               target_width=320,target_height=180)

		if self.page_type in ('Asset','User','AssetFile'):
			w,h, fit = 320, 320, 'square'
		else:
			w,h, fit = 320, 180, '16:9'

		qshot.gui.thumbnail.save_thumbnail(self, self.page_type, id, dropped[0],
		                                   fit=fit, widget=self, fancy_return=True,
		                                   target_width=w,target_height=h)
		self.GRID.reload(_caller='_on_received_drop')

	def _on_hotkey_pressed(self, hotkey):
		if hotkey in ('Ctrl+S', 'Ctrl+N', 'Ctrl+R', 'Ctrl+D', 'Ctrl+E')\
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


	def _after_page_selected(self, previous_page, **kwargs):
		'''Called by Main.set_page. Page has already been switched when we get
		here.

		Automatic loading of data when showing a page for the first time is
		usually done from here.

		:param EntityPage previous_page: The previously shown page.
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
			self.toolBar.clear(blockSignals=True)
			self.toolBar.custom.setChecked(True)
			self.toolBar.custom.show()
			qth.setValue(self.toolBar.custom, True, True)
			qth.setValue(self.toolBar.shotnames, ','.join(kwargs['names']), True)

			# unset seqname - maybe we could have synced that, but keep it simple
			# TODO: seriously, is seqname actually used anywhere?
			self.__log.debug("self.seqname=''")
			self.seqname = ''

		if self._initial_load_ok(**kwargs):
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

			self._initial_load()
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
			print '_initial_load: window._shown failed'
		return True


	def _initial_load(self, force=False):
		"""Called by _after_page_selected() and SOMETIMES by MainWindow.show()
		(signal_window_shown signal)"""
		if self.page_type=='Assetfile' \
		   and 'qshot.gui.main_pages.PageManager' in str(self.widget.parent()):
			print 'Gallery load - ugliest hack of the week'
			self.load(None, projectname=self.projectname,
					  LOAD_ID='EntityPage._initial_load-#78851-%i' % ttm(),
			          _caller='_initial_load()')

		if force or (self.config_page['auto_load'] \
		             or self.config_page.get('auto_load123') is True \
		             or (self.config_page.get('auto_load_if_filters') is True\
		                 and self.sidebar.has_filters())):# or self.page_type=='Sequence': # SEQUENCE HACK 2014 1 28
			self.load(None, _caller='_initial_load()')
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
		SPLASH.showMessage('Loading settings 1')
		settings = QtCore.QSettings(*self._app_id)
		settings.beginGroup(self.page_type)
		SPLASH.showMessage('Loading settings')

	def __commands():pass

	def _on_hotkey_pressed(self, hotkey):
		if hasattr(self, 'note_widget') \
		   and hotkey in ('Ctrl+S','Ctrl+R','Ctrl+N','Ctrl+D'):
			# todo: ensure note_widget is visible when pressing Control-N
			self.note_widget._on_hotkey_pressed(hotkey)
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
			reload(details_scratch)
			details_scratch.rename_shots(self)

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
			import qshot.scratch
			reload(qshot.scratch)
			qshot.scratch.save_multiple_sep2014(self, **args)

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
		entities = self.get_selected_entities()
##		if CONFIG.THUMBNAIL_CLEANUP:
		import qshot.api.thumbnail2 as api_thumbnail2
		print 'RELOAD api_thumbnail2'
		reload(api_thumbnail2)
		api_thumbnail2.refresh_thumbnails_command(self.page_type, entities, fit)
		self.GRID.reload('cmd_refresh_thumbnails')


	def cmd_thumbnail_command(self, what):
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
		def after_save(records):
			ids = [r['id'] for r in records]
			self.GRID.reload(filters=qshot.NO_VALUE, force_load=ids, select_rows=ids)
		import qshot.gui.create_entities as cr
		reload(cr)
		gui = cr.show_dialog(self.widget, self.page_type, project=self.projectname)
		gui.after_save.connect(after_save)

	def set_focus_searchfield(self):
		self.__log.debug('')
		self.page_layout.search_lineedit_UGLY.setFocus()

	selectedEntities = get_selected_entities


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

class PageWrapper(object):
	def __init__(self, page):
		self.page = page
		self.widget = page
		self.parent = page.widget.parent()
##			def sync_selection(self, view, indexes):
##				import qshot.gui.pages.entity_page_scratch as scratch
##				relo ad(s cratch)
##				scratch.sync_selection(self, view, indexes)

class SidebarRight(QtGui.QWidget):
	def __init__(self, parent):
		super(SidebarRight, self).__init__(parent.widget)
		layout = QtGui.QVBoxLayout(self)
		self.DADDY = parent
		self.tabs = {}

		self.setLayout(layout)
		self.setContentsMargins(0,0,0,0)
		layout.setContentsMargins(0,0,0,0)
		layout.setSpacing(0)

		from qshot.gui.pages.entity_tabs import TearOffableTabWidget
		rightTabs = TearOffableTabWidget(self,
		                                 self.DADDY.objectName()+'/rightSidebarBaby',
		                                 paintTearoffButton=False,
		                                 parentLayout = layout,
		                                 hideOnTearOff = self.DADDY.page_layout._widget_right)
		#rightTabs.setTabPosition(QtGui.QTabWidget.East)
		rightTabs.setDocumentMode(gui_config.look['documentMode'])
		rightTabs.setStyleSheet('''{
                border-top: 1px solid red;
                border-right: 1px solid red;
        }''')
		CONFIG._set_tooltip(rightTabs, 'right side QTabWidget 023302')
		layout.addWidget(rightTabs)

##		def restoreNoteWidget(*x):
##			#layout.addWidget(rightTabs)
##			self.page_layout._widget_right.show()
##		rightTabs.signal_window_torn_off.connect(lambda: self.page_layout._widget_right.hide())
##		rightTabs.signal_restore_panel.connect(lambda: self.page_layout._widget_right.show())
		self.tabWidget = rightTabs
		layout.addWidget(self.tabWidget)
		#return layout, rightTabs


	def addNoteTab(self):
		'''Todo: Make this page and project dependent'''
		#self.__log.debug('')
		tm = ttm()
		if self.DADDY.page_type == 'Cut':# 2.37 CutPage
			# the cut page shows notes for shots
			config_page = self.DADDY.config_page.copy()
			config_page['page_type'] = 'Shot'
		else:
			config_page = self.DADDY.config_page

		import qshot.entities.note.note_sidepanel as note_sidepanel
		noteWidget = note_sidepanel.NoteWidget(self, config_page)
		_loggers.timing('Build', 'note widget', tm)

		if CONFIG2.note_space:
			noteWidget.setContentsMargins(5,10,5,5) # ltrb
		else:
			noteWidget.setContentsMargins(5,5,5,5) # ltrb
# / 2.3.8 conflict
				# reparent the Note header thing to top of layout
				#rightSideLayout.insertWidget(0, self.note_widget.noteHeaderWidget)
	##			notewidget.noteHeaderWidget.setFixedHeight(27)
	##			pixmap = pixmap.transformed( QtGui.QMatrix().rotate(180))

		self.tabWidget.addTab(noteWidget,
		                      qicons.qshot.Note.getQIcon(),
		                      'Notes')

		noteWidget.tearoffButton.clicked.connect(self.tabWidget.tearOff)
		self.tabs['Note']  = noteWidget
		self.noteTab = noteWidget

		# parent the note label to the top of the sidePanel, above the tabWidget
		self.layout().insertWidget(0, noteWidget.noteHeaderWidget)
		noteWidget.noteHeaderWidget.setMinimumHeight(40)
		noteWidget.noteHeaderWidget.setMaximumHeight(40)
		noteWidget.setContentsMargins(0,0,0,0)
		noteWidget.layout().setContentsMargins(0,0,0,0)
		#noteWidget.noteHeaderWidget.setStyleSheet('background-color:lightBlue')
		return noteWidget

	def addMovieTab(self):
		import qshot.entities.movie.page.movie_widgets as movie_widgets
		self.movieTab = movie_widgets.MoviePanel()
		self.tabWidget.addTab(self.movieTab,
		                      qicons.filetypes.mov.getQIcon(),
		                      'Movies')
		self.tabs['Movie']  = self.movieTab

	def addTakeTab(self):
##		import qshot.ui.shotForm_sm_3_ui as shotForm
##		widget = QtGui.QWidget(self)
##		ui = shotForm.Ui_Form()
##		ui.setupUi(widget)
##		self.tabWidget.addTab(widget, qicons.film.camera_negative.getQIcon(), 'Shot 1')

##		import qshot.ui.shotForm_sm_4_ui as shotForm
##		self.shotTab = QtGui.QScrollArea(self)
##		ui = shotForm.Ui_ScrollArea()
##		ui.setupUi(self.shotTab)
##		self.tabWidget.addTab(self.shotTab, qicons.film.camera_negative.getQIcon(), 'Shot 2')

		import qshot.ui.take_panel_ui as take
		self.takeTab = QtGui.QScrollArea(self)
		ui = take.Ui_ScrollArea()
		ui.setupUi(self.takeTab)
		self.tabWidget.addTab(self.takeTab, qicons.qshot.take.getQIcon(), 'Takes')

