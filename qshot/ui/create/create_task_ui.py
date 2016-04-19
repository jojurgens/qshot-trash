
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
_translate = tr
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_MainWindow(object):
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
		self.verticalLayout_2.setMargin(0)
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
		self.f_code = QtGui.QLineEdit(self.widget)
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
		self.f_type.setMinimumSize(QtCore.QSize(0, 0))
		self.f_type.setMaximumSize(QtCore.QSize(16777215, 16777215))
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
		self.f_type.addItem(_fromUtf8(""))
		self.horizontalLayout_2.addWidget(self.f_type)
		self.verticalLayout_2.addLayout(self.horizontalLayout_2)
		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.label_4 = QtGui.QLabel(self.widget)
		self.label_4.setMinimumSize(QtCore.QSize(60, 0))
		self.label_4.setMaximumSize(QtCore.QSize(60, 16777215))
		self.label_4.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_4.setObjectName(_fromUtf8("label_4"))

		self.horizontalLayout_3.addWidget(self.label_4)
		self.dateEdit = QtGui.QDateEdit(self.widget)
		self.dateEdit.setDate(QtCore.QDate(2016, 1, 1))
		self.dateEdit.setCalendarPopup(True)
		self.dateEdit.setObjectName(_fromUtf8("dateEdit"))

		self.horizontalLayout_3.addWidget(self.dateEdit)
		spacerItem2 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_3.addItem(spacerItem2)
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
		self.f_path_root = QtGui.QLineEdit(self.widget)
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
		self.f_path_ref = QtGui.QLineEdit(self.widget)
		self.f_path_ref.setObjectName(_fromUtf8("f_path_ref"))

		self.horizontalLayout_7.addWidget(self.f_path_ref)
		self.verticalLayout_2.addLayout(self.horizontalLayout_7)
		spacerItem3 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem3)
		self.plainTextEdit = QtGui.QPlainTextEdit(self.widget)
		self.plainTextEdit.setStyleSheet(_fromUtf8("color:lightgrey"))
		self.plainTextEdit.setFrameShape(QtGui.QFrame.NoFrame)
		self.plainTextEdit.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.plainTextEdit.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.plainTextEdit.setReadOnly(True)
		self.plainTextEdit.setObjectName(_fromUtf8("plainTextEdit"))

		self.verticalLayout_2.addWidget(self.plainTextEdit)
		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		spacerItem4 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_5.addItem(spacerItem4)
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
		self.menubar.setGeometry(QtCore.QRect(0, 0, 289, 21))
		self.menubar.setObjectName(_fromUtf8("menubar"))

		MainWindow.setMenuBar(self.menubar)
		self.statusbar = QtGui.QStatusBar(MainWindow)
		self.statusbar.setObjectName(_fromUtf8("statusbar"))

		MainWindow.setStatusBar(self.statusbar)

		self.retranslateUi(MainWindow)
		QtCore.QMetaObject.connectSlotsByName(MainWindow)

	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(_translate("MainWindow", "Create Task", None))
		self.label_2.setText(_translate("MainWindow", "Create Task", None))
		self.label.setToolTip(_translate("MainWindow", "Add multiple names, separated by comma, to add several assets at once", None))
		self.label.setStatusTip(_translate("MainWindow", "Add multiple names, separated by comma, to add several assets at once", None))
		self.label.setText(_translate("MainWindow", "Name", None))
		self.label_3.setText(_translate("MainWindow", "User", None))
		self.f_type.setItemText(1, _translate("MainWindow", "Olve", None))
		self.f_type.setItemText(2, _translate("MainWindow", "Randi", None))
		self.f_type.setItemText(3, _translate("MainWindow", "Sandra", None))
		self.f_type.setItemText(4, _translate("MainWindow", "Will", None))
		self.f_type.setItemText(5, _translate("MainWindow", "Mikolaj", None))
		self.f_type.setItemText(6, _translate("MainWindow", "Frode", None))
		self.f_type.setItemText(7, _translate("MainWindow", "Raymond", None))
		self.f_type.setItemText(8, _translate("MainWindow", "Jo", None))
		self.label_4.setText(_translate("MainWindow", "Deadline", None))
		self.dateEdit.setDisplayFormat(_translate("MainWindow", "MMMM d, yyyy", None))
		self.label_5.setToolTip(_translate("MainWindow", "qShot will use default path if no root folder or master file is entered", None))
		self.label_5.setStatusTip(_translate("MainWindow", "qShot will use default path if no root folder or master file is entered", None))
		self.label_5.setText(_translate("MainWindow", "x", None))
		self.label_16.setToolTip(_translate("MainWindow", "qShot will use default path if no root folder or master file is entered", None))
		self.label_16.setStatusTip(_translate("MainWindow", "qShot will use default path if no root folder or master file is entered", None))
		self.label_16.setText(_translate("MainWindow", "x", None))
		self.plainTextEdit.setPlainText(_translate("MainWindow", "Use this window for creating arbitrary tasks that are NOT linked to a specific pipeline step on a shot or asset. To create the default tasks for each entity/step, use the task columns on the Asset and Shot pages.", None))
		self.testButton.setText(_translate("MainWindow", "Test", None))
		self.clearButton.setText(_translate("MainWindow", "Clear", None))
		self.saveButton.setText(_translate("MainWindow", "Save", None))

from qshot.gui.widgets import DropThumbnail

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	MainWindow = QtGui.QMainWindow()
	ui = Ui_MainWindow()
	ui.setupUi(MainWindow)
	MainWindow.show()
	sys.exit(app.exec_())

