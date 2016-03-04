
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
_translate = tr
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_Dialog(object):
	def setupUi(self, Dialog):
		Dialog.setObjectName(_fromUtf8("Dialog"))

		Dialog.resize(188, 259)
		self.verticalLayout_2 = QtGui.QVBoxLayout(Dialog)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.label = QtGui.QLabel(Dialog)
		self.label.setStyleSheet(_fromUtf8("color:grey"))
		self.label.setObjectName(_fromUtf8("label"))

		self.verticalLayout_2.addWidget(self.label)
		self.groupBox = QtGui.QGroupBox(Dialog)
		self.groupBox.setTitle(_fromUtf8(""))
		self.groupBox.setObjectName(_fromUtf8("groupBox"))

		self.verticalLayout = QtGui.QVBoxLayout(self.groupBox)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.screenGrabButton = ScreenGrabButton(self.groupBox)
		self.screenGrabButton.setMinimumSize(QtCore.QSize(150, 150))
		self.screenGrabButton.setMaximumSize(QtCore.QSize(150, 150))
		self.screenGrabButton.setText(_fromUtf8(""))
		self.screenGrabButton.setObjectName(_fromUtf8("screenGrabButton"))

		self.verticalLayout.addWidget(self.screenGrabButton)
		self.verticalLayout_2.addWidget(self.groupBox)
		self.checkBox = QtGui.QCheckBox(Dialog)
		self.checkBox.setEnabled(False)
		self.checkBox.setObjectName(_fromUtf8("checkBox"))

		self.verticalLayout_2.addWidget(self.checkBox)
		self.buttonBox = QtGui.QDialogButtonBox(Dialog)
		self.buttonBox.setOrientation(QtCore.Qt.Horizontal)
		self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel|QtGui.QDialogButtonBox.Ok)
		self.buttonBox.setObjectName(_fromUtf8("buttonBox"))

		self.verticalLayout_2.addWidget(self.buttonBox)

		self.retranslateUi(Dialog)
		QtCore.QObject.connect(self.buttonBox, QtCore.SIGNAL(_fromUtf8("accepted()")), Dialog.accept)
		QtCore.QObject.connect(self.buttonBox, QtCore.SIGNAL(_fromUtf8("rejected()")), Dialog.reject)
		QtCore.QMetaObject.connectSlotsByName(Dialog)

	def retranslateUi(self, Dialog):
		Dialog.setWindowTitle(_translate("Dialog", "Grabber", None))
		self.label.setText(_translate("Dialog", "Click image for new screengrab", None))
		self.checkBox.setText(_translate("Dialog", "Auto Crop", None))

from qshot.qt.tank.screen_grab import ScreenGrabButton

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Dialog = QtGui.QDialog()
	ui = Ui_Dialog()
	ui.setupUi(Dialog)
	Dialog.show()
	sys.exit(app.exec_())

