from qshot import loggers2 as loggers
from qshot.gui import toolbar3
from qshot.entities.taskwork.page.taskwork_create import MegaNiceToolbar

class ToolBar(toolbar3.ToolBar):
	page_type = 'TaskWork'
	_log = loggers.getLogger(__name__+'.ToolBar')

	def addItemsFirst(self):
		if 'EntityWindowApp' in str(self.app18):
			self.megaWidget = MegaNiceToolbar(self)
			##self.megaWidget.addButton.hide()
			self.mainLayout.addWidget(self.megaWidget)
			self.megaWidget.createEntrySignal.connect(
				lambda x: self.signal_command.emit('created_taskwork', x))

