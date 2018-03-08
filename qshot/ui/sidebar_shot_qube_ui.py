
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
_translate = tr
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_Form(object):
	def setupUi(self, Form):
		Form.setObjectName(_fromUtf8("Form"))

		Form.resize(233, 185)
		Form.setMaximumSize(QtCore.QSize(1220, 16777215))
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
		self.verticalLayout = QtGui.QVBoxLayout(Form)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.w_textsearch = ClearableLineEdit(Form)
		self.w_textsearch.setObjectName(_fromUtf8("w_textsearch"))

		self.verticalLayout.addWidget(self.w_textsearch)
		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.w_filter_by_status = QtGui.QCheckBox(Form)
		self.w_filter_by_status.setMaximumSize(QtCore.QSize(82, 16777215))
		self.w_filter_by_status.setObjectName(_fromUtf8("w_filter_by_status"))

		self.horizontalLayout_2.addWidget(self.w_filter_by_status)
		self.w_rendertype = QtGui.QComboBox(Form)
		self.w_rendertype.setMaximumSize(QtCore.QSize(125, 16777215))
		self.w_rendertype.setObjectName(_fromUtf8("w_rendertype"))

		self.w_rendertype.addItem(_fromUtf8(""))
		self.w_rendertype.addItem(_fromUtf8(""))
		self.w_rendertype.addItem(_fromUtf8(""))
		self.w_rendertype.addItem(_fromUtf8(""))
		self.w_rendertype.addItem(_fromUtf8(""))
		self.w_rendertype.addItem(_fromUtf8(""))
		self.w_rendertype.addItem(_fromUtf8(""))
		self.w_rendertype.addItem(_fromUtf8(""))
		self.w_rendertype.addItem(_fromUtf8(""))
		self.horizontalLayout_2.addWidget(self.w_rendertype)
		self.verticalLayout.addLayout(self.horizontalLayout_2)
		self.widget_2 = QtGui.QWidget(Form)
		self.widget_2.setEnabled(True)
		self.widget_2.setObjectName(_fromUtf8("widget_2"))

		self.horizontalLayout = QtGui.QHBoxLayout(self.widget_2)
		self.horizontalLayout.setMargin(0)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.w_status_pending = QtGui.QPushButton(self.widget_2)
		self.w_status_pending.setEnabled(False)
		self.w_status_pending.setMinimumSize(QtCore.QSize(0, 27))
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
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("../../../qshot/icons/icons/ball/white.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status_pending.setIcon(icon)
		self.w_status_pending.setCheckable(True)
		self.w_status_pending.setObjectName(_fromUtf8("w_status_pending"))

		self.horizontalLayout.addWidget(self.w_status_pending)
		self.w_status_running = QtGui.QPushButton(self.widget_2)
		self.w_status_running.setEnabled(False)
		self.w_status_running.setMinimumSize(QtCore.QSize(0, 27))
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
		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8("../../../qshot/icons/icons/ball/green.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status_running.setIcon(icon1)
		self.w_status_running.setCheckable(True)
		self.w_status_running.setChecked(True)
		self.w_status_running.setObjectName(_fromUtf8("w_status_running"))

		self.horizontalLayout.addWidget(self.w_status_running)
		self.w_status_failed = QtGui.QPushButton(self.widget_2)
		self.w_status_failed.setEnabled(False)
		self.w_status_failed.setMinimumSize(QtCore.QSize(0, 27))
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
		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(_fromUtf8("../../../qshot/icons/icons/ball/red.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status_failed.setIcon(icon2)
		self.w_status_failed.setCheckable(True)
		self.w_status_failed.setObjectName(_fromUtf8("w_status_failed"))

		self.horizontalLayout.addWidget(self.w_status_failed)
		self.w_status_complete = QtGui.QPushButton(self.widget_2)
		self.w_status_complete.setEnabled(False)
		self.w_status_complete.setMinimumSize(QtCore.QSize(0, 27))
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
		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(_fromUtf8("../../../qshot/icons/icons/ball/blue.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status_complete.setIcon(icon3)
		self.w_status_complete.setCheckable(True)
		self.w_status_complete.setObjectName(_fromUtf8("w_status_complete"))

		self.horizontalLayout.addWidget(self.w_status_complete)
		self.verticalLayout.addWidget(self.widget_2)
		self.line = QtGui.QFrame(Form)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))

		self.verticalLayout.addWidget(self.line)
		self.w_filter_by_date = QtGui.QCheckBox(Form)
		self.w_filter_by_date.setEnabled(True)
		self.w_filter_by_date.setChecked(False)
		self.w_filter_by_date.setObjectName(_fromUtf8("w_filter_by_date"))

		self.verticalLayout.addWidget(self.w_filter_by_date)
		self.w_filter_by_date_select_period = QtGui.QComboBox(Form)
		self.w_filter_by_date_select_period.setEnabled(False)
		self.w_filter_by_date_select_period.setObjectName(_fromUtf8("w_filter_by_date_select_period"))

		self.w_filter_by_date_select_period.addItem(_fromUtf8(""))
		self.w_filter_by_date_select_period.addItem(_fromUtf8(""))
		self.w_filter_by_date_select_period.addItem(_fromUtf8(""))
		self.w_filter_by_date_select_period.addItem(_fromUtf8(""))
		self.w_filter_by_date_select_period.addItem(_fromUtf8(""))
		self.verticalLayout.addWidget(self.w_filter_by_date_select_period)
		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.w_filter_by_date_what = QtGui.QComboBox(Form)
		self.w_filter_by_date_what.setEnabled(True)
		self.w_filter_by_date_what.setObjectName(_fromUtf8("w_filter_by_date_what"))

		self.w_filter_by_date_what.addItem(_fromUtf8(""))
		self.w_filter_by_date_what.addItem(_fromUtf8(""))
		self.w_filter_by_date_what.addItem(_fromUtf8(""))
		self.w_filter_by_date_what.addItem(_fromUtf8(""))
		self.horizontalLayout_4.addWidget(self.w_filter_by_date_what)
		self.label = QtGui.QLabel(Form)
		self.label.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label.setObjectName(_fromUtf8("label"))

		self.horizontalLayout_4.addWidget(self.label)
		self.w_from_date = QtGui.QDateEdit(Form)
		self.w_from_date.setEnabled(True)
		self.w_from_date.setMinimumSize(QtCore.QSize(100, 0))
		self.w_from_date.setLocale(QtCore.QLocale(QtCore.QLocale.English, QtCore.QLocale.UnitedStates))
		self.w_from_date.setCalendarPopup(True)
		self.w_from_date.setObjectName(_fromUtf8("w_from_date"))

		self.horizontalLayout_4.addWidget(self.w_from_date)
		self.verticalLayout.addLayout(self.horizontalLayout_4)

		self.retranslateUi(Form)
		self.w_rendertype.setCurrentIndex(0)
		self.w_filter_by_date_what.setCurrentIndex(0)
		QtCore.QObject.connect(self.w_filter_by_date, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_filter_by_date_what.setEnabled)
		QtCore.QObject.connect(self.w_filter_by_date, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_filter_by_date_select_period.setEnabled)
		QtCore.QObject.connect(self.w_filter_by_status, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.widget_2.setEnabled)
		QtCore.QObject.connect(self.w_filter_by_status, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_status_pending.setEnabled)
		QtCore.QObject.connect(self.w_filter_by_status, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_status_failed.setEnabled)
		QtCore.QObject.connect(self.w_filter_by_status, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_status_complete.setEnabled)
		QtCore.QObject.connect(self.w_filter_by_status, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_status_running.setEnabled)
		QtCore.QObject.connect(self.w_filter_by_date, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_from_date.setEnabled)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.w_filter_by_status.setText(_translate("Form", "Search Qube", None))
		self.w_rendertype.setItemText(0, _translate("Form", "All", None))
		self.w_rendertype.setItemText(1, _translate("Form", "Render (all)", None))
		self.w_rendertype.setItemText(2, _translate("Form", "Render (main)", None))
		self.w_rendertype.setItemText(3, _translate("Form", "Preview", None))
		self.w_rendertype.setItemText(4, _translate("Form", "Render/Preview", None))
		self.w_rendertype.setItemText(5, _translate("Form", "Extra Layers", None))
		self.w_rendertype.setItemText(6, _translate("Form", "Stills", None))
		self.w_rendertype.setItemText(7, _translate("Form", "Houdini", None))
		self.w_rendertype.setItemText(8, _translate("Form", "Nuke", None))
		self.w_status_pending.setToolTip(_translate("Form", "Qube status: Blocked/Pending", None))
		self.w_status_pending.setStatusTip(_translate("Form", "Qube status: Blocked/Pending", None))
		self.w_status_running.setToolTip(_translate("Form", "Qube status: Running", None))
		self.w_status_running.setStatusTip(_translate("Form", "Qube status: Running", None))
		self.w_status_failed.setToolTip(_translate("Form", "Qube status: Failed", None))
		self.w_status_failed.setStatusTip(_translate("Form", "Qube status: Failed", None))
		self.w_status_complete.setToolTip(_translate("Form", "Qube status: Complete", None))
		self.w_status_complete.setStatusTip(_translate("Form", "Qube status: Complete", None))
		self.w_filter_by_date.setText(_translate("Form", "Search Date", None))
		self.w_filter_by_date_select_period.setItemText(0, _translate("Form", "Today", None))
		self.w_filter_by_date_select_period.setItemText(1, _translate("Form", "Yesterday+Today", None))
		self.w_filter_by_date_select_period.setItemText(2, _translate("Form", "This Week", None))
		self.w_filter_by_date_select_period.setItemText(3, _translate("Form", "Last 7 Days", None))
		self.w_filter_by_date_select_period.setItemText(4, _translate("Form", "Since", None))
		self.w_filter_by_date_what.setItemText(0, _translate("Form", "All", None))
		self.w_filter_by_date_what.setItemText(1, _translate("Form", "Submitted", None))
		self.w_filter_by_date_what.setItemText(2, _translate("Form", "Started", None))
		self.w_filter_by_date_what.setItemText(3, _translate("Form", "Completed", None))
		self.label.setText(_translate("Form", "since", None))
		self.w_from_date.setDisplayFormat(_translate("Form", "MMM dd, yyyy", None))

from qshot.qt.widgets.lineEdit import ClearableLineEdit

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

