from qshot.gui.pages.entity_tabs import *
import qshot.entities.projectfile2.page.projectfile2_page as projectfile2_page
from qshot._config._default_projects import DEFAULT_PROJECTS

class ProjectFile_TabConfig(TabConfig):
	def _addExploreTab(self):
		self.daddy.addLazyTab(ExploreTab,
		                      TABNAMES['explore'],
		                      'File Browser',
				              qicons.filetypes.folders.folder_grey.getQIcon())

	def _tabConfig(self):
		self.TABS.append([TABNAMES['explore'], self._addChildFilesTab])

	def _addChildFilesTab(self):
		self.daddy.addLazyTab(ChildFilesTab, 'childFiles', 'Related Files',
				              qicons2.apps.dragon_scenefolder_16.getQIcon())


EntityTabWidget._TabConfig_class = ProjectFile_TabConfig


class ChildFilesTab(EntityTab):
	_widget_namex = 'ProjectFile2'

	def __init__(self, parent, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/ProjectFile2'
		super(ChildFilesTab, self).__init__(parent, 'ProjectFile2', config_page)

	def build(self):
		config_global = self.HACKSHIT_EntityTabWidget_Page.config_global
		self.content = projectfile2_page.Page(self,
		                                      app_id = ('qshot', '3.0-PublishedWindow'),
		                                      project = DEFAULT_PROJECTS['no_project'],
		                                      projectname = DEFAULT_PROJECTS['no_project']['code'],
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