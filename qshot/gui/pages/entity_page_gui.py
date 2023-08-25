# pyright: reportGeneralTypeIssues=true

"""
The `entity_page_gui.py` and `page_layout.py` scripts build the whole page
layout, with sidebars and panels below and to the right. They are an
absolute horror, with stupid hacks piled on top of each other over a
period of 8 years or more. Rewrititing it woud be a nightmare, so we
probably never will. Sorry.
"""
from __future__ import print_function
from qshot.qsix import range2

import sys, time
from qshot import TYPE_CHECKING
ttm = time.time


if TYPE_CHECKING:
	import qshot.gui.main
	import qshot.qt
	import qshot.gui.main_config
	import qshot.gui.pages.page_config
	import qshot.gui.pages.tabs.tabwidget
	import qshot.gui.sidebar.sidebar
	import qshot.gui.toolbar3
	import qshot.gui.pages.entity_grid
	import qshot.gui.sidebar.sidebar
	import qshot.gui.pages.tabs.tabwidget
	import qshot.qt.widgets.stateful2
	import qshot.entities.shot.form, qshot.entities.project.form._deprecated.project_details
	import qshot.qt.widgets.stateful2
	import qshot.entities.shot.form.shotform
	import qshot.gui.pages.page_layout
	import qshot.gui.pages.page_layout
	import qshot.entities.shot.form.shotform


from qshot.qt import QtCore, QtGui, BlockAppSignals
Qt, pyqtSignal = QtCore.Qt, QtCore.pyqtSignal

import qshot
from qshot import constants as c
import qshot.application
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets2 as qtw2
import qshot.icons2 as qicons
import qshot.gui.menus
from qshot import loggers

from . import get_page_module
from . import entity_grid as entity_grid
from . import page_layout as page_layout
from . import entity_page as entity_page


class PanelManager(object):
	"""
	All the various tabs and panels in Qshot's gui have just been piled on top
	of each other over 10 years. Most of it works, but navigating the gui
	programmatically is a nightmare. Refactoring this pile of shitty spaghetti
	will take forever, so for now, we'll just provide this silly class that
	hopefullly makes locating everything easier.

	This class will return the same widgets all the time - regardless of
	whether it's called from subtabs, the main page tab or details tab (where
	applicable) and so on.

	Several methods very similar to these exist on EntityPage_Gui. Not all of
	them work, and they will all be deprecated
	"""
	# This class has private methods *and* public property methods. The
	# private methods have (mostly) unique names, which makes it easier to
	# locate usages of them throughout the Qshot code. Each private method has
	# a public property method with a friendly official name. These should
	# never be used internally in the Qshot code.

	def __init__(self, page):
		self.page = page
		self.gui = page.GUI

	def _allPageTabs(self):
		_ = qshot.sdict
		tabs = _()
		gui = self.gui
		for code, widget in gui.rightPane.tabs.items():
			tabs[code] = _(
				{'tab': widget, 'location': 'right', 'tabWidget': gui.rightPane}
			)
		for code, widget in gui.sub_tabs.tabs.items():
			tabs[code] = _(
				{'tab': widget, 'location': 'right', 'tabWidget': gui.sub_tabs}
			)
		if gui.hasMainTabs():
			tabWidget = gui.page_layout.centerTabWidget
			tabs['main'] = _({
					'tab': tabWidget.children()[0],
					'location': 'center',
					'tabWidget': tabWidget,
				}
			)
			tabs['details'] = _({
					'tab': tabWidget.children()[1],
					'location': 'center',
					'tabWidget': tabWidget,
				}
			)
		return tabs
	tabs = _allPageTabs

	def _mainWindow(self):
		qshot.RAISE_HELL('_manWindow')
		widget = self._mainPage().app18.window
		return widget
	mainWindow = property(_mainWindow) # qshot.gui.main.QshotWindow

	def _mainPage(self): # oh what the hell to call this - mainPage?
		if hasattr(self.page, 'PARENT_DETAILS_PAGE'):
			assert self.page.PARENT_DETAILS_PAGE.mainPage == self.gui._parentPage
			widget = self.gui._parentPage
		else:
			widget = self.page
		return widget # type: entity_page.EntityPage
	mainPage = property(_mainPage)

	def _centerTabWidget(self):
		"""
		Returns the center tabWidget (where applicable) that holds the
		ShotList and ShotDetails tabs. This will return the same widget whether
		called from the ``EntityPage_Gui`` for the main panel or from the page
		embedded in the DetailsPanel
		"""
		try:
			pageLayout  = self._mainPage().GUI.panels['main'].page_layout
			widget = getattr(pageLayout, 'centerTabWidget')
		except:
			widget = None
		return widget
	centerTabWidget = property(_centerTabWidget) # type: qshot.qt.widgets.stateful2.StatefulTabWidget

	def _mainGrid(self): # oh what the hell to call all this
		widget = self._mainPage().pageGrid # type: entity_grid.PageGrid
		return widget
	mainGrid = property(_mainGrid) # type: entity_grid.PageGrid

	def _detailsTab(self):
		qshot._debughelpers.DETAIL_PANEL = 'getDetailsTab'
		page = self._mainPage()
		widget = page.GUI.panels.get('entityMainForm')
		# Help Wing with syntax completion. Note that older movies use the old
		# ShitForm, so this will give wrong results in som cases maybe but so be it
		return widget
	detailsTab = property(_detailsTab) # type: qshot.entities.shot.form.shotform.DetailsPanel

	def _detailsPage(self):
		qshot._debughelpers.DETAIL_PANEL = 'getDetailsPage'
		tab = self._detailsTab()
		if tab:
			return tab.entity_page
	detailsPage = property(_detailsPage)

	def _detailsGrid(self):
		qshot._debughelpers.DETAIL_PANEL = 'getDetailsGrid'
		detailsPage = self._detailsPage()
		#widget = None
		if detailsPage:
			widget = detailsPage.pageGrid
			assert widget == self._detailsTab().formGrid
			return widget # type: entity_grid.PageGrid
	detailsGrid = property(_detailsGrid) # type: entity_grid.PageGrid

	def _detailsForm(self):
		tab = self._detailsTab()
		if tab:
			return tab.form
	detailsForm = property(_detailsForm)

	def _sideBar(self):
		widget = self._mainPage().sidebar
		return widget
	sideBar = property(_sideBar) # type: qshot.gui.sidebar.sidebar.SideBar

	def _sideBarWidget(self):
		widget = self._sideBar().sideBarWidget
		return widget
	sideBarWidget = property(_sideBarWidget) # type: qshot.gui.sidebar.sidebar.SideBarGui

	def _bottomPane(self):
		widget = self._mainPage().GUI.sub_tabs
		return widget
	bottomPane = property(_bottomPane) # type: qshot.gui.pages.tabs.tabwidget.EntityTabWidget

	def _rightPane(self):
		widget = self._mainPage().GUI.rightPane
		return widget
	rightPane = property(_rightPane) # type: qshot.gui.pages.tabs.tabwidget.EntityTabWidget

	def _currentPage(self):
		tabw = self._centerTabWidget()
		widget = None
		if tabw is None or tabw.currentIndex()==0:
			widget = self._mainPage()
		else:
			widget = self._detailsPage()
		return widget
	currentPage = property(_currentPage) # type: entity_page.EntityPage

	def goToMainTab(self):
		tabw = self._centerTabWidget()
		if tabw:
			tabw.setCurrentIndex(0)

	def goToDetailsTab(self):
		tabw = self._centerTabWidget()
		if tabw:
			tabw.setCurrentIndex(1)

	def hasDetails(self):
		return self._centerTabWidget() is not None

	def highlight(self, what, color):
		if isinstance(what, str):
			if what == 'mainGrid':
				self.goToMainTab()
			elif what.startswith('details'):
				self.goToDetailsTab()
		if isinstance(what, QtGui.QWidget):
			widget = what
		else:
			widget = getattr(self, what)
			if 'PageGrid' in str(widget):
				widget = widget.view3()
			elif what=='detailsForm':
				widget = getattr(widget.gui, 'mainFrame_left', None)
			elif what=='sideBar':
				widget = self.sideBarWidget
			elif not isinstance(widget, QtGui.QWidget):
				widget = widget.widget
		widget.setStyleSheet("background-color: %s" % color)
		widget.repaint()
		QtCore.QTimer.singleShot(1000, lambda: widget.setStyleSheet(''))

	def injectWidget(self, side, widget):
		"""Silly helper method that will put given widget on one of the sides of the page layout"""
		#if side=='left':
		if side=='demo':
			def butt(text):
				b = QtGui.QPushButton(text)
				b.setStyleSheet('background:lightblue; color:black')
				return b
			for x in ('top', 'bottom', 'left', 'right'):
				self.injectWidget(x, butt(x))
			#self.injectWidget('top', butt('top'))
			#self.gui.page_layout.mainPageLayout.addWidget(butt('right'))
			#self.gui.page_layout.mainContentLayout.insertWidget(0, butt('top'))
			#self.gui.page_layout.mainContentLayout.addWidget(QtGui.QPushButton('bottom'))
		elif side=='top':
			# Top/bottom adds widget above/below grid area, but not sidebar
			# We need a QVBoxLayout above mainPageLayout
			self.gui.page_layout.mainContentLayout.insertWidget(0, widget)
		elif side=='bottom':
			self.gui.page_layout.mainContentLayout.addWidget(widget)
		elif side=='left':
			self.gui.page_layout.mainPageLayout.insertWidget(0, widget)
		elif side=='right':
			self.gui.page_layout.mainPageLayout.addWidget(widget)

class HappyPanels(object):
	"""
	Previous PanelManager is quite a mess. Reimplementing it.
	This will ONLY hold methods for getting panels and panes.
	Any methods that manipulate these belong on EntityPage_Gui
	"""

	def __init__(self,
	             page, # type: entity_page.EntityPage
	             gui   # type: EntityPage_Gui
	             ):
		self.page = page
		self.gui = gui

	def _paneContainer(self, where='',
	                   sideBar=False,
	                   details=False,
	                   editPane=False,
	                   subTabs=False,
	                   **backwCompatibility):
		if where.lower() in ('west', 'left'):
			sideBar = True
		elif where.lower() in ('east', 'right'):
			editPane = True
		elif where.lower() in ('south', 'bottom'):
			subTabs = True
		elif where.lower()=='all':
			qshot.RAISE_HELL('_paneContainer all')

		lay = self.gui.page_layout
		if sideBar or backwCompatibility.get('sideBarX'):
			return self.gui.page_layout.sidebarParent # type: qshot.gui.pages.page_layout.SidebarParentWidget

		if details or backwCompatibility.get('detailsX'):
			return self.gui.panels.get('entityMainForm') # type: DetailsPanel

		if editPane or backwCompatibility.get('editPaneX'):
			return lay.mainSplitter_contentRight # type: qshot.gui.pages.page_layout._MainSplitterRight

		if subTabs or backwCompatibility.get('subTabsX'):
			return lay.centerSplitter_bottomContentWidget # type: qshot.gui.pages.page_layout._Widget

		return None # type: QtGui.QWidget

	def _paneContainers(self):
		return  {
		    'sideBar': self._paneContainer(sideBar=True),
		    'details': self._paneContainer(details=True),
		    'editPane': self._paneContainer(editPane=True),
		    'subTabs': self._paneContainer(subTabs=True),
		}



class LazyWidget(QtGui.QWidget):
	_log = loggers.getLogger(loggers.EXTRA_LOGGERS_NAMES['build']+'.LazyWidget')

	def __init__(self, parent, build_method):
		super(LazyWidget, self).__init__(parent)
		self._log.nag('')
		self._built = False
		self._build_method = build_method

	def buildLazyWidget(self, load=False):
		SPACE = 0
		if not self._built:
			self._log.debug('Build lazy widget')
			self.child_widget = self._build_method()
			self._log.debug('Finished build lazy widget')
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
	_log = loggers.getLogger(loggers.EXTRA_LOGGERS_NAMES['build']+'.EntityPage_Gui')

	def __init__(self,
	             page,          # type: entity_page.EntityPage
	             APPX,          # type: qshot.application.QshotApp
	             parentName2018 # type: str
	             ):
		self._log.debug('Init EntityPage_Gui')

		if TYPE_CHECKING:
			self.projectname = ''
			self.config_global = None # type: qshot.gui.main_config.GuiConfig | None
			self.config_page = None   # type: qshot.gui.pages.page_config.PageConfig | None
			self.widget = None        # type: QtGui.QWidget | None
			self.sidebar_right = None
			self.page_type = ''
			self.PARENT_DETAILS_PAGE = None # type: entity_page.EntityPage | None
			self.project = None
			#self.details = None # type: qshot.entities.shot.form.DetailsPanel | qshot.entities.project.form._deprecated.project_details.DetailsPanel

		self.page = page
		self.parentName2018 = parentName2018
		self.objectName2018 = qshot.qt.setStrictObjectName(self, parentName2018 + '/PageGui-t60')
		self.app2018 = qshot.core.connect_to_app2(self, APPX, self.objectName2018)

		for k in ('page_type', 'widget', 'config_page', 'config_global',
		          'project', 'projectname', 'widget', '_parentPage'):
			setattr(self, k, getattr(page, k))

		for k in ('rightPane', 'sidebar_right_tabwidget', 'tab_details',
		          'toolBar','sub_tabs','sidebar','sidebar_right','details'):
			setattr(self, k, None)

		self.mainTabs = {'main': self}

		self.happyPanels = HappyPanels(page, self)

		self.panels = {
		    'main': self,
		    'movieView': None,
		    'noteWidget': None
		}
		self.lazyWidgets = {}
		self.page = page

		# will be set to True when page contents are built, upon selecting the page
		self._built = False

	#--------------------------------------------------------------------------

	def _buildPageLayout(self):
		"""Build a whole lot of subtabs and right sidebar stuff. This will all be
		cleaned up and moved to the relevant entity classes and so on"""
		# The above is a lie
		self._log.debug('/START _buildPageLayout (%s)' % (self.parentName2018))
		pageConfig = self.config_page
		pg = page_layout.PageLayout(self.widget, self.app2018,
		                            objectName2018 = self.objectName2018+'/pageLayout-7f2',
		                            projectname    = pageConfig['projectname'],
		                            page_type      = pageConfig['page_type'],
		                            sidebar_width  = pageConfig['sidebar_width'],
		                            hasMainTabs    = self.hasMainTabs(),
		                            has_text_search = pageConfig['has_text_search'],
		                            mainTabs2023   = pageConfig.get('mainTabs2023'))
		self.page_layout = pg

		if self.hasMainTabs() and not self.isSubTab():
			qshot._debughelpers.DETAIL_PANEL = 'connect currentChanged > _onSwitchMainTab'
			#qshot.RAISE_HELL('This used to be broken, but seems its working again. Look ouit for side effects')
			with BlockAppSignals():
				self.page_layout.centerTabWidget.currentChanged.connect(
				    lambda *x: self._onSwitchMainTab(*x))

		if self.sidebar_right:
			pg._layout_left.insertWidget(2, self.sidebar_right)

		if pageConfig.is_subtab:
			pg.sidebarParent.hide()
			pg.mainSplitter_contentRight.hide()
			pg.mainContentLayout.setContentsMargins(5, 0, 0, 0)
			pg.centerSplitter_bottomContentWidget.hide()
		else:
			if pageConfig.has_sidebar:
				self.sidebar = self._buildSideBar()
				if self.sidebar:
					pg.sidebarParent._sidebar_layout.addWidget(self.sidebar.sideBarWidget)

			if pageConfig.has_subtabs:
				self.sub_tabs = self._buildSubTabs()
			else:
				pg.centerSplitter_bottomContentWidget.hide()

			if pageConfig.has_right_sidebar:
				# build the right side panel that will contain notes, project details, etc
				self.rightPane = self._buildRightPane()
			else:
				self.page_layout.mainSplitter_contentRight.hide()
		self._log.debug('/END _buildPageLayout (%s)' % (self.parentName2018))


	@qshot.catch_errors # window load will die if initial page fails
	def buildGui(self, subtabNameHack=''):
		tm = ttm()
		self._log.info('/START buildGui (%s)' % (self.parentName2018))

		self.mainLayout = qtw2.HBoxLayout(self.widget,
		                                  objectName = self.objectName2018+'/mainLayout',
		                                  contentsMargins = (0, 0, 10, 0),
		                                  spacing = 0)

		self._buildPageLayout()
		self.page_layout_widget = self.page_layout
		self.mainLayout.addWidget(self.page_layout_widget)

		self._pageGui_buildGrid(subtabNameHack)
		self.page_layout.insertGrid(self.guiGrid)
		self.guiGrid.viewManager.currentView.show()

		self._built = True

		# We're inserting the toolbar into the grid's mainLayout, so do that last
		# FixMe: maybe we should do the toolbar WITH the grid?
		#        ...No, I think it needs stuff from page
		if not self.toolBar and self.config_page.has_toolbar:
			self.toolBar = self._buildToolBar()

		if self.toolBar:
			self.page_layout.insertToolbar(self.toolBar)

		# The Details tab must be built last - which is silly and should be changed
		if self.hasMainTabs() and not self.isFormTab():
			self._buildDetailsTab()
		self._hideStuff()

		self._afterBuild() # this must be last

		self._log.notice('END Build %sPage done - %s sec' % (self.page_type, ttm()-tm))
		loggers.timing('Build', 'Built page %s' % self.page_type, tm)

		self._log.notice('Built %sPage in %s sec' % (self.page_type, ttm()-tm))
		self._log.debug('/END Build %sPage' % self.page_type)

	def _hideStuff(self):
		"""Hide sidebar, subtabs parent widgets when page doesnt have it"""
		if not self.sidebar:
			self.page_layout.sidebarParent.hide()
		if not self.sub_tabs:
			self.page_layout.centerSplitter_bottomContentWidget.hide()

	def _buildRightPane(self):
		self._log.debug('/START _buildRightPane (%s)' % (self.parentName2018))
		cls = self._get_module(c.PAGE_SUBTABS).EntityTabWidget
		panel = cls(self.widget, self.app2018,
		            side = 'right',
		            SUBTAB_ARGS = {'config_page':self.config_page,
		                           'projectname': self.config_page['projectname'],
		                           'page_type': self.config_page['page_type'],
		                           'app_id': self.config_global['app_id'],
		                           'config_global': self.config_global},
		            parentSplitter = self.page_layout.mainSplitter,
		            HACK_SHIT_daddy_Page = self.page) # type: qshot.gui.pages.tabs.tabwidget.EntityTabWidget
		panel.setTabPosition(QtGui.QTabWidget.East)
		self.page_layout.insertSidePanel(panel)

		panel.signal_subTabs_lazyWidgetBuilt.connect(
	        lambda *x: self.page.subTabBuilt2018(*x))
		self._log.debug('/END _buildRightPane (%s)' % (self.parentName2018))
		return panel

	def _buildSubTabs(self):
		if hasattr(self, 'HACKSHIT_EntityTab'):
			# this page already is IN a subtab
			self._log.nag('Dont build subtabs - this is already a subtab')
			return

		parentWidget =self.page_layout.centerSplitter_bottomContentWidget

		if self.config_page['has_subtabs']:
			tm = ttm()
			self._log.debug('/START _buildSubTabs (%s)' % (self.parentName2018))
			SUBTAB_ARGS = {'projectname': self.projectname,
				           'page_type':   self.page_type,
				           'config_page': self.config_page,
				           'config_global': self.config_global}
			module = self._get_module(c.PAGE_SUBTABS)
			cls = module.EntityTabWidget
			subTabs = cls(self.widget,
			              self.app2018, SUBTAB_ARGS,
			              HACK_SHIT_daddy_Page = self.page,
			              hideOnTearOff = parentWidget,
			              parentSplitter = self.page_layout.centerSplitter,
			              positionInLayout = 0
			            ) # type: qshot.gui.pages.tabs.tabwidget.EntityTabWidget
			self.page_layout.insertSubTabs(subTabs)

			subTabs.signal_subTabs_lazyWidgetBuilt.connect(
			    lambda *x: self.page.subTabBuilt2018(*x))

			# 2017-07-18: Yet another way of doing stuff - allow passing signals
			# from the subtab up to the parent page. I'm sure this has been
			# implemented in various ways already, but I can't remember
			subTabs.signal_subtab_to_parent_2019.connect(
			    lambda *x: self.page._signal_from_subtab_2019(*x))

			# 2017-12-30: Oh, and then we have another signal for updating SideBar
			# panels (Note) when subtabs selection changes in Version and Gallery tabs
			subTabs.signal_subTabSelectionChanged.connect(
			    self.page._onSubTabSelectionChanged)

			loggers.timing('Build SubTabs', '_buildSubTabs', tm)
			self._log.debug('/END _buildSubTabs')
			return subTabs

	def _buildSideBar(self):
		"""Todo: Make this page and project dependent"""
		self._log.debug('/START _buildSideBar (%s)' % (self.parentName2018))
		module = self._get_module('sidebar')
		if not module:
			qshot.RAISE_HELL('could not find module for %s sidebar' % self.page_type)
		tm = ttm()
		cls = module.SideBar
		sidebar = cls(
		    self.widget,
		    config_page = self.config_page,
		    objectName2018 = self.page.objectName()+'/SideBar',
		    SEARCH_FIELD_UGLY_HACK = self.page_layout.sidebarParent.search_lineedit_UGLY,
		    secretArgument = 92232372309,
		    APPX=self.app2018
		) # type: qshot.gui.sidebar.sidebar.SideBar

		saved_text = sidebar.sideBarPrefs.get('text_search')
		if saved_text:
			# todo 2015-06-02: completely wrong place for this to happen
			qth.setValue(sidebar.SEARCH_FIELD_UGLY_HACK, saved_text, True)
			sidebar.SEARCH_FIELD_UGLY_HACK.updateClearButton(saved_text)

		self._log.info('Built sidebar in %s sec # 83jhd' % round(ttm()-tm, 3))
		self._log.debug('/END _buildSubTabs (%s)' % (self.parentName2018))
		return sidebar

	def _buildDetailsTab(self):
		self._log.debug('_buildDetailsTab (%s)' % (self.parentName2018))

		def lazy_build():
			self._log.info('/START _buildDetailsTab > lazy_build (%s)' % (self.parentName2018))
			tm = ttm()
			import qshot # stupid python
			conf = self.config_page
			if conf.get('mainTabs2023'):
				qshot._debughelpers.DETAIL_PANEL = 'BUILD DETAILS TAB'
				DetailsPanel = conf.mainTabs2023[1]['class']
			else:
				# Big time hacking while we implement Project Details
				if self.page.page_type=='Shot':
					from qshot.entities.shot.form import DetailsPanel # Kardemomme (2020) only for now - soon more
				elif self.page.page_type=='Project' and qshot.DEBUGMODE:
					from qshot.entities.project.form._deprecated.project_details import DetailsPanel # oh lord
				else:
					raise Exception('no details here')

			tab_details = DetailsPanel(self.widget, self.app2018,
			                           self.project, self.page)
			if self.page_type=='Project':
				tab_details.form.widget._DISABLE_SAVE_HACK_BOING = True
			self.mainTabs['entityForm'] = tab_details
			self.panels['entityMainForm'] = tab_details
			tab_details.TAB_NAME = 'entityForm'

			if hasattr(tab_details.gui, 'gridCombo'):
				import qshot.qgrid.gridCombo
				qshot.qgrid.gridCombo.connectComboToGrid(self.guiGrid,
				                                         tab_details.gui.gridCombo)

			loggers.timing('Build', 'details_tab', tm)

			from qshot.qt.delayedSignalProxy import SignalProxy
			# 3i93jd QuickScrub
			self._delayedSubPanelLoad = SignalProxy(
				parent = tab_details,
				signal = tab_details.signal_detailsPageLoaded,
				delay = 0.3,
				slot = lambda slected: self.page.loadManager.delayedLoadPanels(slected)
			) # type: SignalProxy

			selected = self.page._pageSelectedEntities()
			if selected:
				tab_details._loadShotPanel(selected[0], force=True)
			elif self.page.ENTITY_LIST2:
				tab_details._loadShotPanel(self.page.ENTITY_LIST2[0])
			else:
				tab_details._clearShotPanel()

			self._log.debug('/END _buildDetailsTab > lazy_build (%s)' % (self.parentName2018))

			self.panels
			return tab_details
		# ------------------------------------------------------------------------------
		qshot._debughelpers.DETAIL_PANEL = 'Add details tab'
		if self.config_page.get('mainTabs2023'):
			tabLabel = self.config_page['mainTabs2023'][1]['label']
		else:
			tabLabel =  self.page_type+' Details'

		self.tab_details = LazyWidget(self.widget, lazy_build)
		self.lazyWidgets['entityForm'] = self.tab_details
		self.mainTabs['entityForm'] = None

		# Add the Details tab to self.page_layout.centerTabWidget
		self.page_layout.insertDetailsTab(widget = self.tab_details,
		                                  label = tabLabel,
		                                  icon = qicons.gui.form.QIcon)

		if 'maya' in sys.executable.lower():
			self.tab_details.hide()
		return self.tab_details

	def _onSwitchMainTab(self, tabnum):
		# Some kind'a thing for switching back and forth between grid and details tabs.
		# I think... - Similar to a lot of stuff that exists on main Page class
		# Called when self.page_layout.centerTabWidget.currentChanged is emitted
		if tabnum==0:
			if self.tab_details and self.tab_details.__dict__.get('DIRTY'):
				# How can we know it hasn't been built?
				self.tab_details._clearShotPanel()
				if self.tab_details.DIRTY:
					self.page.reloadGridFromPage('_onSwitchMainTab')
					self.tab_details.DIRTY = False
		else:
			lazyWidget = self.page_layout.centerTabWidget.currentWidget()
			lazyWidget.buildLazyWidget()
			try:
				# @2022_shotdetails_assetsave_fail
				# Attempt to set same selection on ShotForms' grid/form as main
				# grid. This is kind'a buggy, as setting selection doesn't work
				# when the ShotForm grid is grouped. Also ran into a bunch of
				# problems with inifite recursion on selection signals, so be
				# careful with this!
				detailsTab = self.page.PANELS._detailsTab()
				detailsTab.entity_page.pageGrid._qg_clearSelection()
				mainPageSelection = self.selectedEntities()
				detailsTab._shotFormSelectRows(mainPageSelection)
			except:
				pass

		# Selection may be out of sync, so clear subtabs to be on the safe side
		if self.sub_tabs:
			self.sub_tabs.clearTabs()

	def _buildToolBar(self):#, width=None, height=None):
		self._log.debug('/START _buildToolBar (%s)' % (self.parentName2018))
		toolbar_module = self._get_module('toolbar')
		if toolbar_module:
			toolbar = toolbar_module.ToolBar(
				parent = self.widget,
				APPX = self.app2018,
				page = self.page,
				page_type = self.page_type,
				project = {'code': self.projectname},
				config_global = self.config_global,
				config_page = self.config_page,
				#is_subtab = self.is_subtab,
				view_controller = self.guiGrid,
				toolbarParentPage = self, # 2016-01-23 # e38378973
			) # type: qshot.gui.toolbar3.ToolBar # todo: self.classes
		else:
			import qshot.gui.toolbar3 as tb3
			toolbar = tb3.ToolBar(
				parent = self.widget,
				APPX = self.app2018,
				page = self.page,
				config_page = self.config_page,
				view_controller=self.guiGrid
			) # type: qshot.gui.toolbar3.ToolBar # todo: self.classes

		# set the view buttons state (grid, thumbs, cards)
		if hasattr(toolbar, 'view_buttons'):
			toolbar.view_buttons.setViewState(self.guiGrid.viewManager.currentViewType,
			                                  blockSignals=True)

		if hasattr(toolbar, 'signal_reload_grid'):
			toolbar.signal_reload_grid.connect(
			    lambda: self.page.reloadGridFromPage(
			        caller='jklhlkjhklj',
			        emit_selection_changed=True,
			        busyCursor=True))

			# Replacing signal_reload_grid with reloadFromToolbarSignal. the latter can pass args as well
			toolbar.reloadFromToolbarSignal.connect(
			    lambda args: self.page.reloadGridFromPage(
			        caller='3o32ndid',
			        emit_selection_changed=True,
			        busyCursor=True,
			        **args
			    ))
			x = None # pooh
			toolbar.signal_open_dir.connect(lambda *x: self.page.cmd_open_dir(*x))
			toolbar.signal_create.connect(  lambda *x: self.page.cmd_create(*x))
			toolbar.signal_command.connect( lambda *x: self.page._command_delegator(*x))
			toolbar.signal_command2.connect( lambda x: self.page._command_delegator2(x))
			toolbar.runCommandSignal.connect(lambda *x: self.page.runCommand(*x))
			toolbar.signal_showDialog.connect(lambda x: self.widget.signal_showDialog.emit(x))

		self._log.debug('/END _buildToolBar (%s)' % (self.parentName2018))

		if self.config_page.has_toolbar is False:
			toolbar.hide() #qclock
		return toolbar

	def _pageGui_buildGrid(self, subtabNameHack=None):
		self._log.debug('/START _pageGui_buildGrid (%s)' % self.parentName2018)
		module = self._get_module(c.PAGE_GRID, entity_grid)

		args = {
		    'DADDY':           self,
		    'APPX':            self.app2018,
		    'page_type':       self.config_page.page_type,
		    'project':         self.config_page.project,
		    'projectname':     self.config_page.projectname,
		    'parent_widget':   self.widget,
		    'gridConfig':      self.config_page.gridConfig,
		    'objectName2018':  self.parentName2018 + '/grd',
		    'logName':          (('%sPage' if self.config_page.is_subtab
		                        else '%sSubTab') % self.config_page.page_type),
		    'classes_or_modules': self.config_page.classes
		}
		args['gridConfig']['subtabNameHack'] = subtabNameHack

		cls = module if callable(module) else module.PageGrid
		self.guiGrid = cls(**args) # type: qshot.gui.pages.entity_grid.PageGrid
		self.gridLoader = self.guiGrid.LOADER
		self._log.debug('/END _pageGui_buildGrid (%s)' % (self.parentName2018))

	def _afterBuild(self):
		#---------------------------------------------------------------------------
		# Cheap hack: reset margins and then set them the way we want. It's too much
		# hassle to dig through the code and find the exact places where the values
		# *should* be set
		self._log.debug('_afterBuild')
		pg = self.page_layout
		for name, widget in pg.__dict__.items():
			if hasattr(widget, 'setContentsMargins'):
				widget.setContentsMargins(0,0,0,0)

		pg.sidebarParent.sidebarWidgetMainLayout.setContentsMargins(0,0,0,0)

		# And then set the margins we want
		if self.isSubTab():
			self.page.widget.setContentsMargins(7,10,0,0)
		else:
			# margin between PageSet tabs and page
			self.page.widget.setContentsMargins(0,10,0,0)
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
		self._log.nag('')
		if busycursor:
			self.widget.setCursor(Qt.BusyCursor)

		QtCore.QTimer.singleShot(5000, self.enableToolbar)

	def enableToolbar(self):
		self.widget.setCursor(Qt.ArrowCursor)

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __PANELS(self): pass

	def _ensureNotepanelVisible(self):
		rightPane = self.rightPane
		notePanel = rightPane.tabs.get('NotePanelXYZ')
		if rightPane.width() < 100:
			splitter = self.page_layout.mainSplitter
			sizes = splitter.sizes()
			splitter.setSizes([sizes[0]-300, 300])

		# This doesn't work properly - wau too much hassle with SplitTabWidget]
		if notePanel is None:
			# this sucks - what if panel's been moved?
			rightPane.setCurrentIndex(0)
		else:
			rightPane.setCurrentWidget(notePanel)

	def hidePane(self, sideBar=False, editPane=False, subTabs=False):
		args = locals().copy(); del(args['self'])
		if sideBar:
			self.happyPanels._paneContainer(sideBar=True).hide()
		if editPane:
			self.happyPanels._paneContainer(editPane=True).hide()
		if subTabs:
			self.happyPanels._paneContainer(subTabs=True).hide()

	def showPane(self, sideBar=False, details=False, editPane=False, subTabs=False):
		"""Set pane visibility, without expanding"""
		args = locals().copy(); del(args['self'], args['details'])
		if details:
			tabw = self._centerTabWidget()
			tabw.setCurrentIndex(1)
		else:
			self.happyPanels._paneContainer(**args).show()

	def paneVisible(self, sideBar=False, details=False,
	                editPane=False, subTabs=False):
		if not any([sideBar, details, editPane, subTabs]):
			raise qshot.ArgumentError('Too much falseness')

		args = locals().copy(); del(args['self'])
		if not self.hasPane(**args):
			return False
		pane = self.happyPanels._paneContainer(**args)
		return pane.isVisible()

	def hasPane(self, sideBar=False, details=False, editPane=False, subTabs=False):
		if sideBar:
			return self.sidebar is not None
		if details:
			return self.tab_details is not None
		if editPane:
			return self.rightPane is not None
		if subTabs:
			return self.sub_tabs is not None

	def togglePane(self, sideBar=False, editPane=False, subTabs=False):
		"""Toggle pane visibility, without expanding"""
		if not any([sideBar, editPane, subTabs]):
			raise qshot.ArgumentError('Too much falseness')
		args = locals().copy(); del(args['self'])
		if self.hasPane(**args):
			if self.paneVisible(**args):
				self.hidePane(**args)
			else:
				self.showPane(**args)

	def toggleAllPanes(self, sideBar=False):
		"""Toggle visibility of all panes, without expanding"""
		hide = False
		if sideBar and self.hasPane(sideBar=True) and self.paneVisible(sideBar=True):
			hide = True
		elif self.hasPane(subTabs=True) and self.paneVisible(subTabs=True):
			hide = True
		elif self.hasPane(editPane=True) and self.paneVisible(editPane=True):
			hide = True

		for name, widget in self.happyPanels._paneContainers().items():
			if name=='details' or not widget:
				continue
			if hide and (sideBar and name=='sideBar'):
				widget.hide()
			elif hide:
				widget.hide()
			else:
				widget.show()

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __QUERY_GUI(self): pass

	def isSubTab(self): # this is confused abuot Deatils tab and real subtabs - HACKSHIT_EntityTabWidget_Page
		return self.page.config_page['is_subtab']

	def isFormTab(self):
		# this is wrongs
		return self.config_page['is_subtab']

	def hasMainTabs(self):
		qshot._debughelpers.DETAIL_PANEL = 'hasMainTabs'
		conf = self.config_page
		if conf.get('mainTabs2023'):
			if not self.config_page['is_subtab']:
				return True
		pageTypes = ['Shot', ]
		if qshot.DEBUGMODE:
			pageTypes.append('Project')
		return self.page_type in pageTypes and not self.config_page['is_subtab']

	def currentMainTab(self, errors='ignore'):
		# This is so ugly it gives me nose bleeds. But everything having
		# to do with the ShotDetails panel is butt ugly.
		if hasattr(self, 'PARENT_DETAILS_PAGE'):
			return self.PARENT_DETAILS_PAGE.DADDY.currentMainTab()
		if not self.hasMainTabs():
			if errors=='ignore':
				return self
			else:
				print('This page has no mainTabs')
			if errors=='strict':
				raise qshot.exc.UserError('This page has no mainTabs')
		else:
			curr = self.panels['main'].page_layout.centerTabWidget.currentIndex() # this need refactor, oh man
			if curr==0:
				return self
			else:
				return self._detailsTab()

	def detailsTabActive(self):
		if hasattr(self, 'PARENT_DETAILS_PAGE'):
			return self.PARENT_DETAILS_PAGE.DADDY.detailsTabActive()
		if self.hasMainTabs():
			currentTab = self.currentMainTab(errors='strict')
			return 'Details' in currentTab.__class__.__name__ # cheap
		return False

	def _detailsTab(self):
		if getattr(self, '_parentPage', None) is not None:
			return self
		if self.hasMainTabs():
			tab = self.tab_details
			if isinstance(tab, LazyWidget):
				return None
			return tab

	# get stuff from Page object
	def selectedEntities(self, *args, **kwargs):
		return self.page._pageSelectedEntities()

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

		# 2022-01-31
		# Putting modules in self.config_page.classes is conusing. Should have
		# a method that returns the class rather than the module

		if what==c.PAGE_SUBTABS:
			# The main EntityTabWidget module may be overridden for some page types,
			# for example projectfile_entity_tabs
			module = get_page_module(self.page_type, self.projectname, what, default)
			if module is None:
				from . import tabs as module
			return module # type: types.ModuleType

		if what in self.config_page.classes:
			return self.config_page.classes[what] # type: types.ModuleType

		elif what.capitalize() in self.config_page.classes:
			self._log.warn('Capitalized class name')
			return self.config_page.classes[what.capitalize()] # type: types.ModuleType

		return get_page_module(self.page_type, self.projectname, what, default) # type: types.ModuleType

	def _debug_info(self, detailed=True):
		return self.page._debug_info(detailed)


class PageDebugMenu(QtGui.QMenu):
	"""Bunch of commands for testing the functionality on ``EntityPage_Gui``"""
	def __init__(self, parent, window):
		super(PageDebugMenu, self).__init__(parent)
		self.setTearOffEnabled(True)
		self.window = window
		self._built = False

	def _icon(self, name):
		from random import randint
		names = name.split(' ')
		name = names[randint(0, len(names)-1)]
		return qicons.Icon(qicons.ICONS, 'silly/%s.png' % name).QIcon

	@property
	def page(self):
		return self.window.page()

	@property
	def panels(self):
		return self.window.page().PANELS

	@property
	def pageGui(self):
		return self.window.page().GUI # type:

	@property
	def pageLayout(self):
		return self.window.page().GUI.page_layout

	def showEvent(self, event):
		if not self._built:
			self.populate()
			self._built = True
		self.refreshEnabled()
		return super(PageDebugMenu, self).showEvent(event)

	def populate(self):
		self._addToolActions()
		self.addSeparator()

		self.pageName = \
		    qth.makeAction(self, self.page.objectName()+':', enabled=False)

		self._addToggleWidgetsActions()
		self.addSeparator()

		self._addHighlightActions()
		self.addSeparator()

	def _addToolActions(self):
		qth.makeAction(self, 'Add Gui Tooltips',
		               lambda *x: qth.addWidgetToolTips(self.window),
		               qicons.icons.info_12,
		               tooltip = ("Add tooltips to every widget, showing their"
		                          "objectName and parent hierarchy."))

		qth.makeAction(self, 'Adjust Margins...',
		               lambda *x: self.adjustMarginsDialog(),
		               self._icon('animal ape apes icon macaco monkey monkeys'))

		subMenu = QtGui.QMenu(self)
		subMenu.setTitle('Window Size')
		subMenu.setTearOffEnabled(True)
		self.addMenu(subMenu)

		def toggleFullscreen():
			if self.window.isFullScreen():
				self.window.showNormal()
			else:
				self.window.showFullScreen()
		def veryFullScreen():
			self.window.showFullScreen()
			self.toggleHeader(showWarning=False)

		qth.makeAction(subMenu, 'Toggle FullScreen', toggleFullscreen)
		qth.makeAction(subMenu, 'Presentation Mode', veryFullScreen)

		for w, h in [(1366,738), (1680,1000), (1920, 1160), (2560, 1160)]:
			qth.makeAction(subMenu, 'Resize %ix%i' % (w, h),
				           lambda x, w=w, h=h: self.window.resize(w,h))

	def _addToggleWidgetsActions(self):
		ic = self._icon
		qth.makeAction(self, 'Toggle Header',
	                   lambda: self.toggleHeader(),
	                   ic('animal cachorro dog dogs icon'))

		self.toggleSideBar = \
			qth.makeAction(self, 'Toggle SideBar',
		                   lambda: self.pageGui.togglePane(sideBar=True),
			               ic('animal cachorro dog dogs icon'),
			               checkable=True)

		self.toggleRightPane = \
			qth.makeAction(self, 'Toggle Right Pane',
			               lambda: self.pageGui.togglePane(editPane=True),
			               ic('animal coelho icon rabbit rabbits'),
			               checkable=True)

		self.toggleBottomPane = \
			qth.makeAction(self, 'Toggle Bottom Pane',
		                   lambda: self.pageGui.togglePane(subTabs=True),
		                   ic('animal cow cows icon milk vaca'),
			               checkable=True)

		qth.makeAction(self, 'Toggle All Panes',
		               lambda: self.pageGui.toggleAllPanes(),
		               ic('animal duck ducks icon pato'),
		               checkable=True)
		self.addSeparator()

		##qth.makeAction(self, 'Select MainTab',
	    ##               lambda: self.panels.goToMainTab())
		###              enabled=hasDetails)

		##qth.makeAction(self, 'Select DetailsTab',
		##               lambda: self.panels.goToDetailsTab())
		###              enabled=hasDetails)

		##qth.makeAction(self, 'Reveal Right Pane',
		##               lambda: self.pageGui.revealRightPane())
		###              enabled=self.pageGui.hasPane(editPane=True))

		##qth.makeAction(self, 'Collapse Right Pane',
		##               lambda: self.pageGui.collapseRightPane())
		###              enabled=self.pageGui.hasPane(editPane=True))

		self.revealNotes = \
			qth.makeAction(self, 'Reveal Notes',
		               lambda: self.pageGui._ensureNotepanelVisible())

	def _addHighlightActions(self):
		ic = self._icon
		qth.makeAction(self, 'HIGHLIGHT WIDGETS:', enabled=False)

		self.highlightCenterTabWidget = \
		    qth.makeAction(self, 'centerTabWidget',
		               lambda: self.highlightWidget('centerTabWidget', 'yellow'),
		               ic('if_073-nauseated-face-1_3099479'),
		               checkable = True)

		qth.makeAction(self, 'mainPage',
	               lambda: self.highlightWidget('mainPage', 'brown'),
	               ic('if_Smile_SH_131553'),
		           checkable = True)

		qth.makeAction(self, 'mainGrid',
	               lambda: self.highlightWidget('mainGrid', 'blue'),
	               ic('christmas deco'),
		           checkable = True)
		self.addSeparator()

		self.highlightSidebar = \
		    qth.makeAction(self, 'sidebar',
	               lambda: self.highlightWidget('sideBar', 'maroon'),
	               ic('if_090-ghost_3099462'),
		           checkable = True)

		self.highlightBottomPane = \
		    qth.makeAction(self, 'bottomPane',
	               lambda: self.highlightWidget('bottomPane', 'pink'),
	               ic('if_Pumpkin_205622'),
		           checkable = True)

		self.highlightRightPane = \
		    qth.makeAction(self, 'rightPane',
	               lambda: self.highlightWidget('rightPane', 'orange'),
	               ic('if_212-Santa-Claus-1_3099535'),
		           checkable = True)
		self.addSeparator()

		self.highlightDetailsTab = \
		    qth.makeAction(self, 'detailsTab',
	               lambda: self.highlightWidget('detailsTab', 'green'),
	               ic('christmas clot'),
		           checkable = True)

		self.highlightDetailsPage = \
		    qth.makeAction(self, 'detailsPage',
	               lambda: self.highlightWidget('detailsPage', 'red'),
	               ic('christmas deco'),
		           checkable = True)

		self.highlightDetailsGrid = \
		    qth.makeAction(self, 'detailsGrid',
	               lambda: self.highlightWidget('detailsGrid', 'orange'),
	               ic('if_079-clown-face_3099473'),
		           checkable = True)

		##qth.makeAction(self, 'detailsForm',
	    ##           lambda: self.highlightWidget('detailsForm', 'fuchsia'),
	    ##           ic('if_090-ghost_3099462'),
	    ##               enabled = hasDetails)
		self.addSeparator()

		qth.makeAction(self, 'PAGE LAYOUT:', enabled=False)
		qth.makeAction(self, 'mainSplitter', checkable=True,
		               callback=lambda: self.highlightWidget(self.pageLayout.mainSplitter, 'maroon'))
		qth.makeAction(self, 'centerSplitter', checkable=True,
		               callback=lambda: self.highlightWidget(self.pageLayout.centerSplitter, 'green'))
		qth.makeAction(self, 'centerSplitter_topContentWidget', checkable=True,
		               callback=lambda: self.highlightWidget(self.pageLayout.centerSplitter_topContentWidget, 'pink'))
		qth.makeAction(self, 'centerSplitter_bottomContentWidget', checkable=True,
		               callback=lambda: self.highlightWidget(self.pageLayout.centerSplitter_bottomContentWidget, 'yellow'))
		qth.makeAction(self, 'mainSplitter_contentLeft', checkable=True,
		               callback=lambda: self.highlightWidget(self.pageLayout.mainSplitter_contentLeft, 'brown'))
		qth.makeAction(self, 'mainSplitter_contentRight', checkable=True,
		               callback=lambda: self.highlightWidget(self.pageLayout.mainSplitter_contentRight, 'red'))

	def refreshEnabled(self):
		self.pageName.setText(self.page.objectName()+':')
		self.toggleSideBar.setEnabled(self.pageGui.hasPane(sideBar=True))
		self.toggleRightPane.setEnabled(self.pageGui.hasPane(editPane=True))
		self.toggleBottomPane.setEnabled(self.pageGui.hasPane(subTabs=True))
		self.revealNotes.setEnabled(self.pageGui.hasPane(editPane=True))

		self.highlightSidebar.setEnabled(self.pageGui.hasPane(sideBar=True))
		self.highlightBottomPane.setEnabled(self.pageGui.hasPane(subTabs=True))
		self.highlightRightPane.setEnabled(self.pageGui.hasPane(editPane=True))

		hasDetails = self.pageGui.hasMainTabs()
		self.highlightCenterTabWidget.setEnabled(hasDetails)
		self.highlightDetailsTab.setEnabled(hasDetails)
		self.highlightDetailsPage.setEnabled(hasDetails)
		self.highlightDetailsGrid.setEnabled(hasDetails)

	def highlightWidget(self, what, color):
		self.panels.highlight(what, color)

	def toggleHeader(self, showWarning=True):
		w = self.window.gui.widget
		if w.isVisible():
			w.hide()
			if showWarning:
				if QtGui.QMessageBox.question(self.window, 'Where did things go?',
				                          'Restore Header',
				                          QtGui.QMessageBox.Ok | QtGui.QMessageBox.Cancel,
				                          QtGui.QMessageBox.Ok) \
				   == QtGui.QMessageBox.Ok:
					w.show()
		else:
			w.show()

		##gui = self.mainWindow.gui
		##state = not gui.subTopBar.isVisible()
		##gui.subTopBar.setVisible(state)
		##gui.top_navBar_scrollArea.setVisible(state)
	"""
	def adjustMarginsDialog(self):
		lay = self.pageGui.page_layout
		for name, widget in lay.__dict__.items():
			if hasattr(widget, 'setContentsMargins'):
				widget.setContentsMargins(0,0,0,0)

		# And then set the margins we want
		if self.pageGui.isSubTab():
			self.page.widget.setContentsMargins(7,10,0,0)
		else:
			self.page.widget.setContentsMargins(7,0,0,0)
			lay.centerSplitter.setContentsMargins(9,1,6,0)
			lay.centerSplitter_topContentWidget.setContentsMargins(0,0,0,4)
			lay.centerSplitter_bottomContentWidget.setContentsMargins(0,4,0,0)
			lay.grid_mainLayout.setContentsMargins(0,4,0,0)
			lay.sidebarParent.setContentsMargins(0,2,0,0)

		self.adjustMarginsDialog()
	"""
	def adjustMarginsDialog(self):
		"""
		Build a dialog with spinboxes for changing the spacing and margins for
		each widget. This is set up to work with Qshot's page layout, but can easily
		be modified to work with other guis
		"""
		page = self.page
		widgets = {}
		pg = page.gui.page_layout

		for name, widget in pg.__dict__.items():
			if hasattr(widget, 'setContentsMargins'):
				widgets[name] = widget
		widgets['sidebarWidgetMainLayout'] = pg.sidebarParent.sidebarWidgetMainLayout
		widgets['PAGE'] = page.widget
		widgets['PAGE.widget'] = page.widget

		def spinBoxCallback(widget, index, value):
			margin = widget.contentsMargins()
			margins = [margin.left(), margin.top(), margin.right(), margin.bottom()]
			margins[index] = value
			widget.setContentsMargins(*margins)

		def setStyleSheet(widget):
			applyStyle = not widget.styleSheet()
			widget.setStyleSheet('background:pink' if applyStyle else '')
			for c in widget.children():
				if hasattr(c, 'setStyleSheet'):
					c.setStyleSheet('background:rgb(66,66,66)' if applyStyle else '')

		dlg = QtGui.QDialog(page.widget)

		with qtw2.VBoxLayout(dlg) as lay:
			dlg.setLayout(lay)
			for name in sorted(widgets.keys()):
				widget = widgets[name]
				margin = widget.contentsMargins()
				margins = [margin.left(), margin.top(), margin.right(), margin.bottom()]

				with qtw2.HBoxLayout():
					qtw2.Label(dlg, name, minimumWidth=120)
					if hasattr(widget, 'setStyleSheet'):
						qtw2.PushButton(dlg, '', fixedWidth=30, checkable=True,
					                    clicked=lambda w=widget, *x: setStyleSheet(w))

					# contentsmargins
					qtw2.Label(dlg, 'ltrb', fixedWidth=20, styleSheet='color:grey')
					for i in range2(4):
						qtw2.SpinBox(dlg,
					                 value=margins[i],
					                 fixedWidth=35,
					                 valueChanged=lambda v, i=i, w=widget: spinBoxCallback(w, i, v))
					# spacing
					qtw2.Label(dlg, 'sp:', fixedWidth=16, styleSheet='color:grey')
					if hasattr(widget, 'setSpacing'):
						qtw2.SpinBox(dlg,
					                 value=widget.spacing(),
					                 fixedWidth=30,
					                 valueChanged = lambda v, i=i, w=widget: w.setSpacing(v))
					else:
						qtw2.SpinBox(dlg, fixedWidth=30, enabled=False)
		dlg.show()