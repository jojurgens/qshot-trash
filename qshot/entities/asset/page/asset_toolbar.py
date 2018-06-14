import qshot.gui.toolbar3 as tb3
import qshot.gui.actions as actions
import qshot.icons2 as qicons


class ToolBar(tb3.ToolBar):
	page_type = 'Asset'

	def add_items(self):
		super(ToolBar, self).add_items()
		projectname = self.config_page['project']['code']
		if projectname in ('knutsen','odd','elias','kutoppen','sabeltann'):
			def callback():
				actions.showScheduleWindow(self.mainWindow(),
				                           entity_type='Shot',
				                           projectname=projectname,
				                           forceTab = True)
			self.status_gui_button = \
			    actions.makeCommandButton(self.mainLayout, 'Task Status', callback,
			                              qicons.view.bar_chart_grey.QIcon, flat=False)