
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
		Dialog.resize(619, 327)

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("../../../qshot/icons/icons/film/camera_red_circle_16.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		Dialog.setWindowIcon(icon)

		self.verticalLayout_4 = QtGui.QVBoxLayout(Dialog)
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.label = QtGui.QLabel(Dialog)
		self.label.setStyleSheet(_fromUtf8("color:darkgrey"))
		self.label.setObjectName(_fromUtf8("label"))
		self.verticalLayout.addWidget(self.label)

		self.aspect_help = QtGui.QLabel(Dialog)
		self.aspect_help.setStyleSheet(_fromUtf8("color:darkgrey"))
		self.aspect_help.setObjectName(_fromUtf8("aspect_help"))
		self.verticalLayout.addWidget(self.aspect_help)

		self.screenGrabButton = ScreenGrabButton(Dialog)
		self.screenGrabButton.setMinimumSize(QtCore.QSize(262, 148))
		self.screenGrabButton.setMaximumSize(QtCore.QSize(260, 146))
		self.screenGrabButton.setText(_fromUtf8(""))
		self.screenGrabButton.setObjectName(_fromUtf8("screenGrabButton"))
		self.verticalLayout.addWidget(self.screenGrabButton)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.aspect_label = QtGui.QLabel(Dialog)
		self.aspect_label.setEnabled(True)
		self.aspect_label.setObjectName(_fromUtf8("aspect_label"))
		self.horizontalLayout.addWidget(self.aspect_label)

		self.aspect_free = QtGui.QRadioButton(Dialog)
		self.aspect_free.setEnabled(True)
		self.aspect_free.setObjectName(_fromUtf8("aspect_free"))
		self.horizontalLayout.addWidget(self.aspect_free)

		self.aspect_1_1 = QtGui.QRadioButton(Dialog)
		self.aspect_1_1.setEnabled(True)
		self.aspect_1_1.setObjectName(_fromUtf8("aspect_1_1"))
		self.horizontalLayout.addWidget(self.aspect_1_1)

		self.aspect_16_9 = QtGui.QRadioButton(Dialog)
		self.aspect_16_9.setEnabled(True)
		self.aspect_16_9.setChecked(True)
		self.aspect_16_9.setObjectName(_fromUtf8("aspect_16_9"))
		self.horizontalLayout.addWidget(self.aspect_16_9)
		self.verticalLayout.addLayout(self.horizontalLayout)

		self.checkBox_saveFile = QtGui.QCheckBox(Dialog)
		self.checkBox_saveFile.setChecked(True)
		self.checkBox_saveFile.setObjectName(_fromUtf8("checkBox_saveFile"))
		self.verticalLayout.addWidget(self.checkBox_saveFile)
		self.horizontalLayout_2.addLayout(self.verticalLayout)

		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.commit_label = QtGui.QLabel(Dialog)
		self.commit_label.setObjectName(_fromUtf8("commit_label"))
		self.verticalLayout_2.addWidget(self.commit_label)

		self.commit_message = QTextEdit_w_KeyEvents(Dialog)

		font = QtGui.QFont()
		font.setPointSize(9)
		self.commit_message.setFont(font)
		self.commit_message.setTabChangesFocus(True)
		self.commit_message.setObjectName(_fromUtf8("commit_message"))
		self.verticalLayout_2.addWidget(self.commit_message)
		self.horizontalLayout_2.addLayout(self.verticalLayout_2)
		self.verticalLayout_4.addLayout(self.horizontalLayout_2)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.progressBar = QtGui.QProgressBar(Dialog)
		self.progressBar.setMaximumSize(QtCore.QSize(80, 17))
		self.progressBar.setProperty("value", 24)
		self.progressBar.setTextVisible(False)
		self.progressBar.setInvertedAppearance(False)
		self.progressBar.setObjectName(_fromUtf8("progressBar"))
		self.horizontalLayout_3.addWidget(self.progressBar)

		self.bottomLabel = QtGui.QLabel(Dialog)
		self.bottomLabel.setStyleSheet(_fromUtf8("color:darkgrey"))
		self.bottomLabel.setObjectName(_fromUtf8("bottomLabel"))
		self.horizontalLayout_3.addWidget(self.bottomLabel)

		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_3.addItem(spacerItem)

		self.buttonBox = QtGui.QDialogButtonBox(Dialog)
		self.buttonBox.setOrientation(QtCore.Qt.Horizontal)
		self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel|QtGui.QDialogButtonBox.Ok)
		self.buttonBox.setObjectName(_fromUtf8("buttonBox"))
		self.horizontalLayout_3.addWidget(self.buttonBox)
		self.verticalLayout_4.addLayout(self.horizontalLayout_3)

		self.retranslateUi(Dialog)
		QtCore.QObject.connect(self.buttonBox, QtCore.SIGNAL(_fromUtf8("accepted()")), Dialog.accept)
		QtCore.QObject.connect(self.buttonBox, QtCore.SIGNAL(_fromUtf8("rejected()")), Dialog.reject)
		QtCore.QMetaObject.connectSlotsByName(Dialog)

	def retranslateUi(self, Dialog):
		Dialog.setWindowTitle(_translate("Dialog", "Grabber", None))
		self.label.setText(_translate("Dialog", "Click the image to create a new screengrab", None))
		self.aspect_help.setText(_translate("Dialog", "To constrain the aspect ratio, hold down the\n"
"Control key BEFORE starting to drag", None))
		self.aspect_label.setText(_translate("Dialog", "Aspect Ratio:", None))
		self.aspect_free.setText(_translate("Dialog", "Free", None))
		self.aspect_1_1.setText(_translate("Dialog", "1:1", None))
		self.aspect_16_9.setText(_translate("Dialog", "16:9", None))
		self.checkBox_saveFile.setText(_translate("Dialog", "Save file before creating Snapshot", None))
		self.commit_label.setText(_translate("Dialog", "Message:", None))
		self.bottomLabel.setText(_translate("Dialog", "Press Cancel to save without creating a snapshot", None))

from qshot.apps.snapshot.snapshot_widget import QTextEdit_w_KeyEvents
from qshot.qt.tank.screen_grab import ScreenGrabButton

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Dialog = QtGui.QDialog()

	ui = Ui_Dialog()
	ui.setupUi(Dialog)
	Dialog.show()
	sys.exit(app.exec_())

