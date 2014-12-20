
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_Form(object):
	def setupUi(self, Form):
		Form.setObjectName(_fromUtf8("Form"))

		Form.resize(240, 97)
		self.horizontalLayout = QtGui.QHBoxLayout(Form)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.volumeSlider = phonon.Phonon.VolumeSlider(Form)
		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.MinimumExpanding, QtGui.QSizePolicy.Preferred)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.volumeSlider.sizePolicy().hasHeightForWidth())
		self.volumeSlider.setSizePolicy(sizePolicy)
		self.volumeSlider.setMinimumSize(QtCore.QSize(0, 0))
		self.volumeSlider.setMaximumSize(QtCore.QSize(80, 16777215))
		self.volumeSlider.setObjectName(_fromUtf8("volumeSlider"))

		self.horizontalLayout.addWidget(self.volumeSlider)
		self.previousButton = QtGui.QPushButton(Form)
		self.previousButton.setMaximumSize(QtCore.QSize(30, 30))
		self.previousButton.setText(_fromUtf8(""))
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("previous.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.previousButton.setIcon(icon)
		self.previousButton.setIconSize(QtCore.QSize(30, 30))
		self.previousButton.setFlat(True)
		self.previousButton.setObjectName(_fromUtf8("previousButton"))

		self.horizontalLayout.addWidget(self.previousButton)
		self.playButton = QtGui.QPushButton(Form)
		self.playButton.setMaximumSize(QtCore.QSize(40, 40))
		self.playButton.setStyleSheet(_fromUtf8("background-color:transparent"))
		self.playButton.setText(_fromUtf8(""))
		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8("play_gray.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.playButton.setIcon(icon1)
		self.playButton.setIconSize(QtCore.QSize(40, 40))
		self.playButton.setCheckable(False)
		self.playButton.setFlat(True)
		self.playButton.setObjectName(_fromUtf8("playButton"))

		self.horizontalLayout.addWidget(self.playButton)
		self.nextButton = QtGui.QPushButton(Form)
		self.nextButton.setMaximumSize(QtCore.QSize(30, 30))
		self.nextButton.setText(_fromUtf8(""))
		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(_fromUtf8("next.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.nextButton.setIcon(icon2)
		self.nextButton.setIconSize(QtCore.QSize(30, 30))
		self.nextButton.setFlat(True)
		self.nextButton.setObjectName(_fromUtf8("nextButton"))

		self.horizontalLayout.addWidget(self.nextButton)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(QtGui.QApplication.translate("Form", "Form", None, QtGui.QApplication.UnicodeUTF8))

from PyQt4 import phonon

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

