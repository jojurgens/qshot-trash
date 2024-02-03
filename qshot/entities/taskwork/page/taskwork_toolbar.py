from qshot.qt import QtCore
from qshot import loggers2 as loggers
from qshot.qt import qtwidgets2 as qtw
from qshot.gui import toolbar3
from qshot.qt.style.stylesheet import dark_button as butt
import qshot.icons2 as qicons

BOFFA = """
QPushButton {
	padding: 10px;
	padding-left: 25px;
	padding-right: 25px;
	margin-left: 10px;
	font-weight: bold;
	background: #4479BA;
	color: #FFF;
	border: solid 1px #20538D;
	border-radius: 4px;
}
QPushButton::hover {
	background: orange;
	color: black;
}
QPushButton::checked {
	background: #4479BA;
	color: white;
}"""

class ToolBar(toolbar3.ToolBar):
	page_type = 'TaskWork'
	_log = loggers.getLogger(__name__+'.ToolBar')
	approveButtonCLicked = QtCore.Signal()

	def addItemsFirst(self):
		self.summaryLabel = qtw.Label(
			self, ' <br> ',
			styleSheet = 'color:rgb(200,200,200);font-size:13px',
			parentLayout = self.mainLayout
		)
		self.approveButton = qtw.PushButton(
			self, 'Approve',
			icon = qicons.icons.very_happy.QIcon,
			styleSheet = BOFFA,
			clicked = self.approveButtonCLicked.emit,
			parentLayout = self.mainLayout
		)



