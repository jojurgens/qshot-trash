
from qshot import PACKAGE_ROOT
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

		font = QtGui.QFont()
		font.setPointSize(9)
		self.widget.setFont(font)
		self.widget.setObjectName(_fromUtf8("widget"))

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.widget)
		self.verticalLayout_2.setContentsMargins(-1, 0, -1, -1)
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

		self.line_2 = QtGui.QFrame(self.widget)
		self.line_2.setFrameShape(QtGui.QFrame.HLine)
		self.line_2.setFrameShadow(QtGui.QFrame.Sunken)
		self.line_2.setObjectName(_fromUtf8("line_2"))
		self.verticalLayout_2.addWidget(self.line_2)

		self.formLayout = QtGui.QFormLayout()
		self.formLayout.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout.setObjectName(_fromUtf8("formLayout"))

		self.l_project = QtGui.QLabel(self.widget)
		self.l_project.setMinimumSize(QtCore.QSize(75, 0))
		self.l_project.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_project.setObjectName(_fromUtf8("l_project"))
		self.formLayout.setWidget(1, QtGui.QFormLayout.LabelRole, self.l_project)

		self.f_project = ProjectMenuButton(self.widget)
		self.f_project.setObjectName(_fromUtf8("f_project"))
		self.formLayout.setWidget(1, QtGui.QFormLayout.FieldRole, self.f_project)

		self.l_name = QtGui.QLabel(self.widget)
		self.l_name.setMinimumSize(QtCore.QSize(75, 0))
		self.l_name.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_name.setObjectName(_fromUtf8("l_name"))
		self.formLayout.setWidget(3, QtGui.QFormLayout.LabelRole, self.l_name)

		self.f_name = QtGui.QLineEdit(self.widget)
		self.f_name.setObjectName(_fromUtf8("f_name"))
		self.formLayout.setWidget(3, QtGui.QFormLayout.FieldRole, self.f_name)

		self.l_code = QtGui.QLabel(self.widget)
		self.l_code.setMinimumSize(QtCore.QSize(75, 0))
		self.l_code.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_code.setObjectName(_fromUtf8("l_code"))
		self.formLayout.setWidget(4, QtGui.QFormLayout.LabelRole, self.l_code)

		self.f_code = QtGui.QLineEdit(self.widget)
		self.f_code.setObjectName(_fromUtf8("f_code"))
		self.formLayout.setWidget(4, QtGui.QFormLayout.FieldRole, self.f_code)

		self.l_link_type = QtGui.QLabel(self.widget)
		self.l_link_type.setMinimumSize(QtCore.QSize(75, 0))
		self.l_link_type.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_link_type.setObjectName(_fromUtf8("l_link_type"))
		self.formLayout.setWidget(0, QtGui.QFormLayout.LabelRole, self.l_link_type)

		self.f_link_type = QtGui.QComboBox(self.widget)
		self.f_link_type.setEnabled(True)
		self.f_link_type.setObjectName(_fromUtf8("f_link_type"))
		self.f_link_type.addItem(_fromUtf8(""))
		self.f_link_type.setItemText(0, _fromUtf8(""))
		self.f_link_type.addItem(_fromUtf8(""))
		self.f_link_type.addItem(_fromUtf8(""))
		self.f_link_type.addItem(_fromUtf8(""))
		self.f_link_type.addItem(_fromUtf8(""))
		self.formLayout.setWidget(0, QtGui.QFormLayout.FieldRole, self.f_link_type)

		self.f_description = AutoSizeTextEdit(self.widget)

		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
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
		self.formLayout.setWidget(6, QtGui.QFormLayout.FieldRole, self.f_description)

		self.l_description = QtGui.QLabel(self.widget)
		self.l_description.setMinimumSize(QtCore.QSize(60, 0))
		self.l_description.setMaximumSize(QtCore.QSize(75, 16777215))
		self.l_description.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_description.setObjectName(_fromUtf8("l_description"))
		self.formLayout.setWidget(6, QtGui.QFormLayout.LabelRole, self.l_description)

		self.l_datatype = QtGui.QLabel(self.widget)
		self.l_datatype.setMinimumSize(QtCore.QSize(75, 0))
		self.l_datatype.setMaximumSize(QtCore.QSize(75, 16777215))
		self.l_datatype.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_datatype.setObjectName(_fromUtf8("l_datatype"))
		self.formLayout.setWidget(7, QtGui.QFormLayout.LabelRole, self.l_datatype)

		self.f_datatype = QtGui.QComboBox(self.widget)
		self.f_datatype.setObjectName(_fromUtf8("f_datatype"))
		self.f_datatype.addItem(_fromUtf8(""))
		self.f_datatype.setItemText(0, _fromUtf8(""))
		self.f_datatype.addItem(_fromUtf8(""))
		self.f_datatype.addItem(_fromUtf8(""))
		self.f_datatype.addItem(_fromUtf8(""))
		self.f_datatype.addItem(_fromUtf8(""))
		self.f_datatype.addItem(_fromUtf8(""))
		self.formLayout.setWidget(7, QtGui.QFormLayout.FieldRole, self.f_datatype)

		self.l_category = QtGui.QLabel(self.widget)
		self.l_category.setMinimumSize(QtCore.QSize(75, 0))
		self.l_category.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_category.setObjectName(_fromUtf8("l_category"))
		self.formLayout.setWidget(5, QtGui.QFormLayout.LabelRole, self.l_category)

		self.f_category = QtGui.QLineEdit(self.widget)
		self.f_category.setObjectName(_fromUtf8("f_category"))
		self.formLayout.setWidget(5, QtGui.QFormLayout.FieldRole, self.f_category)
		self.verticalLayout_2.addLayout(self.formLayout)

		self.verticalLayout_4 = QtGui.QVBoxLayout()
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.l_default_str = QtGui.QLabel(self.widget)
		self.l_default_str.setMinimumSize(QtCore.QSize(75, 21))
		self.l_default_str.setMaximumSize(QtCore.QSize(75, 16777215))
		self.l_default_str.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_default_str.setObjectName(_fromUtf8("l_default_str"))
		self.horizontalLayout_2.addWidget(self.l_default_str)

		self.default_str = QtGui.QLineEdit(self.widget)
		self.default_str.setObjectName(_fromUtf8("default_str"))
		self.horizontalLayout_2.addWidget(self.default_str)
		self.verticalLayout_4.addLayout(self.horizontalLayout_2)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.l_default_int = QtGui.QLabel(self.widget)
		self.l_default_int.setMinimumSize(QtCore.QSize(75, 21))
		self.l_default_int.setMaximumSize(QtCore.QSize(75, 16777215))
		self.l_default_int.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_default_int.setObjectName(_fromUtf8("l_default_int"))
		self.horizontalLayout_3.addWidget(self.l_default_int)

		self.default_int = QtGui.QSpinBox(self.widget)
		self.default_int.setObjectName(_fromUtf8("default_int"))
		self.horizontalLayout_3.addWidget(self.default_int)
		self.verticalLayout_4.addLayout(self.horizontalLayout_3)

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.l_default_float = QtGui.QLabel(self.widget)
		self.l_default_float.setMinimumSize(QtCore.QSize(75, 21))
		self.l_default_float.setMaximumSize(QtCore.QSize(75, 16777215))
		self.l_default_float.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_default_float.setObjectName(_fromUtf8("l_default_float"))
		self.horizontalLayout_4.addWidget(self.l_default_float)

		self.default_float = QtGui.QDoubleSpinBox(self.widget)
		self.default_float.setObjectName(_fromUtf8("default_float"))
		self.horizontalLayout_4.addWidget(self.default_float)
		self.verticalLayout_4.addLayout(self.horizontalLayout_4)

		self.horizontalLayout_6 = QtGui.QHBoxLayout()
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		self.l_default_bool = QtGui.QLabel(self.widget)
		self.l_default_bool.setMinimumSize(QtCore.QSize(75, 21))
		self.l_default_bool.setMaximumSize(QtCore.QSize(75, 16777215))
		self.l_default_bool.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_default_bool.setObjectName(_fromUtf8("l_default_bool"))
		self.horizontalLayout_6.addWidget(self.l_default_bool)

		self.default_bool = QtGui.QCheckBox(self.widget)
		self.default_bool.setObjectName(_fromUtf8("default_bool"))
		self.horizontalLayout_6.addWidget(self.default_bool)
		self.verticalLayout_4.addLayout(self.horizontalLayout_6)
		self.verticalLayout_2.addLayout(self.verticalLayout_4)

		self.editListValuesButton = QtGui.QPushButton(self.widget)
		self.editListValuesButton.setObjectName(_fromUtf8("editListValuesButton"))
		self.verticalLayout_2.addWidget(self.editListValuesButton)

		self.default_list = AutoSizeTextEdit(self.widget)

		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Fixed)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.default_list.sizePolicy().hasHeightForWidth())
		self.default_list.setSizePolicy(sizePolicy)
		self.default_list.setMinimumSize(QtCore.QSize(0, 0))
		self.default_list.setMaximumSize(QtCore.QSize(16777215, 50))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Segoe UI"))
		font.setPointSize(9)
		self.default_list.setFont(font)
		self.default_list.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.default_list.setFrameShape(QtGui.QFrame.NoFrame)
		self.default_list.setFrameShadow(QtGui.QFrame.Plain)
		self.default_list.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.default_list.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.default_list.setTabChangesFocus(True)
		self.default_list.setObjectName(_fromUtf8("default_list"))
		self.verticalLayout_2.addWidget(self.default_list)

		self.line_3 = QtGui.QFrame(self.widget)
		self.line_3.setFrameShape(QtGui.QFrame.HLine)
		self.line_3.setFrameShadow(QtGui.QFrame.Sunken)
		self.line_3.setObjectName(_fromUtf8("line_3"))
		self.verticalLayout_2.addWidget(self.line_3)

		self.f_default_visible = QtGui.QCheckBox(self.widget)
		self.f_default_visible.setEnabled(True)
		self.f_default_visible.setObjectName(_fromUtf8("f_default_visible"))
		self.verticalLayout_2.addWidget(self.f_default_visible)

		self.f_gui_hidden = QtGui.QCheckBox(self.widget)
		self.f_gui_hidden.setEnabled(True)
		self.f_gui_hidden.setObjectName(_fromUtf8("f_gui_hidden"))
		self.verticalLayout_2.addWidget(self.f_gui_hidden)

		spacerItem = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem)

		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem1)

		self.line = QtGui.QFrame(self.widget)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))
		self.verticalLayout_2.addWidget(self.line)

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.testButton = QtGui.QPushButton(self.widget)
		self.testButton.setMaximumSize(QtCore.QSize(38, 16777215))

		font = QtGui.QFont()
		font.setBold(True)
		font.setWeight(75)
		self.testButton.setFont(font)
		self.testButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.testButton.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.testButton.setObjectName(_fromUtf8("testButton"))
		self.horizontalLayout_5.addWidget(self.testButton)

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
		QtCore.QObject.connect(self.f_gui_hidden, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.f_default_visible.setDisabled)
		QtCore.QMetaObject.connectSlotsByName(MainWindow)
		MainWindow.setTabOrder(self.f_name, self.f_code)

	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(_translate("MainWindow", "MainWindow", None))
		self.label_title.setText(_translate("MainWindow", "Add Custom Column", None))
		self.l_project.setText(_translate("MainWindow", "Project", None))
		self.f_project.setText(_translate("MainWindow", "PushButton", None))
		self.l_name.setText(_translate("MainWindow", "Name", None))
		self.l_code.setText(_translate("MainWindow", "Code", None))
		self.l_link_type.setText(_translate("MainWindow", "Link Type", None))
		self.f_link_type.setItemText(1, _translate("MainWindow", "Asset", None))
		self.f_link_type.setItemText(2, _translate("MainWindow", "Sequence", None))
		self.f_link_type.setItemText(3, _translate("MainWindow", "Shot", None))
		self.f_link_type.setItemText(4, _translate("MainWindow", "Version", None))
		self.l_description.setText(_translate("MainWindow", "Description", None))
		self.l_datatype.setText(_translate("MainWindow", "Data Type", None))
		self.f_datatype.setItemText(1, _translate("MainWindow", "Text (str)", None))
		self.f_datatype.setItemText(2, _translate("MainWindow", "List", None))
		self.f_datatype.setItemText(3, _translate("MainWindow", "Checkbox (bool)", None))
		self.f_datatype.setItemText(4, _translate("MainWindow", "Number (int)", None))
		self.f_datatype.setItemText(5, _translate("MainWindow", "Decimal Number (float)", None))
		self.l_category.setText(_translate("MainWindow", "Category", None))
		self.f_category.setText(_translate("MainWindow", "Custom Columns", None))
		self.l_default_str.setText(_translate("MainWindow", "Default Value", None))
		self.l_default_int.setText(_translate("MainWindow", "Default Value", None))
		self.l_default_float.setText(_translate("MainWindow", "Default Value", None))
		self.l_default_bool.setText(_translate("MainWindow", "Default Value", None))
		self.default_bool.setText(_translate("MainWindow", "Off", None))
		self.editListValuesButton.setText(_translate("MainWindow", "Edit List Values...", None))
		self.f_default_visible.setText(_translate("MainWindow", "Make column visible by default", None))
		self.f_gui_hidden.setText(_translate("MainWindow", "Hide column in gui", None))
		self.testButton.setText(_translate("MainWindow", "test", None))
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

