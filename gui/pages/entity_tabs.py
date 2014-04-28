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
import qshot.qt.widgets.stateful
import qshot.loggers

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
			print event.pos()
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

	def __init__(self, parent, SUBTAB_ARGS):
		self.__debug('')
		self._DICT = self.__dict__
		#qshot.qt.widgets.stateful.StatefulWidget.__init__(self, None, name)
		self.config_page = SUBTAB_ARGS.pop('config_page')
		self._WIDGETNAMEX = self.config_page['name'] + '/SubTabs'
		super(EntityTabWidget, self).__init__(parent)

		for k in ('projectname', 'app_id', 'globalGridConfig'):
			assert k in SUBTAB_ARGS
		self.SUBTAB_ARGS = SUBTAB_ARGS
		page_type = SUBTAB_ARGS['page_type']
		ADD_TAB = self.addTab
		self.current_sequence = ''
		self.tabs = {}

		# store the arguments to each call to self.load, so that we can auto load
		# the correct content whenevr user changes tab
		self._last_load_data = {}
		self.currentChanged.connect(self._on_current_changed)

		if page_type in ('Project', 'Asset', 'Shot', 'Task'):
			self.tabs['Explore'] = ExploreTab(self, self.config_page)#, app_id, globalGridConfig)
			ADD_TAB(self.tabs['Explore'],
			        qicons.filetypes.folders.folder_grey.getQIcon(),
			        "File Browser")

		# todo: only import/load entity tabs when tab first shown
		if page_type in ('Shot', 'Task'):
			self.tabs['Version'] = VersionTab(self, self.config_page)
			ADD_TAB(self.tabs['Version'],
			        qicons.shotgun.Version.getQIcon(),
			        "Versions")

		elif page_type == 'Sequence':
			self.tabs['Shot'] = ShotTab(self, self.config_page)
			ADD_TAB(self.tabs['Shot'],
			        qicons.shotgun.Shot.getQIcon(),
			        "Shots")


		if page_type in ('Project', 'Asset'):
			self.tabs['Assetfile'] = AssetfileTab(self,
						                          self.config_page,
						                          link_type=page_type)#, app_id, globalGridConfig)
			ADD_TAB(self.tabs['Assetfile'],
			            qicons.icons.gallery_grey.getQIcon(),
			            'Gallery')

		if page_type == 'Project':
			try:
				self.tabs['User'] =  ProjectUsersTab(self, **self.config_page)
				ADD_TAB(self.tabs['User'], "Users")
			except:
				print 'PROJECT USERS NADA'

		# preselect tabs
		if page_type == 'Project':
			self.setCurrentIndex(1)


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
		self.__debug('')
		for tab in self.tabs.values():
			tab.clear()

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

		def load_exploretab(page_type, dev=False):
			self.__info('ExploreTab.load start')
			self.tabs['Explore'].content.set_shitfucker(page_type, None, data)
			self.__info('ExploreTab.load done - %s seconds'%round(time.time()-tm, 4))
		set_shitfucker = self.tabs['Explore'].content.set_shitfucker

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

		elif page_type=='Task':
			# just do this here for now, move to reader
			# Tasks dont load shots by default, so get it now
			if visible_tab._widget_namex=='Version':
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
						try:
							shot = m.Shot.find_one(m.Shot.id==data[0]['shot_id'])
						except:
							# haha. this needs to be cleaned up big time
							shot = m.Shot.query_include_retired().filter(m.Shot.id==data[0]['shot_id'])
							if shot.all():
								print 'RETIRED SHOT!'
								return

						shotdata = shot.extract()
					self.current_sequence  = shot['seqname']
					set_shitfucker('Shot', data[0]['step'], [shotdata],
					               projectname = shotdata['projectname'],
					               seqname     = shotdata['seqname'],
					               shotname    = shotdata['code'],
					               set_button = True)
				elif data[0]['link_type']=='Asset':
					if data[0]['asset_id']:
						asset = m.Asset.find_one(m.Asset.id==data[0]['asset_id'])
						assetdata = asset.extract()
						if asset.path_root:
							set_shitfucker('Asset', None, assetdata)


		elif page_type=='Sequence':
			#set_shitfucker('Asset', 'root', data)
			filters = {'conditions': {
				'conditions': [['sequence_id', 'is', [d['id'] for d in data]]],
				'operator': 'and'}}
			visible_tab.content.load(filters, clear=False, _caller='EntityTabWidget')

		# temp page hack
		elif page_type=='Shot':
			if projectname=='':
				raise ValueError('projectname')

			if visible_tab._widget_namex=='Explore':
				if not data:
					# when a sequence is selcted in gui, this is called from
					# Page.set_sequence with just project and seq names
					# seqname = seqname or self.current_sequence')
					seqname = seqname or self.current_sequence
					self.current_sequence = seqname
					set_shitfucker('Shot', what, data,
					             projectname=self.SUBTAB_ARGS['projectname'],
					             seqname=seqname)
				else:
					#print 'EntityTabWidget.load - useing shot.seqname'
					self.current_sequence  = data[0]['seqname']
					set_shitfucker('Shot', what, data,
					             projectname = data[0]['projectname'],
					             seqname = data[0]['seqname'],
					             shotname = data[0]['code'])
			else:
				#filters = ['id', 'is', [d['id'] for d in data]]
				# VERSION TAB REFACTOR THIS, MAN!
				filters = {'conditions': {
					'conditions': [['shot_id', 'is', [d['id'] for d in data]]],
					'operator': 'and'}}
				visible_tab.content.load(filters, clear=False, _caller='EntityTabWidget')


class EntityTab(qshot.qt.widgets.stateful.StatefulSplitter):
	_widget_namex = 'SET IN SUBCLASS'

	def __init__(self, parent, page_type, config_page):
		super(EntityTab, self).__init__(parent)

		# this MUST be set in subclass
		# self._WIDGETNAMEX = parent._WIDGETNAMEX + 'SET IN SUBCLASS'
		self.config_page = config_page

		page_module = qshot._get_page_module(page_type,
				                             config_page['projectname'],
				                             'page')

		self.content = page_module.Page(self,
				                        project     = config_page['project'],
				                        projectname = config_page['projectname'],
				                        app_id      = config_page['app_id'],
				                        globalGridConfig = config_page['config_global'],
				                        initialView = 'boxView',
				                        widget_name = self._WIDGETNAMEX + '/page',
		                                grid_enableDrag = config_page['has_notes'],
				                        hide_toolbar = False,
				                        hide_sidebar = True,
				                        hide_details = True,
				                        hide_subtabs = True)

		self.content.build()
		self.setContentsMargins(0,0,0,0)
		self.content.widget.setContentsMargins(0,0,0,0)

	def clear(self):
		self.content.views().clear()
		QtGui.QApplication.processEvents()


# dont need this class
class ShotTab(EntityTab):
	_widget_namex = 'ShotTab'
	def __init__(self, parent, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/ShotTab'
		super(ShotTab, self).__init__(parent, 'Shot', config_page)


SHOW_SUBPANEL = False
class VersionTab(EntityTab):
	_widget_namex = 'Version'
	def __init__(self, parent, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/VersionTab'
		super(VersionTab, self).__init__(parent, 'Version', config_page)

		if SHOW_SUBPANEL:
			self.sub_panel = VersionSubPanel(self, config_page)
			#self.sub_panel.setContentsMargins(35,35,35,35)

			self.addWidget(self.content.widget)
			self.addWidget(self.sub_panel)

			self.content.widget.load_media_from_versionpage.connect(
				self.sub_panel.load)


class AssetfileTab(EntityTab):
	_widget_namex = 'Assetfile'
	def __init__(self, parent, config_page, link_type):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/AssetfileTab'
		super(AssetfileTab, self).__init__(parent, 'Assetfile', config_page)
		self.content.link_type = link_type # hack hack hack
	def load(self, assets):
		self.content.load(assets)


class ExploreTab(qshot.qt.widgets.stateful.StatefulFrame):
	_widget_namex = 'Explore'
	__debug = qshot.loggers.register_logger(_LOGNAME+'.ExploreTab').debug

	def __init__(self, parent, SUBTAB_ARGS):
		self.__debug('')
		self._WIDGETNAMEX = SUBTAB_ARGS['name']+'/ExploreTab'
		super(ExploreTab, self).__init__(parent)
		for k in ('projectname', 'app_id', 'globalGridConfig'):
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
##		print '\n\nLOADED EXPLORERWIDGET', round(time.time()-tm, 4)
##		self.sig_loaded_widget.emit(widget)

class ProjectUsersTab(QtGui.QWidget):
	_widget_namex = 'ProjectUsers'
	def __init__(self, parent, page_type, projectname, app_id, globalGridConfig):
		super(ProjectUsersTab, self).__init__(parent)

		kwargs = {'projectname': projectname,
				  'app_id': app_id,
				  'globalGridConfig': globalGridConfig}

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

if __name__=='__main__':
	app = QtGui.QApplication([])
	gui = EntityTabWidget(None, None, ('x','y'), {'a':1})
	from qshot.qgrid._dependencies.window2 import applyScheme
	applyScheme(gui)
	gui.show()
	app.exec_()