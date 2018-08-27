# -*- coding: utf-8 -*-
raise Exception('This module is dead. DEAD, I say. Use qshot.gui.pages.tabs!')



"""
		if page_type in ('Project', 'Asset', 'Sequence', 'Shot', 'Task', 'Take',
		                 'Assetfile', 'Movie', 'Version', 'Render'):
			if page_type=='Render':
				import qshot.entities.render.page.render_explorer_panel as ex
				self.tabs['Explore'] = ex.RenderExplorerPanel(self, self.config_page)
			else:
				self.tabs['Explore'] = ExploreTab(self, self.config_page)#, app_id, config_global)
"""
import os, time
import warnings
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.icons2 as qicons2
import qshot.qt.widgets.stateful
import qshot.api as api
import qshot.api.db as db
from qshot import Path
from qshot.configg.gui import look
from qshot.qt.widgets.misc import FlatHoverButt
import qshot.config as CONFIG
import qshot.configg.gui as config_gui
import qshot.config2.gui as guiconfig
import qshot.config.projects as config_projects
from qshot.configg.gui import scheme
import qshot.qt.spyder.icon_manager as ima

import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)
_GALLERY = qshot.constants.GALLERY

TABNAMES = {
    'explore': 'fileBrowser',
    'version': 'Version',
    'shot': 'Shot',
    'gallery': _GALLERY,
    'task': 'Task',
    'shotcards': 'ShotCards',
    'smcuts': 'SmCuts',
    'take': 'Take',
    'filestructure': 'FileStructure',
    'ASSLIST_ON_SHOTPAGE': 'LinkedAssets',
    'ASSLIST_ON_SEQPAGE': 'LinkedAssets-seq',
    'ASSSHOTLIST_ON_SEQPAGE': 'LinkedAssets-shot',
    'SEQLIST_ON_ASSPAGE': 'SeqList_on_AssPage',
    'SHOTLIST_ON_ASSPAGE': 'ShotList_on_AssPage',
}

LOAD_ALL = False
LOAD_FIRST = True
LOAD_LAST = False
SPACE = 0

_SPLITTABWIDGET = guiconfig.splitTabWidget

if _SPLITTABWIDGET:
	from qshot.qt.widgets.splitTabWidget import SplitTabWidget, _TabWidget
	class __LazyWidgetBase(_TabWidget):
		pass
	class __EntityTabWidgetBase(SplitTabWidget):
		pass
else:
	# Use standard QTabWidget instead of funky SplitTabWidget with PyQt5/PySide2
	# Todo: Implement auto expand on tab click when using standard QTabWidget
	# Todo: Should probably use standard widget inside Maya
	class __LazyWidgetBase(QtGui.QWidget):
		pass
	class __EntityTabWidgetBase(QtGui.QTabWidget):
		pass


class LazyWidget(__LazyWidgetBase):
	signal_lazyWidgetBuilt = QtCore.Signal(str, str, object, object)
	_log = loggers.register_logger(_LOGNAME+'.LazyWidget')

	def __init__(self, parent, build_method, whatsThisShit=''):#, widget_class_, **build_arguments):
		super(LazyWidget, self).__init__(parent)
		self._log.debug('')
		self._built = False
		self._build_method = build_method
		self._whatsThisShit = whatsThisShit

	def showEvent(self, event):
		self._log.debug('')
		if not self._built and self.height() > 100: # and parent stackedlayaout lalala
			self.build()
		# PySide keeps doing this silly thing:
		# TypeError: 'PySide.QtGui.QWidget.showEvent' called with wrong argument types:
		# 	PySide.QtGui.QWidget.showEvent(PySide.QtGui.QResizeEvent)
		# 	Supported signatures:
		# 	PySide.QtGui.QWidget.showEvent(PySide.QtGui.QShowEvent)
		# Probably doesnt matter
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
			layout.addWidget(self.child_widget)

			msg = ('Bult lazy tab: %s in %.3f sec'
			       % (self.child_widget.__class__.__name__, time.time()-tm))
			self._log.important(msg)
			print '\n'+msg+'\n'
			loggers.MAIN_TIMING['subTabs'].setdefault(self._whatsThisShit[0], [])
			loggers.MAIN_TIMING['subTabs'][self._whatsThisShit[0]].append(time.time()-tm)

			self.signal_lazyWidgetBuilt.emit(self._whatsThisShit[0],
			                                 self._whatsThisShit[1],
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
	             tabConfig=None, **kwargs):
		self.__log.debug('')
		self._DICT = self.__dict__
		self.config_page = SUBTAB_ARGS.pop('config_page')
		self._WIDGETNAMEX = self.config_page['name'] + '/SubTabs'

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

		"""
		if cnf:
			def lazyWidgetBuild(*x, **xx):
				print 'Lazy man', x, xx
			def factory(name, title):
				print 'factory:',name, title
				return LazyWidget(self, lazyWidgetBuild)
			self.restoreState(cnf, factory)
		"""
		self._tabConfig = self._getTabConfig()
		self._buidLazyTabs()

		# @d939 Subtab change NotePanel etc
		# This will need fixing
		for tab in self.tabs.values():
			if hasattr(tab, 'signal_subTabSelectionChanged'):
				tab.signal_subTabSelectionChanged.connect(self.signal_subTabSelectionChanged)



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


	def _getTabConfig(self):
		return self._TabConfig_class(self)


	def setGeometry(self, *x):
		super(EntityTabWidget, self).setGeometry(*x)

	""" 2.6.7 render/seqtask tab

		# Sequence > SmCuts
		if page_type == 'Shot' and projectname in \
		   ('elias','knutsen','olsenbanden_2016', 'odd', 'rulletrappen',
		    'olsenbanden_2017','kongsberg_protector','kutoppen','solan3','hakkebakke'): # dbconfig
			## or self.config_page['projectname'] == 'odd': what the...?
			# todo 2015-03-06 make sure tecchnique is included in project dict
			import qshot.entities.render.page.render_page as page
			self.tabs['Render'] = page.RenderTab(self, self.config_page)
			ADD_TAB(self.tabs['Render'],
		            qicons2.logos.qube_artistview.getQIcon(), 'Render')
		elif page_type == 'Sequence':
			self.tabs['Task'] =  LinkedTasksTab(self, self.config_page)
			ADD_TAB(self.tabs['Task'], qicons2.shotgun.Task.getQIcon(), 'Shot Tasks')

	"""

	def _buidLazyTabs(self):
		for code, function_or_config in self._tabConfig.TABS:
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

		def ghgh(*x):
			self.__log.debug('#837823 Emit signal_subTabs_lazyWidgetBuilt - %s/%s' % (class_.__name__, tabname))
			self.signal_subTabs_lazyWidgetBuilt.emit(*x)
		lazyWidget.signal_lazyWidgetBuilt.connect(lambda *x: ghgh(self, *x))

		self.addTab(lazyWidget, icon, label)
		self.tabs[tabname] = lazyWidget
		self.lazyTabs[tabname] = lazyWidget


	def visibleTabs(self):
		tabs =  [t for t in self.tabs.values()
		         if t.isVisible()
		         and not isinstance(t, LazyWidget)
		         and (t.height() > 50 or t.width() > 50)]
		return tabs

##	def focusInEvent(self):
##		tab = self.visibleTabs()
##		if hasattr(tab, 'content'):
##			tab.content.setFocus()
##		else:
##			tab.setFocus()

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


	def LOAD(self, func, *args, **kwargs):
		# just route loads through here so we can set breakpoints in one place
		func(*args, **kwargs)


	def load(self, data, projectname='', seqname='', what='', caller=''):
		self.__log.debug('len(data)=%s, projectname=%s, seqname=%s, what=%s' \
				     % (len(data), projectname, seqname, what))
		self._lastLoadData = {'data':data, 'projectname':projectname,
		                      'seqname':seqname, 'what':what}

		visibleTabs = self.visibleTabs()

		if not data:# or len(data)!=1:
			self.setDisabled(True)
			self.__log.debug('no data; abort entity_tabs.load')
##			self.debugLabelHack.setText('')
			return

##		visible_tab = self.getv()

##		try:
##			self.debugLabelHack.setText('{what}: {code} ({id}) - {num} items'\
##			                            .format(what=visible_tab.objectName(),
##			                                    code=data[0]['code'],
##			                                    id=data[0]['id'],
##			                                    count=len(data)))
##		except:
##			self.debugLabelHack.setText('FuckFail')

		if LOAD_FIRST: # Load only the first selected entity - dbconfig
			loadData = [data[0]]
		elif LOAD_LAST:
			loadData = [data[-1]]
		else:
			loadData = data
		allData = data

		for tab in visibleTabs:
			tabName = tab._widget_namex

			self.setEnabled(True)
			page_type = self.SUBTAB_ARGS['page_type']

			if tabName == 'Explore':
				self.loadExploreTab(page_type, what, loadData)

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

				self.LOAD(tab.content.loadManager.megaLoad,
				          filters, clear=False,
				          caller='EntityTabWidget', load_secret='ejdiejd2')

			elif tabName == 'ShotCardTab':
				self.LOAD(tab.load, allData)
			else:
				self.LOAD(tab.load, allData)


	def loadExploreTab(self, page_type, what, data, dev=False):
		tm = time.time()
		self.__log.info('ExploreTab.load start')

		def LOAD(*args, **kwargs): # breakpoint hack
			self.tabs[TABNAMES['explore']].content.set_shitfucker(*args, **kwargs)

		import qshot.sql.model as m
		if page_type=='Task':
			if data[0]['link_type']=='Shot':
				if data[0]['shot_id']:
					# so fokking ugly - query for every click
					shot = m.Shot.find_one(m.Shot.id==data[0]['shot_id'])

					shotdata = shot.extract()
				self.current_sequence = shot['seqname']

				LOAD('Shot',
					 step = data[0]['step'],
					 what = None,
					 data = [shotdata],
					 projectname = shotdata['projectname'],
					 seqname     = shotdata['seqname'],
					 shotname    = shotdata['code'],
					 set_button = True)

			elif data[0]['link_type']=='Asset':
				if data[0]['asset_id']:
					# so fokking ugly - query for every click
					asset = m.Asset.find_one(m.Asset.id==data[0]['asset_id'])
					assetdata = asset.extract()
					_HELLO = 16
					if asset.path_root:
						LOAD('Asset', None, assetdata,
							 step=data[0]['step'])

		elif page_type=='Sequence':
			filters = {'conditions': {
				'conditions': [['sequence_id', 'is', [d['id'] for d in data]]],
				'operator': 'and'}}

			LOAD('Sequence', what, data,
				 projectname=self.SUBTAB_ARGS['projectname'],
				 seqname=data[0]['code'])

		elif page_type == 'Shot':
			if not data:
				# when a sequence is selected in gui, this is called from
				# Page.set_sequence with just project and seq names
				# seqname = seqname or self.current_sequence')
				seqname = seqname or self.current_sequence
				self.current_sequence = seqname

				LOAD('Shot', what, data,
					 projectname=self.SUBTAB_ARGS['projectname'],
					 seqname=seqname)
			else:
				self.current_sequence  = data[0]['seqname']
				LOAD('Shot', what, data,
					 projectname = data[0]['projectname'],
					 seqname = data[0]['seqname'],
					 shotname = data[0]['code'])

		else:
			LOAD(page_type, None, data)
		self.__log.info('ExploreTab.load done - %s seconds'%round(time.time()-tm, 4))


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


##	def setFocus(self):
##		self
##
##	def focusInEvent(self):
##			self.content.setFocus()
##		else:
##			self.setFocus()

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
			# Refactor Page.__init__ @934034
##			PISS = dict(
##			    project     = selfparent_page_config['project'],
##			    projectname = parent_page_config['projectname'],
##			    #app_id      = parent_page_config['app_id'],
##			    config_global = parent_page_config['config_global'],
##			    initialView = initialView,
##			    widget_name = self._WIDGETNAMEX + '/subtab_page',
##			    config_page = config_page,
##			    is_subtab = True,
##
##			)
##
##			config_page = {
##		    'has_sidebar': False,
##		    'has_details': False,
##		    'has_subtabs': False,
##		    'has_notes': False,
##		    'main_area_tabs': False,
##		    'gridConfig': gridConfig
##		}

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
			#print '2.4: self.content.pageGrid._current_filters = None'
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



class TabConfig(object):
	def __init__(self, daddy):
		self.daddy = daddy
		isinstance(daddy, EntityTabWidget)
		self.parentPageType = self.daddy.parentPageType
		self.config_page = self.daddy.config_page
		tabs = self.TABS = []

		pageType = self.parentPageType
		project = self.config_page['project']

		STOPMOTION = self.config_page['project']['technique']=='Stop Motion'
		TABS = self.TABS
		# FileBrowser
		if pageType in ('Project', 'Asset', 'Sequence',  'Shot', 'Task', 'Take',
				        'Movie', 'Version'):
			TABS.append([TABNAMES['explore'], self._addExploreTab])

		# self._addAssetSeqShotLinkTabs(project['config'])
		self._tabConfig_addLinkedAssetSeqShot(TABS)

		if pageType=='Sequence':
			TABS.append([TABNAMES['shot'], self._addLinkedShotsTab])

		# Version
		if pageType in ('Shot', 'Task', 'Take', 'Movie'):
			TABS.append([TABNAMES['version'], self._addLinkedVersionsTab])

		# Gallery
		if pageType in ('Project', 'Asset', 'Sequence', 'Task', 'Shot', _GALLERY)\
		   and not (pageType=='Shot' and STOPMOTION):
			TABS.append([TABNAMES['gallery'], self._addGalleryTab])

		# FileStructure
		if pageType == 'Asset'\
		   and CONFIG.debug2.filestructure_shit:
			TABS.append([TABNAMES['filestructure'], self._addProjectFiles])

##		# Project > Users/FileSizes
##		if pageType == 'Project':
##			# try:
##			# 	self.tabs['User'] =  ProjectUsersTab(self, **self.config_page)
##			# 	ADD_TAB(self.tabs['User'], "Users")
##			# except:
##			# 	print 'PROJECT USERS NADA'
##			self.addLazyTab(ProjectFileSizes, 'filesizes', 'File Sizes',  None)

		# LinkedTasks
		if pageType in ('Asset','Shot', 'Take', 'Version', 'Movie', _GALLERY, 'Task'):
			TABS.append([TABNAMES['task'], self._addLinkedTasksTab])

		# ShotCards
		if pageType == 'Shot' and STOPMOTION:
			TABS.append([TABNAMES['task'], self._addShotCardstab])

		# Sequence > SmCuts
		if pageType == 'Sequence' and STOPMOTION:
			TABS.append([TABNAMES['smcuts'], self._addSmCutsTab])

		if pageType == 'Shot' and (STOPMOTION or project['code']=='knerten4'): # dbconfig
			TABS.append([TABNAMES['take'], self._addLinkedTakesTab])


	def _tabConfig_addLinkedAssetSeqShot(self, TABS):
		def tooltip(tab, tip):
			if 'qshot-dev' in __file__:
				tab.setToolTip(tip)
		project = self.config_page['project']
		link_asset_shot = project['code'] in config_projects.link_asset_shot
		link_asset_seq  = project['code'] in config_projects.link_asset_seq

		if self.parentPageType == 'Shot':
			# Shot page Asset tab
			linked_entity_type = ['Sequence','Shot'][link_asset_shot]
			if link_asset_shot or link_asset_seq:#self.config_page['projectname'] in self.has_asset_shot:
				TABS.append([TABNAMES['ASSLIST_ON_SHOTPAGE'],
				             {'class': LinkedAssetsTab,
				              'code': TABNAMES['ASSLIST_ON_SHOTPAGE'],
				              'name': 'Assets',
				              'icon': qicons2.shotgun.Asset.QIcon,
				              'tip': TABNAMES['ASSLIST_ON_SHOTPAGE'] +linked_entity_type,
				              'args': {'linked_entity_type': linked_entity_type}}])

		elif self.parentPageType == 'Sequence':
			# Seq page Asset tab
			if link_asset_seq:
				TABS.append([TABNAMES['ASSLIST_ON_SEQPAGE'], {'class': LinkedAssetsTab,
				                                              'code': TABNAMES['ASSLIST_ON_SEQPAGE'],
				                                              'name': 'Assets (seq)',
				                                              'icon': qicons2.shotgun.Asset.QIcon,
				                                              'args': {'linked_entity_type': 'Sequence'}}])

			elif link_asset_shot:# self.config_page['projectname'] in self.has_asset_shot:
				TABS.append([TABNAMES['ASSLIST_ON_SEQPAGE'], {'class': SeqTab_Linked_Assets,
				                                              'code': TABNAMES['ASSSHOTLIST_ON_SEQPAGE'],
				                                              'name': 'Assets (shot)',
				                                              'icon': qicons2.shotgun.Asset.QIcon}])

		elif self.parentPageType == 'Asset':
##			import qshot.apps.published.published_tab as tab
##			TABS.append(['qload', {'class': tab.ProjectFilesTab,
##		                           'code': 'qload',
##		                           'name': 'QLoad',
##		                           'icon': qicons2.qshot.load4.QIcon}])

			# Asset page Seq/Shot tabs 'Sequences'
			if link_asset_seq:#self.config_page['projectname'] in self.has_asset_shot:
				TABS.append([TABNAMES['SEQLIST_ON_ASSPAGE'], {'class': SeqList_on_AssPage,
				                                              'code': TABNAMES['SEQLIST_ON_ASSPAGE'],
				                                              'name': 'Sequences',
				                                              'icon': qicons2.qshot.Sequence.QIcon}])

			if link_asset_shot:
				TABS.append([TABNAMES['SHOTLIST_ON_ASSPAGE'], {'class': ShotList_on_AssPage,
				                                               'code': TABNAMES['SHOTLIST_ON_ASSPAGE'],
				                                               'name': 'Shots',
				                                               'icon': qicons2.shotgun.Shot.QIcon}])

	def _addExploreTab(self):
		self.daddy.addLazyTab(ExploreTab, TABNAMES['explore'], 'File Browser',
		                      ima.icon('browse_tab'))

	def _addGalleryTab(self):
		title = ['Gallery',' Related Images '][self.parentPageType==_GALLERY]
		self.daddy.addLazyTab(AssetfileTab, TABNAMES['gallery'], title,
				              qicons.icons.gallery_grey.getQIcon(),
				              link_type=self.parentPageType)

	def _addProjectFiles(self):
		# todo 2015-03-06 make sure tecchnique is included in project dict
		import qshot.entities.filestructure.page.filestructure_tab as tab
		self.daddy.addLazyTab(tab.SmCutsTab, TABNAMES['filestructure'],
		                      'Folder Structure',
				              qicons2.filetypes.folders.filestructure.getQIcon())

	def _addLinkedShotsTab(self):
		self.daddy.addLazyTab(LinkedShotsTab, 'Shot',
				              'Shots', qicons2.shotgun.Shot.getQIcon())

	def _addShotCardstab(self):
		self.daddy.addLazyTab(ShotCardTab, TABNAMES['shotcards'],
				              'ShotCards', qicons2.view.shotcard_form.getQIcon())

	def _addLinkedVersionsTab(self):
		self.daddy.addLazyTab(LinkedVersionsTab, TABNAMES['version'],
				              'Versions', qicons2.shotgun.Version.getQIcon())

	def _addLinkedTasksTab(self):
		self.daddy.addLazyTab(LinkedTasksTab, 'Task',
				              ['Tasks','Related Tasks'][self.parentPageType in (_GALLERY, 'Task')],
				              qicons2.shotgun.Task.getQIcon())

	def _addSmCutsTab(self):
		import qshot.entities.smcuts.page.smcuts_tab as tab
		self.daddy.addLazyTab(tab.SmCutsTab, TABNAMES['smcuts'], 'DragonFrame',
				              qicons2.apps.dragon_scenefolder_16.getQIcon())

	def _addLinkedTakesTab(self):
		self.daddy.addLazyTab(LinkedTakesTab, 'Take', 'Takes',
				              qicons2.qshot.take.getQIcon())

	# SidebarRight tabs
	def _addNoteTab(self):
		self.daddy.addLazyTab(NoteTab, 'NotePanelXYZ', 'Notes',
				              qicons2.qshot.Note.getQIcon())

	# SidebarRight tabs
	def _addQubeTab(self):
		import qshot.entities.qube.page.qube_frames_tab as qubetab
		self.daddy.addLazyTab(qubetab.QubeFramesTab,
		                      'QubeFramesTab', 'Work/Frames',
				              qicons2.apps.qube_grey.getQIcon())
		self.daddy.addLazyTab(qubetab.ZabbixTab,
		                      'ZabbixTab', 'Zabbix',
				              qicons2.apps.qube_grey.getQIcon())

	# SidebarRight tabs
	def _addQTakeTab(self):
		self.daddy.addLazyTab(QTakeTab, 'QTake', 'QTake',
				              qicons2.qshot.take.getQIcon())

	def _addWhateverTab(self):
		if self.config_page['page_type'] == 'Config':
			import qshot.entities.config.page.config_page as page
			self.daddy.addLazyTab(page.EditDataWidget,
						          'Edit', 'Edit',
						          qicons2.actions.edit_document.getQIcon())

	def _addMovieTab(self):
		# Not lazy enough - shouldnt need to import module yet
		import qshot.entities.movie.page.movie_widgets as movie_widgets
##		self.movieTab = movie_widgets.MoviePanel()
##		self.tabWidget.addTab(self.movieTab,
##		                      qicons.filetypes.mov.getQIcon(),
##		                      'Movies')
		#self.tabs['Movie']  = self.movieTab
		self.daddy.addLazyTab(movie_widgets.MoviePanel, 'Movie', 'Movie',
				              qicons2.filetypes.mov.getQIcon())


EntityTabWidget._TabConfig_class = TabConfig

#-------------------------------------------------------------------------------

class SidebarRight_TabConfig(TabConfig):
	def __init__(self, daddy):
		self.daddy = daddy
		self.parentPageType = daddy.parentPageType
		pageConfig = self.config_page = daddy.config_page
		self.TABS = []

		if pageConfig['page_type'] == 'Project':
			self.TABS.append(['Project Details', self._addProjectDetailsTab])

		if pageConfig['page_type'] == 'Qube':
			self.TABS.append(['Kuk', self._addQubeTab])

		if pageConfig.get('has_notes'):
			self.TABS.append(['Note', self._addNoteTab])

		if pageConfig.get('has_notes'):
			self.TABS.append(['Note', self._addNoteTab])

# activity tab
##		if pageConfig['page_type']=='Shot':
##			self.TABS.append(['Info', self._addInfoTab])

		if (pageConfig['page_type']=='Shot' and
		    pageConfig.projectname in ('solan2', 'solan3', 'hakkebakke')):
			self.TABS.append(['QTake', self._addQTakeTab])

		if pageConfig.get('side_tabs'):
			for name, tabCallable in pageConfig['side_tabs']:
				self.TABS.append([name, tabCallable])

		##self.TABS.append(['AnalSverd', self._addWhateverTab])
		if self.parentPageType=='PublishFile':
			# I know - how to actually add tabs is pretty confusing and done in several ways
			self.TABS.append(['PublishEvent', self._addPublishEventTab])

	def _addPublishEventTab(self):
		import qshot.apps.published.projectfile.projectfile_entity_tabs as tabs
		self.daddy.addLazyTab(tabs.PublishEventTab,
	                          'PublishEvent', 'Publish/Save',
	                          qicons.actions.save_grey.getQIcon())

	def _addProjectDetailsTab(self):
		import qshot.entities.project.page.project_details as project_details
		self.daddy.addLazyTab(project_details.ProjectDetails,
	                          'Fuxk UO', 'Shickamaboing',
	                          qicons.actions.edit_document.getQIcon())

class SidebarRight(EntityTabWidget):
	def _getTabConfig(self):
		return SidebarRight_TabConfig(self)


	def initNoteApp(self):
		import qshot.entities.note.note_application as note_application
		# hacky - when on note page, pass the main app, in order to do reload and stuff
		# maybe apps hould just be QObject and pass signals. Nooo
		#parentApp = parent_app = self.APP if self._NAME == 'HACK SHIT-Note' else None
		noteApp = note_application.NoteGuiApp(config_page = self.config_page,
			                                  parent_app = self.APP,
			                                  parent_widget = self.widget)
		return noteApp

	# extracted some methods for easier merge to 3.0
	def buildNotePanel(self):
		# TOTAL GODDAMN REFACTOR 2016-09-14
		tm = ttm()
		if not hasattr(self, 'noteApp'):
			self.noteApp = initNoteApp(self)
		self.note_widget = self.noteApp.build(self.widget)
		loggers.time_build(tm, 'note widget')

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


"""
	if config['page_type']=='Candidate':
		import qshot.entities.candidate.form.candidate_form as form
		self.form = form.Form(self.widget, self.APP)
		self.form.widget.formSaved.connect(lambda x: self.pageGrid._on_data_edited(**x))
		TAB.addTab(self.form.widget,
				   qicons.shotgun.User.getQIcon(),
				   'Details')
"""
# 2.7
"""
import qshot.gui.pages.entity_tabs as entity_tabs # avoid circular import
self.infoPanel = entity_tabs.buildFunkyMoviePanel(self, TAB)
if config.get('has_notes'):
	# notebranch
	notewidget = entity_tabs.buildNotePanel(self)
	if GUI_CONFIG.note_space:
		notewidget.setContentsMargins(5,0,5,5) # ltrb
	else:
		notewidget.setContentsMargins(5,5,5,5) # ltrb
"""

class QTakeTab(EntityTab):
	_widget_namex = 'Qtake'
	def __init__(self, parent, APPX, config_page):
		#self.__debug('')
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/QTakeTab'
		super(QTakeTab, self).__init__(parent, APPX, 'Shot', config_page)

	def build(self):
		import qshot.ui.take_panel_ui as take
		self.content = QtGui.QScrollArea(self)
		ui = take.Ui_ScrollArea()
		ui.setupUi(self.content)


class NoteTab(EntityTab):
	_widget_namex = 'NoteTab'
	def __init__(self, parent, APPX, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/NoteTab'
		super(NoteTab, self).__init__(parent, APPX, 'NoteTab', parent_page_config=config_page)

	def build(self):
		pageType = self.parent_page_config.page_type
		if pageType == 'Cut':
			# the cut page shows notes for shots
			config_page = self.parent_page_config.copy()
			config_page['page_type'] = 'Shot'
		else:
			config_page = self.parent_page_config

		tm = time.time()

		import qshot.entities.note.note_application as note_application
		self.noteApp = note_application.NoteGuiApp(parent_app = self.appx,
		                                           parent_widget = self,
		                                           config_page = config_page,
		                                           projectname = config_page['projectname'])
		noteWidget = self.noteApp.build(self)
		noteWidget.setContentsMargins(9,4,9,9)# ltrb
		self.content = noteWidget

		if self.parent_page_config.page_type == 'Note':
			'''Hides the grid that is normally shown in the Note sidebar and
			rearrange the furniture slightly. This is just a quick hack to get the
			NodeSideBar to work with the minuimum of fuzz on the main Note page.'''
			#super(Page, self)._build_note_panel()
			noteWidget.GRID.CONTROLLER.gridView.hide() # need a method for this
			if hasattr(noteWidget, 'show_closed_notes_checkBox'):
				noteWidget._set_show_closed_notes_visibility(False)
			else:
				warnings.warn('Missing show_closed_notes_checkBox')

			def request_reload(ids, caller):
				print "NoteWidget requested refresh on %s. Emitted by '%s'" % (ids, caller)
				self.reloadGrid(caller, force_load=ids,
								emit_selection_changed=True)

			noteWidget.signal_note_saved.connect(request_reload)
			noteWidget.GRID.HACK_SHOW_CLOSED_NOTES = True
			noteWidget.signal_note_closed.connect(request_reload)
			noteWidget.signal_note_opened.connect(request_reload)

			### notebranch 3
			##def _onNoteUpdated(self, action, data):
			##	self.pageGrid.injectRows([x.extract() for x in data])
			##noteApp.signals.note_updated.connect(lambda *x: _onNoteUpdated(self, *x))


	def load(self, sourcedata):
		# TODO: Better testing of whether it's visible
		import qshot.entities.note.note_sidepanel_scratch as note_sidepanel_scratch
		if not sourcedata:
			self.page.notePanel().clearNotes()
##			note_sidepanel_scratch.PANEL_clear(self.page.note_widget)
			return

		#self.__log.info('call load on NotePanel')
		#self._loadlog('call load on NotePanel')
		if self.parent_page_config.page_type == 'Task':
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

		note_sidepanel_scratch.PANEL_load_notes(self.content,
				                                self.parent_page_config,
				                                sourcedata[0])

	def clear(self):
		#self.__debug('clear notes')
		if self._built:# bug737 lazy showEvent buyild not working
			self.content.clearNotes()

# dont need this class
class LinkedShotsTab(EntityTab):
	_widget_namex = 'LinkedShotsTab'
	__debug = loggers.register_logger(_LOGNAME+'.LinkedShotsTab').debug

	def __init__(self, parent, APPX, config_page):
		self.__debug('')
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/LinkedShotsTab'
		super(LinkedShotsTab, self).__init__(parent, APPX, 'Shot', config_page)


	def load(self, entities):
		self._last_loaded_data = data
		# VERSION TAB REFACTOR THIS, MAN!
		filters = {'conditions': {
			'conditions': [['sequence_id', 'is', [d['id'] for d in entities]]],
			'operator': 'and'}}
		self.content.loadManager.load(filters, clear=False, caller='LinkedShotsTab')

	def reloadShitHack(self):
		self.content.reloadGrid()


class SeqList_on_AssPage(EntityTab):
	_widget_namex = 'Linked_Asset_to_Seqs'
	__debug = loggers.register_logger(_LOGNAME+'.SeqList_on_AssPage').debug

	def __init__(self, parent, APPX, config_page):
		self.__debug('')
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/SeqList_on_AssPage'
		super(SeqList_on_AssPage, self).__init__(parent, APPX, 'Sequence', config_page)


	def load(self, data):
		# VERSION TAB REFACTOR THIS, MAN!
		ids = map(str, [x['id'] for x in data])
		if data[0]['projectname'] in config_projects.link_asset_seq:
			SHITTY_HACK = """
			    SELECT Asset.id AS asset_id,
			           Asset.code AS asset_code,
			           Sequence_1.code AS sequence_code,
			           Sequence_1.id AS sequence_id
			    FROM `Asset`
			    LEFT OUTER JOIN `x_Sequence_Asset` AS `x_Sequence_Asset_1` ON `Asset`.id = `x_Sequence_Asset_1`.`Asset_id`
			    LEFT OUTER JOIN `Sequence` AS `Sequence_1` ON `Sequence_1`.id = `x_Sequence_Asset_1`.`Sequence_id`
			    WHERE `Asset`.retired = 0
			      AND `Asset`.id IN (%s)
			      AND `Sequence_1`.retired = 0""" % ', '.join(ids)
		else:
			SHITTY_HACK	= """
				SELECT Asset.id AS asset_id,
				       Asset.code AS asset_code,
				       Shot_1.seqname AS seqname,
				       Shot_1.sequence_id AS sequence_id
				FROM `Asset`
				LEFT OUTER JOIN `x_Shot_Asset` AS `x_Shot_Asset_1` ON `Asset`.id = `x_Shot_Asset_1`.`Asset_id`
				LEFT OUTER JOIN `Shot` AS `Shot_1` ON `Shot_1`.id = `x_Shot_Asset_1`.`Shot_id`
				WHERE `Asset`.retired = 0
				  AND `Asset`.project_id = %s
				  AND `Asset`.id IN (%s)
			      AND `Shot_1`.retired = 0
			      AND `Shot_1`.sequence_id IS NOT NULL
				GROUP BY Shot_1.sequence_id, `Asset`.id""" % (data[0]['project_id'], ', '.join(ids))
		SHITTY_HACK_result = db.execute(SHITTY_HACK)
		seq_ids = [d['sequence_id'] for d in SHITTY_HACK_result]
		filters = {'conditions': {'conditions': [['id', 'is', seq_ids]],
				                  'operator': 'and'}}
		self.content.loadManager.load(
			filters, clear=False, caller='Linked_Asset_to_Seqs')



class SeqTab_Linked_Assets(EntityTab):
	_widget_namex = 'SeqTab_Linked_Assets'
	__debug = loggers.register_logger(_LOGNAME+'.SeqTab_Linked_Assets').debug

	def __init__(self, parent, APPX, config_page):
		self.__debug('')
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/SeqTab_Linked_Assets'
		super(SeqTab_Linked_Assets, self).__init__(parent, APPX, 'Asset', config_page)


	def load(self, data):
		# VERSION TAB REFACTOR THIS, MAN!
		if data[0]['projectname'] not in ('knutsen','elias'): # if track_assets_on=='Sequence'
			warnings.warn('knutsen/elias dont have asset/shot')
			return

		ids = map(str, [x['id'] for x in data])
		SHITTY_HACK	= """
	        SELECT Asset.id AS asset_id,
	               Asset.code AS asset_code,
	               Shot_1.seqname AS seqname,
	               Shot_1.sequence_id AS sequence_id
	        FROM Asset
	        LEFT OUTER JOIN x_Shot_Asset AS x_Shot_Asset_1 ON Asset.id = x_Shot_Asset_1.Asset_id
	        LEFT OUTER JOIN Shot AS Shot_1 ON Shot_1.id = x_Shot_Asset_1.Shot_id
	        WHERE Asset.retired = 0
	          AND Asset.project_id = %s
	          AND Shot_1.sequence_id IN (%s)
	        GROUP BY Shot_1.sequence_id, Asset.id""" % (data[0]['project_id'], ', '.join(ids))

		SHITTY_HACK_result = db.execute(SHITTY_HACK)
		filters = {'conditions': {
		                'conditions': [['id', 'is', [d['asset_id'] for d in SHITTY_HACK_result]]],
		                'operator': 'and'}}
		self.content.loadManager.load(filters, clear=False, caller='Linked_Asset_to_Seqs')


class ShotList_on_AssPage(EntityTab):
	_widget_namex = 'ShotList_on_AssPage'
	__debug = loggers.register_logger(_LOGNAME+'.ShotList_on_AssPage').debug

	def __init__(self, parent, APPX, config_page):
		self.__debug('')
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/ShotList_on_AssPage'
		super(Linked_Asset_to_Shots_Tab, self).__init__(parent, 'Shot', config_page)
		                                                defaultGrouping='projectname')


	def load(self, data):
		# VERSION TAB REFACTOR THIS, MAN!
		ids = map(str, [a['id'] for a in data])
		SHITTY_HACK = '''SELECT `Asset`.id AS asset_id, Asset.code AS asset_code, Shot_1.code AS shot_code, Shot_1.id AS shot_id
FROM `Asset` LEFT OUTER JOIN `x_Shot_Asset` AS `x_Shot_Asset_1` ON `Asset`.id = `x_Shot_Asset_1`.`Asset_id`
LEFT OUTER JOIN `Shot` AS `Shot_1` ON `Shot_1`.id = `x_Shot_Asset_1`.`Shot_id`
WHERE `Asset`.retired = 0
	AND `Asset`.id IN (%s)''' % ', '.join(ids)
		SHITTY_HACK_result = db.execute(SHITTY_HACK)
		if not SHITTY_HACK_result \
		   or all([a['shot_id'] is None for a in SHITTY_HACK_result]):
			self.content.clear()
			return
		filters = {'conditions': {
		             'conditions': [['id', 'is', [d['shot_id'] for d in SHITTY_HACK_result]]],
		             'operator': 'and'}}
		self.content.loadManager.load(filters, clear=False, caller='ShotList_on_AssPage')



SHOW_SUBPANEL = True
class LinkedVersionsTab(EntityTab):
	_widget_namex = TABNAMES['version']
	__debug = loggers.register_logger(_LOGNAME+'.LinkedVersionsTab').debug
	signal_subTabSelectionChanged = QtCore.Signal(object, object, object, list) # @d939 Subtab change NotePanel etc

	def __init__(self, parent, APPX, config_page):
		self.__debug('')
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/' + TABNAMES['version']
		super(LinkedVersionsTab, self).__init__(parent, APPX, TABNAMES['version'], config_page)

		if SHOW_SUBPANEL:
			self.sub_panel = VersionSubPanel(self, config_page)
			#self.sub_panel.setContentsMargins(35,35,35,35)

			self.addWidget(self.content.widget)
			self.addWidget(self.sub_panel)

			self.content.widget.load_media_from_versionpage.connect(
				self.sub_panel.load)

	def load(self, data):
		super(LinkedVersionsTab, self).load(data)

	def build(self):
		super(LinkedVersionsTab, self).build()
		self.content.GUI.toolBar.signal_toolbar_step_selected\
			.connect(self._on_steps_changed)

		# @d939 Subtab change NotePanel etc
		self.content.widget.signal_afterGridSelectionChanged\
		    .connect(lambda *x: self.signal_subTabSelectionChanged.emit(self, *x))

	def _on_steps_changed(self, steps):
		#if hasattr(self.content, 'SUBTAB_PARENT_ENTITIES_HACK'):
		parentPageSelected = self.parentSelectedEntities()
		if parentPageSelected:
			self.load(parentPageSelected)


SHOW_SUBPANEL = False
class LinkedTasksTab(EntityTab):
	_widget_namex = 'Task'
	__debug = loggers.register_logger(_LOGNAME+'.LinkedTasksTab').debug

	def __init__(self, parent, APPX, config_page):
		self.__debug('')
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/LinkedTasksTab'
		self.__debug(self._WIDGETNAMEX)
		self._last_loaded_data = None # 2.6.6
		super(LinkedTasksTab, self).__init__(parent, APPX, 'Task', config_page,
				                             initialView='gridView', sortBy='SORT_FIELD')

	def load(self, data):
		# todo: move these queries to reader, and use new style api.find
		self.__debug(self._WIDGETNAMEX)
		self._last_loaded_data = data
		from qshot.sql.model import Task

		ids = [e['id'] for e in data]
		page_type = self.parent_page_config['page_type']
		if not ids:
			self.content.clear()
			return
		records = None

		if page_type==_GALLERY:
			data = data[0]
			if data['link_type'] in ('Project','Sequence'):
				self.content.clear()

			elif data['link_type'] == 'Asset':
				result = api.find('Task', ['asset_id','is',ids])

			elif data['link_type'] == 'Shot':
				result = api.find('Task', ['shot_id','is',ids])

		elif page_type=='Asset':
			result = api.find('Task', ['asset_id','is',ids])

		elif page_type=='Shot':
			result = api.find('Task', ['shot_id','is',ids])

		elif page_type=='Sequence': # 2.6.7 seq shottask tab
			from qshot.sql.model import Task
			import qshot.sql.helpers as sqh
			seq_ids  = [e['id'] for e in data]
			shot_ids = sqh.execute('SELECT id from Shot WHERE sequence_id IN (%s)' % ','.join(map(str, seq_ids)))
			shot_ids  = [e['id'] for e in shot_ids]

			query = Task.query().filter(Task.shot_id.in_(shot_ids))
			query = sqh.format_query(query)
			records = sqh.execute(query)

			for record in records:
				record['entity_type'] = 'Task'

		elif page_type=='Task':
			asset_ids = [e['asset_id'] for e in data if e['asset_id']]
			shot_ids = [e['shot_id'] for e in data if e['shot_id']]

			if asset_ids and shot_ids:
				result = api.find('Task', {'conditions':  [['shot_id','is',shot_ids],
				                                            ['asset_id','is',asset_ids]],
								            'operator': 'or'})

			elif asset_ids:
				result = api.find('Task', ['asset_id','is',asset_ids])

			elif shot_ids:
				result = api.find('Task', ['shot_id','is',shot_ids])

		elif page_type=='Movie':
			shot_ids = list(set([x['shot_id'] for x in data]))
			result = api.find('Task', ['shot_id','is',shot_ids])

		elif page_type=='Version':
			shot_ids = list(set([x['shot_id'] for x in data]))
			result = api.find('Task', ['shot_id','is',shot_ids])

		elif page_type=='Take':
			print 'Take page tasks disabled'
			return

		if not result.execute(True):
			self.content.clear()
			return
		result.sort_by(['link','step'], in_place=True)

# todo:
##		if CONFIG.TASK_TOTAL:
##			from qshot.api.find import QueryResult2
##			result = QueryResult2({
##			    'result':    result,
##			    'data':       extract
##			})
##			self.content.pageGrid.LOADER.fillGrid(result, caller='LinkedTasksTab.load')
##		else:
		self.content.GRID.LOADER.fillGrid(result, caller='LinkedTasksTab.load')

	def __reload(self): # 2.6.5
		self.load(self._last_loaded_data)


class TabBar(QtGui.QTabBar):
	pass

class AssetfileTab(EntityTab):
	_widget_namex = TABNAMES['gallery']
	signal_subTabSelectionChanged = QtCore.Signal(object, object, object, list) # @d939 Subtab change NotePanel etc

	def __init__(self, parent, APPX, config_page, link_type):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/' + TABNAMES['gallery']
		self._link_type = link_type
		super(AssetfileTab, self).__init__(parent, APPX, TABNAMES['gallery'], config_page)

	def build(self): # bug737 lazy showEvent build not working
		super(AssetfileTab, self).build()
		self.content.link_type = self._link_type # hack hack hack

		# @d939 Subtab change NotePanel etc
		self.content.widget.signal_gridSelectionChanged\
		    .connect(lambda *x: self.signal_subTabSelectionChanged.emit(self, *x))
		#self.setAcceptDrops(True)

	def load(self, data):
		self.content.load2(data)

	def load_siblings(self, data):
		self.content.load2(data)


class LinkedAssetsTab(EntityTab):
	_widget_namex = 'LinkedAssetsTab'

	def __init__(self, parent, APPX, linked_entity_type, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/LinkedAssetsTab'
		import qshot.entities.asset.page.linked_assets_toolbar as module
		self.linked_entity_type = linked_entity_type
		super(LinkedAssetsTab, self).__init__(parent, APPX, 'Asset', config_page,
				                              initialView='gridView',
				                              toolbar_module = module)

	def load(self, data):
		from qshot.sql.model import Asset,Shot,Sequence
		if self.linked_entity_type=='Sequence':
			if data[0]['entity_type'] == 'Shot':
				ids = [x['sequence_id'] for x in data]
				ids = list(set(ids))
			else:
				ids = [x['id'] for x in data]

			assets = Asset.query(Asset.id)\
				          .filter(Asset.sequences.any(Sequence.id.in_(ids))).all()
		else:
			ids = [d['id'] for d in data]
			assets = Asset.query(Asset.id)\
				          .filter(Asset.shots.any(Shot.id.in_(ids))).all()

		asset_id = [x[0] for x in assets]
		conndition = {'conditions': {'conditions': [['id', 'is', asset_id]],
		                             'operator': 'and'}}
		self.content.GRID.LOADER.load17(conndition)



class LinkedTakesTab(EntityTab):
	_widget_namex = 'LinkedTakesTab'
	__debug = loggers.register_logger(_LOGNAME+'.LinkedTakesTab').debug

	def __init__(self, parent, APPX, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/LinkedTakesTab'
		#import qshot.entities.asset.page.linked_assets_toolbar as module
		super(LinkedTakesTab, self).__init__(parent, APPX, 'Take', config_page,
				                             initialView='gridView',
				                             toolbar_module = None)

	def load(self, entities):
		self.__debug('Load takes')
		# some kind of bug here, not always reproducible
		# seems after take is created, we may be passed the first row in shotlist,
		# not the actual one
		passed_id = entities[0]['id']
		parentPageSelection = self.HACKSHIT_EntityTabWidget.HACK_SHIT_daddy_Page.get_selected_entities()
		if parentPageSelection[0]['id'] != entities[0]['id']:
			entities = parentPageSelection
			raise Exception('Take tab AFTER CREATED mismatch')

		# stupid deprecated knerten hack>
		##if self.parent_page_config['projectname']=='knerten4':
		##	tb = self.content.toolBar
		##	if tb.KNERTEN_HACK_CUT.isChecked():
		##		fancyfilters = [['shots>#>Shot.id', 'is', [s['id'] for s in entities]]]
		##	elif tb.KNERTEN_HACK_NAME.isChecked():
		##		fancyfilters = [['name','is', [x['title'] for x in entities]],
		##		                ['status', 'is_not', 'omt']]
		##	else:
		##		fancyfilters = [['name','is', [x['title'] for x in entities]],
		##		                ['cut_in', 'smaller_or_equal', entities[0]['cut_in']],
		##		                ['cut_out', 'larger_or_equal', entities[0]['cut_out']],
		##		                ['shots>#>Shot.id', 'is', [s['id'] for s in entities]]]
		##else:
		# stupid bug: reload signal passed directly to grid, not through this tab
		fancyfilters = [['shots>#>Shot.id', 'is', [s['id'] for s in entities]],
	                    #['project_id','is', self.parent_page_config['project']['id']],
	                    ['status','is_not', 'planned']]
		print 'take fancyfilters #9e494', fancyfilters
		self.content.GRID.LOADER.load17(fancyfilters)

		##if self.parent_page_config['projectname']=='knerten4':
		##	tb = self.content.toolBar
		##	if tb.KNERTEN_HACK_CUT.isChecked():
		##		fancyfilters = [['shots>Shot.id', 'is', [s['id'] for s in data]]]
		##	elif tb.KNERTEN_HACK_NAME.isChecked():
		##		fancyfilters = [['name','is', [x['title'] for x in data]],
		##		                ['status', 'is_not', 'omt']]
		##	else:
		##		fancyfilters = [['name','is', [x['title'] for x in data]],
		##		                 ['shots>Shot.id', 'is', [s['id'] for s in data]]]
		##else:
		##	# stupid bug: reload signal passed directly to grid, not through this tab
		##	fancyfilters = [['shots>Shot.id', 'is', [s['id'] for s in data]],
		##		            #['project_id','is', self.parent_page_config['project']['id']],
		##		            ['status','is_not', 'planned']]
		####	if hasattr(self.content.toolBar, 'subtabLabel'):
		####		self.content.toolBar.subtabLabel.setText(
		####			','.join([x['code'] for x in data])[:100])
		##self.content.pageGrid.load(fancyfilters, LOAD_ID=LOAD_ID)

	def reload(self):
		raise Exception('reload')
		self.content.GRID.reload()


class ShotCardTab(EntityTab):
	_widget_namex = 'ShotCardTab'
	def __init__(self, parent, APPX, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/ShotCardTab'
		super(ShotCardTab, self).__init__(parent, APPX, 'ShotCard', config_page,
				                          initialView = None,
				                          toolbar_module = None)

	def build(self):
		class ShotcardToolbar(QtGui.QFrame):
			signal_tear_off = QtCore.pyqtSignal()
			signal_open_in_browser = QtCore.pyqtSignal()

			def __init__(self, parent):
				super(ShotcardToolbar, self).__init__(parent)
				lay = QtGui.QVBoxLayout(self)
				self.setLayout(lay)
				lay.setMargin(0)
				self.setContentsMargins(SPACE,SPACE,SPACE,SPACE)
				self.setMaximumWidth(30)

				butt3 = FlatHoverButt(self, width=25)
				butt3.clicked[bool].connect(lambda x: self.signal_open_in_browser.emit())
				butt3.setIcon(qicons2.apps.chrome.getQIcon())
				lay.addWidget(butt3)

				butt2 = FlatHoverButt(self, width=25)
				butt2.setIcon(qicons2.gui.open_in_new_window.getQIcon())
				lay.addWidget(butt2)
				butt2.hide()

				lay.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Minimum,
								              QtGui.QSizePolicy.Expanding))


		mainLayout = QtGui.QVBoxLayout(self)
		self.setLayout(mainLayout)
		widget = QtGui.QWidget(self)
		mainLayout.addWidget(widget)
		layout = QtGui.QHBoxLayout()
		widget.setLayout(layout)

		from qshot.qt.QtWebKit import QWebView
		self.content = QWebView(self)
		self.toolbar = ShotcardToolbar(self)
		layout.addWidget(self.content)
		layout.addWidget(self.toolbar)

		self.toolbar.signal_tear_off.connect(self.tear_off)
		self.toolbar.signal_open_in_browser.connect(self.open_in_browser)

	def load(self, data, dark_background=True):
		self.data = data
		html = self.get_html(self.data)
		self.content.setHtml(html)
		self.toolbar.show()

	def get_html(self, data, dark_background=True):
		import qshot.programs.dragon.shotcards.shotcard as shotcard
		html = shotcard.write(data)

		css_url = ('file:///' +  os.path.dirname(shotcard.__file__).replace('\\','/') +\
				   '/shotcard.css')
		html = html.replace('shotcard.css', css_url)

		if dark_background:
			html = html.replace(
				'<body style="font-family: Arial, Verdana, sans-serif; background-color:white">',
				'<body style="font-family: Arial, Verdana, sans-serif; background-color:rgb(88,88,88)">')
		return html

	def clear(self):
		self.content.setHtml('')

	def tear_off(self, *x):
		pass

	def open_in_browser(self):
		html = self.get_html(self.data, dark_background=False)
		page = Path().tempfile(suffix='.html')
		page.write(html)
		import webbrowser
		webbrowser.open_new_tab(page)

_base = qshot.qt.widgets.stateful.StatefulFrame
if _SPLITTABWIDGET:
	_base = _TabWidget

import qshot.qt.qtwidgets as qtw
class ExploreTab(_base):
	_widget_namex = 'Explore'
	__debug = loggers.register_logger(_LOGNAME+'.ExploreTab').debug
	signal_subtab_to_parent_2019 = QtCore.Signal(str, dict)

	def __init__(self, parent, APPX, config_page):
		from qshot.gui.explorer_widget import ExplorerWidget

		self.__debug('')
		self.DICT = self.__dict__
		self._qtw = {}
		tm = time.time()
		self.NAME = self._WIDGETNAMEX = config_page['name']+'/ExploreTab'
		super(ExploreTab, self).__init__(parent)
		self.setObjectName(self.NAME)
		self.appx = qshot.core.connect_to_app2(self, APPX, 'ExploreTab')

		self._qtw['layout'] = QtGui.QVBoxLayout(self)
		self._qtw['layout'].setMargin(0)
		self.setLayout(self._qtw['layout'])

		self.content = ExplorerWidget(self, self.appx, SUBTAB_ARGS=config_page,
		                              objectName=self._WIDGETNAMEX)
		self.content.signal_subtab_to_parent_2019.connect(
		    lambda *x: self.signal_subtab_to_parent_2019.emit(*x))
		self._qtw['layout'].addWidget(self.content)
		loggers.timing('Build', 'EntTab built ExploreTab', tm)

		self.contextLabel = qtw.Label(self, 'contextLabel', text=' ',
		                              parentLayout=self._qtw['layout'])
		self.contextLabel.setFixedHeight(20)
		self.content.treewidget.on_selection_changed\
		                       .connect(self._resolveContextTest)

	def clear(self):
		self.content.hide_widgets()

	def _resolveContextTest(self, files):
		if not files:
			self.contextLabel.setText(' ')
			return
		import qshot.context as ctx
		#reload(ctx)
		tm = time.time()
		try:
			context = ctx.context_from_path(files[0])
			tmm = round(time.time()-tm, 3)
			if not context:
				css = 'color:yellow'
				text = 'None'
			else:
				css = 'color:orange' if not context.step else 'color:lightgrey'
				text = context.text()
		except Exception as err:
			css = 'color:red'
			text = repr(err)
			#self.appx.raise_exception(err)
		self.contextLabel.setStyleSheet(css)
		self.contextLabel.setText(text)


_base = QtGui.QWidget
if _SPLITTABWIDGET:
	_base = _TabWidget

class __ProjectUsersTab(_base):
	_widget_namex = 'ProjectUsers'
##	signal_subtab_to_parent_2019 = QtCore.Signal(str, dict)
##
##	def __init__(self, parent, page_type, projectname, app_id, config_global):
##		tm = time.time()
##		super(ProjectUsersTab, self).__init__(parent)
##
##		kwargs = {'projectname': projectname,
##				  'app_id': app_id,
##				  'config_global': config_global}
##
##		from qshot.entities.user.page.user_page import Page
##
##		# build the BASIC version of the user page. This is so hacky that it hurts
##		self.content = ProjectUserTabGui(self, **kwargs)
##		self.content.build(subtabNameHack=True)
##
##		layout = QtGui.QVBoxLayout(self)
##		self.setLayout(layout)
##		layout.setMargin(0)
##		layout.addWidget(self.content.widget)
##		loggers.timing('Build SubTabs', 'EntTab built %s' % self.objectName(), tm)
##
##	def load(self, project_id):
##		import qshot.sql.model as m
##		# linked='users'
##		query = m.Project.query().filter(m.Project.id==project_id)
##		query = query.options(m.sq.orm.joinedload('users'))
##		entity = query.one()
##		linked_entities = entity.users
##		linked_entities = [e.extract() \
##				           for e in sorted(linked_entities, key=lambda x: x.firstname)]
##		self.content.pageGrid.LOADER.fillGrid(linked_entities, caller='ProjectUsersTab.load')
##		self._setDebugLabelText(entities)
##
##	def clear(self):
##		self.content.pageGrid.clear()

##import qshot.entities.user.page.user_page
##class ProjectUserTabGui(qshot.entities.user.page.user_page.Page):
##	_USER_IN_PROJECT_PAGE_HACK___auto_load = False
##	_USER_IN_PROJECT_PAGE_HACK___basic_layout = True


class ProjectFileSizes(_base):
	_widget_namex = 'ProjectFileSizes'
	_WIDGETNAMEX = 'ProjectFileSizes'
	signal_subtab_to_parent_2019 = QtCore.Signal(str, dict)

	def __init__(self, parent, config_page):
		tm = time.time()
		super(ProjectFileSizes, self).__init__(parent)
		from qshot.qt.QtWebKit import QWebView
		self.webView = QWebView()
		self.webView.setUrl(QtCore.QUrl(
			'file:///S:/foldersizes_reports/feature/knerten_03/report_qshot.html'))

		lay = QtGui.QVBoxLayout(self)
		lay.addWidget(self.webView)
		loggers.timing('Build SubTabs', 'EntTab built %s' % self.objectName(), tm)

	def clear(self):
		self.webView.setUrl(QtCore.QUrl(
			'file:///S:/foldersizes_reports/feature/knerten_03/report_qshot.html'))

	def load(self, project):
		report = project['report']
		if os.getenv('USERDOMAIN', '')=='knut' and report:
			report = report.replace('R:/qshot/foldersizes_reports', 'S:/foldersizes_reports')
		if report:
			self.webView.setUrl(QtCore.QUrl('file:///'+report+'/report_qshot.html'))
		else:
			self.clear()

if 1:
	def initNoteApp(self):
		import qshot.entities.note.note_application as note_application
		# hacky - when on note page, pass the main app, in order to do reload and stuff
		# maybe apps hould just be QObject and pass signals. Nooo
		#parentApp = parent_app = self.APP if self._NAME == 'HACK SHIT-Note' else None
		noteApp = note_application.NoteGuiApp(config_page = self.config_page,
			                                  parent_app = self.APP,
			                                  parent_widget = self.widget,
			                                  projectname = self.projectname)
		return noteApp

	# extracted some methods for easier merge to 3.0
	def buildNotePanel(self):
		# TOTAL GODDAMN REFACTOR 2016-09-14
		tm = time.time()
		if not hasattr(self, 'noteApp'):
			self.noteApp = initNoteApp(self)
		self.note_widget = self.noteApp.build(self.widget)
		loggers.time_build(tm, 'note widget')

		if self.page_type=='Note':
			def _onNoteUpdated(self, action, data):
				self.GRID.injectRows([x.extract() for x in data])
			self.noteApp.signals.note_updated.connect(lambda *x: _onNoteUpdated(self, *x))
		return self.note_widget

	def  buildFunkyMoviePanel(self, TAB):
		if not hasattr(self, 'HACKSHIT_EntityTab'):
			if config_projects.show_movie_panel(self.page_type,
				                                self.config_page['project']['id']):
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


##def demo():
##	mainWidget = QtGui.QWidget(None)
##	layout = QtGui.QVBoxLayout(mainWidget)
##	tabWidget = EntityTabWidget(mainWidget, _WIDGETNAMEX='sdlsdkjsd')
##	tabWidget._WIDGETNAMEX = 'boing'
##	layout.addWidget(tabWidget)
##
##	#(self, parent, APPX, SUBTAB_ARGS, HACK_SHIT_daddy_Page=None,
##	#             tabConfig=None, **kwargs):
##	tabWidget.setContentsMargins(5,5,5,5)
##	if not _SPLITTABWIDGET:
##		tabBar = tabWidget.tabBar()
##		tabBar.setExpanding(True)
##
##	qwidget = QtGui.QWidget
##	if _SPLITTABWIDGET:
##		qwidget = _TabWidget
##	#widget.setDocumentMode(True)
##	for x in ('a','b','c','d','e'):
##		tab = qwidget(tabWidget)
##		tabWidget.addTab(tab, x)
##
##	ARGS = {'name': 'shotcard',
##		    'projectname': '',
##		    'project': {},
##		    'app_id':('qshit','xxx'),
##		    'config_global': {}}
##
##	args = ARGS.copy(); args['name'] = 'explore'
##	tab = ExploreTab(tabWidget, args)
##	tabWidget.addTab(tab, 'Explore')
##
##	args = ARGS.copy(); args['name'] = 'shotcard'
##	tab = ShotCardTab(tabWidget, args)
##	tabWidget.addTab(tab, 'ShotCards')
##
##	return mainWidget
##
##if __name__=='__main__':
##	qapp = QtGui.QApplication([])
##	from qshot.qt.darkscheme import applyScheme
##	mainWidget = demo()
##	applyScheme(mainWidget)
##	mainWidget.show()
##	mainWidget.move(100,100)
##	qapp.exec_()
