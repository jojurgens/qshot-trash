from qshot.qt import QtGui, QtCore
from qshot.qt import icons as qicons
from qshot.lib.qpath import Path

def show_updates(parent=None, shitbanana=False):
	from qshot.qgrid._dependencies.window2 import Dialog
	from qshot.lib.qpath import Path
	import qscripts_config as qsconfig
	reload(qsconfig)
	changelog = Path(qsconfig.scriptdir_current, 'packages/qshot/changelog.txt')
	text = changelog.read()

	win = Dialog(parent, title='Updates', text=text, buttons=False,
	             width=630, height=600, font='courier',
	             horizontalLayout=False)

	if shitbanana:
		win.layout.insertWidget(0,
		        QtGui.QLabel('qShot has been updated to %s' % shitbanana))
	win.show()

def show_pelle_status(parent):
	import os
	os.startfile(r'S:\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_1_6_2\qshot\gui\shot_status.pyw')
	#Path(Path(__file__).parent, 'shot_status.pyw').startfile()

class CoolShit(QtGui.QFrame):
	def __init__(self, parent):
		super(CoolShit, self).__init__(parent)

		self.setMaximumHeight(20)
		self.setStyleSheet("background-color: rgb(255, 255, 0); color: rgb(0, 0, 0);")
		self.setFrameShape(QtGui.QFrame.NoFrame)
		#self.setFrameShadow(QtGui.QFrame.NoFrame)

		self.horizontalLayout = QtGui.QHBoxLayout(self)
		self.horizontalLayout.setMargin(0)

		self.label = QtGui.QLabel(self)
		font = QtGui.QFont()
		font.setPointSize(10)
		font.setWeight(75)
		font.setBold(True)
		self.label.setFont(font)

		self.horizontalLayout.addWidget(self.label)
		spacerItem = QtGui.QSpacerItem(50, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)
		self.whatsNewButton = QtGui.QPushButton(self)
		font = QtGui.QFont()
		font.setPointSize(10)
		font.setWeight(75)
		font.setBold(True)
		self.whatsNewButton.setFont(font)
		self.whatsNewButton.setStyleSheet("color: rgb(255, 0, 0);")
		self.whatsNewButton.setFlat(True)

		self.horizontalLayout.addWidget(self.whatsNewButton)

		self.closeButton = QtGui.QPushButton(self)
		self.closeButton.setMaximumSize(QtCore.QSize(16, 16777215))
		self.closeButton.setText('')
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(r"C:\Users\joju\Documents\_SYNC\qscripts_jj2\qscripts\packages\gui\resources\icons\gray-close-10.png"))
		self.closeButton.setIcon(icon)
		self.closeButton.setFlat(True)
		self.horizontalLayout.addWidget(self.closeButton)

		import qshot
		self.label.setText("qShot has been updated to " + qshot.__version_string__)
		self.whatsNewButton.setText("What\'s New")

		self.closeButton.clicked.connect(lambda x: self.hide())
		self.whatsNewButton.clicked.connect(lambda x: show_updates())



def setup_restart_button(pyfile):
	button = QtGui.QPushButton()
	button.setIcon(qicons.actions.undo_grey_16.getQIcon())
	button.setFlat(True)
	button.resize(30, 16)
	button.setToolTip('button')
	button.setStatusTip('button')
	def command(*x):
		import os, sys, time
		os.startfile(pyfile)
		sys.exit()
	button.clicked.connect(command)
	return button

def setup_fullscreen_button(self):
	button = QtGui.QPushButton()
	button.setIcon(qicons.actions.fullscreen.getQIcon())
	button.setFlat(True)
	button.resize(16, 16)
	button.setToolTip('Show in FullScreen')
	button.setStatusTip('Show in FullScreen')
	self.FULLSCREEN = False
	def command(*x):
		if not self.FULLSCREEN:
			self.showFullScreen()
			button.setToolTip('Show in FullScreen')
			button.setStatusTip('Show in FullScreen')
			button.setIcon(qicons.actions.fullscreen_exit.getQIcon())
			self.FULLSCREEN = True
		else:
			self.showNormal()
			button.setToolTip('Return from FullScreen')
			button.setStatusTip('Return from FullScreen')
			button.setIcon(qicons.actions.fullscreen.getQIcon())
			self.FULLSCREEN = False
	button.clicked.connect(command)
	return button
