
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

		self.verticalLayout_3 = QtGui.QVBoxLayout(self.centralwidget)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.widget = QtGui.QWidget(self.centralwidget)
		self.widget.setMinimumSize(QtCore.QSize(0, 0))
		self.widget.setMaximumSize(QtCore.QSize(16777215, 57))
		self.widget.setObjectName(_fromUtf8("widget"))

		self.verticalLayout = QtGui.QVBoxLayout(self.widget)
		self.verticalLayout.setContentsMargins(0, -1, 0, -1)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.label = QtGui.QLabel(self.widget)
		font = QtGui.QFont()
		font.setWeight(75)
		font.setBold(True)
		self.label.setFont(font)
		self.label.setObjectName(_fromUtf8("label"))

		self.verticalLayout.addWidget(self.label)
		self.f_what = QtGui.QLineEdit(self.widget)
		self.f_what.setMinimumSize(QtCore.QSize(0, 0))
		self.f_what.setObjectName(_fromUtf8("f_what"))

		self.verticalLayout.addWidget(self.f_what)
		self.verticalLayout_3.addWidget(self.widget)
		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.label_2 = QtGui.QLabel(self.centralwidget)
		font = QtGui.QFont()
		font.setWeight(75)
		font.setBold(True)
		self.label_2.setFont(font)
		self.label_2.setObjectName(_fromUtf8("label_2"))

		self.verticalLayout_2.addWidget(self.label_2)
		self.f_where = QtGui.QPlainTextEdit(self.centralwidget)
		self.f_where.setTabChangesFocus(True)
		self.f_where.setObjectName(_fromUtf8("f_where"))

		self.verticalLayout_2.addWidget(self.f_where)
		self.verticalLayout_3.addLayout(self.verticalLayout_2)
		self.sendButton = QtGui.QPushButton(self.centralwidget)
		self.sendButton.setMinimumSize(QtCore.QSize(0, 30))
		self.sendButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.sendButton.setObjectName(_fromUtf8("sendButton"))

		self.verticalLayout_3.addWidget(self.sendButton)
		MainWindow.setCentralWidget(self.centralwidget)
		self.menubar = QtGui.QMenuBar(MainWindow)
		self.menubar.setGeometry(QtCore.QRect(0, 0, 418, 21))
		self.menubar.setObjectName(_fromUtf8("menubar"))

		MainWindow.setMenuBar(self.menubar)
		self.statusbar = QtGui.QStatusBar(MainWindow)
		self.statusbar.setObjectName(_fromUtf8("statusbar"))

		MainWindow.setStatusBar(self.statusbar)

		self.retranslateUi(MainWindow)
		QtCore.QMetaObject.connectSlotsByName(MainWindow)
		MainWindow.setTabOrder(self.f_what, self.f_where)
		MainWindow.setTabOrder(self.f_where, self.sendButton)

	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(QtGui.QApplication.translate("MainWindow", "Bug Report", None, QtGui.QApplication.UnicodeUTF8))
		self.label.setText(QtGui.QApplication.translate("MainWindow", "Summary", None, QtGui.QApplication.UnicodeUTF8))
		self.f_what.setToolTip(QtGui.QApplication.translate("MainWindow", "Please provide a short description of the problem", None, QtGui.QApplication.UnicodeUTF8))
		self.label_2.setText(QtGui.QApplication.translate("MainWindow", "Description", None, QtGui.QApplication.UnicodeUTF8))
		self.f_where.setToolTip(QtGui.QApplication.translate("MainWindow", "If you were using Qshot, try to remember which project and what page (ie Asset list, Tasks, etc) you were on. If this error occurred in Maya or Nuke, try to include the full error text from the script editor.", None, QtGui.QApplication.UnicodeUTF8))
		self.sendButton.setText(QtGui.QApplication.translate("MainWindow", "Send", None, QtGui.QApplication.UnicodeUTF8))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	MainWindow = QtGui.QMainWindow()
	ui = Ui_MainWindow()
	ui.setupUi(MainWindow)
	MainWindow.show()
	sys.exit(app.exec_())

