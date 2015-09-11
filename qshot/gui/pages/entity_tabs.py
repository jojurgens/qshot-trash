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
from qshot import Path
from qshot.configg.gui import look
from qshot.qt.widgets.misc import FlatHoverButt
import qshot.config as CONFIG
import qshot.configg.gui as config_gui
from qshot.configg.gui import scheme

import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)
from qshot.qt.widgets.splitTabWidget import SplitTabWidget, _TabWidget


EXPLORE = 'fileBrowser'
VERSION = 'Version'
ASSET   = 'Asset'
SHOT    = 'Shot'
GALLERY = 'Assetfile'
TASK    = 'Task'
SHOTCARDS = 'ShotCards'
SMCUT   = 'SmCuts'
TAKE    = 'Take'
ASSLIST_ON_SHOTPAGE = 'LinkedAssets'
ASSLIST_ON_SEQPAGE = 'LinkedAssets-seq'
ASSSHOTLIST_ON_SEQPAGE = 'LinkedAssets-shot'
SEQLIST_ON_ASSPAGE = 'SeqList_on_AssPage'
SHOTLIST_ON_ASSPAGE = 'ShotList_on_AssPage'

LOAD_ALL = False
LOAD_FIRST = True
LOAD_LAST = False
SPACE = 0


SPLITTABWIDGET = CONFIG.SPLITTABWIDGET
if SPLITTABWIDGET:
	class _lazyWidgetBase(_TabWidget):
		pass
else:
	class _lazyWidgetBase(QtGui.QWidget):
		pass

class LazyWidget(_lazyWidgetBase):
	built = QtCore.Signal(object, object)
	def __init__(self, parent, build_method, whatsThisShit=''):#, widget_class_, **build_arguments):
		super(LazyWidget, self).__init__(parent)
		self._built = False
		self._build_method = build_method
		self._whatsThisShit = whatsThisShit

	def showEvent(self, event):
		super(LazyWidget, self).showEvent(event)
		return
		if not self._built and self.height() > 0:
			self.build()

	def resizeEvent(self, event):
		super(LazyWidget, self).resizeEvent(event)
		if not self._built and self.height() > 100: # and parent stackedlayaout lalala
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
			#self.setStyleSheet('background-color:yellow')
			#self.child_widget.setStyleSheet('background-color:green')
			print '\n\nBUILT LAZY TAB', self.child_widget.__class__.__name__, round(time.time()-tm, 3)
		self.built.emit(self, self.child_widget)
		return self.child_widget


class TornOffPanelWindow(QtGui.QMainWindow):
	signal_closed = QtCore.pyqtSignal()
	def __init__(self, parent, name, defaultSize=None, defaultPosition=None):
		super(TornOffPanelWindow, self).__init__(parent)
		self.DICT = self.__dict__
		self._WIDGETNAMEX = name+'/TearOffWindow'
		self._defaultSize = defaultSize
		self._defaultPosition = defaultPosition
		self.showHideHack = None

		#self.setInitialGeometry(self._defaultSize)

	def showEvent(self, event):
		try:
			qsettings = QtCore.QSettings(*qshot.__id__)
			settings = qsettings.value('widgets///'+self._WIDGETNAMEX, {})
			if settings.get('geometry'):
				self.restoreGeometry(settings.get('geometry', None))
				self.restoreState(settings.get('state', 1))
			else:
				self.resize(self._defaultSize)
				self.move(self._defaultPosition)
		except:
			print "FAIL TornOffPanelWindow.showEvent 323092"
		self.showHideHack = True
		super(TornOffPanelWindow, self).showEvent(event)

	def closeEvent(self, event):
		self.hide()
		self.signal_closed.emit()
		self.saveSettings()
		self.showHideHack = False
		event.ignore()

	def saveSettings(self):
		qsettings = QtCore.QSettings(*qshot.__id__)
		values = {'geometry': self.saveGeometry(),
	              'state': self.saveState(1),
	              'size': self.size(),
	              'pos': self.pos()}
		qsettings.setValue('widgets///'+self._WIDGETNAMEX, values)

if SPLITTABWIDGET:
	class _tearOffableTabWidget_base(SplitTabWidget):
		#def tabBar(self):
		#	pass
		def setDocumentMode(self, x):
			pass
else:
	class _tearOffableTabWidget_base(qshot.qt.widgets.stateful.StatefulTabWidget):
		pass


class TearOffableTabWidget(_tearOffableTabWidget_base):
	"""
	Tabwidget that can be torn off to a new window. Has a tearoff button
	in the upper right corner."""
	# A similar class exists in qshot.qt.widgets.tearoffWidget
	signal_window_torn_off = QtCore.pyqtSignal()
	signal_restore_panel = QtCore.pyqtSignal()
	__debug = loggers.register_logger(_LOGNAME+'.EntityTabWidget').debug

	def __init__(self, parent, objectName='',
	             reparentMyself = True,
	             hideOnTearOff = None,
	             parentLayout = None,
	             positionInLayout = None,
	             paintTearoffButton = True):
		self.__debug('')
		self._window = None
		self._tornOff = False
		self._beingTornOff = False
		self._reparentMyself = reparentMyself
		self._hideOnTearOff = hideOnTearOff
		self._parentLayout = parentLayout
		self._positionInLayout = positionInLayout
		self._paintTearoffButton = paintTearoffButton

		self._icon = qicons.gui.open_in_new_window.QPixmap
		super(TearOffableTabWidget, self).__init__(parent, objectName)

		if not SPLITTABWIDGET:
			self.setDocumentMode(False)

	def setDisabled(self, state):
		self.__debug('')
		for code, widget in self.tabs.items():
			if hasattr(widget, 'clear'):
				widget.clear()
			else:
				print 'tab no clear:', code

	def _clickAreaRect(self):
		rect = self.rect()
		c = self.clik
		return QtCore.QRect(rect.width()+c[0], rect.y()+c[1], c[2], c[3])

	clik = [-35, 0, 30, 20]

	def paintEvent(self, event):
		if not self._tornOff and self._paintTearoffButton:
			mousePos = QtGui.QCursor.pos()
			painter = QtGui.QPainter()
			painter.begin(self)
			clickArea = self._clickAreaRect()
			#if clickArea.contains(mousePos):
			#	painter.fillRect(clickArea, QtGui.QColor('yellow'))
			painter.drawPixmap(clickArea.x()+10, clickArea.y()+4, self._icon)
			painter.end()

		super(TearOffableTabWidget, self).paintEvent(event)

	def _mouseReleased(self, pos):
		clickArea = self._clickAreaRect()
		clickAreaGlobalPoint = self.mapToGlobal(QtCore.QPoint(clickArea.x(), clickArea.y()))
		clickAreaGlobal = QtCore.QRect(clickAreaGlobalPoint.x(), clickAreaGlobalPoint.y(),
		                               clickArea.width(), clickArea.height())
		globalPos = self.mapToGlobal(pos)
		globalPos = QtGui.QCursor.pos()
		print clickAreaGlobal,'\n',globalPos
		if self._paintTearoffButton and clickAreaGlobal.contains(globalPos):
			print 'mouseReleaseEvent', pos
			print 'FUCK YEAH'
			self.tearOff()
		else:
			print 'FUCK NO'

##	def mouseReleaseEvent(self, event):
##		if self._paintTearoffButton and self._clickAreaRect().contains(event.pos()):
##			print 'mouseReleaseEvent', event.pos()
##			self.tearOff()
##			event.accept()
##		else:
##			event.ignore()

	def tearOff(self):
		self.__debug('tear off tabWidget')
		self._beingTornOff = True
		if self._hideOnTearOff:
			self._hideOnTearOff.hide()
		if not self._window:
			self._window = TornOffPanelWindow(self.parent(),
		                                      self._WIDGETNAMEX,
		                                      self.size(),
		                                      self.mapToGlobal(self.pos()))
			self._window.signal_closed.connect(self.restore)
		self._tornOff = True
		self._window.setCentralWidget(self)
		self._window.show()

		# the signal_window_torn_off signal must be set on child TabWidget class
		self.signal_window_torn_off.emit()
		self._beingTornOff = False

	def restore(self):
		self.__debug('restore tabWidget')
		self._beingTornOff = True
		self._tornOff = False
		if self._parentLayout is not None:
			if self._positionInLayout is not None:
				self._parentLayout.insertWidget(self._positionInLayout, self)
			else:
				self._parentLayout.addWidget(self)
		if self._hideOnTearOff:
			self._hideOnTearOff.show()
		self.signal_restore_panel.emit()
		def afterRestore(*x):
			self._beingTornOff = True
		QtCore.QTimer.singleShot(1000, afterRestore)


##	def showMenu(self, position):
##		menu = QtGui.QMenu(self)
##		menu.addAction('Move panel to right')
##		menu.addAction('Tear off panel')
##		menu.addSeparator()
##		menu.addAction('Move Versions tab to right')
##		menu.addAction('Tear off Versions tab')
##
##		quitAction = menu.addAction("Quit")
##
##		action = menu.exec_(self.mapToGlobal(position))
##		if action == quitAction:
##			QtGui.QApplication.quit()



class EntityTabWidget(TearOffableTabWidget):
	__debug = loggers.register_logger(_LOGNAME+'.EntityTabWidget').debug
	__info  = loggers.register_logger(_LOGNAME+'.EntityTabWidget').info
	__critical  = loggers.register_logger(_LOGNAME+'.EntityTabWidget').critical


	def __init__(self, parent, SUBTAB_ARGS, HACK_SHIT_daddy_Page=None, tabConfig=None, **kwargs):
		self.__debug('')
		self._DICT = self.__dict__
		self.config_page = SUBTAB_ARGS.pop('config_page')
		self._WIDGETNAMEX = self.config_page['name'] + '/SubTabs'
		self.HACK_SHIT_daddy_Page = HACK_SHIT_daddy_Page
		self.LOAD_ID = None
		super(EntityTabWidget, self).__init__(parent, self._WIDGETNAMEX, **kwargs)

		if not SPLITTABWIDGET:
			self.tabBar().setObjectName('EntityTabs-tabBar')
		#self.setStyleSheet(scheme.TABWIDGET_STYLESHIT)
		self.setStyleSheet("""QTabWidget::pane { /* The tab widget frame */
            border-top: 1px solid rgb(KAKKA);
            margin: 0px,0px,0px,10px;
            border: 3px;
            border-top: 1px solid rgb(KAKKA);
         }
		 """.replace('KAKKA','55,55,55'))
		#self.setDocumentMode(True)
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

		loggers.timing('EntityTabWidget', 'build tabs', tm)

##		# preselect tabs
##		if page_type == 'Project':
##			self.setCurrentIndex(1)
##		if page_type == 'Project':
##			self.setCurrentIndex(1)
##		try:
##			if SUBTAB_ARGS['projectname'] in ('solan','solan2'):
##				if page_type == 'Asset':
##					self.setCurrentIndex(3)
##				elif page_type == 'Shot':
##					self.setCurrentIndex(4)
##				else:
##					self.setCurrentIndex(2)
##		except:
##			pass

	def _getTabConfig(self):
		return TabConfig(self)

	def setGeometry(self, *x):
		super(EntityTabWidget, self).setGeometry(*x)

	has_asset_shot = [u'big_buck_bunny', u'dmt', u'knerten_02', u'knutsen',
	                  u'pombar_2010_watermonster', u'solan', u'solan2',
                      u'solan2_animatic35', u'test_project', 'hakkebakke']
<<<<<<< HEAD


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
		def build_method():
			self.tabs[tabname] = class_(self, config_page=self.config_page, **kwargs)
			self.tabs[tabname].fuckName = tabname
			#self.lazyTabs[tabname].tabBar().DADDY_HACK = self
			return self.tabs[tabname]
		lazyWidget = LazyWidget(self, build_method, (tabname, label))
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
		if not data:# or len(data)!=1:
			self.setDisabled(True)
			self.debugLabelHack.setText('')
			self.__debug('no data; abort entity_tabs.load')
			self.debugLabelHack.setText('')
			return
		visible_tab = self.get_visible_tab()

		try:
			self.debugLabelHack.setText('{what}: {code} ({id}) - {num} items'\
			                            .format(what=visible_tab,
			                                    code=data[0]['code'],
			                                    id=data[0]['id'],
			                                    count=len(data)))
		except:
			self.debugLabelHack.setText('FuckFail')
			
		if LOAD_FIRST:
			loadData = [data[0]]
		elif LOAD_LAST:
			loadData = [data[-1]]
		else:
			loadData = data
		allData = data

		visibleTabs = self.visibleTabs()
		if not visibleTabs:
			self.visibleTabs()

		if not visibleTabs \
		   or isinstance(visibleTabs, LazyWidget) \
		   or self.height() < 100:
			self.__debug('no entity_tabs visible')
			return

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
				for i,st in enumerate(steps):
					if st=='render':
						steps[i]='light'
					if st=='block':
						steps[i]='anim'
				filters = {'conditions': {
					'conditions': [
					    ['shot_id', 'is', shot_ids],
					    ['step', 'is', steps]],
					'operator': 'and'}}
				_HELLO = 14
				self.LOAD(tab.content.load, filters, clear=False, caller='EntityTabWidget')

			elif tab_name == 'ShotCardTab':
				self.LOAD(tab.load, allData)
			else:
				self.LOAD(tab.load, loadData)


	def loadExploreTab(self, page_type, what, data, dev=False):
		tm = time.time()
		self.__info('ExploreTab.load start')
		if what:
			what

		def LOAD(*args, **kwargs):
			self.tabs[EXPLORE].content.set_shitfucker(*args, **kwargs)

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
	             groupBy = '',
	             #config_page = None,
	             toolbar_module = None):
		tm = time.time()
		super(EntityTab, self).__init__(parent)
		self.__debug('')
		self._built = False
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

		self.page_module = qshot._get_page_module(page_type,
		                                          parent_page_config['projectname'],
		                                          'page')

		config_page = {
		    'has_sidebar': False,
		    'has_details': False,
		    'has_subtabs': False,
		    'has_notes': False,
		    'main_area_tabs': False,
		    'gridConfig':{
		        'sortBy': sortBy,
		        'groupBy': groupBy,
		        'columnWidth_overrideShitbang': {
		            'thumbnail': 50
		        }}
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
		loggers.timing('Build SubTabs', 'EntTab built %s' % self, tm)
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
			if hasattr(self.content, 'toolBar'):
				tb = self.content.GUI.toolBar.view_buttons_controller.on_first_show()
		self._built = True

	def build(self):
		self.__debug('')
		self.content = self.page_module.Page(self, **self.args)

		self.content.HACKSHIT_EntityTabWidget_Page = self.HACKSHIT_EntityTabWidget_Page
		self.content.HACKSHIT_EntityTabWidget = self.HACKSHIT_EntityTabWidget
		self.content.HACKSHIT_EntityTab = self
		self.content.build()

	def load(self, parent_page_data):
		#filters = ['id', 'is', [d['id'] for d in data]]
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

		self.content.loadManager.megaLoad(filters, clear=False, caller='EntityTabWidget')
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
			self.content.views().clear()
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
			TABS.append([EXPLORE, self._addExploreTab])

		# self._addAssetSeqShotLinkTabs(project['config'])
		self._tabConfig_addLinkedAssetSeqShot(TABS)

		if pageType=='Sequence':
			TABS.append([SHOT, self._addLinkedShotsTab])

		# Version
		if pageType in ('Shot', 'Task', 'Take', 'Movie'):
			TABS.append([VERSION, self._addLinkedVersionsTab])

		# Gallery
		if pageType in ('Project', 'Asset', 'Sequence', 'Task', 'Shot', 'Assetfile')\
		   and not (pageType=='Shot' and STOPMOTION):
			TABS.append([GALLERY, self._addGalleryTab])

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
			TABS.append([TASK, self._addLinkedTasksTab])

		# ShotCards
		if pageType == 'Shot' and STOPMOTION:
			TABS.append([TASK, self._addShotCardstab])

		# Sequence > SmCuts
		if pageType == 'Sequence' and STOPMOTION:
			TABS.append([SMCUT, self._addSmCutsTab])

		if pageType == 'Shot' and STOPMOTION:
			TABS.append([TAKE, self._addLinkedTakesTab])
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
				TABS.append([ASSLIST_ON_SHOTPAGE, {'class': LinkedAssetsTab,
				                                   'code': ASSLIST_ON_SHOTPAGE,
				                                   'name': 'Assets',
				                                   'icon': qicons2.shotgun.Asset.QIcon,
				                                   'tip': 'ASSLIST_ON_SHOTPAGE '+linked_entity_type,
				                                   'args': {'linked_entity_type': linked_entity_type}}])

		elif self.parentPageType == 'Sequence':
			# Seq page Asset tab
			if self.config_page['projectname'] == 'knutsen':
				TABS.append([ASSLIST_ON_SEQPAGE, {'class': LinkedAssetsTab,
				                                  'code': ASSLIST_ON_SEQPAGE,
				                                  'name': 'Assets (seq)',
				                                  'icon': qicons2.shotgun.Asset.QIcon,
				                                  'args': {'linked_entity_type': 'Sequence'}}])

			elif track_asset_shot:# self.config_page['projectname'] in self.has_asset_shot:
				TABS.append([ASSLIST_ON_SEQPAGE, {'class': SeqTab_Linked_Assets,
				                                  'code': ASSSHOTLIST_ON_SEQPAGE,
				                                  'name': 'Assets (shot)',
				                                  'icon': qicons2.shotgun.Asset.QIcon}])

		elif self.parentPageType == 'Asset':
			# Asset oage Seq/Shpt tabs 'Sequences'
			if track_asset_sequence:#self.config_page['projectname'] in self.has_asset_shot:
				TABS.append([SEQLIST_ON_ASSPAGE, {'class': SeqList_on_AssPage,
				                                  'code': SEQLIST_ON_ASSPAGE,
				                                  'name': 'Sequences',
				                                  'icon': qicons2.qshot.Sequence.QIcon}])

			if track_asset_shot:
				TABS.append([SHOTLIST_ON_ASSPAGE, {'class': ShotList_on_AssPage,
				                                   'code': SHOTLIST_ON_ASSPAGE,
				                                   'name': 'Shots',
				                                   'icon': qicons2.shotgun.Shot.QIcon}])


	def _addExploreTab(self):
		self.daddy.addLazyTab(ExploreTab, EXPLORE, 'File Browser',
		                      qicons.filetypes.folders.folder_grey.getQIcon())

	def _addGalleryTab(self):
		title = ['Gallery',' Related Images '][self.parentPageType=='Assetfile']
		self.daddy.addLazyTab(AssetfileTab, GALLERY, title,
		                      qicons.icons.gallery_grey.getQIcon(),
		                      link_type=self.parentPageType)

	def _addLinkedShotsTab(self):
		self.daddy.addLazyTab(LinkedShotsTab, 'Shot',
		                      'Shots', qicons2.shotgun.Shot.getQIcon())

	def _addShotCardstab(self):
		self.daddy.addLazyTab(ShotCardTab, SHOTCARDS,
		                      'ShotCards', qicons2.view.shotcard_form.getQIcon())

	def _addLinkedVersionsTab(self):
		self.daddy.addLazyTab(LinkedVersionsTab, VERSION,
		                      'Versions', qicons2.shotgun.Version.getQIcon())

	def _addLinkedTasksTab(self):
		self.daddy.addLazyTab(LinkedTasksTab, 'Task',
		                      ['Tasks','Related Tasks'][self.parentPageType in ('Assetfile', 'Task')],
		                      qicons2.shotgun.Task.getQIcon())

	def _addSmCutsTab(self):
		import qshot.entities.smcuts.page.smcuts_tab as tab
		self.daddy.addLazyTab(tab.SmCutsTab, SMCUT, 'DragonFrame',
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

	def _addFitteTab(self):
		self.daddy.addLazyTab(CockWidget, 'FuckBrain', 'FuckBrain',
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

class CockWidget(QtGui.QWidget):
	def __init__(self, parent, *x, **xx):
		super(CockWidget, self).__init__(parent)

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

			self.TABS.append(['AnalSverd', self._addFitteTab])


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

			#def request_reload(ids, caller):
			#	print "NoteWidget requested reload on %s. Emitted by '%s'" % (ids, caller)
			#	self.GRID.load(caller=caller)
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
		import qshot.sql.helpers as sqh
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
			      AND `Asset`.id IN (%s)""" % ', '.join(ids)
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
				GROUP BY Shot_1.sequence_id, `Asset`.id""" % (data[0]['project_id'], ', '.join(ids))
		print SHITTY_HACK
		print
		print
		SHITTY_HACK_result = sqh.execute(SHITTY_HACK)
		filters = {'conditions': {'conditions': [['id', 'is', [d['sequence_id'] for d in SHITTY_HACK_result]]],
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
		import qshot.sql.helpers as sqh
		ids = map(str, [x['id'] for x in data])
		if data[0]['projectname']=='knutsen': # if track_assets_on=='Sequence'
			raise Exception('not on knutsen')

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

		SHITTY_HACK_result = sqh.execute(SHITTY_HACK)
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
		import qshot.sql.helpers as sqh
		ids = map(str, [a['id'] for a in data])
		SHITTY_HACK = '''SELECT `Asset`.id AS asset_id, Asset.code AS asset_code, Shot_1.code AS shot_code, Shot_1.id AS shot_id
FROM `Asset` LEFT OUTER JOIN `x_Shot_Asset` AS `x_Shot_Asset_1` ON `Asset`.id = `x_Shot_Asset_1`.`Asset_id`
LEFT OUTER JOIN `Shot` AS `Shot_1` ON `Shot_1`.id = `x_Shot_Asset_1`.`Shot_id`
WHERE `Asset`.retired = 0
	AND `Asset`.id IN (%s)''' % ', '.join(ids)
		SHITTY_HACK_result = sqh.execute(SHITTY_HACK)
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
	_widget_namex = VERSION
	__debug = loggers.register_logger(_LOGNAME+'.LinkedVersionsTab').debug

	def __init__(self, parent, config_page):
		self.__debug('')
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/' + VERSION
		super(LinkedVersionsTab, self).__init__(parent, VERSION, config_page)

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
		# todo: move these queries to reader, and use new style fancyfind
		self.__debug(self._WIDGETNAMEX)
		from qshot.sql.model import Task, _or
		from qshot.api.find import fancyfind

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
		if page_type=='Assetfile':
			data = data[0]
			if data['link_type'] in ('Project','Sequence'):
				self.content.clear()

			elif data['link_type'] == 'Asset':
				#ids = set([e['asset_id'] for e in data])
				result = fancyfind('Task', Task.asset_id==data['asset_id'])

			elif data['link_type'] == 'Shot':
				result = fancyfind('Task', Task.shot_id==data['shot_id'])




		elif page_type=='Asset':
			result = fancyfind('Task', Task.asset_id.in_(ids))


		elif page_type=='Shot':
			result = fancyfind('Task', Task.shot_id.in_(ids))

		elif page_type=='Task':
			asset_ids = [e['asset_id'] for e in data if e['asset_id']]
			shot_ids = [e['shot_id'] for e in data if e['shot_id']]

			if asset_ids and shot_ids:
				result = fancyfind('Task', _or(Task.asset_id.in_(asset_ids),
				                               Task.shot_id.in_(shot_ids)))
			elif asset_ids:
				result = fancyfind('Task', Task.asset_id.in_(asset_ids))
			elif shot_ids:
				result = fancyfind('Task', Task.shot_id.in_(shot_ids))

		elif page_type=='Movie':
			shot_ids = set([x['shot_id'] for x in data])
			result = fancyfind('Task', Task.shot_id.in_(shot_ids))

		elif page_type=='Version':
			shot_ids = set([x['shot_id'] for x in data])
			result = fancyfind('Task', Task.shot_id.in_(shot_ids))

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
##			self.content.GRID._on_data_loaded(result, caller='LinkedTasksTab.load')
##		else:
		self.content.GRID.LOADER._afterLoad(result, caller='LinkedTasksTab.load')


class TabBar(QtGui.QTabBar):
	pass

class AssetfileTab(EntityTab):
	_widget_namex = GALLERY

	def __init__(self, parent, config_page, link_type):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/' + GALLERY
		self._link_type = link_type
		super(AssetfileTab, self).__init__(parent, GALLERY, config_page)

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

		#find(Asset.shot_id.in_(ids))
		assets = [a.extract() for a in assets]
		self.content.GRID._on_data_loaded(assets, caller='LinkedAssetsTab.load')



class LinkedTakesTab(EntityTab):
	_widget_namex = 'LinkedTakesTab'

	def __init__(self, parent, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/LinkedTakesTab'
		#import qshot.entities.asset.page.linked_assets_toolbar as module
		super(LinkedTakesTab, self).__init__(parent, 'Take', config_page,
		                                     initialView='gridView',
		                                     toolbar_module = None)

	def load(self, data):
		# stupid bug: reload signl passed directly to grud, not through this tab
		fancyfilters = [['shots>Shot.id', 'is', [s['id'] for s in data]],
		                #['project_id','is', self.parent_page_config['project']['id']],
		                ['status','is_not', 'planned']]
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
if SPLITTABWIDGET:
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
if SPLITTABWIDGET:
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
		loggers.timing('Build SubTabs', 'EntTab built %s' % self, tm)

	def load(self, project_id):
		import qshot.sql.model as m
		# linked='users'
		query = m.Project.query().filter(m.Project.id==project_id)
		query = query.options(m.sq.orm.joinedload('users'))
		entity = query.one()
		linked_entities = entity.users
		linked_entities = [e.extract() \
		                   for e in sorted(linked_entities, key=lambda x: x.firstname)]
		self.content.GRID._on_data_loaded(linked_entities, caller='ProjectUsersTab.load')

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
		loggers.timing('Build SubTabs', 'EntTab built %s' % self, tm)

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
	if SPLITTABWIDGET:
		tabWidget = TearOffableTabWidget(mainWidget)
	else:
		tabWidget = TearOffableTabWidget(mainWidget, _WIDGETNAMEX='sdlsdkjsd')
	tabWidget._WIDGETNAMEX = 'boing'
	layout.addWidget(tabWidget)

	tabWidget.setContentsMargins(5,5,5,5)
	if not SPLITTABWIDGET:
		tabBar = tabWidget.tabBar()
		tabBar.setExpanding(True)

	qwidget = QtGui.QWidget
	if SPLITTABWIDGET:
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
	app = QtGui.QApplication([])
	from qshot.qt.darkscheme import applyScheme
	mainWidget = demo()
	applyScheme(mainWidget)
	mainWidget.show()
	mainWidget.move(100,100)
=======

	def build_tabs(self, page_type):
		# todo: only import/load entity tabs when tab first shown
		ADD_TAB = self.addTab
		SOLAN = self.config_page['projectname'] == 'solan2'

		if page_type in ('Project', 'Asset', 'Sequence', 'Shot', 'Task', 'Take',
		                 'Assetfile', 'Movie', 'Version'):
			tm = time.time()
			self.tabs['Explore'] = ExploreTab(self, self.config_page)#, app_id, config_global)
			self.addTab(self.tabs['Explore'],
						qicons.filetypes.folders.folder_grey.getQIcon(),
						"File Browser")
			print (''*80) + 'LOAD EXPLORER: %s seconds' % round(time.time()-tm, 4)
			self.__critical('LOAD EXPLORER: %s seconds' % round(time.time()-tm, 4))

		# Shot/Asset
		if page_type == 'Shot':
			if self.config_page['projectname'] == 'knutsen':
				self.tabs['Asset'] = LinkedAssetsTab(self, 'Sequence', self.config_page)
				ADD_TAB(self.tabs['Asset'], qicons2.shotgun.Asset.getQIcon(), 'Assets')
			elif self.config_page['projectname'] in self.has_asset_shot:
				self.tabs['Asset'] = LinkedAssetsTab(self, 'Shot', self.config_page)
				ADD_TAB(self.tabs['Asset'], qicons2.shotgun.Asset.getQIcon(), 'Assets')
			if 'qshot-dev' in __file__ and 'Asset' in self.tabs:
				self.tabs['Asset'].setToolTip('LinkedAssetsTab')

		# Version
		if page_type in ('Shot', 'Task', 'Take', 'Movie'):
			#if page_type=='Shot' and SOLAN:
			#	pass
			#else:
			self.tabs['Version'] = LinkedVersionsTab(self, self.config_page)
			ADD_TAB(self.tabs['Version'],
		            qicons.shotgun.Version.getQIcon(),
		            "Versions")

		# Sequence > Shot
		# Sequence > Asset
		if page_type == 'Sequence':
			if self.config_page['projectname'] == 'knutsen':
				self.tabs['Asset'] = LinkedAssetsTab(self, 'Sequence', self.config_page)
				if 'qshot-dev' in __file__:
					self.tabs['Asset'].setToolTip('LinkedAssetsTab')
				ADD_TAB(self.tabs['Asset'], qicons2.shotgun.Asset.getQIcon(), 'Assets')
			elif self.config_page['projectname'] in self.has_asset_shot:
				self.tabs['Asset'] = SeqTab_Linked_Assets(self, self.config_page)
				if 'qshot-dev' in __file__:
					self.tabs['Asset'].setToolTip('SeqTab_Linked_Assets')
				ADD_TAB(self.tabs['Asset'], qicons2.shotgun.Asset.getQIcon(), 'Assets')

			self.tabs['Shot'] = LinkedShotsTab(self, self.config_page)
			ADD_TAB(self.tabs['Shot'], qicons2.shotgun.Shot.getQIcon(), 'Shots')

		# Misc > Gallery
		if page_type in ('Project', 'Asset', 'Sequence', 'Task', 'Shot', 'Assetfile'):
			if page_type=='Shot' and SOLAN:
				pass
			else:
				self.tabs['Assetfile'] = AssetfileTab(self,
					                                  self.config_page,
					                                  link_type=page_type)#, app_id, config_global)
				ADD_TAB(self.tabs['Assetfile'],
					    qicons.icons.gallery_grey.getQIcon(),
					    ['Gallery',' Related Images '][page_type=='Assetfile'])

		# Project > Users/FileSizes
		if page_type == 'Project':
			try:
				self.tabs['User'] =  ProjectUsersTab(self, **self.config_page)
				ADD_TAB(self.tabs['User'], "Users")
			except:
				print 'PROJECT USERS NADA'

			self.tabs['filesizes'] = ProjectFileSizes(self, self.config_page)
			ADD_TAB(self.tabs['filesizes'], "File Sizes")

		# linked seqs/shots
		if page_type == 'Asset':
			if self.config_page['projectname'] in self.has_asset_shot:
				self.tabs['Linked_Asset_to_Seqs'] =  Linked_Asset_to_Seqs_Tab(self, self.config_page)
				ADD_TAB(self.tabs['Linked_Asset_to_Seqs'], qicons2.shotgun.Shot.getQIcon(), 'Sequences')
				if 'qshot-dev' in __file__:
					self.tabs['Linked_Asset_to_Seqs'].setToolTip('Linked_Asset_to_Seqs_Tab')

				if self.config_page['projectname'] != 'knutsen':
					self.tabs['Linked_Asset_to_Shots'] =  Linked_Asset_to_Shots_Tab(self, self.config_page)
					ADD_TAB(self.tabs['Linked_Asset_to_Shots'], qicons2.shotgun.Shot.getQIcon(), 'Shots')
				if 'qshot-dev' in __file__:
					self.tabs['Linked_Asset_to_Seqs'].setToolTip('Linked_Asset_to_Shots_Tab')


		# LinkedTasks
		if page_type in ('Assetfile', 'Task', 'Version', 'Movie'):
			self.tabs['Task'] =  LinkedTasksTab(self, self.config_page)
			ADD_TAB(self.tabs['Task'], qicons2.shotgun.Task.getQIcon(), 'Related Tasks')

		elif page_type in ('Asset','Shot'):
			self.tabs['Task'] =  LinkedTasksTab(self, self.config_page)
			ADD_TAB(self.tabs['Task'], qicons2.shotgun.Task.getQIcon(), 'Tasks')

		# ShotCards
		if page_type == 'Shot'\
		   and  self.config_page['projectname'] in ('solan2','hakkebakke'):
			self.tabs['ShotCards'] = ShotCardTab(self, self.config_page)
			ADD_TAB(self.tabs['ShotCards'], qicons2.view.shotcard_form.getQIcon(), 'ShotCards')

		# Sequence > SmCuts
		if page_type == 'Sequence':
			if self.config_page['projectname'] == 'solan2'\
			   or self.config_page['projectname'] == 'solan_temp':
				# todo 2015-03-06 make sure tecchnique is included in project dict
				import qshot.entities.smcuts.page.smcuts_tab as tab
				self.tabs['SmCuts'] = tab.SmCutsTab(self, self.config_page)
				ADD_TAB(self.tabs['SmCuts'], qicons2.apps.dragon_scenefolder_16.getQIcon(), 'DragonFrame')

		# Shot > Take/Shotcards
		# add takes last, easy to confuse with versions
		if page_type == 'Shot'\
		   and self.config_page['projectname'] in config_gui.projects['has_takes']:
				self.tabs['Take'] = LinkedTakesTab(self, self.config_page)
				ADD_TAB(self.tabs['Take'], qicons2.qshot.take.getQIcon(), 'Takes')


	def get_visible_tab(self):
		visible_tabs =  [t for t in self.tabs.values() if t.isVisible()]
		visibletab = visible_tabs and visible_tabs[0] or None
		self.__debug(str(visibletab))
		return visibletab

##	def focusInEvent(self):
##		tab = self.get_visible_tab()
##		if hasattr(tab, 'content'):
##			tab.content.setFocus()
##		else:
##			tab.setFocus()

	def mainShitWidget(self):
		tab = self.get_visible_tab()
		if tab:
			try:
				return tab.mainShitWidget()
			except:
				print 'FOUND NO MAIN TAB'
				return tab

	def clear(self):
		self.__debug('EntityTabWidget.clear() start')
		for tab in self.tabs.values():
			tab.clear()
		self.__debug('EntityTabWidget.clear() done')


	def _on_current_changed(self, *x):
		"""Load data after switching tabs."""
		# TODO 2015-02-23: This isn't actually needed once initial load is done
		# TODO 2015-02-23: Fix when expanding previously hidden subtabs
		if self._last_load_data:
			self.load(**self._last_load_data)


##	def _doTabLoad(self, what, func, data, _HELLO, **kwargs):
##		count = len(data)
##		self.debugLabelHack.setText('{what}: {code} ({id}) - {num} items'\
##		                           .format(what=what, code=data[0]['code'],
##		                                   id=data[0]['id'], count=len(data)))
##		widget.load(data=data, **kwargs)


	def load(self, data, projectname='', seqname='', what='', LOAD_ID='', caller=''):
		self.__debug('len(data)=%s, projectname=%s, seqname=%s, what=%s' \
				     % (len(data), projectname, seqname, what))
		self._last_load_data = {'data':data, 'projectname':projectname,
				                'seqname':seqname, 'what':what}

		if not data:# or len(data)!=1:
			self.setDisabled(True)
			self.debugLabelHack.setText('')
			self.__debug('no data; abort entity_tabs.load')
			self.debugLabelHack.setText('')
			return

		visible_tab = self.get_visible_tab()

		if 1:
			self.debugLabelHack.setText('{what}: <b>{code}</b> ({id})'\
			                            .format(what=visible_tab._widget_namex,
			                                    code=data[0]['code'],
			                                    id=data[0]['id']))
##		except:
##			self.debugLabelHack.setText('FuckFail')

		if not visible_tab or self.height()==0:
			self.__debug('no entity_tabs visible')
			return
		tab_name = visible_tab._widget_namex

		self.setEnabled(True)
		page_type = self.SUBTAB_ARGS['page_type']

		_HELLO = 0
		#if page_type in ('Asset','Shot','Task'):
		if tab_name=='Task':
			_HELLO = 1
			visible_tab.load(data)

		elif tab_name=='Assetfile' and page_type=='Assetfile':
			_HELLO = 2
			visible_tab.load_siblings(data)

		elif tab_name=='Linked_Asset_to_Seqs':
			_HELLO = 3
			self.tabs['Linked_Asset_to_Seqs'].load(data)

		elif tab_name=='Linked_Asset_to_Shots':
			_HELLO = 1
			self.tabs['Linked_Asset_to_Shots'].load(data)

		elif tab_name=='LinkedAssetsTab':
			_HELLO = 5
			self.tabs['Asset'].load(data)

		elif tab_name=='SeqTab_Linked_Assets':
			_HELLO = 6
			self.tabs['Asset'].load(data)

		elif tab_name == 'Explore'\
		     and page_type in ('Project', 'Assetfile', 'Asset', 'Take'):
			_HELLO = 7
			self._load_exploretab(page_type, data)

		elif tab_name == 'Explore' and page_type == 'Movie':
			_HELLO = 7.5
			self._load_exploretab(page_type, data)
# Project > Explore/Users/FileSizes
		elif page_type=='Project':
			if tab_name=='ProjectUsers':
				_HELLO = 8
				self.__info('ProjectUsers.load start')
				self.tabs['User'].load(project_id=data[0]['id'])
				self.__info('ProjectUsers.load done - %s seconds'%round(time.time()-tm, 4))
			elif tab_name == 'ProjectFileSizes':
				_HELLO = 9
				self.tabs['filesizes'].load(data[0])
			else:
				_HELLO = 10
				self._load_assetfile(data)

# Asset > Explore/Gallery
		elif page_type=='Asset':
			if tab_name=='Assetfile':
				_HELLO = 11
				self._load_assetfile(data)
			else:
				_HELLO = 12
				visible_tab.load(data)
# Take
##		elif page_type=='Take':
##			visible_tab.load(data)

		elif page_type=='Task':
			# just do this here for now, move to reader
			# Tasks dont load shots by default, so get it now
			if tab_name=='Assetfile':
# Task > Gallery:
				_HELLO = 13
				self._load_assetfile(data)
			elif tab_name=='Version':
# Task > Version
				steps    = list(set([d['step'] for d in data]))
				shot_ids = list(set([d['shot_id'] for d in data]))
				# light and step not separate (yet)
				for i,st in enumerate(steps):
					if st=='render':
						steps[i]='light'
					if st=='block':
						steps[i]='anim'
				filters = {'conditions': {
					'conditions': [
						['shot_id', 'is', shot_ids],
						['step', 'is', steps]],
					'operator': 'and'}}
				_HELLO = 14
				visible_tab.content.load(filters, clear=False, _caller='EntityTabWidget')

			elif tab_name=='Explore':
# Task > Explorer
				import qshot.sql.model as m
				if data[0]['link_type']=='Shot':
					if data[0]['shot_id']:
						# so fokking ugly - query for every click
						shot = m.Shot.find_one(m.Shot.id==data[0]['shot_id'])

						shotdata = shot.extract()
					self.current_sequence = shot['seqname']
					_HELLO = 15
					self._load_folder('Shot',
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
							self._load_folder('Asset', None, assetdata,
										   step=data[0]['step'])


# Sequence
		elif page_type=='Sequence':
			if tab_name=='Explore':
				filters = {'conditions': {
					'conditions': [['sequence_id', 'is', [d['id'] for d in data]]],
					'operator': 'and'}}
##				visible_tab.content.load(filters, clear=False, _caller='EntityTabWidget')
				_HELLO = 17
				self._load_folder('Sequence', what, data,
							   projectname=self.SUBTAB_ARGS['projectname'],
							   seqname=seqname)
			elif tab_name == 'Assetfile':
				_HELLO = 18
				self._load_assetfile(data)
			elif tab_name == 'LinkedShotsTab':
				_HELLO = 19
				self._load_shots(data)
			elif tab_name == 'SmCutsTab':
				_HELLO = 20
				seqname = data[-1]['code']
				self.tabs['SmCuts'].load(self.config_page['projectname'], seqname)

		# temp page hack
		elif page_type=='Shot':
			if projectname=='':
				raise ValueError('projectname')

			if tab_name=='Explore':
# Shot > Explorer
				if not data:
					# when a sequence is selected in gui, this is called from
					# Page.set_sequence with just project and seq names
					# seqname = seqname or self.current_sequence')
					seqname = seqname or self.current_sequence
					self.current_sequence = seqname
					_HELLO = 21
					self._load_folder('Shot', what, data,
								   projectname=self.SUBTAB_ARGS['projectname'],
								   seqname=seqname)
				else:
					self.current_sequence  = data[0]['seqname']
					_HELLO = 22
					self._load_folder('Shot', what, data,
					                  projectname = data[0]['projectname'],
					                  seqname = data[0]['seqname'],
					                  shotname = data[0]['code'])
			else:
# Shot > Take
				if tab_name == 'LinkedTakesTab':
					_HELLO = 23
					visible_tab.load(data, LOAD_ID=LOAD_ID)
				else:
# Shot > misc
					_HELLO = 24
					visible_tab.load(data)

		elif page_type == 'Version' and tab_name == 'Explore':
			self._load_folder('Version', '', data)

		else:
			_HELLO = 25
			visible_tab.load(data)

		_HELLO

	def _load_folder(self, *args, **kwargs):
		self.tabs['Explore'].content.set_shitfucker(*args, **kwargs)


	def _load_assetfile(self, data):
		tm = time.time()
		self.__info('Assetfile.load start')
		self.tabs['Assetfile'].load(data)
		self.__info('Assetfile.load done - %s seconds'%round(time.time()-tm, 4))

	def _load_shots(self, data):
		tm = time.time()
		self.__info('LinkedShotsTab.load start')
		self.tabs['Shot'].load(data)
		self.__info('LinkedShotsTab.load done - %s seconds'%round(time.time()-tm, 4))

	def _load_exploretab(self, page_type, data, dev=False):
		tm = time.time()
		self.__info('ExploreTab.load start')
		self.tabs['Explore'].content.set_shitfucker(page_type, None, data)
		self.__info('ExploreTab.load done - %s seconds'%round(time.time()-tm, 4))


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
		         groupBy = '',
		         toolbar_module = None):
		tm = time.time()
		super(EntityTab, self).__init__(parent)
		self.__debug('')
		self._built = False
		#self.setFocusPolicy(Qt.StrongFocus)

		try:
			self.HACKSHIT_EntityTabWidget_Page = parent.HACK_SHIT_daddy_Page
		except:
			self.HACKSHIT_EntityTabWidget_Page = 'ERROR 939230'
		self.HACKSHIT_EntityTabWidget = parent
		self.parent_page_config = parent_page_config

		self.page_module = qshot._get_page_module(page_type,
				                                  parent_page_config['projectname'],
				                                  'page')

		config_page = {
			'has_sidebar': False,
			'has_details': False,
			'has_subtabs': False,
			'has_notes': False,
			'main_area_tabs': False,
			'gridConfig':{
				'sortBy': sortBy,
				'groupBy': groupBy,
				'columnWidth_overrideShitbang': {
				    'thumbnail': 50
				}}
		}

		if toolbar_module:
			config_page['classes2'] = {'toolbar': toolbar_module}

		self.args = dict(
			project     = parent_page_config['project'],
			projectname = parent_page_config['projectname'],
			app_id      = parent_page_config['app_id'],
			config_global = parent_page_config['config_global'],
			initialView = initialView,
			widget_name = self._WIDGETNAMEX + '/page',
			config_page = config_page,
			is_subtab = True
		)
		self.build()


##	def setFocus(self):
##		self
##
##	def focusInEvent(self):
##		if hasattr(self, 'content'):
##			self.content.setFocus()
##		else:
##			self.setFocus()

	def showEvent(self, event):
		super(EntityTab, self).showEvent(event)
		if not self._built:
			if hasattr(self.content, 'toolBar'):
				tb = self.content.toolBar.view_buttons_controller.on_first_show()
		self._built = True

	def build(self):
		self.__debug('')
		self.content = self.page_module.Page(self, **self.args)

		self.content.HACKSHIT_EntityTabWidget_Page = self.HACKSHIT_EntityTabWidget_Page
		self.content.HACKSHIT_EntityTabWidget = self.HACKSHIT_EntityTabWidget
		self.content.HACKSHIT_EntityTab = self

		self.content.build()
##		self.setContentsMargins(0,0,0,0)
##		self.content.widget.setContentsMargins(0,0,0,0)
##		self.content.widget.layout().setContentsMargins(0,0,0,0)
##		self.setStyleSheet('background-color:blue')
##		self.content.widget.setStyleSheet('background-color:red')

	def load(self, parent_page_data):
		#filters = ['id', 'is', [d['id'] for d in data]]
		# VERSION TAB REFACTOR THIS, MAN!
		# todo: Version.link_type/link_id
		data = parent_page_data
		if data[0]['entity_type']=='Shot':
			filters = {'conditions': {
				'conditions': [['shot_id', 'is', [x['id'] for x in data]]],
				'operator': 'and'}}
			if 'LinkedVersionsTab' in self._WIDGETNAMEX:
				# oh dear, this is SCREAMING for a refactor > extract get_filters method
				steps = self.content.toolBar.stepCombo.getCheckedData()
				if steps:
					filters['conditions']['conditions'].append(
					    ['step', 'is', [x['code'] for x in steps]])
		elif data[0]['entity_type']=='Movie':
			shot_ids = list(set([d['shot_id'] for d in data]))
			filters = {'conditions': {
			    'conditions': [['shot_id', 'is', shot_ids]],
			    'operator': 'and'}}
		else:
			filters = {'conditions': {
				'conditions': [['take_id', 'is', [d['id'] for d in data]]],
				'operator': 'and'}}

		self.content.load(filters, clear=False, _caller='EntityTabWidget')
		self.content.SUBTAB_PARENT_ENTITIES_HACK = data

	def clear(self):
		self.__debug('clear %s'%self._WIDGETNAMEX)
		self.content.views().clear()
		self.content.GRID._current_filters = None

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
		self.content.load(filters, clear=False, _caller='LinkedShotsTab')


class Linked_Asset_to_Seqs_Tab(EntityTab):
	_widget_namex = 'Linked_Asset_to_Seqs'
	__debug = loggers.register_logger(_LOGNAME+'.Linked_Asset_to_Seqs_Tab').debug

	def __init__(self, parent, config_page):
		self.__debug('')
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/Linked_Asset_to_Seqs_Tab'
		super(Linked_Asset_to_Seqs_Tab, self).__init__(parent, 'Sequence', config_page)


	def load(self, data):
		# VERSION TAB REFACTOR THIS, MAN!
		import qshot.sql.helpers as sqh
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
			      AND `Asset`.id IN (%s)""" % ', '.join(ids)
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
				GROUP BY Shot_1.sequence_id, `Asset`.id""" % (data[0]['project_id'], ', '.join(ids))

		SHITTY_HACK_result = sqh.execute(SHITTY_HACK)
		filters = {'conditions': {
			'conditions': [['id', 'is', [d['sequence_id'] for d in SHITTY_HACK_result]]],
			'operator': 'and'}}
		self.content.load(filters, clear=False, _caller='Linked_Asset_to_Seqs')



class SeqTab_Linked_Assets(EntityTab):
	_widget_namex = 'SeqTab_Linked_Assets'
	__debug = loggers.register_logger(_LOGNAME+'.SeqTab_Linked_Assets').debug

	def __init__(self, parent, config_page):
		self.__debug('')
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/SeqTab_Linked_Assets'
		super(SeqTab_Linked_Assets, self).__init__(parent, 'Asset', config_page)


	def load(self, data):
		# VERSION TAB REFACTOR THIS, MAN!
		import qshot.sql.helpers as sqh
		ids = map(str, [x['id'] for x in data])
		if data[0]['projectname']=='knutsen': # if track_assets_on=='Sequence'
			raise Exception('not on knutsen')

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

		SHITTY_HACK_result = sqh.execute(SHITTY_HACK)
		filters = {'conditions': {
		    'conditions': [['id', 'is', [d['asset_id'] for d in SHITTY_HACK_result]]],
		    'operator': 'and'}}
		self.content.load(filters, clear=False, _caller='Linked_Asset_to_Seqs')

class Linked_Asset_to_Shots_Tab(EntityTab):
	_widget_namex = 'Linked_Asset_to_Shots'
	__debug = loggers.register_logger(_LOGNAME+'.Linked_Asset_to_Shots_Tab').debug

	def __init__(self, parent, config_page):
		self.__debug('')
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/Linked_Asset_to_Shots_Tab'
		super(Linked_Asset_to_Shots_Tab, self).__init__(parent, 'Shot', config_page)


	def load(self, data):
		# VERSION TAB REFACTOR THIS, MAN!
		import qshot.sql.helpers as sqh
		ids = map(str, [a['id'] for a in data])
		SHITTY_HACK = '''SELECT `Asset`.id AS asset_id, Asset.code AS asset_code, Shot_1.code AS shot_code, Shot_1.id AS shot_id
FROM `Asset` LEFT OUTER JOIN `x_Shot_Asset` AS `x_Shot_Asset_1` ON `Asset`.id = `x_Shot_Asset_1`.`Asset_id`
LEFT OUTER JOIN `Shot` AS `Shot_1` ON `Shot_1`.id = `x_Shot_Asset_1`.`Shot_id`
WHERE `Asset`.retired = 0
	AND `Asset`.id IN (%s)''' % ', '.join(ids)
		SHITTY_HACK_result = sqh.execute(SHITTY_HACK)
		filters = {'conditions': {
			'conditions': [['id', 'is', [d['shot_id'] for d in SHITTY_HACK_result]]],
			'operator': 'and'}}
		self.content.load(filters, clear=False, _caller='Linked_Asset_to_Shots')



SHOW_SUBPANEL = False
class LinkedVersionsTab(EntityTab):
	_widget_namex = 'Version'
	__debug = loggers.register_logger(_LOGNAME+'.LinkedVersionsTab').debug

	def __init__(self, parent, config_page):
		self.__debug('')
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/LinkedVersionsTab'
		super(LinkedVersionsTab, self).__init__(parent, 'Version', config_page)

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
		self.content.toolBar.signal_toolbar_step_selected.connect(self._on_steps_changed)

	def _on_steps_changed(self, steps):
		if hasattr(self.content, 'SUBTAB_PARENT_ENTITIES_HACK'):
			self.load(self.content.SUBTAB_PARENT_ENTITIES_HACK)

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
		self.__debug(self._WIDGETNAMEX)
		from qshot.sql.model import Task, or_
		ids = [e['id'] for e in data]
		page_type = self.parent_page_config['page_type']
		if not ids:
			self.content.clear()
			return
		if page_type=='Assetfile':
			data = data[0]
			if data['link_type'] in ('Project','Sequence'):
				self.content.clear()
			elif data['link_type'] == 'Asset':
				#ids = set([e['asset_id'] for e in data])
				records = Task.find(Task.asset_id==data['asset_id'])
			elif data['link_type'] == 'Shot':
				records = Task.find(Task.shot_id==data['shot_id'])
		elif page_type=='Asset':
			records = Task.find(Task.asset_id.in_(ids))
		elif page_type=='Shot':
			records = Task.find(Task.shot_id.in_(ids))
		elif page_type=='Task':
			asset_ids = [e['asset_id'] for e in data if e['asset_id']]
			shot_ids = [e['shot_id'] for e in data if e['shot_id']]

			if asset_ids and shot_ids:
				records = Task.find(or_(Task.asset_id.in_(asset_ids),
								         Task.shot_id.in_(shot_ids)))
			elif asset_ids:
				records = Task.find(Task.asset_id.in_(asset_ids))
			elif shot_ids:
				records = Task.find(Task.shot_id.in_(shot_ids))

		elif page_type=='Movie':
			shot_ids = set([x['shot_id'] for x in data])
			records = Task.find(Task.shot_id.in_(shot_ids))

		elif page_type=='Version':
			shot_ids = set([x['shot_id'] for x in data])
			records = Task.find(Task.shot_id.in_(shot_ids))

		if not records:
			self.content.clear()
			return

		import qshot.config_tasks as config_tasks
		extract = [e.extract() for e in records]
		extract = config_tasks.sort_tasks_by_step(extract)
		for i, e in enumerate(extract):
			e['SORT_FIELD'] = i

		if CONFIG.TASK_TOTAL:
			from qshot.reader2 import QueryResult
			result = QueryResult({
			    'records':    records,
			    'data':       extract
			})
			self.content.GRID._on_data_loaded(result, caller='LinkedTasksTab.load')
		else:
			self.content.GRID._on_data_loaded(extract, caller='LinkedTasksTab.load')


class TabBar(QtGui.QTabBar):
	pass

class AssetfileTab(EntityTab):
	_widget_namex = 'Assetfile'

	def __init__(self, parent, config_page, link_type):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/AssetfileTab'
		super(AssetfileTab, self).__init__(parent, 'Assetfile', config_page)
		self.content.link_type = link_type # hack hack hack
		#self.setAcceptDrops(True)

	def load(self, data):
		self.content.load(data)

	def load_siblings(self, data):
		self.content.load(data)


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

		#find(Asset.shot_id.in_(ids))
		assets = [a.extract() for a in assets]
		self.content.GRID._on_data_loaded(assets, caller='LinkedAssetsTab.load')



class LinkedTakesTab(EntityTab):
	_widget_namex = 'LinkedTakesTab'

	def __init__(self, parent, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/LinkedTakesTab'
		#import qshot.entities.asset.page.linked_assets_toolbar as module
		super(LinkedTakesTab, self).__init__(parent, 'Take', config_page,
				                             initialView='gridView',
				                             toolbar_module = None)

	def load(self, data, LOAD_ID):
		# stupid bug: reload signl passed directly to grud, not through this tab
		fancyfilters = [['shots>Shot.id', 'is', [s['id'] for s in data]],
		                #['project_id','is', self.parent_page_config['project']['id']],
		                ['status','is_not', 'planned']]
		self.content.GRID.load(fancyfilters, LOAD_ID=LOAD_ID)

	def reload(self):
		self.content.GRID.reload()


class ShotCardTab(EntityTab):
	def __init__(self, parent, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/ShotCardTab'
		super(ShotCardTab, self).__init__(parent, 'ShotCard', config_page,
				                          initialView = None,
				                          toolbar_module = None)

	def build(self):
		class ShotcardToolbar(QtGui.QFrame):
			signal_print = QtCore.pyqtSignal()
			signal_tear_off = QtCore.pyqtSignal()
			signal_open_in_browser = QtCore.pyqtSignal()

			def __init__(self, parent):
				super(ShotcardToolbar, self).__init__(parent)
				lay = QtGui.QVBoxLayout(self)
				self.setLayout(lay)
				lay.setMargin(0)
				self.setContentsMargins(0,0,0,0)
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
		import qshot.programs.dragon.shotcards.shotcard as shotcard_solan
		import qshot.programs.dragon.shotcards2.shotcard as shotcard_hakke

		if 'qshot-dev' in __file__:
			print 'reload shotcard'
			reload(shotcard_hakke)

		if data[0]['projectname'] == 'solan2':
			shotcard = shotcard_solan
		else:
			shotcard = shotcard_hakke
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


class ExploreTab(qshot.qt.widgets.stateful.StatefulFrame):
	_widget_namex = 'Explore'
	__debug = loggers.register_logger(_LOGNAME+'.ExploreTab').debug

	def __init__(self, parent, SUBTAB_ARGS):
		self.__debug('')
		self._WIDGETNAMEX = SUBTAB_ARGS['name']+'/ExploreTab'
		super(ExploreTab, self).__init__(parent)
		for k in ('projectname', 'app_id', 'config_global'):
			assert k in SUBTAB_ARGS

		layout = QtGui.QVBoxLayout(self)
		layout.setMargin(0)
		self.setLayout(layout)

		from qshot.gui.explorer_widget import ExplorerWidget
		self.content = ExplorerWidget(self, SUBTAB_ARGS=SUBTAB_ARGS)
		layout.addWidget(self.content)

	def clear(self):
		self.content.hide_widgets()



class ProjectUsersTab(QtGui.QWidget):
	_widget_namex = 'ProjectUsers'
	def __init__(self, parent, page_type, projectname, app_id, config_global):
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

	def load(self, project_id):
		import qshot.sql.model as m
		# linked='users'
		query = m.Project.query().filter(m.Project.id==project_id)
		query = query.options(m.sq.orm.joinedload('users'))
		entity = query.one()
		linked_entities = entity.users
		linked_entities = [e.extract() \
				           for e in sorted(linked_entities, key=lambda x: x.firstname)]
		self.content.GRID._on_data_loaded(linked_entities, caller='ProjectUsersTab.load')

##	def clear(self):
##		self.content.GRID.clear()



import qshot.entities.user.page.user_page
class ProjectUserTabGui(qshot.entities.user.page.user_page.Page):
	_USER_IN_PROJECT_PAGE_HACK___auto_load = False
	_USER_IN_PROJECT_PAGE_HACK___basic_layout = True


class ProjectFileSizes(QtGui.QWidget):
	_widget_namex = 'ProjectFileSizes'
	_WIDGETNAMEX = 'ProjectFileSizes'
	def __init__(self, parent, config_page):
		super(ProjectFileSizes, self).__init__(parent)
		from qshot.qt.QtWebKit import QWebView
		self.webView = QWebView()
		self.webView.setUrl(QtCore.QUrl(
			'file:///S:/foldersizes_reports/feature/knerten_03/report_qshot.html'))

		lay = QtGui.QVBoxLayout(self)
		lay.addWidget(self.webView)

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

if __name__=='__main__':
	from qshot.qt.darkscheme import applyScheme
	app = QtGui.QApplication([])

	mainWidget = QtGui.QWidget(None)
	layout = QtGui.QVBoxLayout(mainWidget)
	widget = TearOffableTabWidget(mainWidget, _WIDGETNAMEX='sdlsdkjsd')
	widget.setContentsMargins(5,5,5,5)
	tabBar = widget.tabBar()
	tabBar.setExpanding(True)

	#widget.setDocumentMode(True)
	tab1 = QtGui.QWidget()
	tab1Lay = QtGui.QVBoxLayout()
	tab1.setLayout(tab1Lay)
	tab1Lay.addWidget(QtGui.QPushButton('a'))
	widget.addTab(tab1, 'Shots')
	widget.addTab(QtGui.QPushButton('b'), 'Takes')
	layout.addWidget(widget)
	layout.setMargin(5)
	mainWidget.show()
	mainWidget.move(100,100)

	mainWidget2 = QtGui.QWidget(None)
	layout = QtGui.QVBoxLayout(mainWidget2)
	widget = TearOffableTabWidget(mainWidget2, _WIDGETNAMEX='sdlsdkjsd')
	widget.setDocumentMode(True)
	widget.addTab(QtGui.QPushButton('a'), 'k')
	widget.addTab(QtGui.QPushButton('b'), 'uk')
	layout.addWidget(widget)
	mainWidget2.show()
	mainWidget2.move(300,100)

	applyScheme(mainWidget)
	applyScheme(mainWidget2)

>>>>>>> compatibility
	app.exec_()