__all__ = [ 'LoadManager' , 'LazyWidget' , 'EntityPage_Gui' ]

import sys, os, time
ttm = time.time

"""

		if self.projectname =='odd'\
		   and self.page_type=='Asset'\
		   and CONFIG.ASSTOOL_TEST:
			SCRATCH.addAssToolTab(self, TAB)
"""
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
import qshot.gui.menus
import qshot.gui.toolbar3 as toolbar
import qshot.qt.widgets.stateful
from qshot.lib.qpath import Path
import qshot.config as CONFIG
import qshot.configg.gui as CONFIG2
import qshot.icons2 as qicons
import qshot.gui.pages.entity_grid as entity_grid
LABELS = False
SPACE = 0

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
			self.setContentsMargins(SPACE,SPACE,SPACE,SPACE)
			layout.setContentsMargins(SPACE,SPACE,SPACE,SPACE)
			if isinstance(self.child_widget, QtGui.QWidget):
				layout.addWidget(self.child_widget)
			else:
				layout.addWidget(self.child_widget.widget)
			if load:
				self.child_widget._initialLoad(force=True)

		return self.child_widget

class EntityPage_Gui(object):
	__log = _loggers.register_logger(_LOGNAME+'.EntityPage')

	def __init__(self, page, MEGA):
		self.page = page
		self.APP = MEGA

		for k in ('page_type', 'widget', 'config_page', 'config_global',
		          'project', 'projectname', 'widget', '_app_id', '_parentPage'):
			setattr(self, k, getattr(page, k))

		for k in ('sidePanel', 'sidebar_right_tabwidget',
		          'toolBar','sub_tabs','sidebar','sidebar_right','details',
		          'tab_details'):
			setattr(self, k, None)

		self.mainTabs = {'main': self}
		self.panels = {'main': self,
		               'movieView': None,
		               'noteWidget': None}
		self.lazyWidgets = {}
		self.page = page
		self.DADDY = page


		# will be set to True when page contents are built, upon selecting the page
		self._built = False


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
					try:
						self.widget.setTabOrder(self.GRID.view(),
							                    self.sub_tabs.mainShitWidget())
					except:
						pass # fixme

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
		# Really ought to be much more automatic - at least for EntityTabs

		import qshot # wtf
		modules = self.config_page.classes2
		if what=='entity_tabs':
			module = qshot._get_page_module(self.page_type, projectname,
			                                what, default, modules)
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
		return self.DADDY.objectName()
	def clear(self):
		return self.DADDY.clear()

	@property
	def step(self):
		return self.DADDY.step
	@property
	def ENTITY_LIST2(self):
		return self.DADDY.ENTITY_LIST2

	def _build_pagelayout(self):
		"""Build a whole lot of subtabs and right sidebar stuff. This will all be
		cleaned up and moved to the relevant entity classes and so on"""
		self.__log.debug('')
		import qshot.gui.pages.page_layout as page_layout
		self.page_layout = page_layout.PageLayout(self.widget,
		                                          self.config_page,
		                                          page = self.DADDY,
		                                          MEGA = self.APP)

		if self.hasMainTabs() and self.isMainTab():
			self.page_layout.centerTabWidget.blockSignals(True) # huh, why is _onSwitchMainTab getting called
			self.page_layout.centerTabWidget.currentChanged.connect(lambda *x: self._onSwitchMainTab(*x))
			self.page_layout.centerTabWidget.blockSignals(False)

		config = self.config_page
		pg = self.page_layout


		# 2.6 refactor - hide task sright panel in subtab
		"""
				if not hasattr(self, 'HACKSHIT_EntityTab')\
		   and (config['has_details'] \
		        or config.get('has_notes') \
		        or config.get('has_movie')):
			layout, TAB = self._hacky_sidebar_right_tabs(pg)
			self.sidebar_right_tabwidget = TAB
		else:
			pg._widget_right.hide()
			return
		"""
		##############if config['has_movie'] and not hasattr(self, 'HACKSHIT_EntityTab'):
		if self.sidebar_right:
			pg._layout_left.insertWidget(2, self.sidebar_right)

		if config['is_subtab'] or config.get('hideSidePanelFuckYouVeryMuch'):
			pg.sidebar_widget.hide()
			pg.mainSplitter_rightWidget.hide()
			pg.mainContentLayout.setContentsMargins(5, 0, 0, 0)
			pg.centerSplitter_bottomWidget.hide()
		else:
			if config['has_sidebar']:
				self.sidebar = self._build_sidebar()
				if self.sidebar:
					pg.sidebar_widget._sidebar_layout.addWidget(self.sidebar)

			if config['has_subtabs']:# and CONFIG.debug['build_subtabs']:
				self.sub_tabs = self._build_subtabs()
			else:
				pg.centerSplitter_bottomWidget.hide()

			if (config['has_details']) \
		       or config.get('has_notes') \
			   or config.get('has_movie') \
			   or config.get('has_right_sidebar')\
			   and not config.get('hideSidePanelFuckYouVeryMuch'):
				# build the right side panel that will contain notes, project details, etc
				self.sidePanel = self._buildSidePanel()

# what the fuck happened here?
##	def _buildSidePanel(self):
##		self.__log.debug('')
##		panel = self.page_layout.mainSplitter_rightWidget
##		tabWidget = panel.insertTabWidget({'config_page': self.config_page,
##		                                   'projectname': self.config_page['projectname'],
##		                                   'page_type':   self.config_page['page_type'],
##		                                   'app_id':      self.config_global['app_id'],
##		                                   'config_global': self.config_global},
##		                                  HACK_SHIT_daddy_Page = self.page,
##		                                  tabPosition = QtGui.QTabWidget.East)
##		panel._uglyHack_injectSplitter(self.page_layout,
##		                               self.config_page['name']+'/sidePanel/splitter_center')
##		return tabWidget

	"""
	2.5:
		if self.projectname =='elias'\
		   and self.page_type=='Shot':
			SCRATCH.addScreenplayTab(self, TAB)
	"""


	def _buildSidePanel(self):
		self.__log.debug('')
		import qshot.gui.pages.entity_tabs as entity_tabs
		self.sidePanel = entity_tabs.SidebarRight(self.widget,
		                                          {'config_page':self.config_page,
		                                           'projectname': self.config_page['projectname'],
		                                           'page_type': self.config_page['page_type'],
		                                           'app_id': self.config_global['app_id'],
		                                           'config_global': self.config_global},
		                                          HACK_SHIT_daddy_Page = self,
		                                          MEGA = self.APP)
		self.sidePanel.setTabPosition(QtGui.QTabWidget.East)
		self.page_layout.mainSplitter_rightLayout.setContentsMargins(5,0,0,0) # ltrb

		import qshot.qt.widgets.stateful as stateful
		self.page_layout.mainSplitter_right_horSplitter = \
		    stateful.StatefulSplitter(self.page_layout,
		                              self.config_page['name']+'/splitter_center',
		                              initialSize = (None, 100),
		                              stretchFactor = [(0,1),(1,0)])

		rightSplitter = self.page_layout.mainSplitter_right_horSplitter
		rightSplitter.addWidget(self.sidePanel)
		self.page_layout.mainSplitter_rightLayout.addWidget(rightSplitter)
		return self.sidePanel


	@qshot.catch_errors # window load will die if initial page fails
	def build(self):
		tm = ttm()
		self.__log.info('Build %sPage' % self.page_type)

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
				self.page_layout.centerSplitter_topWidget.hide()

		if self.toolBar: # cocketi cock
			self.page_layout.insertToolbar(self.toolBar)

		# this too must be done after, which is silly and should be changed
		if self.page_type=='Asset' and self.projectname=='hakkebakke':
			tab = self._addShitTab()
		if self.hasMainTabs()\
		     and not self.config_page['is_subtab']:
			tab = self._build_details_tab()
		self._hide_stuff()

		self._afterBuild() # this must be last

		self.__log.info('Build %sPage done - %s sec' % (self.page_type, ttm()-tm))
		_loggers.timing('Build', 'Built page %s' % self.page_type, tm)


	def _hide_stuff(self):
		"""Hide sidebar, subtabs parent widgets when page doesnt have it"""
		if not self.sidebar:
			self.page_layout.sidebar_widget.hide()
		if not self.sub_tabs:
			self.page_layout.centerSplitter_bottomWidget.hide()


	def _build_subtabs(self):
		self.__log.debug('')
		if hasattr(self, 'HACKSHIT_EntityTab'):
			# this page already is IN a subtab
			return

		def on_subtabs_tearoff(parent_widget):
			parent_widget.hide()

		def on_subtabs_restore(parent_widget, parent_layout, widget):
			parent_layout.addWidget(widget)
			parent_widget.show()

		tm = ttm()
		pg = self.page_layout
		parent_layout = self.page_layout.centerSplitter_bottomLayout
		parent_widget = self.page_layout.centerSplitter_bottomWidget
		if self.config_page['has_subtabs']:# in ('Project', 'Asset', 'Shot'):

			SUBTAB_ARGS = {'projectname': self.projectname,
				           'app_id':      self._app_id,
				           'page_type':   self.page_type,
				           'config_page': self.config_page,
				           'config_global': self.config_global}

			module = self._import_module('entity_tabs')
			sub_tabs = module.EntityTabWidget(self.widget, SUBTAB_ARGS,
			                                  HACK_SHIT_daddy_Page = self.page,
			                                  MEGA = self.APP,
			                                  hideOnTearOff = parent_widget,
			                                  parentLayout = parent_layout,
			                                  positionInLayout = 0)
			parent_layout.addWidget(sub_tabs)
			#def bhsghgdgshdgshgd():
			#	self._onLazyWidgetBuilt(*x)
			sub_tabs.signal_subTabs_lazyWidgetBuilt.connect(
			    lambda *x: self._onLazyWidgetBuilt(*x))
##			sub_tabs.debugLabelHack = QtGui.QLabel('fuckshit')
##			parent_layout.addWidget(sub_tabs.debugLabelHack)

##			sub_tabs.signal_window_torn_off.connect(
##			    lambda: on_subtabs_tearoff(parent_widget))
##			sub_tabs.signal_restore_panel.connect(
##			    lambda: on_subtabs_restore(parent_widget, parent_layout, sub_tabs))
			if CONFIG.TAB_NAVIGATION:
				sub_tabs.currentChanged.connect(self._setCustomTabOrder)

			_loggers.timing('Build SubTabs', '_build_subtabs', tm)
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

		saved_text = sidebar.sidebarSettings().get('text_search')
		if saved_text:
			# todo 2015-06-02: completely wrong place for this to happen
			qth.setValue(sidebar.SEARCH_FIELD_UGLY_HACK, saved_text, True)
			sidebar.SEARCH_FIELD_UGLY_HACK.updateClearButton(saved_text)
		print 'BUILD SIDEBAR', round(ttm()-tm, 3)

		if CONFIG.IS_MAYA:
			sidebar.hide()

		# oh my GOD HOW HACKY. At least pass the search field to the sidebar

		if self.page_type=='Task':
			sidebar._STUPID_method__move_this()

		# sidebar.sidebar_filters_changed initiates reload of main grid
		if CONFIG.TEXT_SEARCH_DELAY:
			sidebar.SEARCH_FIELD_UGLY_HACK.textEditedDelayed.connect(
			    sidebar.sidebar_filters_changed)
			sidebar.SEARCH_FIELD_UGLY_HACK.textEditedUndelayed.connect(
			    sidebar.sidebar_filters_changed)

			if self.page_type=='Task':
				sidebar.SEARCH_FIELD_UGLY_HACK.textEditedDelayed.connect(
				    sidebar.FILTERS_CHANGED)
				sidebar.SEARCH_FIELD_UGLY_HACK.textEditedUndelayed.connect(
				    sidebar.FILTERS_CHANGED)
		else:
			def thatThingWasDone_diddleDiddle():
				# this is bound to be buggy
				filters = sidebar.getSidebarFilters('_build_sidebar')
				filters.pop('uid', None)
				if filters == {'custom_search_filter': False, 'text_search': u''}:
					self.clear()
					return
				else:
					sidebar._emit_filters_changed()
			sidebar.SEARCH_FIELD_UGLY_HACK.textEditDone.connect(
		                            lambda text: thatThingWasDone_diddleDiddle())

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
			tab_details = module.DetailsTab(self.widget, self.APP,
			                                self.project, self.page)
			self.mainTabs['entityForm'] = tab_details
			self.panels['entityMainForm'] = tab_details
			tab_details.TAB_NAME = 'entityForm'

			if hasattr(tab_details.gui, 'gridCombo'):
				import qshot
				if qshot.QGRID1:
					import qshot.qgrid.gridCombo
				qshot.qgrid.gridCombo.connectComboToGrid(self.GRID.CONTROLLER,
				                                         tab_details.gui.gridCombo)

			_loggers.timing('Build', 'details_tab', tm)

			import qshot.qt.delayedSignalProxy as proxy
			# 3i93jd QuickScrub
			self._delayedSubPanelLoad = \
			    proxy.SignalProxy(tab_details.signal_detailsPageLoaded,
			                      delay = 0.3,
			                      slot = lambda *x: self.DADDY.loadManager.delayedLoadPanels(*x))

			# @654587
			# stupid fix for bug where entity isn't selected on initial load if entity
			# is selected in main grid
##			slect = self.page.get_selected_entities(quiet=True)
##			if slect:
##				tab_details.set_entity(slect[0], force=True)

			selected = self.page.get_selected_entities(quiet=True)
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


	def _build_note_panel(self):
		'''Todo: Make this page and project dependent'''
		self.__log.debug('')
		tm = ttm()
		if self.page_type == 'Cut':# 2.37 CutPage
			# the cut page shows notes for shots
			config_page = self.config_page.copy()
			config_page['page_type'] = 'Shot'
		else:
			config_page = self.config_page

		import qshot.entities.note.note_sidepanel as note_sidepanel
		self.note_widget = note_sidepanel.NoteWidget(self.widget, config_page)
		loggers.time_build(tm, 'note widget')
		return self.note_widget


	def _addShitTab(self):
		self.__log.debug('')
		what = 'taskApproval'
		def _updateTaskPanelOnSelectionChanged(mainTabPage, selected):
			import qshot.entities.hakketasks.page.hakketasks_page as hakketasks_page; reload(hakketasks_page);print 'reload hakketasks_page'
			return hakketasks_page._updateTaskPanelOnSelectionChanged(mainTabPage, selected)

		def lazy_build(what, _JUNIOR_SOLAN_HACK=False):
			tm = ttm()
			import qshot.entities.hakketasks.page.hakketasks_page as page
			widget = page.Page(self.widget, config_page = None,
			                   config_global = self.config_global)
			widget.build()
			widget.TAB_NAME = what
			self.mainTabs[what] = None
			widget.loadManager.load()
			widget.widget.signal_after_view_selection_changed_DATA.connect(
			    lambda hakkePage, view, slected: _updateTaskPanelOnSelectionChanged(self.page, slected))
			return widget

		lazy = LazyWidget(self.widget, lambda: lazy_build(what))
		self.lazyWidgets[what] = lazy
		self.mainTabs[what] = None
		lazy.TAB_NAME = what

		if CONFIG.ASSET_SUBTASKS:
			self.page_layout.insertMainTab(lazy, 'Task Approval',
				                           qicons.qshot.sg_task.QIcon)
		return self.tab_details


	def _onSwitchMainTab(self, tabnum):
		if tabnum==0:
			if self.tab_details and self.tab_details.__dict__.get('DIRTY'):
				# How can we know it hasnt been built?
				self.tab_details.clear()
				if self.tab_details.DIRTY:
					self.page.reloadGrid('_onSwitchMainTab')
					self.tab_details.DIRTY = False
		else:
			lazyWidget = self.page_layout.centerTabWidget.currentWidget()
			lazyWidget.build()
		if self.sub_tabs:
			self.sub_tabs.clearTabs()


	def _set_toolbar(self):#, width=None, height=None):
		self.__log.debug('')
		toolbar_module = self._get_module(self.projectname, 'toolbar')
		if toolbar_module:
			toolbar = toolbar_module.ToolBar(self.widget,
			                                 page = self.page,
			                                 page_type = self.page_type,
			                                 project = {'code': self.projectname},
			                                 config_global = self.config_global,
			                                 config_page = self.config_page,
			                                 #is_subtab = self.is_subtab,
			                                 view_controller = self.CONTROLLER,
			                                 toolbarParentPage = self, # 2016-01-23 # e38378973
			                                 MEGA = self.APP
			                                 ) # todo: self.classes
		else:
			import qshot.gui.toolbar3 as tb3
			toolbar = tb3.ToolBar(self.widget,
			                      page = self.page,
			                      config_page = self.config_page,
			                      view_controller=self.CONTROLLER,
			                      MEGA = self.APP)# todo: self.classes

		# set the view buttons state (grid, thumbs, cards)
		if hasattr(toolbar, 'view_buttons'):
			toolbar.view_buttons.setViewState(self.CONTROLLER.viewManager.currentViewType,
			                                  blockSignals=True)

		# PARENT GRID HACK
		# if this has a parent grid, reroute requests for refresh to the parent
		def releoelel(*x):
			raise NotImplemented('sdksjkdjkskdjks')
		if self._parentPage:
			toolbar.signal_reload_grid.connect(releoelel)
			#toolbar.signal_reload_grid.connect(lambda: \
			#                                   self._parentPage.GRID.reload(caller='button', busyCursor=False))
		else:
			# temp reload hack - gota use reload command on EntityPage 2015-04-09
			if self.page_type == 'Cut':
				toolbar.signal_reload_grid.connect(releoelel)
				#toolbar.signal_reload_grid.connect(lambda: self.load())
			else:
				# sidebar: toolbar.signal_reload_grid.connect(lambda: self.gridLoader.reload(caller='button', busyCursor=False))
				toolbar.signal_reload_grid.connect(lambda: \
				                self.page.reloadGrid(caller='jklhlkjhklj',
				                                     #load_secret = '30i30ei30',
				                                     busyCursor=False))

		toolbar.signal_open_dir.connect(lambda *x: self.page.cmd_open_dir(*x))
		toolbar.signal_create.connect(  lambda *x: self.page.cmd_create(*x))
		toolbar.signal_command.connect( lambda *x: self.page._command_delegator(*x))
		toolbar.signal_command2.connect( lambda x: self.page._command_delegator2(x))
		if qshot.USERNAME=='jo':
			try:
				toolbar.setToolTip('<pre>page: %s\ngrid: %s\nview: %s</pre>'
				                   % (str(self).split(' ')[-1][:-1],
				                      str(self.GRID).split(' ')[-1][:-1],
				                      str(self.CONTROLLER.VIEW).split(' ')[-1][:-1]))
			except:
				pass

		return toolbar


	def _add_view(self):
		self.__log.debug('')
		module = self._get_module(self.projectname, 'grid', entity_grid)

		args = dict(DADDY          = self,
		            MEGA           = self.APP,
		            page_type      = self.config_page['page_type'],
		            project        = self.config_page['project'],
		            projectname    = self.config_page['projectname'],
		            name           = self.config_page['name'],
		            app_id_REFACTOR_2015 = self._app_id,

		            parent_widget  = self.widget,
		            modules        = self.config_page['classes2'],
		            gridConfig     = self.config_page['gridConfig']
		            )
		self.grid = self.GRID = module.Grid(**args)
		self.GRID.add_view()
		self.gridLoader = self.GRID.LOADER
		self.CONTROLLER = self.GRID.CONTROLLER
		self.CONTROLLER.signal_dataLoaded.connect(self.page.onControllerLoaded)


	def _afterBuild(self): # signal?
		self.__log.debug('')
		#self._after_build__apply_settings()
		#self._init_slots()
		if CONFIG.TAB_NAVIGATION:
			try:
				self._setCustomTabOrder()
			except:
				pass
	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __TOOLBARS():pass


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


	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------
	def __QUERY_GUI(): pass

	def hasMainTabs(self):
		return self.page_type=='Shot'\
			   and not self.config_page['is_subtab']\
		       and self.projectname in ('solan2','hakkebakke', 'odd',
		                                'hakkebakke_purgatory')

	def isMainTab(self):
		return not hasattr(self, 'PARENT_DETAILS_PAGE')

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
			curr = self.panels['main'].page_layout.centerTabWidget.currentIndex() # this need refactor, oh man
			if curr==0:
				return self
			else:
				return self.detailsTab()

	def detailsTabActive(self):
		if hasattr(self, 'PARENT_DETAILS_PAGE'):
			return self.PARENT_DETAILS_PAGE.DADDY.detailsTabActive()
		if self.hasMainTabs():
			#import qshot.gui.pages.entity_page as entity_page
			currentTab = self.currentMainTab(errors='strict')
			return 'Details' in currentTab.__class__.__name__ # cheap
		return False

	def detailsTab(self):
		if getattr(self, '_parentPage', None) is not None:
			return self
		if self.hasMainTabs():
			tab = self.tab_details
			if isinstance(tab, LazyWidget):
				return None
			return tab



	def notePanel(self):
		return self.note_widget

	def __controller():pass
	#---------------------------------------------------------------------------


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



	def __SETTINGS():pass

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
			self.__log.debug("    %s: '%s'" % (prefix , settings.value(prefix, '')))
		else:
			self.__log.debug("%sPage has no steps" % self.page_type)

	def _after_build__apply_settings(self):
		SPLASH.showMessage('Loading settings 1')
		settings = QtCore.QSettings(*self._app_id)
		settings.beginGroup(self.page_type)
		SPLASH.showMessage('Loading settings')

	# get stuff from Page object
	def selectedEntities(self, *args, **kwargs):
		return self.page.selectedEntities()

	def _onLazyWidgetBuilt(self, tabWidget, code, label, lazyWidget, widget):
		self.widget.signal_show_info_popup.emit('#i8349: Built %s' % label, 2000)
		# self.widget.signal_command.emit('subTabs_lazyWidgetBuilt', locals())
		# @8474874 goddamm laziness: Connect signals later
		args = locals().copy(); del(args['self'])
		self.APP.execute_command('subTabs_lazyWidgetBuilt', args)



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
		self.setContentsMargins(SPACE,SPACE,SPACE,SPACE)
		layout.setContentsMargins(SPACE,SPACE,SPACE,SPACE)

		self.tearoff_widget = TearoffWidget(self, iconMargin_y=5)
		lay = QtGui.QVBoxLayout(self.tearoff_widget)
		self.tearoff_widget.setContentsMargins(SPACE,SPACE,SPACE,SPACE)
		lay.setContentsMargins(SPACE,SPACE,SPACE,SPACE)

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
			for name in ('centerSplitter_bottomWidget', 'mainSplitter_rightWidget'):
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
