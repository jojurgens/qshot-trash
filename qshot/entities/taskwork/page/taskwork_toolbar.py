from qshot.qt import QtCore
from qshot import loggers2 as loggers
from qshot.qt import qtwidgets2 as qtw
from qshot.gui import toolbar3
import qshot.icons2 as qicons
from qshot.entities.taskworkpivot.page.taskworkpivot_toolbar import BLUE_BUTTON


class ToolBar(toolbar3.ToolBar):
	page_type = 'TaskWork'
	_log = loggers.getLogger(__name__+'.ToolBar')
	approveButtonCLicked = QtCore.Signal()

	def addItemsFirst(self):
		self.approveButton = qtw.PushButton(
			self, 'Approve',
			icon = qicons.icons.very_happy.QIcon,
			styleSheet = BLUE_BUTTON,
			clicked = self.approveButtonCLicked.emit,
			parentLayout = self.mainLayout
		)
		self.summaryLabel = qtw.Label(
			self, ' <br> ',
			styleSheet = 'color:rgb(200,200,200);font-size:13px',
			parentLayout = self.mainLayout
		)



