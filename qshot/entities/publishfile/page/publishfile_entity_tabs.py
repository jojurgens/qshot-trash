from qshot.gui.pages.entity_tabs import *
import qshot.gui.pages.entity_tabs as tabs
import qshot.icons2 as qicons
import qshot.entities.projectfile2.page.projectfile2_page as projectfile2_page
import qshot.entities.filestructure.page.filestructure_page as filestructure_page
from qshot.config import default_projects

class ProjectFile_TabConfig(TabConfig):

	def _tabConfig(self):
		self.TABS.append([TABNAMES['explore'], self._addExploreTab])
		self.TABS.append(['cocksucker', self._addChildFilesTab])
		self.TABS.append(['eventlog', self._addLogTab])
##		self.TABS.append(['publishEvents', self._addPublishEventTab])

	def _addExploreTab(self):
		self.daddy.addLazyTab(ExploreTab,
		                      TABNAMES['explore'],
		                      'File Browser',
				              qicons.filetypes.folders.folder_grey.getQIcon())

	def _addChildFilesTab(self):
		self.daddy.addLazyTab(ChildFilesTab, 'childFiles', 'Related Files',
				              qicons.apps.dragon_scenefolder_16.getQIcon())

	def _addLogTab(self):
		image = qicons.shotgun.EventLogEntry.QPixmap.toImage()
		image.invertPixels(QtGui.QImage.InvertRgb)
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(image))
		self.daddy.addLazyTab(LogTab, 'log', 'Event Log', icon)

##	def _addPublishEventTab(self):
##		self.daddy.addLazyTab(PublishEventTab, 'publishEvents', 'Snapshots/Publishes',
##				              qicons.actions.save_grey.getQIcon())


EntityTabWidget._TabConfig_class = ProjectFile_TabConfig


class ChildFilesTab(EntityTab):
	_widget_namex = 'ProjectFile2'

	def __init__(self, parent, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/ProjectFile2'
		super(ChildFilesTab, self).__init__(parent, 'ProjectFile2', config_page)

	def build(self):
		config_global = self.HACKSHIT_EntityTabWidget_Page.config_global
		self.content = filestructure_page.Page(self,
		                                       app_id = ('qshot', '3.0-PublishedWindow'),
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
		self.content.GRID._afterLoad(files, emit_selection_changed=True,
		                             caller='ChildFilesTab.load')


class PublishEventTab(EntityTab):
	_widget_namex = 'PublishEvent'

	def __init__(self, parent, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/PublishEvent'
		super(PublishEventTab, self).__init__(parent, 'PublishEvent', config_page)


class LogTab(EntityTab):
	_widget_namex = 'EventLog'

	def __init__(self, parent, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/EventLog'
		super(LogTab, self).__init__(parent, 'EventLog', config_page)

	def build(self):
		from qshot.qgrid.controller import Controller
		grid = Controller(self,
			              lazy = False,
			              name = 'asdfasf',
			              #grouping_NEW_CONFIG = 'a',
			              app_id_REFACTOR_2015 = ['asdsdda2sd', 'dsaas'],
			              columnConfig = [{'code': 'id', 'private':True, 'width':30},
			                              {'code': 'time',      'nicename':'Time'},
			                              {'code': 'operation', 'nicename':'Operation'},
			                              {'code': 'filepath',  'nicename':'Path'},
			                              {'code': 'context',   'nicename':'Context'}],
			              data = None)
		self.grid = grid
		self.content = grid.gridView


	def load(self, data):
		import qshot.qgrid.scratch as scratch
		scratch.injectRow(self.grid, data)