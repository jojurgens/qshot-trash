# -*- coding: utf-8 -*-
import os, time
# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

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
from qshot.configg.gui import scheme
import qshot.lib.spyder.icon_manager as ima

import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)

TABNAMES = {
    'explore': 'fileBrowser',
    'version': 'Version',
    'shot': 'Shot',
    'gallery': 'Assetfile',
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




if CONFIG.SPLITTABWIDGET:
	from qshot.qt.widgets.splitTabWidget import SplitTabWidget, _TabWidget
	class __LazyWidgetBase(_TabWidget):
		pass
	class __EntityTabWidgetBase(SplitTabWidget):
		pass
else:
	class __LazyWidgetBase(QtGui.QWidget):
		pass
	class __EntityTabWidgetBase(QtGui.QTabWidget):
		pass

class LazyWidget(__LazyWidgetBase):
	signal_lazyWidgetBuilt = QtCore.Signal(str, str, object, object)

	def __init__(self, parent, build_method, whatsThisShit=''):#, widget_class_, **build_arguments):
		super(LazyWidget, self).__init__(parent)
		self._built = False
		self._build_method = build_method
		self._whatsThisShit = whatsThisShit

	def showEvent(self, event):
		super(LazyWidget, self).showEvent(event)
		if not self._built and self.height() > 100: # and parent stackedlayaout lalala
			self.build()

	def resizeEvent(self, event):
		super(LazyWidget, self).resizeEvent(event)
		if self.isVisible() \
		   and not self._built and self.height() > 100: # and parent stackedlayaout lalala
			self.build()

	def build(self):
		tm = time.time()
		if not self._built:
			tm = time.time()
			self.child_widget = self._build_method()
			self._built = True
			layout = QtGui.QVBoxLayout(self)
			self.setContentsMargins(SPACE,SPACE,SPACE,SPACE)
			layout.setContentsMargins(SPACE,SPACE,SPACE,SPACE)
			layout.addWidget(self.child_widget)

			print '\n\nBUILT LAZY TAB', self.child_widget.__class__.__name__, round(time.time()-tm, 3)
			loggers.TIMING['subTabs'].setdefault(self._whatsThisShit[0], [])
			loggers.TIMING['subTabs'][self._whatsThisShit[0]].append(time.time()-tm)

			self.signal_lazyWidgetBuilt.emit(self._whatsThisShit[0], self._whatsThisShit[1],
						                     self, self.child_widget)
		return self.child_widget



class EntityTabWidget(__EntityTabWidgetBase):
	__debug = loggers.register_logger(_LOGNAME+'.EntityTabWidget').debug
	__info  = loggers.register_logger(_LOGNAME+'.EntityTabWidget').info
	__critical  = loggers.register_logger(_LOGNAME+'.EntityTabWidget').critical

	signal_subTabs_lazyWidgetBuilt = QtCore.Signal(object, str, str, object, object)
	"""Emits TabWidget, code, label, LazyWidget, Widget"""

	def __init__(self, parent, SUBTAB_ARGS, HACK_SHIT_daddy_Page=None,
	             MEGA=None, tabConfig=None, **kwargs):
		self.__debug('')
		self._DICT = self.__dict__
		self.config_page = SUBTAB_ARGS.pop('config_page')
		self._WIDGETNAMEX = self.config_page['name'] + '/SubTabs'
		self.HACK_SHIT_daddy_Page = HACK_SHIT_daddy_Page
		self.LOAD_ID = None

		#-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-
		if qshot.MEGA and not MEGA:
			raise RuntimeError('MEGA')
		if MEGA and not qshot.MEGA:
			raise RuntimeError('MEGA')
		self.APP = MEGA
		#-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-
		#qshot._get_app_from_parent(pa

		self._stopMotion = self.config_page['project'].get('technique') == 'Stop Motion'

		super(EntityTabWidget, self).__init__(parent,
				                              objectName=self._WIDGETNAMEX)

		if not CONFIG.SPLITTABWIDGET:
			self.tabBar().setObjectName('EntityTabs-tabBar')
			self.setFrameStyle(QtGui.QFrame.NoFrame)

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
		self._last_load_data = {}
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

	def _mouseReleasedJJhack(self, pos):
		if self._tabPosition in (QtGui.QTabWidget.West, QtGui.QTabWidget.East):
			if self.width() < 40:
				self.__debug('expand subTabs')
				splitter = self.parent().parent().parent()
				splitter.setSizes([splitter.width()-300, 300])
				#daddy.setMinimumWidth(200)
				QtGui.QApplication.processEvents()
				#daddy.setMinimumWidth(0)
		elif self.height() < 40:
			self.__debug('expand subTabs')
			splitter = self.parent().parent()
			splitter.setSizes([splitter.height()-300, 300])
			QtGui.QApplication.processEvents()
			#daddy.setMinimumHeight(0)

	def _getTabConfig(self):
		return self._TabConfig_class(self)

	def setGeometry(self, *x):
		super(EntityTabWidget, self).setGeometry(*x)

	has_asset_shot = [u'big_buck_bunny', u'dmt', u'knerten_02', u'knutsen',
		              u'pombar_2010_watermonster', u'solan', u'solan2', 'odd',
		              u'solan2_animatic35', u'test_project', 'hakkebakke',
	                  'hakkebakke_purgatory','elias']


	def _buidLazyTabs(self):
		for code, config in self._tabConfig.TABS:
			if isinstance(config, dict):
				class_ = config['class']
				args = config.get('args',{})
				self.addLazyTab(config['class'], config['code'], config['name'],
								config['icon'], **args)
			else:
				config()


	def addLazyTab(self, class_, tabname, label, icon, **kwargs):
		self.__debug('%s %s' % (class_.__name__, tabname))
		def build_method():
			self.tabs[tabname] = class_(self, config_page=self.config_page, **kwargs)
			self.tabs[tabname].fuckName = tabname
			#self.lazyTabs[tabname].tabBar().DADDY_HACK = self
			return self.tabs[tabname]
		lazyWidget = LazyWidget(self, build_method, (tabname, label))
		def ghgh(*x):
			self.signal_subTabs_lazyWidgetBuilt.emit(*x)
		lazyWidget.signal_lazyWidgetBuilt.connect(
			lambda *x: ghgh(self, *x))
		self.addTab(lazyWidget, icon, label)
		self.tabs[tabname] = lazyWidget
		self.lazyTabs[tabname] = lazyWidget

	def visibleTabs(self):
		visibleTabs =  [t for t in self.tabs.values() if t.isVisible()]
		return visibleTabs

##	def focusInEvent(self):
##		tab = self.visibleTabs()
##		if hasattr(tab, 'content'):
##			tab.content.setFocus()
##		else:
##			tab.setFocus()

	def mainShitWidget(self):
		tab = self.visibleTabs()
		if tab:
			try:
				return tab.mainShitWidget()
			except:
				print 'FOUND NO MAIN TAB'
				return tab

	def clearTabs(self):
		self.__debug('EntityTabWidget.clearTabs() start')
		#return
		for tab in self.tabs.values():
			if not isinstance(tab, LazyWidget):
				tab.clear()
		self.__debug('EntityTabWidget.clearTabs() done')

	def _on_current_changed(self, *x):
		"""Load data after switching tabs."""
		# TODO 2015-02-23: This isn't actually needed once initial load is done
		# TODO 2015-02-23: Fix when expanding previously hidden subtabs
		if self._last_load_data:
			self.load(**self._last_load_data)


	def LOAD(self, func, *args, **kwargs):
		# just route loads through here so we can set breakpoints in one place
		func(*args, **kwargs)

	def load(self, data, projectname='', seqname='', what='', caller=''):
		self.__debug('len(data)=%s, projectname=%s, seqname=%s, what=%s' \
				     % (len(data), projectname, seqname, what))
		self._last_load_data = {'data':data, 'projectname':projectname,
				                'seqname':seqname, 'what':what}

		visibleTabs = self.visibleTabs()
		if not visibleTabs:
			self.visibleTabs()

		if not visibleTabs \
		   or isinstance(visibleTabs, LazyWidget) \
		   or self.height() < 50 \
		   or self.width() < 50:
			self.__debug('no entity_tabs visible')
			return

		if not data:# or len(data)!=1:
			self.setDisabled(True)
			self.__debug('no data; abort entity_tabs.load')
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

		if LOAD_FIRST:
			loadData = [data[0]]
		elif LOAD_LAST:
			loadData = [data[-1]]
		else:
			loadData = data
		allData = data

		for tab in visibleTabs:
			tab_name = tab._widget_namex

			self.setEnabled(True)
			page_type = self.SUBTAB_ARGS['page_type']

			if tab_name == 'Explore':
				self.loadExploreTab(page_type, what, loadData)

			elif page_type=='Task' and tab_name=='Version':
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
				_HELLO = 14
				self.LOAD(tab.content.loadManager.megaLoad,
				          filters, clear=False,
				          caller='EntityTabWidget', load_secret='ejdiejd2')

			elif tab_name == 'ShotCardTab':
				self.LOAD(tab.load, allData)
			else:
				self.LOAD(tab.load, allData)


	def loadExploreTab(self, page_type, what, data, dev=False):
		tm = time.time()
		self.__info('ExploreTab.load start')
		if what:
			what

		def LOAD(*args, **kwargs):
			self.tabs[TABNAMES['explore']].content.set_shitfucker(*args, **kwargs)

		import qshot.sql.model as m
		if page_type=='Task':
			if data[0]['link_type']=='Shot':
				if data[0]['shot_id']:
					# so fokking ugly - query for every click
					shot = m.Shot.find_one(m.Shot.id==data[0]['shot_id'])

					shotdata = shot.extract()
				self.current_sequence = shot['seqname']
				_HELLO = 15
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
			##				visi	ble_tab.content.load(filters, clear=False, caller='EntityTabWidget')
			_HELLO = 17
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
				_HELLO = 21
				LOAD('Shot', what, data,
					 projectname=self.SUBTAB_ARGS['projectname'],
					 seqname=seqname)
			else:
				self.current_sequence  = data[0]['seqname']
				_HELLO = 22
				LOAD('Shot', what, data,
					 projectname = data[0]['projectname'],
					 seqname = data[0]['seqname'],
					 shotname = data[0]['code'])

		else:
			LOAD(page_type, None, data)
		self.__info('ExploreTab.load done - %s seconds'%round(time.time()-tm, 4))

	# 2.5:
	"""
	
		if self.config_page['projectname'] != 'knerten4':
			self.tabs['Explore'].content.set_shitfucker(page_type, None, data)
			self.__info('ExploreTab.load done - %s seconds'%round(time.time()-tm, 4))

	"""
	def setDefaultSize(self, width, height):
		print 'SET DEFAULT SIZE', width, height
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
		frame = pageLayout.centerSplitter_topWidget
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

	_OVERRIDE_TOOLBAR_FIX_THIS = None
	__debug = loggers.register_logger(_LOGNAME+'.EntityTab').debug

	def __init__(self,
		         parent,
		         page_type,
		         parent_page_config,
		         initialView = 'boxView',
		         sortBy = '',
		         grouping_NEW_CONFIG = '',
	             MEGA = None,
		         #config_page = None,
		         toolbar_module = None):
		# DEBUG 2016-02-20: all the derrived classes only pass parent, page_type,
		# parent_page_config and page_type is already set as _widget_namex
		# 2016-03-04 - ALSO pass APP

		#-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-
		if not MEGA:
			# fuckit, deal w later
			self.APP = qshot._get_app_from_parent(parent)
		else:
			self.APP = MEGA
		#-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-

		if page_type != self._widget_namex:
			print qshot.ArgumentError('page_type != self._widget_namex > %s %s' % (page_type, self._widget_namex))
			# initialView != 'boxView' or toolbar_module
		if grouping_NEW_CONFIG and page_type!='FileStructure':
			raise qshot.ArgumentError('bla bla bla')
		tm = time.time()
		super(EntityTab, self).__init__(parent)

		self.__debug('')
		self._built = False
		self._page_type = page_type
		#if config_page and not self.config_page:
		#	self.config_page = config_page # remove from subclass inits

		if self._widget_namex in ('','SET IN SUBCLASS'):
			raise Exception('must set _widget_namex')
		self.setObjectName(self._widget_namex)

		try:
			self.HACKSHIT_EntityTabWidget_Page = parent.HACK_SHIT_daddy_Page
		except:
			self.HACKSHIT_EntityTabWidget_Page = 'ERROR 939230'
		self.HACKSHIT_EntityTabWidget = parent
		self.parent_page_config = parent_page_config

		config_page = {
			'has_sidebar': False,
			'has_details': False,
			'has_subtabs': False,
			'has_notes': False,
			'main_area_tabs': False,
			'gridConfig':{
				'sortBy': sortBy,
				'grouping_NEW_CONFIG': grouping_NEW_CONFIG,
		        'columnOverrides': {'widthOverride': {'thumbnail': 30}}
		    }
		}

		if toolbar_module:
			config_page['classes2'] = {'toolbar': toolbar_module}

		self.args = dict(
			project     = parent_page_config['project'],
			projectname = parent_page_config['projectname'],
			app_id      = parent_page_config['app_id'],
			config_global = parent_page_config['config_global'],
			initialView = initialView,
			pageObjectName = self._WIDGETNAMEX + '/page',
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
		self.__debug('')
		if self._page_type == 'PublishEvent':
			# goddamn hack - just import explicitely when using custom module locations
			import qshot.apps.published.publishevent.publishevent_page as page_module
		else:
			page_module = qshot._get_page_module(self._page_type,
			                                     self.parent_page_config['projectname'],
			                                     'page')

		self.content = page_module.Page(self, **self.args)

		self.content.HACKSHIT_EntityTabWidget_Page = self.HACKSHIT_EntityTabWidget_Page
		self.content.HACKSHIT_EntityTabWidget = self.HACKSHIT_EntityTabWidget
		self.content.HACKSHIT_EntityTab = self
		self.content.build()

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
		self.__debug('clear %s'%self._WIDGETNAMEX)
		if self._built:# bug737 lazy showEvent buyild not working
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


class TabConfig(object):
	def __init__(self, daddy):
		self.daddy = daddy
		self.parentPageType = self.daddy.parentPageType
		self.config_page = self.daddy.config_page
		self.TABS = []
		self._tabConfig()


	def _tabConfig(self):
		pageType = self.parentPageType
		project = self.config_page['project']

		STOPMOTION = self.config_page['project']['technique']=='Stop Motion'
		TABS = self.TABS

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
		if pageType in ('Project', 'Asset', 'Sequence', 'Task', 'Shot', 'Assetfile')\
		   and not (pageType=='Shot' and STOPMOTION):
			TABS.append([TABNAMES['gallery'], self._addGalleryTab])

		# FileStructure
		if pageType == 'Asset'\
		   and qshot.BETA_26['filestructure']:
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
		if pageType in ('Asset','Shot', 'Take', 'Version', 'Movie', 'Assetfile', 'Task'):
			TABS.append([TABNAMES['task'], self._addLinkedTasksTab])

		# ShotCards
		if pageType == 'Shot' and STOPMOTION:
			TABS.append([TABNAMES['task'], self._addShotCardstab])

		# Sequence > SmCuts
		if pageType == 'Sequence' and STOPMOTION:
			TABS.append([TABNAMES['smcuts'], self._addSmCutsTab])

		if pageType == 'Shot' and STOPMOTION:
			TABS.append([TABNAMES['take'], self._addLinkedTakesTab])
		return TABS

	def _tabConfig_addLinkedAssetSeqShot(self, TABS):
		def tooltip(tab, tip):
			if 'qshot-dev' in __file__:
				tab.setToolTip(tip)
		project = self.config_page['project']
		track_asset_shot     = project['config'].get('track_asset_shot', True)
		track_asset_sequence = project['config'].get('track_asset_sequence', True)

		if self.parentPageType == 'Shot':
			# Shot page Asset tab
			linked_entity_type = ['Sequence','Shot'][track_asset_shot]
			if track_asset_shot or track_asset_sequence:#self.config_page['projectname'] in self.has_asset_shot:
				TABS.append([TABNAMES['ASSLIST_ON_SHOTPAGE'],
				             {'class': LinkedAssetsTab,
				              'code': TABNAMES['ASSLIST_ON_SHOTPAGE'],
				              'name': 'Assets',
				              'icon': qicons2.shotgun.Asset.QIcon,
				              'tip': TABNAMES['ASSLIST_ON_SHOTPAGE'] +linked_entity_type,
				              'args': {'linked_entity_type': linked_entity_type}}])

		elif self.parentPageType == 'Sequence':
			# Seq page Asset tab
			if self.config_page['projectname'] == 'knutsen':
				TABS.append([TABNAMES['ASSLIST_ON_SEQPAGE'], {'class': LinkedAssetsTab,
								                  'code': TABNAMES['ASSLIST_ON_SEQPAGE'],
								                  'name': 'Assets (seq)',
								                  'icon': qicons2.shotgun.Asset.QIcon,
								                  'args': {'linked_entity_type': 'Sequence'}}])

			elif track_asset_shot:# self.config_page['projectname'] in self.has_asset_shot:
				TABS.append([TABNAMES['ASSLIST_ON_SEQPAGE'], {'class': SeqTab_Linked_Assets,
								                  'code': TABNAMES['ASSSHOTLIST_ON_SEQPAGE'],
								                  'name': 'Assets (shot)',
								                  'icon': qicons2.shotgun.Asset.QIcon}])

		elif self.parentPageType == 'Asset':
			# Asset oage Seq/Shpt tabs 'Sequences'
			if track_asset_sequence:#self.config_page['projectname'] in self.has_asset_shot:
				TABS.append([TABNAMES['SEQLIST_ON_ASSPAGE'], {'class': SeqList_on_AssPage,
								                  'code': TABNAMES['SEQLIST_ON_ASSPAGE'],
								                  'name': 'Sequences',
								                  'icon': qicons2.qshot.Sequence.QIcon}])

			if track_asset_shot:
				TABS.append([TABNAMES['SHOTLIST_ON_ASSPAGE'], {'class': ShotList_on_AssPage,
								                   'code': TABNAMES['SHOTLIST_ON_ASSPAGE'],
								                   'name': 'Shots',
								                   'icon': qicons2.shotgun.Shot.QIcon}])


	def _addExploreTab(self):
		self.daddy.addLazyTab(ExploreTab, TABNAMES['explore'], 'File Browser',
		                      ima.icon('browse_tab'))

	def _addGalleryTab(self):
		title = ['Gallery',' Related Images '][self.parentPageType=='Assetfile']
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
				              ['Tasks','Related Tasks'][self.parentPageType in ('Assetfile', 'Task')],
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

	def _addQTakeTab(self):
		self.daddy.addLazyTab(QTakeTab, 'QTake', 'QTake',
				              qicons2.qshot.take.getQIcon())

	def _addWhateverTab(self):
		if self.config_page['page_type'] == 'Config':
			import qshot.entities.config.page.config_page as page
			self.daddy.addLazyTab(page.EditDataWidget,
						          'Edit', 'Edit',
						          qicons2.actions.edit_document.getQIcon())
		else:
			class CockWidget(QtGui.QWidget):
				def __init__(self, parent, *x, **xx):
					super(CockWidget, self).__init__(parent)
			self.daddy.addLazyTab(CockWidget,
						          'AnalSverd', 'AnalSverd',
						          qicons2.icons.bug.getQIcon())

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


class SidebarRight(EntityTabWidget):

	class SidebarRight_TabConfig(TabConfig):
		def __init__(self, daddy):
			self.daddy = daddy
			self.parentPageType = self.daddy.parentPageType
			config = self.config_page = self.daddy.config_page
			self.TABS = []

##			if config['has_details']:
##				#self.sidePanel.addDetailsTab(self.details)
##				self.details = self._build_sidebar_details_form()
##				self.sidePanel.tabWidget.addTab(self.details,
##					                            qicons.gui.form.getQIcon(),
##					                            self.config_page['page_type'] + ' Details')

			if config.get('has_notes'):
				self.TABS.append(['Note', self._addNoteTab])

			if config['has_movie'] and not config['is_subtab']:
				self.TABS.append(['Movie', self._addMovieTab])

			if config.projectname in ('solan2','hakkebakke'):
				self.TABS.append(['QTake', self._addQTakeTab])
##				if qshot.LoggedInUser.name.lower() in ('jo','angel','hugo','carl'):
##					import qshot.gui.pages.entity_page_SCRATCH as SCRATCH
##					SCRATCH.addDragonframeTab(self, self.TABS)

##			#self.TABS.append(['AnalSverd', self._addWhateverTab])
			if self.parentPageType=='PublishFile':
				# I know - how to actually add tabs is pretty confusing and done in several ways
				self.TABS.append(['PublishEvent', self._addPublishEventTab])

		def _addPublishEventTab(self):
			import qshot.apps.published.projectfile.projectfile_entity_tabs as tabs
			self.daddy.addLazyTab(tabs.PublishEventTab,
				                  'PublishEvent', 'Publish/Save',
				                  qicons.actions.save_grey.getQIcon())


	def _getTabConfig(self):
		return self.SidebarRight_TabConfig(self)

##	def load(self):
##		self


class QTakeTab(EntityTab):
	_widget_namex = 'Qtake'
	def __init__(self, parent, config_page):
		#self.__debug('')
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/QTakeTab'
		super(QTakeTab, self).__init__(parent, 'Shot', config_page)

	def build(self):
		import qshot.ui.take_panel_ui as take
		self.content = QtGui.QScrollArea(self)
		ui = take.Ui_ScrollArea()
		ui.setupUi(self.content)


class NoteTab(EntityTab):
	_widget_namex = 'NoteTab'
	def __init__(self, parent, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/NoteTab'
		super(NoteTab, self).__init__(parent, 'NoteTab', config_page)

	def build(self):
		if self.parent_page_config.page_type == 'Cut':
			# the cut page shows notes for shots
			config_page = self.parent_page_config.copy()
			config_page['page_type'] = 'Shot'
		else:
			config_page = self.parent_page_config

		import qshot.entities.note.note_sidepanel as note_sidepanel
		noteWidget = note_sidepanel.NoteWidget(self, config_page)
##		_loggers.timing('Build', 'note widget', tm)

		#if CONFIG2.note_space:
		noteWidget.setContentsMargins(5,10,5,5) # ltrb
		#else:
		#	noteWidget.setContentsMargins(5,5,5,5) # ltrb
# / 2.3.8 conflict
				# reparent the Note header thing to top of layout
				#rightSideLayout.insertWidget(0, self.note_widget.noteHeaderWidget)
	##			notewidget.noteHeaderWidget.setFixedHeight(27)
	##			pixmap = pixmap.transformed( QtGui.QMatrix().rotate(180))

##		self.tabWidget.addTab(noteWidget,
##		                      qicons.qshot.Note.getQIcon(),
##		                      'Notes')

##		if hasattr(self.tabWidget,'tearOff'):
##			noteWidget.tearoffButton.clicked.connect(self.tabWidget.tearOff)
##		self.tabs['Note']  = noteWidget
##		self.noteTab = noteWidget

# removed old parent title_label above tabs
##		# parent the note label to the top of the sidePanel, above the tabWidget
##		try:
##			self.layout().insertWidget(0, noteWidget.noteHeaderWidget)
##			noteWidget.noteHeaderWidget.setMinimumHeight(40)
##			noteWidget.noteHeaderWidget.setMaximumHeight(40)
##			noteWidget.setContentsMargins(SPACE,SPACE,SPACE,SPACE)
##			noteWidget.layout().setContentsMargins(SPACE,SPACE,SPACE,SPACE)
##		except:
##			pass
##		#noteWidget.noteHeaderWidget.setStyleSheet('background-color:lightBlue')
##		#return noteWidget
		self.content = noteWidget

		if self.parent_page_config.page_type == 'Note':
			'''Extends ``EntityPage._build_note_panel``. Hides the grid that is normally shown
			in the Note sidebar and rearranges the furniture slightly. This is just a
			quick hack to get the NodeSideBar to work with the minuimum of fuzz on the
			main Note page.'''
			#super(Page, self)._build_note_panel()
			noteWidget.GRID.CONTROLLER.gridView.hide() # need a method for this
			noteWidget._set_show_closed_notes_visibility(False)

			def request_reload(ids, caller):
				print "NoteWidget requested refresh on %s. Emitted by '%s'" % (ids, caller)
				self.reloadGrid(caller, force_load=ids,
								emit_selection_changed=True)

			noteWidget.signal_note_saved.connect(request_reload)
			noteWidget.GRID.HACK_SHOW_CLOSED_NOTES = True
			noteWidget.signal_note_closed.connect(request_reload)
			noteWidget.signal_note_opened.connect(request_reload)

	def load(self, sourcedata):
		# TODO: Better testing of whether it's visible
		import qshot.entities.note.note_sidepanel_scratch as note_sidepanel_scratch
		if CONFIG.debug['reload_notes']:
			reload(note_sidepanel_scratch)#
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

	def __init__(self, parent, config_page):
		self.__debug('')
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/LinkedShotsTab'
		super(LinkedShotsTab, self).__init__(parent, 'Shot', config_page)


	def load(self, data):
		# VERSION TAB REFACTOR THIS, MAN!
		filters = {'conditions': {
			'conditions': [['sequence_id', 'is', [d['id'] for d in data]]],
			'operator': 'and'}}
		self.content.loadManager.load(filters, clear=False, caller='LinkedShotsTab')


class SeqList_on_AssPage(EntityTab):
	_widget_namex = 'Linked_Asset_to_Seqs'
	__debug = loggers.register_logger(_LOGNAME+'.SeqList_on_AssPage').debug

	def __init__(self, parent, config_page):
		self.__debug('')
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/SeqList_on_AssPage'
		super(SeqList_on_AssPage, self).__init__(parent, 'Sequence', config_page)


	def load(self, data):
		# VERSION TAB REFACTOR THIS, MAN!
		ids = map(str, [x['id'] for x in data])
		if data[0]['projectname']=='knutsen': # if track_assets_on=='Sequence'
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

	def __init__(self, parent, config_page):
		self.__debug('')
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/SeqTab_Linked_Assets'
		super(SeqTab_Linked_Assets, self).__init__(parent, 'Asset', config_page)


	def load(self, data):
		# VERSION TAB REFACTOR THIS, MAN!
		if data[0]['projectname']=='knutsen': # if track_assets_on=='Sequence'
			raise Exception('not on knutsen')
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

	def __init__(self, parent, config_page):
		self.__debug('')
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/ShotList_on_AssPage'
		super(ShotList_on_AssPage, self).__init__(parent, 'Shot', config_page)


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



SHOW_SUBPANEL = False
class LinkedVersionsTab(EntityTab):
	_widget_namex = TABNAMES['version']
	__debug = loggers.register_logger(_LOGNAME+'.LinkedVersionsTab').debug

	def __init__(self, parent, config_page):
		self.__debug('')
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/' + TABNAMES['version']
		super(LinkedVersionsTab, self).__init__(parent, TABNAMES['version'], config_page)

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
		self.content.GUI.toolBar.signal_toolbar_step_selected.connect(
			self._on_steps_changed)

	def _on_steps_changed(self, steps):
		#if hasattr(self.content, 'SUBTAB_PARENT_ENTITIES_HACK'):
		parentPageSelected = self.HACKSHIT_EntityTabWidget_Page.page.selectedEntities()
		if parentPageSelected:
			self.load(parentPageSelected)

SHOW_SUBPANEL = False
class LinkedTasksTab(EntityTab):
	_widget_namex = 'Task'
	__debug = loggers.register_logger(_LOGNAME+'.LinkedTasksTab').debug

	def __init__(self, parent, config_page):
		self.__debug('')
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/LinkedTasksTab'
		self.__debug(self._WIDGETNAMEX)
		super(LinkedTasksTab, self).__init__(parent, 'Task', config_page,
				                             initialView='gridView', sortBy='SORT_FIELD')

	def load(self, data):
		# todo: move these queries to reader, and use new style api.find
		self.__debug(self._WIDGETNAMEX)
		from qshot.sql.model import Task, _or

##		ids = [e['id'] for e in data]
##		page_type = self.parent_page_config['page_type']
##		if not ids:
##			self.content.clear()
##			return
##		if page_type=='Assetfile':
##			data = data[0]
##			if data['link_type'] in ('Project','Sequence'):
##				self.content.clear()
##			elif data['link_type'] == 'Asset':
##				#ids = set([e['asset_id'] for e in data])
##				records = Task.find(Task.asset_id==data['asset_id'])
##			elif data['link_type'] == 'Shot':
##				records = Task.find(Task.shot_id==data['shot_id'])
##		elif page_type=='Asset':
##			records = Task.find(Task.asset_id.in_(ids))
##		elif page_type=='Shot':
##			records = Task.find(Task.shot_id.in_(ids))
##		elif page_type=='Task':
##			asset_ids = [e['asset_id'] for e in data if e['asset_id']]
##			shot_ids = [e['shot_id'] for e in data if e['shot_id']]
##
##			if asset_ids and shot_ids:
##				records = Task.find(_or(Task.asset_id.in_(asset_ids),
##								         Task.shot_id.in_(shot_ids)))
##			elif asset_ids:
##				records = Task.find(Task.asset_id.in_(asset_ids))
##			elif shot_ids:
##				records = Task.find(Task.shot_id.in_(shot_ids))

		ids = [e['id'] for e in data]
		page_type = self.parent_page_config['page_type']
		if not ids:
			self.content.clear()
			return
		records = None
		if page_type=='Assetfile':
			data = data[0]
			if data['link_type'] in ('Project','Sequence'):
				self.content.clear()

			elif data['link_type'] == 'Asset':
				#ids = set([e['asset_id'] for e in data])
				result = api.find('Task', Task.asset_id==data['asset_id'])
				result2 = api.find('Task', ['asset_id','is',ids])
				print 'LinkedTasksTab.load() - extra debug query 1'
				assert result == result2

			elif data['link_type'] == 'Shot':
				result = api.find('Task', Task.shot_id==data['shot_id'])
				result2 = api.find('Task', ['shot_id','is',ids])
				print 'LinkedTasksTab.load() - extra debug query 2'
				assert result == result2

		elif page_type=='Asset':
			result = api.find('Task', Task.asset_id.in_(ids))
			result2 = api.find('Task', ['asset_id','is',ids])
			print 'LinkedTasksTab.load() - extra debug query 3'
			assert result == result2

		elif page_type=='Shot':
			result = api.find('Task', Task.shot_id.in_(ids))
			result2 = api.find('Task', ['shot_id','is',ids])
			print 'LinkedTasksTab.load() - extra debug query 4'
			assert result == result2

		elif page_type=='Task':
			asset_ids = [e['asset_id'] for e in data if e['asset_id']]
			shot_ids = [e['shot_id'] for e in data if e['shot_id']]

			if asset_ids and shot_ids:
				result = api.find('Task', _or(Task.asset_id.in_(asset_ids),
								              Task.shot_id.in_(shot_ids)))
				result2 = api.find('Task', {'conditions':  [['shot_id','is',shot_ids],
				                                            ['asset_id','is',asset_ids]],
								            'operator': 'or'})
				print 'LinkedTasksTab.load() - extra debug query 5'
				assert result == result2

			elif asset_ids:
				result = api.find('Task', Task.asset_id.in_(asset_ids))
				result2 = api.find('Task', ['asset_id','is',asset_ids])
				print 'LinkedTasksTab.load() - extra debug query 6'
				assert result == result2

			elif shot_ids:
				result = api.find('Task', Task.shot_id.in_(shot_ids))
				result2 = api.find('Task', ['shot_id','is',shot_ids])
				print 'LinkedTasksTab.load() - extra debug query 7'
				assert result == result2

		elif page_type=='Movie':
			shot_ids = set([x['shot_id'] for x in data])
			result = api.find('Task', Task.shot_id.in_(shot_ids))
			result2 = api.find('Task', ['shot_id','is',shot_ids])
			print 'LinkedTasksTab.load() - extra debug query 8'
			assert result == result2

		elif page_type=='Version':
			shot_ids = set([x['shot_id'] for x in data])
			result = api.find('Task', Task.shot_id.in_(shot_ids))
			result2 = api.find('Task', ['shot_id','is',shot_ids])
			print 'LinkedTasksTab.load() - extra debug query 9'
			assert result == result2

		elif page_type=='Take':
			print 'Take page tasks disabled'
			return

		if not result.execute(True):
			self.content.clear()
			return
		result.sort_by(['link','step'], in_place=True)

##		import qshot.config_tasks as config_tasks
##		#extract = [e.extract() for e in result]
##		extract = config_tasks.sort_tasks_by_step(result.raw)
##		for i, e in enumerate(extract):
##			e['SORT_FIELD'] = i

# todo:
##		if CONFIG.TASK_TOTAL:
##			from qshot.api.find import QueryResult2
##			result = QueryResult2({
##			    'result':    result,
##			    'data':       extract
##			})
##			self.content.GRID._afterLoad(result, caller='LinkedTasksTab.load')
##		else:
		self.content.GRID.LOADER._afterLoad(result, caller='LinkedTasksTab.load')


class TabBar(QtGui.QTabBar):
	pass

class AssetfileTab(EntityTab):
	_widget_namex = TABNAMES['gallery']

	def __init__(self, parent, config_page, link_type):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/' + TABNAMES['gallery']
		self._link_type = link_type
		super(AssetfileTab, self).__init__(parent, TABNAMES['gallery'], config_page)

	def build(self):# bug737 lazy showEvent buyild not working
		super(AssetfileTab, self).build()
		self.content.link_type = self._link_type # hack hack hack
		#self.setAcceptDrops(True)

	def load(self, data):
		self.content.load2(data)

	def load_siblings(self, data):
		self.content.load2(data)


class LinkedAssetsTab(EntityTab):
	_widget_namex = 'LinkedAssetsTab'

	def __init__(self, parent, linked_entity_type, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/LinkedAssetsTab'
		import qshot.entities.asset.page.linked_assets_toolbar as module
		self.linked_entity_type = linked_entity_type
		super(LinkedAssetsTab, self).__init__(parent, 'Asset', config_page,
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

			assets = Asset.query(joinedload=['tasks'])\
				.filter(Asset.sequences.any(Sequence.id.in_(ids))).all()
		else:
			ids = [d['id'] for d in data]
			assets = Asset.query(joinedload=['tasks'])\
				.filter(Asset.shots.any(Shot.id.in_(ids))).all()

		# no, you twat
		##self.content.loadManager.megaLoad(
		##    [[self.linked_entity_type.lower()+'_id','is',ids]])

		assets = [a.extract() for a in assets]
		import api.entitylist
		asset_entities = map(api.entitylist.AssetEntity, assets)
		assetlist = api.entitylist.AssetList()
		assetlist._inject_data(asset_entities)
		self.content.GRID._afterLoad(assetlist, caller='LinkedAssetsTab.load')



class LinkedTakesTab(EntityTab):
	_widget_namex = 'LinkedTakesTab'

	def __init__(self, parent, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/LinkedTakesTab'
		#import qshot.entities.asset.page.linked_assets_toolbar as module
		super(LinkedTakesTab, self).__init__(parent, 'Take', config_page,
				                             initialView='gridView',
				                             toolbar_module = None)

	def load(self, data):
		try:
			# some kind of bug here, not always reproducible
			# seems after take is created, we may be passed the first row in shotlist,
			# not the actual one
			passed_id = data[0]['id']
			parentPageSelection = self.HACKSHIT_EntityTabWidget.HACK_SHIT_daddy_Page.get_selected_entities()
			if parentPageSelection[0]['id'] != data[0]['id']:
				data = parentPageSelection
				print 'Take tab AFTER CREATED mismatch'
		except:
			pass

		# stupid bug: reload signal passed directly to grid, not through this tab
		fancyfilters = [['shots>#>Shot.id', 'is', [s['id'] for s in data]],
				        #['project_id','is', self.parent_page_config['project']['id']],
				        ['status','is_not', 'planned']]
##		if hasattr(self.content.toolBar, 'subtabLabel'):
##			self.content.toolBar.subtabLabel.setText(
##				','.join([x['code'] for x in data])[:100])
		self.content.GRID.LOADER.load(fancyfilters)

	def reload(self):
		raise Exception('reload')
		self.content.GRID.reload()


class ShotCardTab(EntityTab):
	_widget_namex = 'ShotCardTab'
	def __init__(self, parent, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/ShotCardTab'
		super(ShotCardTab, self).__init__(parent, 'ShotCard', config_page,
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
if CONFIG.SPLITTABWIDGET:
	_base = _TabWidget

class ExploreTab(_base):
	_widget_namex = 'Explore'
	__debug = loggers.register_logger(_LOGNAME+'.ExploreTab').debug

	def __init__(self, parent, config_page):
		self.__debug('')
		tm = time.time()
		self._WIDGETNAMEX = config_page['name']+'/ExploreTab'
		super(ExploreTab, self).__init__(parent)
		for k in ('projectname', 'app_id', 'config_global'):
			assert k in config_page

		layout = QtGui.QVBoxLayout(self)
		layout.setMargin(0)
		self.setLayout(layout)

		from qshot.gui.explorer_widget import ExplorerWidget
		self.content = ExplorerWidget(self, SUBTAB_ARGS=config_page)
		layout.addWidget(self.content)
		loggers.timing('Build', 'EntTab built ExploreTab', tm)

	def clear(self):
		self.content.hide_widgets()



_base = QtGui.QWidget
if CONFIG.SPLITTABWIDGET:
	_base = _TabWidget
class ProjectUsersTab(_base):
	_widget_namex = 'ProjectUsers'
	def __init__(self, parent, page_type, projectname, app_id, config_global):
		tm = time.time()
		super(ProjectUsersTab, self).__init__(parent)

		kwargs = {'projectname': projectname,
				  'app_id': app_id,
				  'config_global': config_global}

		from qshot.entities.user.page.user_page import Page

		# build the BASIC version of the user page. This is so hacky that it hurts
		self.content = ProjectUserTabGui(self, **kwargs)
		self.content.build()

		layout = QtGui.QVBoxLayout(self)
		self.setLayout(layout)
		layout.setMargin(0)
		layout.addWidget(self.content.widget)
		loggers.timing('Build SubTabs', 'EntTab built %s' % self.objectName(), tm)

	def load(self, project_id):
		import qshot.sql.model as m
		# linked='users'
		query = m.Project.query().filter(m.Project.id==project_id)
		query = query.options(m.sq.orm.joinedload('users'))
		entity = query.one()
		linked_entities = entity.users
		linked_entities = [e.extract() \
				           for e in sorted(linked_entities, key=lambda x: x.firstname)]
		self.content.GRID._afterLoad(linked_entities, caller='ProjectUsersTab.load')

	def clear(self):
		self.content.GRID.clear()



import qshot.entities.user.page.user_page
class ProjectUserTabGui(qshot.entities.user.page.user_page.Page):
	_USER_IN_PROJECT_PAGE_HACK___auto_load = False
	_USER_IN_PROJECT_PAGE_HACK___basic_layout = True


class ProjectFileSizes(_base):
	_widget_namex = 'ProjectFileSizes'
	_WIDGETNAMEX = 'ProjectFileSizes'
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


def demo():
	mainWidget = QtGui.QWidget(None)
	layout = QtGui.QVBoxLayout(mainWidget)
	if CONFIG.SPLITTABWIDGET:
		tabWidget = TearOffableTabWidget(mainWidget)
	else:
		tabWidget = TearOffableTabWidget(mainWidget, _WIDGETNAMEX='sdlsdkjsd')
	tabWidget._WIDGETNAMEX = 'boing'
	layout.addWidget(tabWidget)

	tabWidget.setContentsMargins(5,5,5,5)
	if not CONFIG.SPLITTABWIDGET:
		tabBar = tabWidget.tabBar()
		tabBar.setExpanding(True)

	qwidget = QtGui.QWidget
	if CONFIG.SPLITTABWIDGET:
		qwidget = _TabWidget
	#widget.setDocumentMode(True)
	for x in ('a','b','c','d','e'):
		tab = qwidget(tabWidget)
		tabWidget.addTab(tab, x)

	ARGS = {'name': 'shotcard',
		    'projectname': '',
		    'project': {},
		    'app_id':('qshit','xxx'),
		    'config_global': {}}

	args = ARGS.copy(); args['name'] = 'explore'
	tab = ExploreTab(tabWidget, args)
	tabWidget.addTab(tab, 'Explore')

	args = ARGS.copy(); args['name'] = 'shotcard'
	tab = ShotCardTab(tabWidget, args)
	tabWidget.addTab(tab, 'ShotCards')

	return mainWidget

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	from qshot.qt.darkscheme import applyScheme
	mainWidget = demo()
	applyScheme(mainWidget)
	mainWidget.show()
	mainWidget.move(100,100)
	qapp.exec_()