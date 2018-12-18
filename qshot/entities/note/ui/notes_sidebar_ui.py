
from qshot import ROOT_PACKAGE
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text

_translate = tr

utf8 = unicode

utf = unicode

_fromUtf8 = unicode

class Ui_Form(object):

	def __getitem__(self, key):
		return self.__dict__[key]

	def setupUi(self, Form):
		Form.setObjectName(_fromUtf8("Form"))
		Form.resize(217, 696)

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
		self.verticalLayout_2.setContentsMargins(-1, 0, -1, -1)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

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

		spacerItem = QtGui.QSpacerItem(20, 10, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.verticalLayout_2.addItem(spacerItem)

		self.checkBox_activeProjectsOnly = QtGui.QCheckBox(Form)
		self.checkBox_activeProjectsOnly.setChecked(True)
		self.checkBox_activeProjectsOnly.setObjectName(_fromUtf8("checkBox_activeProjectsOnly"))
		self.verticalLayout_2.addWidget(self.checkBox_activeProjectsOnly)

		self.checkBox_showClosedNotes = QtGui.QCheckBox(Form)
		self.checkBox_showClosedNotes.setObjectName(_fromUtf8("checkBox_showClosedNotes"))
		self.verticalLayout_2.addWidget(self.checkBox_showClosedNotes)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setSpacing(1)
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.projectMenuButton = ProjectMenuButton2(Form)
		self.projectMenuButton.setMinimumSize(QtCore.QSize(0, 22))
		self.projectMenuButton.setObjectName(_fromUtf8("projectMenuButton"))
		self.horizontalLayout_2.addWidget(self.projectMenuButton)

		self.clearProjectButton = QtGui.QPushButton(Form)
		self.clearProjectButton.setMaximumSize(QtCore.QSize(20, 16777215))
		self.clearProjectButton.setObjectName(_fromUtf8("clearProjectButton"))
		self.horizontalLayout_2.addWidget(self.clearProjectButton)
		self.verticalLayout_2.addLayout(self.horizontalLayout_2)

		self.f_subject = FunkyLineEdit(Form)
		self.f_subject.setObjectName(_fromUtf8("f_subject"))
		self.verticalLayout_2.addWidget(self.f_subject)

		self.f_author = FunkyLineEdit(Form)
		self.f_author.setObjectName(_fromUtf8("f_author"))
		self.verticalLayout_2.addWidget(self.f_author)

		self.f_link_code = FunkyLineEdit(Form)
		self.f_link_code.setObjectName(_fromUtf8("f_link_code"))
		self.verticalLayout_2.addWidget(self.f_link_code)

		self.f_step = FunkyLineEdit(Form)
		self.f_step.setObjectName(_fromUtf8("f_step"))
		self.verticalLayout_2.addWidget(self.f_step)

		self.line_2 = QtGui.QFrame(Form)
		self.line_2.setFrameShape(QtGui.QFrame.HLine)
		self.line_2.setFrameShadow(QtGui.QFrame.Sunken)
		self.line_2.setObjectName(_fromUtf8("line_2"))
		self.verticalLayout_2.addWidget(self.line_2)

		self.verticalLayout_3 = QtGui.QVBoxLayout()
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.line = QtGui.QFrame(Form)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))
		self.verticalLayout_3.addWidget(self.line)

		self.checkBox_noteCreated = QtGui.QCheckBox(Form)
		self.checkBox_noteCreated.setObjectName(_fromUtf8("checkBox_noteCreated"))
		self.verticalLayout_3.addWidget(self.checkBox_noteCreated)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.combo_noteCreatedWhen = QtGui.QComboBox(Form)
		self.combo_noteCreatedWhen.setEnabled(False)
		self.combo_noteCreatedWhen.setObjectName(_fromUtf8("combo_noteCreatedWhen"))
		self.combo_noteCreatedWhen.addItem(_fromUtf8(""))
		self.combo_noteCreatedWhen.addItem(_fromUtf8(""))
		self.combo_noteCreatedWhen.addItem(_fromUtf8(""))
		self.horizontalLayout_3.addWidget(self.combo_noteCreatedWhen)

		self.noteDate = QtGui.QDateEdit(Form)
		self.noteDate.setEnabled(False)
		self.noteDate.setDateTime(QtCore.QDateTime(QtCore.QDate(2018, 12, 1), QtCore.QTime(0, 0, 0)))
		self.noteDate.setMinimumDateTime(QtCore.QDateTime(QtCore.QDate(2017, 1, 1), QtCore.QTime(0, 0, 0)))
		self.noteDate.setMaximumDate(QtCore.QDate(2019, 12, 31))
		self.noteDate.setCalendarPopup(True)
		self.noteDate.setObjectName(_fromUtf8("noteDate"))
		self.horizontalLayout_3.addWidget(self.noteDate)
		self.verticalLayout_3.addLayout(self.horizontalLayout_3)
		self.verticalLayout_2.addLayout(self.verticalLayout_3)

		spacerItem1 = QtGui.QSpacerItem(20, 100, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem1)

		self.retranslateUi(Form)
		self.combo_noteCreatedWhen.setCurrentIndex(2)
		QtCore.QObject.connect(self.button_sentNotes, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.f_author.setDisabled)
		QtCore.QObject.connect(self.button_inBox, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.f_author.setEnabled)
		QtCore.QObject.connect(self.button_allNotes, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.f_author.setEnabled)
		QtCore.QObject.connect(self.checkBox_noteCreated, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.combo_noteCreatedWhen.setEnabled)
		QtCore.QObject.connect(self.checkBox_noteCreated, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.noteDate.setEnabled)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.button_inBox.setToolTip(_translate("Form", "Show notes on my tasks", None))
		self.button_inBox.setStatusTip(_translate("Form", "Show notes on my tasks", None))
		self.button_inBox.setText(_translate("Form", "InBox", None))
		self.button_sentNotes.setToolTip(_translate("Form", "Show notes I\'ve written", None))
		self.button_sentNotes.setStatusTip(_translate("Form", "Show notes I\'ve written", None))
		self.button_sentNotes.setText(_translate("Form", "Sent Notes", None))
		self.button_allNotes.setToolTip(_translate("Form", "Show all notes", None))
		self.button_allNotes.setStatusTip(_translate("Form", "Show all notes", None))
		self.button_allNotes.setText(_translate("Form", "All", None))
		self.pushButton_type_all.setToolTip(_translate("Form", "Show all note types", None))
		self.pushButton_type_all.setStatusTip(_translate("Form", "Show all note types", None))
		self.pushButton_type_all.setText(_translate("Form", "All", None))
		self.pushButton_type_todo.setToolTip(_translate("Form", "Show todo notes", None))
		self.pushButton_type_todo.setStatusTip(_translate("Form", "Show todo notes", None))
		self.pushButton_type_info.setToolTip(_translate("Form", "Show info notes", None))
		self.pushButton_type_info.setStatusTip(_translate("Form", "Show info notes", None))
		self.pushButton_type_sticky.setToolTip(_translate("Form", "Show sticky notes", None))
		self.pushButton_type_sticky.setStatusTip(_translate("Form", "Show sticky notes", None))
		self.checkBox_activeProjectsOnly.setText(_translate("Form", "Active Projects Only", None))
		self.checkBox_showClosedNotes.setText(_translate("Form", "Show Closed Notes", None))
		self.projectMenuButton.setText(_translate("Form", "Project", None))
		self.clearProjectButton.setText(_translate("Form", "x", None))
		self.f_subject.setToolTip(_translate("Form", "Subject/Content", None))
		self.f_subject.setStatusTip(_translate("Form", "Subject/Content", None))
		self.f_subject.setPlaceholderText(_translate("Form", "Subject/Content", None))
		self.f_author.setToolTip(_translate("Form", "Author", None))
		self.f_author.setStatusTip(_translate("Form", "Author", None))
		self.f_author.setPlaceholderText(_translate("Form", "Author", None))
		self.f_link_code.setToolTip(_translate("Form", "Linked Entity (Shot/Asset)", None))
		self.f_link_code.setStatusTip(_translate("Form", "Linked Entity (Shot/Asset)", None))
		self.f_link_code.setPlaceholderText(_translate("Form", "Asset/Shot", None))
		self.f_step.setToolTip(_translate("Form", "Step", None))
		self.f_step.setStatusTip(_translate("Form", "Step", None))
		self.f_step.setPlaceholderText(_translate("Form", "Step", None))
		self.checkBox_noteCreated.setText(_translate("Form", "Note Created", None))
		self.combo_noteCreatedWhen.setItemText(0, _translate("Form", "Before", None))
		self.combo_noteCreatedWhen.setItemText(1, _translate("Form", "On", None))
		self.combo_noteCreatedWhen.setItemText(2, _translate("Form", "On/After", None))

from qshot.gui.widgets.projectmenu import ProjectMenuButton2
from qshot.qt.widgets.lineEdit2 import FunkyLineEdit

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

