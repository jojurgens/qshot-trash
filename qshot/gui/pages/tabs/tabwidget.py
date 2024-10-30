from __future__ import print_function, absolute_import
import time
import warnings

from qshot import loggers
import qshot.qt
from qshot.qt import QtCore, QtGui
import qshot.qt.widgets.tabwidget
import qshot.icons2 as qicons
from qshot.lib.qdebug import typecheck
import qshot.qt.spyder.icon_manager as ima
from qshot.core import _timing

from .circlejerk import *

class LazyWidget(QtGui.QWidget):
	signal_lazyWidgetBuilt = QtCore.Signal(object, str, str, object, object) # tabWidget tabName, tabLabel, lazyWidget, tab
	_log = loggers.getLogger(__name__+'.LazyWidget')

	def __init__(
		    self,
		    parent, # type: QtGui.QWidget | qshot.gui.pages._stuff.EntityPage_mainWidget
		    build_method, # type: callable
		    tabName_tabLabel = ''
		):
		super(LazyWidget, self).__init__(parent, objectName=tabName_tabLabel[0])
		self._built = False
		self._build_method = build_method
		self._tabName_tabLabel = tabName_tabLabel
		self.content = None

	def showEvent(self, event):
		self._log.nag('')
		if not self._built and self.isVisibleEnough():
			self._log.nag('showEvent - call build...')
			self.build()
		else:
			self._log.nag('')
		try:
			super(LazyWidget, self).showEvent(event)
		except TypeError as err:
			warnings.warn(repr(err))
			self._log.debug(repr(err))

	def isVisibleEnough(self, minimumSize=100):
		if not self.isVisible():
			return False
		return (self.width() > minimumSize and self.height() > minimumSize) # (self.width(), self.height(), minimumSize)

	def resizeEvent(self, event):
		super(LazyWidget, self).resizeEvent(event)
		if self.isVisibleEnough() and not self._built:
			self.build()

	def build(self):
		tm = time.time()
		if not self._built:
			self._log.debug('Execute LazyWidget.build()')
			tm = time.time()

			# Set self._built to True BEFORE actually building the tab, so tat we
			# don't get an ifinite loop when build fails
			self._built = True
			self.child_widget = self._build_method()

			layout = QtGui.QVBoxLayout(self)
			self.setContentsMargins(SPACE,SPACE,SPACE,SPACE)
			layout.setContentsMargins(SPACE,SPACE,SPACE,SPACE)
			if isinstance(self.child_widget, QtGui.QWidget):
				layout.addWidget(self.child_widget)
			else:
				# Damnit fail on Candidate form. Dont make any further
				# changes to see how it works out
				layout.addWidget(self.child_widget.widget)

			self._log.debug(
				'Built lazy tab: %s in %.3f sec' % (
					self.child_widget.__class__.__name__, time.time()-tm
				))

			_timing.MAIN_TIMING['subTabs'].setdefault(self._tabName_tabLabel[0], [])
			_timing.MAIN_TIMING['subTabs'][self._tabName_tabLabel[0]].append(time.time()-tm)

			# Emit tabWidget tabName, tabLabel, lazyWidget, tab
			# Picked up by Page.subTabBuilt2018()
			tabWidget = self.parent().parent().parent()
			self.signal_lazyWidgetBuilt.emit(
				tabWidget, self._tabName_tabLabel[0],  self._tabName_tabLabel[1],
				self, self.child_widget
			)
			self._log.debug('LazyWidget.build done')
		return self.child_widget


#class EntityTabWidget(tearoff.TearOffableTabWidget):
class EntityTabWidget(qshot.qt.widgets.tabwidget.FunkyTabWidget):
	# The TabWidget used to be a SplitTabWidget. It never worked all that great,
	# and having tearoff tab functionality might be better in any case.
	# Also, getting save/restore state to work with it is a lot of hassle

	"""Instanced by EntityPage_Gui._buildSubTabs(), EntityPage_Gui._buildRightPane()"""
	signal_subTabSelectionChanged = QtCore.Signal(object, object, object, list) # @d939 Subtab change NotePanel etc
	signal_subTabs_lazyWidgetBuilt = QtCore.Signal(object, str, str, object, object)

	signal_subtab_to_parent_2019 = QtCore.Signal(str, dict)
	"""Emits TabWidget, code, label, LazyWidget, Widget"""

	if 0:
		# navigation helpers
		from ..entity_page_gui import EntityPage_Gui
		EntityPage_Gui._buildSubTabs
	_log = loggers.getLogger(__name__+'.EntityTabWidget')

	def __init__(
		    self,
		    parent,                      # type: QtGui.QWidget | qshot.gui.pages._stuff.EntityPage_mainWidget
		    APPX,                        # type: qshot.core.Application
		    SUBTAB_ARGS,                 # type: dict
		    HACK_SHIT_daddy_Page = None, # type: qshot.gui.pages.entity_page.EntityPage
		    tabConfig = None,            # type: dict | None
		    side = 'bottom',
		    lazy = False,
		    parentSplitter = None,       # type: qshot.qt.widgets.stateful2.StatefulSplitter | None
			enableTearoff = False,
			tearOffCallback = None,      # type: callable | None
			restoreCallback = None,      # type: callable | None
		    **kwargs
		):
		self._log.nag('Build EntityTabWidget')
		typecheck(tabConfig, dict, False)
		typecheck(side, str, True)
		typecheck(tabConfig, dict, False)

		self._DICT = self.__dict__
		self.config_page = SUBTAB_ARGS.pop('config_page')
		self._side = side

		objectName = self.config_page['objectName2018'] + '/SubTabs-%s' % side
		super(EntityTabWidget, self).__init__(
			parent, APPX, objectName, parentSplitter,
			enableTearoff = enableTearoff,
			tearOffCallback = tearOffCallback,
			restoreCallback = restoreCallback
		)

		self.tabBar().setObjectName('EntityTabs-tabBar')
		self.setDocumentMode(True)

		self.HACK_SHIT_daddy_Page = HACK_SHIT_daddy_Page
		self.SUBTAB_ARGS = SUBTAB_ARGS
		page_type = SUBTAB_ARGS['page_type']

		self.parentPageType = page_type
		self.current_sequence = ''
		self.tabs = {}
		self.lazyTabs = {}

		# store the arguments to each call to self.loadVisibleTabs(), so that we can
		# auto load the correct content whenever user changes tab
		self._lastLoadArgs = {}

		cnf = HACK_SHIT_daddy_Page.config_global
		cnf = cnf.get('widgets',{}).get(self.objectName())

		if tabConfig is not None:
			qshot.RAISE_HELL('tabConfig is not None')
		self._tabConfig = None
		self.tabConfig(side)

		if not lazy:
			self._doBuild()
		self.currentChanged.connect(self._currentTabChanged)

	@qshot.catch_errors
	def _doBuild(self):
		self._buidLazyTabs()

		# Sett current tab now that they have been added
		self.restoreStateSettingsHoHey()

		# @d939 Subtab change NotePanel etc
		# This will need fixing
		for tab in self.tabs.values():
			if hasattr(tab, 'signal_subTabSelectionChanged'):
				qshot.RAISE_HELL("tab.signal_subTabSelectionChanged.connect(self.signal_subTabSelectionChanged)")
		self.setContentsMargins(0,0,0,0)
		self.setDocumentMode(True) ##self.setFrameStyle(QtGui.QFrame.NoFrame)

	def tabConfig(self, side='bottom'):
		# type: (str) -> tabconfig.TabConfig
		if not self._tabConfig:
			from . import tabconfig # avoid circular import
			self._tabConfig = tabconfig.TabConfig(self)
			if side=='bottom':
				self._tabConfig.addBottomTabs()
			else:
				self._tabConfig.addRightTabs()
		return self._tabConfig

	def _buidLazyTabs(self):
		tabs = self._tabConfig.tabs['bottom']
		for code, function_or_config in tabs:
			if isinstance(function_or_config, dict):
				config = function_or_config
				config = config.copy()
				self.addLazyTab(
					class_        = config.pop('class'),
					tabname       = config.get('code', code),
					label         = config.get('title', config.get('name', config.get('code', code))),
					icon          = config.get('icon'),
					trf_pageType  = config.get('trf_pageType', config.get('code', code)),
					trf_tabConfig = config.get('trf_tabConfig'),
				)
				allow  = [
					'trf_pageType', 'code', 'icon', 'title', 'trf_tabConfig','trf_hello'
				]
				fail = []
				for k in config.keys():
					if k not in allow:
						fail.append(k)
				if fail:
					warnings.warn('Unknown tab args: '+', '.join(fail))
			else:
				function_or_config()

	def addLazyTab(
		    self,
		    class_, # type: Class
		    tabname, # type: str
		    label, # type: str
		    icon, # type: str | QtGui.QIcon
		    trf_pageType='',
		    **kwargs
		):
		if not trf_pageType:
			return
		self._log.nag("%s tabname:'%s'" % (class_, tabname))
		#self._log.debug("%s tabname:'%s'" % (str(class_).split("'")[1], tabname))
		if not tabname.startswith(TABNAMES.prefix):
			warnings.warn('tabname prefix: %s on %s' % (tabname, class_))
		# ---------------------------------------------------------------------
		def build_method():
			self._log.debug('#837823 Lazy build subtab - %s/%s' % (class_.__name__, tabname))
			from . import tabpanels

			if getattr(class_, '_tabRefactor', False):
				tabpanels.GalleryPanel
				tabpanels.PagePanel.__init__
				ARGS = {
				    'parent':              self,
				    'app':                 self.app18,
				    'trf_pageType':        trf_pageType or getattr(class_, 'trf_pageType'),
				    'trf_parentPage':      self.HACK_SHIT_daddy_Page,
				    'trf_objectName':      self.objectName()+'/'+tabname,
				    'trf_initialView':     kwargs.pop('trf_initialView', 'boxView'),
				    'trf_sortBy':          kwargs.pop('trf_sortBy', {}),
				    'trf_hello':           kwargs.pop('trf_hello', ''),
				    'trf_gridConfig':      kwargs.pop('trf_gridConfig', {}),
				    'trf_tabConfig':       kwargs.pop('trf_tabConfig', {}),
				    'trf_defaultGrouping': kwargs.pop('trf_defaultGrouping', {})
				}
				tab = class_(**ARGS)
				##qshot.config._set_tooltip(tab, ARGS, pprint_=True)
			else:
				tab = class_(self, self.app18, config_page=self.config_page, **kwargs)
				##debugData = dict([(k, getattr(self, k, None))
				##                  for k in ['app', 'trf_pageType', 'trf_parentPage',
				##                            'trf_objectName', 'trf_initialView', 'trf_sortBy',
				##                            'trf_hello', 'trf_gridConfig', 'trf_tabConfig',
				##                            'trf_defaultGrouping']])
				##debugData.update(kwargs)
				##qshot.config._set_tooltip(tab, debugData, pprint_=True)

			##if hasattr(tab, 'signal_subtab_to_parent_2019'):
			##	tab.signal_subtab_to_parent_2019.connect(
			##		lambda *x: self.signal_subtab_to_parent_2019.emit(*x))
			##else:
			##	warnings.warn('%s has no signal_subtab_to_parent_2019')
			self.tabs[tabname] = tab
			self._log.debug('#837823 Lazy build subtab DONE - %s/%s' % (class_.__name__, tabname))
			return tab
		# ---------------------------------------------------------------------

		self._log.debug('#837823 Build LazyWidget - %s/%s' % (class_, tabname))
		lazyWidget = LazyWidget(self, build_method, (tabname, label))
		lazyWidget.signal_lazyWidgetBuilt.connect(lambda *x: self.subTabBuilt2018(*x))

		if isinstance(class_, str):
			modulename, classname = class_.rsplit('.',1)
			import importlib
			module = importlib.import_module(modulename)
			class_ = getattr(module, classname)

		if isinstance(icon, str):
			icon = qicons.iconFromString(icon).QIcon
		if icon is None:
			icon = ima.icon2('info-circle')

		self.addTab(lazyWidget, icon, label)
		self.tabs[tabname] = lazyWidget
		self.lazyTabs[tabname] = lazyWidget

	def subTabBuilt2018(
		    self,
		    tabLayout, # type: qshot.gui.pages.page_layout._Widget
		    tabName, # type: str
		    tabLabel, # type: str
		    lazyWidget, # type: LazyWidget
		    tabWidget # type: qshot.gui.pages.tabs.tabpanels.PagePanel
		):
		"""
		**signal_subTabs_lazyWidgetBuilt** is emitted by TabWidget and picked up
		by ``EntityPage_Gui``, which passes it on to ``Page._onSubTabSelectionChanged()``.

		**signal_subTabSelectionChanged** is emitted by each subtab when
		``View.signal_afterGridSelectionChanged`` is emitted. It is re-emitted
		by EntityTabWidget and picked up by ``Page._onSubTabSelectionChanged()``.

		**signal_subtab_to_parent_2019** - I don't remember exactly - I think
		it's an old hack used by ExplorerWidget and qload.overrides.
		Let's all have another look at that later.

		2022-08 Are you gonna have a look at this soon?
		"""
		self._log.nag('Built subtab %s: %s' % (tabName, tabWidget))
		self.signal_subTabs_lazyWidgetBuilt.emit(
		    tabLayout, tabName, tabLabel, lazyWidget, tabWidget)

		if hasattr(tabWidget, 'signal_subTabSelectionChanged'):
			tabWidget.signal_subTabSelectionChanged.connect(
			    lambda *x: self.signal_subTabSelectionChanged.emit(*x))

		if hasattr(tabWidget, 'signal_subtab_to_parent_2019'):
			tabWidget.signal_subtab_to_parent_2019.connect(
			    lambda *x: self.signal_subtab_to_parent_2019.emit(*x))
		##else: qshot.RAISE_HELL('%s has no signal_subtab_to_parent_2019' % tabName)

		# Getting tab to load after build was quite tricky, as we get different
		# behavior when clicking tab and when resizing parent splitter widget.
		# The solution is to just call loadVisibleTabs, forcing it to load the
		# current tabWidget even though it's not visible yet.
		self.loadVisibleTabs(tabPanel=tabWidget, **self._lastLoadArgs)

	def visibleTabs(self):
		tabs =  []
		for t in self.tabs.values():
			if t.isVisible() and not isinstance(t, LazyWidget):
				if self._side=='bottom' and t.height() > 50:
					tabs.append(t)
				elif self._side=='right' and t.width() > 50:
					tabs.append(t)
		return tabs

	def mainShitWidget(self):
		qshot.RAISE_HELL('mainShitWidget')
		tabs = self.visibleTabs()
		if tabs:
			return tabs[0].mainShitWidget()
		else:
			qshot.RAISE_HELL('SubTabs found no mainShitWidget')

	def clearTabs(self):
		self._log.nag('Clear subtabs on %s' % self.objectName())
		for tab in self.tabs.values():
			if not isinstance(tab, LazyWidget):
				# _lastLoadArgs helps us avoid fetching the same data over and over
				# again - for example when user clicks a row that is already selected.
				# This neds to be cleared, or subtabs won't be reloaded with the same
				# entity as before if user deselects and then reselects the same row
				tab._lastLoadArgs = {}
				if hasattr(tab, 'clearForm'):
					tab.clearForm()
				else:
					tab.clear()

	def _currentTabChanged(self, *x):
		if self._lastLoadArgs:
			self.loadVisibleTabs(**self._lastLoadArgs)

	# Getting the panels to load when first shown was a bit tricky, as things
	# depend on whether user clicked tab, resized splitter widget, etc.
	# Be careful if you edit resizeEvent, _splitTabCurrentChanged, subTabBuilt2018
	# and loadVisibleTabs
	def resizeEvent(self, event):
		super(EntityTabWidget, self).resizeEvent(event)
		if self.width() > 100 or self.height() > 100:
			self.loadVisibleTabs(**self._lastLoadArgs)

	def loadVisibleTabs(
		    self,
		    data = None, # type: list[dict]
		    tabPanel = None, # type: qshot.gui.pages.tabs.tabpanels.PagePanel
		    #passPageWholeWay = None,
		    **deprecated_args
		):
		self._lastLoadArgs = {'data': data}
		if deprecated_args:
			qshot.RAISE_HELL('Deprecated args passed to EntityTabWidget.loadVisibleTabs(): %s'
			                 % (deprecated_args))

		visibleTabs = self.visibleTabs()
		if not visibleTabs:
			if tabPanel:
				# We need to load panels when they have just been built, even
				# though they're not visible yet. This is enforced by passing
				# the tabPanel in question from subTabBuilt2018
				visibleTabs = [tabPanel]
			else:
				self._log.nag('No visible tabs. Abort loading %s subtabs' % self._side)
				return
		elif tabPanel and tabPanel not in visibleTabs:
			visibleTabs.append(tabPanel)

		if not data:
			for tab in visibleTabs:
				if hasattr(tab, 'content') and hasattr(tab.content, 'clear'):
					tab.content.clear()
			self._log.nag('No data; abort EntityTabWidget.load')
			return

		if LOAD_FIRST: # Load only the first selected entity - dbconfig
			loadData = [data[0]]
		elif LOAD_LAST:
			loadData = [data[-1]]
		else:
			loadData = data
		allData = data

		def DO_LOAD(func, **kwargs):
			# Just route calls to various tab load methods through here so
			# we can set breakpoints in one place
			try:
				func(**kwargs)
			except TypeError:
				# figure out later (Asset/Note panel)
				kwargs.pop('passPageWholeWay', None)
				try:
					func(secretArg='strutsetryne', **kwargs)
				except Exception as err:
					func(**kwargs)

				self._log.warn('ERROR 2020: page to subtab argument')

		for tab in visibleTabs:
			# Avoid loading tab when it is already loaded. This usually happens
			# if user clicks a row that is already selected
			sameShit = False
			try:
				sameShit = self._lastLoadArgs == getattr(tab, '_lastLoadArgs', None)
			except:
				# infinite recurse on some qpath thing
				print('loadVisibleTabs infinite recurse error')

			if sameShit: # and not force
				self._log.nag('tabPanel already loaded with current data, skipping')
				continue

			tab._lastLoadArgs = self._lastLoadArgs
			page_type = self.SUBTAB_ARGS['page_type']
			try:
				self._log.debug(
					u'loadVisibleTabs for {entity_type}/{code} (id: {id}) - len(data)={0}'
					.format(len(data), **data[0])
				)
			except:
				self._log.debug('loadVisibleTabs')

			if TABNAMES.explore in tab.objectName() or TABNAMES.explore2 in tab.objectName() :
				DO_LOAD(tab.loadPanel, page_type=page_type, what='', parentPageData=data)

			elif page_type=='Task' and tab.objectName()=='Version':
				# Task > Version
				steps    = list(set([d['step'] for d in loadData]))
				shot_ids = list(set([d['shot_id'] for d in loadData]))
				# light and render step not separate (yet)
				if 'render' in steps and 'light' not in steps: # light/render step mess
					steps.append('light')
				if 'light' in steps and 'render' not in steps: # light/render step mess
					steps.append('render')

				filters = {'conditions': {
				    'conditions': [
				        ['shot_id', 'is', shot_ids],
				        ['step', 'is', steps]],
				    'operator': 'and'}}

				DO_LOAD(tab.content.loadManager.gigaLoad,
				    filters=filters, clear=False, caller='EntityTabWidget')
			else:
				if hasattr(tab, 'loadForm'):
					DO_LOAD(tab.loadForm, rows=allData)
				else:
					#if passPageWholeWay:
					#	qshot.RAISE_HELL('passPageWholeWay')
					#	DO_LOAD(tab.loadPanel, parentPageData=allData, passPageWholeWay=passPageWholeWay)
					#else:
					DO_LOAD(tab.loadPanel, parentPageData=allData)

	def setDefaultSize(self, width, height):
		self._log('Set default size: %s/%s' % (width, height))
		if width:
			self.setMinimumWidth(width)
			self.setMaximumWidth(width)
		else:
			self.setMinimumWidth(0)
			self.setMaximumWidth(0)

		if height:
			self.setMinimumHeight(height)
			self.setMaximumHeight(height)
		else:
			self.setMinimumHeight(16777215)
			self.setMaximumHeight(16777215)

	def setEnabled(self, state=True):
		return
		for tab in self.tabs.values():
			tab.setEnabled(state)
			tab.setStyleSheet('background-color:green')

	def setDisabled(self, state=True):
		return
		for tab in self.tabs.values():
			tab.setDisabled(state)
			tab.setStyleSheet('background-color:red')
