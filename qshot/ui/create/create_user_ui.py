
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

		MainWindow.setDocumentMode(False)
		self.centralwidget = QtGui.QWidget(MainWindow)
		self.centralwidget.setObjectName(_fromUtf8("centralwidget"))

		self.verticalLayout = QtGui.QVBoxLayout(self.centralwidget)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.formLayout = QtGui.QFormLayout()
		self.formLayout.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout.setObjectName(_fromUtf8("formLayout"))

		self.label_firstname = QtGui.QLabel(self.centralwidget)
		self.label_firstname.setMinimumSize(QtCore.QSize(62, 0))
		self.label_firstname.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_firstname.setObjectName(_fromUtf8("label_firstname"))

		self.formLayout.setWidget(0, QtGui.QFormLayout.LabelRole, self.label_firstname)
		self.field_firstname = QtGui.QLineEdit(self.centralwidget)
		self.field_firstname.setObjectName(_fromUtf8("field_firstname"))

		self.formLayout.setWidget(0, QtGui.QFormLayout.FieldRole, self.field_firstname)
		self.label_lastname = QtGui.QLabel(self.centralwidget)
		self.label_lastname.setMinimumSize(QtCore.QSize(62, 0))
		self.label_lastname.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_lastname.setObjectName(_fromUtf8("label_lastname"))

		self.formLayout.setWidget(1, QtGui.QFormLayout.LabelRole, self.label_lastname)
		self.field_lastname = QtGui.QLineEdit(self.centralwidget)
		self.field_lastname.setObjectName(_fromUtf8("field_lastname"))

		self.formLayout.setWidget(1, QtGui.QFormLayout.FieldRole, self.field_lastname)
		self.label_working = QtGui.QLabel(self.centralwidget)
		self.label_working.setMinimumSize(QtCore.QSize(62, 0))
		self.label_working.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_working.setObjectName(_fromUtf8("label_working"))

		self.formLayout.setWidget(2, QtGui.QFormLayout.LabelRole, self.label_working)
		self.field_working = QtGui.QCheckBox(self.centralwidget)
		self.field_working.setChecked(True)
		self.field_working.setObjectName(_fromUtf8("field_working"))

		self.formLayout.setWidget(2, QtGui.QFormLayout.FieldRole, self.field_working)
		self.label_location = QtGui.QLabel(self.centralwidget)
		self.label_location.setMinimumSize(QtCore.QSize(62, 0))
		self.label_location.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_location.setObjectName(_fromUtf8("label_location"))

		self.formLayout.setWidget(4, QtGui.QFormLayout.LabelRole, self.label_location)
		self.field_location = QtGui.QComboBox(self.centralwidget)
		self.field_location.setObjectName(_fromUtf8("field_location"))

		self.field_location.addItem(_fromUtf8(""))
		self.field_location.setItemText(0, _fromUtf8(""))
		self.field_location.addItem(_fromUtf8(""))
		self.field_location.addItem(_fromUtf8(""))
		self.field_location.addItem(_fromUtf8(""))
		self.formLayout.setWidget(4, QtGui.QFormLayout.FieldRole, self.field_location)
		self.label_email = QtGui.QLabel(self.centralwidget)
		self.label_email.setMinimumSize(QtCore.QSize(62, 0))
		self.label_email.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_email.setObjectName(_fromUtf8("label_email"))

		self.formLayout.setWidget(5, QtGui.QFormLayout.LabelRole, self.label_email)
		self.field_email = QtGui.QLineEdit(self.centralwidget)
		self.field_email.setObjectName(_fromUtf8("field_email"))

		self.formLayout.setWidget(5, QtGui.QFormLayout.FieldRole, self.field_email)
		self.field_email_private = QtGui.QLabel(self.centralwidget)
		self.field_email_private.setMinimumSize(QtCore.QSize(62, 0))
		self.field_email_private.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.field_email_private.setObjectName(_fromUtf8("field_email_private"))

		self.formLayout.setWidget(6, QtGui.QFormLayout.LabelRole, self.field_email_private)
		self.label_email_private = QtGui.QLineEdit(self.centralwidget)
		self.label_email_private.setObjectName(_fromUtf8("label_email_private"))

		self.formLayout.setWidget(6, QtGui.QFormLayout.FieldRole, self.label_email_private)
		self.label_phone = QtGui.QLabel(self.centralwidget)
		self.label_phone.setMinimumSize(QtCore.QSize(62, 0))
		self.label_phone.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_phone.setObjectName(_fromUtf8("label_phone"))

		self.formLayout.setWidget(7, QtGui.QFormLayout.LabelRole, self.label_phone)
		self.field_phone = QtGui.QLineEdit(self.centralwidget)
		self.field_phone.setObjectName(_fromUtf8("field_phone"))

		self.formLayout.setWidget(7, QtGui.QFormLayout.FieldRole, self.field_phone)
		self.label_info = QtGui.QLabel(self.centralwidget)
		self.label_info.setMinimumSize(QtCore.QSize(62, 0))
		self.label_info.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_info.setObjectName(_fromUtf8("label_info"))

		self.formLayout.setWidget(8, QtGui.QFormLayout.LabelRole, self.label_info)
		self.field_info = QtGui.QLineEdit(self.centralwidget)
		self.field_info.setObjectName(_fromUtf8("field_info"))

		self.formLayout.setWidget(8, QtGui.QFormLayout.FieldRole, self.field_info)
		self.label_assign_tasks = QtGui.QLabel(self.centralwidget)
		self.label_assign_tasks.setObjectName(_fromUtf8("label_assign_tasks"))

		self.formLayout.setWidget(3, QtGui.QFormLayout.LabelRole, self.label_assign_tasks)
		self.field_assign_tasks = QtGui.QCheckBox(self.centralwidget)
		self.field_assign_tasks.setChecked(True)
		self.field_assign_tasks.setObjectName(_fromUtf8("field_assign_tasks"))

		self.formLayout.setWidget(3, QtGui.QFormLayout.FieldRole, self.field_assign_tasks)
		self.verticalLayout.addLayout(self.formLayout)
		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.clearButton = QtGui.QPushButton(self.centralwidget)
		self.clearButton.setMinimumSize(QtCore.QSize(0, 25))
		self.clearButton.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 5px;\n"
"	font-weight: bold;\n"
"    background: rgb(100,100,100);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::checked {\n"
"    background: red;\n"
"	color: white;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.clearButton.setObjectName(_fromUtf8("clearButton"))

		self.horizontalLayout.addWidget(self.clearButton)
		self.cancelButton = QtGui.QPushButton(self.centralwidget)
		self.cancelButton.setMinimumSize(QtCore.QSize(0, 25))
		self.cancelButton.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 5px;\n"
"	font-weight: bold;\n"
"    background: rgb(100,100,100);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::checked {\n"
"    background: red;\n"
"	color: white;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.cancelButton.setObjectName(_fromUtf8("cancelButton"))

		self.horizontalLayout.addWidget(self.cancelButton)
		self.saveButton = QtGui.QPushButton(self.centralwidget)
		self.saveButton.setMinimumSize(QtCore.QSize(0, 25))
		self.saveButton.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 5px;\n"
"	font-weight: bold;\n"
"    background: #4479BA;\n"
"    color:  white;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.saveButton.setAutoDefault(True)
		self.saveButton.setDefault(True)
		self.saveButton.setObjectName(_fromUtf8("saveButton"))

		self.horizontalLayout.addWidget(self.saveButton)
		self.verticalLayout.addLayout(self.horizontalLayout)
		MainWindow.setCentralWidget(self.centralwidget)

		self.retranslateUi(MainWindow)
		self.field_location.setCurrentIndex(0)
		QtCore.QMetaObject.connectSlotsByName(MainWindow)

	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(_translate("MainWindow", "MainWindow", None))
		self.label_firstname.setText(_translate("MainWindow", "First Name", None))
		self.label_lastname.setText(_translate("MainWindow", "Last Name", None))
		self.label_working.setText(_translate("MainWindow", "Working", None))
		self.label_location.setText(_translate("MainWindow", "Location", None))
		self.field_location.setItemText(1, _translate("MainWindow", "Oslo", None))
		self.field_location.setItemText(2, _translate("MainWindow", "Kristiansand", None))
		self.field_location.setItemText(3, _translate("MainWindow", "External", None))
		self.label_email.setText(_translate("MainWindow", "Email", None))
		self.field_email_private.setText(_translate("MainWindow", "Private Email", None))
		self.label_phone.setText(_translate("MainWindow", "Phone", None))
		self.label_info.setText(_translate("MainWindow", "Info", None))
		self.label_assign_tasks.setText(_translate("MainWindow", "Assign Tasks", None))
		self.clearButton.setText(_translate("MainWindow", "Clear", None))
		self.cancelButton.setText(_translate("MainWindow", "Cancel", None))
		self.saveButton.setText(_translate("MainWindow", "Save", None))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	MainWindow = QtGui.QMainWindow()
	ui = Ui_MainWindow()
	ui.setupUi(MainWindow)
	MainWindow.show()
	sys.exit(app.exec_())

