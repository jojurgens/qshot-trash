from qshot.qt import QtCore, QtGui, Qt
from qshot.qt.darkscheme import applyScheme


class TakeWindow(QtGui.QMainWindow):
	def __init__(self, parent=None):
		super(TakeWindow, self).__init__(parent)
		self.DICT = self.__dict__
		widget = QtGui.QWidget(self)
		self.setCentralWidget(widget)
		layout = QtGui.QVBoxLayout(widget)
		widget.setLayout(layout)

		#def setpUi(self, event):
		shotLayout = QtGui.QHBoxLayout()
		layout.addLayout(shotLayout)
		label = QtGui.QLabel('Shot')
		label.setMinimumWidth(90)
		self.shot = QtGui.QLineEdit()
		self.shot.setText('q001.0_s001.0')
		shotLayout.addWidget(label)
		shotLayout.addWidget(self.shot)
		layout.addWidget(QtGui.QLabel(''))

		self.rows = {}
		for takeType in ('Anim', 'Anim2', '-', 'CleanPlate', '-', 'Foreground', 'Foreground2',
		                 'Background', 'Background2', '-', 'CheckerBoard','-',
		                 'Other 1', 'Other 2', 'Other 3'):
			if takeType=='-':
				layout.addWidget(QtGui.QLabel(''))
			else:
				self.rows[takeType] = TakeRow(self, takeType)
				layout.addWidget(self.rows[takeType])

		self.rows['Anim'].checkBox.setChecked(True)
		self.rows['CleanPlate'].checkBox.setChecked(True)

		self.button = QtGui.QPushButton('Create Takes')
		layout.addWidget(self.button)

		self.button.clicked.connect(self.createTakes)

	def createTakes(self, *x):
		for tak in ('Anim', 'CleanPlate'):
			import create_take
			args = dict(rootdir = r'N:/solan2/footage/q001.0/takes',
			            project = 'solan',
			            shotnum = '626',
			            layer = tak,
			            takenum = '01',
			            soundFile = 'N:/.SyncArchive/solan2/editorial/sequences/q005.0/audio/q005.0_s004.0_v001.wav',
			            endFrame = 99,
			            clipLength = 4124999)

			create_take.create(**args)

class TakeRow(QtGui.QWidget):
	def __init__(self, parent, takeType):
		super(TakeRow, self).__init__(parent)
		self.setContentsMargins(0,0,0,0)
		self.takeType = takeType

		layout = QtGui.QHBoxLayout(self)
		layout.setMargin(0)
		self.setLayout(layout)

		self.checkBox = QtGui.QCheckBox(self)
		self.checkBox.setText(takeType)
		self.checkBox.setMinimumWidth(90)

		self.comment = QtGui.QLineEdit(self)
		self.takeNum = QtGui.QLineEdit()
		self.takeNum.setText('1')
		self.takeNum.setMaximumWidth(20)

		self.addTake = QtGui.QPushButton('+')
		self.addTake.setMaximumWidth(20)

		layout.addWidget(self.checkBox)
		layout.addWidget(self.comment)
		layout.addWidget(self.takeNum)
		layout.addWidget(self.addTake)



if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = TakeWindow()
	applyScheme(widget)
	widget.show()
	app.exec_()