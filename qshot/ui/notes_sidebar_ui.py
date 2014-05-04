
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_Form(object):
	def setupUi(self, Form):
		Form.setObjectName(_fromUtf8("Form"))

		Form.resize(217, 384)
		palette = QtGui.QPalette()
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.WindowText, brush)
		brush = QtGui.QBrush(QtGui.QColor(65, 65, 65))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Button, brush)
		brush = QtGui.QBrush(QtGui.QColor(97, 97, 97))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Light, brush)
		brush = QtGui.QBrush(QtGui.QColor(81, 81, 81))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Midlight, brush)
		brush = QtGui.QBrush(QtGui.QColor(32, 32, 32))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Dark, brush)
		brush = QtGui.QBrush(QtGui.QColor(43, 43, 43))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Mid, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Text, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.BrightText, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ButtonText, brush)
		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Base, brush)
		brush = QtGui.QBrush(QtGui.QColor(65, 65, 65))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Window, brush)
		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Shadow, brush)
		brush = QtGui.QBrush(QtGui.QColor(32, 32, 32))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.AlternateBase, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ToolTipBase, brush)
		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ToolTipText, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.WindowText, brush)
		brush = QtGui.QBrush(QtGui.QColor(65, 65, 65))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Button, brush)
		brush = QtGui.QBrush(QtGui.QColor(97, 97, 97))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Light, brush)
		brush = QtGui.QBrush(QtGui.QColor(81, 81, 81))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Midlight, brush)
		brush = QtGui.QBrush(QtGui.QColor(32, 32, 32))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Dark, brush)
		brush = QtGui.QBrush(QtGui.QColor(43, 43, 43))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Mid, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Text, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.BrightText, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ButtonText, brush)
		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Base, brush)
		brush = QtGui.QBrush(QtGui.QColor(65, 65, 65))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Window, brush)
		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Shadow, brush)
		brush = QtGui.QBrush(QtGui.QColor(32, 32, 32))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.AlternateBase, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ToolTipBase, brush)
		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ToolTipText, brush)
		brush = QtGui.QBrush(QtGui.QColor(32, 32, 32))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.WindowText, brush)
		brush = QtGui.QBrush(QtGui.QColor(65, 65, 65))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Button, brush)
		brush = QtGui.QBrush(QtGui.QColor(97, 97, 97))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Light, brush)
		brush = QtGui.QBrush(QtGui.QColor(81, 81, 81))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Midlight, brush)
		brush = QtGui.QBrush(QtGui.QColor(32, 32, 32))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Dark, brush)
		brush = QtGui.QBrush(QtGui.QColor(43, 43, 43))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Mid, brush)
		brush = QtGui.QBrush(QtGui.QColor(32, 32, 32))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Text, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.BrightText, brush)
		brush = QtGui.QBrush(QtGui.QColor(32, 32, 32))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ButtonText, brush)
		brush = QtGui.QBrush(QtGui.QColor(65, 65, 65))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Base, brush)
		brush = QtGui.QBrush(QtGui.QColor(65, 65, 65))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Window, brush)
		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Shadow, brush)
		brush = QtGui.QBrush(QtGui.QColor(65, 65, 65))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.AlternateBase, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ToolTipBase, brush)
		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ToolTipText, brush)
		Form.setPalette(palette)
		Form.setStyleSheet(_fromUtf8(""))
		self.verticalLayout_2 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		spacerItem = QtGui.QSpacerItem(20, 10, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.verticalLayout_2.addItem(spacerItem)
		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setSpacing(10)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.button_inBox = QtGui.QPushButton(Form)
		self.button_inBox.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_inBox.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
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
"    background: #4479BA;\n"
"	color: white;\n"
" }"))
		self.button_inBox.setCheckable(True)
		self.button_inBox.setChecked(True)
		self.button_inBox.setFlat(False)
		self.button_inBox.setObjectName(_fromUtf8("button_inBox"))

		self.buttonGroup = QtGui.QButtonGroup(Form)
		self.buttonGroup.setObjectName(_fromUtf8("buttonGroup"))

		self.buttonGroup.addButton(self.button_inBox)
		self.verticalLayout.addWidget(self.button_inBox)
		self.button_sentNotes = QtGui.QPushButton(Form)
		self.button_sentNotes.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_sentNotes.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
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
"    background: #4479BA;\n"
"	color: white;\n"
" }"))
		self.button_sentNotes.setCheckable(True)
		self.button_sentNotes.setFlat(False)
		self.button_sentNotes.setObjectName(_fromUtf8("button_sentNotes"))

		self.buttonGroup.addButton(self.button_sentNotes)
		self.verticalLayout.addWidget(self.button_sentNotes)
		self.button_allNotes = QtGui.QPushButton(Form)
		self.button_allNotes.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_allNotes.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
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
"    background: #4479BA;\n"
"	color: white;\n"
" }"))
		self.button_allNotes.setCheckable(True)
		self.button_allNotes.setFlat(False)
		self.button_allNotes.setObjectName(_fromUtf8("button_allNotes"))

		self.buttonGroup.addButton(self.button_allNotes)
		self.verticalLayout.addWidget(self.button_allNotes)
		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.pushButton_type_all = QtGui.QPushButton(Form)
		self.pushButton_type_all.setEnabled(True)
		self.pushButton_type_all.setMinimumSize(QtCore.QSize(35, 0))
		self.pushButton_type_all.setMaximumSize(QtCore.QSize(35, 16777215))
		self.pushButton_type_all.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pushButton_type_all.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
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
"    background: #4479BA;\n"
"	color: white;\n"
" }"))
		self.pushButton_type_all.setCheckable(True)
		self.pushButton_type_all.setChecked(True)
		self.pushButton_type_all.setObjectName(_fromUtf8("pushButton_type_all"))

		self.buttonGroup_2 = QtGui.QButtonGroup(Form)
		self.buttonGroup_2.setObjectName(_fromUtf8("buttonGroup_2"))

		self.buttonGroup_2.addButton(self.pushButton_type_all)
		self.horizontalLayout.addWidget(self.pushButton_type_all)
		self.pushButton_type_todo = QtGui.QPushButton(Form)
		self.pushButton_type_todo.setEnabled(True)
		self.pushButton_type_todo.setMinimumSize(QtCore.QSize(35, 0))
		self.pushButton_type_todo.setMaximumSize(QtCore.QSize(35, 16777215))
		self.pushButton_type_todo.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pushButton_type_todo.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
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
"    background: #4479BA;\n"
"	color: white;\n"
" }"))
		self.pushButton_type_todo.setText(_fromUtf8(""))
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/qshot/qshot_2_2/qshot/ui/todo.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.pushButton_type_todo.setIcon(icon)
		self.pushButton_type_todo.setCheckable(True)
		self.pushButton_type_todo.setObjectName(_fromUtf8("pushButton_type_todo"))

		self.buttonGroup_2.addButton(self.pushButton_type_todo)
		self.horizontalLayout.addWidget(self.pushButton_type_todo)
		self.pushButton_type_info = QtGui.QPushButton(Form)
		self.pushButton_type_info.setEnabled(True)
		self.pushButton_type_info.setMinimumSize(QtCore.QSize(35, 0))
		self.pushButton_type_info.setMaximumSize(QtCore.QSize(35, 16777215))
		self.pushButton_type_info.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pushButton_type_info.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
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
"    background: #4479BA;\n"
"	color: white;\n"
" }"))
		self.pushButton_type_info.setText(_fromUtf8(""))
		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8("S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/qshot/qshot_2_2/qshot/ui/info.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.pushButton_type_info.setIcon(icon1)
		self.pushButton_type_info.setCheckable(True)
		self.pushButton_type_info.setObjectName(_fromUtf8("pushButton_type_info"))

		self.buttonGroup_2.addButton(self.pushButton_type_info)
		self.horizontalLayout.addWidget(self.pushButton_type_info)
		self.pushButton_type_sticky = QtGui.QPushButton(Form)
		self.pushButton_type_sticky.setEnabled(True)
		self.pushButton_type_sticky.setMinimumSize(QtCore.QSize(35, 0))
		self.pushButton_type_sticky.setMaximumSize(QtCore.QSize(35, 16777215))
		self.pushButton_type_sticky.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pushButton_type_sticky.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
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
"    background: #4479BA;\n"
"	color: white;\n"
" }"))
		self.pushButton_type_sticky.setText(_fromUtf8(""))
		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(_fromUtf8("S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/qshot/qshot_2_2/qshot/ui/sticky.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.pushButton_type_sticky.setIcon(icon2)
		self.pushButton_type_sticky.setCheckable(True)
		self.pushButton_type_sticky.setObjectName(_fromUtf8("pushButton_type_sticky"))

		self.buttonGroup_2.addButton(self.pushButton_type_sticky)
		self.horizontalLayout.addWidget(self.pushButton_type_sticky)
		self.verticalLayout.addLayout(self.horizontalLayout)
		self.verticalLayout_2.addLayout(self.verticalLayout)
		spacerItem1 = QtGui.QSpacerItem(20, 10, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.verticalLayout_2.addItem(spacerItem1)
		self.checkBox_activeProjectsOnly = QtGui.QCheckBox(Form)
		self.checkBox_activeProjectsOnly.setChecked(True)
		self.checkBox_activeProjectsOnly.setObjectName(_fromUtf8("checkBox_activeProjectsOnly"))

		self.verticalLayout_2.addWidget(self.checkBox_activeProjectsOnly)
		self.checkBox_showClosedNotes = QtGui.QCheckBox(Form)
		self.checkBox_showClosedNotes.setObjectName(_fromUtf8("checkBox_showClosedNotes"))

		self.verticalLayout_2.addWidget(self.checkBox_showClosedNotes)
		self.f_subject = ClearableLineEdit(Form)
		self.f_subject.setObjectName(_fromUtf8("f_subject"))

		self.verticalLayout_2.addWidget(self.f_subject)
		self.f_author = ClearableLineEdit(Form)
		self.f_author.setObjectName(_fromUtf8("f_author"))

		self.verticalLayout_2.addWidget(self.f_author)
		self.f_project = ClearableLineEdit(Form)
		self.f_project.setObjectName(_fromUtf8("f_project"))

		self.verticalLayout_2.addWidget(self.f_project)
		self.f_link_code = ClearableLineEdit(Form)
		self.f_link_code.setObjectName(_fromUtf8("f_link_code"))

		self.verticalLayout_2.addWidget(self.f_link_code)
		self.f_step = ClearableLineEdit(Form)
		self.f_step.setObjectName(_fromUtf8("f_step"))

		self.verticalLayout_2.addWidget(self.f_step)
		spacerItem2 = QtGui.QSpacerItem(20, 100, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem2)

		self.retranslateUi(Form)
		QtCore.QObject.connect(self.button_sentNotes, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.f_author.setDisabled)
		QtCore.QObject.connect(self.button_inBox, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.f_author.setEnabled)
		QtCore.QObject.connect(self.button_allNotes, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.f_author.setEnabled)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(QtGui.QApplication.translate("Form", "Form", None, QtGui.QApplication.UnicodeUTF8))
		self.button_inBox.setToolTip(QtGui.QApplication.translate("Form", "Show notes on my tasks", None, QtGui.QApplication.UnicodeUTF8))
		self.button_inBox.setStatusTip(QtGui.QApplication.translate("Form", "Show notes on my tasks", None, QtGui.QApplication.UnicodeUTF8))
		self.button_inBox.setText(QtGui.QApplication.translate("Form", "InBox", None, QtGui.QApplication.UnicodeUTF8))
		self.button_sentNotes.setToolTip(QtGui.QApplication.translate("Form", "Show notes I\'ve written", None, QtGui.QApplication.UnicodeUTF8))
		self.button_sentNotes.setStatusTip(QtGui.QApplication.translate("Form", "Show notes I\'ve written", None, QtGui.QApplication.UnicodeUTF8))
		self.button_sentNotes.setText(QtGui.QApplication.translate("Form", "Sent Notes", None, QtGui.QApplication.UnicodeUTF8))
		self.button_allNotes.setToolTip(QtGui.QApplication.translate("Form", "Show all notes", None, QtGui.QApplication.UnicodeUTF8))
		self.button_allNotes.setStatusTip(QtGui.QApplication.translate("Form", "Show all notes", None, QtGui.QApplication.UnicodeUTF8))
		self.button_allNotes.setText(QtGui.QApplication.translate("Form", "All", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_type_all.setToolTip(QtGui.QApplication.translate("Form", "Show all note types", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_type_all.setStatusTip(QtGui.QApplication.translate("Form", "Show all note types", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_type_all.setText(QtGui.QApplication.translate("Form", "All", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_type_todo.setToolTip(QtGui.QApplication.translate("Form", "Show todo notes", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_type_todo.setStatusTip(QtGui.QApplication.translate("Form", "Show todo notes", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_type_info.setToolTip(QtGui.QApplication.translate("Form", "Show info notes", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_type_info.setStatusTip(QtGui.QApplication.translate("Form", "Show info notes", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_type_sticky.setToolTip(QtGui.QApplication.translate("Form", "Show sticky notes", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_type_sticky.setStatusTip(QtGui.QApplication.translate("Form", "Show sticky notes", None, QtGui.QApplication.UnicodeUTF8))
		self.checkBox_activeProjectsOnly.setText(QtGui.QApplication.translate("Form", "Active Projects Only", None, QtGui.QApplication.UnicodeUTF8))
		self.checkBox_showClosedNotes.setText(QtGui.QApplication.translate("Form", "Show Closed Notes", None, QtGui.QApplication.UnicodeUTF8))
		self.f_subject.setToolTip(QtGui.QApplication.translate("Form", "Subject/Content", None, QtGui.QApplication.UnicodeUTF8))
		self.f_subject.setStatusTip(QtGui.QApplication.translate("Form", "Subject/Content", None, QtGui.QApplication.UnicodeUTF8))
		self.f_subject.setPlaceholderText(QtGui.QApplication.translate("Form", "Subject/Content", None, QtGui.QApplication.UnicodeUTF8))
		self.f_author.setToolTip(QtGui.QApplication.translate("Form", "Author", None, QtGui.QApplication.UnicodeUTF8))
		self.f_author.setStatusTip(QtGui.QApplication.translate("Form", "Author", None, QtGui.QApplication.UnicodeUTF8))
		self.f_author.setPlaceholderText(QtGui.QApplication.translate("Form", "Author", None, QtGui.QApplication.UnicodeUTF8))
		self.f_project.setToolTip(QtGui.QApplication.translate("Form", "Project", None, QtGui.QApplication.UnicodeUTF8))
		self.f_project.setStatusTip(QtGui.QApplication.translate("Form", "Project", None, QtGui.QApplication.UnicodeUTF8))
		self.f_project.setPlaceholderText(QtGui.QApplication.translate("Form", "Project", None, QtGui.QApplication.UnicodeUTF8))
		self.f_link_code.setToolTip(QtGui.QApplication.translate("Form", "Linked Entity (Shot/Asset)", None, QtGui.QApplication.UnicodeUTF8))
		self.f_link_code.setStatusTip(QtGui.QApplication.translate("Form", "Linked Entity (Shot/Asset)", None, QtGui.QApplication.UnicodeUTF8))
		self.f_link_code.setPlaceholderText(QtGui.QApplication.translate("Form", "Asset/Shot", None, QtGui.QApplication.UnicodeUTF8))
		self.f_step.setToolTip(QtGui.QApplication.translate("Form", "Step", None, QtGui.QApplication.UnicodeUTF8))
		self.f_step.setStatusTip(QtGui.QApplication.translate("Form", "Step", None, QtGui.QApplication.UnicodeUTF8))
		self.f_step.setPlaceholderText(QtGui.QApplication.translate("Form", "Step", None, QtGui.QApplication.UnicodeUTF8))

from qshot.qt.widgets.lineEdit import ClearableLineEdit
import qshot.gui.ui.qrc_rc as qrc_rc

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

