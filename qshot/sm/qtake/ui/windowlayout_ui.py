
from qshot.qsix import unicode
from qshot import PACKAGE_ROOT
from qshot.qt import QtCore, QtGui
from qshot.qsix import unicode
def tr(x, text, *xxx):
	return text

_translate = tr

utf8 = unicode

utf = unicode

_fromUtf8 = unicode

class Ui_MainWindow(object):

	def __getitem__(self, key):
		return self.__dict__[key]

	def setupUi(self, MainWindow):
		MainWindow.setObjectName(_fromUtf8("MainWindow"))

		self.centralwidget = QtGui.QWidget(MainWindow)
		self.centralwidget.setObjectName(_fromUtf8("centralwidget"))

		self.verticalLayout_5 = QtGui.QVBoxLayout(self.centralwidget)
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.label_code = QtGui.QLabel(self.centralwidget)
		self.label_code.setMinimumSize(QtCore.QSize(168, 0))
		self.label_code.setMaximumSize(QtCore.QSize(152, 16777215))

		font = QtGui.QFont()
		font.setPointSize(15)
		font.setBold(True)
		font.setWeight(75)
		self.label_code.setFont(font)
		self.label_code.setFocusPolicy(QtCore.Qt.NoFocus)
		self.label_code.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft)
		self.label_code.setObjectName(_fromUtf8("label_code"))
		self.horizontalLayout_4.addWidget(self.label_code)

		self.label_name = EllideLabel(self.centralwidget)

		font = QtGui.QFont()
		font.setPointSize(10)
		self.label_name.setFont(font)
		self.label_name.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft)
		self.label_name.setObjectName(_fromUtf8("label_name"))
		self.horizontalLayout_4.addWidget(self.label_name)
		self.verticalLayout_5.addLayout(self.horizontalLayout_4)

		self.horizontalLayout_6 = QtGui.QHBoxLayout()
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		self.line = QtGui.QFrame(self.centralwidget)
		self.line.setFrameShape(QtGui.QFrame.VLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))
		self.horizontalLayout_6.addWidget(self.line)

		self.slateBoxLayout = QtGui.QHBoxLayout()
		self.slateBoxLayout.setObjectName(_fromUtf8("slateBoxLayout"))
		self.horizontalLayout_6.addLayout(self.slateBoxLayout)

		self.takeBoxLayout = QtGui.QHBoxLayout()
		self.takeBoxLayout.setObjectName(_fromUtf8("takeBoxLayout"))
		self.horizontalLayout_6.addLayout(self.takeBoxLayout)
		self.verticalLayout_5.addLayout(self.horizontalLayout_6)

		self.verticalLayout_13 = QtGui.QVBoxLayout()
		self.verticalLayout_13.setObjectName(_fromUtf8("verticalLayout_13"))

		self.horizontalLayout_14 = QtGui.QHBoxLayout()
		self.horizontalLayout_14.setObjectName(_fromUtf8("horizontalLayout_14"))

		self.label_local_shoot_2 = QtGui.QLabel(self.centralwidget)
		self.label_local_shoot_2.setMinimumSize(QtCore.QSize(75, 0))

		font = QtGui.QFont()
		font.setBold(True)
		font.setWeight(75)
		self.label_local_shoot_2.setFont(font)
		self.label_local_shoot_2.setStyleSheet(_fromUtf8("color: rgb(153, 153, 153)"))
		self.label_local_shoot_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_local_shoot_2.setObjectName(_fromUtf8("label_local_shoot_2"))
		self.horizontalLayout_14.addWidget(self.label_local_shoot_2)

		self.f_path = QtGui.QLineEdit(self.centralwidget)
		self.f_path.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_path.setStyleSheet(_fromUtf8(""))
		self.f_path.setFrame(False)
		self.f_path.setReadOnly(True)
		self.f_path.setObjectName(_fromUtf8("f_path"))
		self.horizontalLayout_14.addWidget(self.f_path)

		self.copyLocalPathButton = QtGui.QPushButton(self.centralwidget)
		self.copyLocalPathButton.setMaximumSize(QtCore.QSize(20, 20))
		self.copyLocalPathButton.setStyleSheet(_fromUtf8("QPushButton::hover {\n"
"    background: rgb(150,150,150);\n"
" }\n"
"QPushButton::pressed {\n"
"    background: orange;\n"
" }"))
		self.copyLocalPathButton.setText(_fromUtf8(""))

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/qshot/step/cut.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.copyLocalPathButton.setIcon(icon)
		self.copyLocalPathButton.setFlat(True)
		self.copyLocalPathButton.setObjectName(_fromUtf8("copyLocalPathButton"))
		self.horizontalLayout_14.addWidget(self.copyLocalPathButton)
		self.verticalLayout_13.addLayout(self.horizontalLayout_14)

		self.horizontalLayout_15 = QtGui.QHBoxLayout()
		self.horizontalLayout_15.setObjectName(_fromUtf8("horizontalLayout_15"))

		self.label_server_shoot_2 = QtGui.QLabel(self.centralwidget)
		self.label_server_shoot_2.setMinimumSize(QtCore.QSize(75, 0))

		font = QtGui.QFont()
		font.setBold(True)
		font.setWeight(75)
		self.label_server_shoot_2.setFont(font)
		self.label_server_shoot_2.setStyleSheet(_fromUtf8("color: rgb(153, 153, 153)"))
		self.label_server_shoot_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_server_shoot_2.setObjectName(_fromUtf8("label_server_shoot_2"))
		self.horizontalLayout_15.addWidget(self.label_server_shoot_2)

		self.f_path_server = QtGui.QLineEdit(self.centralwidget)
		self.f_path_server.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_path_server.setStyleSheet(_fromUtf8(""))
		self.f_path_server.setText(_fromUtf8(""))
		self.f_path_server.setFrame(False)
		self.f_path_server.setReadOnly(True)
		self.f_path_server.setObjectName(_fromUtf8("f_path_server"))
		self.horizontalLayout_15.addWidget(self.f_path_server)

		self.showPathsButton = QtGui.QPushButton(self.centralwidget)
		self.showPathsButton.setMaximumSize(QtCore.QSize(20, 20))
		self.showPathsButton.setText(_fromUtf8(""))

		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/icons/info_12.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.showPathsButton.setIcon(icon1)
		self.showPathsButton.setFlat(True)
		self.showPathsButton.setObjectName(_fromUtf8("showPathsButton"))
		self.horizontalLayout_15.addWidget(self.showPathsButton)

		self.copyServerPathButton = QtGui.QPushButton(self.centralwidget)
		self.copyServerPathButton.setMaximumSize(QtCore.QSize(20, 20))
		self.copyServerPathButton.setStyleSheet(_fromUtf8("QPushButton::hover {\n"
"    background: rgb(150,150,150);\n"
" }\n"
"QPushButton::pressed {\n"
"    background: orange;\n"
" }"))
		self.copyServerPathButton.setText(_fromUtf8(""))
		self.copyServerPathButton.setIcon(icon)
		self.copyServerPathButton.setFlat(True)
		self.copyServerPathButton.setObjectName(_fromUtf8("copyServerPathButton"))
		self.horizontalLayout_15.addWidget(self.copyServerPathButton)
		self.verticalLayout_13.addLayout(self.horizontalLayout_15)
		self.verticalLayout_5.addLayout(self.verticalLayout_13)
		MainWindow.setCentralWidget(self.centralwidget)

		self.menubar = QtGui.QMenuBar(MainWindow)
		self.menubar.setGeometry(QtCore.QRect(0, 0, 633, 21))
		self.menubar.setObjectName(_fromUtf8("menubar"))
		MainWindow.setMenuBar(self.menubar)

		self.statusbar = QtGui.QStatusBar(MainWindow)
		self.statusbar.setObjectName(_fromUtf8("statusbar"))
		MainWindow.setStatusBar(self.statusbar)

		self.retranslateUi(MainWindow)
		QtCore.QMetaObject.connectSlotsByName(MainWindow)

	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(_translate("MainWindow", "MainWindow", None))
		self.label_code.setText(_translate("MainWindow", "Slate 0001", None))
		self.label_name.setText(_translate("MainWindow", "q666.0_s002.0 s003.0 s004.0", None))
		self.label_local_shoot_2.setText(_translate("MainWindow", "Local Path:", None))
		self.copyLocalPathButton.setToolTip(_translate("MainWindow", "Copy local path", None))
		self.copyLocalPathButton.setStatusTip(_translate("MainWindow", "Copy local path", None))
		self.label_server_shoot_2.setText(_translate("MainWindow", "Server Path:", None))
		self.copyServerPathButton.setToolTip(_translate("MainWindow", "Copy server path", None))
		self.copyServerPathButton.setStatusTip(_translate("MainWindow", "Copy server path", None))

from qshot.qt.qtwidgets import EllideLabel
import qshot.ui.icons.qrc

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	MainWindow = QtGui.QMainWindow()

	ui = Ui_MainWindow()
	ui.setupUi(MainWindow)
	MainWindow.show()
	sys.exit(app.exec_())

