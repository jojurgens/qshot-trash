import qshot.gui.toolbar3 as tb3
import qshot.gui.actions as actions


class ToolBar(tb3.ToolBar):
	page_type = 'Asset'
	"""
	def add_items(self):
		super(ToolBar, self).add_items()
		projectname = self.config_page['project']['code']
		if projectname in ('knutsen','odd'):
			self.status_gui_button = actions._showTaskStatusAction(
			    self, 'button', 'Asset', projectname, mainWindow=self.topLevelWidget())
			self.addWidget(self.status_gui_button)
	"""