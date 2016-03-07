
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

		Dialog.resize(280, 271)
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("../../../qshot/icons/icons/film/camera_red_circle_16.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		Dialog.setWindowIcon(icon)
		self.verticalLayout = QtGui.QVBoxLayout(Dialog)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.label = QtGui.QLabel(Dialog)
		self.label.setStyleSheet(_fromUtf8("color:darkgrey"))
		self.label.setObjectName(_fromUtf8("label"))

		self.verticalLayout.addWidget(self.label)
		self.label_3 = QtGui.QLabel(Dialog)
		self.label_3.setStyleSheet(_fromUtf8("color:darkgrey"))
		self.label_3.setObjectName(_fromUtf8("label_3"))

		self.verticalLayout.addWidget(self.label_3)
		self.screenGrabButton = ScreenGrabButton(Dialog)
		self.screenGrabButton.setMinimumSize(QtCore.QSize(262, 148))
		self.screenGrabButton.setMaximumSize(QtCore.QSize(260, 146))
		self.screenGrabButton.setText(_fromUtf8(""))
		self.screenGrabButton.setObjectName(_fromUtf8("screenGrabButton"))

		self.verticalLayout.addWidget(self.screenGrabButton)
		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.label_2 = QtGui.QLabel(Dialog)
		self.label_2.setEnabled(False)
		self.label_2.setObjectName(_fromUtf8("label_2"))

		self.horizontalLayout.addWidget(self.label_2)
		self.radioButton = QtGui.QRadioButton(Dialog)
		self.radioButton.setEnabled(False)
		self.radioButton.setObjectName(_fromUtf8("radioButton"))

		self.horizontalLayout.addWidget(self.radioButton)
		self.radioButton_2 = QtGui.QRadioButton(Dialog)
		self.radioButton_2.setEnabled(False)
		self.radioButton_2.setObjectName(_fromUtf8("radioButton_2"))

		self.horizontalLayout.addWidget(self.radioButton_2)
		self.radioButton_3 = QtGui.QRadioButton(Dialog)
		self.radioButton_3.setEnabled(False)
		self.radioButton_3.setChecked(True)
		self.radioButton_3.setObjectName(_fromUtf8("radioButton_3"))

		self.horizontalLayout.addWidget(self.radioButton_3)
		self.verticalLayout.addLayout(self.horizontalLayout)
		self.buttonBox = QtGui.QDialogButtonBox(Dialog)
		self.buttonBox.setOrientation(QtCore.Qt.Horizontal)
		self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel|QtGui.QDialogButtonBox.Ok)
		self.buttonBox.setObjectName(_fromUtf8("buttonBox"))

		self.verticalLayout.addWidget(self.buttonBox)

		self.retranslateUi(Dialog)
		self.buttonBox.accepted.connect(Dialog.accept)
		self.buttonBox.rejected.connect(Dialog.reject)
		QtCore.QMetaObject.connectSlotsByName(Dialog)

	def retranslateUi(self, Dialog):
		Dialog.setWindowTitle(_translate("Dialog", "Grabber", None))
		self.label.setText(_translate("Dialog", "Press Control+Enter or click image for new screengrab", None))
		self.label_3.setText(_translate("Dialog", "To constrain the aspect ratio, hold down the\n"
"Control key BEFORE starting to drag", None))
		self.label_2.setText(_translate("Dialog", "Aspect Ratio:", None))
		self.radioButton.setText(_translate("Dialog", "Free", None))
		self.radioButton_2.setText(_translate("Dialog", "1:1", None))
		self.radioButton_3.setText(_translate("Dialog", "16:9", None))

from qshot.qt.tank.screen_grab import ScreenGrabButton

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Dialog = QtGui.QDialog()
	ui = Ui_Dialog()
	ui.setupUi(Dialog)
	Dialog.show()
	sys.exit(app.exec_())

