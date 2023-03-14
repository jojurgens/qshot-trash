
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
		MainWindow.setMaximumSize(QtCore.QSize(16777215, 16777215))

		self.centralwidget = QtGui.QWidget(MainWindow)
		self.centralwidget.setObjectName(_fromUtf8("centralwidget"))

		self.horizontalLayout_8 = QtGui.QHBoxLayout(self.centralwidget)
		self.horizontalLayout_8.setObjectName(_fromUtf8("horizontalLayout_8"))

		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))
		self.horizontalLayout_8.addLayout(self.verticalLayout)

		self.widget = QtGui.QWidget(self.centralwidget)
		self.widget.setObjectName(_fromUtf8("widget"))

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.widget)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.label_2 = QtGui.QLabel(self.widget)

		font = QtGui.QFont()
		font.setPointSize(14)
		font.setBold(True)
		font.setWeight(75)
		self.label_2.setFont(font)
		self.label_2.setStyleSheet(_fromUtf8("font-size:18p"))
		self.label_2.setObjectName(_fromUtf8("label_2"))
		self.verticalLayout_2.addWidget(self.label_2)

		self.horizontalLayout_6 = QtGui.QHBoxLayout()
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		spacerItem = QtGui.QSpacerItem(66, 20, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_6.addItem(spacerItem)

		self.f_thumbnail = DropThumbnail(self.widget)
		self.f_thumbnail.setMinimumSize(QtCore.QSize(163, 163))
		self.f_thumbnail.setText(_fromUtf8(""))

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("S:/pipeline/qshot_storage/placeholders/square_163.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_thumbnail.setIcon(icon)
		self.f_thumbnail.setIconSize(QtCore.QSize(163, 163))
		self.f_thumbnail.setFlat(True)
		self.f_thumbnail.setObjectName(_fromUtf8("f_thumbnail"))
		self.horizontalLayout_6.addWidget(self.f_thumbnail)

		spacerItem1 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_6.addItem(spacerItem1)
		self.verticalLayout_2.addLayout(self.horizontalLayout_6)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.label = QtGui.QLabel(self.widget)
		self.label.setMinimumSize(QtCore.QSize(60, 0))
		self.label.setMaximumSize(QtCore.QSize(60, 16777215))
		self.label.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label.setObjectName(_fromUtf8("label"))
		self.horizontalLayout.addWidget(self.label)

		self.f_code = FunkyLineEdit(self.widget)
		self.f_code.setObjectName(_fromUtf8("f_code"))
		self.horizontalLayout.addWidget(self.f_code)
		self.verticalLayout_2.addLayout(self.horizontalLayout)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.label_3 = QtGui.QLabel(self.widget)
		self.label_3.setMinimumSize(QtCore.QSize(60, 0))
		self.label_3.setMaximumSize(QtCore.QSize(60, 16777215))
		self.label_3.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_3.setObjectName(_fromUtf8("label_3"))
		self.horizontalLayout_2.addWidget(self.label_3)

		self.f_type = QtGui.QComboBox(self.widget)
		self.f_type.setMinimumSize(QtCore.QSize(80, 0))
		self.f_type.setMaximumSize(QtCore.QSize(80, 16777215))
		self.f_type.setEditable(True)
		self.f_type.setObjectName(_fromUtf8("f_type"))
		self.f_type.addItem(_fromUtf8(""))
		self.f_type.setItemText(0, _fromUtf8(""))
		self.f_type.addItem(_fromUtf8(""))
		self.f_type.addItem(_fromUtf8(""))
		self.f_type.addItem(_fromUtf8(""))
		self.f_type.addItem(_fromUtf8(""))
		self.f_type.addItem(_fromUtf8(""))
		self.f_type.addItem(_fromUtf8(""))
		self.f_type.addItem(_fromUtf8(""))
		self.horizontalLayout_2.addWidget(self.f_type)

		spacerItem2 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem2)
		self.verticalLayout_2.addLayout(self.horizontalLayout_2)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.label_4 = QtGui.QLabel(self.widget)
		self.label_4.setMinimumSize(QtCore.QSize(60, 0))
		self.label_4.setMaximumSize(QtCore.QSize(60, 16777215))
		self.label_4.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_4.setObjectName(_fromUtf8("label_4"))
		self.horizontalLayout_3.addWidget(self.label_4)

		self.f_subtype = QtGui.QComboBox(self.widget)
		self.f_subtype.setMinimumSize(QtCore.QSize(80, 0))
		self.f_subtype.setMaximumSize(QtCore.QSize(80, 16777215))
		self.f_subtype.setEditable(True)
		self.f_subtype.setObjectName(_fromUtf8("f_subtype"))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.setItemText(0, _fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.f_subtype.addItem(_fromUtf8(""))
		self.horizontalLayout_3.addWidget(self.f_subtype)

		spacerItem3 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_3.addItem(spacerItem3)
		self.verticalLayout_2.addLayout(self.horizontalLayout_3)

		self.line = QtGui.QFrame(self.widget)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))
		self.verticalLayout_2.addWidget(self.line)

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.label_5 = QtGui.QLabel(self.widget)
		self.label_5.setMinimumSize(QtCore.QSize(60, 0))
		self.label_5.setMaximumSize(QtCore.QSize(60, 16777215))
		self.label_5.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_5.setObjectName(_fromUtf8("label_5"))
		self.horizontalLayout_4.addWidget(self.label_5)

		self.f_path_root = FunkyLineEdit(self.widget)
		self.f_path_root.setObjectName(_fromUtf8("f_path_root"))
		self.horizontalLayout_4.addWidget(self.f_path_root)
		self.verticalLayout_2.addLayout(self.horizontalLayout_4)

		self.horizontalLayout_7 = QtGui.QHBoxLayout()
		self.horizontalLayout_7.setObjectName(_fromUtf8("horizontalLayout_7"))

		self.label_16 = QtGui.QLabel(self.widget)
		self.label_16.setMinimumSize(QtCore.QSize(60, 0))
		self.label_16.setMaximumSize(QtCore.QSize(60, 16777215))
		self.label_16.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_16.setObjectName(_fromUtf8("label_16"))
		self.horizontalLayout_7.addWidget(self.label_16)

		self.f_path_ref = FunkyLineEdit(self.widget)
		self.f_path_ref.setObjectName(_fromUtf8("f_path_ref"))
		self.horizontalLayout_7.addWidget(self.f_path_ref)
		self.verticalLayout_2.addLayout(self.horizontalLayout_7)

		self.label_7 = QtGui.QLabel(self.widget)
		self.label_7.setStyleSheet(_fromUtf8("color: rgb(150, 150, 150);"))
		self.label_7.setObjectName(_fromUtf8("label_7"))
		self.verticalLayout_2.addWidget(self.label_7)

		spacerItem4 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem4)

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		spacerItem5 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_5.addItem(spacerItem5)

		self.testButton = QtGui.QPushButton(self.widget)
		self.testButton.setObjectName(_fromUtf8("testButton"))
		self.horizontalLayout_5.addWidget(self.testButton)

		self.clearButton = QtGui.QPushButton(self.widget)
		self.clearButton.setObjectName(_fromUtf8("clearButton"))
		self.horizontalLayout_5.addWidget(self.clearButton)

		self.saveButton = QtGui.QPushButton(self.widget)
		self.saveButton.setObjectName(_fromUtf8("saveButton"))
		self.horizontalLayout_5.addWidget(self.saveButton)
		self.verticalLayout_2.addLayout(self.horizontalLayout_5)
		self.horizontalLayout_8.addWidget(self.widget)
		MainWindow.setCentralWidget(self.centralwidget)

		self.menubar = QtGui.QMenuBar(MainWindow)
		self.menubar.setGeometry(QtCore.QRect(0, 0, 302, 21))
		self.menubar.setObjectName(_fromUtf8("menubar"))
		MainWindow.setMenuBar(self.menubar)

		self.statusbar = QtGui.QStatusBar(MainWindow)
		self.statusbar.setObjectName(_fromUtf8("statusbar"))
		MainWindow.setStatusBar(self.statusbar)

		self.retranslateUi(MainWindow)
		QtCore.QMetaObject.connectSlotsByName(MainWindow)

	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(_translate("MainWindow", "Create Asset", None))
		self.label_2.setText(_translate("MainWindow", "Create Asset", None))
		self.label.setToolTip(_translate("MainWindow", "Add multiple names, separated by comma, to add several assets at once", None))
		self.label.setStatusTip(_translate("MainWindow", "Add multiple names, separated by comma, to add several assets at once", None))
		self.label.setText(_translate("MainWindow", "Asset Name", None))
		self.f_code.setToolTip(_translate("MainWindow", "Add multiple names, separated by comma, to add several assets at once", None))
		self.f_code.setStatusTip(_translate("MainWindow", "Add multiple names, separated by comma, to add several assets at once", None))
		self.label_3.setText(_translate("MainWindow", "Type", None))
		self.f_type.setItemText(1, _translate("MainWindow", "Char", None))
		self.f_type.setItemText(2, _translate("MainWindow", "Prop", None))
		self.f_type.setItemText(3, _translate("MainWindow", "Props bakery", None))
		self.f_type.setItemText(4, _translate("MainWindow", "Set", None))
		self.f_type.setItemText(5, _translate("MainWindow", "SetDress", None))
		self.f_type.setItemText(6, _translate("MainWindow", "Vehicle", None))
		self.f_type.setItemText(7, _translate("MainWindow", "Element", None))
		self.label_4.setText(_translate("MainWindow", "SubType", None))
		self.f_subtype.setItemText(1, _translate("MainWindow", "Accessory", None))
		self.f_subtype.setItemText(2, _translate("MainWindow", "Animal", None))
		self.f_subtype.setItemText(3, _translate("MainWindow", "Appliance", None))
		self.f_subtype.setItemText(4, _translate("MainWindow", "Architecture", None))
		self.f_subtype.setItemText(5, _translate("MainWindow", "Background", None))
		self.f_subtype.setItemText(6, _translate("MainWindow", "Cargo", None))
		self.f_subtype.setItemText(7, _translate("MainWindow", "City", None))
		self.f_subtype.setItemText(8, _translate("MainWindow", "Clothes", None))
		self.f_subtype.setItemText(9, _translate("MainWindow", "Environment", None))
		self.f_subtype.setItemText(10, _translate("MainWindow", "Exterior", None))
		self.f_subtype.setItemText(11, _translate("MainWindow", "Food", None))
		self.f_subtype.setItemText(12, _translate("MainWindow", "Furniture", None))
		self.f_subtype.setItemText(13, _translate("MainWindow", "Household", None))
		self.f_subtype.setItemText(14, _translate("MainWindow", "Hospital", None))
		self.f_subtype.setItemText(15, _translate("MainWindow", "Music", None))
		self.f_subtype.setItemText(16, _translate("MainWindow", "Interior", None))
		self.f_subtype.setItemText(17, _translate("MainWindow", "Kitchen", None))
		self.f_subtype.setItemText(18, _translate("MainWindow", "Kitchenware", None))
		self.f_subtype.setItemText(19, _translate("MainWindow", "Leisure", None))
		self.f_subtype.setItemText(20, _translate("MainWindow", "Liquid", None))
		self.f_subtype.setItemText(21, _translate("MainWindow", "Machine", None))
		self.f_subtype.setItemText(22, _translate("MainWindow", "Medical", None))
		self.f_subtype.setItemText(23, _translate("MainWindow", "Money", None))
		self.f_subtype.setItemText(24, _translate("MainWindow", "Nature", None))
		self.f_subtype.setItemText(25, _translate("MainWindow", "Trees", None))
		self.f_subtype.setItemText(26, _translate("MainWindow", "Plants", None))
		self.f_subtype.setItemText(27, _translate("MainWindow", "Flowers", None))
		self.f_subtype.setItemText(28, _translate("MainWindow", "Rocks", None))
		self.f_subtype.setItemText(29, _translate("MainWindow", "Setdress", None))
		self.f_subtype.setItemText(30, _translate("MainWindow", "Sewage", None))
		self.f_subtype.setItemText(31, _translate("MainWindow", "Stationary", None))
		self.f_subtype.setItemText(32, _translate("MainWindow", "Tool", None))
		self.f_subtype.setItemText(33, _translate("MainWindow", "Toy", None))
		self.f_subtype.setItemText(34, _translate("MainWindow", "Weapon", None))
		self.label_5.setToolTip(_translate("MainWindow", "Qshot will use default path if no root folder or master file is entered", None))
		self.label_5.setStatusTip(_translate("MainWindow", "Qshot will use default path if no root folder or master file is entered", None))
		self.label_5.setText(_translate("MainWindow", "Root Folder", None))
		self.f_path_root.setToolTip(_translate("MainWindow", "Qshot will use default path if no root folder or master file is entered", None))
		self.f_path_root.setStatusTip(_translate("MainWindow", "Qshot will use default path if no root folder or master file is entered", None))
		self.label_16.setToolTip(_translate("MainWindow", "Qshot will use default path if no root folder or master file is entered", None))
		self.label_16.setStatusTip(_translate("MainWindow", "Qshot will use default path if no root folder or master file is entered", None))
		self.label_16.setText(_translate("MainWindow", "Master File", None))
		self.f_path_ref.setToolTip(_translate("MainWindow", "Qshot will use default path if no root folder or master file is entered", None))
		self.f_path_ref.setStatusTip(_translate("MainWindow", "Qshot will use default path if no root folder or master file is entered", None))
		self.label_7.setText(_translate("MainWindow", "Drag and drop the main Maya asset file or the asset\'s\n"
"root folder - and/or thumbnail images into this window\n"
"to autofill most fields.\n"
"\n"
"Separate asset names with commas to create multiple\n"
"assets at the same time.\n"
"", None))
		self.testButton.setText(_translate("MainWindow", "Test", None))
		self.clearButton.setText(_translate("MainWindow", "Clear", None))
		self.saveButton.setText(_translate("MainWindow", "Save", None))

from qshot.gui.widgets import DropThumbnail
from qshot.qt.widgets.lineEdit2 import FunkyLineEdit

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	MainWindow = QtGui.QMainWindow()

	ui = Ui_MainWindow()
	ui.setupUi(MainWindow)
	MainWindow.show()
	sys.exit(app.exec_())

