
from qshot.qt import QtCore, QtGui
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
		font.setPointSize(12)
		font.setWeight(75)
		font.setBold(True)
		self.label_title.setFont(font)
		self.label_title.setStyleSheet(_fromUtf8("font-size:18p"))
		self.label_title.setObjectName(_fromUtf8("label_title"))

		self.verticalLayout_2.addWidget(self.label_title)
		self.formLayout = QtGui.QFormLayout()
		self.formLayout.setObjectName(_fromUtf8("formLayout"))

		self.nameLabel = QtGui.QLabel(self.widget)
		self.nameLabel.setObjectName(_fromUtf8("nameLabel"))

		self.formLayout.setWidget(0, QtGui.QFormLayout.LabelRole, self.nameLabel)
		self.f_code = QtGui.QLineEdit(self.widget)
		self.f_code.setObjectName(_fromUtf8("f_code"))

		self.formLayout.setWidget(0, QtGui.QFormLayout.FieldRole, self.f_code)
		self.nameValue = QtGui.QLabel(self.widget)
		self.nameValue.setObjectName(_fromUtf8("nameValue"))

		self.formLayout.setWidget(2, QtGui.QFormLayout.LabelRole, self.nameValue)
		self.f_value = QtGui.QLineEdit(self.widget)
		self.f_value.setObjectName(_fromUtf8("f_value"))

		self.formLayout.setWidget(2, QtGui.QFormLayout.FieldRole, self.f_value)
		self.projectLabel = QtGui.QLabel(self.widget)
		self.projectLabel.setObjectName(_fromUtf8("projectLabel"))

		self.formLayout.setWidget(4, QtGui.QFormLayout.LabelRole, self.projectLabel)
		self.f_projectname = QtGui.QComboBox(self.widget)
		self.f_projectname.setEditable(True)
		self.f_projectname.setObjectName(_fromUtf8("f_projectname"))

		self.f_projectname.addItem(_fromUtf8(""))
		self.f_projectname.setItemText(0, _fromUtf8(""))
		self.f_projectname.addItem(_fromUtf8(""))
		self.f_projectname.addItem(_fromUtf8(""))
		self.f_projectname.addItem(_fromUtf8(""))
		self.f_projectname.addItem(_fromUtf8(""))
		self.formLayout.setWidget(4, QtGui.QFormLayout.FieldRole, self.f_projectname)
		self.categoryLabel = QtGui.QLabel(self.widget)
		self.categoryLabel.setObjectName(_fromUtf8("categoryLabel"))

		self.formLayout.setWidget(5, QtGui.QFormLayout.LabelRole, self.categoryLabel)
		self.f_category = QtGui.QLineEdit(self.widget)
		self.f_category.setObjectName(_fromUtf8("f_category"))

		self.formLayout.setWidget(5, QtGui.QFormLayout.FieldRole, self.f_category)
		self.typeLabel = QtGui.QLabel(self.widget)
		self.typeLabel.setObjectName(_fromUtf8("typeLabel"))

		self.formLayout.setWidget(3, QtGui.QFormLayout.LabelRole, self.typeLabel)
		self.f_datatype = QtGui.QComboBox(self.widget)
		self.f_datatype.setObjectName(_fromUtf8("f_datatype"))

		self.f_datatype.addItem(_fromUtf8(""))
		self.f_datatype.addItem(_fromUtf8(""))
		self.f_datatype.addItem(_fromUtf8(""))
		self.f_datatype.addItem(_fromUtf8(""))
		self.f_datatype.addItem(_fromUtf8(""))
		self.formLayout.setWidget(3, QtGui.QFormLayout.FieldRole, self.f_datatype)
		self.verticalLayout_2.addLayout(self.formLayout)
		self.line = QtGui.QFrame(self.widget)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))

		self.verticalLayout_2.addWidget(self.line)
		spacerItem = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem)
		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.clearButton = QtGui.QPushButton(self.widget)
		self.clearButton.setFocusPolicy(QtCore.Qt.NoFocus)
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

		self.horizontalLayout_5.addWidget(self.clearButton)
		self.saveButton = QtGui.QPushButton(self.widget)
		self.saveButton.setFocusPolicy(QtCore.Qt.NoFocus)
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
		self.saveButton.setObjectName(_fromUtf8("saveButton"))

		self.horizontalLayout_5.addWidget(self.saveButton)
		self.verticalLayout_2.addLayout(self.horizontalLayout_5)
		self.verticalLayout.addWidget(self.widget)
		MainWindow.setCentralWidget(self.centralwidget)

		self.retranslateUi(MainWindow)
		QtCore.QMetaObject.connectSlotsByName(MainWindow)

	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(QtGui.QApplication.translate("MainWindow", "MainWindow", None, QtGui.QApplication.UnicodeUTF8))
		self.label_title.setText(QtGui.QApplication.translate("MainWindow", "Add Config Entry", None, QtGui.QApplication.UnicodeUTF8))
		self.nameLabel.setText(QtGui.QApplication.translate("MainWindow", "Name", None, QtGui.QApplication.UnicodeUTF8))
		self.nameValue.setText(QtGui.QApplication.translate("MainWindow", "Value", None, QtGui.QApplication.UnicodeUTF8))
		self.projectLabel.setText(QtGui.QApplication.translate("MainWindow", "Project", None, QtGui.QApplication.UnicodeUTF8))
		self.f_projectname.setItemText(1, QtGui.QApplication.translate("MainWindow", "default", None, QtGui.QApplication.UnicodeUTF8))
		self.f_projectname.setItemText(2, QtGui.QApplication.translate("MainWindow", "knutsen", None, QtGui.QApplication.UnicodeUTF8))
		self.f_projectname.setItemText(3, QtGui.QApplication.translate("MainWindow", "solan2", None, QtGui.QApplication.UnicodeUTF8))
		self.f_projectname.setItemText(4, QtGui.QApplication.translate("MainWindow", "hakkebakke", None, QtGui.QApplication.UnicodeUTF8))
		self.categoryLabel.setText(QtGui.QApplication.translate("MainWindow", "Category", None, QtGui.QApplication.UnicodeUTF8))
		self.typeLabel.setText(QtGui.QApplication.translate("MainWindow", "Type", None, QtGui.QApplication.UnicodeUTF8))
		self.f_datatype.setItemText(0, QtGui.QApplication.translate("MainWindow", "str", None, QtGui.QApplication.UnicodeUTF8))
		self.f_datatype.setItemText(1, QtGui.QApplication.translate("MainWindow", "bool", None, QtGui.QApplication.UnicodeUTF8))
		self.f_datatype.setItemText(2, QtGui.QApplication.translate("MainWindow", "int", None, QtGui.QApplication.UnicodeUTF8))
		self.f_datatype.setItemText(3, QtGui.QApplication.translate("MainWindow", "float", None, QtGui.QApplication.UnicodeUTF8))
		self.f_datatype.setItemText(4, QtGui.QApplication.translate("MainWindow", "list", None, QtGui.QApplication.UnicodeUTF8))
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

