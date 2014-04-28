# -*- coding: utf-8 -*-

# Form implementation generated from reading ui file 'mail.ui'
#
# Created: Mon Mar 11 23:36:33 2013
#      by: PyQt4 UI code generator 4.8.3
#
# WARNING! All changes made in this file will be lost!

from PyQt4 import QtCore, QtGui

try:
	utf = QtCore.QString.fromUtf8
except AttributeError:
	utf = lambda s: s

tr = QtGui.QApplication.translate
utf8 = QtGui.QApplication.UnicodeUTF8


class Ui_MainWindow(object):
	def setupUi(self, MainWindow):

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(utf("icons/mail.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		MainWindow.setWindowIcon(icon)
		self.centralwidget = QtGui.QWidget(MainWindow)

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.centralwidget)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()

		self.toLabel = QtGui.QLabel(self.centralwidget)
		self.toLabel.setMinimumSize(QtCore.QSize(50, 0))
		self.toLabel.setMaximumSize(QtCore.QSize(50, 16777215))

		self.horizontalLayout_2.addWidget(self.toLabel)
		self.field_to = QtGui.QComboBox(self.centralwidget)

		self.horizontalLayout_2.addWidget(self.field_to)
		self.verticalLayout_2.addLayout(self.horizontalLayout_2)
		self.horizontalLayout_3 = QtGui.QHBoxLayout()

		self.fromLabel = QtGui.QLabel(self.centralwidget)
		self.fromLabel.setMaximumSize(QtCore.QSize(50, 16777215))

		self.horizontalLayout_3.addWidget(self.fromLabel)
		self.field_from = QtGui.QComboBox(self.centralwidget)

		self.horizontalLayout_3.addWidget(self.field_from)
		self.verticalLayout_2.addLayout(self.horizontalLayout_3)
		self.horizontalLayout_4 = QtGui.QHBoxLayout()

		self.subjectLabel = QtGui.QLabel(self.centralwidget)
		self.subjectLabel.setMinimumSize(QtCore.QSize(50, 0))
		self.subjectLabel.setMaximumSize(QtCore.QSize(50, 16777215))

		self.horizontalLayout_4.addWidget(self.subjectLabel)
		self.field_subject = QtGui.QLineEdit(self.centralwidget)

		self.horizontalLayout_4.addWidget(self.field_subject)
		self.verticalLayout_2.addLayout(self.horizontalLayout_4)
		self.horizontalLayout_5 = QtGui.QHBoxLayout()

		self.ccLabel = QtGui.QLabel(self.centralwidget)
		self.ccLabel.setMinimumSize(QtCore.QSize(50, 0))
		self.ccLabel.setMaximumSize(QtCore.QSize(50, 16777215))

		self.horizontalLayout_5.addWidget(self.ccLabel)
		self.field_cc = QtGui.QLineEdit(self.centralwidget)

		self.horizontalLayout_5.addWidget(self.field_cc)
		self.verticalLayout_2.addLayout(self.horizontalLayout_5)
		self.horizontalLayout = QtGui.QHBoxLayout()

		self.verticalLayout = QtGui.QVBoxLayout()

		self.label = QtGui.QLabel(self.centralwidget)
		self.label.setMinimumSize(QtCore.QSize(50, 0))

		self.verticalLayout.addWidget(self.label)
		spacerItem = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem)
		self.horizontalLayout.addLayout(self.verticalLayout)
		self.field_message = QtGui.QPlainTextEdit(self.centralwidget)

		self.horizontalLayout.addWidget(self.field_message)
		self.verticalLayout_2.addLayout(self.horizontalLayout)
		self.sendButton = QtGui.QPushButton(self.centralwidget)

		self.verticalLayout_2.addWidget(self.sendButton)
		MainWindow.setCentralWidget(self.centralwidget)
		self.menubar = QtGui.QMenuBar(MainWindow)
		self.menubar.setGeometry(QtCore.QRect(0, 0, 615, 21))

		MainWindow.setMenuBar(self.menubar)
		self.statusbar = QtGui.QStatusBar(MainWindow)

		MainWindow.setStatusBar(self.statusbar)

		self.retranslateUi(MainWindow)
		QtCore.QMetaObject.connectSlotsByName(MainWindow)

	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(tr("MainWindow", "qShot Message", None, utf8))
		self.toLabel.setText(tr("MainWindow", "To:", None, utf8))
		self.fromLabel.setText(tr("MainWindow", "From", None, utf8))
		self.subjectLabel.setText(tr("MainWindow", "Subject:", None, utf8))
		self.field_subject.setText(tr("MainWindow", "pelle2: q001.0_s001.0", None, utf8))
		self.ccLabel.setText(tr("MainWindow", "Cc:", None, utf8))
		self.field_cc.setPlaceholderText(tr("MainWindow", "xxx@qvisten.no, yyy@qvisten.no", None, utf8))
		self.label.setText(tr("MainWindow", "Message:", None, utf8))
		self.sendButton.setText(tr("MainWindow", "Send", None, utf8))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	app.setStyle("Plastique")
	MainWindow = QtGui.QMainWindow()
	ui = Ui_MainWindow()
	ui.setupUi(MainWindow)
	MainWindow.show()
	sys.exit(app.exec_())

