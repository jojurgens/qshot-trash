from qshot.qt import QtGui, QtCore
from qshot import loggers2 as loggers
from qshot.gui import toolbar3
from qshot.entities.work.page.work_create import MegaNiceToolbar

class ToolBar(toolbar3.ToolBar):
	page_type = 'Work'
	signal_FILEMAKER_SHITHACK = QtCore.Signal()

	_log = loggers.getLogger(__name__+'.ToolBar')

	def addItemsFirst(self):
		self.checkBox_FILEMAKER_SHITHACK = QtGui.QCheckBox('Show Live Database')
		self.checkBox_FILEMAKER_SHITHACK.setChecked(False)
		self.checkBox_FILEMAKER_SHITHACK.clicked.connect(self.signal_FILEMAKER_SHITHACK)
		self.mainLayout.addWidget(self.checkBox_FILEMAKER_SHITHACK)

		self.megaWidget = MegaNiceToolbar(self)
		##self.megaWidget.addButton.hide()
		self.mainLayout.addWidget(self.megaWidget)
		self.megaWidget.createEntrySignal.connect(
			lambda x: self.signal_command.emit('created_taskwork', x))

