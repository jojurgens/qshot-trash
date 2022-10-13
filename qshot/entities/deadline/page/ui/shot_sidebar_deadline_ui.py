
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
		Form.resize(233, 319)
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

		self.w_status_pending = DeadlineStatusButton(self.typeDateFiltersWidget)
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

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../icons/icons/ball/yellow.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status_pending.setIcon(icon)
		self.w_status_pending.setCheckable(True)
		self.w_status_pending.setObjectName(_fromUtf8("w_status_pending"))
		self.horizontalLayout.addWidget(self.w_status_pending)

		self.w_status_suspended = DeadlineStatusButton(self.typeDateFiltersWidget)
		self.w_status_suspended.setEnabled(True)
		self.w_status_suspended.setMinimumSize(QtCore.QSize(0, 27))
		self.w_status_suspended.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_status_suspended.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_status_suspended.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.w_status_suspended.setText(_fromUtf8(""))

		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../icons/icons/ball/greyDark.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status_suspended.setIcon(icon1)
		self.w_status_suspended.setCheckable(True)
		self.w_status_suspended.setObjectName(_fromUtf8("w_status_suspended"))
		self.horizontalLayout.addWidget(self.w_status_suspended)

		self.w_status_queued = DeadlineStatusButton(self.typeDateFiltersWidget)
		self.w_status_queued.setEnabled(True)
		self.w_status_queued.setMinimumSize(QtCore.QSize(0, 27))
		self.w_status_queued.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_status_queued.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_status_queued.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.w_status_queued.setText(_fromUtf8(""))

		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../icons/icons/ball/white.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status_queued.setIcon(icon2)
		self.w_status_queued.setCheckable(True)
		self.w_status_queued.setObjectName(_fromUtf8("w_status_queued"))
		self.horizontalLayout.addWidget(self.w_status_queued)

		self.w_status_running = DeadlineStatusButton(self.typeDateFiltersWidget)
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

		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../icons/icons/ball/green.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status_running.setIcon(icon3)
		self.w_status_running.setCheckable(True)
		self.w_status_running.setChecked(False)
		self.w_status_running.setObjectName(_fromUtf8("w_status_running"))
		self.horizontalLayout.addWidget(self.w_status_running)

		self.w_status_failed = DeadlineStatusButton(self.typeDateFiltersWidget)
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

		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../icons/icons/ball/red.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status_failed.setIcon(icon4)
		self.w_status_failed.setCheckable(True)
		self.w_status_failed.setObjectName(_fromUtf8("w_status_failed"))
		self.horizontalLayout.addWidget(self.w_status_failed)

		self.w_status_complete = DeadlineStatusButton(self.typeDateFiltersWidget)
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

		icon5 = QtGui.QIcon()
		icon5.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../icons/icons/ball/blue.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status_complete.setIcon(icon5)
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
		self.rendertype_label.setMinimumSize(QtCore.QSize(30, 0))
		self.rendertype_label.setMaximumSize(QtCore.QSize(30, 16777215))
		self.rendertype_label.setFocusPolicy(QtCore.Qt.NoFocus)
		self.rendertype_label.setObjectName(_fromUtf8("rendertype_label"))
		self.horizontalLayout_2.addWidget(self.rendertype_label)

		self.w_rendertype = QtGui.QComboBox(Form)
		self.w_rendertype.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_rendertype.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_rendertype.setStyleSheet(_fromUtf8("c"))
		self.w_rendertype.setObjectName(_fromUtf8("w_rendertype"))
		self.w_rendertype.addItem(_fromUtf8(""))
		self.w_rendertype.setItemText(0, _fromUtf8(""))
		self.w_rendertype.addItem(_fromUtf8(""))
		self.w_rendertype.addItem(_fromUtf8(""))
		self.w_rendertype.addItem(_fromUtf8(""))
		self.w_rendertype.addItem(_fromUtf8(""))
		self.w_rendertype.addItem(_fromUtf8(""))
		self.horizontalLayout_2.addWidget(self.w_rendertype)
		self.verticalLayout_2.addLayout(self.horizontalLayout_2)

		self.horizontalLayout_6 = QtGui.QHBoxLayout()
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		self.rendertype_label_2 = QtGui.QLabel(Form)
		self.rendertype_label_2.setMinimumSize(QtCore.QSize(30, 0))
		self.rendertype_label_2.setMaximumSize(QtCore.QSize(30, 16777215))
		self.rendertype_label_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.rendertype_label_2.setObjectName(_fromUtf8("rendertype_label_2"))
		self.horizontalLayout_6.addWidget(self.rendertype_label_2)

		self.w_user = QtGui.QComboBox(Form)
		self.w_user.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_user.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_user.setStyleSheet(_fromUtf8("c"))
		self.w_user.setObjectName(_fromUtf8("w_user"))
		self.horizontalLayout_6.addWidget(self.w_user)
		self.verticalLayout_2.addLayout(self.horizontalLayout_6)

		self.horizontalLayout_8 = QtGui.QHBoxLayout()
		self.horizontalLayout_8.setObjectName(_fromUtf8("horizontalLayout_8"))

		self.rendertype_label_3 = QtGui.QLabel(Form)
		self.rendertype_label_3.setMinimumSize(QtCore.QSize(30, 0))
		self.rendertype_label_3.setMaximumSize(QtCore.QSize(30, 16777215))
		self.rendertype_label_3.setFocusPolicy(QtCore.Qt.NoFocus)
		self.rendertype_label_3.setObjectName(_fromUtf8("rendertype_label_3"))
		self.horizontalLayout_8.addWidget(self.rendertype_label_3)

		self.w_group = QtGui.QComboBox(Form)
		self.w_group.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_group.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_group.setStyleSheet(_fromUtf8("c"))
		self.w_group.setObjectName(_fromUtf8("w_group"))
		self.horizontalLayout_8.addWidget(self.w_group)
		self.verticalLayout_2.addLayout(self.horizontalLayout_8)

		self.horizontalLayout_10 = QtGui.QHBoxLayout()
		self.horizontalLayout_10.setObjectName(_fromUtf8("horizontalLayout_10"))

		self.rendertype_label_5 = QtGui.QLabel(Form)
		self.rendertype_label_5.setMinimumSize(QtCore.QSize(30, 0))
		self.rendertype_label_5.setMaximumSize(QtCore.QSize(30, 16777215))
		self.rendertype_label_5.setFocusPolicy(QtCore.Qt.NoFocus)
		self.rendertype_label_5.setObjectName(_fromUtf8("rendertype_label_5"))
		self.horizontalLayout_10.addWidget(self.rendertype_label_5)

		self.w_layer = QtGui.QComboBox(Form)
		self.w_layer.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_layer.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_layer.setStyleSheet(_fromUtf8("c"))
		self.w_layer.setObjectName(_fromUtf8("w_layer"))
		self.horizontalLayout_10.addWidget(self.w_layer)
		self.verticalLayout_2.addLayout(self.horizontalLayout_10)

		self.line = QtGui.QFrame(Form)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))
		self.verticalLayout_2.addWidget(self.line)

		self.w_enable_date_search = QtGui.QCheckBox(Form)
		self.w_enable_date_search.setEnabled(True)
		self.w_enable_date_search.setMinimumSize(QtCore.QSize(75, 0))
		self.w_enable_date_search.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_enable_date_search.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_enable_date_search.setChecked(False)
		self.w_enable_date_search.setObjectName(_fromUtf8("w_enable_date_search"))
		self.verticalLayout_2.addWidget(self.w_enable_date_search)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.w_date_filter_column = QtGui.QComboBox(Form)
		self.w_date_filter_column.setEnabled(False)
		self.w_date_filter_column.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_date_filter_column.setStyleSheet(_fromUtf8("c"))
		self.w_date_filter_column.setObjectName(_fromUtf8("w_date_filter_column"))
		self.w_date_filter_column.addItem(_fromUtf8(""))
		self.w_date_filter_column.addItem(_fromUtf8(""))
		self.w_date_filter_column.addItem(_fromUtf8(""))
		self.horizontalLayout_3.addWidget(self.w_date_filter_column)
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

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setSpacing(0)
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.stepDownButton = QtGui.QPushButton(self.widget)
		self.stepDownButton.setMaximumSize(QtCore.QSize(20, 16777215))
		self.stepDownButton.setFlat(True)
		self.stepDownButton.setObjectName(_fromUtf8("stepDownButton"))
		self.horizontalLayout_4.addWidget(self.stepDownButton)

		self.stepUpButton = QtGui.QPushButton(self.widget)
		self.stepUpButton.setMaximumSize(QtCore.QSize(20, 16777215))
		self.stepUpButton.setFlat(True)
		self.stepUpButton.setObjectName(_fromUtf8("stepUpButton"))
		self.horizontalLayout_4.addWidget(self.stepUpButton)
		self.horizontalLayout_5.addLayout(self.horizontalLayout_4)
		self.verticalLayout.addLayout(self.horizontalLayout_5)
		self.verticalLayout_2.addWidget(self.widget)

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
		self.w_limit.setSingleStep(100)
		self.w_limit.setProperty("value", 666)
		self.w_limit.setObjectName(_fromUtf8("w_limit"))
		self.horizontalLayout_7.addWidget(self.w_limit)

		self.limitLabel = QtGui.QLabel(Form)
		self.limitLabel.setObjectName(_fromUtf8("limitLabel"))
		self.horizontalLayout_7.addWidget(self.limitLabel)
		self.verticalLayout_2.addLayout(self.horizontalLayout_7)

		self.w_hide_qshotjobs = QtGui.QCheckBox(Form)
		self.w_hide_qshotjobs.setChecked(True)
		self.w_hide_qshotjobs.setObjectName(_fromUtf8("w_hide_qshotjobs"))
		self.verticalLayout_2.addWidget(self.w_hide_qshotjobs)

		self.retranslateUi(Form)
		self.w_rendertype.setCurrentIndex(0)
		self.w_user.setCurrentIndex(-1)
		self.w_group.setCurrentIndex(-1)
		self.w_layer.setCurrentIndex(-1)
		self.w_date_filter_column.setCurrentIndex(0)
		self.w_date_when.setCurrentIndex(2)
		QtCore.QObject.connect(self.w_enable_date_search, QtCore.SIGNAL(_fromUtf8("toggled(bool)")), self.w_date_filter_column.setEnabled)
		QtCore.QObject.connect(self.w_enable_date_search, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_date_when.setEnabled)
		QtCore.QObject.connect(self.w_enable_date_search, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_date.setEnabled)
		QtCore.QObject.connect(self.w_enable_limit, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_limit.setEnabled)
		QtCore.QObject.connect(self.w_enable_limit, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.limitLabel.setEnabled)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.w_status_pending.setToolTip(_translate("Form", "Pending", None))
		self.w_status_pending.setStatusTip(_translate("Form", "Pending", None))
		self.w_status_suspended.setToolTip(_translate("Form", "Suspended", None))
		self.w_status_suspended.setStatusTip(_translate("Form", "Suspended", None))
		self.w_status_queued.setToolTip(_translate("Form", "Queued", None))
		self.w_status_queued.setStatusTip(_translate("Form", "Queued", None))
		self.w_status_running.setToolTip(_translate("Form", "Running", None))
		self.w_status_running.setStatusTip(_translate("Form", "Running", None))
		self.w_status_failed.setToolTip(_translate("Form", "Failed", None))
		self.w_status_failed.setStatusTip(_translate("Form", "Failed", None))
		self.w_status_complete.setToolTip(_translate("Form", "Complete", None))
		self.w_status_complete.setStatusTip(_translate("Form", "Complete", None))
		self.rendertype_label.setText(_translate("Form", "Type", None))
		self.w_rendertype.setItemText(1, _translate("Form", "Render", None))
		self.w_rendertype.setItemText(2, _translate("Form", "Preview Render", None))
		self.w_rendertype.setItemText(3, _translate("Form", "Cache", None))
		self.w_rendertype.setItemText(4, _translate("Form", "Nuke", None))
		self.w_rendertype.setItemText(5, _translate("Form", "Houdini", None))
		self.rendertype_label_2.setText(_translate("Form", "User", None))
		self.rendertype_label_3.setText(_translate("Form", "Group", None))
		self.rendertype_label_5.setText(_translate("Form", "Layer", None))
		self.w_enable_date_search.setText(_translate("Form", "Filter by Date:", None))
		self.w_date_filter_column.setItemText(0, _translate("Form", "Submitted", None))
		self.w_date_filter_column.setItemText(1, _translate("Form", "Started", None))
		self.w_date_filter_column.setItemText(2, _translate("Form", "Completed", None))
		self.w_date_when.setItemText(0, _translate("Form", "Before", None))
		self.w_date_when.setItemText(1, _translate("Form", "On", None))
		self.w_date_when.setItemText(2, _translate("Form", "Since", None))
		self.w_date.setDisplayFormat(_translate("Form", "MMM dd, yyyy", None))
		self.stepDownButton.setText(_translate("Form", "<", None))
		self.stepUpButton.setText(_translate("Form", ">", None))
		self.w_enable_limit.setText(_translate("Form", "Load Max", None))
		self.limitLabel.setText(_translate("Form", "jobs", None))
		self.w_hide_qshotjobs.setText(_translate("Form", "Hide Qshot Jobs", None))

from qshot.entities.deadline.page.deadline_sidebar_boxes import DeadlineStatusButton

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

