from qshot.qt import QtCore, QtGui

class ProgressBarDialog(QtGui.QDialog):
	killThisBitch = QtCore.pyqtSignal()

	def __init__(self, parent=None, app=None, width=200, exit_on_close=None,
	             title='Here we go'):
		super(ProgressBarDialog, self).__init__(parent)

		self.setWindowTitle(title)
		#self.setWindowIcon(qicons.icon(qicons.actions.sync))

		self.width = width
		self.exit_on_close = exit_on_close
		self.cancelled = False

		self.setupUi(self)
		self.pushButton.clicked[bool].connect(self.cancel)

		self.show()
		#self.app.processEvents()

	def setupUi(self, Dialog):

		Dialog.resize(self.width, 0)
		Dialog.setMinimumSize(QtCore.QSize(self.width, 0))
		self.verticalLayout = QtGui.QVBoxLayout(Dialog)

		self.horizontalLayout = QtGui.QHBoxLayout()

		self.progressBar = QtGui.QProgressBar(Dialog)
		self.progressBar.setMinimum(0)
		self.progressBar.setMaximum(0)
		self.progressBar.setValue(-1)

		self.horizontalLayout.addWidget(self.progressBar)
		self.pushButton = QtGui.QPushButton(Dialog)

		self.horizontalLayout.addWidget(self.pushButton)
		self.verticalLayout.addLayout(self.horizontalLayout)
		self.label = QtGui.QLabel(Dialog)
		#self.label.setMinimumSize(QtCore.QSize(self.width-40, 30))

		self.verticalLayout.addWidget(self.label)

		QtCore.QMetaObject.connectSlotsByName(Dialog)

		#Dialog.setWindowTitle(title)
		self.pushButton.setText('Cancel')
		#self.label.setText('Starting')

	def closeEvent(self, x):
		self.cancel()

	def cancel(self, *x):
		self.hide()
		self.cancelled = True
		if self.exit_on_close:
			sys.exit(0)
		self.killThisBitch.emit()

	def setMinimum(self, size):
		self.progressBar.setMinimum(size)

	def setMaximum(self, size):
		self.progressBar.setMaximum(size)

	def setText(self, text):
		#return
		self.label.setText(text)
		#QtGui.QApplication.processEvents()

	def setValue(self, value):
		self.progressBar.setValue(value)

	def increaseValue(self, value):
		self.progressBar.setValue(self.progressBar.value()+1)
		#self.progressBar.update()
		#QtGui.QApplication.processEvents()