
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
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
		brush = QtGui.QBrush(QtGui.QColor(68, 68, 68))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Button, brush)
		brush = QtGui.QBrush(QtGui.QColor(102, 102, 102))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Light, brush)
		brush = QtGui.QBrush(QtGui.QColor(85, 85, 85))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Midlight, brush)
		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Dark, brush)
		brush = QtGui.QBrush(QtGui.QColor(45, 45, 45))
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
		brush = QtGui.QBrush(QtGui.QColor(68, 68, 68))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Window, brush)
		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Shadow, brush)
		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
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
		brush = QtGui.QBrush(QtGui.QColor(68, 68, 68))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Button, brush)
		brush = QtGui.QBrush(QtGui.QColor(102, 102, 102))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Light, brush)
		brush = QtGui.QBrush(QtGui.QColor(85, 85, 85))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Midlight, brush)
		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Dark, brush)
		brush = QtGui.QBrush(QtGui.QColor(45, 45, 45))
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
		brush = QtGui.QBrush(QtGui.QColor(68, 68, 68))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Window, brush)
		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Shadow, brush)
		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.AlternateBase, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ToolTipBase, brush)
		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ToolTipText, brush)
		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.WindowText, brush)
		brush = QtGui.QBrush(QtGui.QColor(68, 68, 68))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Button, brush)
		brush = QtGui.QBrush(QtGui.QColor(102, 102, 102))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Light, brush)
		brush = QtGui.QBrush(QtGui.QColor(85, 85, 85))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Midlight, brush)
		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Dark, brush)
		brush = QtGui.QBrush(QtGui.QColor(45, 45, 45))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Mid, brush)
		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Text, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.BrightText, brush)
		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ButtonText, brush)
		brush = QtGui.QBrush(QtGui.QColor(68, 68, 68))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Base, brush)
		brush = QtGui.QBrush(QtGui.QColor(68, 68, 68))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Window, brush)
		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Shadow, brush)
		brush = QtGui.QBrush(QtGui.QColor(68, 68, 68))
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
		icon.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot-dev/icons/icons/qvisten/qvistenGreen.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		MainWindow.setWindowIcon(icon)
		self.centralwidget = QtGui.QWidget(MainWindow)
		self.centralwidget.setStyleSheet(_fromUtf8("QWidget#centralwidget {\n"
"	border: 1px solid black;\n"
"}"))
		self.centralwidget.setObjectName(_fromUtf8("centralwidget"))

		self.verticalLayout_18 = QtGui.QVBoxLayout(self.centralwidget)
		self.verticalLayout_18.setSpacing(0)
		self.verticalLayout_18.setMargin(0)
		self.verticalLayout_18.setObjectName(_fromUtf8("verticalLayout_18"))

		self.widget = QtGui.QWidget(self.centralwidget)
		self.widget.setMinimumSize(QtCore.QSize(0, 50))
		self.widget.setMaximumSize(QtCore.QSize(16777215, 44))
		self.widget.setStyleSheet(_fromUtf8("QWidget#widget {\n"
"	background-color:rgb(55,55,55);\n"
"	border-left: 1px solid black;\n"
"	border-right: 1px solid black;\n"
"}\n"
"\n"
""))
		self.widget.setObjectName(_fromUtf8("widget"))

		self.horizontalLayout_3 = QtGui.QHBoxLayout(self.widget)
		self.horizontalLayout_3.setSpacing(2)
		self.horizontalLayout_3.setContentsMargins(0, 8, 5, -1)
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.button_shoot = FilmStripButton(self.widget)
		self.button_shoot.setMinimumSize(QtCore.QSize(41, 41))
		self.button_shoot.setMaximumSize(QtCore.QSize(41, 41))
		self.button_shoot.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_shoot.setText(_fromUtf8(""))
		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot-dev/icons/icons/qvisten/ludvig.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_shoot.setIcon(icon1)
		self.button_shoot.setIconSize(QtCore.QSize(92, 92))
		self.button_shoot.setFlat(True)
		self.button_shoot.setObjectName(_fromUtf8("button_shoot"))

		self.horizontalLayout_3.addWidget(self.button_shoot)
		self.label_10 = QtGui.QLabel(self.widget)
		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Trebuchet MS"))
		font.setPointSize(16)
		font.setWeight(75)
		font.setBold(True)
		self.label_10.setFont(font)
		self.label_10.setStyleSheet(_fromUtf8("color: rgb(225, 225, 225)"))
		self.label_10.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignTop)
		self.label_10.setObjectName(_fromUtf8("label_10"))

		self.horizontalLayout_3.addWidget(self.label_10)
		spacerItem = QtGui.QSpacerItem(79, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_3.addItem(spacerItem)
		self.verticalLayout_6 = QtGui.QVBoxLayout()
		self.verticalLayout_6.setSpacing(0)
		self.verticalLayout_6.setObjectName(_fromUtf8("verticalLayout_6"))

		self.pushButton_7 = QtGui.QPushButton(self.widget)
		self.pushButton_7.setMaximumSize(QtCore.QSize(20, 20))
		self.pushButton_7.setText(_fromUtf8(""))
		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot-dev/icons/gui/icon_close.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.pushButton_7.setIcon(icon2)
		self.pushButton_7.setIconSize(QtCore.QSize(20, 20))
		self.pushButton_7.setFlat(True)
		self.pushButton_7.setObjectName(_fromUtf8("pushButton_7"))

		self.verticalLayout_6.addWidget(self.pushButton_7)
		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.verticalLayout_6.addItem(spacerItem1)
		self.horizontalLayout_3.addLayout(self.verticalLayout_6)
		self.verticalLayout_18.addWidget(self.widget)
		self.widget_2 = QtGui.QWidget(self.centralwidget)
		self.widget_2.setObjectName(_fromUtf8("widget_2"))

		self.verticalLayout_16 = QtGui.QVBoxLayout(self.widget_2)
		self.verticalLayout_16.setMargin(11)
		self.verticalLayout_16.setMargin(0)
		self.verticalLayout_16.setObjectName(_fromUtf8("verticalLayout_16"))

		self.label_2 = QtGui.QLabel(self.widget_2)
		font = QtGui.QFont()
		font.setWeight(75)
		font.setBold(True)
		self.label_2.setFont(font)
		self.label_2.setObjectName(_fromUtf8("label_2"))

		self.verticalLayout_16.addWidget(self.label_2)
		self.verticalLayout_3 = QtGui.QVBoxLayout()
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.pushButton_3 = QtGui.QPushButton(self.widget_2)
		self.pushButton_3.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.pushButton_3.setObjectName(_fromUtf8("pushButton_3"))

		self.horizontalLayout.addWidget(self.pushButton_3)
		self.pushButton = QtGui.QPushButton(self.widget_2)
		self.pushButton.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.pushButton.setObjectName(_fromUtf8("pushButton"))

		self.horizontalLayout.addWidget(self.pushButton)
		self.verticalLayout_3.addLayout(self.horizontalLayout)
		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.pushButton_2 = QtGui.QPushButton(self.widget_2)
		self.pushButton_2.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.pushButton_2.setObjectName(_fromUtf8("pushButton_2"))

		self.horizontalLayout_2.addWidget(self.pushButton_2)
		self.pushButton_4 = QtGui.QPushButton(self.widget_2)
		self.pushButton_4.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.pushButton_4.setObjectName(_fromUtf8("pushButton_4"))

		self.horizontalLayout_2.addWidget(self.pushButton_4)
		self.verticalLayout_3.addLayout(self.horizontalLayout_2)
		self.verticalLayout_16.addLayout(self.verticalLayout_3)
		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.verticalLayout_11 = QtGui.QVBoxLayout()
		self.verticalLayout_11.setObjectName(_fromUtf8("verticalLayout_11"))

		self.b_qshot = QtGui.QPushButton(self.widget_2)
		self.b_qshot.setMaximumSize(QtCore.QSize(64, 64))
		self.b_qshot.setText(_fromUtf8(""))
		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot-dev/icons/launcher/film_clapper-256.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_qshot.setIcon(icon3)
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
		self.verticalLayout_12.setObjectName(_fromUtf8("verticalLayout_12"))

		self.b_qtake = QtGui.QPushButton(self.widget_2)
		self.b_qtake.setMaximumSize(QtCore.QSize(64, 64))
		self.b_qtake.setText(_fromUtf8(""))
		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot-dev/icons/launcher/Martz90-Circle-Camera.ico")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_qtake.setIcon(icon4)
		self.b_qtake.setIconSize(QtCore.QSize(64, 64))
		self.b_qtake.setFlat(True)
		self.b_qtake.setObjectName(_fromUtf8("b_qtake"))

		self.verticalLayout_12.addWidget(self.b_qtake)
		self.label_12 = QtGui.QLabel(self.widget_2)
		self.label_12.setAlignment(QtCore.Qt.AlignCenter)
		self.label_12.setObjectName(_fromUtf8("label_12"))

		self.verticalLayout_12.addWidget(self.label_12)
		self.horizontalLayout_4.addLayout(self.verticalLayout_12)
		self.verticalLayout_13 = QtGui.QVBoxLayout()
		self.verticalLayout_13.setObjectName(_fromUtf8("verticalLayout_13"))

		self.b_moviedrop = QtGui.QPushButton(self.widget_2)
		self.b_moviedrop.setMaximumSize(QtCore.QSize(64, 64))
		self.b_moviedrop.setText(_fromUtf8(""))
		icon5 = QtGui.QIcon()
		icon5.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot-dev/icons/launcher/QuickTime.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_moviedrop.setIcon(icon5)
		self.b_moviedrop.setIconSize(QtCore.QSize(64, 64))
		self.b_moviedrop.setFlat(True)
		self.b_moviedrop.setObjectName(_fromUtf8("b_moviedrop"))

		self.verticalLayout_13.addWidget(self.b_moviedrop)
		self.label_13 = QtGui.QLabel(self.widget_2)
		self.label_13.setAlignment(QtCore.Qt.AlignCenter)
		self.label_13.setObjectName(_fromUtf8("label_13"))

		self.verticalLayout_13.addWidget(self.label_13)
		self.horizontalLayout_4.addLayout(self.verticalLayout_13)
		spacerItem2 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_4.addItem(spacerItem2)
		self.verticalLayout_16.addLayout(self.horizontalLayout_4)
		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.verticalLayout_20 = QtGui.QVBoxLayout()
		self.verticalLayout_20.setObjectName(_fromUtf8("verticalLayout_20"))

		self.b_dragonframe = QtGui.QPushButton(self.widget_2)
		self.b_dragonframe.setMaximumSize(QtCore.QSize(64, 64))
		self.b_dragonframe.setText(_fromUtf8(""))
		icon6 = QtGui.QIcon()
		icon6.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot-dev/icons/logos/dragonframe.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_dragonframe.setIcon(icon6)
		self.b_dragonframe.setIconSize(QtCore.QSize(64, 64))
		self.b_dragonframe.setFlat(True)
		self.b_dragonframe.setObjectName(_fromUtf8("b_dragonframe"))

		self.verticalLayout_20.addWidget(self.b_dragonframe)
		self.label_18 = QtGui.QLabel(self.widget_2)
		self.label_18.setAlignment(QtCore.Qt.AlignCenter)
		self.label_18.setObjectName(_fromUtf8("label_18"))

		self.verticalLayout_20.addWidget(self.label_18)
		self.horizontalLayout_5.addLayout(self.verticalLayout_20)
		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.b_maya = QtGui.QPushButton(self.widget_2)
		self.b_maya.setMaximumSize(QtCore.QSize(64, 64))
		self.b_maya.setText(_fromUtf8(""))
		icon7 = QtGui.QIcon()
		icon7.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot-dev/icons/logos/maya.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_maya.setIcon(icon7)
		self.b_maya.setIconSize(QtCore.QSize(64, 64))
		self.b_maya.setFlat(True)
		self.b_maya.setObjectName(_fromUtf8("b_maya"))

		self.verticalLayout.addWidget(self.b_maya)
		self.label = QtGui.QLabel(self.widget_2)
		self.label.setAlignment(QtCore.Qt.AlignCenter)
		self.label.setObjectName(_fromUtf8("label"))

		self.verticalLayout.addWidget(self.label)
		self.horizontalLayout_5.addLayout(self.verticalLayout)
		self.verticalLayout_4 = QtGui.QVBoxLayout()
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.b_rv = QtGui.QPushButton(self.widget_2)
		self.b_rv.setMaximumSize(QtCore.QSize(64, 64))
		self.b_rv.setText(_fromUtf8(""))
		icon8 = QtGui.QIcon()
		icon8.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot-dev/icons/logos/rv-127x111.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_rv.setIcon(icon8)
		self.b_rv.setIconSize(QtCore.QSize(64, 64))
		self.b_rv.setFlat(True)
		self.b_rv.setObjectName(_fromUtf8("b_rv"))

		self.verticalLayout_4.addWidget(self.b_rv)
		self.label_4 = QtGui.QLabel(self.widget_2)
		self.label_4.setAlignment(QtCore.Qt.AlignCenter)
		self.label_4.setObjectName(_fromUtf8("label_4"))

		self.verticalLayout_4.addWidget(self.label_4)
		self.horizontalLayout_5.addLayout(self.verticalLayout_4)
		spacerItem3 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_5.addItem(spacerItem3)
		self.verticalLayout_16.addLayout(self.horizontalLayout_5)
		self.verticalLayout_18.addWidget(self.widget_2)
		spacerItem4 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_18.addItem(spacerItem4)
		MainWindow.setCentralWidget(self.centralwidget)

		self.retranslateUi(MainWindow)
		QtCore.QObject.connect(self.pushButton_7, QtCore.SIGNAL(_fromUtf8("clicked()")), MainWindow.hide)
		QtCore.QMetaObject.connectSlotsByName(MainWindow)

	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(QtGui.QApplication.translate("MainWindow", "QLaunch", None, QtGui.QApplication.UnicodeUTF8))
		self.label_10.setText(QtGui.QApplication.translate("MainWindow", "QLaunch", None, QtGui.QApplication.UnicodeUTF8))
		self.label_2.setText(QtGui.QApplication.translate("MainWindow", "Select Shot", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_3.setText(QtGui.QApplication.translate("MainWindow", "Open in Qshot", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton.setText(QtGui.QApplication.translate("MainWindow", "Open Folder", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_2.setText(QtGui.QApplication.translate("MainWindow", "Play Shot", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_4.setText(QtGui.QApplication.translate("MainWindow", "Play Sequence", None, QtGui.QApplication.UnicodeUTF8))
		self.label_11.setText(QtGui.QApplication.translate("MainWindow", "Qshot", None, QtGui.QApplication.UnicodeUTF8))
		self.label_12.setText(QtGui.QApplication.translate("MainWindow", "Qtake", None, QtGui.QApplication.UnicodeUTF8))
		self.label_13.setText(QtGui.QApplication.translate("MainWindow", "MovieDrop", None, QtGui.QApplication.UnicodeUTF8))
		self.label_18.setText(QtGui.QApplication.translate("MainWindow", "DragonFrame", None, QtGui.QApplication.UnicodeUTF8))
		self.label.setText(QtGui.QApplication.translate("MainWindow", "Maya", None, QtGui.QApplication.UnicodeUTF8))
		self.label_4.setText(QtGui.QApplication.translate("MainWindow", "Rv", None, QtGui.QApplication.UnicodeUTF8))

from qshot.qt.widgets.filmstrip import FilmStripButton

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	MainWindow = QtGui.QMainWindow()
	ui = Ui_MainWindow()
	ui.setupUi(MainWindow)
	MainWindow.show()
	sys.exit(app.exec_())

