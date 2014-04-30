# -*- coding: utf-8 -*-

# Form implementation generated from reading ui file 'create_user.ui'
#
# Created: Sun Jan 06 16:48:50 2013
#      by: PyQt4 UI code generator 4.8.3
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

		self.centralwidget = QtGui.QWidget(MainWindow)

		self.verticalLayout = QtGui.QVBoxLayout(self.centralwidget)

		self.formLayout = QtGui.QFormLayout()
		self.formLayout.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout.setLabelAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)

		self.label1 = QtGui.QLabel(self.centralwidget)

		self.formLayout.setWidget(0, QtGui.QFormLayout.LabelRole, self.label1)
		self.field_firstname = QtGui.QLineEdit(self.centralwidget)

		self.formLayout.setWidget(0, QtGui.QFormLayout.FieldRole, self.field_firstname)
		self.label_3 = QtGui.QLabel(self.centralwidget)

		self.formLayout.setWidget(1, QtGui.QFormLayout.LabelRole, self.label_3)
		self.field_lastname = QtGui.QLineEdit(self.centralwidget)

		self.formLayout.setWidget(1, QtGui.QFormLayout.FieldRole, self.field_lastname)
		self.label_6 = QtGui.QLabel(self.centralwidget)

		self.formLayout.setWidget(2, QtGui.QFormLayout.LabelRole, self.label_6)
		self.field_working = QtGui.QCheckBox(self.centralwidget)
		self.field_working.setChecked(True)

		self.formLayout.setWidget(2, QtGui.QFormLayout.FieldRole, self.field_working)
		#self.field_login = QtGui.QLineEdit(self.centralwidget)

		#self.formLayout.setWidget(3, QtGui.QFormLayout.FieldRole, self.field_login)
		self.label_2 = QtGui.QLabel(self.centralwidget)

		self.formLayout.setWidget(5, QtGui.QFormLayout.LabelRole, self.label_2)
		self.field_email = QtGui.QLineEdit(self.centralwidget)

		self.formLayout.setWidget(5, QtGui.QFormLayout.FieldRole, self.field_email)
		self.label = QtGui.QLabel(self.centralwidget)

		self.formLayout.setWidget(6, QtGui.QFormLayout.LabelRole, self.label)
		self.field_email_private = QtGui.QLineEdit(self.centralwidget)

		self.formLayout.setWidget(6, QtGui.QFormLayout.FieldRole, self.field_email_private)
		self.label_5 = QtGui.QLabel(self.centralwidget)

		self.formLayout.setWidget(3, QtGui.QFormLayout.LabelRole, self.label_5)
		self.label_4 = QtGui.QLabel(self.centralwidget)

		self.formLayout.setWidget(4, QtGui.QFormLayout.LabelRole, self.label_4)
		self.field_phone = QtGui.QLineEdit(self.centralwidget)

		self.formLayout.setWidget(4, QtGui.QFormLayout.FieldRole, self.field_phone)
		self.verticalLayout.addLayout(self.formLayout)
		spacerItem = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem)


		self.db_id = QtGui.QLabel('')
		self.verticalLayout.addWidget(self.db_id)

		self.horizontalLayout = QtGui.QHBoxLayout()

		spacerItem1 = QtGui.QSpacerItem(24, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem1)
		self.testButton = QtGui.QPushButton(self.centralwidget)

		self.horizontalLayout.addWidget(self.testButton)
		self.clearButton = QtGui.QPushButton(self.centralwidget)

		self.horizontalLayout.addWidget(self.clearButton)
		self.saveButton = QtGui.QPushButton(self.centralwidget)

		self.horizontalLayout.addWidget(self.saveButton)
		self.verticalLayout.addLayout(self.horizontalLayout)
		MainWindow.setCentralWidget(self.centralwidget)
		self.menubar = QtGui.QMenuBar(MainWindow)
		self.menubar.setGeometry(QtCore.QRect(0, 0, 382, 21))

		MainWindow.setMenuBar(self.menubar)
		self.statusbar = QtGui.QStatusBar(MainWindow)

		MainWindow.setStatusBar(self.statusbar)

		self.retranslateUi(MainWindow)
		QtCore.QMetaObject.connectSlotsByName(MainWindow)
		MainWindow.setTabOrder(self.field_firstname, self.field_lastname)
		MainWindow.setTabOrder(self.field_lastname, self.field_working)
		MainWindow.setTabOrder(self.field_working, self.field_phone)
		#MainWindow.setTabOrder(self.field_login, self.field_phone)
		MainWindow.setTabOrder(self.field_phone, self.field_email)
		MainWindow.setTabOrder(self.field_email, self.field_email_private)
		MainWindow.setTabOrder(self.field_email_private, self.saveButton)

	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(tr("MainWindow", "Create User", None, utf8))
		self.label1.setToolTip(tr("MainWindow", "ÆØÅ not allowed", None, utf8))
		self.label1.setStatusTip(tr("MainWindow", "ÆØÅ not allowed", None, utf8))
		self.label1.setText(tr("MainWindow", "First Name", None, utf8))
		self.field_firstname.setToolTip(tr("MainWindow", "ÆØÅ not allowed", None, utf8))
		self.field_firstname.setStatusTip(tr("MainWindow", "ÆØÅ not allowed", None, utf8))
		self.label_3.setToolTip(tr("MainWindow", "ÆØÅ not allowed", None, utf8))
		self.label_3.setStatusTip(tr("MainWindow", "ÆØÅ not allowed", None, utf8))
		self.label_3.setText(tr("MainWindow", "Last Name", None, utf8))
		self.field_lastname.setToolTip(tr("MainWindow", "ÆØÅ not allowed", None, utf8))
		self.field_lastname.setStatusTip(tr("MainWindow", "ÆØÅ not allowed", None, utf8))
		self.label_6.setToolTip(tr("MainWindow", "Currently employed", None, utf8))
		self.label_6.setStatusTip(tr("MainWindow", "Currently employed", None, utf8))
		self.label_6.setText(tr("MainWindow", "Working", None, utf8))
		self.field_working.setToolTip(tr("MainWindow", "Currently employed", None, utf8))
		self.field_working.setStatusTip(tr("MainWindow", "Currently employed", None, utf8))
		#self.field_login.setToolTip(tr("MainWindow", "Windows login name", None, utf8))
		#self.field_login.setStatusTip(tr("MainWindow", "Windows login name", None, utf8))
		self.label_2.setText(tr("MainWindow", "Email Work", None, utf8))
		self.label.setText(tr("MainWindow", "Email Private", None, utf8))
		self.label_5.setToolTip(tr("MainWindow", "Windows login name", None, utf8))
		self.label_5.setStatusTip(tr("MainWindow", "Windows login name", None, utf8))
		self.label_5.setText(tr("MainWindow", "Windows Login", None, utf8))
		self.label_4.setText(tr("MainWindow", "Phone", None, utf8))
		self.testButton.setText(tr("MainWindow", "test", None, utf8))
		self.clearButton.setText(tr("MainWindow", "Clear", None, utf8))
		self.saveButton.setText(tr("MainWindow", "Save", None, utf8))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	app.setStyle("Plastique")
	MainWindow = QtGui.QMainWindow()
	ui = Ui_MainWindow()
	ui.setupUi(MainWindow)
	MainWindow.show()
	sys.exit(app.exec_())

