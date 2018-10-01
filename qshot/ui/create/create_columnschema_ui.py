
from qshot import ROOT_PACKAGE
from qshot.qt import QtCore, QtGui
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

		self.centralwidget = QtGui.QWidget(MainWindow)
		self.centralwidget.setObjectName(_fromUtf8("centralwidget"))

		self.verticalLayout = QtGui.QVBoxLayout(self.centralwidget)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.widget = QtGui.QWidget(self.centralwidget)
		self.widget.setObjectName(_fromUtf8("widget"))

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.widget)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.label_title = QtGui.QLabel(self.widget)

		font = QtGui.QFont()
		font.setPointSize(12)
		font.setBold(True)
		font.setWeight(75)
		self.label_title.setFont(font)
		self.label_title.setStyleSheet(_fromUtf8("font-size:18p"))
		self.label_title.setObjectName(_fromUtf8("label_title"))
		self.verticalLayout_2.addWidget(self.label_title)

		self.formLayout = QtGui.QFormLayout()
		self.formLayout.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout.setObjectName(_fromUtf8("formLayout"))

		self.nameLabel = QtGui.QLabel(self.widget)
		self.nameLabel.setMinimumSize(QtCore.QSize(53, 0))
		self.nameLabel.setObjectName(_fromUtf8("nameLabel"))
		self.formLayout.setWidget(1, QtGui.QFormLayout.LabelRole, self.nameLabel)

		self.f_name = QtGui.QLineEdit(self.widget)
		self.f_name.setObjectName(_fromUtf8("f_name"))
		self.formLayout.setWidget(1, QtGui.QFormLayout.FieldRole, self.f_name)

		self.l_code = QtGui.QLabel(self.widget)
		self.l_code.setMinimumSize(QtCore.QSize(53, 0))
		self.l_code.setObjectName(_fromUtf8("l_code"))
		self.formLayout.setWidget(2, QtGui.QFormLayout.LabelRole, self.l_code)

		self.f_code = QtGui.QLineEdit(self.widget)
		self.f_code.setObjectName(_fromUtf8("f_code"))
		self.formLayout.setWidget(2, QtGui.QFormLayout.FieldRole, self.f_code)

		self.l_link_type = QtGui.QLabel(self.widget)
		self.l_link_type.setMinimumSize(QtCore.QSize(53, 0))
		self.l_link_type.setObjectName(_fromUtf8("l_link_type"))
		self.formLayout.setWidget(3, QtGui.QFormLayout.LabelRole, self.l_link_type)

		self.f_link_type = QtGui.QComboBox(self.widget)
		self.f_link_type.setEnabled(False)
		self.f_link_type.setObjectName(_fromUtf8("f_link_type"))
		self.f_link_type.addItem(_fromUtf8(""))
		self.formLayout.setWidget(3, QtGui.QFormLayout.FieldRole, self.f_link_type)

		self.typeLabel = QtGui.QLabel(self.widget)
		self.typeLabel.setMinimumSize(QtCore.QSize(53, 0))
		self.typeLabel.setObjectName(_fromUtf8("typeLabel"))
		self.formLayout.setWidget(4, QtGui.QFormLayout.LabelRole, self.typeLabel)

		self.f_datatype = QtGui.QComboBox(self.widget)
		self.f_datatype.setObjectName(_fromUtf8("f_datatype"))
		self.f_datatype.addItem(_fromUtf8(""))
		self.f_datatype.addItem(_fromUtf8(""))
		self.f_datatype.addItem(_fromUtf8(""))
		self.f_datatype.addItem(_fromUtf8(""))
		self.f_datatype.addItem(_fromUtf8(""))
		self.formLayout.setWidget(4, QtGui.QFormLayout.FieldRole, self.f_datatype)

		self.categoryLabel = QtGui.QLabel(self.widget)
		self.categoryLabel.setMinimumSize(QtCore.QSize(53, 0))
		self.categoryLabel.setObjectName(_fromUtf8("categoryLabel"))
		self.formLayout.setWidget(5, QtGui.QFormLayout.LabelRole, self.categoryLabel)

		self.f_category = QtGui.QLineEdit(self.widget)
		self.f_category.setObjectName(_fromUtf8("f_category"))
		self.formLayout.setWidget(5, QtGui.QFormLayout.FieldRole, self.f_category)

		self.l_project = QtGui.QLabel(self.widget)
		self.l_project.setMinimumSize(QtCore.QSize(53, 0))
		self.l_project.setObjectName(_fromUtf8("l_project"))
		self.formLayout.setWidget(0, QtGui.QFormLayout.LabelRole, self.l_project)

		self.f_project = ProjectMenuButton(self.widget)
		self.f_project.setObjectName(_fromUtf8("f_project"))
		self.formLayout.setWidget(0, QtGui.QFormLayout.FieldRole, self.f_project)
		self.verticalLayout_2.addLayout(self.formLayout)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.verticalLayout_4 = QtGui.QVBoxLayout()
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.l_description_2 = QtGui.QLabel(self.widget)
		self.l_description_2.setEnabled(False)
		self.l_description_2.setObjectName(_fromUtf8("l_description_2"))
		self.verticalLayout_4.addWidget(self.l_description_2)

		spacerItem = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_4.addItem(spacerItem)
		self.horizontalLayout_2.addLayout(self.verticalLayout_4)

		self.verticalLayout_5 = QtGui.QVBoxLayout()
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.default_str = QtGui.QLineEdit(self.widget)
		self.default_str.setEnabled(False)
		self.default_str.setObjectName(_fromUtf8("default_str"))
		self.verticalLayout_5.addWidget(self.default_str)

		self.default_int = QtGui.QSpinBox(self.widget)
		self.default_int.setEnabled(False)
		self.default_int.setObjectName(_fromUtf8("default_int"))
		self.verticalLayout_5.addWidget(self.default_int)

		self.default_float = QtGui.QDoubleSpinBox(self.widget)
		self.default_float.setEnabled(False)
		self.default_float.setObjectName(_fromUtf8("default_float"))
		self.verticalLayout_5.addWidget(self.default_float)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.default_bool_true = QtGui.QRadioButton(self.widget)
		self.default_bool_true.setEnabled(False)
		self.default_bool_true.setObjectName(_fromUtf8("default_bool_true"))
		self.horizontalLayout_3.addWidget(self.default_bool_true)

		self.default_bool_false = QtGui.QRadioButton(self.widget)
		self.default_bool_false.setEnabled(False)
		self.default_bool_false.setChecked(True)
		self.default_bool_false.setObjectName(_fromUtf8("default_bool_false"))
		self.horizontalLayout_3.addWidget(self.default_bool_false)

		spacerItem1 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_3.addItem(spacerItem1)
		self.verticalLayout_5.addLayout(self.horizontalLayout_3)
		self.horizontalLayout_2.addLayout(self.verticalLayout_5)
		self.verticalLayout_2.addLayout(self.horizontalLayout_2)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.verticalLayout_3 = QtGui.QVBoxLayout()
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.l_description = QtGui.QLabel(self.widget)
		self.l_description.setObjectName(_fromUtf8("l_description"))
		self.verticalLayout_3.addWidget(self.l_description)

		spacerItem2 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_3.addItem(spacerItem2)
		self.horizontalLayout.addLayout(self.verticalLayout_3)

		self.f_description = AutoSizeTextEdit(self.widget)

		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Fixed)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.f_description.sizePolicy().hasHeightForWidth())
		self.f_description.setSizePolicy(sizePolicy)
		self.f_description.setMinimumSize(QtCore.QSize(0, 0))
		self.f_description.setMaximumSize(QtCore.QSize(16777215, 100))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Segoe UI"))
		font.setPointSize(9)
		self.f_description.setFont(font)
		self.f_description.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_description.setFrameShape(QtGui.QFrame.NoFrame)
		self.f_description.setFrameShadow(QtGui.QFrame.Plain)
		self.f_description.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.f_description.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.f_description.setTabChangesFocus(True)
		self.f_description.setObjectName(_fromUtf8("f_description"))
		self.horizontalLayout.addWidget(self.f_description)
		self.verticalLayout_2.addLayout(self.horizontalLayout)

		self.f_default_visible = QtGui.QCheckBox(self.widget)
		self.f_default_visible.setEnabled(True)
		self.f_default_visible.setObjectName(_fromUtf8("f_default_visible"))
		self.verticalLayout_2.addWidget(self.f_default_visible)

		self.f_gui_visible = QtGui.QCheckBox(self.widget)
		self.f_gui_visible.setEnabled(True)
		self.f_gui_visible.setObjectName(_fromUtf8("f_gui_visible"))
		self.verticalLayout_2.addWidget(self.f_gui_visible)

		self.line = QtGui.QFrame(self.widget)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))
		self.verticalLayout_2.addWidget(self.line)

		spacerItem3 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem3)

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
		MainWindow.setTabOrder(self.f_name, self.f_code)
		MainWindow.setTabOrder(self.f_code, self.f_link_type)
		MainWindow.setTabOrder(self.f_link_type, self.f_datatype)
		MainWindow.setTabOrder(self.f_datatype, self.f_category)
		MainWindow.setTabOrder(self.f_category, self.f_description)

	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(_translate("MainWindow", "MainWindow", None))
		self.label_title.setText(_translate("MainWindow", "Add Custom Column", None))
		self.nameLabel.setText(_translate("MainWindow", "Name", None))
		self.l_code.setText(_translate("MainWindow", "Code", None))
		self.l_link_type.setText(_translate("MainWindow", "Link Type", None))
		self.f_link_type.setItemText(0, _translate("MainWindow", "Shot", None))
		self.typeLabel.setText(_translate("MainWindow", "Data Type", None))
		self.f_datatype.setItemText(0, _translate("MainWindow", "str", None))
		self.f_datatype.setItemText(1, _translate("MainWindow", "bool", None))
		self.f_datatype.setItemText(2, _translate("MainWindow", "int", None))
		self.f_datatype.setItemText(3, _translate("MainWindow", "float", None))
		self.f_datatype.setItemText(4, _translate("MainWindow", "assetlist", None))
		self.categoryLabel.setText(_translate("MainWindow", "Category", None))
		self.l_project.setText(_translate("MainWindow", "Project", None))
		self.f_project.setText(_translate("MainWindow", "PushButton", None))
		self.l_description_2.setText(_translate("MainWindow", "Default Value", None))
		self.default_bool_true.setText(_translate("MainWindow", "True", None))
		self.default_bool_false.setText(_translate("MainWindow", "False", None))
		self.l_description.setText(_translate("MainWindow", "Description", None))
		self.f_default_visible.setText(_translate("MainWindow", "Make column visible by default", None))
		self.f_gui_visible.setText(_translate("MainWindow", "Hide column in gui", None))
		self.clearButton.setText(_translate("MainWindow", "Clear", None))
		self.saveButton.setText(_translate("MainWindow", "Save", None))

from qshot.entities.note.widgets import AutoSizeTextEdit
from qshot.gui.widgets.projectmenu import ProjectMenuButton

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	MainWindow = QtGui.QMainWindow()

	ui = Ui_MainWindow()
	ui.setupUi(MainWindow)
	MainWindow.show()
	sys.exit(app.exec_())

