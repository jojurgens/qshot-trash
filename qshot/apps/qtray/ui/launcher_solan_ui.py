
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_MainWindow(object):
	def setupUi(self, MainWindow):
		MainWindow.setObjectName(_fromUtf8("MainWindow"))

		MainWindow.setMinimumSize(QtCore.QSize(0, 365))
		MainWindow.setMaximumSize(QtCore.QSize(16777215, 365))
		palette = QtGui.QPalette()
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.WindowText, brush)
		brush = QtGui.QBrush(QtGui.QColor(62, 62, 62))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Button, brush)
		brush = QtGui.QBrush(QtGui.QColor(93, 93, 93))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Light, brush)
		brush = QtGui.QBrush(QtGui.QColor(77, 77, 77))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Midlight, brush)
		brush = QtGui.QBrush(QtGui.QColor(31, 31, 31))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Dark, brush)
		brush = QtGui.QBrush(QtGui.QColor(41, 41, 41))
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
		brush = QtGui.QBrush(QtGui.QColor(62, 62, 62))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Window, brush)
		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Shadow, brush)
		brush = QtGui.QBrush(QtGui.QColor(31, 31, 31))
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
		brush = QtGui.QBrush(QtGui.QColor(62, 62, 62))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Button, brush)
		brush = QtGui.QBrush(QtGui.QColor(93, 93, 93))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Light, brush)
		brush = QtGui.QBrush(QtGui.QColor(77, 77, 77))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Midlight, brush)
		brush = QtGui.QBrush(QtGui.QColor(31, 31, 31))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Dark, brush)
		brush = QtGui.QBrush(QtGui.QColor(41, 41, 41))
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
		brush = QtGui.QBrush(QtGui.QColor(62, 62, 62))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Window, brush)
		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Shadow, brush)
		brush = QtGui.QBrush(QtGui.QColor(31, 31, 31))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.AlternateBase, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ToolTipBase, brush)
		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ToolTipText, brush)
		brush = QtGui.QBrush(QtGui.QColor(31, 31, 31))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.WindowText, brush)
		brush = QtGui.QBrush(QtGui.QColor(62, 62, 62))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Button, brush)
		brush = QtGui.QBrush(QtGui.QColor(93, 93, 93))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Light, brush)
		brush = QtGui.QBrush(QtGui.QColor(77, 77, 77))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Midlight, brush)
		brush = QtGui.QBrush(QtGui.QColor(31, 31, 31))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Dark, brush)
		brush = QtGui.QBrush(QtGui.QColor(41, 41, 41))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Mid, brush)
		brush = QtGui.QBrush(QtGui.QColor(31, 31, 31))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Text, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.BrightText, brush)
		brush = QtGui.QBrush(QtGui.QColor(31, 31, 31))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ButtonText, brush)
		brush = QtGui.QBrush(QtGui.QColor(62, 62, 62))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Base, brush)
		brush = QtGui.QBrush(QtGui.QColor(62, 62, 62))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Window, brush)
		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Shadow, brush)
		brush = QtGui.QBrush(QtGui.QColor(62, 62, 62))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.AlternateBase, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ToolTipBase, brush)
		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ToolTipText, brush)
		MainWindow.setPalette(palette)
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/qvisten/qvistenGreen.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		MainWindow.setWindowIcon(icon)
		self.centralwidget = QtGui.QWidget(MainWindow)
		self.centralwidget.setObjectName(_fromUtf8("centralwidget"))

		self.verticalLayout_18 = QtGui.QVBoxLayout(self.centralwidget)
		self.verticalLayout_18.setMargin(0)
		self.verticalLayout_18.setObjectName(_fromUtf8("verticalLayout_18"))

		self.widget = QtGui.QWidget(self.centralwidget)
		self.widget.setMaximumSize(QtCore.QSize(16777215, 50))
		self.widget.setStyleSheet(_fromUtf8("background-color:rgb(47,47,47)"))
		self.widget.setObjectName(_fromUtf8("widget"))

		self.horizontalLayout_7 = QtGui.QHBoxLayout(self.widget)
		self.horizontalLayout_7.setContentsMargins(5, 3, 7, -1)
		self.horizontalLayout_7.setObjectName(_fromUtf8("horizontalLayout_7"))

		self.button_shoot = FilmStripButton(self.widget)
		self.button_shoot.setMinimumSize(QtCore.QSize(41, 41))
		self.button_shoot.setMaximumSize(QtCore.QSize(41, 41))
		self.button_shoot.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_shoot.setText(_fromUtf8(""))
		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/qvisten/ludvig.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_shoot.setIcon(icon1)
		self.button_shoot.setIconSize(QtCore.QSize(92, 92))
		self.button_shoot.setFlat(True)
		self.button_shoot.setObjectName(_fromUtf8("button_shoot"))

		self.horizontalLayout_7.addWidget(self.button_shoot)
		self.l_qlaunch = QtGui.QLabel(self.widget)
		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Trebuchet MS"))
		font.setPointSize(16)
		font.setWeight(75)
		font.setBold(True)
		self.l_qlaunch.setFont(font)
		self.l_qlaunch.setStyleSheet(_fromUtf8("color: rgb(225, 225, 225)"))
		self.l_qlaunch.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft)
		self.l_qlaunch.setObjectName(_fromUtf8("l_qlaunch"))

		self.horizontalLayout_7.addWidget(self.l_qlaunch)
		spacerItem = QtGui.QSpacerItem(143, 30, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_7.addItem(spacerItem)
		self.verticalLayout_14 = QtGui.QVBoxLayout()
		self.verticalLayout_14.setSpacing(0)
		self.verticalLayout_14.setObjectName(_fromUtf8("verticalLayout_14"))

		self.b_tearoff = QtGui.QPushButton(self.widget)
		self.b_tearoff.setMaximumSize(QtCore.QSize(20, 20))
		self.b_tearoff.setText(_fromUtf8(""))
		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/gui/open_in_new_window.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_tearoff.setIcon(icon2)
		self.b_tearoff.setIconSize(QtCore.QSize(20, 20))
		self.b_tearoff.setFlat(True)
		self.b_tearoff.setObjectName(_fromUtf8("b_tearoff"))

		self.verticalLayout_14.addWidget(self.b_tearoff)
		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.verticalLayout_14.addItem(spacerItem1)
		self.horizontalLayout_7.addLayout(self.verticalLayout_14)
		self.verticalLayout_10 = QtGui.QVBoxLayout()
		self.verticalLayout_10.setSpacing(0)
		self.verticalLayout_10.setObjectName(_fromUtf8("verticalLayout_10"))

		self.b_close = QtGui.QPushButton(self.widget)
		self.b_close.setMaximumSize(QtCore.QSize(20, 20))
		self.b_close.setText(_fromUtf8(""))
		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/gui/circle_close.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_close.setIcon(icon3)
		self.b_close.setIconSize(QtCore.QSize(20, 20))
		self.b_close.setFlat(True)
		self.b_close.setObjectName(_fromUtf8("b_close"))

		self.verticalLayout_10.addWidget(self.b_close)
		spacerItem2 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.verticalLayout_10.addItem(spacerItem2)
		self.horizontalLayout_7.addLayout(self.verticalLayout_10)
		self.verticalLayout_18.addWidget(self.widget)
		self.widget_2 = QtGui.QWidget(self.centralwidget)
		self.widget_2.setObjectName(_fromUtf8("widget_2"))

		self.verticalLayout_16 = QtGui.QVBoxLayout(self.widget_2)
		self.verticalLayout_16.setSpacing(10)
		self.verticalLayout_16.setMargin(11)
		self.verticalLayout_16.setMargin(0)
		self.verticalLayout_16.setObjectName(_fromUtf8("verticalLayout_16"))

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.verticalLayout_11 = QtGui.QVBoxLayout()
		self.verticalLayout_11.setSpacing(0)
		self.verticalLayout_11.setObjectName(_fromUtf8("verticalLayout_11"))

		self.b_qshot = QtGui.QPushButton(self.widget_2)
		self.b_qshot.setMaximumSize(QtCore.QSize(72, 72))
		self.b_qshot.setStyleSheet(_fromUtf8("QPushButton {\n"
"   padding: 5px;\n"
"}\n"
"QPushButton::hover {\n"
"   border: 1px solid lightBlue;\n"
"   background-color:rgb(76,76,76)\n"
"}\n"
"QPushButton::pressed {\n"
"   border: 1px solid lightBlue;\n"
"   background-color:rgb(90,90,90)\n"
"}"))
		self.b_qshot.setText(_fromUtf8(""))
		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/launcher/film_clapper_black.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_qshot.setIcon(icon4)
		self.b_qshot.setIconSize(QtCore.QSize(64, 64))
		self.b_qshot.setFlat(True)
		self.b_qshot.setObjectName(_fromUtf8("b_qshot"))

		self.verticalLayout_11.addWidget(self.b_qshot)
		self.label_11 = QtGui.QLabel(self.widget_2)
		self.label_11.setAlignment(QtCore.Qt.AlignCenter)
		self.label_11.setObjectName(_fromUtf8("label_11"))

		self.verticalLayout_11.addWidget(self.label_11)
		self.horizontalLayout_4.addLayout(self.verticalLayout_11)
		self.verticalLayout_12 = QtGui.QVBoxLayout()
		self.verticalLayout_12.setSpacing(0)
		self.verticalLayout_12.setObjectName(_fromUtf8("verticalLayout_12"))

		self.b_status = QtGui.QPushButton(self.widget_2)
		self.b_status.setMaximumSize(QtCore.QSize(72, 72))
		self.b_status.setStyleSheet(_fromUtf8("QPushButton {\n"
"   padding: 5px;\n"
"}\n"
"QPushButton::hover {\n"
"   border: 1px solid lightBlue;\n"
"   background-color:rgb(76,76,76)\n"
"}\n"
"QPushButton::pressed {\n"
"   border: 1px solid lightBlue;\n"
"   background-color:rgb(90,90,90)\n"
"}"))
		self.b_status.setText(_fromUtf8(""))
		icon5 = QtGui.QIcon()
		icon5.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/launcher/bar-chart-5-xxl.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_status.setIcon(icon5)
		self.b_status.setIconSize(QtCore.QSize(64, 64))
		self.b_status.setFlat(True)
		self.b_status.setObjectName(_fromUtf8("b_status"))

		self.verticalLayout_12.addWidget(self.b_status)
		self.l_weekly = QtGui.QLabel(self.widget_2)
		self.l_weekly.setAlignment(QtCore.Qt.AlignCenter)
		self.l_weekly.setObjectName(_fromUtf8("l_weekly"))

		self.verticalLayout_12.addWidget(self.l_weekly)
		self.horizontalLayout_4.addLayout(self.verticalLayout_12)
		self.verticalLayout_15 = QtGui.QVBoxLayout()
		self.verticalLayout_15.setSpacing(0)
		self.verticalLayout_15.setObjectName(_fromUtf8("verticalLayout_15"))

		self.b_schedule = QtGui.QPushButton(self.widget_2)
		self.b_schedule.setMaximumSize(QtCore.QSize(72, 72))
		self.b_schedule.setStyleSheet(_fromUtf8("QPushButton {\n"
"   padding: 5px;\n"
"}\n"
"QPushButton::hover {\n"
"   border: 1px solid lightBlue;\n"
"   background-color:rgb(76,76,76)\n"
"}\n"
"QPushButton::pressed {\n"
"   border: 1px solid lightBlue;\n"
"   background-color:rgb(90,90,90)\n"
"}"))
		self.b_schedule.setText(_fromUtf8(""))
		icon6 = QtGui.QIcon()
		icon6.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/launcher/calendar.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_schedule.setIcon(icon6)
		self.b_schedule.setIconSize(QtCore.QSize(64, 64))
		self.b_schedule.setFlat(True)
		self.b_schedule.setObjectName(_fromUtf8("b_schedule"))

		self.verticalLayout_15.addWidget(self.b_schedule)
		self.label_14 = QtGui.QLabel(self.widget_2)
		self.label_14.setAlignment(QtCore.Qt.AlignCenter)
		self.label_14.setObjectName(_fromUtf8("label_14"))

		self.verticalLayout_15.addWidget(self.label_14)
		self.horizontalLayout_4.addLayout(self.verticalLayout_15)
		spacerItem3 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_4.addItem(spacerItem3)
		self.verticalLayout_16.addLayout(self.horizontalLayout_4)
		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.verticalLayout_20 = QtGui.QVBoxLayout()
		self.verticalLayout_20.setSpacing(0)
		self.verticalLayout_20.setObjectName(_fromUtf8("verticalLayout_20"))

		self.horizontalLayout_5.addLayout(self.verticalLayout_20)
		self.verticalLayout_4 = QtGui.QVBoxLayout()
		self.verticalLayout_4.setSpacing(0)
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.b_conform = QtGui.QPushButton(self.widget_2)
		self.b_conform.setMaximumSize(QtCore.QSize(72, 72))
		self.b_conform.setStyleSheet(_fromUtf8("QPushButton {\n"
"   padding: 5px;\n"
"}\n"
"QPushButton::hover {\n"
"   border: 1px solid lightBlue;\n"
"   background-color:rgb(76,76,76)\n"
"}\n"
"QPushButton::pressed {\n"
"   border: 1px solid lightBlue;\n"
"   background-color:rgb(90,90,90)\n"
"}"))
		self.b_conform.setText(_fromUtf8(""))
		icon7 = QtGui.QIcon()
		icon7.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/launcher/conform.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_conform.setIcon(icon7)
		self.b_conform.setIconSize(QtCore.QSize(64, 64))
		self.b_conform.setFlat(True)
		self.b_conform.setObjectName(_fromUtf8("b_conform"))

		self.verticalLayout_4.addWidget(self.b_conform)
		self.label_5 = QtGui.QLabel(self.widget_2)
		self.label_5.setAlignment(QtCore.Qt.AlignCenter)
		self.label_5.setObjectName(_fromUtf8("label_5"))

		self.verticalLayout_4.addWidget(self.label_5)
		self.horizontalLayout_5.addLayout(self.verticalLayout_4)
		self.verticalLayout_13 = QtGui.QVBoxLayout()
		self.verticalLayout_13.setSpacing(0)
		self.verticalLayout_13.setObjectName(_fromUtf8("verticalLayout_13"))

		self.b_moviedrop = QtGui.QPushButton(self.widget_2)
		self.b_moviedrop.setMaximumSize(QtCore.QSize(72, 72))
		self.b_moviedrop.setStyleSheet(_fromUtf8("QPushButton {\n"
"   padding: 5px;\n"
"}\n"
"QPushButton::hover {\n"
"   border: 1px solid lightBlue;\n"
"   background-color:rgb(76,76,76)\n"
"}\n"
"QPushButton::pressed {\n"
"   border: 1px solid lightBlue;\n"
"   background-color:rgb(90,90,90)\n"
"}"))
		self.b_moviedrop.setText(_fromUtf8(""))
		icon8 = QtGui.QIcon()
		icon8.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/launcher/QuickTime.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_moviedrop.setIcon(icon8)
		self.b_moviedrop.setIconSize(QtCore.QSize(60, 64))
		self.b_moviedrop.setFlat(True)
		self.b_moviedrop.setObjectName(_fromUtf8("b_moviedrop"))

		self.verticalLayout_13.addWidget(self.b_moviedrop)
		self.label_13 = QtGui.QLabel(self.widget_2)
		self.label_13.setAlignment(QtCore.Qt.AlignCenter)
		self.label_13.setObjectName(_fromUtf8("label_13"))

		self.verticalLayout_13.addWidget(self.label_13)
		self.horizontalLayout_5.addLayout(self.verticalLayout_13)
		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.b_qtake = QtGui.QPushButton(self.widget_2)
		self.b_qtake.setMaximumSize(QtCore.QSize(72, 72))
		self.b_qtake.setStyleSheet(_fromUtf8("QPushButton {\n"
"   padding: 5px;\n"
"}\n"
"QPushButton::hover {\n"
"   border: 1px solid lightBlue;\n"
"   background-color:rgb(76,76,76)\n"
"}\n"
"QPushButton::pressed {\n"
"   border: 1px solid lightBlue;\n"
"   background-color:rgb(90,90,90)\n"
"}"))
		self.b_qtake.setText(_fromUtf8(""))
		icon9 = QtGui.QIcon()
		icon9.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/launcher/camera.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_qtake.setIcon(icon9)
		self.b_qtake.setIconSize(QtCore.QSize(64, 64))
		self.b_qtake.setFlat(True)
		self.b_qtake.setObjectName(_fromUtf8("b_qtake"))

		self.verticalLayout.addWidget(self.b_qtake)
		self.label_16 = QtGui.QLabel(self.widget_2)
		self.label_16.setAlignment(QtCore.Qt.AlignCenter)
		self.label_16.setObjectName(_fromUtf8("label_16"))

		self.verticalLayout.addWidget(self.label_16)
		self.horizontalLayout_5.addLayout(self.verticalLayout)
		spacerItem4 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_5.addItem(spacerItem4)
		self.verticalLayout_16.addLayout(self.horizontalLayout_5)
		self.horizontalLayout_6 = QtGui.QHBoxLayout()
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		spacerItem5 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_6.addItem(spacerItem5)
		self.verticalLayout_21 = QtGui.QVBoxLayout()
		self.verticalLayout_21.setSpacing(0)
		self.verticalLayout_21.setObjectName(_fromUtf8("verticalLayout_21"))

		self.b_dragonframe = QtGui.QPushButton(self.widget_2)
		self.b_dragonframe.setMaximumSize(QtCore.QSize(72, 72))
		self.b_dragonframe.setStyleSheet(_fromUtf8("QPushButton {\n"
"   padding: 5px;\n"
"}\n"
"QPushButton::hover {\n"
"   border: 1px solid lightBlue;\n"
"   background-color:rgb(76,76,76)\n"
"}\n"
"QPushButton::pressed {\n"
"   border: 1px solid lightBlue;\n"
"   background-color:rgb(90,90,90)\n"
"}"))
		self.b_dragonframe.setText(_fromUtf8(""))
		icon10 = QtGui.QIcon()
		icon10.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/logos/dragonframe.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_dragonframe.setIcon(icon10)
		self.b_dragonframe.setIconSize(QtCore.QSize(64, 64))
		self.b_dragonframe.setFlat(True)
		self.b_dragonframe.setObjectName(_fromUtf8("b_dragonframe"))

		self.verticalLayout_21.addWidget(self.b_dragonframe)
		self.label_18 = QtGui.QLabel(self.widget_2)
		self.label_18.setAlignment(QtCore.Qt.AlignCenter)
		self.label_18.setObjectName(_fromUtf8("label_18"))

		self.verticalLayout_21.addWidget(self.label_18)
		self.label_19 = QtGui.QLabel(self.widget_2)
		self.label_19.setText(_fromUtf8(""))
		self.label_19.setAlignment(QtCore.Qt.AlignCenter)
		self.label_19.setObjectName(_fromUtf8("label_19"))

		self.verticalLayout_21.addWidget(self.label_19)
		self.horizontalLayout_6.addLayout(self.verticalLayout_21)
		self.verticalLayout_17 = QtGui.QVBoxLayout()
		self.verticalLayout_17.setSpacing(0)
		self.verticalLayout_17.setObjectName(_fromUtf8("verticalLayout_17"))

		self.label_15 = QtGui.QLabel(self.widget_2)
		self.label_15.setText(_fromUtf8(""))
		self.label_15.setAlignment(QtCore.Qt.AlignCenter)
		self.label_15.setObjectName(_fromUtf8("label_15"))

		self.verticalLayout_17.addWidget(self.label_15)
		self.horizontalLayout_6.addLayout(self.verticalLayout_17)
		self.verticalLayout_5 = QtGui.QVBoxLayout()
		self.verticalLayout_5.setSpacing(0)
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.b_rv = QtGui.QPushButton(self.widget_2)
		self.b_rv.setMaximumSize(QtCore.QSize(72, 72))
		self.b_rv.setStyleSheet(_fromUtf8("QPushButton {\n"
"   padding: 5px;\n"
"}\n"
"QPushButton::hover {\n"
"   border: 1px solid lightBlue;\n"
"   background-color:rgb(76,76,76)\n"
"}\n"
"QPushButton::pressed {\n"
"   border: 1px solid lightBlue;\n"
"   background-color:rgb(90,90,90)\n"
"}"))
		self.b_rv.setText(_fromUtf8(""))
		icon11 = QtGui.QIcon()
		icon11.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/logos/rv-127x111.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_rv.setIcon(icon11)
		self.b_rv.setIconSize(QtCore.QSize(64, 64))
		self.b_rv.setFlat(True)
		self.b_rv.setObjectName(_fromUtf8("b_rv"))

		self.verticalLayout_5.addWidget(self.b_rv)
		self.label_4 = QtGui.QLabel(self.widget_2)
		self.label_4.setAlignment(QtCore.Qt.AlignCenter)
		self.label_4.setObjectName(_fromUtf8("label_4"))

		self.verticalLayout_5.addWidget(self.label_4)
		self.horizontalLayout_6.addLayout(self.verticalLayout_5)
		spacerItem6 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_6.addItem(spacerItem6)
		self.verticalLayout_16.addLayout(self.horizontalLayout_6)
		self.verticalLayout_18.addWidget(self.widget_2)
		MainWindow.setCentralWidget(self.centralwidget)
		self.actionNuke_7 = QtGui.QAction(MainWindow)
		icon12 = QtGui.QIcon()
		icon12.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/logos/nuke7.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.actionNuke_7.setIcon(icon12)
		self.actionNuke_7.setObjectName(_fromUtf8("actionNuke_7"))

		self.actionNuke_x_7 = QtGui.QAction(MainWindow)
		self.actionNuke_x_7.setIcon(icon12)
		self.actionNuke_x_7.setObjectName(_fromUtf8("actionNuke_x_7"))

		self.actionNuke_8 = QtGui.QAction(MainWindow)
		icon13 = QtGui.QIcon()
		icon13.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/logos/nuke8.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.actionNuke_8.setIcon(icon13)
		self.actionNuke_8.setObjectName(_fromUtf8("actionNuke_8"))

		self.actionNuke_x_8 = QtGui.QAction(MainWindow)
		self.actionNuke_x_8.setIcon(icon13)
		self.actionNuke_x_8.setObjectName(_fromUtf8("actionNuke_x_8"))

		self.actionHiero = QtGui.QAction(MainWindow)
		icon14 = QtGui.QIcon()
		icon14.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/logos/hiero.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.actionHiero.setIcon(icon14)
		self.actionHiero.setObjectName(_fromUtf8("actionHiero"))

		self.actionHieroPlayer = QtGui.QAction(MainWindow)
		self.actionHieroPlayer.setIcon(icon14)
		self.actionHieroPlayer.setObjectName(_fromUtf8("actionHieroPlayer"))


		self.retranslateUi(MainWindow)
		QtCore.QObject.connect(self.b_close, QtCore.SIGNAL(_fromUtf8("clicked()")), MainWindow.hide)
		QtCore.QMetaObject.connectSlotsByName(MainWindow)

	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(QtGui.QApplication.translate("MainWindow", "QLaunch", None, QtGui.QApplication.UnicodeUTF8))
		self.l_qlaunch.setText(QtGui.QApplication.translate("MainWindow", "QLaunch", None, QtGui.QApplication.UnicodeUTF8))
		self.label_11.setText(QtGui.QApplication.translate("MainWindow", "Qshot", None, QtGui.QApplication.UnicodeUTF8))
		self.l_weekly.setText(QtGui.QApplication.translate("MainWindow", "Status", None, QtGui.QApplication.UnicodeUTF8))
		self.label_14.setText(QtGui.QApplication.translate("MainWindow", "Schedule", None, QtGui.QApplication.UnicodeUTF8))
		self.label_5.setText(QtGui.QApplication.translate("MainWindow", "Conform", None, QtGui.QApplication.UnicodeUTF8))
		self.label_13.setText(QtGui.QApplication.translate("MainWindow", "MovieDrop", None, QtGui.QApplication.UnicodeUTF8))
		self.label_16.setText(QtGui.QApplication.translate("MainWindow", "Qtake", None, QtGui.QApplication.UnicodeUTF8))
		self.label_18.setText(QtGui.QApplication.translate("MainWindow", "DragonFrame", None, QtGui.QApplication.UnicodeUTF8))
		self.label_4.setText(QtGui.QApplication.translate("MainWindow", "Rv", None, QtGui.QApplication.UnicodeUTF8))
		self.actionNuke_7.setText(QtGui.QApplication.translate("MainWindow", "Nuke 7", None, QtGui.QApplication.UnicodeUTF8))
		self.actionNuke_x_7.setText(QtGui.QApplication.translate("MainWindow", "Nuke X 7", None, QtGui.QApplication.UnicodeUTF8))
		self.actionNuke_8.setText(QtGui.QApplication.translate("MainWindow", "Nuke 8", None, QtGui.QApplication.UnicodeUTF8))
		self.actionNuke_x_8.setText(QtGui.QApplication.translate("MainWindow", "Nuke X 8", None, QtGui.QApplication.UnicodeUTF8))
		self.actionHiero.setText(QtGui.QApplication.translate("MainWindow", "Hiero", None, QtGui.QApplication.UnicodeUTF8))
		self.actionHieroPlayer.setText(QtGui.QApplication.translate("MainWindow", "HieroPlayer", None, QtGui.QApplication.UnicodeUTF8))

from qshot.qt.widgets.filmstrip import FilmStripButton

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	MainWindow = QtGui.QMainWindow()
	ui = Ui_MainWindow()
	ui.setupUi(MainWindow)
	MainWindow.show()
	sys.exit(app.exec_())

