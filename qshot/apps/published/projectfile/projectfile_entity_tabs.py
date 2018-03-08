import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qtwidgets as qtw
import qshot.icons2 as qicons
from qshot.config import default_projects
import qshot.qt.spyder.icon_manager as ima
from qshot.qgrid2.controller import Controller

import qshot.gui.pages.tabs as tabs


def _addPublishEventTab(self):
	import qshot.apps.published.projectfile.projectfile_entity_tabs as tabs
	self.daddy.addLazyTab(tabs.PublishEventTab,
                          'PublishEvent', 'Publish/Save',
                          qicons.actions.save_grey.getQIcon())

class TABNAMES(tabs.TABNAMES):
	qload_relatedFiles = tabs.TABNAMES.prefix+'relatedFiles'
	qload_eventLog = tabs.TABNAMES.prefix+'eventLog'

class EntityTabWidget(tabs.EntityTabWidget):
	##def __init__(self, *args, **kwargs):
	##	super(EntityTabWidget, self).__init__(*args, **kwargs)

	def tabConfig(self, side='bottom'):
		if not self._tabConfig:
			self._tabConfig = ProjectFile_TabConfig(self)
		if side=='bottom':
			self._tabConfig.addBottomTabs()
		else:
			self._tabConfig.addRightTabs()
		return self._tabConfig


class ProjectFile_TabConfig(tabs.TabConfig):
	##def __init__(self, *args, **kwargs):
	##	super(ProjectFile_TabConfig, self).__init__(*args, **kwargs)

	def addRightTabs(self):
		tabs = self.tabs['bottom']
		tabs.append([TABNAMES.publishEvents, self._addPublishEventTab])
		tabs.append([TABNAMES.notes, self._addNoteTab])
		tabs.append([TABNAMES.movie, self._addInfoTab])

	def addBottomTabs(self):
		tabs = self.tabs['bottom']
		self.addExplorerTab(self.tabs['bottom'])

		tabs.append([TABNAMES.qload_relatedFiles,
		             {'class':    ChildFilesTab,
		              'trf_pageType': TABNAMES.qload_relatedFiles,
		              'code':     TABNAMES.qload_relatedFiles,
		              'title':    'Related Files',
		              'icon':     ima.icon('editcopy')}])

		tabs.append([TABNAMES.qload_eventLog,
		             {'class': LogTab, 'trf_pageType': 'Log',
		              'code': TABNAMES.qload_eventLog,
		              'title': 'Log', 'icon': ima.icon('database')}])


EntityTabWidget._TabConfig_class = ProjectFile_TabConfig


class ChildFilesTab(tabs.PagePanel):
	def __init__(self, *args, **kwargs):
		super(ChildFilesTab, self).__init__(*args, **kwargs)

	def build(self):
		from qshot.entities.filestructure.page.filestructure_page import Page
		config_global = self.HACKSHIT_EntityTabWidget_Page.config_global
		self.content = Page(self, self.app2018,
		                    project = default_projects['NO_PROJECT'],
		                    projectname = default_projects['NO_PROJECT']['code'],
		                    config_global = self.HACKSHIT_EntityTabWidget_Page.config_global,
		                    gridConfig = {'foo': 'bar'})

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


class PublishEventTab(tabs.PagePanel):
	def __init__(self, *args, **kwargs):
		super(PublishEventTab, self).__init__(*args, **kwargs)


class LogTab(tabs.PagePanel):
	def __init__(self, *args, **kwargs):
		super(LogTab, self).__init__(*args, **kwargs)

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
				                       objectName2018 = '%s/%s' % (self.objectName(), TABNAMES.qload_eventLog),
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