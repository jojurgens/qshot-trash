
from qshot.qsix import unicode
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

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../aiOnline/image/multimedia-icon.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		MainWindow.setWindowIcon(icon)
		MainWindow.setDocumentMode(False)

		self.centralwidget = QtGui.QWidget(MainWindow)
		self.centralwidget.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.centralwidget.setObjectName(_fromUtf8("centralwidget"))

		self.verticalLayout = QtGui.QVBoxLayout(self.centralwidget)
		self.verticalLayout.setMargin(0)
		self.verticalLayout.setSpacing(0)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.widget = QtGui.QWidget(self.centralwidget)
		self.widget.setMinimumSize(QtCore.QSize(0, 0))
		self.widget.setMaximumSize(QtCore.QSize(16777215, 140))
		self.widget.setObjectName(_fromUtf8("widget"))

		self.verticalLayout_3 = QtGui.QVBoxLayout(self.widget)
		self.verticalLayout_3.setMargin(0)
		self.verticalLayout_3.setSpacing(0)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.top_navBar_scrollArea = QtGui.QScrollArea(self.widget)
		self.top_navBar_scrollArea.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.top_navBar_scrollArea.setWhatsThis(_fromUtf8(""))
		self.top_navBar_scrollArea.setFrameShape(QtGui.QFrame.NoFrame)
		self.top_navBar_scrollArea.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.top_navBar_scrollArea.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.top_navBar_scrollArea.setWidgetResizable(True)
		self.top_navBar_scrollArea.setObjectName(_fromUtf8("top_navBar_scrollArea"))

		self.top_navBar_scrollAreaWidgetContents = QtGui.QWidget()
		self.top_navBar_scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 1363, 70))
		self.top_navBar_scrollAreaWidgetContents.setObjectName(_fromUtf8("top_navBar_scrollAreaWidgetContents"))

		self.horizontalLayout_6 = QtGui.QHBoxLayout(self.top_navBar_scrollAreaWidgetContents)
		self.horizontalLayout_6.setContentsMargins(10, 0, 0, 0)
		self.horizontalLayout_6.setSpacing(0)
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		self.verticalLayout_4 = QtGui.QVBoxLayout()
		self.verticalLayout_4.setSpacing(0)
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		spacerItem = QtGui.QSpacerItem(20, 6, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.verticalLayout_4.addItem(spacerItem)

		self.logoButton = QtGui.QPushButton(self.top_navBar_scrollAreaWidgetContents)
		self.logoButton.setMinimumSize(QtCore.QSize(0, 0))
		self.logoButton.setMaximumSize(QtCore.QSize(60, 48))
		self.logoButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.logoButton.setStyleSheet(_fromUtf8("background-color: transparent"))
		self.logoButton.setText(_fromUtf8(""))

		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/qvisten/rulletrappen.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.logoButton.setIcon(icon1)
		self.logoButton.setIconSize(QtCore.QSize(48, 48))
		self.logoButton.setFlat(True)
		self.logoButton.setObjectName(_fromUtf8("logoButton"))
		self.verticalLayout_4.addWidget(self.logoButton)

		spacerItem1 = QtGui.QSpacerItem(20, 6, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.verticalLayout_4.addItem(spacerItem1)
		self.horizontalLayout_6.addLayout(self.verticalLayout_4)

		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setSpacing(0)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.menuWidget = QtGui.QWidget(self.top_navBar_scrollAreaWidgetContents)
		self.menuWidget.setObjectName(_fromUtf8("menuWidget"))

		self.horizontalLayout = QtGui.QHBoxLayout(self.menuWidget)
		self.horizontalLayout.setContentsMargins(5, 0, 0, 0)
		self.horizontalLayout.setSpacing(0)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		spacerItem2 = QtGui.QSpacerItem(1, 18, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.horizontalLayout.addItem(spacerItem2)
		self.verticalLayout_2.addWidget(self.menuWidget)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setContentsMargins(10, 0, -1, 8)
		self.horizontalLayout_2.setSpacing(12)
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.pageLink_MySpace = QtGui.QPushButton(self.top_navBar_scrollAreaWidgetContents)
		self.pageLink_MySpace.setMinimumSize(QtCore.QSize(74, 0))
		self.pageLink_MySpace.setMaximumSize(QtCore.QSize(50, 24))

		font = QtGui.QFont()
		font.setPointSize(12)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_MySpace.setFont(font)
		self.pageLink_MySpace.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_MySpace.setAutoFillBackground(False)
		self.pageLink_MySpace.setStyleSheet(_fromUtf8("QPushButton{\n"
"		        color: rgb(40,40,40);\n"
"		        background-color: transparent;\n"
"			    border-color: transparent;\n"
"			}\n"
"			QPushButton:hover{\n"
"		        color: rgb(110,110,110);\n"
"		        background-color: transparent;\n"
"			}\n"
"		    QPushButton:checked{\n"
"		        color: blue;\n"
"		        background-color: transparent;\n"
"		        background-color: transparent;\n"
"			}\n"
"		    QPushButton:focus:pressed {\n"
"		        color:lightblue;\n"
"		        background-color: transparent;\n"
"			}"))
		self.pageLink_MySpace.setCheckable(True)
		self.pageLink_MySpace.setChecked(False)
		self.pageLink_MySpace.setFlat(True)
		self.pageLink_MySpace.setObjectName(_fromUtf8("pageLink_MySpace"))
		self.horizontalLayout_2.addWidget(self.pageLink_MySpace)

		self.pageLink_Project = QtGui.QPushButton(self.top_navBar_scrollAreaWidgetContents)
		self.pageLink_Project.setMinimumSize(QtCore.QSize(71, 0))
		self.pageLink_Project.setMaximumSize(QtCore.QSize(71, 24))

		palette = QtGui.QPalette()

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Midlight, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Mid, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.BrightText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Shadow, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 127))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.AlternateBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ToolTipBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ToolTipText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Midlight, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Mid, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.BrightText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Shadow, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 127))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.AlternateBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ToolTipBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ToolTipText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Midlight, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Mid, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.BrightText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Shadow, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.AlternateBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ToolTipBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ToolTipText, brush)
		self.pageLink_Project.setPalette(palette)

		font = QtGui.QFont()
		font.setPointSize(12)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_Project.setFont(font)
		self.pageLink_Project.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_Project.setStatusTip(_fromUtf8(""))
		self.pageLink_Project.setAutoFillBackground(False)
		self.pageLink_Project.setStyleSheet(_fromUtf8("QPushButton{\n"
"	color:rgb(74,74,74);\n"
"	background-color: transparent;\n"
"}\n"
"QPushButton:hover{\n"
"	color:orange;\n"
"	background-color: transparent;\n"
"}\n"
"QPushButton:checked{\n"
"    color:rgb(1,1,1);\n"
"	background-color: transparent;\n"
"}\n"
"QPushButton:focus:pressed {\n"
"	 color:orange;\n"
"	background-color: transparent;\n"
"}\n"
""))
		self.pageLink_Project.setCheckable(True)
		self.pageLink_Project.setChecked(False)
		self.pageLink_Project.setFlat(True)
		self.pageLink_Project.setObjectName(_fromUtf8("pageLink_Project"))

		self.buttonGroup = QtGui.QButtonGroup(MainWindow)
		self.buttonGroup.setObjectName(_fromUtf8("buttonGroup"))
		self.buttonGroup.addButton(self.pageLink_Project)
		self.horizontalLayout_2.addWidget(self.pageLink_Project)

		self.pageLink_User = QtGui.QPushButton(self.top_navBar_scrollAreaWidgetContents)
		self.pageLink_User.setMinimumSize(QtCore.QSize(59, 0))
		self.pageLink_User.setMaximumSize(QtCore.QSize(59, 24))

		palette = QtGui.QPalette()

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Midlight, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Mid, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.BrightText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Shadow, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 127))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.AlternateBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ToolTipBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ToolTipText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Midlight, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Mid, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.BrightText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Shadow, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 127))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.AlternateBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ToolTipBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ToolTipText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Midlight, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Mid, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.BrightText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Shadow, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.AlternateBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ToolTipBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ToolTipText, brush)
		self.pageLink_User.setPalette(palette)

		font = QtGui.QFont()
		font.setPointSize(12)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_User.setFont(font)
		self.pageLink_User.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_User.setAutoFillBackground(False)
		self.pageLink_User.setStyleSheet(_fromUtf8("QPushButton{\n"
"	color:rgb(74,74,74);\n"
"	background-color: transparent;\n"
"}\n"
"QPushButton:hover{\n"
"	color:orange;\n"
"	background-color: transparent;\n"
"}\n"
"QPushButton:checked{\n"
"    color:rgb(1,1,1);\n"
"	background-color: transparent;\n"
"}\n"
"QPushButton:focus:pressed {\n"
"	 color:orange;\n"
"	background-color: transparent;\n"
"}\n"
""))
		self.pageLink_User.setCheckable(True)
		self.pageLink_User.setChecked(False)
		self.pageLink_User.setFlat(True)
		self.pageLink_User.setObjectName(_fromUtf8("pageLink_User"))
		self.buttonGroup.addButton(self.pageLink_User)
		self.horizontalLayout_2.addWidget(self.pageLink_User)

		self.pageLink_Hours = QtGui.QPushButton(self.top_navBar_scrollAreaWidgetContents)
		self.pageLink_Hours.setMinimumSize(QtCore.QSize(56, 0))
		self.pageLink_Hours.setMaximumSize(QtCore.QSize(56, 24))

		palette = QtGui.QPalette()

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Midlight, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Mid, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.BrightText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Shadow, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 127))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.AlternateBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ToolTipBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ToolTipText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Midlight, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Mid, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.BrightText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Shadow, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 127))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.AlternateBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ToolTipBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ToolTipText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Midlight, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Mid, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.BrightText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Shadow, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.AlternateBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ToolTipBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ToolTipText, brush)
		self.pageLink_Hours.setPalette(palette)

		font = QtGui.QFont()
		font.setPointSize(12)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_Hours.setFont(font)
		self.pageLink_Hours.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_Hours.setAutoFillBackground(False)
		self.pageLink_Hours.setStyleSheet(_fromUtf8("QPushButton{\n"
"	color:rgb(74,74,74);\n"
"	background-color: transparent;\n"
"}\n"
"QPushButton:hover{\n"
"	color:orange;\n"
"	background-color: transparent;\n"
"}\n"
"QPushButton:checked{\n"
"    color:rgb(1,1,1);\n"
"	background-color: transparent;\n"
"}\n"
"QPushButton:focus:pressed {\n"
"	 color:orange;\n"
"	background-color: transparent;\n"
"}\n"
""))
		self.pageLink_Hours.setCheckable(True)
		self.pageLink_Hours.setChecked(False)
		self.pageLink_Hours.setFlat(True)
		self.pageLink_Hours.setObjectName(_fromUtf8("pageLink_Hours"))
		self.horizontalLayout_2.addWidget(self.pageLink_Hours)

		self.pageLink_MyTasks = QtGui.QPushButton(self.top_navBar_scrollAreaWidgetContents)
		self.pageLink_MyTasks.setMinimumSize(QtCore.QSize(50, 0))
		self.pageLink_MyTasks.setMaximumSize(QtCore.QSize(50, 24))

		palette = QtGui.QPalette()

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Midlight, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Mid, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.BrightText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Shadow, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 127))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.AlternateBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ToolTipBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ToolTipText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Midlight, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Mid, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.BrightText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Shadow, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 127))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.AlternateBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ToolTipBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ToolTipText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Midlight, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Mid, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.BrightText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Shadow, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.AlternateBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ToolTipBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ToolTipText, brush)
		self.pageLink_MyTasks.setPalette(palette)

		font = QtGui.QFont()
		font.setPointSize(12)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_MyTasks.setFont(font)
		self.pageLink_MyTasks.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_MyTasks.setAutoFillBackground(False)
		self.pageLink_MyTasks.setStyleSheet(_fromUtf8("QPushButton{\n"
"	color:rgb(74,74,74);\n"
"	background-color: transparent;\n"
"}\n"
"QPushButton:hover{\n"
"	color:orange;\n"
"	background-color: transparent;\n"
"}\n"
"QPushButton:checked{\n"
"    color:rgb(1,1,1);\n"
"	background-color: transparent;\n"
"}\n"
"QPushButton:focus:pressed {\n"
"	 color:orange;\n"
"	background-color: transparent;\n"
"}\n"
""))
		self.pageLink_MyTasks.setCheckable(True)
		self.pageLink_MyTasks.setChecked(False)
		self.pageLink_MyTasks.setFlat(True)
		self.pageLink_MyTasks.setObjectName(_fromUtf8("pageLink_MyTasks"))
		self.buttonGroup.addButton(self.pageLink_MyTasks)
		self.horizontalLayout_2.addWidget(self.pageLink_MyTasks)

		self.horizontalLayout_7 = QtGui.QHBoxLayout()
		self.horizontalLayout_7.setSpacing(1)
		self.horizontalLayout_7.setObjectName(_fromUtf8("horizontalLayout_7"))

		self.pageLink_Note = QtGui.QPushButton(self.top_navBar_scrollAreaWidgetContents)
		self.pageLink_Note.setMaximumSize(QtCore.QSize(52, 24))

		palette = QtGui.QPalette()

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Midlight, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Mid, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.BrightText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Shadow, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 127))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.AlternateBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ToolTipBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ToolTipText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Midlight, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Mid, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.BrightText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Shadow, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 127))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.AlternateBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ToolTipBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ToolTipText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Midlight, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Mid, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.BrightText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Shadow, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.AlternateBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ToolTipBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ToolTipText, brush)
		self.pageLink_Note.setPalette(palette)

		font = QtGui.QFont()
		font.setPointSize(12)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_Note.setFont(font)
		self.pageLink_Note.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_Note.setAutoFillBackground(False)
		self.pageLink_Note.setStyleSheet(_fromUtf8("QPushButton{\n"
"	color:rgb(74,74,74);\n"
"	background-color: transparent;\n"
"}\n"
"QPushButton:hover{\n"
"	color:orange;\n"
"	background-color: transparent;\n"
"}\n"
"QPushButton:checked{\n"
"    color:rgb(1,1,1);\n"
"	background-color: transparent;\n"
"}\n"
"QPushButton:focus:pressed {\n"
"	 color:orange;\n"
"	background-color: transparent;\n"
"}\n"
""))
		self.pageLink_Note.setCheckable(True)
		self.pageLink_Note.setChecked(False)
		self.pageLink_Note.setFlat(True)
		self.pageLink_Note.setObjectName(_fromUtf8("pageLink_Note"))
		self.buttonGroup.addButton(self.pageLink_Note)
		self.horizontalLayout_7.addWidget(self.pageLink_Note)

		self.noteCountLabel = QtGui.QLabel(self.top_navBar_scrollAreaWidgetContents)
		self.noteCountLabel.setMinimumSize(QtCore.QSize(0, 24))
		self.noteCountLabel.setMaximumSize(QtCore.QSize(16777215, 23))
		self.noteCountLabel.setStyleSheet(_fromUtf8("border-radius: 5px;\n"
"background: grey;\n"
"border: 1px solid rgb(88,88,88,222);\n"
"color: white;\n"
"font-size: 10px;\n"
"margin-left: 2px;\n"
"margin-bottom: 8px;\n"
"padding: 1px\n"
"/*\n"
"color: white;\n"
"margin-bottom: 8px;\n"
"background: transparent;\n"
"color: rgb(88,88,88,222);\n"
"*/"))
		self.noteCountLabel.setObjectName(_fromUtf8("noteCountLabel"))
		self.horizontalLayout_7.addWidget(self.noteCountLabel)
		self.horizontalLayout_2.addLayout(self.horizontalLayout_7)

		self.pageLink_Pages = QtGui.QPushButton(self.top_navBar_scrollAreaWidgetContents)
		self.pageLink_Pages.setMinimumSize(QtCore.QSize(63, 0))
		self.pageLink_Pages.setMaximumSize(QtCore.QSize(63, 24))

		palette = QtGui.QPalette()

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Midlight, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Mid, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.BrightText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Shadow, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 127))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.AlternateBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ToolTipBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ToolTipText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Midlight, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Mid, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.BrightText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Shadow, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 127))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.AlternateBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ToolTipBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ToolTipText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Midlight, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Mid, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.BrightText, brush)

		brush = QtGui.QBrush(QtGui.QColor(74, 74, 74))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Shadow, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.AlternateBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ToolTipBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ToolTipText, brush)
		self.pageLink_Pages.setPalette(palette)

		font = QtGui.QFont()
		font.setPointSize(12)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_Pages.setFont(font)
		self.pageLink_Pages.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_Pages.setAutoFillBackground(False)
		self.pageLink_Pages.setStyleSheet(_fromUtf8("QPushButton{\n"
"	color:rgb(74,74,74);\n"
"	background-color: transparent;\n"
"}\n"
"QPushButton:hover{\n"
"	color:orange;\n"
"	background-color: transparent;\n"
"}\n"
"QPushButton:checked{\n"
"    color:rgb(1,1,1);\n"
"	background-color: transparent;\n"
"}\n"
"QPushButton:focus:pressed {\n"
"	 color:orange;\n"
"	background-color: transparent;\n"
"}\n"
""))
		self.pageLink_Pages.setCheckable(True)
		self.pageLink_Pages.setChecked(False)
		self.pageLink_Pages.setFlat(True)
		self.pageLink_Pages.setObjectName(_fromUtf8("pageLink_Pages"))
		self.buttonGroup.addButton(self.pageLink_Pages)
		self.horizontalLayout_2.addWidget(self.pageLink_Pages)

		self.testRunningWIdget = QtGui.QWidget(self.top_navBar_scrollAreaWidgetContents)
		self.testRunningWIdget.setMinimumSize(QtCore.QSize(420, 0))
		self.testRunningWIdget.setObjectName(_fromUtf8("testRunningWIdget"))

		self.horizontalLayout_10 = QtGui.QHBoxLayout(self.testRunningWIdget)
		self.horizontalLayout_10.setMargin(0)
		self.horizontalLayout_10.setObjectName(_fromUtf8("horizontalLayout_10"))

		self.clickalotLabel = QtGui.QLabel(self.testRunningWIdget)
		self.clickalotLabel.setMinimumSize(QtCore.QSize(140, 0))
		self.clickalotLabel.setStyleSheet(_fromUtf8("color:red;font-size:15px;font-weight:bold"))
		self.clickalotLabel.setObjectName(_fromUtf8("clickalotLabel"))
		self.horizontalLayout_10.addWidget(self.clickalotLabel)

		self.testStopButton = QtGui.QPushButton(self.testRunningWIdget)
		self.testStopButton.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: #4479BA;\n"
"    color:  white;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: lightgreen;\n"
"	color: black;\n"
" }\n"
"QPushButton::pressed {\n"
"    background: green;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.testStopButton.setObjectName(_fromUtf8("testStopButton"))
		self.horizontalLayout_10.addWidget(self.testStopButton)

		self.testInfoLabel = QtGui.QLabel(self.testRunningWIdget)
		self.testInfoLabel.setMinimumSize(QtCore.QSize(130, 0))
		self.testInfoLabel.setStyleSheet(_fromUtf8("color: rgb(40,40,40)"))
		self.testInfoLabel.setText(_fromUtf8(""))
		self.testInfoLabel.setObjectName(_fromUtf8("testInfoLabel"))
		self.horizontalLayout_10.addWidget(self.testInfoLabel)
		self.horizontalLayout_2.addWidget(self.testRunningWIdget)

		spacerItem3 = QtGui.QSpacerItem(346, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem3)
		self.verticalLayout_2.addLayout(self.horizontalLayout_2)
		self.horizontalLayout_6.addLayout(self.verticalLayout_2)

		spacerItem4 = QtGui.QSpacerItem(20, 13, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.horizontalLayout_6.addItem(spacerItem4)

		self.verticalLayout_5 = QtGui.QVBoxLayout()
		self.verticalLayout_5.setSpacing(0)
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setSpacing(0)
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		spacerItem5 = QtGui.QSpacerItem(68, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_3.addItem(spacerItem5)
		self.verticalLayout_5.addLayout(self.horizontalLayout_3)

		spacerItem6 = QtGui.QSpacerItem(22, 29, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_5.addItem(spacerItem6)

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setSpacing(0)
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		spacerItem7 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_5.addItem(spacerItem7)

		self.test_db_warning = QtGui.QLabel(self.top_navBar_scrollAreaWidgetContents)
		self.test_db_warning.setStyleSheet(_fromUtf8("color:grey; font-size:18;font-weight:bold"))
		self.test_db_warning.setText(_fromUtf8(""))
		self.test_db_warning.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.test_db_warning.setObjectName(_fromUtf8("test_db_warning"))
		self.horizontalLayout_5.addWidget(self.test_db_warning)

		spacerItem8 = QtGui.QSpacerItem(9, 0, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_5.addItem(spacerItem8)

		self.login_button = QtGui.QPushButton(self.top_navBar_scrollAreaWidgetContents)
		self.login_button.setMinimumSize(QtCore.QSize(60, 0))
		self.login_button.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.login_button.setFocusPolicy(QtCore.Qt.NoFocus)
		self.login_button.setStyleSheet(_fromUtf8("QPushButton{\n"
"	color:rgb(240,0,0);\n"
"	background-color: transparent;\n"
"	text-align:right;\n"
"}\n"
"QPushButton:hover{color:orange;}"))

		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/qshot/entities/User.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.login_button.setIcon(icon2)
		self.login_button.setIconSize(QtCore.QSize(14, 14))
		self.login_button.setFlat(True)
		self.login_button.setObjectName(_fromUtf8("login_button"))
		self.horizontalLayout_5.addWidget(self.login_button)

		self.toolButton = QtGui.QPushButton(self.top_navBar_scrollAreaWidgetContents)
		self.toolButton.setMaximumSize(QtCore.QSize(67, 16777215))
		self.toolButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.toolButton.setStyleSheet(_fromUtf8("QPushButton{\n"
"               color:rgb(64,64,64);\n"
"               background-color: transparent;\n"
"}\n"
"QPushButton:hover{color:orange;}"))

		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(_fromUtf8("../../icons/icons/actions/config_dark.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.toolButton.setIcon(icon3)
		self.toolButton.setIconSize(QtCore.QSize(18, 18))
		self.toolButton.setFlat(True)
		self.toolButton.setObjectName(_fromUtf8("toolButton"))
		self.horizontalLayout_5.addWidget(self.toolButton)
		self.verticalLayout_5.addLayout(self.horizontalLayout_5)

		spacerItem9 = QtGui.QSpacerItem(20, 1, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.verticalLayout_5.addItem(spacerItem9)
		self.horizontalLayout_6.addLayout(self.verticalLayout_5)
		self.top_navBar_scrollArea.setWidget(self.top_navBar_scrollAreaWidgetContents)
		self.verticalLayout_3.addWidget(self.top_navBar_scrollArea)

		self.subTopBar = QtGui.QFrame(self.widget)
		self.subTopBar.setMaximumSize(QtCore.QSize(16777215, 29))
		self.subTopBar.setStyleSheet(_fromUtf8("background-color: rgb(45,45,45);"))
		self.subTopBar.setFrameShape(QtGui.QFrame.NoFrame)
		self.subTopBar.setFrameShadow(QtGui.QFrame.Raised)
		self.subTopBar.setObjectName(_fromUtf8("subTopBar"))

		self.horizontalLayout_4 = QtGui.QHBoxLayout(self.subTopBar)
		self.horizontalLayout_4.setContentsMargins(9, 5, 9, 4)
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.previousButton = QtGui.QPushButton(self.subTopBar)
		self.previousButton.setMinimumSize(QtCore.QSize(20, 0))
		self.previousButton.setMaximumSize(QtCore.QSize(20, 16777215))
		self.previousButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.previousButton.setText(_fromUtf8(""))

		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(_fromUtf8("../../icons/icons/arrow/chrome_left.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.previousButton.setIcon(icon4)
		self.previousButton.setFlat(True)
		self.previousButton.setObjectName(_fromUtf8("previousButton"))
		self.horizontalLayout_4.addWidget(self.previousButton)

		self.nextButton = QtGui.QPushButton(self.subTopBar)
		self.nextButton.setMinimumSize(QtCore.QSize(20, 0))
		self.nextButton.setMaximumSize(QtCore.QSize(20, 16777215))
		self.nextButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.nextButton.setText(_fromUtf8(""))

		icon5 = QtGui.QIcon()
		icon5.addPixmap(QtGui.QPixmap(_fromUtf8("../../icons/icons/arrow/chrome_right.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.nextButton.setIcon(icon5)
		self.nextButton.setFlat(True)
		self.nextButton.setObjectName(_fromUtf8("nextButton"))
		self.horizontalLayout_4.addWidget(self.nextButton)

		self.subTopBar_scrollArea = QtGui.QScrollArea(self.subTopBar)
		self.subTopBar_scrollArea.setStyleSheet(_fromUtf8("QPushButton{color: rgb(180,180,180);\n"
"            background-color: transparent;}\n"
"QPushButton:hover{color:orange}\n"
"QPushButton:checked{color: rgb(230,230,230);}"))
		self.subTopBar_scrollArea.setFrameShape(QtGui.QFrame.NoFrame)
		self.subTopBar_scrollArea.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.subTopBar_scrollArea.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.subTopBar_scrollArea.setWidgetResizable(True)
		self.subTopBar_scrollArea.setObjectName(_fromUtf8("subTopBar_scrollArea"))

		self.subTopBar_widgetContents = QtGui.QWidget()
		self.subTopBar_widgetContents.setGeometry(QtCore.QRect(0, 0, 1283, 24))
		self.subTopBar_widgetContents.setObjectName(_fromUtf8("subTopBar_widgetContents"))

		self.horizontalLayout_9 = QtGui.QHBoxLayout(self.subTopBar_widgetContents)
		self.horizontalLayout_9.setContentsMargins(7, 0, 0, 0)
		self.horizontalLayout_9.setSpacing(11)
		self.horizontalLayout_9.setObjectName(_fromUtf8("horizontalLayout_9"))

		self.pageLink_Overview = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLink_Overview.setMinimumSize(QtCore.QSize(65, 0))
		self.pageLink_Overview.setMaximumSize(QtCore.QSize(65, 24))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_Overview.setFont(font)
		self.pageLink_Overview.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_Overview.setStatusTip(_fromUtf8(""))
		self.pageLink_Overview.setCheckable(True)
		self.pageLink_Overview.setChecked(False)
		self.pageLink_Overview.setFlat(True)
		self.pageLink_Overview.setObjectName(_fromUtf8("pageLink_Overview"))
		self.buttonGroup.addButton(self.pageLink_Overview)
		self.horizontalLayout_9.addWidget(self.pageLink_Overview)

		self.pageLinkSep_Overview = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLinkSep_Overview.setMaximumSize(QtCore.QSize(10, 16777215))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Modern"))
		font.setPointSize(10)
		self.pageLinkSep_Overview.setFont(font)
		self.pageLinkSep_Overview.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLinkSep_Overview.setStyleSheet(_fromUtf8("color: grey;\n"
"background-color: transparent"))
		self.pageLinkSep_Overview.setFlat(True)
		self.pageLinkSep_Overview.setObjectName(_fromUtf8("pageLinkSep_Overview"))
		self.horizontalLayout_9.addWidget(self.pageLinkSep_Overview)

		self.pageLink_Asset = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLink_Asset.setMinimumSize(QtCore.QSize(50, 0))
		self.pageLink_Asset.setMaximumSize(QtCore.QSize(50, 24))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_Asset.setFont(font)
		self.pageLink_Asset.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_Asset.setStatusTip(_fromUtf8(""))
		self.pageLink_Asset.setCheckable(True)
		self.pageLink_Asset.setChecked(False)
		self.pageLink_Asset.setFlat(True)
		self.pageLink_Asset.setObjectName(_fromUtf8("pageLink_Asset"))
		self.buttonGroup.addButton(self.pageLink_Asset)
		self.horizontalLayout_9.addWidget(self.pageLink_Asset)

		self.pageLinkSep_Asset = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLinkSep_Asset.setMaximumSize(QtCore.QSize(10, 16777215))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Modern"))
		font.setPointSize(10)
		self.pageLinkSep_Asset.setFont(font)
		self.pageLinkSep_Asset.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLinkSep_Asset.setStyleSheet(_fromUtf8("color: grey;\n"
"background-color: transparent"))
		self.pageLinkSep_Asset.setFlat(True)
		self.pageLinkSep_Asset.setObjectName(_fromUtf8("pageLinkSep_Asset"))
		self.horizontalLayout_9.addWidget(self.pageLinkSep_Asset)

		self.pageLink_Element = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLink_Element.setMinimumSize(QtCore.QSize(63, 0))
		self.pageLink_Element.setMaximumSize(QtCore.QSize(57, 24))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_Element.setFont(font)
		self.pageLink_Element.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_Element.setCheckable(True)
		self.pageLink_Element.setChecked(False)
		self.pageLink_Element.setFlat(True)
		self.pageLink_Element.setObjectName(_fromUtf8("pageLink_Element"))
		self.horizontalLayout_9.addWidget(self.pageLink_Element)

		self.pageLinkSep_Element = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLinkSep_Element.setMaximumSize(QtCore.QSize(10, 16777215))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Modern"))
		font.setPointSize(10)
		self.pageLinkSep_Element.setFont(font)
		self.pageLinkSep_Element.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLinkSep_Element.setStyleSheet(_fromUtf8("color: grey;\n"
"background-color: transparent"))
		self.pageLinkSep_Element.setFlat(True)
		self.pageLinkSep_Element.setObjectName(_fromUtf8("pageLinkSep_Element"))
		self.horizontalLayout_9.addWidget(self.pageLinkSep_Element)

		self.pageLink_Slate = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLink_Slate.setMinimumSize(QtCore.QSize(57, 0))
		self.pageLink_Slate.setMaximumSize(QtCore.QSize(57, 24))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_Slate.setFont(font)
		self.pageLink_Slate.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_Slate.setCheckable(True)
		self.pageLink_Slate.setChecked(False)
		self.pageLink_Slate.setFlat(True)
		self.pageLink_Slate.setObjectName(_fromUtf8("pageLink_Slate"))
		self.buttonGroup.addButton(self.pageLink_Slate)
		self.horizontalLayout_9.addWidget(self.pageLink_Slate)

		self.pageLinkSep_Slate = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLinkSep_Slate.setMaximumSize(QtCore.QSize(10, 16777215))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Modern"))
		font.setPointSize(10)
		self.pageLinkSep_Slate.setFont(font)
		self.pageLinkSep_Slate.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLinkSep_Slate.setStyleSheet(_fromUtf8("color: grey;\n"
"background-color: transparent"))
		self.pageLinkSep_Slate.setFlat(True)
		self.pageLinkSep_Slate.setObjectName(_fromUtf8("pageLinkSep_Slate"))
		self.horizontalLayout_9.addWidget(self.pageLinkSep_Slate)

		self.pageLink_Sequence = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLink_Sequence.setMinimumSize(QtCore.QSize(77, 0))
		self.pageLink_Sequence.setMaximumSize(QtCore.QSize(77, 24))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_Sequence.setFont(font)
		self.pageLink_Sequence.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_Sequence.setCheckable(True)
		self.pageLink_Sequence.setChecked(False)
		self.pageLink_Sequence.setFlat(True)
		self.pageLink_Sequence.setObjectName(_fromUtf8("pageLink_Sequence"))
		self.buttonGroup.addButton(self.pageLink_Sequence)
		self.horizontalLayout_9.addWidget(self.pageLink_Sequence)

		self.pageLinkSep_Sequence = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLinkSep_Sequence.setMaximumSize(QtCore.QSize(10, 16777215))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Modern"))
		font.setPointSize(10)
		self.pageLinkSep_Sequence.setFont(font)
		self.pageLinkSep_Sequence.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLinkSep_Sequence.setStyleSheet(_fromUtf8("color: grey;\n"
"background-color: transparent"))
		self.pageLinkSep_Sequence.setFlat(True)
		self.pageLinkSep_Sequence.setObjectName(_fromUtf8("pageLinkSep_Sequence"))
		self.horizontalLayout_9.addWidget(self.pageLinkSep_Sequence)

		self.pageLink_Scene = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLink_Scene.setMinimumSize(QtCore.QSize(57, 0))
		self.pageLink_Scene.setMaximumSize(QtCore.QSize(57, 24))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_Scene.setFont(font)
		self.pageLink_Scene.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_Scene.setCheckable(True)
		self.pageLink_Scene.setChecked(False)
		self.pageLink_Scene.setFlat(True)
		self.pageLink_Scene.setObjectName(_fromUtf8("pageLink_Scene"))
		self.buttonGroup.addButton(self.pageLink_Scene)
		self.horizontalLayout_9.addWidget(self.pageLink_Scene)

		self.pageLinkSep_Scene = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLinkSep_Scene.setMaximumSize(QtCore.QSize(10, 16777215))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Modern"))
		font.setPointSize(10)
		self.pageLinkSep_Scene.setFont(font)
		self.pageLinkSep_Scene.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLinkSep_Scene.setStyleSheet(_fromUtf8("color: grey;\n"
"background-color: transparent"))
		self.pageLinkSep_Scene.setFlat(True)
		self.pageLinkSep_Scene.setObjectName(_fromUtf8("pageLinkSep_Scene"))
		self.horizontalLayout_9.addWidget(self.pageLinkSep_Scene)

		self.pageLink_Shot = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLink_Shot.setMinimumSize(QtCore.QSize(44, 0))
		self.pageLink_Shot.setMaximumSize(QtCore.QSize(44, 24))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_Shot.setFont(font)
		self.pageLink_Shot.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_Shot.setCheckable(True)
		self.pageLink_Shot.setChecked(False)
		self.pageLink_Shot.setFlat(True)
		self.pageLink_Shot.setObjectName(_fromUtf8("pageLink_Shot"))
		self.buttonGroup.addButton(self.pageLink_Shot)
		self.horizontalLayout_9.addWidget(self.pageLink_Shot)

		self.pageLinkSep_Shot = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLinkSep_Shot.setMaximumSize(QtCore.QSize(10, 16777215))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Modern"))
		font.setPointSize(10)
		self.pageLinkSep_Shot.setFont(font)
		self.pageLinkSep_Shot.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLinkSep_Shot.setStyleSheet(_fromUtf8("color: grey;\n"
"background-color: transparent"))
		self.pageLinkSep_Shot.setFlat(True)
		self.pageLinkSep_Shot.setObjectName(_fromUtf8("pageLinkSep_Shot"))
		self.horizontalLayout_9.addWidget(self.pageLinkSep_Shot)

		self.pageLink_Task = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLink_Task.setMinimumSize(QtCore.QSize(42, 0))
		self.pageLink_Task.setMaximumSize(QtCore.QSize(42, 24))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_Task.setFont(font)
		self.pageLink_Task.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_Task.setCheckable(True)
		self.pageLink_Task.setChecked(False)
		self.pageLink_Task.setFlat(True)
		self.pageLink_Task.setObjectName(_fromUtf8("pageLink_Task"))
		self.buttonGroup.addButton(self.pageLink_Task)
		self.horizontalLayout_9.addWidget(self.pageLink_Task)

		self.pageLinkSep_Task = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLinkSep_Task.setMaximumSize(QtCore.QSize(10, 16777215))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Modern"))
		font.setPointSize(10)
		self.pageLinkSep_Task.setFont(font)
		self.pageLinkSep_Task.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLinkSep_Task.setStyleSheet(_fromUtf8("color: grey;\n"
"background-color: transparent"))
		self.pageLinkSep_Task.setFlat(True)
		self.pageLinkSep_Task.setObjectName(_fromUtf8("pageLinkSep_Task"))
		self.horizontalLayout_9.addWidget(self.pageLinkSep_Task)

		self.pageLink_Take = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLink_Take.setMinimumSize(QtCore.QSize(42, 0))
		self.pageLink_Take.setMaximumSize(QtCore.QSize(42, 24))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_Take.setFont(font)
		self.pageLink_Take.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_Take.setCheckable(True)
		self.pageLink_Take.setChecked(False)
		self.pageLink_Take.setFlat(True)
		self.pageLink_Take.setObjectName(_fromUtf8("pageLink_Take"))
		self.buttonGroup.addButton(self.pageLink_Take)
		self.horizontalLayout_9.addWidget(self.pageLink_Take)

		self.pageLinkSep_Take = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLinkSep_Take.setMaximumSize(QtCore.QSize(10, 16777215))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Modern"))
		font.setPointSize(10)
		self.pageLinkSep_Take.setFont(font)
		self.pageLinkSep_Take.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLinkSep_Take.setStyleSheet(_fromUtf8("color: grey;\n"
"background-color: transparent"))
		self.pageLinkSep_Take.setFlat(True)
		self.pageLinkSep_Take.setObjectName(_fromUtf8("pageLinkSep_Take"))
		self.horizontalLayout_9.addWidget(self.pageLinkSep_Take)

		self.pageLink_Version = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLink_Version.setMinimumSize(QtCore.QSize(60, 0))
		self.pageLink_Version.setMaximumSize(QtCore.QSize(60, 24))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_Version.setFont(font)
		self.pageLink_Version.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_Version.setCheckable(True)
		self.pageLink_Version.setChecked(False)
		self.pageLink_Version.setFlat(True)
		self.pageLink_Version.setObjectName(_fromUtf8("pageLink_Version"))
		self.buttonGroup.addButton(self.pageLink_Version)
		self.horizontalLayout_9.addWidget(self.pageLink_Version)

		self.pageLinkSep_Version = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLinkSep_Version.setMaximumSize(QtCore.QSize(10, 16777215))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Modern"))
		font.setPointSize(10)
		self.pageLinkSep_Version.setFont(font)
		self.pageLinkSep_Version.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLinkSep_Version.setStyleSheet(_fromUtf8("color: grey;\n"
"background-color: transparent"))
		self.pageLinkSep_Version.setFlat(True)
		self.pageLinkSep_Version.setObjectName(_fromUtf8("pageLinkSep_Version"))
		self.horizontalLayout_9.addWidget(self.pageLinkSep_Version)

		self.pageLink_Render = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLink_Render.setMinimumSize(QtCore.QSize(60, 0))
		self.pageLink_Render.setMaximumSize(QtCore.QSize(60, 24))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_Render.setFont(font)
		self.pageLink_Render.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_Render.setCheckable(True)
		self.pageLink_Render.setChecked(False)
		self.pageLink_Render.setFlat(True)
		self.pageLink_Render.setObjectName(_fromUtf8("pageLink_Render"))
		self.buttonGroup.addButton(self.pageLink_Render)
		self.horizontalLayout_9.addWidget(self.pageLink_Render)

		self.pageLinkSep_Render = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLinkSep_Render.setMaximumSize(QtCore.QSize(10, 16777215))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Modern"))
		font.setPointSize(10)
		self.pageLinkSep_Render.setFont(font)
		self.pageLinkSep_Render.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLinkSep_Render.setStyleSheet(_fromUtf8("color: grey;\n"
"background-color: transparent"))
		self.pageLinkSep_Render.setFlat(True)
		self.pageLinkSep_Render.setObjectName(_fromUtf8("pageLinkSep_Render"))
		self.horizontalLayout_9.addWidget(self.pageLinkSep_Render)

		self.pageLink_Assetfile = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLink_Assetfile.setMinimumSize(QtCore.QSize(48, 0))
		self.pageLink_Assetfile.setMaximumSize(QtCore.QSize(48, 24))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_Assetfile.setFont(font)
		self.pageLink_Assetfile.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_Assetfile.setCheckable(True)
		self.pageLink_Assetfile.setChecked(False)
		self.pageLink_Assetfile.setFlat(True)
		self.pageLink_Assetfile.setObjectName(_fromUtf8("pageLink_Assetfile"))
		self.buttonGroup.addButton(self.pageLink_Assetfile)
		self.horizontalLayout_9.addWidget(self.pageLink_Assetfile)

		self.pageLinkSep_Movie = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLinkSep_Movie.setMaximumSize(QtCore.QSize(10, 16777215))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Modern"))
		font.setPointSize(10)
		self.pageLinkSep_Movie.setFont(font)
		self.pageLinkSep_Movie.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLinkSep_Movie.setStyleSheet(_fromUtf8("color: grey;\n"
"background-color: transparent"))
		self.pageLinkSep_Movie.setFlat(True)
		self.pageLinkSep_Movie.setObjectName(_fromUtf8("pageLinkSep_Movie"))
		self.horizontalLayout_9.addWidget(self.pageLinkSep_Movie)

		self.pageLink_Playlist = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLink_Playlist.setMinimumSize(QtCore.QSize(50, 0))
		self.pageLink_Playlist.setMaximumSize(QtCore.QSize(46, 24))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_Playlist.setFont(font)
		self.pageLink_Playlist.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_Playlist.setCheckable(True)
		self.pageLink_Playlist.setChecked(False)
		self.pageLink_Playlist.setFlat(True)
		self.pageLink_Playlist.setObjectName(_fromUtf8("pageLink_Playlist"))
		self.buttonGroup.addButton(self.pageLink_Playlist)
		self.horizontalLayout_9.addWidget(self.pageLink_Playlist)

		self.pageLinkSep_Playlist = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLinkSep_Playlist.setMaximumSize(QtCore.QSize(10, 16777215))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Modern"))
		font.setPointSize(10)
		self.pageLinkSep_Playlist.setFont(font)
		self.pageLinkSep_Playlist.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLinkSep_Playlist.setStyleSheet(_fromUtf8("color: grey;\n"
"background-color: transparent"))
		self.pageLinkSep_Playlist.setFlat(True)
		self.pageLinkSep_Playlist.setObjectName(_fromUtf8("pageLinkSep_Playlist"))
		self.horizontalLayout_9.addWidget(self.pageLinkSep_Playlist)

		self.pageLink_Cutlist = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLink_Cutlist.setMinimumSize(QtCore.QSize(54, 0))
		self.pageLink_Cutlist.setMaximumSize(QtCore.QSize(46, 24))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_Cutlist.setFont(font)
		self.pageLink_Cutlist.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_Cutlist.setCheckable(True)
		self.pageLink_Cutlist.setChecked(False)
		self.pageLink_Cutlist.setFlat(True)
		self.pageLink_Cutlist.setObjectName(_fromUtf8("pageLink_Cutlist"))
		self.buttonGroup.addButton(self.pageLink_Cutlist)
		self.horizontalLayout_9.addWidget(self.pageLink_Cutlist)

		self.pageLinkSep_Cutlist = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLinkSep_Cutlist.setMaximumSize(QtCore.QSize(10, 16777215))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Modern"))
		font.setPointSize(10)
		self.pageLinkSep_Cutlist.setFont(font)
		self.pageLinkSep_Cutlist.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLinkSep_Cutlist.setStyleSheet(_fromUtf8("color: grey;\n"
"background-color: transparent"))
		self.pageLinkSep_Cutlist.setFlat(True)
		self.pageLinkSep_Cutlist.setObjectName(_fromUtf8("pageLinkSep_Cutlist"))
		self.horizontalLayout_9.addWidget(self.pageLinkSep_Cutlist)

		self.pageLink_Movie = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLink_Movie.setMinimumSize(QtCore.QSize(48, 0))
		self.pageLink_Movie.setMaximumSize(QtCore.QSize(48, 24))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_Movie.setFont(font)
		self.pageLink_Movie.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_Movie.setCheckable(True)
		self.pageLink_Movie.setChecked(False)
		self.pageLink_Movie.setFlat(True)
		self.pageLink_Movie.setObjectName(_fromUtf8("pageLink_Movie"))
		self.buttonGroup.addButton(self.pageLink_Movie)
		self.horizontalLayout_9.addWidget(self.pageLink_Movie)

		spacerItem10 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_9.addItem(spacerItem10)
		self.subTopBar_scrollArea.setWidget(self.subTopBar_widgetContents)
		self.horizontalLayout_4.addWidget(self.subTopBar_scrollArea)

		self.projectButton = QtGui.QPushButton(self.subTopBar)

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(True)
		font.setWeight(75)
		self.projectButton.setFont(font)
		self.projectButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.projectButton.setFlat(True)
		self.projectButton.setObjectName(_fromUtf8("projectButton"))
		self.horizontalLayout_4.addWidget(self.projectButton)

		self.button_open_projectdir = QtGui.QPushButton(self.subTopBar)
		self.button_open_projectdir.setMaximumSize(QtCore.QSize(22, 16777215))
		self.button_open_projectdir.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_open_projectdir.setText(_fromUtf8(""))

		icon6 = QtGui.QIcon()
		icon6.addPixmap(QtGui.QPixmap(_fromUtf8("../../resources/icons/icons/actions/nounproject_folder_open.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_open_projectdir.setIcon(icon6)
		self.button_open_projectdir.setFlat(True)
		self.button_open_projectdir.setObjectName(_fromUtf8("button_open_projectdir"))
		self.horizontalLayout_4.addWidget(self.button_open_projectdir)

		self.button_open_webpage = QtGui.QPushButton(self.subTopBar)
		self.button_open_webpage.setMaximumSize(QtCore.QSize(22, 16777215))
		self.button_open_webpage.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_open_webpage.setText(_fromUtf8(""))

		icon7 = QtGui.QIcon()
		icon7.addPixmap(QtGui.QPixmap(_fromUtf8("../../resources/icons/icons/publish.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_open_webpage.setIcon(icon7)
		self.button_open_webpage.setFlat(True)
		self.button_open_webpage.setObjectName(_fromUtf8("button_open_webpage"))
		self.horizontalLayout_4.addWidget(self.button_open_webpage)
		self.verticalLayout_3.addWidget(self.subTopBar)

		self.subTopBar_qproject = QtGui.QWidget(self.widget)
		self.subTopBar_qproject.setMaximumSize(QtCore.QSize(16777215, 29))
		self.subTopBar_qproject.setStyleSheet(_fromUtf8("background-color: rgb(56, 57, 122);"))
		self.subTopBar_qproject.setObjectName(_fromUtf8("subTopBar_qproject"))

		self.horizontalLayout_12 = QtGui.QHBoxLayout(self.subTopBar_qproject)
		self.horizontalLayout_12.setContentsMargins(9, 5, 9, 4)
		self.horizontalLayout_12.setObjectName(_fromUtf8("horizontalLayout_12"))

		spacerItem11 = QtGui.QSpacerItem(4, 20, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_12.addItem(spacerItem11)

		self.previousButton_2 = QtGui.QPushButton(self.subTopBar_qproject)
		self.previousButton_2.setMinimumSize(QtCore.QSize(20, 0))
		self.previousButton_2.setMaximumSize(QtCore.QSize(20, 16777215))
		self.previousButton_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.previousButton_2.setText(_fromUtf8(""))
		self.previousButton_2.setIcon(icon4)
		self.previousButton_2.setFlat(True)
		self.previousButton_2.setObjectName(_fromUtf8("previousButton_2"))
		self.horizontalLayout_12.addWidget(self.previousButton_2)

		self.nextButton_2 = QtGui.QPushButton(self.subTopBar_qproject)
		self.nextButton_2.setMinimumSize(QtCore.QSize(20, 0))
		self.nextButton_2.setMaximumSize(QtCore.QSize(20, 16777215))
		self.nextButton_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.nextButton_2.setText(_fromUtf8(""))
		self.nextButton_2.setIcon(icon5)
		self.nextButton_2.setFlat(True)
		self.nextButton_2.setObjectName(_fromUtf8("nextButton_2"))
		self.horizontalLayout_12.addWidget(self.nextButton_2)

		self.subTopBar_QProject_scrollArea = QtGui.QScrollArea(self.subTopBar_qproject)
		self.subTopBar_QProject_scrollArea.setStyleSheet(_fromUtf8("QPushButton{color: rgb(180,180,180);\n"
"            background-color: transparent;}\n"
"QPushButton:hover{color:orange}\n"
"QPushButton:checked{color: rgb(230,230,230);}"))
		self.subTopBar_QProject_scrollArea.setFrameShape(QtGui.QFrame.NoFrame)
		self.subTopBar_QProject_scrollArea.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.subTopBar_QProject_scrollArea.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.subTopBar_QProject_scrollArea.setWidgetResizable(True)
		self.subTopBar_QProject_scrollArea.setObjectName(_fromUtf8("subTopBar_QProject_scrollArea"))

		self.subTopBar_QProject_widgetContents_3 = QtGui.QWidget()
		self.subTopBar_QProject_widgetContents_3.setGeometry(QtCore.QRect(0, 0, 1237, 24))
		self.subTopBar_QProject_widgetContents_3.setObjectName(_fromUtf8("subTopBar_QProject_widgetContents_3"))

		self.horizontalLayout_14 = QtGui.QHBoxLayout(self.subTopBar_QProject_widgetContents_3)
		self.horizontalLayout_14.setContentsMargins(7, 0, 0, 0)
		self.horizontalLayout_14.setSpacing(11)
		self.horizontalLayout_14.setObjectName(_fromUtf8("horizontalLayout_14"))

		self.pageLink_ProjectsMain = QtGui.QPushButton(self.subTopBar_QProject_widgetContents_3)
		self.pageLink_ProjectsMain.setMinimumSize(QtCore.QSize(65, 0))
		self.pageLink_ProjectsMain.setMaximumSize(QtCore.QSize(65, 24))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_ProjectsMain.setFont(font)
		self.pageLink_ProjectsMain.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_ProjectsMain.setStatusTip(_fromUtf8(""))
		self.pageLink_ProjectsMain.setCheckable(True)
		self.pageLink_ProjectsMain.setChecked(False)
		self.pageLink_ProjectsMain.setFlat(True)
		self.pageLink_ProjectsMain.setObjectName(_fromUtf8("pageLink_ProjectsMain"))
		self.horizontalLayout_14.addWidget(self.pageLink_ProjectsMain)

		self.pageLinkSep_Overview_4 = QtGui.QPushButton(self.subTopBar_QProject_widgetContents_3)
		self.pageLinkSep_Overview_4.setMaximumSize(QtCore.QSize(10, 16777215))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Modern"))
		font.setPointSize(10)
		self.pageLinkSep_Overview_4.setFont(font)
		self.pageLinkSep_Overview_4.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLinkSep_Overview_4.setStyleSheet(_fromUtf8("color: grey;\n"
"background-color: transparent"))
		self.pageLinkSep_Overview_4.setFlat(True)
		self.pageLinkSep_Overview_4.setObjectName(_fromUtf8("pageLinkSep_Overview_4"))
		self.horizontalLayout_14.addWidget(self.pageLinkSep_Overview_4)

		self.pageLink_Role = QtGui.QPushButton(self.subTopBar_QProject_widgetContents_3)
		self.pageLink_Role.setEnabled(True)
		self.pageLink_Role.setMinimumSize(QtCore.QSize(50, 0))
		self.pageLink_Role.setMaximumSize(QtCore.QSize(50, 24))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_Role.setFont(font)
		self.pageLink_Role.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_Role.setStatusTip(_fromUtf8(""))
		self.pageLink_Role.setCheckable(True)
		self.pageLink_Role.setChecked(False)
		self.pageLink_Role.setFlat(True)
		self.pageLink_Role.setObjectName(_fromUtf8("pageLink_Role"))
		self.horizontalLayout_14.addWidget(self.pageLink_Role)

		self.pageLinkSep_Asset_2 = QtGui.QPushButton(self.subTopBar_QProject_widgetContents_3)
		self.pageLinkSep_Asset_2.setMaximumSize(QtCore.QSize(10, 16777215))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Modern"))
		font.setPointSize(10)
		self.pageLinkSep_Asset_2.setFont(font)
		self.pageLinkSep_Asset_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLinkSep_Asset_2.setStyleSheet(_fromUtf8("color: grey;\n"
"background-color: transparent"))
		self.pageLinkSep_Asset_2.setFlat(True)
		self.pageLinkSep_Asset_2.setObjectName(_fromUtf8("pageLinkSep_Asset_2"))
		self.horizontalLayout_14.addWidget(self.pageLinkSep_Asset_2)

		self.pageLink_Position = QtGui.QPushButton(self.subTopBar_QProject_widgetContents_3)
		self.pageLink_Position.setMinimumSize(QtCore.QSize(63, 0))
		self.pageLink_Position.setMaximumSize(QtCore.QSize(57, 24))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_Position.setFont(font)
		self.pageLink_Position.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_Position.setCheckable(True)
		self.pageLink_Position.setChecked(False)
		self.pageLink_Position.setFlat(True)
		self.pageLink_Position.setObjectName(_fromUtf8("pageLink_Position"))
		self.horizontalLayout_14.addWidget(self.pageLink_Position)

		self.pageLinkSep_Element_3 = QtGui.QPushButton(self.subTopBar_QProject_widgetContents_3)
		self.pageLinkSep_Element_3.setMaximumSize(QtCore.QSize(10, 16777215))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Modern"))
		font.setPointSize(10)
		self.pageLinkSep_Element_3.setFont(font)
		self.pageLinkSep_Element_3.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLinkSep_Element_3.setStyleSheet(_fromUtf8("color: grey;\n"
"background-color: transparent"))
		self.pageLinkSep_Element_3.setFlat(True)
		self.pageLinkSep_Element_3.setObjectName(_fromUtf8("pageLinkSep_Element_3"))
		self.horizontalLayout_14.addWidget(self.pageLinkSep_Element_3)

		self.pageLink_TaskGroup = QtGui.QPushButton(self.subTopBar_QProject_widgetContents_3)
		self.pageLink_TaskGroup.setEnabled(True)
		self.pageLink_TaskGroup.setMinimumSize(QtCore.QSize(77, 0))
		self.pageLink_TaskGroup.setMaximumSize(QtCore.QSize(77, 24))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_TaskGroup.setFont(font)
		self.pageLink_TaskGroup.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_TaskGroup.setCheckable(True)
		self.pageLink_TaskGroup.setChecked(False)
		self.pageLink_TaskGroup.setFlat(True)
		self.pageLink_TaskGroup.setObjectName(_fromUtf8("pageLink_TaskGroup"))
		self.horizontalLayout_14.addWidget(self.pageLink_TaskGroup)

		self.pageLinkSep_Sequence_4 = QtGui.QPushButton(self.subTopBar_QProject_widgetContents_3)
		self.pageLinkSep_Sequence_4.setMaximumSize(QtCore.QSize(10, 16777215))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Modern"))
		font.setPointSize(10)
		self.pageLinkSep_Sequence_4.setFont(font)
		self.pageLinkSep_Sequence_4.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLinkSep_Sequence_4.setStyleSheet(_fromUtf8("color: grey;\n"
"background-color: transparent"))
		self.pageLinkSep_Sequence_4.setFlat(True)
		self.pageLinkSep_Sequence_4.setObjectName(_fromUtf8("pageLinkSep_Sequence_4"))
		self.horizontalLayout_14.addWidget(self.pageLinkSep_Sequence_4)

		self.pageLink_Computer = QtGui.QPushButton(self.subTopBar_QProject_widgetContents_3)
		self.pageLink_Computer.setMinimumSize(QtCore.QSize(62, 0))
		self.pageLink_Computer.setMaximumSize(QtCore.QSize(44, 24))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_Computer.setFont(font)
		self.pageLink_Computer.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_Computer.setCheckable(True)
		self.pageLink_Computer.setChecked(False)
		self.pageLink_Computer.setFlat(True)
		self.pageLink_Computer.setObjectName(_fromUtf8("pageLink_Computer"))
		self.horizontalLayout_14.addWidget(self.pageLink_Computer)

		self.pageLinkSep_Shot_4 = QtGui.QPushButton(self.subTopBar_QProject_widgetContents_3)
		self.pageLinkSep_Shot_4.setMaximumSize(QtCore.QSize(10, 16777215))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Modern"))
		font.setPointSize(10)
		self.pageLinkSep_Shot_4.setFont(font)
		self.pageLinkSep_Shot_4.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLinkSep_Shot_4.setStyleSheet(_fromUtf8("color: grey;\n"
"background-color: transparent"))
		self.pageLinkSep_Shot_4.setFlat(True)
		self.pageLinkSep_Shot_4.setObjectName(_fromUtf8("pageLinkSep_Shot_4"))
		self.horizontalLayout_14.addWidget(self.pageLinkSep_Shot_4)

		self.pageLink_Software = QtGui.QPushButton(self.subTopBar_QProject_widgetContents_3)
		self.pageLink_Software.setEnabled(False)
		self.pageLink_Software.setMinimumSize(QtCore.QSize(54, 0))
		self.pageLink_Software.setMaximumSize(QtCore.QSize(42, 24))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_Software.setFont(font)
		self.pageLink_Software.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_Software.setCheckable(True)
		self.pageLink_Software.setChecked(False)
		self.pageLink_Software.setFlat(True)
		self.pageLink_Software.setObjectName(_fromUtf8("pageLink_Software"))
		self.horizontalLayout_14.addWidget(self.pageLink_Software)

		self.pageLinkSep_Element_4 = QtGui.QPushButton(self.subTopBar_QProject_widgetContents_3)
		self.pageLinkSep_Element_4.setMaximumSize(QtCore.QSize(10, 16777215))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Modern"))
		font.setPointSize(10)
		self.pageLinkSep_Element_4.setFont(font)
		self.pageLinkSep_Element_4.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLinkSep_Element_4.setStyleSheet(_fromUtf8("color: grey;\n"
"background-color: transparent"))
		self.pageLinkSep_Element_4.setFlat(True)
		self.pageLinkSep_Element_4.setObjectName(_fromUtf8("pageLinkSep_Element_4"))
		self.horizontalLayout_14.addWidget(self.pageLinkSep_Element_4)

		self.pageLink_qprojectPages = QtGui.QPushButton(self.subTopBar_QProject_widgetContents_3)
		self.pageLink_qprojectPages.setEnabled(True)
		self.pageLink_qprojectPages.setMinimumSize(QtCore.QSize(57, 0))
		self.pageLink_qprojectPages.setMaximumSize(QtCore.QSize(57, 24))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_qprojectPages.setFont(font)
		self.pageLink_qprojectPages.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_qprojectPages.setCheckable(True)
		self.pageLink_qprojectPages.setChecked(False)
		self.pageLink_qprojectPages.setFlat(True)
		self.pageLink_qprojectPages.setObjectName(_fromUtf8("pageLink_qprojectPages"))
		self.horizontalLayout_14.addWidget(self.pageLink_qprojectPages)

		spacerItem12 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_14.addItem(spacerItem12)
		self.subTopBar_QProject_scrollArea.setWidget(self.subTopBar_QProject_widgetContents_3)
		self.horizontalLayout_12.addWidget(self.subTopBar_QProject_scrollArea)

		self.projectButton_2 = QtGui.QPushButton(self.subTopBar_qproject)
		self.projectButton_2.setMaximumSize(QtCore.QSize(40, 16777215))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(True)
		font.setWeight(75)
		self.projectButton_2.setFont(font)
		self.projectButton_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.projectButton_2.setFlat(True)
		self.projectButton_2.setObjectName(_fromUtf8("projectButton_2"))
		self.horizontalLayout_12.addWidget(self.projectButton_2)
		self.verticalLayout_3.addWidget(self.subTopBar_qproject)
		self.verticalLayout.addWidget(self.widget)

		self.restartWarningWidget = QtGui.QWidget(self.centralwidget)
		self.restartWarningWidget.setMaximumSize(QtCore.QSize(16777215, 35))
		self.restartWarningWidget.setStyleSheet(_fromUtf8("background-color: rgb(255, 255, 127);"))
		self.restartWarningWidget.setObjectName(_fromUtf8("restartWarningWidget"))

		self.horizontalLayout_11 = QtGui.QHBoxLayout(self.restartWarningWidget)
		self.horizontalLayout_11.setObjectName(_fromUtf8("horizontalLayout_11"))

		spacerItem13 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_11.addItem(spacerItem13)

		self.restartLabel_2 = QtGui.QLabel(self.restartWarningWidget)
		self.restartLabel_2.setStyleSheet(_fromUtf8("color:red"))
		self.restartLabel_2.setObjectName(_fromUtf8("restartLabel_2"))
		self.horizontalLayout_11.addWidget(self.restartLabel_2)

		self.restartButton_2 = QtGui.QPushButton(self.restartWarningWidget)
		self.restartButton_2.setMaximumSize(QtCore.QSize(66, 25))
		self.restartButton_2.setStyleSheet(_fromUtf8("color:black"))

		icon8 = QtGui.QIcon()
		icon8.addPixmap(QtGui.QPixmap(_fromUtf8("../../icons/icons/actions/undo_grey_16.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.restartButton_2.setIcon(icon8)
		self.restartButton_2.setFlat(True)
		self.restartButton_2.setObjectName(_fromUtf8("restartButton_2"))
		self.horizontalLayout_11.addWidget(self.restartButton_2)

		self.restartDismissButton_2 = QtGui.QPushButton(self.restartWarningWidget)
		self.restartDismissButton_2.setMaximumSize(QtCore.QSize(19, 25))
		self.restartDismissButton_2.setStyleSheet(_fromUtf8("color:black"))
		self.restartDismissButton_2.setFlat(True)
		self.restartDismissButton_2.setObjectName(_fromUtf8("restartDismissButton_2"))
		self.horizontalLayout_11.addWidget(self.restartDismissButton_2)
		self.verticalLayout.addWidget(self.restartWarningWidget)

		self.releaseNotesWidget = QtGui.QWidget(self.centralwidget)
		self.releaseNotesWidget.setMaximumSize(QtCore.QSize(16777215, 35))
		self.releaseNotesWidget.setStyleSheet(_fromUtf8("background-color: rgb(255, 255, 127);"))
		self.releaseNotesWidget.setObjectName(_fromUtf8("releaseNotesWidget"))

		self.horizontalLayout_13 = QtGui.QHBoxLayout(self.releaseNotesWidget)
		self.horizontalLayout_13.setObjectName(_fromUtf8("horizontalLayout_13"))

		self.url_frame = QtGui.QFrame(self.releaseNotesWidget)
		self.url_frame.setFrameShape(QtGui.QFrame.NoFrame)
		self.url_frame.setFrameShadow(QtGui.QFrame.Raised)
		self.url_frame.setObjectName(_fromUtf8("url_frame"))

		self.horizontalLayout_8 = QtGui.QHBoxLayout(self.url_frame)
		self.horizontalLayout_8.setContentsMargins(-1, 1, 9, 0)
		self.horizontalLayout_8.setObjectName(_fromUtf8("horizontalLayout_8"))
		self.horizontalLayout_13.addWidget(self.url_frame)

		spacerItem14 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_13.addItem(spacerItem14)

		self.releaseNotesIcon = QtGui.QLabel(self.releaseNotesWidget)
		self.releaseNotesIcon.setText(_fromUtf8(""))
		self.releaseNotesIcon.setPixmap(QtGui.QPixmap(_fromUtf8(":/misc/very_happy")))
		self.releaseNotesIcon.setObjectName(_fromUtf8("releaseNotesIcon"))
		self.horizontalLayout_13.addWidget(self.releaseNotesIcon)

		self.releaseNotesLabel = QtGui.QLabel(self.releaseNotesWidget)

		font = QtGui.QFont()
		font.setPointSize(10)
		self.releaseNotesLabel.setFont(font)
		self.releaseNotesLabel.setStyleSheet(_fromUtf8("color:red"))
		self.releaseNotesLabel.setObjectName(_fromUtf8("releaseNotesLabel"))
		self.horizontalLayout_13.addWidget(self.releaseNotesLabel)

		self.releaseNotesButton = QtGui.QPushButton(self.releaseNotesWidget)
		self.releaseNotesButton.setMaximumSize(QtCore.QSize(999999, 25))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(True)
		font.setWeight(75)
		self.releaseNotesButton.setFont(font)
		self.releaseNotesButton.setStyleSheet(_fromUtf8("color:black"))
		self.releaseNotesButton.setFlat(True)
		self.releaseNotesButton.setObjectName(_fromUtf8("releaseNotesButton"))
		self.horizontalLayout_13.addWidget(self.releaseNotesButton)
		self.verticalLayout.addWidget(self.releaseNotesWidget)

		spacerItem15 = QtGui.QSpacerItem(30, 10, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.verticalLayout.addItem(spacerItem15)
		MainWindow.setCentralWidget(self.centralwidget)

		self.statusBar = QtGui.QStatusBar(MainWindow)
		self.statusBar.setObjectName(_fromUtf8("statusBar"))
		MainWindow.setStatusBar(self.statusBar)

		self.menuBar = QtGui.QMenuBar(MainWindow)
		self.menuBar.setGeometry(QtCore.QRect(0, 0, 1363, 21))
		self.menuBar.setObjectName(_fromUtf8("menuBar"))

		self.menuCreate = QtGui.QMenu(self.menuBar)
		self.menuCreate.setObjectName(_fromUtf8("menuCreate"))
		MainWindow.setMenuBar(self.menuBar)

		self.actionCreateAsset = QtGui.QAction(MainWindow)

		icon9 = QtGui.QIcon()
		icon9.addPixmap(QtGui.QPixmap(_fromUtf8(PACKAGE_ROOT+"/iconsshotgun/entities/icon_Asset.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.actionCreateAsset.setIcon(icon9)
		self.actionCreateAsset.setObjectName(_fromUtf8("actionCreateAsset"))

		self.actionCreateSequence = QtGui.QAction(MainWindow)
		self.actionCreateSequence.setObjectName(_fromUtf8("actionCreateSequence"))

		self.actionCreateShot = QtGui.QAction(MainWindow)

		icon10 = QtGui.QIcon()
		icon10.addPixmap(QtGui.QPixmap(_fromUtf8(PACKAGE_ROOT+"/iconsshotgun/entities/icon_Shot.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.actionCreateShot.setIcon(icon10)
		self.actionCreateShot.setObjectName(_fromUtf8("actionCreateShot"))

		self.actionCreateUser = QtGui.QAction(MainWindow)

		icon11 = QtGui.QIcon()
		icon11.addPixmap(QtGui.QPixmap(_fromUtf8(":/entities/User")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.actionCreateUser.setIcon(icon11)
		self.actionCreateUser.setObjectName(_fromUtf8("actionCreateUser"))

		self.actionCreateProject = QtGui.QAction(MainWindow)
		self.actionCreateProject.setEnabled(True)

		icon12 = QtGui.QIcon()
		icon12.addPixmap(QtGui.QPixmap(_fromUtf8(PACKAGE_ROOT+"/iconsshotgun/entities/icon_Project.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.actionCreateProject.setIcon(icon12)
		self.actionCreateProject.setObjectName(_fromUtf8("actionCreateProject"))
		self.menuCreate.addAction(self.actionCreateProject)
		self.menuCreate.addAction(self.actionCreateUser)
		self.menuCreate.addAction(self.actionCreateAsset)
		self.menuCreate.addAction(self.actionCreateShot)
		self.menuBar.addAction(self.menuCreate.menuAction())

		self.retranslateUi(MainWindow)
		QtCore.QMetaObject.connectSlotsByName(MainWindow)

	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(_translate("MainWindow", "Qshot", None))
		self.pageLink_MySpace.setWhatsThis(_translate("MainWindow", "top", None))
		self.pageLink_MySpace.setText(_translate("MainWindow", "MySpace", None))
		self.pageLink_Project.setWhatsThis(_translate("MainWindow", "top", None))
		self.pageLink_Project.setText(_translate("MainWindow", "Projects", None))
		self.pageLink_User.setWhatsThis(_translate("MainWindow", "top", None))
		self.pageLink_User.setText(_translate("MainWindow", "People", None))
		self.pageLink_Hours.setWhatsThis(_translate("MainWindow", "top", None))
		self.pageLink_Hours.setText(_translate("MainWindow", "Hours", None))
		self.pageLink_MyTasks.setWhatsThis(_translate("MainWindow", "top", None))
		self.pageLink_MyTasks.setText(_translate("MainWindow", "Tasks", None))
		self.pageLink_Note.setWhatsThis(_translate("MainWindow", "top", None))
		self.pageLink_Note.setText(_translate("MainWindow", "Notes", None))
		self.noteCountLabel.setText(_translate("MainWindow", "1", None))
		self.pageLink_Pages.setWhatsThis(_translate("MainWindow", "top", None))
		self.pageLink_Pages.setText(_translate("MainWindow", "Pages", None))
		self.clickalotLabel.setText(_translate("MainWindow", "Running Page Test", None))
		self.testStopButton.setText(_translate("MainWindow", "  Please Make it Stop  ", None))
		self.login_button.setText(_translate("MainWindow", "Not Logged In", None))
		self.toolButton.setText(_translate("MainWindow", "Tools", None))
		self.pageLink_Overview.setText(_translate("MainWindow", "Overview", None))
		self.pageLinkSep_Overview.setText(_translate("MainWindow", "|", None))
		self.pageLink_Asset.setText(_translate("MainWindow", "Assets", None))
		self.pageLinkSep_Asset.setText(_translate("MainWindow", "|", None))
		self.pageLink_Element.setText(_translate("MainWindow", "Elements", None))
		self.pageLinkSep_Element.setText(_translate("MainWindow", "|", None))
		self.pageLink_Slate.setText(_translate("MainWindow", "Slates", None))
		self.pageLinkSep_Slate.setText(_translate("MainWindow", "|", None))
		self.pageLink_Sequence.setText(_translate("MainWindow", "Sequences", None))
		self.pageLinkSep_Sequence.setText(_translate("MainWindow", "|", None))
		self.pageLink_Scene.setText(_translate("MainWindow", "Scenes", None))
		self.pageLinkSep_Scene.setText(_translate("MainWindow", "|", None))
		self.pageLink_Shot.setText(_translate("MainWindow", "Shots", None))
		self.pageLinkSep_Shot.setText(_translate("MainWindow", "|", None))
		self.pageLink_Task.setText(_translate("MainWindow", "Tasks", None))
		self.pageLinkSep_Task.setText(_translate("MainWindow", "|", None))
		self.pageLink_Take.setText(_translate("MainWindow", "Takes", None))
		self.pageLinkSep_Take.setText(_translate("MainWindow", "|", None))
		self.pageLink_Version.setText(_translate("MainWindow", "Versions", None))
		self.pageLinkSep_Version.setText(_translate("MainWindow", "|", None))
		self.pageLink_Render.setText(_translate("MainWindow", "Render", None))
		self.pageLinkSep_Render.setText(_translate("MainWindow", "|", None))
		self.pageLink_Assetfile.setText(_translate("MainWindow", "Gallery", None))
		self.pageLinkSep_Movie.setText(_translate("MainWindow", "|", None))
		self.pageLink_Playlist.setText(_translate("MainWindow", "Review", None))
		self.pageLinkSep_Playlist.setText(_translate("MainWindow", "|", None))
		self.pageLink_Cutlist.setText(_translate("MainWindow", "Editorial", None))
		self.pageLinkSep_Cutlist.setText(_translate("MainWindow", "|", None))
		self.pageLink_Movie.setText(_translate("MainWindow", "Movies", None))
		self.projectButton.setText(_translate("MainWindow", "Knutsen og Ludvigsen", None))
		self.pageLink_ProjectsMain.setText(_translate("MainWindow", "Projects", None))
		self.pageLinkSep_Overview_4.setText(_translate("MainWindow", "|", None))
		self.pageLink_Role.setText(_translate("MainWindow", "Roles", None))
		self.pageLinkSep_Asset_2.setText(_translate("MainWindow", "|", None))
		self.pageLink_Position.setText(_translate("MainWindow", "Positions", None))
		self.pageLinkSep_Element_3.setText(_translate("MainWindow", "|", None))
		self.pageLink_TaskGroup.setText(_translate("MainWindow", "TaskGroups", None))
		self.pageLinkSep_Sequence_4.setText(_translate("MainWindow", "|", None))
		self.pageLink_Computer.setText(_translate("MainWindow", "Machines", None))
		self.pageLinkSep_Shot_4.setText(_translate("MainWindow", "|", None))
		self.pageLink_Software.setText(_translate("MainWindow", "Software", None))
		self.pageLinkSep_Element_4.setText(_translate("MainWindow", "|", None))
		self.pageLink_qprojectPages.setText(_translate("MainWindow", "More...", None))
		self.projectButton_2.setText(_translate("MainWindow", "     x", None))
		self.restartLabel_2.setText(_translate("MainWindow", "Qshot has been updated   ", None))
		self.restartButton_2.setText(_translate("MainWindow", "Restart", None))
		self.restartDismissButton_2.setText(_translate("MainWindow", "x", None))
		self.releaseNotesLabel.setText(_translate("MainWindow", "Qshot as been updated!", None))
		self.releaseNotesButton.setText(_translate("MainWindow", "Show What\'s New", None))
		self.menuCreate.setTitle(_translate("MainWindow", "Create", None))
		self.actionCreateAsset.setText(_translate("MainWindow", "Asset", None))
		self.actionCreateSequence.setText(_translate("MainWindow", "Sequence", None))
		self.actionCreateShot.setText(_translate("MainWindow", "Shot", None))
		self.actionCreateUser.setText(_translate("MainWindow", "User", None))
		self.actionCreateProject.setText(_translate("MainWindow", "Project", None))

import qshot.gui.ui.icons.qrc

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	MainWindow = QtGui.QMainWindow()

	ui = Ui_MainWindow()
	ui.setupUi(MainWindow)
	MainWindow.show()
	sys.exit(app.exec_())

