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

from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.icons as qicons
import qshot.icons2 as qicons2
import qshot.qt.widgets.stateful
import qshot.loggers
from qshot.config2 import look
import qshot.config as CONFIG

_LOGNAME = 'qgui.entity_tabs'

class TornOffPanelWindow(QtGui.QMainWindow):
	signal_closed = QtCore.pyqtSignal()

##	def __init__(self, parent):
##		super(TornOffPanelWindow, self).__init__(parent)
##		self.resize(800, 600)

	def closeEvent(self, event):
		self.hide()
		self.signal_closed.emit()
		event.ignore()

class TearOffableTabWidget(qshot.qt.widgets.stateful.StatefulTabWidget):
	signal_window_torn_off = QtCore.pyqtSignal()
	signal_restore_panel = QtCore.pyqtSignal()

	def __init__(self, parent, *args, **kwargs):
		#self._default_parent = parent
		self._window = None
		self._is_torn_off = False
		self._icon = qicons.gui.open_in_new_window.getQPixmap()
		super(TearOffableTabWidget, self).__init__(parent, *args, **kwargs)
		#self.setDocumentMode(look['documentMode']) FAEN!
		#self.setStyleSheet('border: 1px solid rgb(68,68,68);')
##		self.setStyleSheet('border-top: 1px rgb(168,68,168);'
##		                   'border-left: 1px rgb(168,68,68);'
##		                   'border-right: 1px solid rgb(168,68,68);'
##		                   'border-bottom: 1px solid transparent;')

		self.setDocumentMode(False)


	def _clickAreaRect( self ):
		rect = self.rect()
		return QtCore.QRect(rect.width() - 20, rect.y(), rect.width(), rect.height())

	def paintEvent( self, event):
		if not self._is_torn_off:
			painter = QtGui.QPainter()
			painter.begin(self)

			clickArea = self._clickAreaRect()
			painter.drawPixmap(clickArea.x(), clickArea.y()+4, self._icon)
			painter.end()

		super(TearOffableTabWidget, self).paintEvent(event)

	def mouseReleaseEvent(self, event):
		if self._clickAreaRect().contains(event.pos()):
			print 'mouseReleaseEvent', event.pos()
			self.tearOff()#(event.pos())
			event.accept()
		else:
			event.ignore()

	def tearOff(self):
		if not self._window:
			self._window = TornOffPanelWindow(self.parent())
			self._window.signal_closed.connect(self.restore)
			self._window.resize(800, 600)
			#self._window.closeEvent = self.restore

		self._is_torn_off = True
		self._window.setCentralWidget(self)
		self._window.show()

		# the signal_window_torn_off signal must be set on child TabWidget class
		self.signal_window_torn_off.emit()

	def restore(self):
		self._is_torn_off = False
		self.signal_restore_panel.emit()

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
	__debug = qshot.loggers.register_logger(_LOGNAME+'.EntityTabWidget').debug
	__info  = qshot.loggers.register_logger(_LOGNAME+'.EntityTabWidget').info
	__critical  = qshot.loggers.register_logger(_LOGNAME+'.EntityTabWidget').critical

	def __init__(self, parent, SUBTAB_ARGS):

		self.__debug('')
		self._DICT = self.__dict__
		self.config_page = SUBTAB_ARGS.pop('config_page')
		self._WIDGETNAMEX = self.config_page['name'] + '/SubTabs'
		super(EntityTabWidget, self).__init__(parent)

		if look['colors']['EntityTabWidget']:
			self.setStyleSheet(look['colors']['EntityTabWidget'])

		for k in ('projectname', 'app_id', 'config_global'):
			assert k in SUBTAB_ARGS
		self.SUBTAB_ARGS = SUBTAB_ARGS
		page_type = SUBTAB_ARGS['page_type']
		self.current_sequence = ''
		self.tabs = {}

		# store the arguments to each call to self.load, so that we can auto load
		# the correct content whenever user changes tab
		self._last_load_data = {}
		self.currentChanged.connect(self._on_current_changed)

		tm = time.time()
		self.build_tabs(page_type)
		print '    BUILD EntityTabWidget 1: %s sec' % round(time.time()-tm, 3)

		# preselect tabs
		if page_type == 'Project':
			self.setCurrentIndex(1)

	def build_tabs(self, page_type):
		ADD_TAB = self.addTab

		if page_type in ('Project', 'Asset', 'Sequence',  'Shot', 'Task', 'Take'):
			tm = time.time()
			self.tabs['Explore'] = ExploreTab(self, self.config_page)#, app_id, config_global)
			self.addTab(self.tabs['Explore'],
			            qicons.filetypes.folders.folder_grey.getQIcon(),
			            "File Browser")
			print (''*80) + 'LOAD EXPLORER: %s seconds' % round(time.time()-tm, 4)
			self.__critical('LOAD EXPLORER: %s seconds' % round(time.time()-tm, 4))
			self

		# todo: only import/load entity tabs when tab first shown
		if page_type in ('Shot', 'Task', 'Take'):
			self.tabs['Version'] = LinkedVersionsTab(self, self.config_page)
			ADD_TAB(self.tabs['Version'],
		            qicons.shotgun.Version.getQIcon(),
		            "Versions")

		#if page_type == 'Shot' and self.config_page['project']['technique'] == 'Stop Motion':
		if page_type == 'Shot' and self.config_page['projectname'] in ('solan','solan2','hakkebakke_pilot'):
			self.tabs['Take'] = LinkedTakesTab(self, self.config_page)
			ADD_TAB(self.tabs['Take'], qicons2.qshot.take.getQIcon(), 'Takes')

		if page_type == 'Sequence':
			self.tabs['Shot'] = LinkedShotsTab(self, self.config_page)
			ADD_TAB(self.tabs['Shot'], qicons2.shotgun.Shot.getQIcon(), 'Shots')

			if self.config_page['projectname'] == 'solan2':
				#import qshot.programs.dragon.cutlist_gui as cutlist_gui
				self.tabs['SmCuts'] = SmCutsTab(self, self.config_page)
				ADD_TAB(self.tabs['SmCuts'], qicons2.shotgun.Cut.getQIcon(), 'Cuts')


		if page_type in ('Project', 'Asset', 'Sequence', 'Task', 'Shot'):
			self.tabs['Assetfile'] = AssetfileTab(self,
		                                          self.config_page,
		                                          link_type=page_type)#, app_id, config_global)
			ADD_TAB(self.tabs['Assetfile'],
		                qicons.icons.gallery_grey.getQIcon(),
		                'Gallery')

##		if page_type == 'Shot':
##			self.tabs['Asset'] = LinkedAssetsTab(self,
##			                                self.config_page,
##			                                link_type=page_type)#, app_id, config_global)
##			ADD_TAB(self.tabs['Asset'],
##			            qicons.shotgun.Asset.getQIcon(),
##			            'Assets')

		if page_type == 'Project':
			try:
				self.tabs['User'] =  ProjectUsersTab(self, **self.config_page)
				ADD_TAB(self.tabs['User'], "Users")
			except:
				print 'PROJECT USERS NADA'

		if page_type == 'Task':
			self.tabs['Task'] =  LinkedTasksTab(self, self.config_page)
			ADD_TAB(self.tabs['Task'], 'Related Tasks')
		elif page_type in ('Asset','Shot'):
			self.tabs['Task'] =  LinkedTasksTab(self, self.config_page)
			ADD_TAB(self.tabs['Task'], 'Tasks')


	def get_visible_tab(self):
		visible_tabs =  [t for t in self.tabs.values() if t.isVisible()]
		visibletab = visible_tabs and visible_tabs[0] or None
		self.__debug(str(visibletab))
		return visibletab

##	def setEnabled(self, x):
##		super(EntityTabWidget, self).setEnabled(x)
##	def setDisabled(self, x):
##		super(EntityTabWidget, self).setDisabled(x)


	def clear(self):
		self.__debug('EntityTabWidget.clear() start')
		for tab in self.tabs.values():
			tab.clear()
		self.__debug('EntityTabWidget.clear() done')

	def _on_current_changed(self, *x):
		if self._last_load_data:
			self.load(**self._last_load_data)

	def load(self, data, projectname='', seqname='', what=''):
		self.__debug('len(data)=%s, projectname=%s, seqname=%s, what=%s' \
				     % (len(data), projectname, seqname, what))
		self._last_load_data = {'data':data, 'projectname':projectname,
				                'seqname':seqname, 'what':what}
		if not data:# or len(data)!=1:
			self.setDisabled(True)
			self.__debug('no data; abort entity_tabs.load')
			return

		visible_tab = self.get_visible_tab()
		if not visible_tab or self.height()==0:
			self.__debug('no entity_tabs visible')
			return

		self.setEnabled(True)
		page_type = self.SUBTAB_ARGS['page_type']

		def _load_assetfile():
			self.__info('Assetfile.load start')
			self.tabs['Assetfile'].load(data)
			self.__info('Assetfile.load done - %s seconds'%round(time.time()-tm, 4))

		def _load_shots():
			self.__info('LinkedShotsTab.load start')
			self.tabs['Shot'].load(data)
			self.__info('LinkedShotsTab.load done - %s seconds'%round(time.time()-tm, 4))

		def load_exploretab(page_type, dev=False):
			self.__info('ExploreTab.load start')
			self.tabs['Explore'].content.set_shitfucker(page_type, None, data)
			self.__info('ExploreTab.load done - %s seconds'%round(time.time()-tm, 4))

		set_shitfucker = self.tabs['Explore'].content.set_shitfucker

		if page_type in ('Asset','Shot','Task'):
			if visible_tab._widget_namex=='Task':
				visible_tab.load(data)
				return

		tm = time.time()

		if page_type=='Project':
			if visible_tab._widget_namex=='Explore':
				load_exploretab('Project')
			elif visible_tab._widget_namex=='ProjectUsers':
				self.__info('ProjectUsers.load start')
				self.tabs['User'].load(project_id=data[0]['id'])
				self.__info('ProjectUsers.load done - %s seconds'%round(time.time()-tm, 4))
			else:
				_load_assetfile()

			return

		elif page_type=='Asset':
			if visible_tab._widget_namex=='Explore':
				load_exploretab('Asset')
			else:
				_load_assetfile()

			return

		elif page_type=='Take':
			if visible_tab._widget_namex=='Explore':
				load_exploretab('Take')
			else:
				visible_tab.load(data)

		elif page_type=='Task':
			# just do this here for now, move to reader
			# Tasks dont load shots by default, so get it now
			if visible_tab._widget_namex=='Assetfile':
				_load_assetfile()
			elif visible_tab._widget_namex=='Version':
				steps    = list(set([d['step'] for d in data]))
				shot_ids = list(set([d['shot_id'] for d in data]))
				# light and step not separate (yet)
				# IF PELLE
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
				visible_tab.content.load(filters, clear=False, _caller='EntityTabWidget')

			elif visible_tab._widget_namex=='Explore':
				import qshot.sql.model as m
				if data[0]['link_type']=='Shot':
					if data[0]['shot_id']:
						# so fokking ugly - query for every click
						shot = m.Shot.find_one(m.Shot.id==data[0]['shot_id'])

						shotdata = shot.extract()
					self.current_sequence = shot['seqname']
					set_shitfucker('Shot',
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
						if asset.path_root:
							set_shitfucker('Asset', None, assetdata,
							               step=data[0]['step'])


		elif page_type=='Sequence':
			if visible_tab._widget_namex=='Explore':
				#set_shitfucker('Asset', 'root', data)
				filters = {'conditions': {
					'conditions': [['sequence_id', 'is', [d['id'] for d in data]]],
					'operator': 'and'}}
				#visible_tab.content.load(filters, clear=False, _caller='EntityTabWidget')
				set_shitfucker('Sequence', what, data,
					           projectname=self.SUBTAB_ARGS['projectname'],
					           seqname=seqname)
			elif visible_tab._widget_namex == 'Assetfile':
				_load_assetfile()
			elif visible_tab._widget_namex == 'LinkedShotsTab':
				_load_shots()
			elif visible_tab._widget_namex == 'SmCutsTab':
				seqname = data[-1]['code']
				self.tabs['SmCuts'].load(seqname)

		# temp page hack
		elif page_type=='Shot':
			if projectname=='':
				raise ValueError('projectname')

			if visible_tab._widget_namex=='Explore':
				if not data:
					# when a sequence is selected in gui, this is called from
					# Page.set_sequence with just project and seq names
					# seqname = seqname or self.current_sequence')
					seqname = seqname or self.current_sequence
					self.current_sequence = seqname
					set_shitfucker('Shot', what, data,
					             projectname=self.SUBTAB_ARGS['projectname'],
					             seqname=seqname)
				else:
					self.current_sequence  = data[0]['seqname']
					set_shitfucker('Shot', what, data,
					             projectname = data[0]['projectname'],
					             seqname = data[0]['seqname'],
					             shotname = data[0]['code'])
			else:
				visible_tab.load(data)

##			elif visible_tab._widget_namex=='LinkedAssetsTab':
##				# shaddap, need a load method on EntityTab.
##				# EntityTab.content is actual page, such stupidity
##				visible_tab.load([d['id'] for d in data])
##
##			else:
##				#filters = ['id', 'is', [d['id'] for d in data]]
##				# VERSION TAB REFACTOR THIS, MAN!
##				filters = {'conditions': {
##					'conditions': [['shot_id', 'is', [d['id'] for d in data]]],
##					'operator': 'and'}}
##				visible_tab.load(filters, clear=False, _caller='EntityTabWidget')


class EntityTab(qshot.qt.widgets.stateful.StatefulSplitter):
	_widget_namex = 'SET IN SUBCLASS'
	after_grid_selection_changed = QtCore.pyqtSignal

	_OVERRIDE_TOOLBAR_FIX_THIS = None
	__debug = qshot.loggers.register_logger(_LOGNAME+'.EntityTab').debug

	def __init__(self,
	             parent,
	             page_type,
	             parent_page_config,
	             initialView = 'boxView',
	             sortBy = '',
	             groupBy = '',
	             toolbar_module = None):
		super(EntityTab, self).__init__(parent)
		self.__debug('')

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

	def build(self):
		self.__debug('')
		self.content = self.page_module.Page(self, **self.args)
		self.content.build()
		self.setContentsMargins(0,0,0,0)
		self.content.widget.setContentsMargins(0,0,0,0)

	def load(self, data):
		#filters = ['id', 'is', [d['id'] for d in data]]
		# VERSION TAB REFACTOR THIS, MAN!
		# todo: Version.link_type/link_id
		if data[0]['entity_type']=='Shot':
			filters = {'conditions': {
				'conditions': [['shot_id', 'is', [d['id'] for d in data]]],
				'operator': 'and'}}
		else:
			filters = {'conditions': {
				'conditions': [['take_id', 'is', [d['id'] for d in data]]],
				'operator': 'and'}}

		self.content.load(filters, clear=False, _caller='EntityTabWidget')


	def clear(self):
		self.__debug('clear %s'%self._WIDGETNAMEX)
		self.content.views().clear()
		if CONFIG.process_events:
			self.__debug('%s > processEvents start'%self._WIDGETNAMEX)
			QtGui.QApplication.processEvents() #
			self.__debug('%s > processEvents done'%self._WIDGETNAMEX)


# dont need this class
class LinkedShotsTab(EntityTab):
	_widget_namex = 'LinkedShotsTab'
	__debug = qshot.loggers.register_logger(_LOGNAME+'.LinkedShotsTab').debug

	def __init__(self, parent, config_page):
		self.__debug('')
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/LinkedShotsTab'
		super(LinkedShotsTab, self).__init__(parent, 'Shot', config_page)


	def load(self, data):
		#filters = ['id', 'is', [d['id'] for d in data]]
		# VERSION TAB REFACTOR THIS, MAN!
		filters = {'conditions': {
		    'conditions': [['sequence_id', 'is', [d['id'] for d in data]]],
		    'operator': 'and'}}
		self.content.load(filters, clear=False, _caller='LinkedShotsTab')



SHOW_SUBPANEL = False
class LinkedVersionsTab(EntityTab):
	_widget_namex = 'Version'
	__debug = qshot.loggers.register_logger(_LOGNAME+'.LinkedVersionsTab').debug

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

SHOW_SUBPANEL = False
class LinkedTasksTab(EntityTab):
	_widget_namex = 'Task'
	__debug = qshot.loggers.register_logger(_LOGNAME+'.LinkedTasksTab').debug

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
		if page_type=='Asset':
			entities = Task.find(Task.asset_id.in_(ids))
		elif page_type=='Shot':
			entities = Task.find(Task.shot_id.in_(ids))
		elif page_type=='Task':
			asset_ids = [e['asset_id'] for e in data if e['asset_id']]
			shot_ids = [e['shot_id'] for e in data if e['shot_id']]

			if asset_ids and shot_ids:
				entities = Task.find(or_(Task.asset_id.in_(asset_ids),
					                     Task.shot_id.in_(shot_ids)))
			elif asset_ids:
				entities = Task.find(Task.asset_id.in_(asset_ids))
			elif shot_ids:
				entities = Task.find(Task.shot_id.in_(shot_ids))

		if not entities:
			self.content.clear()
			return

		import qshot.config_tasks as config_tasks
		entities = [e.extract() for e in entities]
		entities = config_tasks.sort_tasks_by_step(entities)
		for i, e in enumerate(entities):
			e['SORT_FIELD'] = i
			#e['TEXT_COLOR'] = {'code': 'yellow'}
			#e['code'] = '<font color=red>%s</font>'%e['code']

		self.content.GRID._on_data_loaded(entities)


class TabBar(QtGui.QTabBar):
	pass

class AssetfileTab(EntityTab):
	_widget_namex = 'Assetfile'

	def __init__(self, parent, config_page, link_type):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/AssetfileTab'
		super(AssetfileTab, self).__init__(parent, 'Assetfile', config_page)
		self.content.link_type = link_type # hack hack hack
		#self.setAcceptDrops(True)

	def load(self, assets):
		self.content.load(assets)


class LinkedAssetsTab(EntityTab):
	_widget_namex = 'LinkedAssetsTab'

	def __init__(self, parent, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/LinkedAssetsTab'
		import qshot.entities.asset.page.linked_assets_toolbar as module
		super(LinkedAssetsTab, self).__init__(parent, 'Asset', config_page,
		                                      initialView='gridView',
		                                      toolbar_module = module)

	def load(self, data):
		ids = [d['id'] for d in data]
		from qshot.sql.model import Asset,Shot

		assets = Asset.query(joinedload=['tasks'])\
		    .filter(Asset.shots.any(Shot.id.in_(ids))).all()

		#find(Asset.shot_id.in_(ids))
		assets = [a.extract() for a in assets]
		self.content.GRID._on_data_loaded(assets)


class LinkedTakesTab(EntityTab):
	_widget_namex = 'LinkedTakesTab'

	def __init__(self, parent, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/LinkedTakesTab'
		#import qshot.entities.asset.page.linked_assets_toolbar as module
		super(LinkedTakesTab, self).__init__(parent, 'Take', config_page,
		                                      initialView='gridView',
		                                      toolbar_module = None)

	def load(self, data):
		import qshot.scratch as scratch
		reload(scratch)
		scratch.LinkedTakesTab__load(self, data)

class SmCutsTab(EntityTab):
	_widget_namex = 'SmCutsTab'

	def __init__(self, parent, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/LinkedTakesTab'
		#import qshot.entities.asset.page.linked_assets_toolbar as module
		super(SmCutsTab, self).__init__(parent, 'SmCuts', config_page,
		                                      initialView='gridView',
		                                      toolbar_module = None)

		class AudioFileView(QtGui.QTreeView):
			def __init__(self, parent=None):
				super(AudioFileView, self).__init__(parent)
				model = QtGui.QFileSystemModel()
				self.setModel(model)

			def setRoot(self, path):
				if not os.path.exists(path):
					path = CONFIG.FEATURE +  r'solan2/editorial/sequences'
				index = self.model().setRootPath(path)
				self.setRootIndex(index)

			def selectionChanged(self, *x):
				super(AudioFileView, self).selectionChanged(*x)
				files = [self.model().filePath(idx) for idx in self.selectedIndexes()]
				files = sorted(set(files))
				self.audioButton.setAudio(files[0], False)

			def mouseDoubleClickEvent(self, event):
				super(AudioFileView, self).mouseDoubleClickEvent(event)
				files = [self.model().filePath(idx) for idx in self.selectedIndexes()]
				files = sorted(set(files))
				self.audioButton.setAudio(files[0], True)

		self.sub_panel = AudioFileView(self)
		self.sub_panel.setRoot(CONFIG.FEATURE+'solan2/editorial/sequences/q349.8/audio/shots')
		audioPanel = QtGui.QWidget(self)
		audioLayout = QtGui.QVBoxLayout(audioPanel)
		import qshot.qt.phonon as phonon
		self.audioButton = phonon.PlayAudioButton()
		self.audioButton.setAudio(CONFIG.FEATURE+'solan2/editorial/sequences/q349.8/audio/shots/q349.8_s001.0_v001__0000-0073__00-10.wav')
		audioLayout.addWidget(self.sub_panel)
		audioLayout.addWidget(self.audioButton)

		self.sub_panel.audioButton = self.audioButton
		#self.sub_panel.setContentsMargins(35,35,35,35)

		#self.addWidget(self.content.widget)
		self.addWidget(audioPanel)

	def load(self, seqname):
		self.content.load('solan2', seqname)
		self.sub_panel.setRoot(CONFIG.FEATURE+'solan2/editorial/sequences/%s/audio/shots' % seqname)

class ExploreTab(qshot.qt.widgets.stateful.StatefulFrame):
	_widget_namex = 'Explore'
	__debug = qshot.loggers.register_logger(_LOGNAME+'.ExploreTab').debug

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
		self.content.hide_treewidget()

##		thread = ExploreTabThread()
##		thread.sig_loaded_widget.connect(self._on_loaded_widget)
##		thread.run()
##
##	def _on_loaded_widget(self, widget):
##		self.mainLayout.addWidget(widget)
##		self.content = widget
##
##
##class ExploreTabThread(QtCore.QThread):
##	sig_loaded_widget = QtCore.pyqtSignal(object)
##	def run(self):
##		time.sleep(15)
##		tm = time.time()
##		from qshot.gui.explorer_widget import ExplorerWidget
##		widget = ExplorerWidget()
##		prinxt '\n\nLOADED EXPLORERWIDGET', round(time.time()-tm, 4)
##		self.sig_loaded_widget.emit(widget)

class ProjectUsersTab(QtGui.QWidget):
	_widget_namex = 'ProjectUsers'
	def __init__(self, parent, page_type, projectname, app_id, config_global):
		super(ProjectUsersTab, self).__init__(parent)

		kwargs = {'projectname': projectname,
				  'app_id': app_id,
				  'config_global': config_global}

		from qshot.entities.user.page.user_page import Page

		# build the BASIC version of the user page. This is so hacky scmacky that it hurts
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
		self.content.GRID._on_data_loaded(linked_entities)

	def clear(self):
		self.content.GRID.clear()



import qshot.entities.user.page.user_page
class ProjectUserTabGui(qshot.entities.user.page.user_page.Page):
	_USER_IN_PROJECT_PAGE_HACK___auto_load = False
	_USER_IN_PROJECT_PAGE_HACK___basic_layout = True


class WevView(QtGui.QWidget):
	def __init__(self, parent):
		super(WevView, self).__init__(parent)

		from qshot.qt import QtWebKit

		#super(WEBTEST,self).__init__(parent)
		#self.widget = self
		#self.setUrl(QtCore.QUrl('http://www.mrdoob.com/#/137/voxels_liquid'))
		layout = QtGui.QVBoxLayout(self)
		#self.widget.setLayout(layout)
		self.webview = QtWebKit.QWebView(self)
		layout.addWidget(self.webview)
		self.webview.setUrl(QtCore.QUrl('http://dhtmlx.com/docs/products/dhtmlxGantt/01_basic.html'))

if __name__=='__main__':
	app = QtGui.QApplication([])
	gui = EntityTabWidget(None, None, ('x','y'), {'a':1})
	from qshot.qgrid._dependencies.window2 import applyScheme
	applyScheme(gui)
	gui.show()
	app.exec_()