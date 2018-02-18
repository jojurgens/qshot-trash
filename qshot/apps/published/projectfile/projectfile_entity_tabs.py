import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qtwidgets as qtw
import qshot.icons2 as qicons
import qshot.entities.filestructure.page.filestructure_page as filestructure_page
from qshot.config import default_projects
import qshot.lib.spyder.icon_manager as ima
from qshot.qgrid2.controller import Controller

import qshot.gui.pages.tabs as tabs
from qshot.gui.pages.tabs.circlejerk import TABNAMES

class EntityTabWidget(tabs.EntityTabWidget):
	def tabConfig(self, side='bottom'):
		if not self._tabConfig:
			self._tabConfig = ProjectFile_TabConfig(self)
			if side=='bottom':
				self._tabConfig.addBottomTabs()
			else:
				self._tabConfig.addRightTabs()
		return self._tabConfig

class SidebarRight(tabs.SidebarRight):
	pass



class ProjectFile_TabConfig(tabs.TabConfig):
	def addBottomTabs(self):
		TABS = self.tabs['bottom']
		TABS.append([TABNAMES['explore'], self._addExploreTab])
		TABS.append(['eventlog', self._addLogTab])

	def _addExploreTab(self):
		from  qshot.gui.pages.tabs.tab_explorer import ExploreTab
		self.daddy.addLazyTab(ExploreTab,  TABNAMES['explore'], 'File Browser',
		                      ima.icon('folder'))

	def _addChildFilesTab(self):
		self.daddy.addLazyTab(ChildFilesTab, 'childFiles', 'Related Files',
		                      ima.icon('editcopy'))

	def _addLogTab(self):
		self.daddy.addLazyTab(LogTab, 'log', 'Event Log',
		                      ima.icon('database'))


EntityTabWidget._TabConfig_class = ProjectFile_TabConfig


class ChildFilesTab(tabs.EntityTab):
	_widget_namex = 'ProjectFile2'

	def __init__(self, parent, APPX, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/ProjectFile2'
		super(ChildFilesTab, self).__init__(parent, APPX, 'ProjectFile2', config_page)

	def build(self):
		config_global = self.HACKSHIT_EntityTabWidget_Page.config_global
		self.content = filestructure_page.Page(self,
		                                       #app_id = self,
		                                       project = default_projects['no_project'],
		                                       projectname = default_projects['no_project']['code'],
		                                       config_global = config_global,
		                                       gridConfig = {'tiss': 'promp'})
		#page.build()

		self.content.HACKSHIT_EntityTabWidget_Page = self.HACKSHIT_EntityTabWidget_Page
		self.content.HACKSHIT_EntityTabWidget = self.HACKSHIT_EntityTabWidget
		self.content.HACKSHIT_EntityTab = self
		self.content.build()


	def load(self, parent_page_data):
		import qshot.sql.model as m
		workfile = m.ProjectFile.find_one(m.ProjectFile.id==parent_page_data[0]['id'])
		publish_event = workfile.publish_events[-1]
		files = publish_event.files
		files = [f.__dict__.copy() for f in files]
		for f in files:
			for k, v in f.items():
				if isinstance(v, (m.Base, dict, list)):
					del(f[k])
			f.pop('_sa_instance_state', None)
		self.content.GRID.LOADER.fillGrid(files, emit_selection_changed=True,
		                                  caller='ChildFilesTab.load')


class PublishEventTab(tabs.EntityTab):
	_widget_namex = 'PublishEvent'

	def __init__(self, parent, APPX, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/PublishEvent'
		super(PublishEventTab, self).__init__(parent, APPX, 'PublishEvent', config_page)


class LogTab(tabs.EntityTab):
	_widget_namex = 'EventLog'

	def __init__(self, parent, APPX, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/EventLog'
		super(LogTab, self).__init__(parent, APPX, 'EventLog', config_page)

	def build(self):
		import qshot.qt.qthelpers as qth
		class Menu(QtGui.QMenu):
			def __init__(self, parent, APPX):
				assert parent is not None
				super(Menu, self).__init__(parent)
				self.appx = qshot.core.connect_to_app2(self, APPX, 'LogTab/menu')
				qth.makeAction(self, 'Clear', self.clearLog)

			def clearLog(self):
				self.parent().CONTROLLER.clear()


		class Tab(QtGui.QWidget):
			def __init__(self, parent):
				assert parent is not None
				super(Tab, self).__init__(parent)
				self._lay = QtGui.QHBoxLayout(self)
				self.setLayout(self._lay)

				self.grid = Controller(self,
				                       APPX = parent.appx,
				                       lazy = False,
				                       name = 'asdfasf',
				                       classes = {'GridContextMenuX': Menu},
				                       columnConfig = [{'code': 'id', 'private':True, 'width':30},
				                                       {'code': 'time',      'nicename':'Time'},
				                                       {'code': 'operation', 'nicename':'Operation'},
				                                       {'code': 'filepath',  'nicename':'Path'},
				                                       {'code': 'context',   'nicename':'Context'}],
						          data = None)
				self._lay.addWidget(self.grid.gridView)

				self.frame = QtGui.QWidget(self)
				self.frame.setStyleSheet('background-color:rgb(55,55,55)')
				self.frame.lay =  QtGui.QVBoxLayout(self.frame)
				self.frame.setMinimumWidth(20)
				self.frame.setMaximumWidth(20)
				self._lay.addWidget(self.frame)

				b = qtw.PushButton(self, icon=qicons.actions.clear_small.QIcon,
				                   flat=True, fixedSize=(20,20),
				                   clicked = lambda: self.grid.clear() )
				self.frame.lay.addWidget(b)
				self.frame.lay.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Fixed,
				                                     QtGui.QSizePolicy.Expanding))

				for x in (self, self._lay, self.frame, self.frame.lay):
					x.setContentsMargins(0,0,0,0)
				for x in (self._lay, self.frame.lay):
					x.setSpacing(0)
		self.content = Tab(self)


	def load(self, data):
		if qshot.QGRID1:
			import qshot.qgrid.scratch as scratch
		else:
			import qshot.qgrid2.scratch as scratch
		scratch.injectRow(self.content.grid, data)