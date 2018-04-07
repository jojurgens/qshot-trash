import projectfile.projectfile_page as prfpage
from qshot.gui.pages import tabs
from qshot.gui import getTabModule
tabmodule = getTabModule()



class ProjectFilesTab(tabs.PagePanel):

	def build(self, *args, **kwargs):
		self.content = prfpage.Page(self, self.appx, **self.args)

		self.content.HACKSHIT_EntityTabWidget_Page = self.HACKSHIT_EntityTabWidget_Page
		self.content.HACKSHIT_EntityTabWidget = self.HACKSHIT_EntityTabWidget
		self.content.HACKSHIT_EntityTab = self
		self.content.buildPage(subtabNameHack=True)


	def load(self, entities, *x, **xx):
		context = self.appx.get_context(entities[0])
		self.content.load(entities, context)

	def reloadShit(self):
		self.load(self.content._parentPageAssets_hackBang)