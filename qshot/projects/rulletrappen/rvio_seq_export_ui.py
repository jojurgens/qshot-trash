
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_MainWindow(object):
	def setupUi(self, MainWindow):
		MainWindow.setObjectName(_fromUtf8("MainWindow"))

		MainWindow.setDocumentMode(False)
		self.centralwidget = QtGui.QWidget(MainWindow)
		self.centralwidget.setObjectName(_fromUtf8("centralwidget"))

		self.verticalLayout = QtGui.QVBoxLayout(self.centralwidget)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.listWidget = QtGui.QListWidget(self.centralwidget)
		self.listWidget.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
		self.listWidget.setObjectName(_fromUtf8("listWidget"))

		QtGui.QListWidgetItem(self.listWidget)
		QtGui.QListWidgetItem(self.listWidget)
		QtGui.QListWidgetItem(self.listWidget)
		QtGui.QListWidgetItem(self.listWidget)
		QtGui.QListWidgetItem(self.listWidget)
		QtGui.QListWidgetItem(self.listWidget)
		self.verticalLayout.addWidget(self.listWidget)
		self.pushButton = QtGui.QPushButton(self.centralwidget)
		self.pushButton.setObjectName(_fromUtf8("pushButton"))

		self.verticalLayout.addWidget(self.pushButton)
		MainWindow.setCentralWidget(self.centralwidget)
		self.menubar = QtGui.QMenuBar(MainWindow)
		self.menubar.setGeometry(QtCore.QRect(0, 0, 167, 21))
		self.menubar.setObjectName(_fromUtf8("menubar"))

		MainWindow.setMenuBar(self.menubar)

		self.retranslateUi(MainWindow)
		QtCore.QMetaObject.connectSlotsByName(MainWindow)

	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(QtGui.QApplication.translate("MainWindow", "Rvio Export", None, QtGui.QApplication.UnicodeUTF8))
		__sortingEnabled = self.listWidget.isSortingEnabled()
		self.listWidget.setSortingEnabled(False)
		self.listWidget.item(0).setText(QtGui.QApplication.translate("MainWindow", "q001.0", None, QtGui.QApplication.UnicodeUTF8))
		self.listWidget.item(1).setText(QtGui.QApplication.translate("MainWindow", "q002.0", None, QtGui.QApplication.UnicodeUTF8))
		self.listWidget.item(2).setText(QtGui.QApplication.translate("MainWindow", "q003.0", None, QtGui.QApplication.UnicodeUTF8))
		self.listWidget.item(3).setText(QtGui.QApplication.translate("MainWindow", "q004.0", None, QtGui.QApplication.UnicodeUTF8))
		self.listWidget.item(4).setText(QtGui.QApplication.translate("MainWindow", "q005.0", None, QtGui.QApplication.UnicodeUTF8))
		self.listWidget.item(5).setText(QtGui.QApplication.translate("MainWindow", "q006.0", None, QtGui.QApplication.UnicodeUTF8))
		self.listWidget.setSortingEnabled(__sortingEnabled)
		self.pushButton.setText(QtGui.QApplication.translate("MainWindow", "Submit to Qube", None, QtGui.QApplication.UnicodeUTF8))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	MainWindow = QtGui.QMainWindow()
	ui = Ui_MainWindow()
	ui.setupUi(MainWindow)
	MainWindow.show()
	sys.exit(app.exec_())

