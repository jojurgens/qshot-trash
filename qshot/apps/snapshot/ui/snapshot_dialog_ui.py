
from qshot import ROOT_PACKAGE
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text

_translate = tr

utf8 = unicode

utf = unicode

_fromUtf8 = unicode

class Ui_Dialog(object):

	def __getitem__(self, key):
		return self.__dict__[key]

	def setupUi(self, Dialog):
		Dialog.setObjectName(_fromUtf8("Dialog"))
		Dialog.resize(443, 307)
		Dialog.setMinimumSize(QtCore.QSize(0, 307))

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8(ROOT_PACKAGE+"/icons/icons/film/camera_red_circle_16.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		Dialog.setWindowIcon(icon)

		self.verticalLayout_4 = QtGui.QVBoxLayout(Dialog)
		self.verticalLayout_4.setMargin(0)
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.frame_2 = QtGui.QFrame(Dialog)
		self.frame_2.setMaximumSize(QtCore.QSize(16777215, 42))
		self.frame_2.setStyleSheet(_fromUtf8("background-color:rgb(40,40,40)"))
		self.frame_2.setObjectName(_fromUtf8("frame_2"))

		self.horizontalLayout_7 = QtGui.QHBoxLayout(self.frame_2)
		self.horizontalLayout_7.setContentsMargins(5, 5, 3, -1)
		self.horizontalLayout_7.setObjectName(_fromUtf8("horizontalLayout_7"))

		self.pushButton_2 = QtGui.QPushButton(self.frame_2)
		self.pushButton_2.setMaximumSize(QtCore.QSize(31, 16777215))
		self.pushButton_2.setText(_fromUtf8(""))

		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../icons/qshot/load4.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.pushButton_2.setIcon(icon1)
		self.pushButton_2.setIconSize(QtCore.QSize(24, 24))
		self.pushButton_2.setFlat(True)
		self.pushButton_2.setObjectName(_fromUtf8("pushButton_2"))
		self.horizontalLayout_7.addWidget(self.pushButton_2)

		self.l_qlaunch = QtGui.QLabel(self.frame_2)

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Trebuchet MS"))
		font.setPointSize(16)
		font.setBold(True)
		font.setWeight(75)
		self.l_qlaunch.setFont(font)
		self.l_qlaunch.setStyleSheet(_fromUtf8("color: rgb(225, 225, 225)"))
		self.l_qlaunch.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft)
		self.l_qlaunch.setObjectName(_fromUtf8("l_qlaunch"))
		self.horizontalLayout_7.addWidget(self.l_qlaunch)

		spacerItem = QtGui.QSpacerItem(143, 30, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_7.addItem(spacerItem)

		self.verticalLayout_22 = QtGui.QVBoxLayout()
		self.verticalLayout_22.setSpacing(0)
		self.verticalLayout_22.setObjectName(_fromUtf8("verticalLayout_22"))
		self.horizontalLayout_7.addLayout(self.verticalLayout_22)

		self.verticalLayout_10 = QtGui.QVBoxLayout()
		self.verticalLayout_10.setContentsMargins(-1, 5, -1, -1)
		self.verticalLayout_10.setSpacing(0)
		self.verticalLayout_10.setObjectName(_fromUtf8("verticalLayout_10"))

		self.helpButton = QtGui.QPushButton(self.frame_2)
		self.helpButton.setMaximumSize(QtCore.QSize(25, 16777215))
		self.helpButton.setText(_fromUtf8(""))

		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../icons/icons/questionmark.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.helpButton.setIcon(icon2)
		self.helpButton.setFlat(True)
		self.helpButton.setObjectName(_fromUtf8("helpButton"))
		self.verticalLayout_10.addWidget(self.helpButton)

		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_10.addItem(spacerItem1)
		self.horizontalLayout_7.addLayout(self.verticalLayout_10)
		self.verticalLayout_4.addWidget(self.frame_2)

		self.widget = QtGui.QWidget(Dialog)
		self.widget.setMinimumSize(QtCore.QSize(0, 152))
		self.widget.setObjectName(_fromUtf8("widget"))

		self.verticalLayout_3 = QtGui.QVBoxLayout(self.widget)
		self.verticalLayout_3.setContentsMargins(-1, 5, -1, -1)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.label_3 = QtGui.QLabel(self.widget)
		self.label_3.setStyleSheet(_fromUtf8("color:darkgrey"))
		self.label_3.setObjectName(_fromUtf8("label_3"))
		self.verticalLayout_3.addWidget(self.label_3)

		self.line_2 = QtGui.QFrame(self.widget)
		self.line_2.setFrameShape(QtGui.QFrame.HLine)
		self.line_2.setFrameShadow(QtGui.QFrame.Sunken)
		self.line_2.setObjectName(_fromUtf8("line_2"))
		self.verticalLayout_3.addWidget(self.line_2)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.label = QtGui.QLabel(self.widget)
		self.label.setStyleSheet(_fromUtf8("color:darkgrey"))
		self.label.setObjectName(_fromUtf8("label"))
		self.verticalLayout.addWidget(self.label)

		self.screenGrabButton = ScreenGrabButton(self.widget)
		self.screenGrabButton.setMinimumSize(QtCore.QSize(262, 148))
		self.screenGrabButton.setMaximumSize(QtCore.QSize(260, 146))
		self.screenGrabButton.setText(_fromUtf8(""))

		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../qshot/icons/BigBuckBunny_640.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.screenGrabButton.setIcon(icon3)
		self.screenGrabButton.setIconSize(QtCore.QSize(262, 148))
		self.screenGrabButton.setObjectName(_fromUtf8("screenGrabButton"))
		self.verticalLayout.addWidget(self.screenGrabButton)

		self.screengrabAspectRatioOptions = QtGui.QWidget(self.widget)
		self.screengrabAspectRatioOptions.setMaximumSize(QtCore.QSize(16777215, 20))
		self.screengrabAspectRatioOptions.setObjectName(_fromUtf8("screengrabAspectRatioOptions"))

		self.horizontalLayout = QtGui.QHBoxLayout(self.screengrabAspectRatioOptions)
		self.horizontalLayout.setMargin(0)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.aspect_label = QtGui.QLabel(self.screengrabAspectRatioOptions)
		self.aspect_label.setEnabled(True)
		self.aspect_label.setStyleSheet(_fromUtf8("color:darkgrey"))
		self.aspect_label.setObjectName(_fromUtf8("aspect_label"))
		self.horizontalLayout.addWidget(self.aspect_label)

		self.aspect_free = QtGui.QRadioButton(self.screengrabAspectRatioOptions)
		self.aspect_free.setEnabled(True)
		self.aspect_free.setMaximumSize(QtCore.QSize(55, 16777215))
		self.aspect_free.setStyleSheet(_fromUtf8("color:darkgrey"))
		self.aspect_free.setObjectName(_fromUtf8("aspect_free"))
		self.horizontalLayout.addWidget(self.aspect_free)

		self.aspect_1_1 = QtGui.QRadioButton(self.screengrabAspectRatioOptions)
		self.aspect_1_1.setEnabled(True)
		self.aspect_1_1.setMaximumSize(QtCore.QSize(55, 16777215))
		self.aspect_1_1.setStyleSheet(_fromUtf8("color:darkgrey"))
		self.aspect_1_1.setObjectName(_fromUtf8("aspect_1_1"))
		self.horizontalLayout.addWidget(self.aspect_1_1)

		self.aspect_16_9 = QtGui.QRadioButton(self.screengrabAspectRatioOptions)
		self.aspect_16_9.setEnabled(True)
		self.aspect_16_9.setMaximumSize(QtCore.QSize(55, 16777215))
		self.aspect_16_9.setStyleSheet(_fromUtf8("color:darkgrey"))
		self.aspect_16_9.setChecked(True)
		self.aspect_16_9.setObjectName(_fromUtf8("aspect_16_9"))
		self.horizontalLayout.addWidget(self.aspect_16_9)

		spacerItem2 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem2)
		self.verticalLayout.addWidget(self.screengrabAspectRatioOptions)

		spacerItem3 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem3)
		self.horizontalLayout_2.addLayout(self.verticalLayout)

		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.commit_label = QtGui.QLabel(self.widget)
		self.commit_label.setStyleSheet(_fromUtf8("color:darkgrey"))
		self.commit_label.setObjectName(_fromUtf8("commit_label"))
		self.verticalLayout_2.addWidget(self.commit_label)

		self.commit_message = QTextEdit_w_KeyEvents(self.widget)

		font = QtGui.QFont()
		font.setPointSize(9)
		self.commit_message.setFont(font)
		self.commit_message.setTabChangesFocus(True)
		self.commit_message.setObjectName(_fromUtf8("commit_message"))
		self.verticalLayout_2.addWidget(self.commit_message)
		self.horizontalLayout_2.addLayout(self.verticalLayout_2)
		self.verticalLayout_3.addLayout(self.horizontalLayout_2)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.progressBar = QtGui.QProgressBar(self.widget)
		self.progressBar.setMaximumSize(QtCore.QSize(80, 17))
		self.progressBar.setProperty("value", 24)
		self.progressBar.setTextVisible(False)
		self.progressBar.setInvertedAppearance(False)
		self.progressBar.setObjectName(_fromUtf8("progressBar"))
		self.horizontalLayout_3.addWidget(self.progressBar)

		self.bottomLabel = QtGui.QLabel(self.widget)
		self.bottomLabel.setStyleSheet(_fromUtf8("color:darkgrey"))
		self.bottomLabel.setText(_fromUtf8(""))
		self.bottomLabel.setObjectName(_fromUtf8("bottomLabel"))
		self.horizontalLayout_3.addWidget(self.bottomLabel)

		self.bottomLabel_2 = QtGui.QLabel(self.widget)
		self.bottomLabel_2.setStyleSheet(_fromUtf8("color:darkgrey"))
		self.bottomLabel_2.setText(_fromUtf8(""))
		self.bottomLabel_2.setObjectName(_fromUtf8("bottomLabel_2"))
		self.horizontalLayout_3.addWidget(self.bottomLabel_2)

		spacerItem4 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_3.addItem(spacerItem4)

		self.okButton = QtGui.QPushButton(self.widget)
		self.okButton.setMinimumSize(QtCore.QSize(0, 26))
		self.okButton.setDefault(True)
		self.okButton.setObjectName(_fromUtf8("okButton"))
		self.horizontalLayout_3.addWidget(self.okButton)

		self.cancelButton = QtGui.QPushButton(self.widget)
		self.cancelButton.setMinimumSize(QtCore.QSize(0, 26))
		self.cancelButton.setObjectName(_fromUtf8("cancelButton"))
		self.horizontalLayout_3.addWidget(self.cancelButton)
		self.verticalLayout_3.addLayout(self.horizontalLayout_3)
		self.verticalLayout_4.addWidget(self.widget)

		self.retranslateUi(Dialog)
		QtCore.QObject.connect(self.okButton, QtCore.SIGNAL(_fromUtf8("clicked()")), Dialog.accept)
		QtCore.QObject.connect(self.cancelButton, QtCore.SIGNAL(_fromUtf8("clicked()")), Dialog.reject)
		QtCore.QMetaObject.connectSlotsByName(Dialog)

	def retranslateUi(self, Dialog):
		Dialog.setWindowTitle(_translate("Dialog", "Create Snapshot", None))
		self.l_qlaunch.setText(_translate("Dialog", "Snapshot", None))
		self.label_3.setText(_translate("Dialog", "Do you wish to create a snapshot?\n"
"A snapshot is a quick backup of your scene, that you can go back to later.", None))
		self.label.setText(_translate("Dialog", "Click the image to create a new screengrab", None))
		self.aspect_label.setText(_translate("Dialog", "Aspect Ratio:", None))
		self.aspect_free.setText(_translate("Dialog", "Free", None))
		self.aspect_1_1.setText(_translate("Dialog", "1:1", None))
		self.aspect_16_9.setText(_translate("Dialog", "16:9", None))
		self.commit_label.setText(_translate("Dialog", "Description:", None))
		self.okButton.setText(_translate("Dialog", "Ok", None))
		self.cancelButton.setText(_translate("Dialog", "Cancel", None))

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

