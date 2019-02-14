import qshot.gui.toolbar3 as tb3

class ToolBar(tb3.ToolBar):
	page_type = 'Asset'

	def _addToolBarItems(self):
		self._addTaskStatusButton()