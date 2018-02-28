import os, time
import warnings
from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.qt.widgets.stateful
import qshot.config.projects as config_projects

from circlejerk import *
from circlejerk import __LazyWidgetBase, __EntityTabWidgetBase, _SPLITTABWIDGET

import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)
TABCONFIG2 = True

class LazyWidget(__LazyWidgetBase):
	signal_lazyWidgetBuilt = QtCore.Signal(object, str, str, object, object) # tabWidget tabName, tabLabel, lazyWidget, tab
	_log = loggers.register_logger(_LOGNAME+'.LazyWidget')

	def __init__(self, parent, build_method, tabName_tabLabel=''):#, widget_class_, **build_arguments):
		super(LazyWidget, self).__init__(parent)
		self._log.debug('')
		self._built = False
		self._build_method = build_method
		self._tabName_tabLabel = tabName_tabLabel

	def showEvent(self, event):
		self._log.debug('')
		if not self._built and self.height() > 100: # and parent stackedlayaout lalala
			self.build()
		try:
			super(LazyWidget, self).showEvent(event)
		except TypeError as err:
			warnings.warn(repr(err))
			self._log.debug(repr(err))

	def isVisibleEnough(self):
		if not self.isVisible():
			return False
		return not (self.width() < 40 or self.height() < 40)

	def resizeEvent(self, event):
		super(LazyWidget, self).resizeEvent(event)
		if self.isVisibleEnough() \
		   and not self._built and self.height() > 100: # and parent stackedlayaout lalala
			self.build()

	def build(self):
		tm = time.time()
		if not self._built:
			self._log.debug('LazyWidget.build')
			tm = time.time()

			# set self._built to True BEFORE actually building the tab, so tat we
			# don't het an ifinite loop when build fails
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
			self._log.important(msg)
			print '\n'+msg+'\n'
			loggers.MAIN_TIMING['subTabs'].setdefault(self._tabName_tabLabel[0], [])
			loggers.MAIN_TIMING['subTabs'][self._tabName_tabLabel[0]].append(time.time()-tm)

			# Emit tabWidget tabName, tabLabel, lazyWidget, tab
			# Picked up by Page.subTabBuilt2018()
			tabWidget = self.parent().parent().parent()
			assert isinstance(tabWidget, EntityTabWidget)
			self.signal_lazyWidgetBuilt.emit(tabWidget,
			                                 self._tabName_tabLabel[0],
			                                 self._tabName_tabLabel[1],
						                     self, self.child_widget)
			self._log.debug('LazyWidget.build done')
		return self.child_widget


class EntityTabWidget(__EntityTabWidgetBase):
	"""Instanced by EntityPage_Gui._buildSubTabs(), EntityPage_Gui._buildSidePanel()"""
	signal_subTabSelectionChanged = QtCore.Signal(object, object, object, list) # @d939 Subtab change NotePanel etc
	signal_subTabs_lazyWidgetBuilt = QtCore.Signal(object, str, str, object, object)

	signal_subtab_to_parent_2019 = QtCore.Signal(str, dict)
	"""Emits TabWidget, code, label, LazyWidget, Widget"""

	__log = loggers.register_logger(_LOGNAME+'.EntityTabWidget')

	def __init__(self, parent, APPX, SUBTAB_ARGS, HACK_SHIT_daddy_Page=None,
	             tabConfig=None, side='bottom', **kwargs):
		self.__log.debug('')
		self._DICT = self.__dict__
		self.config_page = SUBTAB_ARGS.pop('config_page')
		self._WIDGETNAMEX = self.config_page['name'] + '/SubTabs'
		self._side = side
		self.appx = qshot.core.connect_to_app2(self, APPX, 'EntityTabWidget')

		self.HACK_SHIT_daddy_Page = HACK_SHIT_daddy_Page
		self.LOAD_ID = None

		self._stopMotion = self.config_page['project'].get('technique') == 'Stop Motion'
		if _SPLITTABWIDGET:
			super(EntityTabWidget, self).__init__(parent, objectName=self._WIDGETNAMEX)
		else:
			super(EntityTabWidget, self).__init__(parent)

		if not _SPLITTABWIDGET:
			self.tabBar().setObjectName('EntityTabs-tabBar')
			self.setDocumentMode(True) ##self.setFrameStyle(QtGui.QFrame.NoFrame)

		for k in ('projectname', 'app_id', 'config_global'):
			assert k in SUBTAB_ARGS
		self.SUBTAB_ARGS = SUBTAB_ARGS
		page_type = SUBTAB_ARGS['page_type']

		self.parentPageType = page_type
		self.current_sequence = ''
		self.tabs = {}
		self.lazyTabs = {}

		# store the arguments to each call to self.load(), so that we can
		# auto load the correct content whenever user changes tab
		self._lastLoadData = {}
		self.currentChanged.connect(self._on_current_changed)

		tm = time.time()
		cnf = HACK_SHIT_daddy_Page.config_global
		cnf = cnf.get('widgets',{}).get(self.objectName())

		self._tabConfig = None
		self.tabConfig(side)
		self._buidLazyTabs()

		# @d939 Subtab change NotePanel etc
		# This will need fixing
		for tab in self.tabs.values():
			if hasattr(tab, 'signal_subTabSelectionChanged'):
				tab.signal_subTabSelectionChanged.connect(self.signal_subTabSelectionChanged)

	def tabConfig(self, side='bottom'):
		if not self._tabConfig:
			if TABCONFIG2:
				import tabconfig2 as tabconfig
			else:
				import tabconfig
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


	def expandPanel(self, size=None):
		size = size or 300
		if self._tabPosition in (QtGui.QTabWidget.West, QtGui.QTabWidget.East):
			if self.width() < 40:
				self.__log.debug('expand subTabs')
				splitter = self.parent().parent().parent()
				splitter.setSizes([splitter.width()-300, 300])
				QtGui.QApplication.processEvents()
		elif self.height() < 40:
			self.__log.debug('expand subTabs')
			splitter = self.parent().parent()
			splitter.setSizes([splitter.height()-300, 300])
			if not qshot._QT5:
				self.__log.debug('processEvents')
				QtGui.QApplication.processEvents()


	def setGeometry(self, *x):
		super(EntityTabWidget, self).setGeometry(*x)


	def _buidLazyTabs(self):
		tabs = self._tabConfig.tabs['bottom']
		for code, function_or_config in tabs:
			if isinstance(function_or_config, dict):
				class_ = function_or_config['class']
				args = function_or_config.get('args',{})
				self.addLazyTab(function_or_config['class'],
				                function_or_config['code'], function_or_config['name'],
								function_or_config['icon'], **args)
			else:
				function_or_config()


	def addLazyTab(self, class_, tabname, label, icon, **kwargs):
		self.__log.debug('%s %s' % (class_.__name__, tabname))

		def build_method():
			import qshot.entities.candidate.form.candidate_form
			self.__log.debug('#837823 Lazy build subtab - %s/%s' % (class_.__name__, tabname))
			tab = class_(self, self.appx, config_page=self.config_page, **kwargs)
			if hasattr(tab, 'signal_subtab_to_parent_2019'):
				tab.signal_subtab_to_parent_2019.connect(
					lambda *x: self.signal_subtab_to_parent_2019.emit(*x))
			else:
				warnings.warn('%s has no signal_subtab_to_parent_2019')
			self.tabs[tabname] = tab
			self.__log.debug('#837823 Lazy build subtab DONE - %s/%s' % (class_.__name__, tabname))
			return tab

		self.__log.debug('#837823 Build LazyWidget - %s/%s' % (class_.__name__, tabname))
		lazyWidget = LazyWidget(self, build_method, (tabname, label))

		lazyWidget.signal_lazyWidgetBuilt.connect(
		    lambda *x: self.signal_subTabs_lazyWidgetBuilt.emit(*x))

		self.addTab(lazyWidget, icon, label)
		self.tabs[tabname] = lazyWidget
		self.lazyTabs[tabname] = lazyWidget


	def visibleTabs(self):
		tabs =  [t for t in self.tabs.values()
		         if t.isVisible()
		         and not isinstance(t, LazyWidget)
		         and (t.height() > 50 or t.width() > 50)]
		return tabs

	def mainShitWidget(self):
		tabs = self.visibleTabs()
		if tabs:
			return tabs[0].mainShitWidget()
			#except:
			#	warnings.warn('SubTqabs found no mainShitWidget')
			#	return tab

	def clearTabs(self):
		self.__log.debug('EntityTabWidget.clearTabs() start')
		for tab in self.tabs.values():
			if not isinstance(tab, LazyWidget):
				tab.clear()
		self.__log.debug('EntityTabWidget.clearTabs() done')


	def _on_current_changed(self, *x):
		"""Load data after switching tabs."""
		# TODO 2015-02-23: This isn't actually needed once initial load is done
		# TODO 2015-02-23: Fix when expanding previously hidden subtabs
		if self._lastLoadData:
			self.load(**self._lastLoadData)


	def load(self, data, projectname='', seqname='', what='', caller=''):
		self.__log.debug('len(data)=%s, projectname=%s, seqname=%s, what=%s' \
				     % (len(data), projectname, seqname, what))
		self._lastLoadData = {'data':data, 'projectname':projectname,
		                      'seqname':seqname, 'what':what}

		visibleTabs = self.visibleTabs()

		if not data:# or len(data)!=1:
			self.setDisabled(True)
			self.__log.debug('no data; abort entity_tabs.load')
			return

		if LOAD_FIRST: # Load only the first selected entity - dbconfig
			loadData = [data[0]]
		elif LOAD_LAST:
			loadData = [data[-1]]
		else:
			loadData = data
		allData = data

		def LOAD(func, data):
			"""Just route calls to tab.load() through here so we can set breakpoints
			in one place"""
			func(data)#, **kwargs)

		for tab in visibleTabs:
			tabName = tab._widget_namex

			self.setEnabled(True)
			page_type = self.SUBTAB_ARGS['page_type']

			if tabName == 'Explore':
				tab.load(page_type, data, what)

			elif page_type=='Task' and tabName=='Version':
				# Task > Version
				steps    = list(set([d['step'] for d in loadData]))
				shot_ids = list(set([d['shot_id'] for d in loadData]))
				# light and step not separate (yet)
				if 'render' in steps and 'light' not in steps: # light/render step mess
					steps.append('light')
				if 'light' in steps and 'render' not in steps: # light/render step mess
					steps.append('render')

				filters = {'conditions': {
				    'conditions': [
				        ['shot_id', 'is', shot_ids],
				        ['step', 'is', steps]],
				    'operator': 'and'}}

				tab.content.loadManager.megaLoad(filters, clear=False,
				                                 caller='EntityTabWidget',
				                                 load_secret='ejdiejd2')

			else:
				LOAD(tab.load, allData)


	def setDefaultSize(self, width, height):
		self.__log('Set default size: %s/%s' % (width, height))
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
			print 'SET INITIAL HEIGHT', splitterHeight-350

		super(EntityTabWidget, self).showEvent(event)

		if not self.hasState():
			def doooobi():
				print 'SubTabs SPLITTER BOOM---------------------------------------'
				splitter = self.HACK_SHIT_daddy_Page.page_layout._splitter_center
				#QtGui.QApplication.pro2cessEvents()
				sizes = splitter.sizes()
				print 'sizes',sizes, '-', splitterHeight-350
				frame.setMinimumHeight(16777215)
				frame.setMaximumHeight(16777215)
				splitter.setSizes(sizes)
				print 'badabing----------------------------------------------------'
			QtCore.QTimer.singleShot(3000, doooobi)


class EntityTab(qshot.qt.widgets.stateful.StatefulSplitter):
	_widget_namex = 'SET IN SUBCLASS'
	after_grid_selection_changed = QtCore.pyqtSignal
	signal_subtab_to_parent_2019 = QtCore.Signal(str, dict)

	_OVERRIDE_TOOLBAR_FIX_THIS = None
	_log = loggers.register_logger(_LOGNAME+'.EntityTab')

	def __init__(self, parent, APPX, page_type,
		         parent_page_config,
		         initialView = 'boxView',
	             defaultGrouping = None, # grouping2017
		         sortBy = '',
		         #config_page = None,
		         toolbar_module = None,
	             gridConfig = None):
		# DEBUG 2016-02-20: all the derrived classes only pass parent, page_type,
		# parent_page_config and page_type is already set as _widget_namex
		# 2016-03-04 - ALSO pass APP
		assert parent is not None
		assert isinstance(APPX, qshot.core.Application)
		assert isinstance(page_type, basestring)
		#assert 'PageConfig' in type(self.config_page)
		self.appx = qshot.core.connect_to_app2(self, APPX, 'EntityTab')
		#-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-

		if page_type != self._widget_namex:
			print qshot.ArgumentError('page_type != self._widget_namex > %s %s' % (page_type, self._widget_namex))
			# initialView != 'boxView' or toolbar_module
		if defaultGrouping and page_type!='FileStructure':
			raise qshot.ArgumentError('bla bla bla')
		tm = time.time()
		super(EntityTab, self).__init__(parent)

		self._log.debug('')
		self._built = False
		self._page_type = page_type
		#if config_page and not self.config_page:
		#	self.config_page = config_page # remove from subclass inits

		if self._widget_namex in ('','SET IN SUBCLASS'):
			raise Exception('must set _widget_namex on subclass')
		self.setObjectName(self._widget_namex)

		self.HACKSHIT_EntityTabWidget_Page = parent.HACK_SHIT_daddy_Page
		self.HACKSHIT_EntityTabWidget = parent
		self.parent_page_config = parent_page_config

		gridConfig = gridConfig or {}
		gridConfig.setdefault('sortBy', sortBy)
		gridConfig.setdefault('defaultGrouping', defaultGrouping)
		gridConfig.setdefault('columnOverrides', {'widthOverride': {'thumbnail': 30}})

		config_page = {
			'has_sidebar': False,
			'has_subtabs': False,
			'has_notes': False,
			'main_area_tabs': False,
			'gridConfig': gridConfig
		}

		if toolbar_module:
			config_page['classes'] = {'toolbar': toolbar_module}

		self.args = dict(
			project     = parent_page_config['project'],
			projectname = parent_page_config['projectname'],
			#app_id      = parent_page_config['app_id'],
			config_global = parent_page_config['config_global'],
			initialView = initialView,
			objectName2018 = self._WIDGETNAMEX + '/subtab_page',
			config_page = config_page,
			is_subtab = True
		)
		self.build() # bug737 lazy showEvent buyild not working
		loggers.timing('Build EntityTab', self.objectName(), tm)
		self.setFrameStyle(QtGui.QFrame.NoFrame)


	def showEvent(self, event):
		super(EntityTab, self).showEvent(event)
		if not self._built:#and self.height()>0:
			#self.build() # bug737 lazy showEvent buyild not working
			try: # fastgrid try/except
				if hasattr(self.content, 'toolBar'):
					tb = self.content.GUI.toolBar.view_buttons_controller.on_first_show()
			except Exception as err:
				print 'ERROR: view_buttons_controller.on_first_show()'

		self._built = True


	def build(self):
		self._log.debug('')
		tm = time.time()
		if self._page_type == 'PublishEvent':
			# goddamn hack - just import explicitely when using custom module locations
			import qshot.apps.published.publishevents_panel as page_module
		else:
			page_module = qshot._get_page_module(self._page_type,
			                                     self.parent_page_config['projectname'],
			                                     'page')

		import qshot.gui.pages.entity_page as entity_page
		if page_module.Page._refactor_page_constructor:
			args = dict(parent      = self,
			            APPX        = self.appx,
			            project     = self.parent_page_config['project'],
			            app_id      = self.parent_page_config.get('app_id'),
			            gridConfig  = self.args['config_page'].get('gridConfig'),
			            subTab      = True,
			            parentPage  = self.HACKSHIT_EntityTabWidget_Page,
			            objectName2018 = self._WIDGETNAMEX + '/subtab_page')
			self.content = page_module.Page(**args)
		else:
			self.content = page_module.Page(self, self.appx, **self.args)

		self.content.HACKSHIT_EntityTabWidget_Page = self.HACKSHIT_EntityTabWidget_Page
		self.content.HACKSHIT_EntityTabWidget = self.HACKSHIT_EntityTabWidget
		self.content.HACKSHIT_EntityTab = self
		self.content.build(subtabNameHack=True)

		tmm = time.time()-tm
		msg = 'BUILT TAB %s: %.02f sec' % (self._widget_namex, tmm)
		if tmm > 1: self._log.warn(msg)
		elif tmm > 0.5: self._log.important(msg)
		elif tmm > 0.1: self._log.info(msg)
		else: self._log.debug(msg)


	def load(self, parent_page_data):
		# VERSION TAB REFACTOR THIS, MAN!
		# todo: Version.link_type/link_id
		data = parent_page_data
		if data[0]['entity_type']=='Shot':
			filters = {'conditions': {
				'conditions': [['shot_id', 'is', [x['id'] for x in data]]],
				'operator': 'and'}}
			if 'SubTabs/Version' in self._WIDGETNAMEX:
				# oh dear, this is SCREAMING for a refactor > extract get_filters method
				steps = self.content.GUI.toolBar.stepCombo.getCheckedData()
				if steps:
					filters['conditions']['conditions'].append(
						['step', 'is', [x['code'] for x in steps]])
		elif data[0]['entity_type']=='Movie':
			shot_ids = list(set([d['shot_id'] for d in data]))
			filters = {'conditions': {
				'conditions': [['shot_id', 'is', shot_ids]],
				'operator': 'and'}}

			self.setGrouping('shotname', shot_ids)

		else:
			filters = {'conditions': {
				'conditions': [['take_id', 'is', [d['id'] for d in data]]],
				'operator': 'and'}}

		self.content.loadManager.megaLoad(filters, clear=False,
		                                  caller='EntityTabWidget',
		                                  load_secret='ewujdi')
		self.content.SUBTAB_PARENT_ENTITIES_HACK = data


	def setGrouping(self, colName, parentEntityIds):
		cont = self.content.GRID.CONTROLLER
		groupColumns = cont.groupColumns()

		if not groupColumns and len(parentEntityIds)>1:
			cont.setGroupingNEW(colName)
		elif len(parentEntityIds)==1 \
			 and (groupColumns==[colName]):
			cont.setGroupingNEW("turnOffMotherFucker")


	def clear(self):
		self._log.debug('clear %s'%self._WIDGETNAMEX)
		if self._built and hasattr(self.content, 'CONTROLLER'):# bug737 lazy showEvent build not working
			self.content.CONTROLLER.clear()
			#print '2.4: self.content.GRID._current_filters = None'
			self.content.GRID.LOADER._current_filters = None


	def mainShitWidget(self):
		if hasattr(self, 'content'):
			try:
				x = self.content.GRID.view2()
			except:
				x = self.content
			x.IS_SUBTAB_HACKBANG = True
			return x
		else:
			return self

	def parentSelectedEntities(self):
		return self.HACKSHIT_EntityTabWidget_Page.selectedEntities()

	def _debug_info(self):
		return {'ERRLOG': 'not implemented'}

class EntityTab2(EntityTab):
    """
    :param parent: The widget's Qt parent
    :param APPX: Application
    :param objectName2019: The widget's name. This is being refactored for the thousandth time.
    :param page_type: ie 'Shot', 'Asset', 'Task'
    :param parent_page_config: Config for the page that the current panel belongs to.
    :param initialView: Which grid layout to display initially on pages that have a main grid. Default is boxView, alternatives are gridView and cardView
    :param defaultGrouping: Default grouping of grid - overridden by user prefs after first usage.
    :param sortBy: Default sorting of grid - overridden by user prefs after first usage.
    :param toolbar_module: Toolbar class. Not sure if this is in use. sadasdasdasdasdasd
    :param gridConfig: The giga config for the grid, on pages that have a main grid.asdasd
    """
    _widget_namex = 'SET IN SUBCLASS'
    after_grid_selection_changed = QtCore.pyqtSignal
    signal_subtab_to_parent_2019 = QtCore.Signal(str, dict)

    _OVERRIDE_TOOLBAR_FIX_THIS = None
    _log = loggers.register_logger(_LOGNAME+'.EntityTab')

    def __init__(self, parent, app, pageType, parentPage, tabObjectName,
                     initialView = 'boxView', defaultGrouping= None, sortBy = '',
                                 toolbarModule=None, gridConfig=None):
	# JUST DESTROY THIS SHIT IN A FIRNG BLAZE OF REFACTOR VIOLENCE
	assert parent is not None
	assert isinstance(app, qshot.core.Application)
	assert isinstance(pageType, basestring), TypeError("'pageType' must be string")
	assert isinstance(tabObjectName, basestring), TypeError("'tabObjectName' must be string")
	assert isinstance(initialView, basestring), TypeError("'initialView' must be string")
	assert isinstance(defaultGrouping, dict), TypeError("'defaultGrouping' must be dict")
	assert isinstance(sortBy, dict), TypeError("'sortBy' must be dict")
	assert isinstance(gridConfig, dict), TypeError("'gridConfig' must be dict")

	import qshot.gui.pages.entity_page
	assert isinstance(parentPage, qshot.gui.pages.entity_page.EntityPage)
	#assert 'PageConfig' in type(self.config_page)
	self.appx = qshot.core.connect_to_app2(self, APPX, 'EntityTab')
	self.app2020 = qshot.core.connect_to_app2(self, APPX, 'EntityTab')
	#-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-
	if not tabObjectName:
	    tabObjectName = parentPage.objectName()+'/'+self._objectNameSuffix
	##if pageType != self._widget_namex:
	##	print qshot.ArgumentError('page_type != self._widget_namex > %s %s' % (page_type, self._widget_namex))
	##	# initialView != 'boxView' or toolbar_module
	##if defaultGrouping and page_type!='FileStructure':
	##	raise qshot.ArgumentError('bla bla bla')
	tm = time.time()
	super(EntityTab, self).__init__(parent)

	self._log.debug('')
	self._built = False
	self._page_type = page_type
	#if config_page and not self.config_page:
	#	self.config_page = config_page # remove from subclass inits

	if self._widget_namex in ('','SET IN SUBCLASS'):
	    raise Exception('must set _widget_namex on subclass')
	self.setObjectName(self._widget_namex)

	self.HACKSHIT_EntityTabWidget_Page = parent.HACK_SHIT_daddy_Page
	self.HACKSHIT_EntityTabWidget = parent
	self.parent_page_config = parent_page_config

	gridConfig = gridConfig or {}
	gridConfig.setdefault('sortBy', sortBy)
	gridConfig.setdefault('defaultGrouping', defaultGrouping)
	gridConfig.setdefault('columnOverrides', {'widthOverride': {'thumbnail': 30}})

	config_page = {
	            'has_sidebar': False,
	                            'has_subtabs': False,
	                                'has_notes': False,
	                                'main_area_tabs': False,
	                                'gridConfig': gridConfig
	        }

	if toolbar_module:
	    config_page['classes'] = {'toolbar': toolbar_module}

	self.args = dict(
	            project     = parent_page_config['project'],
	                            projectname = parent_page_config['projectname'],
	                        #app_id      = parent_page_config['app_id'],
	                        config_global = parent_page_config['config_global'],
	                        initialView = initialView,
	                        objectName2018 = self._WIDGETNAMEX + '/subtab_page',
	                        config_page = config_page,
	                        is_subtab = True
	        )
	self.build() # bug737 lazy showEvent buyild not working
	loggers.timing('Build EntityTab', self.objectName(), tm)
	self.setFrameStyle(QtGui.QFrame.NoFrame)



class SidebarRight(EntityTabWidget):

	def __init__(self, *args, **kwargs):
		super(SidebarRight, self).__init__(side='right', *args, **kwargs)

	def _getTabConfig(self):
		import tabconfig
		return tabconfig.SidebarRight_TabConfig(self)

	def initNoteApp(self):
		# Hacky - when on note page, pass the main app, in order to do reload
		# and stuff. Maybe apps should just be QObject and pass signals?
		##parentApp = parent_app = self.APP if self._NAME == 'HACK SHIT-Note' else None
		noteApp = note_application.NoteGuiApp(config_page = self.config_page,
			                                  parent_app = self.APP,
			                                  parent_widget = self.widget)
		return noteApp

	def buildNotePanel(self):
		# TOTAL GODDAMN REFACTOR 2016-09-14
		tm = ttm()
		if not hasattr(self, 'noteApp'):
			self.noteApp = initNoteApp(self)
		self.note_widget = self.noteApp.build(self.widget)
		loggers.time_build(tm, 'note widget')
##		if GUI_CONFIG.note_space:
##			notewidget.setContentsMargins(5,0,5,5) # ltrb
##		else:
##			notewidget.setContentsMargins(5,5,5,5) # ltrb

		if self.page_type=='Note':
			def _onNoteUpdated(self, action, data):
				self.GRID.injectRows([x.extract() for x in data])
			self.noteApp.signals.note_updated.connect(lambda *x: _onNoteUpdated(self, *x))

		return self.note_widget

	def  buildFunkyMoviePanel(self, TAB):
		if not hasattr(self, 'HACKSHIT_EntityTab'):
			if config_projects.show_movie(self.page_type,
				                          self.config_page.get('projectname')):
				# Needs testing: Each page has a NoteApp belonging to the Notepanel
				# This is used by the InfoPanel as well. We also have a NoteApp
				# on the main App
				if not hasattr(self, 'noteApp'):
					self.noteApp = initNoteApp(self)

				from qshot.entities.movie.page.movie_widgets import MoviePanel
				panel = MoviePanel(self.widget, self.APP, self.noteApp,
					                         self.objectName()+'/MoviePanel')
				TAB.addTab(panel, qicons.apps.quicktime_grey.getQIcon(), 'Info')
				return panel