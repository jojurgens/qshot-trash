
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

class Ui_GroupBox(object):

	def __getitem__(self, key):
		return self.__dict__[key]

	def setupUi(self, GroupBox):
		GroupBox.setObjectName(_fromUtf8("GroupBox"))
		GroupBox.resize(252, 536)

		self.verticalLayout = QtGui.QVBoxLayout(GroupBox)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.treeWidget = TakeList(GroupBox)
		self.treeWidget.setAlternatingRowColors(True)
		self.treeWidget.setObjectName(_fromUtf8("treeWidget"))
		self.treeWidget.headerItem().setText(0, _fromUtf8("1"))
		self.treeWidget.header().setVisible(False)
		self.verticalLayout.addWidget(self.treeWidget)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.b_create = QtGui.QPushButton(GroupBox)
		self.b_create.setMinimumSize(QtCore.QSize(0, 30))
		self.b_create.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_create.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: #4479BA;\n"
"    color:  white;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: lightgreen;\n"
"	color: black;\n"
" }\n"
"QPushButton::pressed {\n"
"    background: green;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.b_create.setObjectName(_fromUtf8("b_create"))
		self.horizontalLayout.addWidget(self.b_create)
		self.verticalLayout.addLayout(self.horizontalLayout)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.b_add = QtGui.QPushButton(GroupBox)
		self.b_add.setMinimumSize(QtCore.QSize(0, 30))
		self.b_add.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_add.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: rgb(80,80,80);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: rgb(150,150,150);\n"
"	color: black;\n"
" }\n"
"QPushButton::checked {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.b_add.setObjectName(_fromUtf8("b_add"))
		self.horizontalLayout_2.addWidget(self.b_add)

		self.b_new_version = QtGui.QPushButton(GroupBox)
		self.b_new_version.setMinimumSize(QtCore.QSize(0, 30))
		self.b_new_version.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_new_version.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: rgb(80,80,80);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: rgb(150,150,150);\n"
"	color: black;\n"
" }\n"
"QPushButton::checked {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.b_new_version.setCheckable(True)
		self.b_new_version.setObjectName(_fromUtf8("b_new_version"))
		self.horizontalLayout_2.addWidget(self.b_new_version)
		self.verticalLayout.addLayout(self.horizontalLayout_2)

		self.horizontalLayout_11 = QtGui.QHBoxLayout()
		self.horizontalLayout_11.setObjectName(_fromUtf8("horizontalLayout_11"))

		self.b_rej = QtGui.QPushButton(GroupBox)
		self.b_rej.setEnabled(True)
		self.b_rej.setMinimumSize(QtCore.QSize(57, 30))
		self.b_rej.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_rej.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: rgb(80,80,80);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: rgb(150,150,150);\n"
"	color: black;\n"
" }\n"
"QPushButton::checked {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.b_rej.setCheckable(True)
		self.b_rej.setObjectName(_fromUtf8("b_rej"))
		self.horizontalLayout_11.addWidget(self.b_rej)

		self.b_omt = QtGui.QPushButton(GroupBox)
		self.b_omt.setMinimumSize(QtCore.QSize(57, 30))
		self.b_omt.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_omt.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: rgb(80,80,80);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: rgb(150,150,150);\n"
"	color: black;\n"
" }\n"
"QPushButton::checked {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.b_omt.setCheckable(True)
		self.b_omt.setObjectName(_fromUtf8("b_omt"))
		self.horizontalLayout_11.addWidget(self.b_omt)

		self.b_apr = QtGui.QPushButton(GroupBox)
		self.b_apr.setMinimumSize(QtCore.QSize(80, 30))
		self.b_apr.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_apr.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: rgb(80,80,80);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: rgb(150,150,150);\n"
"	color: black;\n"
" }\n"
"QPushButton::checked {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.b_apr.setCheckable(True)
		self.b_apr.setObjectName(_fromUtf8("b_apr"))
		self.horizontalLayout_11.addWidget(self.b_apr)
		self.verticalLayout.addLayout(self.horizontalLayout_11)

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.b_open_dir = QtGui.QPushButton(GroupBox)
		self.b_open_dir.setMinimumSize(QtCore.QSize(100, 30))
		self.b_open_dir.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_open_dir.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: rgb(80,80,80);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: rgb(150,150,150);\n"
"	color: black;\n"
" }\n"
"QPushButton::checked {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/fileicons/folders/folder_open.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_open_dir.setIcon(icon)
		self.b_open_dir.setObjectName(_fromUtf8("b_open_dir"))
		self.horizontalLayout_5.addWidget(self.b_open_dir)

		self.b_launch = QtGui.QPushButton(GroupBox)
		self.b_launch.setEnabled(False)
		self.b_launch.setMinimumSize(QtCore.QSize(100, 30))
		self.b_launch.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_launch.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: rgb(80,80,80);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: rgb(150,150,150);\n"
"	color: black;\n"
" }\n"
"QPushButton::checked {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))

		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/logos/dragonframe.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_launch.setIcon(icon1)
		self.b_launch.setObjectName(_fromUtf8("b_launch"))
		self.horizontalLayout_5.addWidget(self.b_launch)
		self.verticalLayout.addLayout(self.horizontalLayout_5)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_3.addItem(spacerItem)

		self.label = QtGui.QLabel(GroupBox)
		self.label.setObjectName(_fromUtf8("label"))
		self.horizontalLayout_3.addWidget(self.label)

		self.takeXmlVersion = QtGui.QComboBox(GroupBox)
		self.takeXmlVersion.setMaximumSize(QtCore.QSize(40, 16777215))
		self.takeXmlVersion.setObjectName(_fromUtf8("takeXmlVersion"))
		self.takeXmlVersion.addItem(_fromUtf8(""))
		self.takeXmlVersion.addItem(_fromUtf8(""))
		self.horizontalLayout_3.addWidget(self.takeXmlVersion)
		self.verticalLayout.addLayout(self.horizontalLayout_3)

		self.retranslateUi(GroupBox)
		self.takeXmlVersion.setCurrentIndex(1)
		QtCore.QMetaObject.connectSlotsByName(GroupBox)

	def retranslateUi(self, GroupBox):
		GroupBox.setWindowTitle(_translate("GroupBox", "GroupBox", None))
		GroupBox.setTitle(_translate("GroupBox", "Takes", None))
		self.b_create.setToolTip(_translate("GroupBox", "Create the Dragon take folder, and add the take to Qshot", None))
		self.b_create.setStatusTip(_translate("GroupBox", "Create the Dragon take folder, and add the take to Qshot", None))
		self.b_create.setText(_translate("GroupBox", "Create", None))
		self.b_add.setToolTip(_translate("GroupBox", "Launch take in DragonFrame", None))
		self.b_add.setStatusTip(_translate("GroupBox", "Launch take in DragonFrame", None))
		self.b_add.setText(_translate("GroupBox", "Add Layer", None))
		self.b_new_version.setToolTip(_translate("GroupBox", "Set the current take to Omit", None))
		self.b_new_version.setStatusTip(_translate("GroupBox", "Set the current take to Omit", None))
		self.b_new_version.setText(_translate("GroupBox", "New Version", None))
		self.b_rej.setToolTip(_translate("GroupBox", "Set the current take to Rejected", None))
		self.b_rej.setStatusTip(_translate("GroupBox", "Set the current take to Rejected", None))
		self.b_rej.setText(_translate("GroupBox", "Reject", None))
		self.b_omt.setToolTip(_translate("GroupBox", "Set the current take to Omit", None))
		self.b_omt.setStatusTip(_translate("GroupBox", "Set the current take to Omit", None))
		self.b_omt.setText(_translate("GroupBox", "Omit", None))
		self.b_apr.setToolTip(_translate("GroupBox", "Set the shoot task to Approved", None))
		self.b_apr.setStatusTip(_translate("GroupBox", "Set the shoot task to Approved", None))
		self.b_apr.setText(_translate("GroupBox", "Approve", None))
		self.b_open_dir.setToolTip(_translate("GroupBox", "Launch take in DragonFrame", None))
		self.b_open_dir.setStatusTip(_translate("GroupBox", "Launch take in DragonFrame", None))
		self.b_open_dir.setText(_translate("GroupBox", "Open Folder", None))
		self.b_launch.setToolTip(_translate("GroupBox", "Launch take in DragonFrame", None))
		self.b_launch.setStatusTip(_translate("GroupBox", "Launch take in DragonFrame", None))
		self.b_launch.setText(_translate("GroupBox", "Launch", None))
		self.label.setText(_translate("GroupBox", "take.xml:", None))
		self.takeXmlVersion.setItemText(0, _translate("GroupBox", "v1", None))
		self.takeXmlVersion.setItemText(1, _translate("GroupBox", "v2", None))

from qshot.sm.qtake.takebox import TakeList
import qshot.ui.icons.qrc

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	GroupBox = QtGui.QGroupBox()

	ui = Ui_GroupBox()
	ui.setupUi(GroupBox)
	GroupBox.show()
	sys.exit(app.exec_())

