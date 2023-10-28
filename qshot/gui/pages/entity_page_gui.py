"""
The `entity_page_gui.py` and `page_layout.py` scripts build the whole page
layout, with sidebars and panels below and to the right. They are an
absolute horror, with stupid hacks piled on top of each other over a
period of 12 years or more. Rewrititing it would be a nightmare, so we
probably never will. Sorry.

2024-02: Starting to THINK about a rewrite, in order to support AdvancedDockingSystem
"""
__all__ = ['EntityPage_Gui', 'HappyPanels', 'PanelManager', 'PageDebugMenu'] # LazyWidget

import sys, time
import qshot
from qshot.qsix import range2


if qshot.TYPE_CHECKING:
	import types
	from qshot.gui.pages._all import *
	import qshot.gui.main
	import qshot.gui.main_config
	import qshot.gui.sidebar.sidebar
	import qshot.gui.sidebar.sidebar
	import qshot.qt.widgets.stateful2
	import qshot.entities.shot.form
	import qshot.entities.project.form._deprecated.project_details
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
import qshot.gui.toolbar3
from qshot import loggers
from qshot.core import _timing
from qshot.lib import qdebug
import qshot.apps.qclock.gui.panels
from qshot.gui.pages.tabs import tabwidget
from qshot.gui.pages import page_config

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
	def __init__(self, page, gui):
		# type: (entity_page.EntityPage, EntityPage_Gui) -> None
		self.page = page
		self.gui = gui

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
				})
			tabs['details'] = _({
				'tab': tabWidget.children()[1],
				'location': 'center',
				'tabWidget': tabWidget,
				})
		return tabs
	tabs = _allPageTabs

	def _assertType(self, obj, expect):
		if obj and not isinstance(obj, expect):
			qshot.RAISE_HELL('Object is %s - expected %s' % (obj.__class__, expect))

	def _mainWindow(self):
		qshot.RAISE_HELL('_manWindow')
		widget = self._mainPage()._mainWindow
		return widget
	mainWindow = property(_mainWindow) # qshot.gui.main.QshotWindow

	def _mainPage(self):
		# type: () -> entity_page.EntityPage
		# oh what the hell to call this - mainPage?
		if hasattr(self.page, 'PARENT_DETAILS_PAGE'):
			assert self.page.PARENT_DETAILS_PAGE.mainPage == self.gui._parentPage # type: ignore
			return self.gui._parentPage # type: ignore
		else:
			return self.page
	mainPage = property(_mainPage)

	def _centerTabWidget(self):
		"""
		Returns the center tabWidget (where applicable) that holds the
		ShotList and ShotDetails tabs. This will return the same widget whether
		called from the ``EntityPage_Gui`` for the main panel or from the page
		embedded in the DetailsPanel
		"""
		# type: () -> qshot.qt.widgets.stateful2.StatefulTabWidget | None

		try:
			pageLayout  = self._mainPage().GUI.panels['main'].page_layout
			widget = getattr(pageLayout, 'centerTabWidget')
			self._assertType(widget, qshot.qt.widgets.stateful2.StatefulTabWidget)
		except:
			#qshot.RAISE_HELL('failed to get _centerTabWidget')
			widget = None
		return widget

	centerTabWidget = property(_centerTabWidget)

	def _mainGrid(self):
		# type: () -> entity_grid.PageGrid | qshot.apps.qclock.gui.panels.Grid
		# oh what the hell to call all this
		widget = self._mainPage().pageGrid
		self._assertType(widget, (entity_grid.PageGrid, qshot.apps.qclock.gui.panels.Grid))
		return widget
	mainGrid = property(_mainGrid)

	def _detailsTab(self):
		# type: () -> qshot.entities.shot.form.shotform.DetailsPanel | None
		widget = self._mainPage().GUI.panels.get('entityMainForm')
		if widget:
			self._assertType(widget, qshot.entities.shot.form.shotform.DetailsPanel)
		return widget
	detailsTab = property(_detailsTab)

	def _detailsPage(self):
		# type: () -> qshot.entities.shot.form.shotform.DetailsPanel
		widget = self._detailsTab()
		if widget:
			self._assertType(widget, qshot.entities.shot.form.shotform.DetailsPanel)
			self._assertType(widget.entity_page, entity_page.EntityPage)
			return widget.entity_page
	detailsPage = property(_detailsPage)

	def _detailsGrid(self):
		# type: () -> entity_grid.PageGrid
		detailsPage = self._detailsPage()
		if detailsPage:
			widget = detailsPage.pageGrid
			assert widget == self._detailsTab().formGrid
			self._assertType(widget, entity_grid.PageGrid)
			return widget
	detailsGrid = property(_detailsGrid)

	def _detailsForm(self):
		tab = self._detailsTab()
		if tab:
			return tab.form
	detailsForm = property(_detailsForm)

	def _sideBar(self):
		# type: () -> qshot.gui.sidebar.sidebar.SideBar
		widget = self._mainPage().sidebar
		self._assertType(widget, qshot.gui.sidebar.sidebar.SideBar)
		return widget
	sideBar = property(_sideBar)

	def _sideBarWidget(self):
		# type: () -> qshot.gui.sidebar.sidebar.SideBarGui
		widget = self._sideBar().sideBarWidget
		self._assertType(widget, qshot.gui.sidebar.sidebar.SideBarGui)
		return widget
	sideBarWidget = property(_sideBarWidget)

	def _bottomPane(self):
		# type: () -> tabwidget.EntityTabWidget
		widget = self._mainPage().GUI.sub_tabs
		self._assertType(widget, tabwidget.EntityTabWidget)
		return widget
	bottomPane = property(_bottomPane)

	def _rightPane(self):
		# type: () -> tabwidget.EntityTabWidget
		widget = self._mainPage().GUI.rightPane
		self._assertType(widget, tabwidget.EntityTabWidget)
		return widget
	rightPane = property(_rightPane)

	def _currentPage(self):
		# type: () -> entity_page.EntityPage
		tabw = self._centerTabWidget()
		widget = None
		if tabw is None or tabw.currentIndex()==0:
			widget = self._mainPage()
		else:
			widget = self._detailsPage()
		self._assertType(widget, entity_page.EntityPage)
		return widget
	currentPage = property(_currentPage)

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
'''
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
'''

class HappyPanels(object):
	"""
	Previous PanelManager is quite a mess. Reimplementing it.
	This will ONLY hold methods for getting panels and panes.
	Any methods that manipulate these belong on EntityPage_Gui
	"""

	def __init__(self, page, gui):
		# type: (entity_page.EntityPage, EntityPage_Gui) -> None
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
			return self.gui.page_layout.sidebarParent # type: page_layout.SidebarParentWidget

		if details or backwCompatibility.get('detailsX'):
			return self.gui.panels.get('entityMainForm') # type: DetailsPanel

		if editPane or backwCompatibility.get('editPaneX'):
			return lay.mainSplitter_contentRight # type: page_layout._MainSplitterRight

		if subTabs or backwCompatibility.get('subTabsX'):
			return lay.centerSplitter_bottomContentWidget # type: page_layout._Widget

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
	if qshot._CENTER_TABWIDGET:
		lazyWidgetBuilt = QtCore.Signal(object)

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
		if qshot._CENTER_TABWIDGET:
			self.lazyWidgetBuilt.emit(self.child_widget)
		return self.child_widget


class EntityPage_Gui(object):
	_log = loggers.getLogger(loggers.EXTRA_LOGGERS_NAMES['build']+'.EntityPage_Gui')

	def __init__(
		    self,
		    page, # type: entity_page.EntityPage
		    app, # type: qshot.application.QshotApp
		    parentName2018 # type: str
		):
		self._log.debug('Init EntityPage_Gui')

		if qshot.TYPE_CHECKING:
			self.projectname = ''
			self.config_global = None # type: qshot.gui.main_config.GuiConfig | None
			self.config_page = None # type: page_config.PageConfig | None
			self.widget = None # type: QtGui.QWidget | None
			self.sidebar_right = None
			self.page_type = ''
			self.PARENT_DETAILS_PAGE = None # type: entity_page.EntityPage | None
			self.project = None
			#self.details = None # type: qshot.entities.shot.form.DetailsPanel | qshot.entities.project.form._deprecated.project_details.DetailsPanel

		self.page = page
		self.parentName2018 = parentName2018
		self.objectName2018 = qshot.qt.setStrictObjectName(self, parentName2018 + '/PageGui-t60')
		self.app2018 = qshot.core.connect_to_app2(self, app, self.objectName2018)
		self.panelManager = PanelManager(page, self)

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
		pg = page_layout.PageLayout(
			self.widget, self.app2018,
			objectName2018 = self.objectName2018+'/pageLayout-7f2',
			projectname    = pageConfig['projectname'],
			page_type      = pageConfig['page_type'],
			sidebar_width  = pageConfig['sidebar_width'],
			hasMainTabs    = self.hasMainTabs(),
			has_text_search = pageConfig['has_text_search'],
			mainTabs2023   = pageConfig.get('mainTabs2023')
		)
		self.page_layout = pg

		if self.hasMainTabs() and not self.isSubTab():
			#qshot.RAISE_HELL('This used to be broken, but seems its working again. Look ouit for side effects')
			with BlockAppSignals():
				self.page_layout.centerTabWidget.currentChanged.connect(
				    lambda tabIndex, slf=self: slf._onSwitchMainTab(tabIndex)
				)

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
				if qshot._NAVIGATION_HELPER:
					from qshot.gui.pages.tabs import EntityTabWidget # type: ignore
				self.rightPane = self._buildRightPane()
			else:
				self.page_layout.mainSplitter_contentRight.hide()
		self._log.debug('/END _buildPageLayout (%s)' % (self.parentName2018))

	def buildGui(self, subtabNameHack=''):
		tm = time.time()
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

		self._log.notice('/END Build %sPage - %s sec' % (self.page_type, time.time()-tm))
		_timing.timing('Build', 'Built page %s' % self.page_type, tm)

		#self._log.debug('Built %sPage in %s sec' % (self.page_type, time.time()-tm))
		#self._log.debug('/END Build %sPage' % self.page_type)

	def _hideStuff(self):
		"""Hide sidebar, subtabs parent widgets when page doesnt have it"""
		if not self.sidebar:
			self.page_layout.sidebarParent.hide()
		if not self.sub_tabs:
			self.page_layout.centerSplitter_bottomContentWidget.hide()

	def _buildRightPane(self):
		"""Build the right side panel that will contain notes, project details, etc"""
		# type: () -> qshot.gui.pages.tabs.EntityTabWidget

		self._log.debug('/START _buildRightPane (%s)' % (self.parentName2018))
		module = self._get_module(c.PAGE_SUBTABS)

		panel = module.EntityTabWidget(
			self.widget, self.app2018,
			side = 'right',
			SUBTAB_ARGS = {
				'config_page':self.config_page,
				'projectname': self.config_page['projectname'],
				'page_type': self.config_page['page_type'],
				'app_id': self.config_global['app_id'],
				'config_global': self.config_global
			},
			parentSplitter = self.page_layout.mainSplitter,
			HACK_SHIT_daddy_Page = self.page
		) # type: tabwidget.EntityTabWidget

		panel.setTabPosition(QtGui.QTabWidget.East)
		self.page_layout.insertSidePanel(panel)

		panel.signal_subTabs_lazyWidgetBuilt.connect(
	        lambda *x: self.page.subTabBuilt2018(*x))
		self._log.debug('/END _buildRightPane (%s)' % (self.parentName2018))

		return panel

	def _buildSubTabs(self):
		# type: () -> EntityTabWidget | None
		#self._buildRightPane()
		if hasattr(self, 'HACKSHIT_EntityTab'):
			# this page already is IN a subtab
			self._log.nag('Dont build subtabs - this is already a subtab')
			return

		def tearOffCallback(widget):
			if qshot._NAVIGATION_HELPER:
				# Called from...
				from qshot.qt.widgets.tabwidget import FunkyTabWidget
				FunkyTabWidget.tearOff
			self.page_layout.centerSplitter_bottomContentWidget.hide()

		def restoreCallback(widget):
			if qshot._NAVIGATION_HELPER:
				# Called from...
				from qshot.qt.widgets.tabwidget import FunkyTabWidget
				FunkyTabWidget.restore
			self.page_layout.centerSplitter_bottomContentLayout.addWidget(widget)
			self.page_layout.centerSplitter_bottomContentWidget.show()

		if self.config_page.has_subtabs:
			tm = time.time()
			self._log.debug('/START _buildSubTabs (%s)' % (self.parentName2018))

			module = self._get_module(c.PAGE_SUBTABS)

			subTabs = module.EntityTabWidget(
				parent = self.widget,
				APPX = self.app2018,
				SUBTAB_ARGS = {
					'projectname': self.projectname,
					'page_type':   self.page_type,
					'config_page': self.config_page,
					'config_global': self.config_global
				  },
				HACK_SHIT_daddy_Page = self.page,
				enableTearoff = self.config_page.subtabs_tearoff,
				tearOffCallback = tearOffCallback,
				restoreCallback = restoreCallback,
				parentSplitter = self.page_layout.centerSplitter,
				positionInLayout = 0
			) # type: tabwidget.EntityTabWidget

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

			_timing.timing('Build SubTabs', '_buildSubTabs', tm)
			self._log.debug('/END _buildSubTabs')
			return subTabs

	def _buildSideBar(self):
		"""Todo: Make this page and project dependent"""
		self._log.debug('/START _buildSideBar (%s)' % (self.parentName2018))
		module = self._get_module('sidebar')
		if not module:
			raise ImportError('Could not find module for %s sidebar' % self.page_type)
		tm = time.time()
		cls = module.SideBar # type: qshot.gui.sidebar.sidebar.SideBar # type: ignore
		isinstance(cls, qshot.gui.sidebar.sidebar.SideBar)
		sidebar = cls(
		    parent = self.widget,
		    app = self.app2018,
		    config_page = self.config_page,
		    objectName2018 = self.page.objectName()+'/SideBar',
		    SEARCH_FIELD_UGLY_HACK = self.page_layout.sidebarParent.search_lineedit_UGLY,
		    secretArgument = 92232372309
		) # type: qshot.gui.sidebar.sidebar.SideBar

		saved_text = sidebar.sideBarPrefs.get('text_search')
		if saved_text:
			# todo 2015-06-02: completely wrong place for this to happen
			qth.setValue(sidebar.SEARCH_FIELD_UGLY_HACK, saved_text, True)
			sidebar.SEARCH_FIELD_UGLY_HACK.updateClearButton(saved_text)

		self._log.info('Built sidebar in %s sec # 83jhd' % round(time.time()-tm, 3))
		self._log.debug('/END _buildSubTabs (%s)' % (self.parentName2018))
		return sidebar

	def _buildDetailsTab(self):
		self._log.debug('_buildDetailsTab (%s)' % (self.parentName2018))

		def lazy_build():
			self._log.info('/START _buildDetailsTab > lazy_build (%s)' % (self.parentName2018))
			tm = time.time()
			import qshot # stupid python
			conf = self.config_page

			# figure out which class to use
			if conf.get('mainTabs2023'):
				# Yet another way of doing this stupid shit. Only used by TaskWork page
				DetailsPanel = conf.mainTabs2023[1]['class'] # type: ignore
			else:
				# Big time hacking while we implement Project Details
				if self.page.page_type=='Shot':
					from qshot.entities.shot.form import DetailsPanel # Kardemomme (2020) only for now - soon more
				elif self.page.page_type=='Project' and qshot.DEBUGMODE:
					from qshot.entities.project.form._deprecated.project_details import DetailsPanel # oh lord
				else:
					raise Exception('no details here')

			# Build it
			if conf.get('mainTabs2023'):
				#kwargs = {k: v for k, v in conf['mainTabs2023'] if k not in }
				tab_details = DetailsPanel(
					self.widget, self.app2018, self.project, self.page,
					**conf['mainTabs2023'][1].get('pageArgs', {})
				)
			else:
				tab_details = DetailsPanel(
					self.widget, self.app2018, self.project, self.page
				) # type: qshot.entities.shot.form.shotform.DetailsPanel

			if self.page_type=='Project':
				tab_details.form.widget._DISABLE_SAVE_HACK_BOING = True
			self.mainTabs['entityForm'] = tab_details
			self.panels['entityMainForm'] = tab_details
			tab_details.TAB_NAME = 'entityForm' # type: ignore

			if hasattr(tab_details.gui, 'gridCombo'):
				import qshot.qgrid.gridCombo
				qshot.qgrid.gridCombo.connectComboToGrid(
					self.guiGrid,  tab_details.gui.gridCombo
				)

			_timing.timing('Build', 'details_tab', tm)

			from qshot.qt.delayedSignalProxy import SignalProxy
			# 3i93jd QuickScrub
			self._delayedSubPanelLoad = SignalProxy(
				parent = tab_details,
				signal = tab_details.signal_detailsPageLoaded,
				delay = 0.3,
				slot = lambda slected: self.page.loadManager.delayedLoadPanels(slected)
			)

			selected = self.page._pageSelectedEntities()
			if selected:
				tab_details._loadShotPanel(selected[0], force=True)
			elif self.page.ENTITY_LIST2:
				tab_details._loadShotPanel(self.page.ENTITY_LIST2[0])
			else:
				tab_details._clearShotPanel()

			self._log.debug('/END _buildDetailsTab > lazy_build (%s)' % (self.parentName2018))
			return tab_details
		# ------------------------------------------------------------------------------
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

	def _onSwitchMainTab(self, tabIndex):
		# Some kind'a thing for switching back and forth between grid and details tabs.
		# I think... - Similar to a lot of stuff that exists on main Page class
		# Called when self.page_layout.centerTabWidget.currentChanged is emitted
		if tabIndex==0:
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

	def _buildToolBar(self):
		# type: () -> qshot.gui.toolbar3.ToolBar
		self._log.debug('/START _buildToolBar (%s)' % (self.parentName2018))
		toolbar_module_or_class = self._get_module(c.PAGE_TOOLBAR)
		if toolbar_module_or_class:
			if callable(toolbar_module_or_class):
				toolbarClass = toolbar_module_or_class
			else:
				toolbarClass = toolbar_module_or_class.ToolBar
		else:
			# No toolbar specified or found in the entity's page folder, so use default
			toolbarClass = qshot.gui.toolbar3.ToolBar

		toolbar = toolbarClass(
				parent = self.widget,
				APPX = self.app2018,
				page = self.page,
				page_type = self.page_type,
				project = {'code': self.projectname},
				config_global = self.config_global,
				config_page = self.config_page,
				view_controller = self.guiGrid,
				toolbarParentPage = self, # 2016-01-23 # e38378973
		) # type: qshot.gui.toolbar3.ToolBar

		# ............................................................

		# set the view buttons state (grid, thumbs, cards)
		if hasattr(toolbar, 'view_buttons'):
			toolbar.view_buttons.setViewState(
				self.guiGrid.viewManager.currentViewType, blockSignals=True
			)

		if hasattr(toolbar, 'signal_reload_grid'):
			toolbar.signal_reload_grid.connect(
			    lambda: self.page.reloadGridFromPage(
			        caller='jklhlkjhklj',
			        emit_selection_changed=True,
			        busyCursor=True
				)
			)

			# Replacing signal_reload_grid with reloadFromToolbarSignal. the latter can pass args as well
			toolbar.reloadFromToolbarSignal.connect(
			    lambda args: self.page.reloadGridFromPage(
			        caller='3o32ndid',
			        emit_selection_changed=True,
			        busyCursor=True,
			        **args
			    ))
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
		self.guiGrid = cls(**args) # type: entity_grid.PageGrid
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
			tabw = self.panels['main'].page_layout.centerTabWidget
			qdebug.debugAssert(tabw, self.panelManager.centerTabWidget)
			curr = tabw.currentIndex() # this need refactor, oh man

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
		# type: (str, types.ModuleType|None) -> types.ModuleType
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

		if what==c.PAGE_SUBTABS: ## 'entity_tabs'
			# The main EntityTabWidget module may be overridden for some page types,
			# for example projectfile_entity_tabs
			module = get_page_module(self.page_type, self.projectname, what, default)
			if module is None:
				from . import tabs as module
			return module # type: types.ModuleType

		if what in self.config_page.classes:
			return self.config_page.classes[what] # type: types.ModuleType

		elif what.capitalize() in self.config_page.classes:
			qshot.RAISE_HELL('Capitalized class name')
			return self.config_page.classes[what.capitalize()] # type: types.ModuleType

		return get_page_module(self.page_type, self.projectname, what, default) # type: types.ModuleType

	def _debug_info(self, detailed=True):
		return self.page._debug_pageinfo(detailed)


class PageDebugMenu(QtGui.QMenu):
	"""Bunch of commands for testing the functionality on ``EntityPage_Gui``"""
	def __init__(self, parent, window):
		super(PageDebugMenu, self).__init__(parent)
		self.setTearOffEnabled(True)
		self.window = window # type: qshot.gui.main.QshotWindow
		self._built = False
		self._sillyIcons = qshot.Path(qicons.ICONS, 'icons/silly').files('*png')

	def _icon(self):
		from random import choice
		name = choice(self._sillyIcons)
		return qicons.Icon(qicons.ICONS, 'icons/silly/%s.png' % name).QIcon

	@property
	def page(self): # type: (PageDebugMenu) -> entity_page.EntityPage
		return self.window.currentPage()

	@property
	def panels(self): # type: (PageDebugMenu) -> PanelManager
		return self.window.currentPage().PANELS

	@property
	def pageGui(self): # type: (PageDebugMenu) -> EntityPage_Gui
		return self.window.currentPage().GUI

	@property
	def pageLayout(self): # type: (PageDebugMenu) -> page_layout.PageLayout
		return self.window.currentPage().GUI.page_layout

	def showEvent(self, event):
		if not self._built:
			self.populate()
			self._built = True
		self.refreshEnabled()
		return super(PageDebugMenu, self).showEvent(event)

	def populate(self):
		self._addToolActions()
		self.addSeparator()

		self.pageName = qth.makeAction(
			self, self.page.objectName() + ':', enabled=False
		)
		self._addToggleWidgetsActions()
		self.addSeparator()

		self._addHighlightActions()
		self.addSeparator()

	def _addToolActions(self):
		qth.makeAction(
			self, 'Add Gui Tooltips',
			lambda *x: qth.addWidgetToolTips(self.window),
			qicons.icons.info_12,
			tooltip=(
				"Add tooltips to every widget, showing their"
				"objectName and parent hierarchy."
			),
		)

		qth.makeAction(
			self, 'Adjust Margins...',
			lambda *x: self.adjustMarginsDialog(),
			self._icon(),
		)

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

		for w, h in [(1366, 738), (1680, 1000), (1920, 1160), (2560, 1160)]:
			qth.makeAction(
				subMenu, 'Resize %ix%i' % (w, h),
				lambda x, w=w, h=h: self.window.resize(w, h),
			)

	def _makeAction(self, label, callback, enabled=True, tooltip=''):
		return qth.makeAction(
			self, label, callback,
		    tooltip = tooltip,
		    enabled = enabled,
			icon = self._icon()
		)


	def _addToggleWidgetsActions(self):
		ic = self._icon
		hasDetails = self.pageGui.hasMainTabs()
		self._makeAction(
		    'Toggle Header',
			lambda: self.toggleHeader()
		)

		self.toggleSideBar = self._makeAction(
		    'Toggle SideBar',
			lambda: self.pageGui.togglePane(sideBar=True),
		    tooltip='self.window.page().gui.togglePane(sideBar=True)'
		)

		self.toggleRightPane = self._makeAction(
		    'Toggle Right Pane',
			lambda: self.pageGui.togglePane(editPane=True),
		    tooltip='self.window.page().gui.togglePane(editPane=True)'
		)

		self.toggleBottomPane = self._makeAction(
		    'Toggle Bottom Pane',
			lambda: self.pageGui.togglePane(subTabs=True),
		    tooltip='self.window.page().gui.togglePane(subTabs=True))'
		)

		self._makeAction(
		    'Toggle All Panes',
			lambda: self.pageGui.toggleAllPanes(),
		    tooltip='self.window.page().gui.toggleAllPanes())'
		)
		self.addSeparator()

		self._makeAction(
		    'Select MainTab',
			lambda: self.panels.goToMainTab(),
			enabled=hasDetails,
		    tooltip='self.window.page().PANELS.goToMainTab()'
		)

		self._makeAction(
		    'Select DetailsTab',
		    lambda: self.panels.goToDetailsTab(),
		    enabled=hasDetails,
		    tooltip='self.window.page().PANELS.goToDetailsTab()'
		)

		self._makeAction(
		    'Reveal Right Pane',
			lambda: self.pageGui.showPane(editPane=True),
			enabled=self.pageGui.hasPane(editPane=True),
		    tooltip='self.window.page().gui.showPane(editPane=True)'
		)

		self._makeAction(
		    'Collapse Right Pane',
			lambda: self.pageGui.hidePane(editPane=True),
			enabled=self.pageGui.hasPane(editPane=True),
		    tooltip='self.window.page().gui.hidePane(editPane=True)'
		)

		self.revealNotes = self._makeAction(
		    'Reveal Notes',
		    lambda: self.pageGui._ensureNotepanelVisible(),
		    tooltip='self.window.page().gui._ensureNotepanelVisible())'
		)

	def _addHighlightActions(self):
		hilite = self.highlightWidget
		qth.makeAction(self, 'HIGHLIGHT WIDGETS:', enabled=False)

		self.highlightCenterTabWidget = self._makeAction(
		    'centerTabWidget',
			lambda: hilite('centerTabWidget', 'yellow')
		)

		self._makeAction(
		    'mainPage', lambda: hilite('mainPage', 'brown')
		)

		self._makeAction(
		    'mainGrid', lambda: hilite('mainGrid', 'blue')
		)
		self.addSeparator()

		self.highlightSidebar = self._makeAction(
		    'sidebar', lambda: hilite('sideBar', 'maroon')
		)

		self.highlightBottomPane = self._makeAction(
		    'bottomPane', lambda: hilite('bottomPane', 'pink')
		)

		self.highlightRightPane = self._makeAction(
		    'rightPane', lambda: hilite('rightPane', 'orange')
		)
		self.addSeparator()

		self.highlightDetailsTab = self._makeAction(
		    'detailsTab', lambda: hilite('detailsTab', 'green'),
		)

		self.highlightDetailsPage = self._makeAction(
		    'detailsPage', lambda: hilite('detailsPage', 'red'),
		)

		self.highlightDetailsGrid = self._makeAction(
		    'detailsGrid', lambda: hilite('detailsGrid', 'orange')
		)

		self.addSeparator()

		qth.makeAction(self, 'PAGE LAYOUT:', enabled=False)
		PG = self.pageLayout
		qth.makeAction(
		    self, 'mainSplitter', callback=lambda: hilite(PG.mainSplitter, 'maroon')
		)
		qth.makeAction(
		    self, 'centerSplitter', callback=lambda: hilite(PG.centerSplitter, 'green')
		)
		qth.makeAction(
		    self, 'centerSplitter_topContentWidget',
		    callback=lambda: hilite(PG.centerSplitter_topContentWidget, 'pink')
		)
		qth.makeAction(
		    self, 'centerSplitter_bottomContentWidget',
		    callback=lambda: hilite(PG.centerSplitter_bottomContentWidget, 'yellow')
		)
		qth.makeAction(
		    self, 'mainSplitter_contentLeft',
		    callback=lambda: hilite(PG.mainSplitter_contentLeft, 'brown')
		)
		qth.makeAction(
		    self, 'mainSplitter_contentRight',
		    callback=lambda: hilite(PG.mainSplitter_contentRight, 'red')
		)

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
				if QtGui.QMessageBox.question(
						self.window,
						'Where did things go?',
						'Restore Header',
						QtGui.QMessageBox.Ok | QtGui.QMessageBox.Cancel,
					) == QtGui.QMessageBox.Ok:
					w.show()
		else:
			w.show()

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
						qtw2.PushButton(
						    dlg, '',
						    fixedWidth=30,
						    checkable=True,
						    clicked=lambda w=widget, *x: setStyleSheet(w)
						)

					# contentsmargins
					qtw2.Label(dlg, 'ltrb', fixedWidth=20, styleSheet='color:grey')
					for i in range2(4):
						qtw2.SpinBox(
						    dlg,
						    value=margins[i],
						    fixedWidth=35,
						    valueChanged=lambda v, i=i, w=widget: spinBoxCallback(w, i, v)
						)
					# spacing
					qtw2.Label(dlg, 'sp:', fixedWidth=16, styleSheet='color:grey')
					if hasattr(widget, 'setSpacing'):
						qtw2.SpinBox(
							dlg,
							value=widget.spacing(),
							fixedWidth=30,
							valueChanged=lambda v, i=i, w=widget: w.setSpacing(v),
						)
					else:
						qtw2.SpinBox(dlg, fixedWidth=30, enabled=False)
		dlg.show()
