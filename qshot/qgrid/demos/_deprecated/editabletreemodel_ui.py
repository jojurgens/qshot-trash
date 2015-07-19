# -*- coding: utf-8 -*-

# Form implementation generated from reading ui file 's:\pipeline\qScripts\qScripts_current\qscripts\packages\gui\qgrid\ui\editabletreemodel.ui'
#
# Created: Thu Oct 13 23:10:58 2011
#      by: qt UI code generator 4.8.3
#
# WARNING! All changes made in this file will be lost!

from qshot.qt import QtCore, QtGui

try:
	utf = QtCore.QString.fromUtf8
except AttributeError:
	utf = lambda s: s

tr = QtGui.QApplication.translate
utf8 = QtGui.QApplication.UnicodeUTF8


class Ui_MainWindow(object):
	def setupUi(self, MainWindow):

		MainWindow.resize(573, 468)
		self.centralwidget = QtGui.QWidget(MainWindow)

		self.verticalLayout = QtGui.QVBoxLayout(self.centralwidget)


		MainWindow.setCentralWidget(self.centralwidget)

		self.menubar = QtGui.QMenuBar(MainWindow)
		self.menubar.setGeometry(QtCore.QRect(0, 0, 573, 18))

		self.actionsMenu = QtGui.QMenu(self.menubar)
		self.actionsMenu.setTearOffEnabled(True)

		self.menuDisplay = QtGui.QMenu(self.menubar)
		self.menuDisplay.setTearOffEnabled(True)

		MainWindow.setMenuBar(self.menubar)
		self.statusbar = QtGui.QStatusBar(MainWindow)

		MainWindow.setStatusBar(self.statusbar)
		self.exitAction = QtGui.QAction(MainWindow)

		self.insertRowAction = QtGui.QAction(MainWindow)
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(utf("ui/icons/webideatree--wysiwyg-tables-insert-row.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.insertRowAction.setIcon(icon)

		self.removeRowAction = QtGui.QAction(MainWindow)
		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(utf("ui/icons/webideatree--wysiwyg-tables-delete-row.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.removeRowAction.setIcon(icon1)

		self.insertColumnAction = QtGui.QAction(MainWindow)
		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(utf("ui/icons/webideatree--wysiwyg-tables-insert-col.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.insertColumnAction.setIcon(icon2)

		self.removeColumnAction = QtGui.QAction(MainWindow)
		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(utf("ui/icons/webideatree--wysiwyg-tables-delete-col.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.removeColumnAction.setIcon(icon3)

		self.insertChildAction = QtGui.QAction(MainWindow)
		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(utf("ui/icons/webideatree--wysiwyg-tables-insert-child.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.insertChildAction.setIcon(icon4)

		self.actionsMenu.addAction(self.insertRowAction)
		self.actionsMenu.addAction(self.insertColumnAction)
		self.actionsMenu.addSeparator()
		self.actionsMenu.addAction(self.removeRowAction)
		self.actionsMenu.addAction(self.removeColumnAction)
		self.actionsMenu.addSeparator()
		self.actionsMenu.addAction(self.insertChildAction)
		self.menubar.addAction(self.actionsMenu.menuAction())
		self.menubar.addAction(self.menuDisplay.menuAction())

		self.retranslateUi(MainWindow)
		QtCore.QMetaObject.connectSlotsByName(MainWindow)

	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(tr("MainWindow", "Tree Model/View", None, utf8))
		self.actionsMenu.setTitle(tr("MainWindow", "&Edit", None, utf8))
		self.menuDisplay.setTitle(tr("MainWindow", "Columns", None, utf8))
		self.exitAction.setText(tr("MainWindow", "E&xit", None, utf8))
		self.exitAction.setShortcut(tr("MainWindow", "Ctrl+Q", None, utf8))
		self.insertRowAction.setText(tr("MainWindow", "Insert Row", None, utf8))
		self.insertRowAction.setShortcut(tr("MainWindow", "Ctrl+I, R", None, utf8))
		self.removeRowAction.setText(tr("MainWindow", "Remove Row", None, utf8))
		self.removeRowAction.setShortcut(tr("MainWindow", "Ctrl+R, R", None, utf8))
		self.insertColumnAction.setText(tr("MainWindow", "Insert Column", None, utf8))
		self.insertColumnAction.setShortcut(tr("MainWindow", "Ctrl+I, C", None, utf8))
		self.removeColumnAction.setText(tr("MainWindow", "Remove Column", None, utf8))
		self.removeColumnAction.setShortcut(tr("MainWindow", "Ctrl+R, C", None, utf8))
		self.insertChildAction.setText(tr("MainWindow", "Insert Child", None, utf8))
		self.insertChildAction.setShortcut(tr("MainWindow", "Ctrl+N", None, utf8))

import editabletreemodel_rc

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	MainWindow = QtGui.QMainWindow()
	ui = Ui_MainWindow()
	ui.setupUi(MainWindow)
	MainWindow.show()
	sys.exit(app.exec_())

