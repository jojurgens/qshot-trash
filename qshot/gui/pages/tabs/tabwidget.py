from __future__ import print_function
import os, time
import warnings
import qshot.qt
from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
from qshot.lib.qdebug import typecheck

from .circlejerk import *
from .circlejerk import __LazyWidgetBase, __EntityTabWidgetBase, _SPLITTABWIDGET

from qshot import loggers

AVOID_DOUBLELOAD = True

class LazyWidget(__LazyWidgetBase):
	signal_lazyWidgetBuilt = QtCore.Signal(object, str, str, object, object) # tabWidget tabName, tabLabel, lazyWidget, tab
	_log = loggers.getLogger(__name__+'.LazyWidget')

	def __init__(self, parent, build_method, tabName_tabLabel=''):#, widget_class_, **build_arguments):
		super(LazyWidget, self).__init__(parent, objectName=tabName_tabLabel[0])
		self._log.debug('Init LazyWidget - build_method:%s, name: %s' % (build_method, tabName_tabLabel))
		self._built = False
		self._build_method = build_method
		self._tabName_tabLabel = tabName_tabLabel
		self.content = None

	def showEvent(self, event):
		self._log.debug('')
		if not self._built and self.isVisibleEnough():
			self.build()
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
			self._log.debug('LazyWidget.build')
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

			msg = ('Bult lazy tab: %s in %.3f sec'
			       % (self.child_widget.__class__.__name__, time.time()-tm))
			self._log.debug(msg)

			loggers.MAIN_TIMING['subTabs'].setdefault(self._tabName_tabLabel[0], [])
			loggers.MAIN_TIMING['subTabs'][self._tabName_tabLabel[0]].append(time.time()-tm)

			# Emit tabWidget tabName, tabLabel, lazyWidget, tab
			# Picked up by Page.subTabBuilt2018()
			tabWidget = self.parent().parent().parent()
			#assert isinstance(tabWidget, EntityTabWidget) not in Maya
			self.signal_lazyWidgetBuilt.emit(tabWidget,
			                                 self._tabName_tabLabel[0],
			                                 self._tabName_tabLabel[1],
						                     self, self.child_widget)
			self._log.debug('LazyWidget.build done')
		return self.child_widget


class EntityTabWidget(__EntityTabWidgetBase):
	"""Instanced by EntityPage_Gui._buildSubTabs(), EntityPage_Gui._buildRightPane()"""
	signal_subTabSelectionChanged = QtCore.Signal(object, object, object, list) # @d939 Subtab change NotePanel etc
	signal_subTabs_lazyWidgetBuilt = QtCore.Signal(object, str, str, object, object)

	signal_subtab_to_parent_2019 = QtCore.Signal(str, dict)
	"""Emits TabWidget, code, label, LazyWidget, Widget"""

	_log = loggers.getLogger(__name__+'.EntityTabWidget')

	def __init__(self, parent, APPX, SUBTAB_ARGS, HACK_SHIT_daddy_Page=None,
	             tabConfig=None, side='bottom', **kwargs):
		self._log.nag('')
		import qshot.gui.pages.entity_page as p
		#typecheck(APPX, qshot.core.Application, True)
		typecheck(HACK_SHIT_daddy_Page, p.EntityPage, True)
		typecheck(tabConfig, dict, False)
		typecheck(side, str, True)
		typecheck(tabConfig, dict, False)

		self._DICT = self.__dict__
		self.config_page = SUBTAB_ARGS.pop('config_page')
		self._side = side
		self.app18 = qshot.core.connect_to_app2(self, APPX, 'EntityTabWidget')
		self.HACK_SHIT_daddy_Page = HACK_SHIT_daddy_Page

		if _SPLITTABWIDGET:
			super(EntityTabWidget, self).__init__(parent)
		else:
			super(EntityTabWidget, self).__init__(parent)

		QtGui.setObjectName2018(self, self.config_page['objectName2018'] + '/SubTabs')
		if _SPLITTABWIDGET:
			self.splitTabCurrentChanged.connect(self._splitTabCurrentChanged)
			self.tab_window_changed.connect(self._tab_window_changed)
		else:
			self.tabBar().setObjectName('EntityTabs-tabBar')
			self.setDocumentMode(True) ##self.setFrameStyle(QtGui.QFrame.NoFrame)

		for k in ('projectname', 'config_global'):
			assert k in SUBTAB_ARGS
		self.SUBTAB_ARGS = SUBTAB_ARGS
		page_type = SUBTAB_ARGS['page_type']

		self.parentPageType = page_type
		self.current_sequence = ''
		self.tabs = {}
		self.lazyTabs = {}

		# store the arguments to each call to self.loadVisibleTabs(), so that we can
		# auto load the correct content whenever user changes tab
		self._lastLoadArgs = {}

		tm = time.time()
		cnf = HACK_SHIT_daddy_Page.config_global
		cnf = cnf.get('widgets',{}).get(self.objectName())

		if tabConfig is not None:
			qshot.RAISE_HELL('tabConfig is not None')
		self._tabConfig = None
		self.tabConfig(side)
		self._buidLazyTabs()

		# @d939 Subtab change NotePanel etc
		# This will need fixing
		for tab in self.tabs.values():
			if hasattr(tab, 'signal_subTabSelectionChanged'):
				qshot.RAISE_HELL("tab.signal_subTabSelectionChanged.connect(self.signal_subTabSelectionChanged)")
		self.setContentsMargins(0,0,0,0)

	def tabConfig(self, side='bottom'):
		if not self._tabConfig:
			import tabconfig # avoid circular import
			self._tabConfig = tabconfig.TabConfig(self)
			if side=='bottom':
				self._tabConfig.addBottomTabs()
			else:
				self._tabConfig.addRightTabs()
		return self._tabConfig

	def _onTabMouseClick(self, pos):
		"""If panel is hidden - or almost hidden (only tabs visible) - expand it
		when tabs are clicked"""
		self.expandPanel()

	def expandPanel(self, size=None, force=False):
		size = size or 300
		if self._tabPosition in (QtGui.QTabWidget.West, QtGui.QTabWidget.East):
			if self.width() < 40 or force:
				self._log.debug('expand subTabs')
				splitter = self.parent().parent().parent()
				splitter.setSizes([splitter.width()-300, 300])
				QtGui.QApplication.processEvents()
		elif self.height() < 40 or force:
			self._log.debug('expand subTabs')
			splitter = self.parent().parent()
			splitter.setSizes([splitter.height()-300, 300])
			if not qshot.qt._QT5:
				self._log.debug('processEvents')
				QtGui.QApplication.processEvents()

	def _buidLazyTabs(self):
		tabs = self._tabConfig.tabs['bottom']
		for code, function_or_config in tabs:
			if isinstance(function_or_config, dict):
				config = function_or_config
				config = config
				self.addLazyTab(class_ = config.pop('class'),
				                tabname = config['code'],
				                label = config.get('title',
				                            config.get('name',
				                                 config.get('code'))),
								icon = config.get('icon'),
								trf_pageType = config.get('trf_pageType',
				                                          config.get('code')),
				                trf_tabConfig = config.get('trf_tabConfig'))
				allow  = ['trf_pageType', 'code', 'icon', 'title',
				          'trf_tabConfig','trf_hello']
				fail = []
				for k in config.keys():
					if k not in allow:
						fail.append(k)
				if fail:
					warnings.warn('Unknown tab args: '+', '.join(fail))
			else:
				function_or_config()

	def addLazyTab(self, class_, tabname, label, icon, trf_pageType='', **kwargs):
		if not trf_pageType:
			return
		self._log.nag("%s tabname:'%s'" % (class_, tabname))
		#self._log.debug("%s tabname:'%s'" % (str(class_).split("'")[1], tabname))
		if not tabname.startswith(TABNAMES.prefix):
			warnings.warn('tabname prefix: %s on %s' % (tabname, class_))
		# ---------------------------------------------------------------------
		def build_method():
			self._log.debug('#837823 Lazy build subtab - %s/%s' % (class_.__name__, tabname))
			import tabpanels

			if getattr(class_, '_tabRefactor', False):
				##qshot.RAISE_HELL('old school tab')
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
		if _SPLITTABWIDGET:
			lazyWidget.currentChanged.connect(self.loadVisibleTabs)

		if isinstance(class_, str):
			modulename, classname = class_.rsplit('.',1)
			import importlib
			module = importlib.import_module(modulename)
			class_ = getattr(module, classname)
		if isinstance(icon, str):
			icon = qicons.iconFromString(icon).QIcon

		##if not getattr(class_, '_tabRefactor', False) and qshot.DEV:
		##	# Gives a visual indication that we're using an older style class
		##	label = '[%s]' % label

		self.addTab(lazyWidget, icon, label)
		self.tabs[tabname] = lazyWidget
		self.lazyTabs[tabname] = lazyWidget

	def subTabBuilt2018(self, tabLayout, tabName, tabLabel, lazyWidget, tabWidget):
		"""
		**signal_subTabs_lazyWidgetBuilt** is emitted by TabWidget and picked up
		by ``EntityPage_Gui``, which passes it on to ``Page._onSubTabSelectionChanged()``.

		**signal_subTabSelectionChanged** is emitted by each subtab when
		``View.signal_afterGridSelectionChanged`` is emitted. It is re-emitted
		by EntityTabWidget and picked up by ``Page._onSubTabSelectionChanged()``.

		**signal_subtab_to_parent_2019** - I don't remember exactly - I think
		it's an old hack used by ExplorerWidget and qload.overrides.
		Let's all have another look at that later.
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
		self._log.debug('Clear subtabs on %s' % self.objectName())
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

	def _tab_window_changed(self, *x):
		"""Load data after switching tabs."""
		# TODO 2015-02-23: This isn't actually needed once initial load is done
		# TODO 2015-02-23: Fix when expanding previously hidden subtabs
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

	def _splitTabCurrentChanged(self, tabWidget, index):
		self._log.nag('_splitTabCurrentChanged', self.width() > 100 or self.height() > 100)
		if self.width() > 100 or self.height() > 100:
			self.loadVisibleTabs(**self._lastLoadArgs)

	def loadVisibleTabs(self, data=None, tabPanel=None, passPageWholeWay=None, **deprecated_args):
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
			self.setDisabled(True)
			for tab in visibleTabs:
				if hasattr(tab, 'content') and hasattr(tab.content, 'clear'):
					tab.content.clear()
				else:
					self._log.warn('No clear method on %s.content' % tab)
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
				func(secretArg='strutsetryne', **kwargs)
			except TypeError:
				# figure out later (Asset/Note panel)
				kwargs.pop('passPageWholeWay', None)
				func(secretArg='strutsetryne', **kwargs)
				self._log.warn('ERROR 2020: page to subtab argument')

		for tab in visibleTabs:
			# Avoid loading tab when it is already loaded. This usually happens
			# if user clicks a row that is already selected
			if AVOID_DOUBLELOAD:
				if self._lastLoadArgs == getattr(tab, '_lastLoadArgs', None): # and not force
					self._log.debug('tabPanel already loaded with current data, skipping')
					continue


			tab._lastLoadArgs = self._lastLoadArgs

			self.setEnabled(True)
			page_type = self.SUBTAB_ARGS['page_type']

			self._log.debug(u'loadVisibleTabs for {entity_type}/{code} (id: {id}) - len(data)={0}'
								.format(len(data), **data[0]))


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
					if passPageWholeWay:
						DO_LOAD(tab.loadPanel, parentPageData=allData, passPageWholeWay=passPageWholeWay)
					else:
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

	def showEvent(self, event):
		if not hasattr(self, 'hasState'):
			return super(EntityTabWidget, self).showEvent(event)

		pageLayout = self.HACK_SHIT_daddy_Page.page_layout
		splitter = self.HACK_SHIT_daddy_Page.page_layout.centerSplitter
		frame = pageLayout.centerSplitter_topContentWidget
		if not self.hasState():
			splitterHeight = splitter.height()
			frame.setMinimumHeight(splitterHeight-350)
			frame.setMaximumHeight(splitterHeight-350)
			self._log.info('Set initial widget height on `%s` to %i'
			                % (self.objectName(), splitterHeight-350))

		super(EntityTabWidget, self).showEvent(event)

		if not self.hasState():
			def _setSplitterSize():
				splitter = self.HACK_SHIT_daddy_Page.page_layout._splitter_center
				sizes = splitter.sizes()
				frame.setMinimumHeight(16777215)
				frame.setMaximumHeight(16777215)
				splitter.setSizes(sizes)
			QtCore.QTimer.singleShot(3000, _setSplitterSize)
