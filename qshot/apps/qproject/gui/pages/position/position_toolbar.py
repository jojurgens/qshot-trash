import qshot
from qshot.qt import QtCore, QtGui, QtCore
from qshot.gui import toolbar3

LOG = qshot.loggers.getLogger(__name__)

class ToolBar(toolbar3.ToolBar):
	def _addToolBarItems(self):
		self.mainLayout.addWidget(
			QtGui.QLabel(
				"This is for testing only at this point."
			)
		)