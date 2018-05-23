__all__ = [ 'LazyWidget' , 'EntityPage_Gui' ]

import sys, os, time
import warnings
from warnings import warn
ttm = time.time

import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)
_time_load = _loggers._time_load

from qshot.qt import QtCore, QtGui, BlockAppSignals
Qt, pyqtSignal = QtCore.Qt, QtCore.pyqtSignal

import qshot
from qshot import constants as c
import qshot.application
import qshot.configg.gui as GUI_CONFIG
import qshot.qt.qthelpers as qth
import qshot.qt.widgets.stateful
import qshot.qt.qtwidgets2 as qtw2
import qshot.icons2 as qicons
import qshot.gui.menus
import entity_grid
import page_layout


class Panels(object):
	"""
	Temporary solution for handling right side tabs.
	This system is completely different in Qshot 3."""
	def __init__(self, page):
		self.page = page
		self.config_page = page.config_page
		self.notes = None
		self.media = None
		self.activity = None
		self.rightPane = None

		config = page.config_page
		self.hasActivity = config_projects.show_activity_panel(page.page_type, config['project']['id'])
		self.hasNotes = config.get(C.HAS_NOTES)
		###self.hasDetails = config['has_details']

		self.hasMedia = (page.page_type=='Shot'
		                 and page.projectname in ("elias","hakkebakke","knerten4",
		                                          "knutsen","kutoppen","odd","solan3",
		                                          "olsenbanden_2016","pode","solan2")) # dbconfig

		self.hasRightPane = (not config['is_subtab']
		                     and not config['page_type'] in ('Project',)\
		                     and any([self.hasDetails, self.hasNotes, self.hasMedia,
		                              config.get('page_type')=='Candidate', config.get('page_type')=='Render',
		                              self.hasActivity]))


class LazyWidget(QtGui.QWidget):
	__log = _loggers.register_logger(_LOGNAME+'.LazyWidget')

	def __init__(self, parent, build_method):
		super(LazyWidget, self).__init__(parent)
		self.__log.debug('')
		self._built = False
		self._build_method = build_method
		self._JUNIOR_SOLAN_HACK = False

	def buildLazyWidget(self, load=False):
		SPACE = 0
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
	__log = _loggers.register_logger(_LOGNAME+'.EntityPage_Gui')

	def __init__(self, page, APPX, parentName2018):
		self.page = page
		self.parentName2018 = parentName2018
		self.objectName2018 = QtGui.setObjectName2018(self, parentName2018 + '/PageGui-t60')
		self.app2018 = qshot.core.connect_to_app2(self, APPX, self.objectName2018)

		isinstance(self.app2018, qshot.application.QshotApp)

		for k in ('page_type', 'widget', 'config_page', 'config_global',
		          'project', 'projectname', 'widget', '_parentPage'):
			setattr(self, k, getattr(page, k))

		for k in ('rightPane', 'sidebar_right_tabwidget', 'tab_details',
		          'toolBar','sub_tabs','sidebar','sidebar_right','details'):
			setattr(self, k, None)

		self.mainTabs = {'main': self}
		self.panels = {'main': self,
		               'movieView': None,
		               'noteWidget': None}
		self.lazyWidgets = {}

		import entity_page
		isinstance(page, entity_page.EntityPage) # WingIDE
		self.page = page

		# will be set to True when page contents are built, upon selecting the page
		self._built = False

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __build(self):pass

##	def clear(self):
##		return self.page.clear()

##	@property
##	def step(self):
##		return self.page.step




	def _build_pagelayout(self):
		"""Build a whole lot of subtabs and right sidebar stuff. This will all be
		cleaned up and moved to the relevant entity classes and so on"""
		self.__log.debug('')
		pageConfig = self.config_page
		pg = page_layout.PageLayout(self.widget, self.app2018,
		                            objectName2018 = self.objectName2018+'/pageLayout-7f2',
		                            projectname    = pageConfig['projectname'],
		                            page_type      = pageConfig['page_type'],
		                            sidebar_width  = pageConfig['sidebar_width'],
		                            hasMainTabs    = self.hasMainTabs(),
		                            has_text_search = pageConfig['has_text_search'],)
		self.page_layout = pg

##		for k, v in self.page_layout.__dict__.items():
##			if v and hasattr(v, '__dict__'):
##				print k.ljust(40,'.'),v
##				#if v and hasattr(v, '__dict__'):# isinstance(v, (basestring, bool)):
##				for kk, vv in v.__dict__.items():
##					if kk!='DICT':
##						print ' '*44, kk.ljust(40,'.'),vv

		if self.hasMainTabs() and self.isMainTab():
			with BlockAppSignals():
				self.page_layout.centerTabWidget.currentChanged.connect(
				    lambda *x: self._onSwitchMainTab(*x))

		if self.sidebar_right:
			pg._layout_left.insertWidget(2, self.sidebar_right)

		if pageConfig['is_subtab'] or pageConfig.get('hideSidePanelFuckYouVeryMuch'):
			pg.sidebarParent.hide()
			pg.mainSplitter_contentRight.hide()
			pg.mainContentLayout.setContentsMargins(5, 0, 0, 0)
			pg.centerSplitter_bottomContentWidget.hide()
		else:
			if pageConfig['has_sidebar']:
				self.sidebar = self._build_sidebar()
				if self.sidebar:
					pg.sidebarParent._sidebar_layout.addWidget(self.sidebar)

			if pageConfig['has_subtabs']:# and pageConfig.debug['build_subtabs']:
				self.sub_tabs = self._buildSubTabs()
			else:
				pg.centerSplitter_bottomContentWidget.hide()

			if any([pageConfig.get(x) for x in ('has_details', c.HAS_NOTES,
			                                    'has_movie', 'side_tabs',
			                                    'has_right_sidebar')]):
				# stupid hack on Qube and Computer pages to NOT show SideBar
				## not pageConfig.get('hideSidePanelFuckYouVeryMuch'):
				# build the right side panel that will contain notes, project details, etc
				self.rightPane = self._buildRightPane()
			else:
				self.page_layout.mainSplitter_contentRight.hide()

	def __buildSidePanel(self):
		# This method has moved further down. Keeping this for a short while for diffing
		self.__log.debug('')
		cls = self._get_module('entity_tabs').EntityTabWidget
		panel = cls(self.widget, self.app2018,
		            side = 'right',
		            SUBTAB_ARGS = {'config_page':self.config_page,
		                           'projectname': self.config_page['projectname'],
		                           'page_type': self.config_page['page_type'],
		                           'app_id': self.config_global['app_id'],
		                           'config_global': self.config_global},
		            HACK_SHIT_daddy_Page = self.page)
		panel.setTabPosition(QtGui.QTabWidget.East)

		FUCKBOING = 1
		if FUCKBOING:
			self.page_layout.insertSidePanel(panel)
		else:
			lay = self.page_layout
			lay.mainSplitter_contentRightLayout.setContentsMargins(5,0,0,0) # ltrb

			from qshot.qt.widgets.stateful import StatefulSplitter
			rightSplitter = StatefulSplitter(lay, lay.objectName()+'/splitter_center',
			                                 initialSize = (None, 100))


		if config['page_type']=='Render' and self.panels.hasRightPane:
			import qshot.entities.render.page.jobinfo_panel as panel
			panel = panel.JobInfoPanel(self.widget, self.APP)
			self.rightPane.renderInfoPanel = panel
			self.rightPane.tabWidget.addTab(panel, qicons.logos.qube_artistview.QIcon,
			                                'Job Info')

			lay.mainSplitter_right_horSplitter = rightSplitter

			rightSplitter.addWidget(panel)
			lay.mainSplitter_contentRightLayout.addWidget(rightSplitter)

		panel.signal_subTabs_lazyWidgetBuilt.connect(
	        lambda *x: self.page.subTabBuilt2018(*x))

		return panel


	#@qshot.catch_errors # window load will die if initial page fails
	def buildGui(self, subtabNameHack=''):
		tm = ttm()
		self.__log.info('Build %sPage' % self.page_type)

		self.mainLayout = qtw2.HBoxLayout(self.widget, self.objectName2018+'/mainLayout',
		                                  contentsMargins = (0, 0, 10, 0),
		                                  spacing = 0)

		self._build_pagelayout()
		self.page_layout_widget = self.page_layout
		self.mainLayout.addWidget(self.page_layout_widget)

		self._pageGui_buildGrid(subtabNameHack)
		self.page_layout.insertGrid(self.guiGrid)
		self.guiGrid.views.currentView.show()

		self._built = True
		self.__log.debug('parent views to layout')

		# We're inserting the toolbar into the grid's mainLayout, so do that last
		# FixMe: maybe we should do the toolbar WITH the grid?
		#        ...No, I think it needs stuff from page
		if not self.toolBar:
			if self.config_page['has_toolbar']:
				self.toolBar = self._set_toolbar()
			else:
				self.page_layout.centerSplitter_topContentWidget.hide()

		if self.toolBar:
			self.page_layout.insertToolbar(self.toolBar)

		# The Details tab must be built last - which is silly and should be changed
		if self.hasMainTabs() and not self.isFormTab():
			self._build_details_tab()
		self._hide_stuff()

		self._afterBuild() # this must be last

		self.__log.info('Build %sPage done - %s sec' % (self.page_type, ttm()-tm))
		_loggers.timing('Build', 'Built page %s' % self.page_type, tm)


	def _hide_stuff(self):
		"""Hide sidebar, subtabs parent widgets when page doesnt have it"""
		if not self.sidebar:
			self.page_layout.sidebarParent.hide()
		if not self.sub_tabs:
			self.page_layout.centerSplitter_bottomContentWidget.hide()


	def _buildRightPane(self):
		self.__log.debug('')
		cls = self._get_module('entity_tabs').EntityTabWidget
		panel = cls(self.widget, self.app2018,
		            side = 'right',
		            SUBTAB_ARGS = {'config_page':self.config_page,
		                           'projectname': self.config_page['projectname'],
		                           'page_type': self.config_page['page_type'],
		                           'app_id': self.config_global['app_id'],
		                           'config_global': self.config_global},
		            HACK_SHIT_daddy_Page = self.page)
		panel.setTabPosition(QtGui.QTabWidget.East)
		self.page_layout.insertSidePanel(panel)

		panel.signal_subTabs_lazyWidgetBuilt.connect(
	        lambda *x: self.page.subTabBuilt2018(*x))

		return panel


	def _buildSubTabs(self):
		self.__log.debug('')
		if hasattr(self, 'HACKSHIT_EntityTab'):
			# this page already is IN a subtab
			return

		##def on_subtabs_tearoff(parentWidget):
		##	parentWidget.hide()

		##def on_subtabs_restore(parentWidget, parentLayout, widget):
		##	parentLayout.addWidget(widget)
		##	parentWidget.show()

		tm = ttm()
		parentWidget = self.page_layout.centerSplitter_bottomContentWidget

		if self.config_page['has_subtabs']:# in ('Project', 'Asset', 'Shot'):
			SUBTAB_ARGS = {'projectname': self.projectname,
				           'page_type':   self.page_type,
				           'config_page': self.config_page,
				           'config_global': self.config_global}

			module = self._get_module('entity_tabs')
			subTabs = module.EntityTabWidget(self.widget, self.app2018, SUBTAB_ARGS,
			                                  HACK_SHIT_daddy_Page = self.page,
			                                  hideOnTearOff = parentWidget,
			                                  positionInLayout = 0)
			self.page_layout.insertSubTabs(subTabs)

			subTabs.signal_subTabs_lazyWidgetBuilt.connect(
			    lambda *x: self.page.subTabBuilt2018(*x))

			# 2017-07-18: Yet another way of doing stuff - allow passing signals
			# from the subtab up to the parent page. I'm sure this has been
			# implemented in various ways already, but I can't remember
			subTabs.signal_subtab_to_parent_2019.connect(
			    lambda *x: self.page.signal_from_subtab_2019(*x))

			# 2017-12-30: Oh, and then we have another signal for updating SideBar
			# panels (Note) when subtabs selection changes in Version and Gallery tabs
			subTabs.signal_subTabSelectionChanged.connect(
			    self.page._onSubTabSelectionChanged)

			_loggers.timing('Build SubTabs', '_buildSubTabs', tm)
			return subTabs


	def _build_sidebar(self):
		"""Todo: Make this page and project dependent"""
		self.__log.debug('')
		module = self._get_module('sidebar')
		if not module:
			qshot.RAISE_HELL('could not find module for %s sidebar' % self.page_type)
		tm = ttm()

		sidebar = module.SideBar(self.widget,
		                         config_page = self.config_page,
		                         objectName2018 = self.page.objectName()+'/SideBar',
		                         SEARCH_FIELD_UGLY_HACK = self.page_layout.sidebarParent.search_lineedit_UGLY,
		                         APPX=self.app2018)

		# HACK $$af213: The search lineEdit and button are built by
		# page_layout.SideBarWidget, but then they're connected to the sidebar by
		# entity_page._build_sidebar()
		#sidebar.SEARCH_FIELD_UGLY_HACK = self.page_layout.sidebarParent.search_lineedit_UGLY
		if qshot.EXECUTABLE == 'rv': # possible conflict w 2.3.8
			sidebar.mainLayout.insertWidget(0, self.page_layout.sidebarParent.search_frame)
		b = sidebar.SEARCH_BUTTON_UGLY_HACK = self.page_layout.sidebarParent.searchButton_UGLY

		b.menu.copyLink_all.connect(
		    lambda: self._command_delegator('copyLink_all', {'caller': self}))
		b.menu.copyLink_selected.connect(
		    lambda: self._command_delegator('copyLink_selected', {'caller': self}))
		b.menu.pasteLink.connect(
		    lambda: self._command_delegator('pasteLink', {'caller': self}))

		saved_text = sidebar.sideBarSavedPrefs.get('text_search')
		if saved_text:
			# todo 2015-06-02: completely wrong place for this to happen
			qth.setValue(sidebar.SEARCH_FIELD_UGLY_HACK, saved_text, True)
			sidebar.SEARCH_FIELD_UGLY_HACK.updateClearButton(saved_text)

		if qshot.debug.PRINTING['build_main_gui']:
			print('BUILD SIDEBAR: %s sec # 83jhd' % round(ttm()-tm, 3))
		return sidebar


	def _build_details_tab(self):
		self.__log.info('')

		def lazy_build(_JUNIOR_SOLAN_HACK=False):
			self.__log.debug('lazy build details tab')
			tm = ttm()
			module = self._get_module('details')
			tab_details = module.DetailsTab(self.widget, self.app2018,
			                                self.project, self.page)
			self.mainTabs['entityForm'] = tab_details
			self.panels['entityMainForm'] = tab_details
			tab_details.TAB_NAME = 'entityForm'

			if hasattr(tab_details.gui, 'gridCombo'):
				import qshot.qgrid2.gridCombo
				qshot.qgrid2.gridCombo.connectComboToGrid(self.guiGrid,
				                                         tab_details.gui.gridCombo)

			_loggers.timing('Build', 'details_tab', tm)

			from qshot.qt.delayedSignalProxy import SignalProxy
			# 3i93jd QuickScrub
			self._delayedSubPanelLoad = SignalProxy(tab_details,
			                                        tab_details.signal_detailsPageLoaded,
			                                        0.3, lambda *x: self.page.loadManager.delayedLoadPanels(*x))

			selected = self.page.get_selected_entities(quiet=True)
			if selected:
				tab_details.set_entity(selected[0], force=True)
			elif self.page.ENTITY_LIST2:
				tab_details.set_entity(self.page.ENTITY_LIST2[0])
			else:
				tab_details.clear()

			return tab_details

		self.tab_details = LazyWidget(self.widget, lazy_build)
		self.lazyWidgets['entityForm'] = self.tab_details
		self.mainTabs['entityForm'] = None
		self.page_layout.insertDetailsTab(self.tab_details,
		                                  self.page_type+' Details',
		                                  qicons.gui.form.QIcon)

		if 'maya' in sys.executable.lower():
			self.tab_details.hide()
		return self.tab_details

	def _onSwitchMainTab(self, tabnum):
		# Some kind'a thing for switching back and forth between grid and details tabs.
		# I think...
		# Doesn't appear to be in use at the moment
		if tabnum==0:
			if self.tab_details and self.tab_details.__dict__.get('DIRTY'):
				# How can we know it hasn't been built?
				self.tab_details.clear()
				if self.tab_details.DIRTY:
					self.page.reloadGridFromPage('_onSwitchMainTab')
					self.tab_details.DIRTY = False
		else:
			lazyWidget = self.page_layout.centerTabWidget.currentWidget()
			lazyWidget.buildLazyWidget()
		if self.sub_tabs:
			self.sub_tabs.clearTabs()


	def _set_toolbar(self):#, width=None, height=None):
		self.__log.debug('')
		toolbar_module = self._get_module('toolbar')
		if toolbar_module:
			toolbar = toolbar_module.ToolBar(self.widget, self.app2018, self.page,
			                                 page_type = self.page_type,
			                                 project = {'code': self.projectname},
			                                 config_global = self.config_global,
			                                 config_page = self.config_page,
			                                 #is_subtab = self.is_subtab,
			                                 view_controller = self.guiGrid,
			                                 toolbarParentPage = self, # 2016-01-23 # e38378973
			                                 ) # todo: self.classes
		else:
			import qshot.gui.toolbar3 as tb3
			toolbar = tb3.ToolBar(self.widget, self.app2018, self.page,
			                      config_page = self.config_page,
			                      view_controller=self.guiGrid)# todo: self.classes

		# set the view buttons state (grid, thumbs, cards)
		if hasattr(toolbar, 'view_buttons'):
			toolbar.view_buttons.setViewState(self.guiGrid.viewManager.currentViewType,
			                                  blockSignals=True)

		toolbar.signal_reload_grid.connect(lambda: \
	                    self.page.reloadGridFromPage(caller='jklhlkjhklj',
	                                                 busyCursor=True))

		toolbar.signal_open_dir.connect(lambda *x: self.page.cmd_open_dir(*x))
		toolbar.signal_create.connect(  lambda *x: self.page.cmd_create(*x))
		toolbar.signal_command.connect( lambda *x: self.page._command_delegator(*x))
		toolbar.signal_command2.connect( lambda x: self.page._command_delegator2(x))

		return toolbar


	def _pageGui_buildGrid(self, subtabNameHack=None):
		self.__log.debug('Build grids (%s)' % self.parentName2018)
		module = self._get_module('grid', entity_grid)

		args = dict(DADDY          = self,
		            APPX           = self.app2018,
		            page_type      = self.config_page['page_type'],
		            project        = self.config_page['project'],
		            projectname    = self.config_page['projectname'],
		            #name           = self.config_page['name'],
		            parent_widget  = self.widget,
		            modules        = self.config_page.classes,
		            gridConfig     = self.config_page['gridConfig'],
		            objectName2018 = self.parentName2018+'/grid-df7',
		            logName        =  (('%sPage' if self.config_page['is_subtab']
		                                else '%sSubTab') % self.config_page['page_type'])
		            )
		args['gridConfig']['subtabNameHack'] = subtabNameHack

		self.guiGrid = module.PageGrid(**args)
		self.gridLoader = self.guiGrid.LOADER
		self.__log.nag('Building grids done (%s)' % self.parentName2018)


	@property
	def GRID(self):
		warnings.warn('EntityPage_Gui.GRID is deprecated')
		return self.guiGrid

	@property
	def grid(self):
		warnings.warn('EntityPage_Gui.grid is deprecated')
		return self.guiGrid

	@property
	def CONTROLLER(self):
		warnings.warn('EntityPage_Gui.CONTROLLER is deprecated')
		return self.guiGrid

	def _afterBuild(self):
		#---------------------------------------------------------------------------
		# Cheap hack: reset margins and then set them the way we want. It's too much
		# hassle to dig through the code and find the exact places where the values
		# *should* be set
		pg = self.page_layout
		for name, widget in pg.__dict__.items():
			if hasattr(widget, 'setContentsMargins'):
				widget.setContentsMargins(0,0,0,0)

		pg.sidebarParent.sidebarWidgetMainLayout.setContentsMargins(0,0,0,0)
		#window.pages.stackedLayout.setContentsMargins(0,0,0,0)
		#window.setContentsMargins(0,0,0,0)

		# And then set the margins we want
		if self.isSubTab():
			self.page.widget.setContentsMargins(7,10,0,0)
		else:
			if qshot.config.debug2.PAGESET_TEST:
				self.page.widget.setContentsMargins(0,0,0,0)
			else:
				self.page.widget.setContentsMargins(7,0,0,0)
			pg.centerSplitter.setContentsMargins(9,1,6,0)
			pg.centerSplitter_topContentWidget.setContentsMargins(0,0,0,4)
			pg.centerSplitter_bottomContentWidget.setContentsMargins(0,4,0,0)
			pg.grid_mainLayout.setContentsMargins(0,4,0,0)
			pg.sidebarParent.setContentsMargins(0,2,0,0)

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------


	def disableToolbar(self, busycursor=True):
		"""
		Disable the toolbar. Run a QTimer that re-enables it after 5 seconds,
		just in case something goes south and the method that is supposed to
		re-enable it is never called"""
		self.__log.nag('')
		if busycursor:
			self.widget.setCursor(Qt.BusyCursor)

		QtCore.QTimer.singleShot(5000, self.enableToolbar)

	def enableToolbar(self):
		self.widget.setCursor(Qt.ArrowCursor)

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __PANELS(self): pass

	# moved in 2.7 - not sure about 3.0
	def _ensureNotepanelVisible(self):
		if (self.sidebar_right_tabwidget\
		   and 'qshot.entities.note' not in str(self.sidebar_right_tabwidget.currentWidget()))\
		   or (not self.note_widget \
			   or self.note_widget.width() < 50):
			# Ensure that panel is showing
			splitter = self.note_widget.parent().parent().parent().parent().parent()
			sizes = splitter.sizes()
			splitter.setSizes([sizes[0]-300, 300])
			self.sidebar_right_tabwidget.setCurrentWidget(self.note_widget)
			self.noteApp.set_context(self.selectedEntities()[0])
			#self.note_widget._on_hotkey_pressed(hotkey)
			#QtGui.QApplication.processEvents()

	def _paneContainers(self):#, sideBarX=False, detailsX=False, editPaneX=False, subTabsX=False):
		lay = self.page_layout
		return {'sideBarX': lay.sidebarParent,
		        'detailsX': None,
		        'editPaneX': lay.mainSplitter_contentRight,
		        'subTabsX': lay.centerSplitter_bottomContentWidget}

	def _paneContainer(self, sideBarX=False, detailsX=False, editPaneX=False, subTabsX=False):
		containers = self._paneContainers()
		if sideBarX:   return containers['sideBarX']
		if detailsX:   return containers['detailsX']
		if editPaneX: return containers['editPaneX']
		if subTabsX:   return containers['subTabsX']

	def hidePane(self, sideBarX=False, detailsX=False, editPaneX=False, subTabsX=False):
		args = locals().copy(); del(args['self'])
		#self._paneContainer(**args).hide()
		if sideBarX:
			self._paneContainer(sideBarX=True).hide()
		if detailsX:
			self._paneContainer(detailsX=True).hide()
		if editPaneX:
			self._paneContainer(editPaneX=True).hide()
		if subTabsX:
			self._paneContainer(subTabsX=True).hide()

	def showPane(self, sideBarX=False, detailsX=False, editPaneX=False, subTabsX=False):
		args = locals().copy(); del(args['self'])
		self._paneContainer(**args).show()

	def paneVisible(self, sideBarX=False, detailsX=False, editPaneX=False, subTabsX=False):
		args = locals().copy(); del(args['self'])
		if not self.hasPane(**args):
			return False
		return self._paneContainer(**args).isVisible()

	def hasPane(self, sideBarX=False, detailsX=False, editPaneX=False, subTabsX=False):
		if sideBarX:
			return self.sidebar is not None
		if detailsX:
			return self.tab_details is not None
		if editPaneX:
			return self.rightPane is not None
		if subTabsX:
			return self.sub_tabs is not None

	def togglePane(self, sideBarX=False, detailsX=False,
	               editPaneX=False, subTabsX=False):
		args = locals().copy(); del(args['self'])
		if self.hasPane(**args):
			if self.paneVisible(**args):
				self.hidePane(**args)
			else:
				self.showPane(**args)

	def toggleAllPanes(self, sideBarX=False):
		hide = False
		if sideBarX and self.hasPane(sideBarX=True) and self.paneVisible(sideBarX=True):
			hide = True
		elif self.hasPane(subTabsX=True) and self.paneVisible(subTabsX=True):
			hide = True
		elif self.hasPane(editPaneX=True) and self.paneVisible(editPaneX=True):
			hide = True

		for name, widget in self._paneContainers().items():
			if not widget:
				continue
			if hide and (sideBarX and name=='sideBarX'):
				widget.hide()
			elif hide:
				widget.hide()
			else:
				widget.show()

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------


	def __QUERY_GUI(self): pass

	def subTabParent(self):
		if not self.isSubTab():
			return
		return self.HACKSHIT_EntityTabWidget_Page

	def isSubTab(self):
		return self.page.config_page['is_subtab']

	def isMainTab(self):
		return not self.config_page['is_subtab']

	def isFormTab(self):
		# fuck, this is wrongs
		return self.config_page['is_subtab']

	def hasMainTabs(self):
		return GUI_CONFIG.hasMainTabs(self.config_page)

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



##	def notePanel(self):
##		return self.note_widget
##	#---------------------------------------------------------------------------
##
##	def __controller():pass
##
####	def views(self):
####		return self.guiGrid.views
####	def view(self):
####		return self.guiGrid.VIEW
####	def data(self):
####		data = self.guiGrid.DATA
####		isinstance(data, qshot.qgrid.data.DisplayData)
####		return data
####	def model(self):
####		return self.guiGrid.MODEL
####	def columns(self):
####		return self.guiGrid.COLUMNS
##	def view2(self):
##		return self.guiGrid.views.currentView


##	def __SETTINGS():pass
##
##	def __view_Qsettings(self, etype='', projectname=''):
##		self.__log.debug('')
##		etype = etype or self.page_type
##		projectname = projectname or getattr(self, 'projectname', '')
##		settings = QtCore.QSettings(*self._app_id)
##		settings.beginGroup('views')
##		settings.beginGroup('%s/%s' % (etype, projectname))
##		return settings
##
##	def __get_setting(self, what):
##		self.__log.debug('')
##		settings = QtCore.QSettings(*self._app_id)
##		settings.beginGroup(self.page_type)
##
##		if what=='seqname':
##			warnings.warn('storing seqname disabled')
##			return ''
##		elif what=='step':
##			default_steps = config_tasks.get_steps('Shot', self.projectname)
##			step = settings.value(self.projectname+'/step') # hmm
##			if not step:
##				step = default_steps[0]
##			return step
##		raise ValueError('Unknown QSettings key: %s' % what)
##
##	def __settings_save(self):
##		self.__log.debug('')
##		settings = QtCore.QSettings(*self._app_id)
##		settings.beginGroup(self.page_type)
##
##		if hasattr(self, 'step'):
##			prefix = self.projectname+'/step'
##			settings.setValue(prefix, self.page.step)
##			self.__log.debug("    %s: '%s'" % (prefix , settings.value(prefix, '')))
##		else:
##			self.__log.debug("%sPage has no steps" % self.page_type)
##
##	def _after_build__apply_settings(self):
##		SPLASH.showMessage('Loading settings 1')
##		settings = QtCore.QSettings(*self._app_id)
##		settings.beginGroup(self.page_type)
##		SPLASH.showMessage('Loading settings')

	# get stuff from Page object
	def selectedEntities(self, *args, **kwargs):
		return self.page.selectedEntities()

	def __crapshit(self): pass

	def objectName(self):
		return self.objectName2018

	def _get_module(self, what, default=None):
		"""
		Most imports of other modules are done through this method, to make it
		easy to override what modules should be used for different Page
		classes - eg change what EntityTabs or Sidebar class to use.

		Note that for project specific overrides, we use qshot.get_module() which
		will look in qshot/projects/projectname/gui for a corresponding script with
		the same name as the one we want to import."""
		# There are many ways to do this, but we want to delay importing modules
		# until it really is needed, in order to make initial loading faster

		# 2015-06-09
		# Maybe this should be a central config, or per pageType config or something.
		# Really ought to be much more automatic - at least for EntityTabs

		import qshot # wtf
		modules = self.config_page.classes
		if what=='entity_tabs':
			module = qshot.core.get_page_module(self.page_type, self.projectname,
			                                what, default, modules)
			if not module:
				import qshot.gui
				module = qshot.gui.getTabModule()
			return module

		if self.page_type=='Shot' and what=='details':
			import qshot.sm.gui.shotform
			return qshot.sm.gui.shotform

		if what in self.config_page.classes:
			return self.config_page.classes[what]
		elif what.capitalize() in self.config_page.classes:
			warnings.warn('Capitalized class name')
			return self.config_page.classes[what.capitalize()]

		return qshot.core.get_page_module(self.page_type, self.projectname, what, default)
