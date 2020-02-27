from __future__ import division, print_function as _print_function

import projectfile.projectfile_page as prfpage
from qshot.gui.pages import tabs
LOG = logging.getLogger('qload.gui.ProjectFilesTab')


class ProjectFilesTab(tabs.PagePanel):

	def build(self, *args, **kwargs):
		LOG.debug('')
		self.content = prfpage.Page(self, self.appx, **self.args)

		self.content.HACKSHIT_EntityTabWidget_Page = self.HACKSHIT_EntityTabWidget_Page
		self.content.HACKSHIT_EntityTabWidget = self.HACKSHIT_EntityTabWidget
		self.content.HACKSHIT_EntityTab = self
		self.content.buildPage(subtabNameHack=True)


	def load(self, entities, *x, **xx):
		LOG.debug('')
		context = self.appx.get_context(entities[0])
		self.content.load(entities, context)

	def reloadShit(self):
		LOG.debug('')
		self.load(self.content._parentPageAssets_hackBang)