
from qshot import PACKAGE_ROOT
from qshot.qt import QtCore, QtGui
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

		item_0 = QtGui.QTreeWidgetItem(self.treeWidget)

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8(":/status_shotgun/apr")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		item_0.setIcon(0, icon)

		item_0 = QtGui.QTreeWidgetItem(self.treeWidget)

		brush = QtGui.QBrush(QtGui.QColor(136, 136, 136))
		brush.setStyle(QtCore.Qt.NoBrush)
		item_0.setBackground(1, brush)

		item_0 = QtGui.QTreeWidgetItem(self.treeWidget)

		item_0 = QtGui.QTreeWidgetItem(self.treeWidget)

		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8(":/status_shotgun/rej")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		item_0.setIcon(0, icon1)

		item_0 = QtGui.QTreeWidgetItem(self.treeWidget)

		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(_fromUtf8(":/status_shotgun/ip")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		item_0.setIcon(0, icon2)

		item_0 = QtGui.QTreeWidgetItem(self.treeWidget)
		item_0.setIcon(0, icon)

		item_0 = QtGui.QTreeWidgetItem(self.treeWidget)

		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(_fromUtf8(":/status_shotgun/ign")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		item_0.setIcon(0, icon3)
		self.treeWidget.header().setVisible(False)
		self.verticalLayout.addWidget(self.treeWidget)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.b_add = QtGui.QPushButton(GroupBox)
		self.b_add.setMinimumSize(QtCore.QSize(100, 30))
		self.b_add.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_add.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: rgb(100,100,100);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: lightgrey;\n"
"	color: black;\n"
" }\n"
"QPushButton::pressed {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.b_add.setObjectName(_fromUtf8("b_add"))
		self.horizontalLayout.addWidget(self.b_add)

		self.b_create = QtGui.QPushButton(GroupBox)
		self.b_create.setMinimumSize(QtCore.QSize(100, 30))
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
"    background: lightgrey;\n"
"	color: black;\n"
" }\n"
"QPushButton::pressed {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.b_create.setObjectName(_fromUtf8("b_create"))
		self.horizontalLayout.addWidget(self.b_create)
		self.verticalLayout.addLayout(self.horizontalLayout)

		self.horizontalLayout_11 = QtGui.QHBoxLayout()
		self.horizontalLayout_11.setObjectName(_fromUtf8("horizontalLayout_11"))

		self.b_rej = QtGui.QPushButton(GroupBox)
		self.b_rej.setEnabled(True)
		self.b_rej.setMinimumSize(QtCore.QSize(57, 30))
		self.b_rej.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_rej.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: rgb(100,100,100);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: lightgrey;\n"
"	color: black;\n"
" }\n"
"QPushButton::pressed {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.b_rej.setCheckable(False)
		self.b_rej.setObjectName(_fromUtf8("b_rej"))
		self.horizontalLayout_11.addWidget(self.b_rej)

		self.b_omt = QtGui.QPushButton(GroupBox)
		self.b_omt.setMinimumSize(QtCore.QSize(57, 30))
		self.b_omt.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_omt.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: rgb(100,100,100);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: lightgrey;\n"
"	color: black;\n"
" }\n"
"QPushButton::pressed {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.b_omt.setCheckable(False)
		self.b_omt.setObjectName(_fromUtf8("b_omt"))
		self.horizontalLayout_11.addWidget(self.b_omt)

		self.b_apr = QtGui.QPushButton(GroupBox)
		self.b_apr.setMinimumSize(QtCore.QSize(80, 30))
		self.b_apr.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_apr.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: rgb(100,100,100);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: lightgrey;\n"
"	color: black;\n"
" }\n"
"QPushButton::pressed {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.b_apr.setCheckable(False)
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
"    background: rgb(100,100,100);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: lightgrey;\n"
"	color: black;\n"
" }\n"
"QPushButton::pressed {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))

		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/fileicons/folders/folder_open.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_open_dir.setIcon(icon4)
		self.b_open_dir.setObjectName(_fromUtf8("b_open_dir"))
		self.horizontalLayout_5.addWidget(self.b_open_dir)

		self.b_launch = QtGui.QPushButton(GroupBox)
		self.b_launch.setMinimumSize(QtCore.QSize(100, 30))
		self.b_launch.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_launch.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: rgb(100,100,100);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: lightgrey;\n"
"	color: black;\n"
" }\n"
"QPushButton::pressed {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))

		icon5 = QtGui.QIcon()
		icon5.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/logos/dragonframe.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_launch.setIcon(icon5)
		self.b_launch.setObjectName(_fromUtf8("b_launch"))
		self.horizontalLayout_5.addWidget(self.b_launch)
		self.verticalLayout.addLayout(self.horizontalLayout_5)

		self.retranslateUi(GroupBox)
		QtCore.QMetaObject.connectSlotsByName(GroupBox)

	def retranslateUi(self, GroupBox):
		GroupBox.setWindowTitle(_translate("GroupBox", "GroupBox", None))
		GroupBox.setTitle(_translate("GroupBox", "Takes", None))
		self.treeWidget.headerItem().setText(1, _translate("GroupBox", "Name", None))
		self.treeWidget.headerItem().setText(2, _translate("GroupBox", "Version", None))
		self.treeWidget.headerItem().setText(3, _translate("GroupBox", "Exposures", None))

		__sortingEnabled = self.treeWidget.isSortingEnabled()
		self.treeWidget.setSortingEnabled(False)
		self.treeWidget.topLevelItem(0).setText(1, _translate("GroupBox", "Beauty", None))
		self.treeWidget.topLevelItem(0).setText(2, _translate("GroupBox", "1", None))
		self.treeWidget.topLevelItem(0).setText(3, _translate("GroupBox", "3", None))
		self.treeWidget.topLevelItem(1).setText(1, _translate("GroupBox", "Fg", None))
		self.treeWidget.topLevelItem(1).setText(2, _translate("GroupBox", "1", None))
		self.treeWidget.topLevelItem(1).setText(3, _translate("GroupBox", "1", None))
		self.treeWidget.topLevelItem(2).setText(1, _translate("GroupBox", "Bg", None))
		self.treeWidget.topLevelItem(2).setText(2, _translate("GroupBox", "1", None))
		self.treeWidget.topLevelItem(2).setText(3, _translate("GroupBox", "1", None))
		self.treeWidget.topLevelItem(3).setText(1, _translate("GroupBox", "BlueScreen", None))
		self.treeWidget.topLevelItem(3).setText(2, _translate("GroupBox", "1", None))
		self.treeWidget.topLevelItem(3).setText(3, _translate("GroupBox", "1", None))
		self.treeWidget.topLevelItem(4).setText(1, _translate("GroupBox", "Bluescreen", None))
		self.treeWidget.topLevelItem(4).setText(2, _translate("GroupBox", "2", None))
		self.treeWidget.topLevelItem(4).setText(3, _translate("GroupBox", "1", None))
		self.treeWidget.topLevelItem(5).setText(1, _translate("GroupBox", "HDRI", None))
		self.treeWidget.topLevelItem(5).setText(2, _translate("GroupBox", "1", None))
		self.treeWidget.topLevelItem(5).setText(3, _translate("GroupBox", "1", None))
		self.treeWidget.topLevelItem(6).setText(1, _translate("GroupBox", "Shadows", None))
		self.treeWidget.setSortingEnabled(__sortingEnabled)
		self.b_add.setToolTip(_translate("GroupBox", "Launch take in DragonFrame", None))
		self.b_add.setStatusTip(_translate("GroupBox", "Launch take in DragonFrame", None))
		self.b_add.setText(_translate("GroupBox", "Add", None))
		self.b_create.setToolTip(_translate("GroupBox", "Create the Dragon take folder, and add the take to Qshot", None))
		self.b_create.setStatusTip(_translate("GroupBox", "Create the Dragon take folder, and add the take to Qshot", None))
		self.b_create.setText(_translate("GroupBox", "Create", None))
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

from qshot.sm.qtake.widgets import TakeList
import qshot.ui.icons.qrc

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	GroupBox = QtGui.QGroupBox()

	ui = Ui_GroupBox()
	ui.setupUi(GroupBox)
	GroupBox.show()
	sys.exit(app.exec_())

