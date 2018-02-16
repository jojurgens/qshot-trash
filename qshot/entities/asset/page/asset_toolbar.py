import qshot.gui.toolbar3 as tb3
import qshot.gui.actions as actions
import qshot.icons2 as qicons


class ToolBar(tb3.ToolBar):
	page_type = 'Asset'

	def add_items(self):
		super(ToolBar, self).add_items()
		self._addTaskStatusButton()