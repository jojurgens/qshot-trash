
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text

_translate = tr

utf8 = unicode

utf = unicode

_fromUtf8 = unicode

class Ui_Form(object):
	def setupUi(self, Form):
		Form.setObjectName(_fromUtf8("Form"))
		Form.resize(724, 458)
		Form.setStyleSheet(_fromUtf8("background:black"))

		self.verticalLayout = QtGui.QVBoxLayout(Form)
		self.verticalLayout.setSpacing(0)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.videoFrame = QtGui.QFrame(Form)
		self.videoFrame.setFrameShape(QtGui.QFrame.NoFrame)
		self.videoFrame.setFrameShadow(QtGui.QFrame.Raised)
		self.videoFrame.setObjectName(_fromUtf8("videoFrame"))
		self.verticalLayout.addWidget(self.videoFrame)

		self.filmStripWidget = FilmStripWidget(Form)
		self.filmStripWidget.setObjectName(_fromUtf8("FilmStripWidget"))
		self.verticalLayout.addWidget(self.filmStripWidget)

		self.controlsBar = QtGui.QWidget(Form)
		self.controlsBar.setMaximumSize(QtCore.QSize(16777215, 30))
		self.controlsBar.setObjectName(_fromUtf8("controlsBar"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout(self.controlsBar)
		self.horizontalLayout_2.setMargin(0)
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.playButton = QtGui.QPushButton(self.controlsBar)
		self.playButton.setMinimumSize(QtCore.QSize(30, 30))
		self.playButton.setText(_fromUtf8(""))

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot-dev/qshot/qt/mediaviewer/vlc/sg/play.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.playButton.setIcon(icon)
		self.playButton.setIconSize(QtCore.QSize(25, 25))
		self.playButton.setFlat(True)
		self.playButton.setObjectName(_fromUtf8("playButton"))
		self.horizontalLayout_2.addWidget(self.playButton)

		self.timeSlider = QtGui.QSlider(self.controlsBar)
		self.timeSlider.setStyleSheet(_fromUtf8("QSlider::groove:horizontal {\n"
"    height: 8px; /* the groove expands to the size of the slider by default. by giving it a height, it has a fixed size */\n"
"    background: rgb(40,40,40);\n"
"    margin: 2px 0;\n"
"}\n"
"\n"
"QSlider::handle:horizontal {\n"
"    background: white;\n"
"    width: 13px;\n"
"    margin: -1px 0; /* handle is placed by default on the contents rect of the groove. Expand outside the groove */\n"
"}\n"
"QSlider::groove:vertical {\n"
"    background: red;\n"
"    position: absolute; /* absolutely position 4px from the left and right of the widget. setting margins on the widget should work too... */\n"
"    left: 4px; right: 4px;\n"
"}\n"
"\n"
"QSlider::handle:vertical {\n"
"    height: 10px;\n"
"    background: green;\n"
"    margin: 0 -4px; /* expand outside the groove */\n"
"}\n"
"\n"
"QSlider::add-page:vertical {\n"
"    background: white;\n"
"}\n"
"\n"
"QSlider::sub-page:vertical {\n"
"    background: pink;\n"
"}"))
		self.timeSlider.setMaximum(1000)
		self.timeSlider.setOrientation(QtCore.Qt.Horizontal)
		self.timeSlider.setInvertedAppearance(False)
		self.timeSlider.setInvertedControls(False)
		self.timeSlider.setObjectName(_fromUtf8("timeSlider"))
		self.horizontalLayout_2.addWidget(self.timeSlider)

		self.audioButton = QtGui.QPushButton(self.controlsBar)
		self.audioButton.setMinimumSize(QtCore.QSize(30, 30))
		self.audioButton.setText(_fromUtf8(""))

		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot-dev/qshot/qt/mediaviewer/vlc/sg/chrome_2017-10-20_20-57-35.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.audioButton.setIcon(icon1)
		self.audioButton.setIconSize(QtCore.QSize(25, 25))
		self.audioButton.setFlat(True)
		self.audioButton.setObjectName(_fromUtf8("audioButton"))
		self.horizontalLayout_2.addWidget(self.audioButton)

		self.volumeSlider = QtGui.QSlider(self.controlsBar)
		self.volumeSlider.setMaximumSize(QtCore.QSize(50, 16777215))
		self.volumeSlider.setStyleSheet(_fromUtf8("QSlider::groove:horizontal {\n"
"    border: 1px solid rgb(35,35,35);\n"
"    height: 6px; /* the groove expands to the size of the slider by default. by giving it a height, it has a fixed size */\n"
"    background: rgb(50,50,50);\n"
"    margin: 2px 0;\n"
"}\n"
"\n"
"QSlider::handle:horizontal {\n"
"    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #b4b4b4, stop:1 #8f8f8f);\n"
"    border: 1px solid #5c5c5c;\n"
"    width: 5px;\n"
"    margin: -4px 0; /* handle is placed by default on the contents rect of the groove. Expand outside the groove */\n"
"    border-radius: 1px;\n"
"}\n"
"\n"
"QSlider::groove:vertical {\n"
"    background: red;\n"
"}\n"
"\n"
"QSlider::handle:vertical {\n"
"    height: 10px;\n"
"    background: green;\n"
"    margin: 0 -4px; /* expand outside the groove */\n"
"}\n"
"\n"
"QSlider::add-page:vertical {\n"
"    background: white;\n"
"}\n"
"\n"
"QSlider::sub-page:vertical {\n"
"    background: pink;\n"
"}"))
		self.volumeSlider.setMaximum(100)
		self.volumeSlider.setOrientation(QtCore.Qt.Horizontal)
		self.volumeSlider.setObjectName(_fromUtf8("volumeSlider"))
		self.horizontalLayout_2.addWidget(self.volumeSlider)

		self.fullScreenButton = QtGui.QPushButton(self.controlsBar)
		self.fullScreenButton.setMinimumSize(QtCore.QSize(21, 30))
		self.fullScreenButton.setMaximumSize(QtCore.QSize(31, 16777215))
		self.fullScreenButton.setText(_fromUtf8(""))

		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot-dev/qshot/qt/mediaviewer/vlc/sg/fullscreenOff.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.fullScreenButton.setIcon(icon2)
		self.fullScreenButton.setIconSize(QtCore.QSize(25, 25))
		self.fullScreenButton.setFlat(True)
		self.fullScreenButton.setObjectName(_fromUtf8("fullScreenButton"))
		self.horizontalLayout_2.addWidget(self.fullScreenButton)

		self.tolsButton = QtGui.QPushButton(self.controlsBar)
		self.tolsButton.setMinimumSize(QtCore.QSize(30, 30))
		self.tolsButton.setMaximumSize(QtCore.QSize(25, 16777215))
		self.tolsButton.setText(_fromUtf8(""))

		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot-dev/qshot/qt/mediaviewer/vlc/sg/tools.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.tolsButton.setIcon(icon3)
		self.tolsButton.setIconSize(QtCore.QSize(25, 25))
		self.tolsButton.setFlat(True)
		self.tolsButton.setObjectName(_fromUtf8("tolsButton"))
		self.horizontalLayout_2.addWidget(self.tolsButton)
		self.verticalLayout.addWidget(self.controlsBar)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))

from qshot.qt.mediaviewer.vlc.gui import FilmStripWidget

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

