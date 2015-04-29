import sys, os, time, datetime
import imp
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
_LOGNAME = loggers.get_logname(__file__)
#SPLASH.showMess_onDataLoadedage('Loaded loggers', True)

import qshot.qgrid.controller
SPLASH.showMessage('Loaded qgrid.controller', True)

import qshot.gui.menus
SPLASH.showMessage('Loaded gui.menus', True)
import qshot.gui.toolbar3 as toolbar
SPLASH.showMessage('Loaded toolbar', True)
import qshot.qt.widgets.stateful
SPLASH.showMessage('Loaded toolbar', True)

LABELS = False
from qshot.qt.widgets.misc import RotatedLabel
SPLASH.showMessage('Loaded qshot.gui.widgets')

from qshot.lib.qpath import Path
import qshot.config as CONFIG
import qshot.configg.gui as CONFIG2
import qshot.icons2 as qicons

class SignalSlotManager(object): # deprecate
	__debug = loggers.register_logger(_LOGNAME+'.SignalSlotManager').debug
	def __init__(self, daddy):
		self.__debug('')
		self.daddy = daddy
		self.connections = {}

	def connect(self, sender, signal, receiver, slot, lambda_=None):
		self.__debug('')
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


class LazyWidget(QtGui.QWidget):
	__debug = loggers.register_logger(_LOGNAME+'.LazyWidget').debug

	def __init__(self, parent, build_method):
		super(LazyWidget, self).__init__(parent)
		self.__debug('')
		self._built = False
		self._build_method = build_method
		self._JUNIOR_SOLAN_HACK = False

	def build(self):
		if not self._built:
			self.__debug('BUILD LAZY WIDGET')
			self.child_widget = self._build_method(self._JUNIOR_SOLAN_HACK)
			self._built = True
			layout = QtGui.QVBoxLayout(self)
			self.setContentsMargins(0,0,0,0)
			layout.setContentsMargins(0,0,0,0)
			layout.addWidget(self.child_widget)
		return self.child_widget


class LoadManager(object):
	__debug    = loggers.register_logger(_LOGNAME+'.LoadManager').debug
	def __init__(self, page):
		self.page = page

	def loadSubtabs(self, rows, LOAD_ID):
		self.__debug('call load on subtabs')
		self.page.sub_tabs.load([r.sourcedata for r in rows],
			                   self.page.projectname, seqname='', what='',
			                   LOAD_ID = LOAD_ID)

	def loadNotes(self, sourcedata):
		# TODO: Better testing of whether it's visible
		import qshot.entities.note.note_sidepanel_scratch as note_sidepanel_scratch
		if CONFIG.debug['reload_notes']:
			reload(note_sidepanel_scratch)#

		self.__debug('call load on NotePanel')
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
		self.page.cutInfoPanel.load(sourcedata)# 2.37 load refactor

	def loadMoviePanel(self, sourcedata):
		self.page.movie_view.load(sourcedata)# 2.37 load refactor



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
	signal_set_url = QtCore.pyqtSignal(dict)
	signal_show_message = QtCore.pyqtSignal(str, str, str)
	signal_show_info_popup = QtCore.pyqtSignal(str, int)
	signal_set_dirty = QtCore.pyqtSignal(dict)

	# dont know anout these
	kuk = pyqtSignal()
	signal_got_sequence_list = pyqtSignal(list)
	data_loaded = pyqtSignal(list)
	got_imseq = pyqtSignal(unicode, unicode, unicode)
	restore_defaults = pyqtSignal()
	show_panel = pyqtSignal(str)
	model_sorted = pyqtSignal(int, int, str) # does nothing

	#set_debug_text = QtCore.pyqtSignal(str)

	switch_to = QtCore.pyqtSignal(str, list)

	# belongs to VersionPage
	load_media_from_versionpage = QtCore.pyqtSignal(list)

	_sig_recv_detailpage_save_new = QtCore.pyqtSignal(list)
	_sig_recv_detailpage_updated = QtCore.pyqtSignal(list)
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
	__debug    = loggers.register_logger(_LOGNAME+'.EntityPage').debug
	__info     = loggers.register_logger(_LOGNAME+'.EntityPage').info
	__critical = loggers.register_logger(_LOGNAME+'.EntityPage').critical
	__signal   = loggers.register_logger(_LOGNAME+'.EntityPage'+'.signals').warn
	__error    = loggers.register_logger(_LOGNAME+'.EntityPage'+'.signals').error

	_config_overrides = {}
	_defaults = {}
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
	             **swallow):
		tm = time.time()
		self.__critical('%s.__init__()' % self.__class__.__name__)
		self.DICT = self.__dict__
		self._PAGE_IDS[len(self._PAGE_IDS)] = self
		self._PAGE_ID = len(self._PAGE_IDS)
		self._initial_load_done = False
		self._loadManager  = self._loadManagerClass(self)

		if CONFIG.NEW_WIDGETNAME_HACKS:
			if project:
				self._NAME_REALLY_REALLY = '%s-%s' % (projectname, self.page_type)
				self._NAME = '%s-%s' % (projectname, self.page_type)
			else:
				self._NAME_REALLY_REALLY = 'x-%s' % (self.page_type)
				self._NAME = 'x-%s' % (self.page_type)
		if widget_name:
			print 'widget_name passed',widget_name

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
##		    'name':         widget_name or ('%s-%s' % (projectname, self.page_type) \
##		                                    if projectname else self.page_type),
		    'project':      project,
		    'projectname':  projectname,
		    'config_global':config_global,
		    'initialView': initialView,
		    'is_subtab':   is_subtab,
		    'select_initial_entity': select_initial_entity,
		    'hello':       'dkjsiw3u'
		})
		if CONFIG.NEW_WIDGETNAME_HACKS:
			self.config_page['widget_name__aug2014'] = self.config_page['name'] # huh?
			if self.config_page['name'] in self._PAGES_BY_NAMES:
				print 'widget name %s already registered'
			else:
				self._PAGES_BY_NAMES[self.config_page['name']] = self

		for k in ('main_area_tabs_for_fucks_sake','solan_sidebar_hack'):
			self.config_page[k] = config2.get_gui_config(self.config_page['page_type'],
			                                             self.config_page['project'], k)

		try:
			if project['code']=='solan2' and self.page_type == 'Shot':
				self.config_page['gridConfig']['enableDragXXX'] = True
		except:
			pass


		for k in ('note_widget','movie_view','sidebar_right_tabwidget',
		          'toolBar','sub_tabs','sidebar','sidebar_right','details','tab_details'):
			setattr(self, k, None)
		self._current_filters = qshot.NO_VALUE
		self._is_loading = False
		self._parentPage = parentPage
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

		self.widget = EntityPage_mainWidget(parent, self)
		self.widget.setContentsMargins(1,1,0,1) # ltrb
		self.widget.daddy = self

		# will be set to True when page contents are built, upon selecting the page
		self._built = False
		loggers.timing('Built', 'Init page %s' % self.page_type, tm)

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


	def _get_module(self, projectname, what):
		if self.page_type=='Shot' and what=='details':
			import qshot.gui.pages.details
			return qshot.gui.pages.details
		if what in self.config_page['classes2']:
			return self.config_page['classes2'][what]
		elif what.capitalize() in self.config_page['classes2']:
			print 'WARNING: Capitalized class name'
			return self.config_page['classes2'][what.capitalize()]
		import qshot
		return qshot._get_page_module(self.page_type, projectname, what)

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __build():pass

	def objectName(self):
		return self._NAME

	def _build_pagelayout(self):
		"""Build a whole lot of subtabs and right sidebar stuff. This will all be
		cleaned up and moved to the relevant entity classes and so on"""
		self.__debug('')
		import qshot.gui.pages.page_layout as page_layout
		self.page_layout = page_layout.PageLayout(self.widget, self.config_page)

		if self.config_page.get('main_area_tabs_for_fucks_sake'):
			self.page_layout.shitTab.currentChanged.connect(lambda *x: self._on_switch_tabs(*x))

		config = self.config_page
		pg = self.page_layout

		if config['has_subtabs']:# and CONFIG.debug['build_subtabs']:
			self.sub_tabs = self._build_subtabs()
		else:
			pg._splitter_center__bottom_frame.hide()

		if config['has_sidebar']: # TODO: maybe not need this - enough to look for module?
			self.sidebar = self._build_sidebar()
			if self.sidebar:
				pg._sidebar_layout.addWidget(self.sidebar)
			else:
				print 'WARNING: %s has not sidebar' % self.page_type
		if not self.sidebar: # double huh
			pg.sidebar_widget.hide()
			pg.kakkakak.setContentsMargins(5, 0, 0, 0)

		if (config['has_details']) \
		   or config.get('has_notes') or config.get('has_movie'):
			# build the right side panel that will contain notes, project details, etc
			rightSideLayout, rightTabs = self._hacky_sidebar_right_tabs(pg)
			self.sidebar_right_tabwidget = rightTabs
		else:
			pg._widget_right.hide()
			return

		if config['has_details']:
			self.details = self._build_sidebar_details_form()
			rightTabs.addTab(self.details,
			           qicons.gui.form.getQIcon(),
			           self.config_page['page_type'] + ' Details')

		if config.get('has_notes'):
			self.note_widget = self._build_note_panel()
			if CONFIG2.note_space:
				self.note_widget.setContentsMargins(5,10,5,5) # ltrb
			else:
				self.note_widget.setContentsMargins(5,5,5,5) # ltrb

			# reparent the Note header thing to top of layout
			rightSideLayout.insertWidget(0, self.note_widget.noteHeaderWidget)
##			notewidget.noteHeaderWidget.setFixedHeight(27)
##			pixmap = pixmap.transformed( QtGui.QMatrix().rotate(180))

			rightTabs.addTab(self.note_widget,
			           qicons.qshot.Note.getQIcon(),
			           'Notes')

			self.note_widget.tearoffButton.clicked.connect(rightTabs.tearOff)

		if config['has_movie']:
			import qshot.entities.movie.page.movie_widgets as movie_widgets
			self.movie_view = movie_widgets.MoviePanel()
			rightTabs.addTab(self.movie_view,
			           qicons.filetypes.mov.getQIcon(),
			           'Movies')

		if self.page_type == 'Cut':# 2.37 CutPage
			import qshot.entities.cut.page.cut_widgets as cut_widgets
			self.cutInfoPanel = cut_widgets.CutInfo(self.widget, self.config_page)
			rightTabs.insertTab(0, self.cutInfoPanel, qicons.qshot.editorial.getQIcon(), 'Cut')
			rightTabs.setTabPosition(QtGui.QTabWidget.North)
			rightTabs.setContentsMargins(0,10,0,0)

		if self.sidebar_right:
			pg._layout_left.insertWidget(2, self.sidebar_right)

		if self.config_page['solan_sidebar_hack']:
			self._solan_shot_sidebar_hack()

		if self.page_type == 'Cut':
			try:
				# HIERO HACK 2015-04-12
				mainWindow = self.config_global.mainwindow_instance
				if hasattr(mainWindow, '_NOTES_DADDY_WIDGET_HACK'):
					layout = mainWindow._NOTES_DADDY_WIDGET_HACK.layout()
					layout.addWidget(self.note_widget)
					#self.note_widget.build()
					self.note_widget.setVisible(True)

					layout = mainWindow._INFO_DADDY_WIDGET_HACK.layout()
					layout.addWidget(self.cutInfoPanel)
					#self.cutInfoPanel.build()

					pg._widget_right.hide()
			except:
				pass

	def allThemPanels(self):
		panels = {}
		if self.note_widget:
			panels['Note'] = self.note_widget
		if self.sidebar:
			panels['sideBar'] = self.sidebar
		if self.sidebar_right_tabwidget:
			panels['sideBar_right_tabWidget'] = self.sidebar_right_tabwidget

		if self.movie_view:
			panels['Movie'] = self.movie_view
		if hasattr(self, 'cutInfoPanel'):
			panels['cutInfo'] = self.cutInfoPanel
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
		self.sidebar_right_tabwidget.addTab(self.solan_hacktab,
	                                        qicons.shotgun.Shot.getQIcon(),
	                                        tabLabel)


	def _hacky_sidebar_right_tabs(self, pg):
		"""Make NoteWidget tearoffable"""
		self.__debug('')
		# not sure why we have all this extra widget/layout stiff here
		sillyHackFrame = QtGui.QWidget(self.widget)
		pg._layout_right.addWidget(sillyHackFrame)
		layout = QtGui.QVBoxLayout(sillyHackFrame)
		sillyHackFrame.setContentsMargins(0,0,0,0)
		layout.setContentsMargins(0,0,0,0)
		pg._layout_right.setContentsMargins(5,0,0,0) # ltrb

		from qshot.gui.pages.entity_tabs import TearOffableTabWidget
		rightTabs = TearOffableTabWidget(self.widget,
		                                 self.objectName()+'/rightSidebarBaby',
		                                 paintTearoffButton=False,
		                                 parentLayout = layout,
		                                 hideOnTearOff = self.page_layout._widget_right)
		rightTabs.setTabPosition(QtGui.QTabWidget.East)
		rightTabs.setDocumentMode(config2.look['documentMode'])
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

		return layout, rightTabs


	def build(self):
		tm = time.time()
		self.__critical('Build %sPage' % self.page_type)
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
		self.__info('parent views to layout')

		# we're iserting the toolbar into the grid's mainLayout, so do that last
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
		if self.config_page.get('main_area_tabs_for_fucks_sake'):
			self._build_details_tab()

		self._hide_stuff()
		self.__critical('Build %sPage done - %s sec' % (self.page_type, time.time()-tm))
		loggers.timing('Build', 'Built page %s' % self.page_type, tm)
		self.allThemPanels()


	def _hide_stuff(self):
		"""Hide sidebar, subtabs parent widgets when page doesnt have it"""
		if not self.sidebar:
			self.page_layout.sidebar_widget.hide()
		if not self.sub_tabs:
			self.page_layout._splitter_center__bottom_frame.hide()


	def _build_subtabs(self):
		self.__debug('')

		if hasattr(self, 'HACKSHIT_EntityTab'):
			# this page already is IN a subtab
			return

		#module = self._get_module(self.projectname, 'subtabs')

		def on_subtabs_tearoff(parent_widget):
			parent_widget.hide()

		def on_subtabs_restore(parent_widget, parent_layout, widget):
			parent_layout.addWidget(widget)
			parent_widget.show()

		tm = time.time()
		parent_layout = self.page_layout._splitter_center__bottom_layout
		parent_widget = self.page_layout._splitter_center__bottom_frame
		if self.config_page['has_subtabs']:# in ('Project', 'Asset', 'Shot'):
			# dont load subtabs in page that already is in a subtab

			import qshot.gui.pages.entity_tabs as entity_tabs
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

			loggers.timing('Build subtabs', 'EntityTabWidget done', tm)
			return sub_tabs


	def _build_sidebar(self):
		'''Todo: Make this page and project dependent'''
		self.__debug('')
		module = self._get_module(self.projectname, 'sidebar')
		if not module:
			return None
		tm = time.time()
		sidebar = module.SideBar(self.widget, config_page=self.config_page)
		sidebar.SEARCH_FIELD_UGLY_HACK = self.page_layout.search_lineedit_UGLY
		if qshot.EXECUTABLE == 'rv':
			sidebar.mainLayout.insertWidget(0, self.page_layout.sidebar_widget.search_frame)

		saved_text = sidebar.get_saved_settings().get('text_search')
		if saved_text:
			qth.setValue(sidebar.SEARCH_FIELD_UGLY_HACK,
			             saved_text, True)
			sidebar.SEARCH_FIELD_UGLY_HACK.updateClearButton(saved_text)
		print 'BUILD SIDEBAR', round(time.time()-tm, 3)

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
		tm = time.time()
		self.__debug('')
		module = self._get_module(self.projectname, 'details_form')
		if not module:
			return None
		details = module.DetailsForm(self.widget, self.projectname)
		print '_build_details_tab', round(time.time()-tm, 2)
		return details


	def _build_details_tab(self):
		self.__debug('')

		def lazy_build(_JUNIOR_SOLAN_HACK=False):
			tm = time.time()
			module = self._get_module(self.projectname, 'details')
			tab_details = module.DetailsTab(self.widget, self.page_type,
			                                self.projectname, self,
			                                junior = _JUNIOR_SOLAN_HACK)

			if hasattr(tab_details.gui, 'gridCombo'):
				import qshot.qgrid.gridCombo
				qshot.qgrid.gridCombo.connectComboToGrid(self.GRID.CONTROLLER,
				                                         tab_details.gui.gridCombo)

			loggers.timing('Build', 'details_tab', tm)

			# @654587
			# stupid fix for bug where entity isn't selected on initial load if entity
			# is selected in main grid
			slect = self.get_selected_entities(quiet=True)
			if slect:
				tab_details.set_entity(slect[0], force=True)
			return tab_details

		self.tab_details = LazyWidget(self.widget, lazy_build)
		try:
			self.page_layout.insert_details_tab(self.page_type, self.tab_details)
		except Exception as err:
			print err

		if 'maya' in sys.executable.lower():
			self.tab_details.hide()
		return self.tab_details


	def _on_switch_tabs(self, tabnum):
		self.__debug('')
		if tabnum == 1:
			if isinstance(self.tab_details, LazyWidget):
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
			if self.tab_details and self.tab_details.__dict__.get('DIRTY'):
				self.tab_details.clear()
				if self.tab_details.DIRTY:
					self.GRID.reload(_caller='_on_switch_tabs')
					self.tab_details.DIRTY = False


	def _build_note_panel(self):
		'''Todo: Make this page and project dependent'''
		self.__debug('')
		tm = time.time()
		if self.page_type == 'Cut':# 2.37 CutPage
			# the cut page shows notes for shots
			config_page = self.config_page.copy()
			config_page['page_type'] = 'Shot'
		else:
			config_page = self.config_page

		import qshot.entities.note.note_sidepanel as note_sidepanel
		noteWidget = note_sidepanel.NoteWidget(self.widget, config_page)
		loggers.timing('Build', 'note widget', tm)
		return noteWidget


	def _set_toolbar(self):#, width=None, height=None):
		self.__debug('')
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
		self.__debug('')
		module = self._get_module(self.projectname, 'grid')
		if not module:
			import qshot.gui.pages.entity_grid as module
		#if page_module

		gridConfig = self.config_page['gridConfig']
		if 'enableDragXXX' not in gridConfig and self.config_page['has_notes']:
			print 'WARNING: Forcing dragEnabled on page with Notes'
			gridConfig['enableDragXXX'] = True

		args = dict(DADDY = self,
		            page_type      = self.config_page['page_type'],
		            projectname    = self.config_page['projectname'],
		            name           = self.config_page['name'],
		            app_id_REFACTOR_2015 = self.config_global['app_id_REFACTOR_2015'],

		            parent_widget  = self.widget,
		            classes        = self.config_page['classes2'],
		            gridConfig     = gridConfig
		            )
		self.GRID = module.Grid(**args)
		self.GRID.add_view()
		self.CONTROLLER = self.GRID.CONTROLLER
		self.CONTROLLER.signal_dataLoaded.connect(self._onDataLoaded)


	def _after_build(self): # signal?
		self.__debug('')
		#self._after_build__apply_settings()
		#self._init_slots()
		if CONFIG.TAB_NAVIGATION:
			try:
				self._setCustomTabOrder()
			except:
				pass


	def _init_slots_after_build(self):
		self.__debug('')
		# connect to contextMenu signal on view

		if hasattr(self, 'CONTROLLER'):
			# todo 2.0: move to subpage
			for view in self.CONTROLLER.views.views():
				self.__signal(self.SIGNALS.connect(
				    view, 'showingContextMenu', self, '_on_show_contextmenu'))

				#for view in self.CONTROLLER.views.views():
				if hasattr(view, 'showingTaskMenu'):
					self.__signal(self.SIGNALS.connect(
					    view, 'showingTaskMenu', self, '_on_show_taskmenu'))

			self.__signal(self.SIGNALS.connect(
			    self.CONTROLLER.VIEW.header(), 'sectionResized', self, '_on_view_changed'))

			self.__signal(self.SIGNALS.connect(
			    self.CONTROLLER.VIEW.header(), 'sectionCountChanged', self, '_on_view_changed'))

			def emit_data_loaded(x):
				self.__signal('EntityPage emit data_loaded')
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
			self.__debug('EntityPage > call self.GRID._on_data_loaded')
			self.GRID._on_data_loaded(*x)
		self.widget.data_loaded.connect(_on_data_loaded) # when is this used?

		if hasattr(self, '_mixin__init_slots_after_build'):
			self._mixin__init_slots_after_build()

	def tear_off_grid(self, parent=None):
		if parent:
			parent.addWidget(self.view().parent())

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __toolbars():pass


	def disable_toolbar(self, busycursor=True):
		'''Disable the toolbar. Run a QTimer that re-enables it after 5 seconds,
		just in case something goes south and the method that is supposeed to
		re-enable it is never called'''
		self.__debug('')
		if busycursor:
			self.widget.setCursor(Qt.BusyCursor)

		QtCore.QTimer.singleShot(5000, self.enable_toolbar)

	def enable_toolbar(self):
		self.widget.setCursor(Qt.ArrowCursor)


	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __data():pass

	def load(self, filters=None, clear=True, force=False, inject=None,
		     #maintain_selection=True,
	         _caller='', LOAD_ID=None):
		self.__critical("%s.load() - caller: %s" % (self.__class__.__name__, _caller))
		self.CONTROLLER.signal_load_called.emit(self, filters or {})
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


	def set_url(self, filters):
		return
		cnf_page = self.config_page
		if not cnf_page['is_subtab']:
			self.config_global['mainwindow_instance'].set_url(
			    projectname = cnf_page['projectname'],
			    page_type = cnf_page['page_type'],
			    filters = filters)

	def _onDataLoaded(self, sourceData):
		# Receiving sourceData from Grid, which is just list, not queryresult.
		# Need to use queryResult
		if CONFIG.TASK_TOTAL and self.config_page['page_type']=='Task':
			sourceData = self.CONTROLLER.sourceData()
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

		if self.config_page['main_area_tabs_for_fucks_sake']:
			try:
				self.tab_details._load_shot_grid
			except: # TypeError
				# probably not built yet
				return
			self.tab_details._load_shot_grid(self.ENTITY_LIST2,
			                                 self.GRID._current_filters)
		#self.get_sequences(self.projectname)


	def clear_subtabs(self):
		self.__debug('')
		if self.sub_tabs:
			self.sub_tabs.clear()


	def get_filters(self, called_from='?'):
		self.__debug('')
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
			self.__debug('get_sequences > no projectname')
			return
		self.__debug('')
		tm = time.time()

		import qshot.reader2
		self.sequences = qshot.reader2.get_seqnames(projectname, status=True,
		                                            title=True, caller='Shotpage.get_sequences')

		message = 'Fetched %i sequences from db in %s seconds' % (len(self.sequences), round(time.time()-tm, 4))
		self.__critical(message)
		print message

		if emit:
			self.__signal("Page.get_sequences > emit got_sequences([%s])" \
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
		self.__debug(text)
		return text


	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __save(): pass


	def set_task_value(self, entities, step, key, value):
		# entities is eg (entity.id, Task), eg Shot.id, Asset.id
		# this wont work with multiple tasks
		# NOOO. entity id if not task exists, huh?
		self.__debug('')
		self.widget.setCursor(Qt.BusyCursor)

		import qshot.api.task as api_task
		kwargs = {str(key): value}
		tasks = api_task.create_or_update(step, entities, **kwargs)
		tasks = [t.extract() for t in tasks]

		if CONFIG.INJECT:
			self.GRID.inject_task(tasks, step, key, value)
		else:
			self.GRID.reload('after task saved', busyCursor=False)
		self.widget.setCursor(Qt.ArrowCursor)


	def set_task_multiple_values(self, entities, step, values):
		self.widget.setCursor(Qt.BusyCursor)
		assert isinstance(values, dict)

		for k, v in values.items():
			values[str(k)] = v

		import qshot.api.task as api_task
		api_task.create_or_update(step, entities, **values)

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
		self.__debug('')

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


	def new_rows(self, ids):
		self.__debug('maintain selection: %s'%ids)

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

		self.__debug('selectRows: %s'%ids)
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
		self.__debug('')
		#tm = time.time()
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
		#self.__debug('GOT SELECTED: %s sec' % round(time.time()-tm, 3))
		#print('GOT SELECTED: %s sec' % round(time.time()-tm, 3))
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
		self.__signal('%i/%i' % (index.row(),index.column()))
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
		self.__signal('')
		if self.page_type in ('Take','Version','Movie')\
		   and not self.sidebar.has_filters():
			# suddenly got this bug 2015-02-03
			self.__debug('no filters - clear grid')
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
				self.__critical('no filters - show everything')
				self.load(filters=None, _caller='_on_sidebar_filters_changed')
			else:
				self.views().clear()
		else:
			self.load(filters=filters, _caller=caller)


	def _on_show_contextmenu(self, menu):
		self.__debug('')

		if hasattr(menu, 'signal_set_task_value'):
			self.__signal(self.SIGNALS.connect(
				menu, 'signal_set_task_value', self, 'set_task_value'))
			self.__signal(self.SIGNALS.connect(
				menu, 'signal_set_task_multiple_values', self, 'set_task_multiple_values'))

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

		if hasattr(menu, 'signal_set_dirty'):
			def emit_set_dirty(x):
				self.widget.signal_set_dirty.emit(x)
			menu.signal_set_dirty.connect(emit_set_dirty)
		else:
			print 'menus has no signal_set_dirty'

		if hasattr(self, '_mixin__on_show_contextmenu'):
			self._mixin__on_show_contextmenu(menu)


	def _on_view_changed(self):
		self.__debug('')
		if CONFIG.BETA_DELAYED_BUILD:
			self.__debug('delayed build')
			if self.page_type=='Shot' and not self.sidebar.BUILT:
				QtGui.QApplication.processEvents()
				self.sidebar.build_widgets()
		return


	def _on_grid_selection_changed_DATA(self, view, rows):
		"""Called when Controller.signal_selectionChanged_DATA is emitted.
		Loads the DetailsTab if required, The same signal is picked up by
		MainWindow.on_view_selection_changed_DATA"""
		self.__debug('_on_grid_selection_changed_DATA start')
		if self.details and self.details.isVisible():
			# should do this in _after_grid_selection_changed() if details loading loads more data from db
			self.__debug('call self.details.set_values')
			self.details.set_values([r.sourcedata for r in rows])
		self.__debug('_on_grid_selection_changed_DATA done')


	def set_load_id(self):
		selected = self.get_selected_entities()
		if not selected:
			self.LOAD_ID = str(time.time())
			return
		selected = selected[0]
		page_or_tab = ['page','subtab'][self.sub_tabs is not None]
		self.LOAD_ID = '%s/%i(%s) %s/%s %s' % (self.config_page['page_type'],
		                                       self._PAGE_ID, page_or_tab,
		                                       selected['entity_type'],
		                                       selected['id'],
		                                       time.time())


	def _after_grid_selection_changed_DATA(self, view, rows):
		self.__debug('_after_grid_selection_changed_DATA start')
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

		if self.page_type == 'Cut':# and self.cutInfoPanel.isVisible():
			self._loadManager.loadCutInfo(sourcedata)

		if self.movie_view and self.movie_view.isVisible():
			self._loadManager.loadMoviePanel(sourcedata)

		self.__debug('_after_grid_selection_changed_DATA done')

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

		self.__debug('')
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
		self.__debug('')
		projectname = str(projectname) # sip
		self.__debug("EntityPage.set_projectname('%s')" % projectname)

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
		self.__debug('')

		#self.widget.set_debug_text.emit('')

		if not self.widget.children():
			# TODO: DO WE WANT TO CALL BUILD HERE OR FROM SELF.ADD_PAGE
			# this messes up with load - initial load is always a pain
			# todo: autoload yeah no
			tm = time.time()
			self.build()

			loggers.timing('Build', '%s %s' % (self.projectname,
			                                  self.config_page['page_type']), tm)

		if kwargs.get('names'):
			raise Exception('That wasnt supposed to happen')
			self.__debug('syncing Shot/Take page; set toolbar stuff')
			self.toolBar.clear(blockSignals=True)
			self.toolBar.custom.setChecked(True)
			self.toolBar.custom.show()
			qth.setValue(self.toolBar.custom, True, True)
			qth.setValue(self.toolBar.shotnames, ','.join(kwargs['names']), True)

			# unset seqname - maybe we could have synced that, but keep it simple
			# TODO: seriously, is seqname actually used anywhere?
			self.__debug("self.seqname=''")
			self.seqname = ''

		if self._initial_load_ok(**kwargs):
			print 'do initial load'
			self.widget.setCursor(Qt.BusyCursor)
			QtCore.QTimer.singleShot(5000, lambda: self.widget.setCursor(Qt.ArrowCursor))

			# very very cheap hack to have all ui elements in place immediately,
			# not after load has finished
			tm = time.time()
			self.widget.hide()
			QtGui.QApplication.processEvents()
			self.widget.show()
			QtGui.QApplication.processEvents()
			print 'force widget position hack', round(time.time()-tm, 3)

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


	def _initial_load(self):
		"""Called by _after_page_selected() and SOMETIMES by MainWindow.show()
		(signal_window_shown signal)"""
		if self.page_type=='Assetfile' \
		   and 'qshot.gui.main_pages.PageManager' in str(self.widget.parent()):
			print 'Gallery load - ugliest hack of the week'
			self.load(None, projectname=self.projectname,
					  LOAD_ID='EntityPage._initial_load-#78851-%i' % time.time(),
			          _caller='_initial_load()')

		if self.config_page['auto_load'] \
		   or self.config_page.get('auto_load123') is True \
		   or (self.config_page.get('auto_load_if_filters') is True\
		       and self.sidebar.has_filters()):# or self.page_type=='Sequence': # SEQUENCE HACK 2014 1 28
			self.load(None, _caller='_initial_load()')
			self.config_page['auto_load'] = -1 # deprecate?


	def _toggle_views(self, which):
		self.__debug('')
		if not self.widget.isVisible():
			self.__signal('cancelled; page not visible')
		else:
			self.__signal('call controller.views.setLayout')
			self.CONTROLLER.views.setLayout(which)


	def _set_thumbnail_size(self, value):
		self.__debug('')
		self.CONTROLLER.views.setThumbSize(value)

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __load_subPanels(): pass

	def __show_stuff():pass


	def show_error(self, err, title='Error'):
		self.__debug('')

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
		self.__debug('')
		etype = etype or self.page_type
		projectname = projectname or getattr(self, 'projectname', '')
		settings = QtCore.QSettings(*self._app_id)
		settings.beginGroup('views')
		settings.beginGroup('%s/%s' % (etype, projectname))
		return settings

	def get_setting(self, what):
		self.__debug('')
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
		self.__debug('')
		settings = QtCore.QSettings(*self._app_id)
		settings.beginGroup(self.page_type)

		if hasattr(self, 'step'):
			prefix = self.projectname+'/step'
			settings.setValue(prefix, self.step)
			self.__debug("    %s: '%s'" \
			             % (prefix , settings.value(prefix, '')))
		else:
			self.__debug("%sPage has no steps" % self.page_type)

	def _after_build__apply_settings(self):
		SPLASH.showMessage('Loading settings 1')
		settings = QtCore.QSettings(*self._app_id)
		settings.beginGroup(self.page_type)
		SPLASH.showMessage('Loading settings')

	def __commands():pass

	def _on_hotkey_pressed(self, hotkey):
		bar = self.sidebar
		if hasattr(self, 'note_widget') \
		   and hotkey in ('Ctrl+S','Ctrl+R','Ctrl+N','Ctrl+D'):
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
		self.__debug(what)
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
		else:
			self.widget.signal_command.emit(what, args)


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
		self.__debug('')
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


##			def sync_selection(self, view, indexes):
##				import qshot.gui.pages.entity_page_scratch as scratch
##				relo ad(s cratch)
##				scratch.sync_selection(self, view, indexes)