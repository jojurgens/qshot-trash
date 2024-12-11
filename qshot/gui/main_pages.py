"""
Handles the flow of data when pages are added, built, and
shown, including when they are shown again. It defines how pages are
managed through the `PageManager`, and how `PageSet`s work to allow
multiple tabs of the same page type.

When a page is added, the `PageManager` creates the page instance and adds
it to the GUI layout.

If the page type is part of a `PageSet`, it manages
multiple tabs of that page type.

When a page is shown, the `PageManager`
switches the current widget to display the requested page, emitting
signals as needed.

If the page is shown again, it checks if the page is
already loaded to avoid unnecessary reloading.

`PageSet` is a container for managing multiple tabs of the same page type.
Each tab within the `PageSet` represents a separate instance of a page
that shares the same page type. The first tab is created when the page is
loaded. Subsequent tabs are initialized when selected by the user - and
additional tabs may be added.

`PageSet` connects signals from its pages to the central system,
handling actions like switching projects, executing commands, and displaying dialogs.

Tab layouts, selections, and other user preferences (like which tab is
active) are saved and restored between sessions. `PageSet` restores the
saved preferences on startup, rebuilding the tabs as they were when the
session was last closed.
"""

# pyright: reportAttributeAccessIssue=false
from qshot.qsix import basestring, range2

import os, sys, time
import qshot
from qshot.qt import QtCore, QtGui, Qt, isdeleted

import qshot.core._timing as _timing
from qshot import loggers
import qshot.config as CONFIG
import qshot.icons2 as qicons
import qshot.qt.spyder.icon_manager as ima
import qshot.qt.style as qtstyle
import qshot.qt.qthelpers as qth
import qshot.sql.helpers as sqh
from qshot.apps import qproject
import qshot.lib.helpers

tm = time.time()
import qshot.gui.pages
from qshot.gui.pages import get_page_module

import qshot.gui.pages.entity_page as entity_page

tm = _timing._time_load('entity_page', tm)

_PREFSLOG = loggers.getLogger('qshot.PREFS.main_pages')
RESTORE_TAB_SELECTION = False  # crashy

if qshot.TYPE_CHECKING:
	from qshot.gui.main import QshotWindow
	from qshot.application import QshotApp
	from qshot.gui.pages.entity_page import EntityPage
	from qshot.api import CachedEntity
	from qshot import api
	from qshot.api.typehint_helpers import ProjectObject

PAGES = {
	'standalone_pages': [
		'Help',
		'MyTasks',
		'MySpace',
		'ColumnSchema',
		'User',
		'Note',
		'Ticket',
		'Candidate',
		'SmLightSetup',
		'Work',
		'Skattefunn',
		'TidsBanken',
		'Hours'
		],
	'autoSwitchProject': [
		'MyTasks',
		'ColumnSchema',
		'Note',
		'TaskWork',
		'Hours'
	],
	'qproject': qproject.ENTITY_TYPES,
	'Note': {},
	'Cut': {},
	'Task': {},
	'Overview': {},
	'Asset': {},
	'Element': {},
	'Slate': {},
	'Sequence': {},
	'Scene': {},
	'Shot': {},
	'Take': {},
	'Version': {},
	'Movie': {},
	'Deadline': {},
	'Qube': {},
	'Playlist': {},
	'Cutlist': {},
	qshot.constants.GALLERY:{}
}

"""All supported page types must be listed in the PAGES dict (stupid).
- `standalone_pages` are page types that are not linked to a project
- `autoSwitchProject` are standalone pages that will set the QShot
   window's project inetractively depending on which project the
   currently selected row belongs to.
- `qproject` pagwes are pages that are visible in the Admin area of Qshot

All pages on all projects are added to the corresponding dict entry when created.
I thibk this is no longer a global in QShot 4
"""
PAGES['standalone_pages'].extend(qproject.ENTITY_TYPES)
PAGES['autoSwitchProject'].extend(qproject.AUTO_SWITCH_PROJECT)
for _p in PAGES['standalone_pages']:
	PAGES[_p] = None # backw comp


class PageManager(QtGui.QWidget):
	"""
	Class owned by QshotWindow that manages adding, building, and showing
	pages, keeping track of all pages and their associated page sets. Emits
	signals before and after switching pages, and connects page signals to
	the main Qshot window's signals.
	"""
	# doc todo: I could have guessed that just from the class name. Need a better more specific explanatiomn

	if not qshot.config.experimental.MULTI_WINDOW_SUPPORT:
		pages = PAGES
		pageSets = dict((x, []) for x in PAGES.keys())

	signal_beforeSwitchPage          = QtCore.Signal(str, object)
	signal_switchedPage              = QtCore.Signal(object)

	# Every page's signals are connect to these, so whenever something is
	# emitted from a page, it gets emitted here. We're also experimenting with
	# per-page signals emitted by each PageSet, so that we dont't get signals
	# from all pages hammering a widget that only needs signals from the shot
	# page, for example
	signal_go_to_project             = QtCore.Signal(object, bool)
	signal_command                   = QtCore.Signal(str, dict)
	signal_data_loaded               = QtCore.Signal(object)
	signal_gridSelectionChanged      = QtCore.Signal(object)
	signal_afterGridSelectionChanged = QtCore.Signal(object)
	signal_showDialog                = QtCore.Signal(str, object)

	_log = loggers.getLogger('qshot.gui.BUILD.PageManager')

	def __init__(self, parent, APPX):
		# type: (QtGui.QWidget, QshotApp) -> None
		super(PageManager, self).__init__(parent)

		if qshot.config.experimental.MULTI_WINDOW_SUPPORT:
			# Experimental: Make it possible to run multiple QShot windows in same sessioon
			from copy import deepcopy
			self.pages = deepcopy(PAGES)
			self.pageSets = dict((x, []) for x in PAGES.keys())

		self._log.info('init PageManager')
		self.DICT = self.__dict__
		self._allPages = [] # maybe redundant, but couldn't find a list of ALL pages anywhere... # fixme: Merge with PAGES global

		self.app18 = APPX
		qshot.core.connect_app2018(self, APPX, 'PageManager')
		self._app_id = APPX.app_id
		self.config_global = APPX.global_config

		self.stackedLayout = QtGui.QStackedLayout(self)

		self.emptyWidget = QtGui.QWidget(self)
		self.emptyWidget.page_type = 'emptyWidget'
		self.emptyWidget.projectname = 'hacky schmacky'
		self.stackedLayout.addWidget(self.emptyWidget)

		# backwards compatible hackiness
		self.gui = self
		self.centralwidget = self
		self.widget = self

	def _addPage(self, project, etype):
		# type: (ProjectObject, str) -> EntityPage
		# DOC FIXME: Add detailed inline comments. NOT the basic stuff like logging
		self._log.debug('Start creating page %s/%s' % (project['code'], etype))
		if isinstance(project, basestring):
			raise TypeError('project')
		self.stackedLayout.setCurrentWidget(self.emptyWidget)

		# single pages (top bar in mainWindow, not project specific)
		if etype in self.pages['standalone_pages']:
			self._log.debug('Call addPage() to build standalone page')
			page = self.pages[etype] = self.addPage(
			  etype, CONFIG.default_projects['NO_PROJECT']
			)
		else:
			if etype=='emptyWidget':
				self._log.debug('empty widget - abort')
				return
			if etype not in self.pages:
				# Page has been defined in Qt Designer ui file, but not in self.pages dict
				self._log.warn('Adding unknown page type: '+etype)
				self.pages[etype] = {}
				self.pageSets[etype] = []

			if project['code'] in self.pages[etype]:
				raise Exception('page already added')

			self._log.debug('Call addPage() to build project page')
			page = self.addPage(etype, project=project)
			self.pages[etype][project['code']] = page

		if etype=='Help':
			self.stackedLayout.addWidget(page) # type: ignore
			return page
		else:
			# doc todo: Add inline comments for all that happens here
			self._log.debug('Create PageSet')
			pageSet = PageSet(self, self.app18, etype, project)
			self.pageSets[etype].append(pageSet)
			pageSet._addFirstTab(page.widget, ' %ss ' % etype.capitalize())
			self.stackedLayout.addWidget(pageSet)
			self._log.nag('Add page %s to pageSet %s' % (page, pageSet))
			pageSet.secondaryTabAdded.connect(lambda *x: self._addPageTabThingy(*x))
			self.stackedLayout.addWidget(pageSet)
			self._afterPageAdded(pageSet, page)

		self._connectSlots(page)
		return page

	def _afterPageAdded(self, pageSet, page):
		"""Associates the page with its `PageSet` and connects the page signals."""
		page.PAGESET_HACK = pageSet
		pageSet.connectPageSignals(page)

	def _connectSlots(self, page):
		"""Connect the signals from the page's widget to the PageManager's
		signals. These are already connected to the main window, so that the
		signals are passed up there."""
		self._log.nag('')
		w = page.widget

		# `signal_command` will be passed on to `MainWindow._command_delegator()`
		w.signal_command.connect(
		  lambda *x: self.signal_command.emit(*x)
		)
		w.signal_go_to_project.connect(
		  lambda *x: self.signal_go_to_project.emit(*x)
		)
		w.signal_gridSelectionChanged.connect(
		  lambda x: self.signal_gridSelectionChanged.emit(x)
		)
		w.signal_afterGridSelectionChanged.connect(
		  lambda x: self.signal_afterGridSelectionChanged.emit(x)
		)

		w.signal_data_loaded.connect(lambda *x: self.signal_data_loaded.emit(*x))

		w.signal_showDialog.connect(
		  lambda what, p=page: self.signal_showDialog.emit(what, p)
		)

	def _get_module(self, entity_type, projectname):
		return get_page_module(entity_type, projectname, 'page')

	def _addPageTabThingy(
		    self,
		    pageSet, # type: PageSet
		    pageType, # type: str
		    project, # type: ProjectObject | None
		    pageNumber, # type: int
		    layout # type: QtGui.QLayout
		):
		"""
		 Creates a new page of `pageType` for `project` and adds it as a secondary tab to the PageSet.
		"""
		self._log.info('Add secondary tab (%s)' % pageType)
		self.setCursor(Qt.BusyCursor)

		page = self.addPage(pageType, project, pageNumber)

		layout.addWidget(page.widget)
		page.buildPage()
		#page._after_page_selected(initialLoad=True) # MESSES UP THE GUI
		page.widget.signal_command.emit('page_selected', {})
		page._initialLoad()
		self._afterPageAdded(pageSet, page)
		pageSet.currentWidget().page = page
		self._connectSlots(page)

		self.setCursor(Qt.ArrowCursor)

	def addPage(
		    self,
		    entity_type, # type: str
		    project=None, # type: ProjectObject | None
		    pageNumber=0,
		    **entity_page_args
		):
		# type: (...) -> EntityPage
		"""Main method that actually initializes the darn thing.

		Note that the page isn't actually built at this point - that
		happens when page is revealed in QStackLayut by `_doSetPage`, which calls
		page._after_page_selected()
		"""
		# fixme: Only config_page and gridConfig are picked up from `entity_page_args`
		import qshot

		# Some pages make db queries while page is being built, so reconnect
		# first to be on the safe side (probably redundant)
		sqh.replace_sessions(caller='Pagemanager.addPage')

		tm = time.time()
		self._log.debug('Build %s page' % entity_type)

		if isinstance(project, basestring):
			raise TypeError('project')

		if entity_type=='Help':
			import qshot.gui.misc
			page = qshot.gui.misc.HelpPage(self)
			self.pages['Help'] = page
			return page

		if entity_type=='Hours':
			entity_type = 'TaskWorkPivot'

		pageModule = get_page_module(entity_type, project['code'], 'page')

		if pageModule is None:
			# Hmm.., Maybe user is trying to load some page that has been removed?
			# Just fall back to showing default page
			if qshot.DEBUGMODE:
				# Put one of them breakpoints here
				get_page_module(entity_type, project['code'], 'page')

			qshot.RAISE_HELL(
			  'Unknown page module: %s/%s' % (entity_type, project['code'])
			)
			return self.addPage(
			    'Project', CONFIG.default_projects['NO_PROJECT'], pageNumber, **kwargs
			)

		name = '%s/%s-page[%i]' %  (project['code'], entity_type, pageNumber)
		args2 = dict(parent     = self.gui.centralwidget,
			app         = self.app18,
			project     = project,
			app_id      = self._app_id, # deprecating
			config_page = entity_page_args.get('config_page', None),
			gridConfig  = entity_page_args.get('gridConfig'),
			subTab      = False,
			initialView = 'card',
			parentPage  = None,
					 objectName2018 = name)
		page = pageModule.Page(**args2)
		self._allPages.append(page)

		self._log.debug(
		  'Added {0} page in {1:.2f}'.format(entity_type, time.time() - tm)
		)
		return page

	def setPage(
		    self,
		    project, # type: CachedProject|dict
		    page_type, # type: str
		    after_switch_args = None, # type: dict
		    clear = False,
		    caller = '',
		    newStyleCustomPage2017 = False
		):
		# type: (...) -> EntityPage
		"""Set the current page to the specified page type and project.

		Switches the current page to a new page of `page_type` associated with
		`project`. If the page is already selected, it avoids reloading it.
		"""
		# DOC FIXME: More detailed docstring.
		self._log.info(
		  'Set page %s/%s - caller: %s'
		  % (project['code'] if project else None, page_type, caller)
		)
		if newStyleCustomPage2017:
			# This method is an ugly mess, so as a start, we will try to implement a
			# better way of doing standalone one-off pages that are shown in the
			# Pages menu
			args = locals().copy()
			del args['self']
			return self._setPage_newStyleCustomPage2017(**args)

		if page_type == 'Take' and project['code'] not in CONFIG.projects.has_takes:
			# Just set type to Shot if we're switching from a sm to a 3d project
			page_type = 'Shot'

		previous_page     = self.currentPage()                       # type: EntityPage
		standalone_pages  = self.pages['standalone_pages']           # type: list[EntityPage]
		previous_pagetype = getattr(previous_page, 'page_type', '')  # type: str

		args = {k: v for k, v in locals().copy().items() if k not in ('self', 'previous_page')}
		baffa = self._setPage2__pageAlreadySelected(previous_page=previous_page, **args)
		if baffa:
			return baffa
		else:
			return self._setPage_3(previous_page=previous_page, **args)
	_mainPagesSetPage = setPage

	def _setPage2__pageAlreadySelected(self,
	                                   project,           # type: CachedEntity
		  page_type,  # type: str
	                                   previous_page,     # type: EntityPage
	                                   previous_pagetype, # type: str
	                                   standalone_pages,  # type: list[EntityPage]
		  after_switch_args, # type: dict | None
	                                   **swallow):
		def isALreadySelectedYo():
			# dont try to load page if it is already selected
			if previous_page:
				if (previous_pagetype, page_type) == ('Task', 'MyTasks'): # blahhrgggh - probably redundant
					return True
				elif (previous_pagetype in standalone_pages
					  and previous_pagetype == page_type):
					return True
				elif (page_type not in standalone_pages
					  and previous_pagetype == page_type
					  and previous_page.projectname == project['code']):
					return True
			return False

		if isALreadySelectedYo():
			self._log.debug('Page %s/%s already selected' %  (project['code'], page_type))
			if after_switch_args:
				headerWidget = self.parent().parent().gui#.widget
				headerWidget.setActive(False)

				# If a page is supposed to load data after having been built, do that now.
				previous_page._after_page_selected(**after_switch_args)

				headerWidget.setActive(True)
			return previous_page

	# Splitting setPage up into multiple methods while keeping blame
	def _setPage_3(self,
	               project,            # type: CachedEntity
		    page_type,  # type: str
		    after_switch_args,  # type: dict
	               previous_page,      # type: EntityPage
	               previous_pagetype,  # type: str
	               standalone_pages,   # type: list[EntityPage]
		    clear,  # type: bool
		    **swallow
		):
		# If the page type is a standalone page, just emit a signal
		if page_type in self.pages['standalone_pages']:
			self.signal_beforeSwitchPage.emit(page_type, None)
		# Otherwise, emit a signal with the project
		else:
			self.signal_beforeSwitchPage.emit(page_type, project)

		if previous_page:
			previous_page_project = getattr(previous_page, 'projectname', None)
			if previous_pagetype=='Help':
				try:
					self.window().gui._updateProjectButton(project)
				except:
					# fails in Nuke
					pass
			# Don't try to load page if it is already selected
			if previous_pagetype=='Task' and page_type=='MyTasks':# blahhrgggh - probably redundant
				##self._log.debug('same page 0')
				return previous_page
			if previous_pagetype in standalone_pages:
				if previous_pagetype == page_type:
					return previous_page
			elif page_type not in standalone_pages\
			  and (previous_pagetype, previous_page_project) == (page_type, project['code']):
				return previous_page

		if (project
		    and project['code']in ('All', 'qvisten_assets', 'qvisten_characters',
				'assetlib', 'assetlib_demo', 'mayarigs')
		    and page_type not in standalone_pages
		):
			self._log.debug('HACK: only show Asset page on AssetLib')
			page_type = 'Asset'

		if page_type in standalone_pages:
			if not self.pages.get(page_type):
				page = self._addPage(CONFIG.default_projects['NO_PROJECT'], page_type)
			else:
				page = self.pages[page_type]
		else:
			if not self.pages.get(page_type, {}).get(project['code']):
				page = self._addPage(project, page_type)
				if not page:
					return

			page = self.pages[page_type][project['code']]

##		if 'python' in qshot.EXECUTABLE:
##			# huh?
##			headerWidget = self.parent().parent().gui
##			headerWidget.setActive(False)
		self.stackedLayout.currentWidget().hide()
		self.window().repaint()

		if page_type=='Help':
			self.stackedLayout.setCurrentWidget(page)
			if 'python' in qshot.EXECUTABLE:
##				headerWidget.setActive(True)
				if not os.getenv('QSHOT_SQLITE'):
					try:
						defaultPrjDict = qshot.config.projects.default_projects['default']
						defaultProject = self.app18.cache.projects.get(defaultPrjDict['id'])
						self.window().gui._updateProjectButton(defaultProject)
					except Exception as err:
						# Probably default project project found - most likely because
						# we're running with a clean new Qshot with an empty database
						qshot.report_exception()
			return page
		else:
##			try:
##				previous_page.widget.hide()
##				page.PAGESET_HACK.show()
##			except:
##				pass
			self.stackedLayout.setCurrentWidget(page.PAGESET_HACK)

		if clear:
			page._clearPage()
		self.stackedLayout.currentWidget().show()

		page._after_page_selected(**after_switch_args or {})
##		if 'python' in qshot.EXECUTABLE:
##			headerWidget.setActive(True)

		try:
			page.pageGrid.view3().setFocus()
		except:
			pass
		self.signal_switchedPage.emit(page)
		return page

	_pages2017 = {}
	def _setPage_newStyleCustomPage2017(
		    self,
		    project,  # type: ProjectObject
		    page_type,  # type: str
		    after_switch_args = None,  # type: dict | None
		    clear = False,  # type: bool
		    caller = ''
		):
		# type: (...) -> EntityPage
		"""
		Set the current page using the new style for custom standalone pages.

		Handles loading and displaying custom standalone pages that are shown in the Pages menu.
		"""
		#
		"""
		The current setPage method is a mess, so we're gradually changing the
		page loading system. This method is a temporary solution for loading
		custom standalone pages. Currently, this is only implemented for the Api
		Docs page, but we will add lots of funky stuff here soon enough (Nov 2017)"""
		if isinstance(project, basestring):
			projectname = project
		elif project:
			projectname = project['code']
		else:
			projectname = ''
		pageId = (projectname, page_type)

		currentPage = self.currentPage()
		if pageId in self._pages2017:
			if getattr(currentPage, 'pageId', None) == pageId:
				# Page is already displayed; nothing more to do here
				return
			else:
				page = self._pages2017[pageId]
		else:
			### Build page
			##import qshot.core.support as sup
			##module = sup.find_custom_page(project, page_type)
			##page = module.main(parent=self.widget, app=self.app18, project=project)
			##page.pageId = (project, page_type)
			import qshot.gui.custom_pages as cust
			page = cust.buildPage(self.widget, self.app18, page_type, project)
			page.pageId = pageId
			self._pages2017[pageId] = page
			self.stackedLayout.addWidget(page)

		if clear:
			page._clearPage()

		self.stackedLayout.currentWidget().hide()
		self.stackedLayout.setCurrentWidget(page)
		self.stackedLayout.currentWidget().show()
		page._after_page_selected(**after_switch_args or {})
		return page

	def currentPage(self):
		# type: (None) -> EntityPage
		"""Return the currently displayed page."""
		# type: (None) -> EntityPage
		widget = self.stackedLayout.currentWidget()
		if isinstance(widget, PageSet):
			currentTab = widget.currentWidget() # EntityPage_mainWidget
			page = getattr(currentTab, 'page', None)
		else:
			try:
				page = self.stackedLayout.currentWidget().daddy
			except Exception as err:
				page = self.stackedLayout.currentWidget()
		import qshot.gui.pages.entity_page as x

		self._log.nag(str(page))
		return page


class SecondaryTab(QtGui.QWidget):
	"""Represents a secondary tab within a PageSet.

	Emits a signal when shown for the first time to trigger the building of its contents.
	"""
	_log = loggers.getLogger('qshot.gui.BUILD.SecondaryTab')
	secondaryTabShown = QtCore.Signal(object, object)

	def __init__(self, parent, pageType, project):
		# type: (PageSet, str, ProjectObject) -> None
		self._log.debug('Init SecondaryTab %s/%s' % (pageType, project['code']))
		super(SecondaryTab, self).__init__(parent)
		self.pageType = pageType
		self.project = project
		self._built = False
		self.setContentsMargins(0, 0, 0, 0)

	def showEvent(self, event):
		"""Build the tab contents when the tab is shown for the first time."""
		if not self._built:
			self._log.debug('Build SecondaryTab %s/%s' % (self.pageType, self.project['code']))
			lay = QtGui.QVBoxLayout(self)
			lay.setContentsMargins(0, 0, 0, 0)
			self.setLayout(lay)
			self.secondaryTabShown.emit(self, lay)
			self._built = True


class PageSet(QtGui.QTabWidget):
	"""Manages multiple tabs of the same page type within the application.

	Allows users to work with multiple instances of a page type
	simultaneously. Handles adding, removing, and managing tabs, including
	saving and restoring user preferences for tab layouts.
	"""
	_log = loggers.getLogger('qshot.gui.BUILD.PageSet')
	secondaryTabAdded = QtCore.Signal(object, str, object, int, object)

	# signals emitted by each page that need to be passed on to widgets shared by all members of a pageSet
	subPage_go_to_project  = QtCore.Signal(object, bool)
	subPage_command  = QtCore.Signal(str, dict)
	subPage_showDialog  = QtCore.Signal(str)
	subPage_data_loaded  = QtCore.Signal(object)
	subPage_gridSelectionChanged = QtCore.Signal(dict)
	subPage_afterGridSelectionChanged = QtCore.Signal(dict)

	_addTabText = 'New tab'

	def __init__(self, parent, app, pageType, project):
		# type: (PageManager, QshotApp, str, ProjectObject) -> None
		"""Initialize the PageSet with the given page type and project.

		Sets up the tab widget and restores any saved preferences for tabs.
		"""
		super(PageSet, self).__init__(parent)
		self.DICT = self.__dict__
		self._log.debug('Init PageSet (%s/%s)' % (pageType, project['code']))
		self.setObjectName('%s/%s/PageSet' % (project['code'], pageType))
		self.app18 = qshot.connect_app2018(self, app, 'PageSet')
		self.pageType = pageType
		self.project = project
		#self.setTabPosition(QtGui.QTabWidget.West)
		self._tabCount = 0
		self._tabs = []

		self._prefs = self.savedPreferences()

		# nextTabIndex/_nextTabIndex tells us at what number to continue the
		# count when adding new tabs. By default it is 1; once we add the first
		# extra tab, it increases to 2 and so on. The page belonging to the
		# extra tab and all its children will all include this number in their
		# objectNames, so that we can save page preferences for each extra tab
		# separately. Once we start deleting pages, and then adding new ones,
		# we'll just keep increasing the count - to avoid a lot of hassle with
		# how to apply the correct page preferences, which would be the case if
		# we renumbered the remaining tabs once some of them are deleted
		self._nextTabIndex = self._prefs['nextTabIndex']
		self._setStyleSheet()

		# Setup contextMenu
		class TabMenu(QtGui.QMenu):
			renameTab = QtCore.Signal()
			deleteTab = QtCore.Signal()

			def __init__(self, parent):
				super(TabMenu, self).__init__(parent)

				qth.makeAction(self, 'Rename Tab', self.renameTab)
				qth.makeAction(self, 'Delete Tab', self.deleteTab)

		bar = self.tabBar()
		isinstance(bar, QtGui.QTabBar)
		bar.setContextMenuPolicy(Qt.CustomContextMenu)
		bar.customContextMenuRequested.connect(self.contextMenu)
		self._contextMenu = TabMenu(self)
		self._contextMenu.renameTab.connect(self.renameTab)
		self._contextMenu.deleteTab.connect(self.deleteTab)

	def _addFirstTab(self, widget, title):
		# type: (QtGui.QWidget, str) -> None
		"""Add the first tab to the PageSet and restore any saved preferences."""
		self._log.debug("Add first '%s' tab (%s/%s) - "
		  % (title, self.pageType, self.project['code']))

		objectName = self.tabObjectName(0)
		title = self._fixStupidTabNames(title)
		super(PageSet, self).addTab(widget, title)
		self._tabs.append({
		  'persistentIndex': 0,
		  'objectName': objectName,  # Don't need this, just for debug
		  'title': title
		})
		widget.setObjectName(objectName)

		# This is a bit clunky and roundabout, as this multi-tab functionality
		# has just been quickly glued on top of the existing system:
		# PageManager passes the *first* page, so we need to actually add that
		# tab before we can add the extra tabs specified in prefs.
		self.applyPreferences(restoreTabs=True, restoreTabSelection=False)

		# Create the NEXT available tab with 'Add Tab' text
		self._addLastTab()

		if RESTORE_TAB_SELECTION:
			# Finally, restore tab selection to saved prefs. Again, this is
			# clunky as hell, but that's what happens when you glue new stuff
			# on top of old evil stuff
			self.applyPreferences(restoreTabs=False, restoreTabSelection=True)

	def _addNewTab(self, tabWidget, layout):
		# type: (SecondaryTab, QtGui.QLayout) -> None
		# The *next* tab - an instance of ``SecondaryTab`` - already exists, but
		"""Add a new tab when the 'Add Tab' placeholder is activated.

		Initializes the new tab and emits signals to build its contents.
		"""
		self._log.debug("Add secondary page (%s/%s) - no. %i"
		  % (self.pageType, self.project['code'], 666))

		self._nextTabIndex += 1
		self._tabs.append({
		  'hello': 'k30i320i2',
		  'persistentIndex': self._nextTabIndex,
		  'title': self.tabTitle(self._nextTabIndex+1),
		  'objectName': self.tabObjectName(self._nextTabIndex), # not need this, but debug
		})
		self.setTabText(self.count()-1,
		  self._fixStupidTabNames(self._tabs[-1]['title']))
		tabWidget.setObjectName(self._tabs[-1]['objectName'])

		for i in range2(self.count()):
			self.setTabIcon(i, QtGui.QIcon())

		# Create the NEXT available tab with 'Add Tab' text
		self._addLastTab()

		# Call processEvents so that gui redraws with the empty new tab active
		# before we build it, to show the user that stuff is happening
		QtGui.QApplication.processEvents()

		# Emit ``secondaryTabAdded``, which will make PageManager build it.
		self.secondaryTabAdded.emit(
		  self, self.pageType, self.project, self._nextTabIndex, layout
		)

		self._setStyleSheet()

	def _addLastTab(self):
		"""Add the 'New tab' placeholder tab at the end of the tab bar."""
		# Create the NEXT available tab. Again, it is an empty widget with just
		# clicks it - at which point this metyhod gets called again.
		nextTab = SecondaryTab(self, self.pageType, self.project)
		nextTab.secondaryTabShown.connect(self._addNewTab)
		super(PageSet, self).addTab(nextTab, self._addTabText)
		for i in range2(self.count()):
			self.setTabIcon(i, qicons.gui.transparent.QIcon)
		##self.setTabIcon(self.count()-1,
		##  qicons.Icon(qicons._ROOT, 'applications/subversion/added12.png').QIcon)
		##self.setTabIcon(self.count()-1,
		##  qicons.Icon(qicons._ROOT, 'icons/actions/add-27107_640.png').QIcon)
		##
		self.setTabIcon(self.count()-1, ima.icon2('plus'))

	def _buildSavedTab(self, tabWidget, layout, index):
		# type: (SecondaryTab, QtGui.QLayout, int) -> None
		"""Build a tab from saved preferences during initialization."""
		self.repaint()
		# self._nextTabIndex += 1 NO! it's already built!
		self.secondaryTabAdded.emit(self, self.pageType, self.project, index, layout)
		self._setStyleSheet()

	def contextMenu(self, position):
		"""Show the context menu for tab operations (rename, delete)."""
		self._log.debug('')
		self._tabUnderMouse = self.tabBar().tabAt(position)
		if self._tabUnderMouse > 0 and self._tabUnderMouse < len(self._tabs):
			globalPosition = self.mapToGlobal(position)
			self._contextMenu.exec_(globalPosition)

	def renameTab(self):
		"""Rename the tab at the context menu's selected position."""
		idx = self._tabUnderMouse
		name, ok = QtGui.QInputDialog.getText(
		  self, 'Tab Name', "Rename tab '%s'" % self._tabs[idx]['title']
		)
		if ok:
			print('Rename tab %i (%s>%s) ' % (idx, self._tabs[idx]['title'], name))
			self.setTabText(idx, name)
			self._tabs[idx]['title'] = name

	def deleteTab(self):
		"""Delete the tab at the context menu's selected position after confirmation."""
		idx = self._tabUnderMouse
		reply = QtGui.QMessageBox.question(self, 'Remove tab',
		  ("Are you sure you want to remove the tab '%s'" % self._tabs[idx]['title']),
		  QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		  QtGui.QMessageBox.Yes
		)
		if reply == QtGui.QMessageBox.Yes:
			self.removeTab(idx)
			print('Delete tab %i (%s) ' % (idx, self._tabs[idx]['title']))
			self._tabs.pop(idx)

	def _setStyleSheet(self):
		if qshot._GUI_STYLE != 'light':
			qss = qtstyle.STYLESHEET.DARK_TABS.replace(
			  '/*xxx*/ border-bottom:', '/*xxx*/ border-right:'
			)
			self.setStyleSheet(qss)

	def savedPreferences(self):
		# type: (None) -> dict
		"""Retrieve saved preferences for this PageSet."""
		prefs = self.app18.preferences2018.get(self.objectName(), None)
		if not prefs:
			prefs = {'nextTabIndex': 0, 'tabs': []}
		_PREFSLOG.debug(
		  'SAVED PREFS: %i/%s'
		  % (prefs['nextTabIndex'], ','.join([t['title'] for t in prefs['tabs']]))
		)
		return prefs

	def mainPageGetPreferences(self):
		# type: (None) -> dict
		"""Return the current preferences for this PageSet, including tab states."""
		tabs = []
		for t in self._tabs:
			tabs.append({
			  'persistentIndex': t['persistentIndex'],
			  'objectName': t['objectName'],
			  'title': t['title'],
			})
		prefs = {
		  'tabs': tabs,
		  'nextTabIndex': self._nextTabIndex,
		  'selectedTabIndex': self.currentIndex(),
		}
		_PREFSLOG.info(
		  'SAVED PREFS: %i/%s'
		  % (prefs['nextTabIndex'], ','.join([t['title'] for t in prefs['tabs']]))
		)
		return prefs

	def applyPreferences(self, restoreTabs=True, restoreTabSelection=False):
		"""Apply saved preferences to restore tabs and tab selection."""
		prefs = self._prefs
		if (
			restoreTabs
			and prefs and len(prefs['tabs']) > 1
			and not restoreTabSelection
			):
			for tabEntry in prefs['tabs'][1:]:
				index = tabEntry['persistentIndex']
				_PREFSLOG.debug('Add tab %i' % index)

				tab = SecondaryTab(self, self.pageType, self.project)

				# Once the tab is shown we send some signals around and eventually
				# emit `secondaryTabAdded`, which in turne make PageManager build the
				# actual contents of the tab. Each tab's persistentIndex is really
				# bloody important, as that will ensure that the correct set of
				# preferences are saved and applied to the orrect tab
				tab.secondaryTabShown.connect(
				  lambda tabw, lay, idx=index: self._buildSavedTab(tabw, lay, idx)
				)

				objectName = self.tabObjectName(index)
				if objectName != tabEntry['objectName']:
					qshot.RAISE_HELL('persistent objectName')

				self._tabs.append({
				  'persistentIndex': index,
				  'title': tabEntry['title'],
				  'objectName': tabEntry['objectName'],  # debug only
				})

				super(PageSet, self).addTab(tab, tabEntry['title'])

				tab.setObjectName(objectName)
				self.setTabText(
				  self.count() - 1, self._fixStupidTabNames(tabEntry['title'])
				)
				self.setTabIcon(self.count() - 1, QtGui.QIcon())

			self._setStyleSheet()

		elif restoreTabSelection:
			if not RESTORE_TAB_SELECTION:
				# This has a lot of issues and may cause crashing, so not doing this yet...
				qshot.RAISE_HELL('Shouldnt have made it here')
			index = prefs.get('selectedTabIndex')
			if index is not None:
				self.setCurrentIndex(index)

	def tabTitle(self, index=None):
		# type: (int) -> str
		"""Return the title for a tab given its index."""
		pageType = 	self._fixStupidTabNames(self.pageType.capitalize())
		title = ' %ss %i ' % (pageType, index)
		return self._fixStupidTabNames(title)

	def _fixStupidTabNames(self, title):
		# type: (str) -> str
		"""Normalize and correct tab titles for consistency."""
		#
		"""The following was way more hassle than it's worth, cause we need to deal
		with compatibility with older names that have already been saved to
		prefs

		def _fixStupidTabNames(self, title):
			from qshot.sql.model import TABLES
			splat = title.split(' ')
			if ' ' in title:
				if all([x.isdigit() for x in splat[-1].strip()]):
					name = ' '.join(splat[:-1])
					num = splat[-1]
				else:
					name = title
					num = ''

			if name[:-1] in TABLES.keys() and name[-1]=='s':
				name = name[:-1]

			if name in TABLES.keys():
				try:
					name = qshot.api._base.verbose_name(title, plural=True)
				except:
					name = qshot.lib.helpers.str_plural(name)

				if num:
					return '%s %s' % (name, num)
			for stupid, nice in [
				...

			try:
				title = qshot.api._base.verbose_name(title, plural=True)
			except:
				title = qshot.lib.helpers.str_plural
		"""
		if title.endswith('ss'):
			title = title[:-1]
		for stupid, nice in [
			('Deadjob', 'Render Jobs'),
			('Assetfile', 'Gallery'),
			('Mytask', 'Tasks'),
			('Taskgroupdefault', 'Nfi Accounts'),
			('Taskworkpivot', 'Time Logs'),
			('Hourss', 'Hours'),
			('Taskwork', 'Time Logs'),
			('Taskgroup', 'Activities'),
			('TaskGroupDefault', 'Nfi Accounts'),
##			('Overview', 'Overview'),
			('Cutlist', 'Editorial'),
			('Columnschema', 'Custom Columns'),
			('SmLightSetup', 'Light Setup'),
			('Department', 'Teams')
		]:
			if stupid+'s' in title:
				title = title.replace(stupid+'s', nice)
			elif stupid in title:
				title = title.replace(stupid+'s', nice)

		if title.endswith('ss'):
			title = title[:-1]
		if title.endswith('ss '):
			title = title[:-2]
		for whatAmess in ('Overviews', ):
			title = title.replace(whatAmess, whatAmess[:-1])
		return title

	def tabObjectName(self, index):
		# type: (int) -> str
		"""Generate a unique object name for a tab based on its index."""
		return '{project[code]}/{pageType}/tab[{i}]'.format(i=index, **self.__dict__)

	def currentPage(self):
		# type: (None) -> EntityPage
		"""Return the current page in the PageSet."""
		return self.currentWidget().daddy

	def connectPageSignals(self, page):
		# type: (EntityPage) -> None
		"""Connect the signals from a page to the PageSet's signals."""
		page.widget.signal_go_to_project.connect(self.subPage_go_to_project)
		page.widget.signal_command.connect(self.subPage_command)
		page.widget.signal_showDialog.connect(self.subPage_showDialog)
		page.widget.signal_data_loaded.connect(self.subPage_data_loaded)
		page.widget.signal_gridSelectionChanged.connect(
		  self.subPage_gridSelectionChanged
		)
		page.widget.signal_afterGridSelectionChanged.connect(
		  self.subPage_afterGridSelectionChanged
		)


class DialogManager(QtCore.QObject):
	"""ABANDONED!
	Build dialogs parented to the Qshot window and manage visibility.
	Dialogs are linked to project and/or pages. When switching to another
	project (or page), dialogs belonging to other projects are hidden - and then
	they are restored one the user goes back to that dialog's project/page.
	"""
	_perPageVisibility = {
	  'setSails': ['Shot']
	}
	def __init__(self, window):
		super(DialogManager, self).__init__(window)
		self.window = window
		self.dialogs = {
		  'setSails': {}
		}

	def showPanel(self, what, page):
		"""Create given dialog, or show it if it has already been built"""
		pageType, project = page.pageType, page.project
		key = (project['id'], pageType)
		if self.dialogs[what].get(key) is not None:
			dialog = self.dialogs[what][key]['dialog']
		else:
			func = getattr(self, what)
			dialog = func(page)
			self.dialogs[what][key] = {'dialog': dialog, 'visible': True}
		dialog.show()

	def setDialogVisibility(self, pageType, project):
		"""
		Hide all dialogs belonging to different project than the currently active
		one, and restore visibility of dialogs that were visible last time this
		project was active
		"""
		if project is None:
			for dialogs in self.dialogs.values():
				for entry in dialogs.values():
					entry['dialog'].hide()
		else:
			for what, dialogs in self.dialogs.items():
				for (projectId, x), entry in dialogs.items():
					if isdeleted(entry['dialog']):
						entry['dialog'] = None
						continue
					elif entry['dialog'] is None:
						continue

					if projectId == project['id'] and entry['visible']:
						perPageSetting = self._perPageVisibility.get(what, {})
						# if perPageSetting:
						hide = pageType not in perPageSetting
						if hide:
							# Store current visibility, so that dialogs are restored corrrectly
							entry['visible'] = entry['dialog'].isVisible()
							entry['dialog'].hide()
						else:
							entry['dialog'].setVisible(entry['visible'])
							##	else:
							##		entry['dialog'].show()
					else:
						# Store current visibility, so that dialogs are restored corrrectly
						entry['visible'] = entry['dialog'].isVisible()
						entry['dialog'].hide()

	def setSails(self, page):
		import qshot.projects.sabeltann as sabeltann
		return sabeltann.showSetSailsWindow(self.window, page.PAGESET_HACK)
