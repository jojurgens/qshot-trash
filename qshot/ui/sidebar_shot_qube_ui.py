
from qshot import PACKAGE_ROOT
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

		Form.setEnabled(True)
		Form.resize(239, 215)
		Form.setMinimumSize(QtCore.QSize(230, 0))
		Form.setMaximumSize(QtCore.QSize(239, 16777215))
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
		self.verticalLayout_2 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.typeDateFiltersWidget = QtGui.QWidget(Form)
		self.typeDateFiltersWidget.setEnabled(True)
		self.typeDateFiltersWidget.setObjectName(_fromUtf8("typeDateFiltersWidget"))

		self.horizontalLayout = QtGui.QHBoxLayout(self.typeDateFiltersWidget)
		self.horizontalLayout.setMargin(0)
		self.horizontalLayout.setSpacing(2)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.w_status_blocked = QubeStatusButton(self.typeDateFiltersWidget)
		self.w_status_blocked.setEnabled(True)
		self.w_status_blocked.setMinimumSize(QtCore.QSize(0, 27))
		self.w_status_blocked.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_status_blocked.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_status_blocked.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"    background: rgb(80,80,80);\n"
"    border: 1px solid  rgb(54,54,54);\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: rgb(100,100,100);\n"
" }\n"
"QPushButton::checked {\n"
"    /*background: rgb(50,50,50);*/\n"
"	\n"
"    background: #4479BA;\n"
"    border: 1px solid rgb(34,34,34);\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(70,70,70);\n"
" }"))
		self.w_status_blocked.setText(_fromUtf8(""))
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8(PACKAGE_ROOT+"/icons/icons/ball/yellow.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status_blocked.setIcon(icon)
		self.w_status_blocked.setCheckable(True)
		self.w_status_blocked.setObjectName(_fromUtf8("w_status_blocked"))

		self.horizontalLayout.addWidget(self.w_status_blocked)
		self.w_status_pending = QubeStatusButton(self.typeDateFiltersWidget)
		self.w_status_pending.setEnabled(True)
		self.w_status_pending.setMinimumSize(QtCore.QSize(0, 27))
		self.w_status_pending.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_status_pending.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_status_pending.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"    background: rgb(80,80,80);\n"
"    border: 1px solid  rgb(54,54,54);\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: rgb(100,100,100);\n"
" }\n"
"QPushButton::checked {\n"
"    /*background: rgb(50,50,50);*/\n"
"	\n"
"    background: #4479BA;\n"
"    border: 1px solid rgb(34,34,34);\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(70,70,70);\n"
" }"))
		self.w_status_pending.setText(_fromUtf8(""))
		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8(PACKAGE_ROOT+"/icons/icons/ball/white.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status_pending.setIcon(icon1)
		self.w_status_pending.setCheckable(True)
		self.w_status_pending.setObjectName(_fromUtf8("w_status_pending"))

		self.horizontalLayout.addWidget(self.w_status_pending)
		self.w_status_running = QubeStatusButton(self.typeDateFiltersWidget)
		self.w_status_running.setEnabled(True)
		self.w_status_running.setMinimumSize(QtCore.QSize(0, 27))
		self.w_status_running.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_status_running.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_status_running.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"    background: rgb(80,80,80);\n"
"    border: 1px solid  rgb(54,54,54);\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: rgb(100,100,100);\n"
" }\n"
"QPushButton::checked {\n"
"    /*background: rgb(50,50,50);*/\n"
"	\n"
"    background: #4479BA;\n"
"    border: 1px solid rgb(34,34,34);\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(70,70,70);\n"
" }"))
		self.w_status_running.setText(_fromUtf8(""))
		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(_fromUtf8(PACKAGE_ROOT+"/icons/icons/ball/green.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status_running.setIcon(icon2)
		self.w_status_running.setCheckable(True)
		self.w_status_running.setChecked(False)
		self.w_status_running.setObjectName(_fromUtf8("w_status_running"))

		self.horizontalLayout.addWidget(self.w_status_running)
		self.w_status_failed = QubeStatusButton(self.typeDateFiltersWidget)
		self.w_status_failed.setEnabled(True)
		self.w_status_failed.setMinimumSize(QtCore.QSize(0, 27))
		self.w_status_failed.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_status_failed.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_status_failed.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"    background: rgb(80,80,80);\n"
"    border: 1px solid  rgb(54,54,54);\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: rgb(100,100,100);\n"
" }\n"
"QPushButton::checked {\n"
"    /*background: rgb(50,50,50);*/\n"
"	\n"
"    background: #4479BA;\n"
"    border: 1px solid rgb(34,34,34);\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(70,70,70);\n"
" }"))
		self.w_status_failed.setText(_fromUtf8(""))
		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(_fromUtf8(PACKAGE_ROOT+"/icons/icons/ball/red.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status_failed.setIcon(icon3)
		self.w_status_failed.setCheckable(True)
		self.w_status_failed.setObjectName(_fromUtf8("w_status_failed"))

		self.horizontalLayout.addWidget(self.w_status_failed)
		self.w_status_complete = QubeStatusButton(self.typeDateFiltersWidget)
		self.w_status_complete.setEnabled(True)
		self.w_status_complete.setMinimumSize(QtCore.QSize(0, 27))
		self.w_status_complete.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_status_complete.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_status_complete.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"    background: rgb(80,80,80);\n"
"    border: 1px solid  rgb(54,54,54);\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: rgb(100,100,100);\n"
" }\n"
"QPushButton::checked {\n"
"    /*background: rgb(50,50,50);*/\n"
"	\n"
"    background: #4479BA;\n"
"    border: 1px solid rgb(34,34,34);\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(70,70,70);\n"
" }"))
		self.w_status_complete.setText(_fromUtf8(""))
		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(_fromUtf8(PACKAGE_ROOT+"/icons/icons/ball/blue.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status_complete.setIcon(icon4)
		self.w_status_complete.setCheckable(True)
		self.w_status_complete.setObjectName(_fromUtf8("w_status_complete"))

		self.horizontalLayout.addWidget(self.w_status_complete)
		self.verticalLayout_2.addWidget(self.typeDateFiltersWidget)
		self.line_2 = QtGui.QFrame(Form)
		self.line_2.setFrameShape(QtGui.QFrame.HLine)
		self.line_2.setFrameShadow(QtGui.QFrame.Sunken)
		self.line_2.setObjectName(_fromUtf8("line_2"))

		self.verticalLayout_2.addWidget(self.line_2)
		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.rendertype_label = QtGui.QLabel(Form)
		self.rendertype_label.setMinimumSize(QtCore.QSize(75, 0))
		self.rendertype_label.setMaximumSize(QtCore.QSize(75, 16777215))
		self.rendertype_label.setFocusPolicy(QtCore.Qt.NoFocus)
		self.rendertype_label.setObjectName(_fromUtf8("rendertype_label"))

		self.horizontalLayout_2.addWidget(self.rendertype_label)
		self.w_rendertype = QtGui.QComboBox(Form)
		self.w_rendertype.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_rendertype.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_rendertype.setStyleSheet(_fromUtf8("c"))
		self.w_rendertype.setObjectName(_fromUtf8("w_rendertype"))

		self.w_rendertype.addItem(_fromUtf8(""))
		self.w_rendertype.addItem(_fromUtf8(""))
		self.w_rendertype.addItem(_fromUtf8(""))
		self.w_rendertype.addItem(_fromUtf8(""))
		self.w_rendertype.addItem(_fromUtf8(""))
		self.w_rendertype.addItem(_fromUtf8(""))
		self.w_rendertype.addItem(_fromUtf8(""))
		self.w_rendertype.addItem(_fromUtf8(""))
		self.horizontalLayout_2.addWidget(self.w_rendertype)
		self.verticalLayout_2.addLayout(self.horizontalLayout_2)
		self.line = QtGui.QFrame(Form)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))

		self.verticalLayout_2.addWidget(self.line)
		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.w_enable_date_search = QtGui.QCheckBox(Form)
		self.w_enable_date_search.setEnabled(True)
		self.w_enable_date_search.setMinimumSize(QtCore.QSize(75, 0))
		self.w_enable_date_search.setMaximumSize(QtCore.QSize(75, 16777215))
		self.w_enable_date_search.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_enable_date_search.setChecked(False)
		self.w_enable_date_search.setObjectName(_fromUtf8("w_enable_date_search"))

		self.horizontalLayout_3.addWidget(self.w_enable_date_search)
		self.w_date_action = QtGui.QComboBox(Form)
		self.w_date_action.setEnabled(False)
		self.w_date_action.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_date_action.setStyleSheet(_fromUtf8("c"))
		self.w_date_action.setObjectName(_fromUtf8("w_date_action"))

		self.w_date_action.addItem(_fromUtf8(""))
		self.w_date_action.addItem(_fromUtf8(""))
		self.w_date_action.addItem(_fromUtf8(""))
		self.w_date_action.addItem(_fromUtf8(""))
		self.horizontalLayout_3.addWidget(self.w_date_action)
		self.verticalLayout_2.addLayout(self.horizontalLayout_3)
		self.widget = QtGui.QWidget(Form)
		self.widget.setObjectName(_fromUtf8("widget"))

		self.verticalLayout = QtGui.QVBoxLayout(self.widget)
		self.verticalLayout.setMargin(0)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.w_date_when = QtGui.QComboBox(self.widget)
		self.w_date_when.setEnabled(False)
		self.w_date_when.setMinimumSize(QtCore.QSize(0, 0))
		self.w_date_when.setMaximumSize(QtCore.QSize(75, 16777215))
		self.w_date_when.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_date_when.setStyleSheet(_fromUtf8("c"))
		self.w_date_when.setObjectName(_fromUtf8("w_date_when"))

		self.w_date_when.addItem(_fromUtf8(""))
		self.w_date_when.addItem(_fromUtf8(""))
		self.w_date_when.addItem(_fromUtf8(""))
		self.horizontalLayout_5.addWidget(self.w_date_when)
		self.w_date = QtGui.QDateEdit(self.widget)
		self.w_date.setEnabled(False)
		self.w_date.setMinimumSize(QtCore.QSize(0, 0))
		self.w_date.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_date.setStyleSheet(_fromUtf8("c"))
		self.w_date.setLocale(QtCore.QLocale(QtCore.QLocale.English, QtCore.QLocale.UnitedStates))
		self.w_date.setCalendarPopup(True)
		self.w_date.setObjectName(_fromUtf8("w_date"))

		self.horizontalLayout_5.addWidget(self.w_date)
		self.verticalLayout.addLayout(self.horizontalLayout_5)
		self.verticalLayout_2.addWidget(self.widget)
		self.horizontalLayout_6 = QtGui.QHBoxLayout()
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		self.num_days_checkBox = QtGui.QCheckBox(Form)
		self.num_days_checkBox.setEnabled(False)
		self.num_days_checkBox.setMaximumSize(QtCore.QSize(76, 16777215))
		self.num_days_checkBox.setFocusPolicy(QtCore.Qt.NoFocus)
		self.num_days_checkBox.setObjectName(_fromUtf8("num_days_checkBox"))

		self.horizontalLayout_6.addWidget(self.num_days_checkBox)
		self.num_days_spinBox = QtGui.QSpinBox(Form)
		self.num_days_spinBox.setEnabled(False)
		self.num_days_spinBox.setMaximumSize(QtCore.QSize(57, 16777215))
		self.num_days_spinBox.setFocusPolicy(QtCore.Qt.NoFocus)
		self.num_days_spinBox.setMaximum(1000)
		self.num_days_spinBox.setProperty("value", 2)
		self.num_days_spinBox.setObjectName(_fromUtf8("num_days_spinBox"))

		self.horizontalLayout_6.addWidget(self.num_days_spinBox)
		self.b_today = QtGui.QPushButton(Form)
		self.b_today.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.b_today.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_today.setObjectName(_fromUtf8("b_today"))

		self.horizontalLayout_6.addWidget(self.b_today)
		self.verticalLayout_2.addLayout(self.horizontalLayout_6)
		self.limitLine = QtGui.QFrame(Form)
		self.limitLine.setFrameShape(QtGui.QFrame.HLine)
		self.limitLine.setFrameShadow(QtGui.QFrame.Sunken)
		self.limitLine.setObjectName(_fromUtf8("limitLine"))

		self.verticalLayout_2.addWidget(self.limitLine)
		self.horizontalLayout_7 = QtGui.QHBoxLayout()
		self.horizontalLayout_7.setObjectName(_fromUtf8("horizontalLayout_7"))

		self.w_enable_limit = QtGui.QCheckBox(Form)
		self.w_enable_limit.setEnabled(True)
		self.w_enable_limit.setMaximumSize(QtCore.QSize(76, 16777215))
		self.w_enable_limit.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_enable_limit.setChecked(True)
		self.w_enable_limit.setObjectName(_fromUtf8("w_enable_limit"))

		self.horizontalLayout_7.addWidget(self.w_enable_limit)
		self.w_limit = QtGui.QSpinBox(Form)
		self.w_limit.setEnabled(True)
		self.w_limit.setMaximumSize(QtCore.QSize(57, 16777215))
		self.w_limit.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_limit.setMaximum(99999999)
		self.w_limit.setProperty("value", 250)
		self.w_limit.setObjectName(_fromUtf8("w_limit"))

		self.horizontalLayout_7.addWidget(self.w_limit)
		self.limitLabel = QtGui.QLabel(Form)
		self.limitLabel.setObjectName(_fromUtf8("limitLabel"))

		self.horizontalLayout_7.addWidget(self.limitLabel)
		self.verticalLayout_2.addLayout(self.horizontalLayout_7)

		self.retranslateUi(Form)
		self.w_rendertype.setCurrentIndex(1)
		self.w_date_action.setCurrentIndex(1)
		self.w_date_when.setCurrentIndex(2)
		QtCore.QObject.connect(self.w_enable_date_search, QtCore.SIGNAL(_fromUtf8("toggled(bool)")), self.w_date_action.setEnabled)
		QtCore.QObject.connect(self.w_enable_date_search, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_date_when.setEnabled)
		QtCore.QObject.connect(self.w_enable_date_search, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_date.setEnabled)
		QtCore.QObject.connect(self.num_days_checkBox, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.num_days_spinBox.setEnabled)
		QtCore.QObject.connect(self.w_enable_date_search, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.num_days_checkBox.setEnabled)
		QtCore.QObject.connect(self.w_enable_limit, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_limit.setEnabled)
		QtCore.QObject.connect(self.w_enable_limit, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.limitLabel.setEnabled)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.w_status_blocked.setToolTip(_translate("Form", "Qube status: <b>Blocked.</b><br>At least one of the status buttons must be<br>enabled for Qube search to work.<br>Double click any button to toggle all at once.", None))
		self.w_status_blocked.setStatusTip(_translate("Form", "Qube status: Blocked", None))
		self.w_status_pending.setToolTip(_translate("Form", "Qube status: <b>Pending.</b><br>At least one of the status buttons must be<br>enabled for Qube search to work.<br>Double click any button to toggle all at once.", None))
		self.w_status_pending.setStatusTip(_translate("Form", "Qube status: Pending", None))
		self.w_status_running.setToolTip(_translate("Form", "Qube status: <b>Running.</b><br>At least one of the status buttons must be<br>enabled for Qube search to work.<br>Double click any button to toggle all at once.", None))
		self.w_status_running.setStatusTip(_translate("Form", "Qube status: Running", None))
		self.w_status_failed.setToolTip(_translate("Form", "Qube status: <b>Failed.</b><br>At least one of the status buttons must be<br>enabled for Qube search to work.<br>Double click any button to toggle all at once.", None))
		self.w_status_failed.setStatusTip(_translate("Form", "Qube status: Failed", None))
		self.w_status_complete.setToolTip(_translate("Form", "Qube status: <b>Complete.</b><br>At least one of the status buttons must be<br>enabled for Qube search to work.<br>Double click any button to toggle all at once.", None))
		self.w_status_complete.setStatusTip(_translate("Form", "Qube status: Complete", None))
		self.rendertype_label.setText(_translate("Form", "Render Type", None))
		self.w_rendertype.setItemText(0, _translate("Form", "All", None))
		self.w_rendertype.setItemText(1, _translate("Form", "Render (all)", None))
		self.w_rendertype.setItemText(2, _translate("Form", "Render (main)", None))
		self.w_rendertype.setItemText(3, _translate("Form", "Render (extra layers)", None))
		self.w_rendertype.setItemText(4, _translate("Form", "Preview", None))
		self.w_rendertype.setItemText(5, _translate("Form", "Stills", None))
		self.w_rendertype.setItemText(6, _translate("Form", "Houdini", None))
		self.w_rendertype.setItemText(7, _translate("Form", "Nuke", None))
		self.w_enable_date_search.setText(_translate("Form", "Date", None))
		self.w_date_action.setItemText(0, _translate("Form", "All", None))
		self.w_date_action.setItemText(1, _translate("Form", "Submitted", None))
		self.w_date_action.setItemText(2, _translate("Form", "Started", None))
		self.w_date_action.setItemText(3, _translate("Form", "Completed", None))
		self.w_date_when.setItemText(0, _translate("Form", "Before", None))
		self.w_date_when.setItemText(1, _translate("Form", "On", None))
		self.w_date_when.setItemText(2, _translate("Form", "Since", None))
		self.w_date.setDisplayFormat(_translate("Form", "MMM dd, yyyy", None))
		self.num_days_checkBox.setText(_translate("Form", "Num Days:", None))
		self.b_today.setText(_translate("Form", "Today", None))
		self.w_enable_limit.setText(_translate("Form", "Show Max", None))
		self.limitLabel.setText(_translate("Form", "jobs", None))

from qshot.entities.shot.page.shot_sidebar_qube import QubeStatusButton

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

