import qshot.gui.pages.entity_tabs

#import application
import projectfile.projectfile_page as prfpage




class ProjectFilesTab(qshot.gui.pages.entity_tabs.EntityTab):
	_widget_namex = 'ProjectFilesTab'

	def __init__(self, parent, APPX, config_page, _WIDGETNAMEX2='', **swallow):
		self._WIDGETNAMEX = _WIDGETNAMEX2 or parent._WIDGETNAMEX + '/ProjectFilesTab'
		super(ProjectFilesTab, self).__init__(parent, APPX, 'ProjectFiles',
		                                      parent_page_config = config_page,
		                                      gridConfig = {'initialView': 'cardView'},
		                                      toolbar_module = None)


	def build(self, *args, **kwargs):
		self.content = prfpage.Page(self, self.appx, **self.args)

		self.content.HACKSHIT_EntityTabWidget_Page = self.HACKSHIT_EntityTabWidget_Page
		self.content.HACKSHIT_EntityTabWidget = self.HACKSHIT_EntityTabWidget
		self.content.HACKSHIT_EntityTab = self
		self.content.build(subtabNameHack=True)


	def load(self, entities, *x, **xx):
		context = self.appx.get_context(entities[0])
		self.content.load(entities, context)

	def reloadShit(self):
		self.load(self.content._parentPageAssets_hackBang)