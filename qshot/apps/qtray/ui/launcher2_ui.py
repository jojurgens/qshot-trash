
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
		self.verticalLayout_18.setContentsMargins(0, 0, 0, 30)
		self.verticalLayout_18.setObjectName(_fromUtf8("verticalLayout_18"))


		self.widget = QtGui.QWidget(self.centralwidget)
		self.widget.setMaximumSize(QtCore.QSize(16777215, 54))
		self.widget.setStyleSheet(_fromUtf8("background-color:rgb(51,51,51)"))
		self.widget.setObjectName(_fromUtf8("widget"))


		self.horizontalLayout_7 = QtGui.QHBoxLayout(self.widget)
		self.horizontalLayout_7.setContentsMargins(5, 4, 3, -1)
		self.horizontalLayout_7.setObjectName(_fromUtf8("horizontalLayout_7"))


		self.button_shoot = FilmStripButton(self.widget)
		self.button_shoot.setMinimumSize(QtCore.QSize(41, 41))
		self.button_shoot.setMaximumSize(QtCore.QSize(41, 41))
		self.button_shoot.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_shoot.setText(_fromUtf8(""))
		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/qvisten/cow_big.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_shoot.setIcon(icon1)
		self.button_shoot.setIconSize(QtCore.QSize(92, 92))
		self.button_shoot.setFlat(True)
		self.button_shoot.setObjectName(_fromUtf8("button_shoot"))


		self.horizontalLayout_7.addWidget(self.button_shoot)
		self.l_qlaunch = QtGui.QLabel(self.widget)
		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Trebuchet MS"))
		font.setPointSize(16)
		font.setBold(True)
		font.setWeight(75)
		self.l_qlaunch.setFont(font)
		self.l_qlaunch.setStyleSheet(_fromUtf8("color: rgb(225, 225, 225)"))
		self.l_qlaunch.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft)
		self.l_qlaunch.setObjectName(_fromUtf8("l_qlaunch"))


		self.horizontalLayout_7.addWidget(self.l_qlaunch)
		spacerItem = QtGui.QSpacerItem(143, 30, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_7.addItem(spacerItem)
		self.verticalLayout_22 = QtGui.QVBoxLayout()
		self.verticalLayout_22.setSpacing(0)
		self.verticalLayout_22.setObjectName(_fromUtf8("verticalLayout_22"))


		self.b_tearoff = QtGui.QPushButton(self.widget)
		self.b_tearoff.setMaximumSize(QtCore.QSize(20, 20))
		self.b_tearoff.setText(_fromUtf8(""))
		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/gui/open_in_new_window.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_tearoff.setIcon(icon2)
		self.b_tearoff.setIconSize(QtCore.QSize(20, 20))
		self.b_tearoff.setFlat(True)
		self.b_tearoff.setObjectName(_fromUtf8("b_tearoff"))


		self.verticalLayout_22.addWidget(self.b_tearoff)
		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.verticalLayout_22.addItem(spacerItem1)
		self.horizontalLayout_7.addLayout(self.verticalLayout_22)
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
		self.verticalLayout_16.setSpacing(6)
		self.verticalLayout_16.setContentsMargins(11, 0, 11, 0)
		self.verticalLayout_16.setObjectName(_fromUtf8("verticalLayout_16"))


		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setSpacing(12)
		self.horizontalLayout_4.setMargin(0)
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))


		self.widget_qshot = QtGui.QWidget(self.widget_2)
		self.widget_qshot.setMinimumSize(QtCore.QSize(80, 104))
		self.widget_qshot.setObjectName(_fromUtf8("widget_qshot"))


		self.verticalLayout_3 = QtGui.QVBoxLayout(self.widget_qshot)
		self.verticalLayout_3.setSpacing(0)
		self.verticalLayout_3.setContentsMargins(5, 0, 0, 0)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))


		self.b_qshot = QtGui.QPushButton(self.widget_qshot)
		self.b_qshot.setMaximumSize(QtCore.QSize(70, 70))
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


		self.verticalLayout_3.addWidget(self.b_qshot)
		self.l_qshot = QtGui.QPushButton(self.widget_qshot)
		self.l_qshot.setMinimumSize(QtCore.QSize(65, 18))
		self.l_qshot.setMaximumSize(QtCore.QSize(65, 18))
		self.l_qshot.setStyleSheet(_fromUtf8("QPushButton{\n"
"    color:white;\n"
" }QPushButton::pressed {\n"
"    border: 1px transparent;\n"
" }"))
		self.l_qshot.setFlat(True)
		self.l_qshot.setObjectName(_fromUtf8("l_qshot"))


		self.verticalLayout_3.addWidget(self.l_qshot)
		self.l_qshot2 = QtGui.QLabel(self.widget_qshot)
		self.l_qshot2.setMinimumSize(QtCore.QSize(0, 13))
		self.l_qshot2.setMaximumSize(QtCore.QSize(16777215, 13))
		self.l_qshot2.setStyleSheet(_fromUtf8("color:gray"))
		self.l_qshot2.setText(_fromUtf8(""))
		self.l_qshot2.setAlignment(QtCore.Qt.AlignCenter)
		self.l_qshot2.setObjectName(_fromUtf8("l_qshot2"))


		self.verticalLayout_3.addWidget(self.l_qshot2)
		self.horizontalLayout_4.addWidget(self.widget_qshot)
		self.verticalLayout_13 = QtGui.QVBoxLayout()
		self.verticalLayout_13.setSpacing(0)
		self.verticalLayout_13.setObjectName(_fromUtf8("verticalLayout_13"))


		self.b_moviedrop = QtGui.QPushButton(self.widget_2)
		self.b_moviedrop.setMinimumSize(QtCore.QSize(70, 70))
		self.b_moviedrop.setMaximumSize(QtCore.QSize(70, 70))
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
		icon5 = QtGui.QIcon()
		icon5.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/launcher/QuickTime.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_moviedrop.setIcon(icon5)
		self.b_moviedrop.setIconSize(QtCore.QSize(64, 64))
		self.b_moviedrop.setFlat(True)
		self.b_moviedrop.setObjectName(_fromUtf8("b_moviedrop"))


		self.verticalLayout_13.addWidget(self.b_moviedrop)
		self.label_13 = QtGui.QLabel(self.widget_2)
		self.label_13.setMinimumSize(QtCore.QSize(65, 18))
		self.label_13.setMaximumSize(QtCore.QSize(65, 18))
		self.label_13.setAlignment(QtCore.Qt.AlignCenter)
		self.label_13.setObjectName(_fromUtf8("label_13"))


		self.verticalLayout_13.addWidget(self.label_13)
		self.l_maya2_3 = QtGui.QLabel(self.widget_2)
		self.l_maya2_3.setMinimumSize(QtCore.QSize(0, 13))
		self.l_maya2_3.setMaximumSize(QtCore.QSize(16777215, 13))
		self.l_maya2_3.setStyleSheet(_fromUtf8("color:gray"))
		self.l_maya2_3.setText(_fromUtf8(""))
		self.l_maya2_3.setAlignment(QtCore.Qt.AlignCenter)
		self.l_maya2_3.setObjectName(_fromUtf8("l_maya2_3"))


		self.verticalLayout_13.addWidget(self.l_maya2_3)
		self.horizontalLayout_4.addLayout(self.verticalLayout_13)
		self.verticalLayout_14 = QtGui.QVBoxLayout()
		self.verticalLayout_14.setSpacing(0)
		self.verticalLayout_14.setObjectName(_fromUtf8("verticalLayout_14"))


		self.b_conform = QtGui.QPushButton(self.widget_2)
		self.b_conform.setMinimumSize(QtCore.QSize(70, 70))
		self.b_conform.setMaximumSize(QtCore.QSize(70, 70))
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
		icon6 = QtGui.QIcon()
		icon6.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/launcher/conform.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_conform.setIcon(icon6)
		self.b_conform.setIconSize(QtCore.QSize(64, 64))
		self.b_conform.setFlat(True)
		self.b_conform.setObjectName(_fromUtf8("b_conform"))


		self.verticalLayout_14.addWidget(self.b_conform)
		self.label_5 = QtGui.QLabel(self.widget_2)
		self.label_5.setMinimumSize(QtCore.QSize(65, 18))
		self.label_5.setMaximumSize(QtCore.QSize(65, 18))
		self.label_5.setAlignment(QtCore.Qt.AlignCenter)
		self.label_5.setObjectName(_fromUtf8("label_5"))


		self.verticalLayout_14.addWidget(self.label_5)
		self.l_maya2_4 = QtGui.QLabel(self.widget_2)
		self.l_maya2_4.setMinimumSize(QtCore.QSize(0, 13))
		self.l_maya2_4.setMaximumSize(QtCore.QSize(16777215, 13))
		self.l_maya2_4.setStyleSheet(_fromUtf8("color:gray"))
		self.l_maya2_4.setText(_fromUtf8(""))
		self.l_maya2_4.setAlignment(QtCore.Qt.AlignCenter)
		self.l_maya2_4.setObjectName(_fromUtf8("l_maya2_4"))


		self.verticalLayout_14.addWidget(self.l_maya2_4)
		self.horizontalLayout_4.addLayout(self.verticalLayout_14)
		self.verticalLayout_16.addLayout(self.horizontalLayout_4)
		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setSpacing(12)
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))


		self.verticalLayout_12 = QtGui.QVBoxLayout()
		self.verticalLayout_12.setObjectName(_fromUtf8("verticalLayout_12"))


		self.b_qtake = QtGui.QPushButton(self.widget_2)
		self.b_qtake.setMinimumSize(QtCore.QSize(70, 70))
		self.b_qtake.setMaximumSize(QtCore.QSize(70, 70))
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
		icon7 = QtGui.QIcon()
		icon7.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/launcher/camera.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_qtake.setIcon(icon7)
		self.b_qtake.setIconSize(QtCore.QSize(64, 64))
		self.b_qtake.setFlat(True)
		self.b_qtake.setObjectName(_fromUtf8("b_qtake"))


		self.verticalLayout_12.addWidget(self.b_qtake)
		self.label_12 = QtGui.QLabel(self.widget_2)
		self.label_12.setMinimumSize(QtCore.QSize(0, 18))
		self.label_12.setMaximumSize(QtCore.QSize(16777215, 18))
		self.label_12.setAlignment(QtCore.Qt.AlignCenter)
		self.label_12.setObjectName(_fromUtf8("label_12"))


		self.verticalLayout_12.addWidget(self.label_12)
		self.horizontalLayout_5.addLayout(self.verticalLayout_12)
		self.verticalLayout_17 = QtGui.QVBoxLayout()
		self.verticalLayout_17.setObjectName(_fromUtf8("verticalLayout_17"))


		self.b_taskstatus = QtGui.QPushButton(self.widget_2)
		self.b_taskstatus.setMinimumSize(QtCore.QSize(70, 70))
		self.b_taskstatus.setMaximumSize(QtCore.QSize(70, 70))
		self.b_taskstatus.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.b_taskstatus.setText(_fromUtf8(""))
		icon8 = QtGui.QIcon()
		icon8.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/launcher/bar-chart-5-xxl.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_taskstatus.setIcon(icon8)
		self.b_taskstatus.setIconSize(QtCore.QSize(64, 64))
		self.b_taskstatus.setFlat(True)
		self.b_taskstatus.setObjectName(_fromUtf8("b_taskstatus"))


		self.verticalLayout_17.addWidget(self.b_taskstatus)
		self.label_16 = QtGui.QLabel(self.widget_2)
		self.label_16.setMinimumSize(QtCore.QSize(0, 18))
		self.label_16.setMaximumSize(QtCore.QSize(16777215, 18))
		self.label_16.setAlignment(QtCore.Qt.AlignCenter)
		self.label_16.setObjectName(_fromUtf8("label_16"))


		self.verticalLayout_17.addWidget(self.label_16)
		self.horizontalLayout_5.addLayout(self.verticalLayout_17)
		self.verticalLayout_15 = QtGui.QVBoxLayout()
		self.verticalLayout_15.setObjectName(_fromUtf8("verticalLayout_15"))


		self.b_create_project = QtGui.QPushButton(self.widget_2)
		self.b_create_project.setMinimumSize(QtCore.QSize(70, 70))
		self.b_create_project.setMaximumSize(QtCore.QSize(70, 70))
		self.b_create_project.setStyleSheet(_fromUtf8("QPushButton {\n"
"   padding: 5px;\n"
"}\n"
"QPushButton::hover {\n"
"   border: 1px solid lightBlue;\n"
"   background-color:rgb(76,76,76)\n"
"}\n"
"QPushButton::pressed {\n"
"   border: 1px solid lightBlue;\n"
"   background-color:rgb(90,90,90)\n"
"}\n"
"QPushButton::menu-indicator {\n"
"                    image: url(:ice.png);\n"
"                    subcontrol-origin: 666;\n"
"                    subcontrol-position: right bottom;\n"
"                    left: 6666px;\n"
"                }"))
		self.b_create_project.setText(_fromUtf8(""))
		icon9 = QtGui.QIcon()
		icon9.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/launcher/tools.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_create_project.setIcon(icon9)
		self.b_create_project.setIconSize(QtCore.QSize(64, 64))
		self.b_create_project.setFlat(True)
		self.b_create_project.setObjectName(_fromUtf8("b_create_project"))


		self.verticalLayout_15.addWidget(self.b_create_project)
		self.label_17 = QtGui.QLabel(self.widget_2)
		self.label_17.setMinimumSize(QtCore.QSize(0, 18))
		self.label_17.setMaximumSize(QtCore.QSize(16777215, 18))
		self.label_17.setAlignment(QtCore.Qt.AlignCenter)
		self.label_17.setObjectName(_fromUtf8("label_17"))


		self.verticalLayout_15.addWidget(self.label_17)
		self.horizontalLayout_5.addLayout(self.verticalLayout_15)
		self.verticalLayout_16.addLayout(self.horizontalLayout_5)
		spacerItem3 = QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.verticalLayout_16.addItem(spacerItem3)
		self.line = QtGui.QFrame(self.widget_2)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))


		self.verticalLayout_16.addWidget(self.line)
		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setSpacing(12)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))


		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setSpacing(0)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))


		self.b_maya = QtGui.QPushButton(self.widget_2)
		self.b_maya.setMinimumSize(QtCore.QSize(70, 70))
		self.b_maya.setMaximumSize(QtCore.QSize(70, 70))
		self.b_maya.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.b_maya.setText(_fromUtf8(""))
		icon10 = QtGui.QIcon()
		icon10.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/logos/maya.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_maya.setIcon(icon10)
		self.b_maya.setIconSize(QtCore.QSize(64, 64))
		self.b_maya.setFlat(True)
		self.b_maya.setObjectName(_fromUtf8("b_maya"))


		self.verticalLayout_2.addWidget(self.b_maya)
		self.l_maya = QtGui.QPushButton(self.widget_2)
		self.l_maya.setMaximumSize(QtCore.QSize(65, 18))
		self.l_maya.setStyleSheet(_fromUtf8("QPushButton{\n"
"    color:white;\n"
" }QPushButton::pressed {\n"
"    border: 1px transparent;\n"
" }"))
		self.l_maya.setFlat(True)
		self.l_maya.setObjectName(_fromUtf8("l_maya"))


		self.verticalLayout_2.addWidget(self.l_maya)
		self.l_maya2 = QtGui.QLabel(self.widget_2)
		self.l_maya2.setMaximumSize(QtCore.QSize(16777215, 13))
		self.l_maya2.setStyleSheet(_fromUtf8("color:gray"))
		self.l_maya2.setText(_fromUtf8(""))
		self.l_maya2.setAlignment(QtCore.Qt.AlignCenter)
		self.l_maya2.setObjectName(_fromUtf8("l_maya2"))


		self.verticalLayout_2.addWidget(self.l_maya2)
		self.horizontalLayout.addLayout(self.verticalLayout_2)
		self.verticalLayout_4 = QtGui.QVBoxLayout()
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))


		self.b_rv = QtGui.QPushButton(self.widget_2)
		self.b_rv.setMinimumSize(QtCore.QSize(70, 70))
		self.b_rv.setMaximumSize(QtCore.QSize(70, 70))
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


		self.verticalLayout_4.addWidget(self.b_rv)
		self.ll_nuk_3 = QtGui.QPushButton(self.widget_2)
		self.ll_nuk_3.setMaximumSize(QtCore.QSize(16777215, 18))
		self.ll_nuk_3.setStyleSheet(_fromUtf8("QPushButton{\n"
"    color:white;\n"
" }QPushButton::pressed {\n"
"    border: 1px transparent;\n"
" }"))
		self.ll_nuk_3.setFlat(True)
		self.ll_nuk_3.setObjectName(_fromUtf8("ll_nuk_3"))


		self.verticalLayout_4.addWidget(self.ll_nuk_3)
		self.label_2 = QtGui.QLabel(self.widget_2)
		self.label_2.setMaximumSize(QtCore.QSize(16777215, 9))
		self.label_2.setText(_fromUtf8(""))
		self.label_2.setObjectName(_fromUtf8("label_2"))


		self.verticalLayout_4.addWidget(self.label_2)
		self.horizontalLayout.addLayout(self.verticalLayout_4)
		self.verticalLayout_9 = QtGui.QVBoxLayout()
		self.verticalLayout_9.setObjectName(_fromUtf8("verticalLayout_9"))


		self.b_nuke = QtGui.QPushButton(self.widget_2)
		self.b_nuke.setMinimumSize(QtCore.QSize(70, 70))
		self.b_nuke.setMaximumSize(QtCore.QSize(70, 70))
		self.b_nuke.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.b_nuke.setText(_fromUtf8(""))
		icon12 = QtGui.QIcon()
		icon12.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/logos/nuke7.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_nuke.setIcon(icon12)
		self.b_nuke.setIconSize(QtCore.QSize(64, 64))
		self.b_nuke.setFlat(True)
		self.b_nuke.setObjectName(_fromUtf8("b_nuke"))


		self.verticalLayout_9.addWidget(self.b_nuke)
		self.l_nuke = QtGui.QPushButton(self.widget_2)
		self.l_nuke.setMaximumSize(QtCore.QSize(65, 18))
		self.l_nuke.setStyleSheet(_fromUtf8("QPushButton{\n"
"    color:white;\n"
" }QPushButton::pressed {\n"
"    border: 1px transparent;\n"
" }"))
		self.l_nuke.setFlat(True)
		self.l_nuke.setObjectName(_fromUtf8("l_nuke"))


		self.verticalLayout_9.addWidget(self.l_nuke)
		self.label_3 = QtGui.QLabel(self.widget_2)
		self.label_3.setMaximumSize(QtCore.QSize(16777215, 9))
		self.label_3.setText(_fromUtf8(""))
		self.label_3.setObjectName(_fromUtf8("label_3"))


		self.verticalLayout_9.addWidget(self.label_3)
		self.horizontalLayout.addLayout(self.verticalLayout_9)
		self.verticalLayout_16.addLayout(self.horizontalLayout)
		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setSpacing(12)
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))


		self.verticalLayout_5 = QtGui.QVBoxLayout()
		self.verticalLayout_5.setSpacing(0)
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))


		self.b_qube = QtGui.QPushButton(self.widget_2)
		self.b_qube.setMinimumSize(QtCore.QSize(70, 70))
		self.b_qube.setMaximumSize(QtCore.QSize(70, 70))
		self.b_qube.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.b_qube.setText(_fromUtf8(""))
		icon13 = QtGui.QIcon()
		icon13.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/logos/qube.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_qube.setIcon(icon13)
		self.b_qube.setIconSize(QtCore.QSize(64, 64))
		self.b_qube.setFlat(True)
		self.b_qube.setObjectName(_fromUtf8("b_qube"))


		self.verticalLayout_5.addWidget(self.b_qube)
		self.l_qube = QtGui.QPushButton(self.widget_2)
		self.l_qube.setMinimumSize(QtCore.QSize(0, 20))
		self.l_qube.setMaximumSize(QtCore.QSize(65, 18))
		self.l_qube.setStyleSheet(_fromUtf8("QPushButton{\n"
"    color:white;\n"
" }QPushButton::pressed {\n"
"    border: 1px transparent;\n"
" }"))
		self.l_qube.setFlat(True)
		self.l_qube.setObjectName(_fromUtf8("l_qube"))


		self.verticalLayout_5.addWidget(self.l_qube)
		self.l_qube2 = QtGui.QLabel(self.widget_2)
		self.l_qube2.setMaximumSize(QtCore.QSize(16777215, 13))
		self.l_qube2.setStyleSheet(_fromUtf8("color:gray"))
		self.l_qube2.setText(_fromUtf8(""))
		self.l_qube2.setAlignment(QtCore.Qt.AlignCenter)
		self.l_qube2.setObjectName(_fromUtf8("l_qube2"))


		self.verticalLayout_5.addWidget(self.l_qube2)
		self.horizontalLayout_2.addLayout(self.verticalLayout_5)
		self.verticalLayout_6 = QtGui.QVBoxLayout()
		self.verticalLayout_6.setObjectName(_fromUtf8("verticalLayout_6"))


		self.b_qubelockerxx = QtGui.QPushButton(self.widget_2)
		self.b_qubelockerxx.setMinimumSize(QtCore.QSize(70, 70))
		self.b_qubelockerxx.setMaximumSize(QtCore.QSize(70, 70))
		self.b_qubelockerxx.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.b_qubelockerxx.setText(_fromUtf8(""))
		self.b_qubelockerxx.setIconSize(QtCore.QSize(64, 64))
		self.b_qubelockerxx.setFlat(True)
		self.b_qubelockerxx.setObjectName(_fromUtf8("b_qubelockerxx"))


		self.verticalLayout_6.addWidget(self.b_qubelockerxx)
		self.l_nukex = QtGui.QPushButton(self.widget_2)
		self.l_nukex.setMaximumSize(QtCore.QSize(65, 18))
		self.l_nukex.setStyleSheet(_fromUtf8("QPushButton{\n"
"    color:white;\n"
" }QPushButton::pressed {\n"
"    border: 1px transparent;\n"
" }"))
		self.l_nukex.setText(_fromUtf8(""))
		self.l_nukex.setFlat(True)
		self.l_nukex.setObjectName(_fromUtf8("l_nukex"))


		self.verticalLayout_6.addWidget(self.l_nukex)
		self.label_4 = QtGui.QLabel(self.widget_2)
		self.label_4.setMaximumSize(QtCore.QSize(16777215, 9))
		self.label_4.setText(_fromUtf8(""))
		self.label_4.setObjectName(_fromUtf8("label_4"))


		self.verticalLayout_6.addWidget(self.label_4)
		self.horizontalLayout_2.addLayout(self.verticalLayout_6)
		self.verticalLayout_11 = QtGui.QVBoxLayout()
		self.verticalLayout_11.setObjectName(_fromUtf8("verticalLayout_11"))


		self.b_qwiki = QtGui.QPushButton(self.widget_2)
		self.b_qwiki.setMinimumSize(QtCore.QSize(70, 70))
		self.b_qwiki.setMaximumSize(QtCore.QSize(70, 70))
		self.b_qwiki.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.b_qwiki.setText(_fromUtf8(""))
		icon14 = QtGui.QIcon()
		icon14.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/logos/wiki.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_qwiki.setIcon(icon14)
		self.b_qwiki.setIconSize(QtCore.QSize(64, 64))
		self.b_qwiki.setFlat(True)
		self.b_qwiki.setObjectName(_fromUtf8("b_qwiki"))


		self.verticalLayout_11.addWidget(self.b_qwiki)
		self.l_qwiki = QtGui.QPushButton(self.widget_2)
		self.l_qwiki.setMaximumSize(QtCore.QSize(65, 18))
		self.l_qwiki.setStyleSheet(_fromUtf8("QPushButton{\n"
"    color:white;\n"
" }QPushButton::pressed {\n"
"    border: 1px transparent;\n"
" }"))
		self.l_qwiki.setFlat(True)
		self.l_qwiki.setObjectName(_fromUtf8("l_qwiki"))


		self.verticalLayout_11.addWidget(self.l_qwiki)
		self.l_qwiki2_2 = QtGui.QLabel(self.widget_2)
		self.l_qwiki2_2.setMaximumSize(QtCore.QSize(16777215, 9))
		self.l_qwiki2_2.setText(_fromUtf8(""))
		self.l_qwiki2_2.setObjectName(_fromUtf8("l_qwiki2_2"))


		self.verticalLayout_11.addWidget(self.l_qwiki2_2)
		self.horizontalLayout_2.addLayout(self.verticalLayout_11)
		self.verticalLayout_16.addLayout(self.horizontalLayout_2)
		self.line_2 = QtGui.QFrame(self.widget_2)
		self.line_2.setFrameShape(QtGui.QFrame.HLine)
		self.line_2.setFrameShadow(QtGui.QFrame.Sunken)
		self.line_2.setObjectName(_fromUtf8("line_2"))


		self.verticalLayout_16.addWidget(self.line_2)
		self.horizontalLayout_6 = QtGui.QHBoxLayout()
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))


		self.b_mari = QtGui.QPushButton(self.widget_2)
		self.b_mari.setMinimumSize(QtCore.QSize(40, 40))
		self.b_mari.setMaximumSize(QtCore.QSize(32, 32))
		self.b_mari.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.b_mari.setText(_fromUtf8(""))
		icon15 = QtGui.QIcon()
		icon15.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/logos/mari.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_mari.setIcon(icon15)
		self.b_mari.setIconSize(QtCore.QSize(40, 40))
		self.b_mari.setFlat(True)
		self.b_mari.setObjectName(_fromUtf8("b_mari"))


		self.horizontalLayout_6.addWidget(self.b_mari)
		self.b_zbrush = QtGui.QPushButton(self.widget_2)
		self.b_zbrush.setMinimumSize(QtCore.QSize(40, 40))
		self.b_zbrush.setMaximumSize(QtCore.QSize(32, 32))
		self.b_zbrush.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.b_zbrush.setText(_fromUtf8(""))
		icon16 = QtGui.QIcon()
		icon16.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/logos/zbrush.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_zbrush.setIcon(icon16)
		self.b_zbrush.setIconSize(QtCore.QSize(40, 40))
		self.b_zbrush.setFlat(True)
		self.b_zbrush.setObjectName(_fromUtf8("b_zbrush"))


		self.horizontalLayout_6.addWidget(self.b_zbrush)
		self.b_dragonframe = QtGui.QPushButton(self.widget_2)
		self.b_dragonframe.setMinimumSize(QtCore.QSize(40, 40))
		self.b_dragonframe.setMaximumSize(QtCore.QSize(32, 32))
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
		icon17 = QtGui.QIcon()
		icon17.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/logos/dragonframe.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_dragonframe.setIcon(icon17)
		self.b_dragonframe.setIconSize(QtCore.QSize(40, 40))
		self.b_dragonframe.setFlat(True)
		self.b_dragonframe.setObjectName(_fromUtf8("b_dragonframe"))


		self.horizontalLayout_6.addWidget(self.b_dragonframe)
		self.b_qubelocker = QtGui.QPushButton(self.widget_2)
		self.b_qubelocker.setMinimumSize(QtCore.QSize(40, 40))
		self.b_qubelocker.setMaximumSize(QtCore.QSize(32, 32))
		self.b_qubelocker.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.b_qubelocker.setText(_fromUtf8(""))
		icon18 = QtGui.QIcon()
		icon18.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/logos/qubelocker.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_qubelocker.setIcon(icon18)
		self.b_qubelocker.setIconSize(QtCore.QSize(40, 40))
		self.b_qubelocker.setFlat(True)
		self.b_qubelocker.setObjectName(_fromUtf8("b_qubelocker"))


		self.horizontalLayout_6.addWidget(self.b_qubelocker)
		self.b_toonboom = QtGui.QPushButton(self.widget_2)
		self.b_toonboom.setMinimumSize(QtCore.QSize(40, 40))
		self.b_toonboom.setMaximumSize(QtCore.QSize(32, 32))
		self.b_toonboom.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.b_toonboom.setText(_fromUtf8(""))
		icon19 = QtGui.QIcon()
		icon19.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/logos/toonboom_square.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_toonboom.setIcon(icon19)
		self.b_toonboom.setIconSize(QtCore.QSize(40, 40))
		self.b_toonboom.setFlat(True)
		self.b_toonboom.setObjectName(_fromUtf8("b_toonboom"))


		self.horizontalLayout_6.addWidget(self.b_toonboom)
		self.verticalLayout_16.addLayout(self.horizontalLayout_6)
		self.verticalLayout_18.addWidget(self.widget_2)
		MainWindow.setCentralWidget(self.centralwidget)

		self.retranslateUi(MainWindow)
		QtCore.QObject.connect(self.b_close, QtCore.SIGNAL(_fromUtf8("clicked()")), MainWindow.hide)
		QtCore.QMetaObject.connectSlotsByName(MainWindow)

	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(_translate("MainWindow", "QLaunch", None))
		self.l_qlaunch.setText(_translate("MainWindow", "QLaunch", None))
		self.l_qshot.setText(_translate("MainWindow", "Qshot", None))
		self.label_13.setText(_translate("MainWindow", "MovieDrop", None))
		self.label_5.setText(_translate("MainWindow", "Conform", None))
		self.label_12.setText(_translate("MainWindow", "Qtake", None))
		self.label_16.setText(_translate("MainWindow", "Status", None))
		self.label_17.setText(_translate("MainWindow", "Tools", None))
		self.l_maya.setText(_translate("MainWindow", "Maya", None))
		self.ll_nuk_3.setText(_translate("MainWindow", "Rv", None))
		self.l_nuke.setText(_translate("MainWindow", "Nuke", None))
		self.l_qube.setText(_translate("MainWindow", "Qube", None))
		self.l_qwiki.setText(_translate("MainWindow", "Qwiki", None))

from qshot.qt.widgets.filmstrip import FilmStripButton

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	MainWindow = QtGui.QMainWindow()
	ui = Ui_MainWindow()
	ui.setupUi(MainWindow)
	MainWindow.show()
	sys.exit(app.exec_())

