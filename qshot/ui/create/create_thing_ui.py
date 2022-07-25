
from qshot.qt import QtCore, QtGui
from qshot.qsix import unicode
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_MainWindow(object):
	def setupUi(self, MainWindow):
		MainWindow.setObjectName(_fromUtf8("MainWindow"))

		self.centralwidget = QtGui.QWidget(MainWindow)
		self.centralwidget.setObjectName(_fromUtf8("centralwidget"))

		self.verticalLayout = QtGui.QVBoxLayout(self.centralwidget)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.widget = QtGui.QWidget(self.centralwidget)
		self.widget.setObjectName(_fromUtf8("widget"))

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.widget)
		self.verticalLayout_2.setMargin(0)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.label_title = QtGui.QLabel(self.widget)
		font = QtGui.QFont()
		font.setPointSize(14)
		font.setWeight(75)
		font.setBold(True)
		self.label_title.setFont(font)
		self.label_title.setStyleSheet(_fromUtf8("font-size:18p"))
		self.label_title.setObjectName(_fromUtf8("label_title"))

		self.verticalLayout_2.addWidget(self.label_title)
		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.label_name = QtGui.QLabel(self.widget)
		self.label_name.setMinimumSize(QtCore.QSize(60, 0))
		self.label_name.setMaximumSize(QtCore.QSize(60, 16777215))
		self.label_name.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_name.setObjectName(_fromUtf8("label_name"))

		self.horizontalLayout.addWidget(self.label_name)
		self.f_code = QtGui.QLineEdit(self.widget)
		self.f_code.setObjectName(_fromUtf8("f_code"))

		self.horizontalLayout.addWidget(self.f_code)
		self.verticalLayout_2.addLayout(self.horizontalLayout)
		self.line = QtGui.QFrame(self.widget)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))

		self.verticalLayout_2.addWidget(self.line)
		spacerItem = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem)
		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		spacerItem1 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_5.addItem(spacerItem1)
		self.clearButton = QtGui.QPushButton(self.widget)
		self.clearButton.setObjectName(_fromUtf8("clearButton"))

		self.horizontalLayout_5.addWidget(self.clearButton)
		self.saveButton = QtGui.QPushButton(self.widget)
		self.saveButton.setObjectName(_fromUtf8("saveButton"))

		self.horizontalLayout_5.addWidget(self.saveButton)
		self.verticalLayout_2.addLayout(self.horizontalLayout_5)
		self.verticalLayout.addWidget(self.widget)
		MainWindow.setCentralWidget(self.centralwidget)
		self.menubar = QtGui.QMenuBar(MainWindow)
		self.menubar.setGeometry(QtCore.QRect(0, 0, 203, 21))
		self.menubar.setObjectName(_fromUtf8("menubar"))

		MainWindow.setMenuBar(self.menubar)
		self.statusbar = QtGui.QStatusBar(MainWindow)
		self.statusbar.setObjectName(_fromUtf8("statusbar"))

		MainWindow.setStatusBar(self.statusbar)

		self.retranslateUi(MainWindow)
		QtCore.QMetaObject.connectSlotsByName(MainWindow)

	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(QtGui.QApplication.translate("MainWindow", "MainWindow", None, QtGui.QApplication.UnicodeUTF8))
		self.label_title.setText(QtGui.QApplication.translate("MainWindow", "Create Thing", None, QtGui.QApplication.UnicodeUTF8))
		self.label_name.setToolTip(QtGui.QApplication.translate("MainWindow", "Add multiple names, separated by comma, to add several assets at once", None, QtGui.QApplication.UnicodeUTF8))
		self.label_name.setStatusTip(QtGui.QApplication.translate("MainWindow", "Add multiple names, separated by comma, to add several assets at once", None, QtGui.QApplication.UnicodeUTF8))
		self.label_name.setText(QtGui.QApplication.translate("MainWindow", "Name", None, QtGui.QApplication.UnicodeUTF8))
		self.f_code.setToolTip(QtGui.QApplication.translate("MainWindow", "Add multiple names, separated by comma, to add several assets at once", None, QtGui.QApplication.UnicodeUTF8))
		self.f_code.setStatusTip(QtGui.QApplication.translate("MainWindow", "Add multiple names, separated by comma, to add several assets at once", None, QtGui.QApplication.UnicodeUTF8))
		self.clearButton.setText(QtGui.QApplication.translate("MainWindow", "Clear", None, QtGui.QApplication.UnicodeUTF8))
		self.saveButton.setText(QtGui.QApplication.translate("MainWindow", "Save", None, QtGui.QApplication.UnicodeUTF8))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	MainWindow = QtGui.QMainWindow()
	ui = Ui_MainWindow()
	ui.setupUi(MainWindow)
	MainWindow.show()
	sys.exit(app.exec_())

