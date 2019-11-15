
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
		MainWindow.setMinimumSize(QtCore.QSize(0, 0))
		MainWindow.setMaximumSize(QtCore.QSize(16777215, 16777215))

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
		icon.addPixmap(QtGui.QPixmap(_fromUtf8(ROOT_PACKAGE+"/icons/icons/qvisten/qvistenGreen.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		MainWindow.setWindowIcon(icon)
		MainWindow.setUnifiedTitleAndToolBarOnMac(False)

		self.centralwidget = QtGui.QWidget(MainWindow)
		self.centralwidget.setMinimumSize(QtCore.QSize(269, 580))
		self.centralwidget.setMaximumSize(QtCore.QSize(269, 580))
		self.centralwidget.setObjectName(_fromUtf8("centralwidget"))

		self.verticalLayout_18 = QtGui.QVBoxLayout(self.centralwidget)
		self.verticalLayout_18.setMargin(0)
		self.verticalLayout_18.setObjectName(_fromUtf8("verticalLayout_18"))

		self.widget = QtGui.QWidget(self.centralwidget)
		self.widget.setMinimumSize(QtCore.QSize(0, 54))
		self.widget.setMaximumSize(QtCore.QSize(16777215, 54))
		self.widget.setStyleSheet(_fromUtf8("background-color:rgb(51,51,51)"))
		self.widget.setObjectName(_fromUtf8("widget"))

		self.horizontalLayout_7 = QtGui.QHBoxLayout(self.widget)
		self.horizontalLayout_7.setContentsMargins(5, 3, 3, 2)
		self.horizontalLayout_7.setObjectName(_fromUtf8("horizontalLayout_7"))

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		spacerItem = QtGui.QSpacerItem(10, 1, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.verticalLayout.addItem(spacerItem)

		self.logoButton = QtGui.QPushButton(self.widget)
		self.logoButton.setMinimumSize(QtCore.QSize(41, 41))
		self.logoButton.setMaximumSize(QtCore.QSize(41, 41))
		self.logoButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.logoButton.setText(_fromUtf8(""))

		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8(ROOT_PACKAGE+"/icons/launcher/launch.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.logoButton.setIcon(icon1)
		self.logoButton.setIconSize(QtCore.QSize(43, 39))
		self.logoButton.setFlat(True)
		self.logoButton.setObjectName(_fromUtf8("logoButton"))
		self.verticalLayout.addWidget(self.logoButton)
		self.horizontalLayout_3.addLayout(self.verticalLayout)

		self.verticalLayout_7 = QtGui.QVBoxLayout()
		self.verticalLayout_7.setSpacing(0)
		self.verticalLayout_7.setObjectName(_fromUtf8("verticalLayout_7"))

		spacerItem1 = QtGui.QSpacerItem(20, 26, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_7.addItem(spacerItem1)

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
		self.verticalLayout_7.addWidget(self.l_qlaunch)

		spacerItem2 = QtGui.QSpacerItem(20, 13, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_7.addItem(spacerItem2)
		self.horizontalLayout_3.addLayout(self.verticalLayout_7)
		self.horizontalLayout_7.addLayout(self.horizontalLayout_3)

		spacerItem3 = QtGui.QSpacerItem(143, 30, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_7.addItem(spacerItem3)

		self.verticalLayout_22 = QtGui.QVBoxLayout()
		self.verticalLayout_22.setSpacing(0)
		self.verticalLayout_22.setObjectName(_fromUtf8("verticalLayout_22"))

		self.b_tearoff = QtGui.QPushButton(self.widget)
		self.b_tearoff.setMaximumSize(QtCore.QSize(20, 20))
		self.b_tearoff.setText(_fromUtf8(""))

		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(_fromUtf8(ROOT_PACKAGE+"/icons/gui/open_in_new_window.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_tearoff.setIcon(icon2)
		self.b_tearoff.setIconSize(QtCore.QSize(20, 20))
		self.b_tearoff.setFlat(True)
		self.b_tearoff.setObjectName(_fromUtf8("b_tearoff"))
		self.verticalLayout_22.addWidget(self.b_tearoff)

		spacerItem4 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.verticalLayout_22.addItem(spacerItem4)
		self.horizontalLayout_7.addLayout(self.verticalLayout_22)

		self.verticalLayout_10 = QtGui.QVBoxLayout()
		self.verticalLayout_10.setSpacing(0)
		self.verticalLayout_10.setObjectName(_fromUtf8("verticalLayout_10"))

		self.b_close = QtGui.QPushButton(self.widget)
		self.b_close.setMaximumSize(QtCore.QSize(20, 20))
		self.b_close.setText(_fromUtf8(""))

		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(_fromUtf8(ROOT_PACKAGE+"/icons/gui/circle_close.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_close.setIcon(icon3)
		self.b_close.setIconSize(QtCore.QSize(20, 20))
		self.b_close.setFlat(True)
		self.b_close.setObjectName(_fromUtf8("b_close"))
		self.verticalLayout_10.addWidget(self.b_close)

		spacerItem5 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.verticalLayout_10.addItem(spacerItem5)
		self.horizontalLayout_7.addLayout(self.verticalLayout_10)
		self.verticalLayout_18.addWidget(self.widget)

		self.widget_2 = QtGui.QWidget(self.centralwidget)
		self.widget_2.setObjectName(_fromUtf8("widget_2"))

		self.verticalLayout_16 = QtGui.QVBoxLayout(self.widget_2)
		self.verticalLayout_16.setContentsMargins(11, 0, 11, 0)
		self.verticalLayout_16.setSpacing(6)
		self.verticalLayout_16.setObjectName(_fromUtf8("verticalLayout_16"))

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setSpacing(12)
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.widget_qshot = QtGui.QWidget(self.widget_2)
		self.widget_qshot.setMinimumSize(QtCore.QSize(73, 104))
		self.widget_qshot.setObjectName(_fromUtf8("widget_qshot"))

		self.verticalLayout_3 = QtGui.QVBoxLayout(self.widget_qshot)
		self.verticalLayout_3.setContentsMargins(5, 0, 0, 0)
		self.verticalLayout_3.setSpacing(0)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.b_qshot3 = QtGui.QPushButton(self.widget_qshot)
		self.b_qshot3.setMaximumSize(QtCore.QSize(70, 70))
		self.b_qshot3.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.b_qshot3.setText(_fromUtf8(""))

		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(_fromUtf8(ROOT_PACKAGE+"/icons/launcher/film_clapper_black.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_qshot3.setIcon(icon4)
		self.b_qshot3.setIconSize(QtCore.QSize(64, 64))
		self.b_qshot3.setFlat(True)
		self.b_qshot3.setObjectName(_fromUtf8("b_qshot3"))
		self.verticalLayout_3.addWidget(self.b_qshot3)

		self.l_qshot3 = QtGui.QPushButton(self.widget_qshot)
		self.l_qshot3.setMinimumSize(QtCore.QSize(65, 18))
		self.l_qshot3.setMaximumSize(QtCore.QSize(65, 18))
		self.l_qshot3.setStyleSheet(_fromUtf8("QPushButton{\n"
"    color:white;\n"
" }QPushButton::pressed {\n"
"    border: 1px transparent;\n"
" }"))
		self.l_qshot3.setFlat(True)
		self.l_qshot3.setObjectName(_fromUtf8("l_qshot3"))
		self.verticalLayout_3.addWidget(self.l_qshot3)

		self.l_qshot3x = QtGui.QLabel(self.widget_qshot)
		self.l_qshot3x.setMinimumSize(QtCore.QSize(0, 13))
		self.l_qshot3x.setMaximumSize(QtCore.QSize(16777215, 13))
		self.l_qshot3x.setStyleSheet(_fromUtf8("color:gray"))
		self.l_qshot3x.setText(_fromUtf8(""))
		self.l_qshot3x.setAlignment(QtCore.Qt.AlignCenter)
		self.l_qshot3x.setObjectName(_fromUtf8("l_qshot3x"))
		self.verticalLayout_3.addWidget(self.l_qshot3x)
		self.horizontalLayout_4.addWidget(self.widget_qshot)

		self.verticalLayout_13 = QtGui.QVBoxLayout()
		self.verticalLayout_13.setSpacing(0)
		self.verticalLayout_13.setObjectName(_fromUtf8("verticalLayout_13"))

		self.b_qshot2 = QtGui.QPushButton(self.widget_2)
		self.b_qshot2.setMaximumSize(QtCore.QSize(70, 70))
		self.b_qshot2.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.b_qshot2.setText(_fromUtf8(""))

		icon5 = QtGui.QIcon()
		icon5.addPixmap(QtGui.QPixmap(_fromUtf8(ROOT_PACKAGE+"/icons/launcher/film_clapper_grey.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_qshot2.setIcon(icon5)
		self.b_qshot2.setIconSize(QtCore.QSize(64, 64))
		self.b_qshot2.setFlat(True)
		self.b_qshot2.setObjectName(_fromUtf8("b_qshot2"))
		self.verticalLayout_13.addWidget(self.b_qshot2)

		self.l_qshot2 = QtGui.QPushButton(self.widget_2)
		self.l_qshot2.setMinimumSize(QtCore.QSize(65, 18))
		self.l_qshot2.setMaximumSize(QtCore.QSize(65, 18))
		self.l_qshot2.setStyleSheet(_fromUtf8("QPushButton{\n"
"    color:rgb(200,200,200);\n"
" }QPushButton::pressed {\n"
"    border: 1px transparent;\n"
" }"))
		self.l_qshot2.setFlat(True)
		self.l_qshot2.setObjectName(_fromUtf8("l_qshot2"))
		self.verticalLayout_13.addWidget(self.l_qshot2)

		self.l_qshot2x = QtGui.QLabel(self.widget_2)
		self.l_qshot2x.setMinimumSize(QtCore.QSize(0, 13))
		self.l_qshot2x.setMaximumSize(QtCore.QSize(16777215, 13))
		self.l_qshot2x.setStyleSheet(_fromUtf8("color:gray"))
		self.l_qshot2x.setText(_fromUtf8(""))
		self.l_qshot2x.setAlignment(QtCore.Qt.AlignCenter)
		self.l_qshot2x.setObjectName(_fromUtf8("l_qshot2x"))
		self.verticalLayout_13.addWidget(self.l_qshot2x)
		self.horizontalLayout_4.addLayout(self.verticalLayout_13)

		self.verticalLayout_14 = QtGui.QVBoxLayout()
		self.verticalLayout_14.setSpacing(0)
		self.verticalLayout_14.setObjectName(_fromUtf8("verticalLayout_14"))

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

		icon6 = QtGui.QIcon()
		icon6.addPixmap(QtGui.QPixmap(_fromUtf8(ROOT_PACKAGE+"/icons/launcher/tools.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_create_project.setIcon(icon6)
		self.b_create_project.setIconSize(QtCore.QSize(64, 64))
		self.b_create_project.setFlat(True)
		self.b_create_project.setObjectName(_fromUtf8("b_create_project"))
		self.verticalLayout_14.addWidget(self.b_create_project)

		self.label_17 = QtGui.QLabel(self.widget_2)
		self.label_17.setMinimumSize(QtCore.QSize(0, 18))
		self.label_17.setMaximumSize(QtCore.QSize(16777215, 18))
		self.label_17.setAlignment(QtCore.Qt.AlignCenter)
		self.label_17.setObjectName(_fromUtf8("label_17"))
		self.verticalLayout_14.addWidget(self.label_17)

		self.l_qshot2_3 = QtGui.QLabel(self.widget_2)
		self.l_qshot2_3.setMinimumSize(QtCore.QSize(0, 13))
		self.l_qshot2_3.setMaximumSize(QtCore.QSize(16777215, 13))
		self.l_qshot2_3.setStyleSheet(_fromUtf8("color:gray"))
		self.l_qshot2_3.setText(_fromUtf8(""))
		self.l_qshot2_3.setAlignment(QtCore.Qt.AlignCenter)
		self.l_qshot2_3.setObjectName(_fromUtf8("l_qshot2_3"))
		self.verticalLayout_14.addWidget(self.l_qshot2_3)
		self.horizontalLayout_4.addLayout(self.verticalLayout_14)
		self.verticalLayout_16.addLayout(self.horizontalLayout_4)

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setSpacing(12)
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.verticalLayout_12 = QtGui.QVBoxLayout()
		self.verticalLayout_12.setObjectName(_fromUtf8("verticalLayout_12"))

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

		icon7 = QtGui.QIcon()
		icon7.addPixmap(QtGui.QPixmap(_fromUtf8(ROOT_PACKAGE+"/icons/launcher/help-bubble.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_qwiki.setIcon(icon7)
		self.b_qwiki.setIconSize(QtCore.QSize(64, 64))
		self.b_qwiki.setFlat(True)
		self.b_qwiki.setObjectName(_fromUtf8("b_qwiki"))
		self.verticalLayout_12.addWidget(self.b_qwiki)

		self.l_qwiki = QtGui.QPushButton(self.widget_2)
		self.l_qwiki.setMaximumSize(QtCore.QSize(65, 18))
		self.l_qwiki.setStyleSheet(_fromUtf8("QPushButton{\n"
"    color:white;\n"
" }QPushButton::pressed {\n"
"    border: 1px transparent;\n"
" }"))
		self.l_qwiki.setFlat(True)
		self.l_qwiki.setObjectName(_fromUtf8("l_qwiki"))
		self.verticalLayout_12.addWidget(self.l_qwiki)
		self.horizontalLayout_5.addLayout(self.verticalLayout_12)

		self.verticalLayout_17 = QtGui.QVBoxLayout()
		self.verticalLayout_17.setObjectName(_fromUtf8("verticalLayout_17"))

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

		icon8 = QtGui.QIcon()
		icon8.addPixmap(QtGui.QPixmap(_fromUtf8(ROOT_PACKAGE+"/icons/logos/rv-127x111.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_rv.setIcon(icon8)
		self.b_rv.setIconSize(QtCore.QSize(64, 64))
		self.b_rv.setFlat(True)
		self.b_rv.setObjectName(_fromUtf8("b_rv"))
		self.verticalLayout_17.addWidget(self.b_rv)

		self.l_rv = QtGui.QPushButton(self.widget_2)
		self.l_rv.setMaximumSize(QtCore.QSize(16777215, 18))
		self.l_rv.setStyleSheet(_fromUtf8("QPushButton{\n"
"    color:white;\n"
" }QPushButton::pressed {\n"
"    border: 1px transparent;\n"
" }"))
		self.l_rv.setFlat(True)
		self.l_rv.setObjectName(_fromUtf8("l_rv"))
		self.verticalLayout_17.addWidget(self.l_rv)
		self.horizontalLayout_5.addLayout(self.verticalLayout_17)

		self.verticalLayout_15 = QtGui.QVBoxLayout()
		self.verticalLayout_15.setObjectName(_fromUtf8("verticalLayout_15"))

		self.b_status = QtGui.QPushButton(self.widget_2)
		self.b_status.setMinimumSize(QtCore.QSize(70, 70))
		self.b_status.setMaximumSize(QtCore.QSize(70, 70))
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

		icon9 = QtGui.QIcon()
		icon9.addPixmap(QtGui.QPixmap(_fromUtf8(ROOT_PACKAGE+"/icons/launcher/bar-chart-5-xxl.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_status.setIcon(icon9)
		self.b_status.setIconSize(QtCore.QSize(64, 64))
		self.b_status.setFlat(True)
		self.b_status.setObjectName(_fromUtf8("b_status"))
		self.verticalLayout_15.addWidget(self.b_status)

		self.label_16 = QtGui.QLabel(self.widget_2)
		self.label_16.setMinimumSize(QtCore.QSize(0, 18))
		self.label_16.setMaximumSize(QtCore.QSize(16777215, 18))
		self.label_16.setAlignment(QtCore.Qt.AlignCenter)
		self.label_16.setObjectName(_fromUtf8("label_16"))
		self.verticalLayout_15.addWidget(self.label_16)
		self.horizontalLayout_5.addLayout(self.verticalLayout_15)
		self.verticalLayout_16.addLayout(self.horizontalLayout_5)

		spacerItem6 = QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.verticalLayout_16.addItem(spacerItem6)

		self.line = QtGui.QFrame(self.widget_2)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))
		self.verticalLayout_16.addWidget(self.line)

		self.ROW3 = QtGui.QFrame(self.widget_2)
		self.ROW3.setMinimumSize(QtCore.QSize(0, 144))
		self.ROW3.setFrameShape(QtGui.QFrame.NoFrame)
		self.ROW3.setFrameShadow(QtGui.QFrame.Raised)
		self.ROW3.setObjectName(_fromUtf8("ROW3"))

		self.verticalLayout_9 = QtGui.QVBoxLayout(self.ROW3)
		self.verticalLayout_9.setMargin(0)
		self.verticalLayout_9.setSpacing(0)
		self.verticalLayout_9.setObjectName(_fromUtf8("verticalLayout_9"))

		self.ROW3_icons = QtGui.QFrame(self.ROW3)
		self.ROW3_icons.setFrameShape(QtGui.QFrame.NoFrame)
		self.ROW3_icons.setFrameShadow(QtGui.QFrame.Raised)
		self.ROW3_icons.setObjectName(_fromUtf8("ROW3_icons"))

		self.horizontalLayout_12 = QtGui.QHBoxLayout(self.ROW3_icons)
		self.horizontalLayout_12.setMargin(0)
		self.horizontalLayout_12.setSpacing(0)
		self.horizontalLayout_12.setObjectName(_fromUtf8("horizontalLayout_12"))

		self.frame_maya = QtGui.QFrame(self.ROW3_icons)
		self.frame_maya.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame_maya.setFrameShadow(QtGui.QFrame.Raised)
		self.frame_maya.setObjectName(_fromUtf8("frame_maya"))

		self.horizontalLayout = QtGui.QHBoxLayout(self.frame_maya)
		self.horizontalLayout.setMargin(0)
		self.horizontalLayout.setSpacing(0)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		spacerItem7 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem7)

		self.b_mayaBETA = QtGui.QPushButton(self.frame_maya)
		self.b_mayaBETA.setMinimumSize(QtCore.QSize(70, 70))
		self.b_mayaBETA.setMaximumSize(QtCore.QSize(70, 70))
		self.b_mayaBETA.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.b_mayaBETA.setText(_fromUtf8(""))

		icon10 = QtGui.QIcon()
		icon10.addPixmap(QtGui.QPixmap(_fromUtf8(ROOT_PACKAGE+"/icons/logos/maya.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_mayaBETA.setIcon(icon10)
		self.b_mayaBETA.setIconSize(QtCore.QSize(64, 64))
		self.b_mayaBETA.setFlat(True)
		self.b_mayaBETA.setObjectName(_fromUtf8("b_mayaBETA"))
		self.horizontalLayout.addWidget(self.b_mayaBETA)

		spacerItem8 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem8)
		self.horizontalLayout_12.addWidget(self.frame_maya)

		self.frame_houdini = QtGui.QFrame(self.ROW3_icons)
		self.frame_houdini.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame_houdini.setFrameShadow(QtGui.QFrame.Raised)
		self.frame_houdini.setObjectName(_fromUtf8("frame_houdini"))

		self.horizontalLayout_6 = QtGui.QHBoxLayout(self.frame_houdini)
		self.horizontalLayout_6.setMargin(0)
		self.horizontalLayout_6.setSpacing(0)
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		spacerItem9 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_6.addItem(spacerItem9)

		self.b_houdini = QtGui.QPushButton(self.frame_houdini)
		self.b_houdini.setMinimumSize(QtCore.QSize(70, 70))
		self.b_houdini.setMaximumSize(QtCore.QSize(70, 70))
		self.b_houdini.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.b_houdini.setText(_fromUtf8(""))

		icon11 = QtGui.QIcon()
		icon11.addPixmap(QtGui.QPixmap(_fromUtf8(ROOT_PACKAGE+"/icons/logos/houdini.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_houdini.setIcon(icon11)
		self.b_houdini.setIconSize(QtCore.QSize(64, 64))
		self.b_houdini.setFlat(True)
		self.b_houdini.setObjectName(_fromUtf8("b_houdini"))
		self.horizontalLayout_6.addWidget(self.b_houdini)

		spacerItem10 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_6.addItem(spacerItem10)
		self.horizontalLayout_12.addWidget(self.frame_houdini)

		self.frame_nuke = QtGui.QFrame(self.ROW3_icons)
		self.frame_nuke.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame_nuke.setFrameShadow(QtGui.QFrame.Raised)
		self.frame_nuke.setObjectName(_fromUtf8("frame_nuke"))

		self.horizontalLayout_8 = QtGui.QHBoxLayout(self.frame_nuke)
		self.horizontalLayout_8.setMargin(0)
		self.horizontalLayout_8.setSpacing(0)
		self.horizontalLayout_8.setObjectName(_fromUtf8("horizontalLayout_8"))

		spacerItem11 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_8.addItem(spacerItem11)

		self.b_nuke = QtGui.QPushButton(self.frame_nuke)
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
		icon12.addPixmap(QtGui.QPixmap(_fromUtf8(ROOT_PACKAGE+"/icons/logos/nuke7.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_nuke.setIcon(icon12)
		self.b_nuke.setIconSize(QtCore.QSize(64, 64))
		self.b_nuke.setFlat(True)
		self.b_nuke.setObjectName(_fromUtf8("b_nuke"))
		self.horizontalLayout_8.addWidget(self.b_nuke)

		spacerItem12 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_8.addItem(spacerItem12)
		self.horizontalLayout_12.addWidget(self.frame_nuke)
		self.verticalLayout_9.addWidget(self.ROW3_icons)

		self.ROW3_labels = QtGui.QFrame(self.ROW3)
		self.ROW3_labels.setFrameShape(QtGui.QFrame.NoFrame)
		self.ROW3_labels.setFrameShadow(QtGui.QFrame.Raised)
		self.ROW3_labels.setObjectName(_fromUtf8("ROW3_labels"))

		self.horizontalLayout_16 = QtGui.QHBoxLayout(self.ROW3_labels)
		self.horizontalLayout_16.setMargin(0)
		self.horizontalLayout_16.setSpacing(0)
		self.horizontalLayout_16.setObjectName(_fromUtf8("horizontalLayout_16"))

		self.frame_maya_2 = QtGui.QFrame(self.ROW3_labels)
		self.frame_maya_2.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame_maya_2.setFrameShadow(QtGui.QFrame.Raised)
		self.frame_maya_2.setObjectName(_fromUtf8("frame_maya_2"))

		self.verticalLayout_23 = QtGui.QVBoxLayout(self.frame_maya_2)
		self.verticalLayout_23.setMargin(0)
		self.verticalLayout_23.setSpacing(0)
		self.verticalLayout_23.setObjectName(_fromUtf8("verticalLayout_23"))

		self.l_mayaBETA = QtGui.QPushButton(self.frame_maya_2)
		self.l_mayaBETA.setMaximumSize(QtCore.QSize(16777215, 18))
		self.l_mayaBETA.setStyleSheet(_fromUtf8("QPushButton{\n"
"    color:white;\n"
" }QPushButton::pressed {\n"
"    border: 1px transparent;\n"
" }"))
		self.l_mayaBETA.setFlat(True)
		self.l_mayaBETA.setObjectName(_fromUtf8("l_mayaBETA"))
		self.verticalLayout_23.addWidget(self.l_mayaBETA)

		self.l_mayaBETA2 = QtGui.QPushButton(self.frame_maya_2)
		self.l_mayaBETA2.setMinimumSize(QtCore.QSize(0, 35))
		self.l_mayaBETA2.setMaximumSize(QtCore.QSize(16777215, 35))
		self.l_mayaBETA2.setStyleSheet(_fromUtf8("QPushButton{\n"
"	color:grey;\n"
" }QPushButton::pressed {\n"
"	border: 1px transparent;\n"
" }\n"
"QPushButton::menu-indicator {\n"
"	subcontrol-origin: padding;\n"
"	subcontrol-position: right center;\n"
"	left:21px; /* push ugly pulldown arrow out of the way */\n"
"}"))
		self.l_mayaBETA2.setText(_fromUtf8(""))
		self.l_mayaBETA2.setFlat(True)
		self.l_mayaBETA2.setObjectName(_fromUtf8("l_mayaBETA2"))
		self.verticalLayout_23.addWidget(self.l_mayaBETA2)
		self.horizontalLayout_16.addWidget(self.frame_maya_2)

		self.frame_houdini_2 = QtGui.QFrame(self.ROW3_labels)
		self.frame_houdini_2.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame_houdini_2.setFrameShadow(QtGui.QFrame.Raised)
		self.frame_houdini_2.setObjectName(_fromUtf8("frame_houdini_2"))

		self.verticalLayout_25 = QtGui.QVBoxLayout(self.frame_houdini_2)
		self.verticalLayout_25.setMargin(0)
		self.verticalLayout_25.setSpacing(0)
		self.verticalLayout_25.setObjectName(_fromUtf8("verticalLayout_25"))

		self.l_houdini = QtGui.QPushButton(self.frame_houdini_2)
		self.l_houdini.setMaximumSize(QtCore.QSize(16777215, 18))
		self.l_houdini.setStyleSheet(_fromUtf8("QPushButton{\n"
"    color:white;\n"
" }QPushButton::pressed {\n"
"    border: 1px transparent;\n"
" }"))
		self.l_houdini.setFlat(True)
		self.l_houdini.setObjectName(_fromUtf8("l_houdini"))
		self.verticalLayout_25.addWidget(self.l_houdini)

		self.l_houdini2 = QtGui.QPushButton(self.frame_houdini_2)
		self.l_houdini2.setMinimumSize(QtCore.QSize(0, 35))
		self.l_houdini2.setMaximumSize(QtCore.QSize(16777215, 35))
		self.l_houdini2.setStyleSheet(_fromUtf8("QPushButton{\n"
"	color:grey;\n"
" }QPushButton::pressed {\n"
"	border: 1px transparent;\n"
" }\n"
"QPushButton::menu-indicator {\n"
"	subcontrol-origin: padding;\n"
"	subcontrol-position: right center;\n"
"	left:21px; /* push ugly pulldown arrow out of the way */\n"
"}"))
		self.l_houdini2.setText(_fromUtf8(""))
		self.l_houdini2.setFlat(True)
		self.l_houdini2.setObjectName(_fromUtf8("l_houdini2"))
		self.verticalLayout_25.addWidget(self.l_houdini2)
		self.horizontalLayout_16.addWidget(self.frame_houdini_2)

		self.frame_nuke_2 = QtGui.QFrame(self.ROW3_labels)
		self.frame_nuke_2.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame_nuke_2.setFrameShadow(QtGui.QFrame.Raised)
		self.frame_nuke_2.setObjectName(_fromUtf8("frame_nuke_2"))

		self.verticalLayout_26 = QtGui.QVBoxLayout(self.frame_nuke_2)
		self.verticalLayout_26.setMargin(0)
		self.verticalLayout_26.setSpacing(0)
		self.verticalLayout_26.setObjectName(_fromUtf8("verticalLayout_26"))

		self.l_nuke = QtGui.QPushButton(self.frame_nuke_2)
		self.l_nuke.setMaximumSize(QtCore.QSize(16777215, 18))
		self.l_nuke.setStyleSheet(_fromUtf8("QPushButton{\n"
"    color:white;\n"
" }QPushButton::pressed {\n"
"    border: 1px transparent;\n"
" }"))
		self.l_nuke.setFlat(True)
		self.l_nuke.setObjectName(_fromUtf8("l_nuke"))
		self.verticalLayout_26.addWidget(self.l_nuke)

		self.l_nuke2 = QtGui.QPushButton(self.frame_nuke_2)
		self.l_nuke2.setMinimumSize(QtCore.QSize(0, 35))
		self.l_nuke2.setMaximumSize(QtCore.QSize(16777215, 35))
		self.l_nuke2.setStyleSheet(_fromUtf8("QPushButton{\n"
"	color:grey;\n"
" }QPushButton::pressed {\n"
"	border: 1px transparent;\n"
" }\n"
"QPushButton::menu-indicator {\n"
"	subcontrol-origin: padding;\n"
"	subcontrol-position: right center;\n"
"	left:21px; /* push ugly pulldown arrow out of the way */\n"
"}"))
		self.l_nuke2.setText(_fromUtf8(""))
		self.l_nuke2.setFlat(True)
		self.l_nuke2.setObjectName(_fromUtf8("l_nuke2"))
		self.verticalLayout_26.addWidget(self.l_nuke2)
		self.horizontalLayout_16.addWidget(self.frame_nuke_2)
		self.verticalLayout_9.addWidget(self.ROW3_labels)
		self.verticalLayout_16.addWidget(self.ROW3)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setSpacing(12)
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.verticalLayout_5 = QtGui.QVBoxLayout()
		self.verticalLayout_5.setSpacing(0)
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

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

		icon13 = QtGui.QIcon()
		icon13.addPixmap(QtGui.QPixmap(_fromUtf8(ROOT_PACKAGE+"/icons/logos/maya_grey.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_maya.setIcon(icon13)
		self.b_maya.setIconSize(QtCore.QSize(64, 64))
		self.b_maya.setFlat(True)
		self.b_maya.setObjectName(_fromUtf8("b_maya"))
		self.verticalLayout_5.addWidget(self.b_maya)

		self.l_maya = QtGui.QPushButton(self.widget_2)
		self.l_maya.setMinimumSize(QtCore.QSize(0, 18))
		self.l_maya.setMaximumSize(QtCore.QSize(65, 18))
		self.l_maya.setStyleSheet(_fromUtf8("QPushButton{\n"
"    color:grey;\n"
" }QPushButton::pressed {\n"
"    border: 1px transparent;\n"
" }"))
		self.l_maya.setFlat(True)
		self.l_maya.setObjectName(_fromUtf8("l_maya"))
		self.verticalLayout_5.addWidget(self.l_maya)

		self.l_maya2 = QtGui.QPushButton(self.widget_2)
		self.l_maya2.setMinimumSize(QtCore.QSize(73, 25))
		self.l_maya2.setStyleSheet(_fromUtf8("QPushButton{\n"
"	color:grey;\n"
" }QPushButton::pressed {\n"
"	border: 1px transparent;\n"
" }\n"
"QPushButton::menu-indicator {\n"
"	subcontrol-origin: padding;\n"
"	subcontrol-position: right center;\n"
"	left:21px; /* push ugly pulldown arrow out of the way */\n"
"}"))
		self.l_maya2.setText(_fromUtf8(""))
		self.l_maya2.setFlat(True)
		self.l_maya2.setObjectName(_fromUtf8("l_maya2"))
		self.verticalLayout_5.addWidget(self.l_maya2)
		self.horizontalLayout_2.addLayout(self.verticalLayout_5)

		self.verticalLayout_6 = QtGui.QVBoxLayout()
		self.verticalLayout_6.setObjectName(_fromUtf8("verticalLayout_6"))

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

		icon14 = QtGui.QIcon()
		icon14.addPixmap(QtGui.QPixmap(_fromUtf8(ROOT_PACKAGE+"/icons/logos/qube.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_qube.setIcon(icon14)
		self.b_qube.setIconSize(QtCore.QSize(64, 64))
		self.b_qube.setFlat(True)
		self.b_qube.setObjectName(_fromUtf8("b_qube"))
		self.verticalLayout_6.addWidget(self.b_qube)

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
		self.verticalLayout_6.addWidget(self.l_qube)

		self.l_qube_2 = QtGui.QLabel(self.widget_2)
		self.l_qube_2.setMinimumSize(QtCore.QSize(0, 25))
		self.l_qube_2.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.l_qube_2.setStyleSheet(_fromUtf8("color:gray"))
		self.l_qube_2.setText(_fromUtf8(""))
		self.l_qube_2.setAlignment(QtCore.Qt.AlignCenter)
		self.l_qube_2.setObjectName(_fromUtf8("l_qube_2"))
		self.verticalLayout_6.addWidget(self.l_qube_2)
		self.horizontalLayout_2.addLayout(self.verticalLayout_6)

		self.verticalLayout_11 = QtGui.QVBoxLayout()
		self.verticalLayout_11.setObjectName(_fromUtf8("verticalLayout_11"))

		self.b_qubelocker = QtGui.QPushButton(self.widget_2)
		self.b_qubelocker.setMinimumSize(QtCore.QSize(70, 70))
		self.b_qubelocker.setMaximumSize(QtCore.QSize(70, 70))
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

		icon15 = QtGui.QIcon()
		icon15.addPixmap(QtGui.QPixmap(_fromUtf8(ROOT_PACKAGE+"/icons/logos/qubelocker.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_qubelocker.setIcon(icon15)
		self.b_qubelocker.setIconSize(QtCore.QSize(64, 64))
		self.b_qubelocker.setFlat(True)
		self.b_qubelocker.setObjectName(_fromUtf8("b_qubelocker"))
		self.verticalLayout_11.addWidget(self.b_qubelocker)

		self.l_qubelocker = QtGui.QPushButton(self.widget_2)
		self.l_qubelocker.setMaximumSize(QtCore.QSize(65, 18))
		self.l_qubelocker.setStyleSheet(_fromUtf8("QPushButton{\n"
"    color:white;\n"
" }QPushButton::pressed {\n"
"    border: 1px transparent;\n"
" }"))
		self.l_qubelocker.setFlat(True)
		self.l_qubelocker.setObjectName(_fromUtf8("l_qubelocker"))
		self.verticalLayout_11.addWidget(self.l_qubelocker)

		self.l_qwiki2_2 = QtGui.QLabel(self.widget_2)
		self.l_qwiki2_2.setMinimumSize(QtCore.QSize(0, 25))
		self.l_qwiki2_2.setMaximumSize(QtCore.QSize(16777215, 9))
		self.l_qwiki2_2.setText(_fromUtf8(""))
		self.l_qwiki2_2.setObjectName(_fromUtf8("l_qwiki2_2"))
		self.verticalLayout_11.addWidget(self.l_qwiki2_2)
		self.horizontalLayout_2.addLayout(self.verticalLayout_11)
		self.verticalLayout_16.addLayout(self.horizontalLayout_2)

		spacerItem13 = QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.verticalLayout_16.addItem(spacerItem13)
		self.verticalLayout_18.addWidget(self.widget_2)
		MainWindow.setCentralWidget(self.centralwidget)

		self.retranslateUi(MainWindow)
		QtCore.QObject.connect(self.b_close, QtCore.SIGNAL(_fromUtf8("clicked()")), MainWindow.hide)
		QtCore.QMetaObject.connectSlotsByName(MainWindow)

	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(_translate("MainWindow", "QLaunch", None))
		self.l_qlaunch.setText(_translate("MainWindow", "QLaunch", None))
		self.l_qshot3.setText(_translate("MainWindow", " Qshot 3", None))
		self.l_qshot2.setText(_translate("MainWindow", "Qshot 2", None))
		self.label_17.setText(_translate("MainWindow", "Tools", None))
		self.l_qwiki.setText(_translate("MainWindow", "QWiki", None))
		self.l_rv.setText(_translate("MainWindow", "Rv", None))
		self.label_16.setText(_translate("MainWindow", "Status", None))
		self.l_mayaBETA.setText(_translate("MainWindow", "Maya", None))
		self.l_houdini.setText(_translate("MainWindow", "Houdini", None))
		self.l_nuke.setText(_translate("MainWindow", "Nuke", None))
		self.l_maya.setText(_translate("MainWindow", "Maya Old", None))
		self.l_qube.setText(_translate("MainWindow", "Qube", None))
		self.l_qubelocker.setText(_translate("MainWindow", "QubeLocker", None))


if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	MainWindow = QtGui.QMainWindow()

	ui = Ui_MainWindow()
	ui.setupUi(MainWindow)
	MainWindow.show()
	sys.exit(app.exec_())

