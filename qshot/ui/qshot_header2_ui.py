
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

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../aiOnline/image/multimedia-icon.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		MainWindow.setWindowIcon(icon)
		MainWindow.setDocumentMode(False)

		self.centralwidget = QtGui.QWidget(MainWindow)
		self.centralwidget.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.centralwidget.setObjectName(_fromUtf8("centralwidget"))

		self.verticalLayout = QtGui.QVBoxLayout(self.centralwidget)
		self.verticalLayout.setSpacing(0)
		self.verticalLayout.setMargin(0)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.widget = QtGui.QWidget(self.centralwidget)
		self.widget.setMinimumSize(QtCore.QSize(0, 0))
		self.widget.setMaximumSize(QtCore.QSize(16777215, 100))
		self.widget.setObjectName(_fromUtf8("widget"))

		self.verticalLayout_3 = QtGui.QVBoxLayout(self.widget)
		self.verticalLayout_3.setSpacing(0)
		self.verticalLayout_3.setMargin(0)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.top_navBar_scrollArea = QtGui.QScrollArea(self.widget)
		self.top_navBar_scrollArea.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.top_navBar_scrollArea.setStyleSheet(_fromUtf8("background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,\n"
"                                                               stop:0 rgba(220, 220, 220, 255),\n"
"                                                               stop:1 rgba(180, 180, 180, 255));\n"
" border-bottom-color: rgb(0, 0, 0);"))
		self.top_navBar_scrollArea.setFrameShape(QtGui.QFrame.NoFrame)
		self.top_navBar_scrollArea.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.top_navBar_scrollArea.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.top_navBar_scrollArea.setWidgetResizable(True)
		self.top_navBar_scrollArea.setObjectName(_fromUtf8("top_navBar_scrollArea"))

		self.top_navBar_scrollAreaWidgetContents = QtGui.QWidget()
		self.top_navBar_scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 882, 71))
		self.top_navBar_scrollAreaWidgetContents.setObjectName(_fromUtf8("top_navBar_scrollAreaWidgetContents"))

		self.horizontalLayout_6 = QtGui.QHBoxLayout(self.top_navBar_scrollAreaWidgetContents)
		self.horizontalLayout_6.setSpacing(0)
		self.horizontalLayout_6.setContentsMargins(10, 0, 0, 0)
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
		self.horizontalLayout.setSpacing(0)
		self.horizontalLayout.setContentsMargins(5, 0, 0, 0)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		spacerItem2 = QtGui.QSpacerItem(1, 18, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.horizontalLayout.addItem(spacerItem2)
		self.verticalLayout_2.addWidget(self.menuWidget)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setSpacing(8)
		self.horizontalLayout_2.setContentsMargins(10, 0, -1, 8)
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.pageLink_Project = QtGui.QPushButton(self.top_navBar_scrollAreaWidgetContents)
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
		self.pageLink_Project.setStyleSheet(_fromUtf8("QPushButton{\n"
"	color:rgb(74,74,74);\n"
"	background-color: transparent;\n"
"}\n"
"QPushButton:hover{\n"
"	color:orange;\n"
"}\n"
"QPushButton:checked{\n"
"    color:rgb(1,1,1);\n"
"}\n"
"QPushButton:focus:pressed {\n"
"	 color:orange;\n"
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
		self.pageLink_User.setStyleSheet(_fromUtf8("QPushButton{\n"
"	color:rgb(74,74,74);\n"
"	background-color: transparent;\n"
"}\n"
"QPushButton:hover{\n"
"	color:orange;\n"
"}\n"
"QPushButton:checked{\n"
"    color:rgb(1,1,1);\n"
"}\n"
"QPushButton:focus:pressed {\n"
"	 color:orange;\n"
"}\n"
""))
		self.pageLink_User.setCheckable(True)
		self.pageLink_User.setChecked(False)
		self.pageLink_User.setFlat(True)
		self.pageLink_User.setObjectName(_fromUtf8("pageLink_User"))
		self.buttonGroup.addButton(self.pageLink_User)
		self.horizontalLayout_2.addWidget(self.pageLink_User)

		self.pageLink_MyTasks = QtGui.QPushButton(self.top_navBar_scrollAreaWidgetContents)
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
		self.pageLink_MyTasks.setStyleSheet(_fromUtf8("QPushButton{\n"
"	color:rgb(74,74,74);\n"
"	background-color: transparent;\n"
"}\n"
"QPushButton:hover{\n"
"	color:orange;\n"
"}\n"
"QPushButton:checked{\n"
"    color:rgb(1,1,1);\n"
"}\n"
"QPushButton:focus:pressed {\n"
"	 color:orange;\n"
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
		self.pageLink_Note.setStyleSheet(_fromUtf8("QPushButton{\n"
"	color:rgb(74,74,74);\n"
"	background-color: transparent;\n"
"}\n"
"QPushButton:hover{\n"
"	color:orange;\n"
"}\n"
"QPushButton:checked{\n"
"    color:rgb(1,1,1);\n"
"}\n"
"QPushButton:focus:pressed {\n"
"	 color:orange;\n"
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

		self.pageLink_Qube = QtGui.QPushButton(self.top_navBar_scrollAreaWidgetContents)
		self.pageLink_Qube.setMaximumSize(QtCore.QSize(57, 24))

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
		self.pageLink_Qube.setPalette(palette)

		font = QtGui.QFont()
		font.setPointSize(12)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_Qube.setFont(font)
		self.pageLink_Qube.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_Qube.setStyleSheet(_fromUtf8("QPushButton{\n"
"	color:rgb(74,74,74);\n"
"	background-color: transparent;\n"
"}\n"
"QPushButton:hover{\n"
"	color:orange;\n"
"}\n"
"QPushButton:checked{\n"
"    color:rgb(1,1,1);\n"
"}\n"
"QPushButton:focus:pressed {\n"
"	 color:orange;\n"
"}\n"
""))
		self.pageLink_Qube.setCheckable(True)
		self.pageLink_Qube.setChecked(False)
		self.pageLink_Qube.setFlat(True)
		self.pageLink_Qube.setObjectName(_fromUtf8("pageLink_Qube"))
		self.horizontalLayout_2.addWidget(self.pageLink_Qube)

		self.pageLink_Pages = QtGui.QPushButton(self.top_navBar_scrollAreaWidgetContents)
		self.pageLink_Pages.setMinimumSize(QtCore.QSize(63, 0))
		self.pageLink_Pages.setMaximumSize(QtCore.QSize(60, 24))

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
		self.pageLink_Pages.setStyleSheet(_fromUtf8("QPushButton{\n"
"	color:rgb(74,74,74);\n"
"	background-color: transparent;\n"
"}\n"
"QPushButton:hover{\n"
"	color:orange;\n"
"}\n"
"QPushButton:checked{\n"
"    color:rgb(1,1,1);\n"
"}\n"
"QPushButton:focus:pressed {\n"
"	 color:orange;\n"
"}\n"
""))
		self.pageLink_Pages.setCheckable(True)
		self.pageLink_Pages.setChecked(False)
		self.pageLink_Pages.setFlat(True)
		self.pageLink_Pages.setObjectName(_fromUtf8("pageLink_Pages"))
		self.buttonGroup.addButton(self.pageLink_Pages)
		self.horizontalLayout_2.addWidget(self.pageLink_Pages)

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

		self.window_minimizeButton = QtGui.QPushButton(self.top_navBar_scrollAreaWidgetContents)
		self.window_minimizeButton.setMinimumSize(QtCore.QSize(27, 20))
		self.window_minimizeButton.setMaximumSize(QtCore.QSize(27, 20))
		self.window_minimizeButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.window_minimizeButton.setText(_fromUtf8(""))

		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/gui/windows7_minimize.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.window_minimizeButton.setIcon(icon2)
		self.window_minimizeButton.setIconSize(QtCore.QSize(29, 20))
		self.window_minimizeButton.setFlat(True)
		self.window_minimizeButton.setObjectName(_fromUtf8("window_minimizeButton"))
		self.horizontalLayout_3.addWidget(self.window_minimizeButton)

		self.window_maximizeButton = QtGui.QPushButton(self.top_navBar_scrollAreaWidgetContents)
		self.window_maximizeButton.setMinimumSize(QtCore.QSize(27, 20))
		self.window_maximizeButton.setMaximumSize(QtCore.QSize(27, 20))
		self.window_maximizeButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.window_maximizeButton.setText(_fromUtf8(""))

		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/gui/windows7_maximize.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.window_maximizeButton.setIcon(icon3)
		self.window_maximizeButton.setIconSize(QtCore.QSize(27, 20))
		self.window_maximizeButton.setFlat(True)
		self.window_maximizeButton.setObjectName(_fromUtf8("window_maximizeButton"))
		self.horizontalLayout_3.addWidget(self.window_maximizeButton)

		self.window_closeButton = QtGui.QPushButton(self.top_navBar_scrollAreaWidgetContents)
		self.window_closeButton.setMinimumSize(QtCore.QSize(49, 20))
		self.window_closeButton.setMaximumSize(QtCore.QSize(49, 20))
		self.window_closeButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.window_closeButton.setText(_fromUtf8(""))

		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/gui/windows7_close.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.window_closeButton.setIcon(icon4)
		self.window_closeButton.setIconSize(QtCore.QSize(49, 20))
		self.window_closeButton.setFlat(True)
		self.window_closeButton.setObjectName(_fromUtf8("window_closeButton"))
		self.horizontalLayout_3.addWidget(self.window_closeButton)
		self.verticalLayout_5.addLayout(self.horizontalLayout_3)

		spacerItem6 = QtGui.QSpacerItem(22, 29, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_5.addItem(spacerItem6)

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setSpacing(0)
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		spacerItem7 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_5.addItem(spacerItem7)

		self.test_db_warning = QtGui.QPushButton(self.top_navBar_scrollAreaWidgetContents)

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.test_db_warning.setFont(font)
		self.test_db_warning.setFocusPolicy(QtCore.Qt.NoFocus)
		self.test_db_warning.setStyleSheet(_fromUtf8("color:red"))
		self.test_db_warning.setText(_fromUtf8(""))
		self.test_db_warning.setFlat(True)
		self.test_db_warning.setObjectName(_fromUtf8("test_db_warning"))
		self.horizontalLayout_5.addWidget(self.test_db_warning)

		self.linkButton_2 = QtGui.QPushButton(self.top_navBar_scrollAreaWidgetContents)
		self.linkButton_2.setMaximumSize(QtCore.QSize(67, 16777215))
		self.linkButton_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.linkButton_2.setStyleSheet(_fromUtf8("QPushButton{\n"
"               color:rgb(64,64,64);\n"
"               background-color: transparent;\n"
"}\n"
"QPushButton:hover{color:orange;}"))

		icon5 = QtGui.QIcon()
		icon5.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/link24.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.linkButton_2.setIcon(icon5)
		self.linkButton_2.setIconSize(QtCore.QSize(18, 18))
		self.linkButton_2.setFlat(True)
		self.linkButton_2.setObjectName(_fromUtf8("linkButton_2"))
		self.horizontalLayout_5.addWidget(self.linkButton_2)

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

		icon6 = QtGui.QIcon()
		icon6.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/qshot/entities/User.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.login_button.setIcon(icon6)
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

		icon7 = QtGui.QIcon()
		icon7.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/actions/config_dark.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.toolButton.setIcon(icon7)
		self.toolButton.setIconSize(QtCore.QSize(18, 18))
		self.toolButton.setFlat(True)
		self.toolButton.setObjectName(_fromUtf8("toolButton"))
		self.horizontalLayout_5.addWidget(self.toolButton)
		self.verticalLayout_5.addLayout(self.horizontalLayout_5)

		spacerItem8 = QtGui.QSpacerItem(20, 1, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.verticalLayout_5.addItem(spacerItem8)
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

		icon8 = QtGui.QIcon()
		icon8.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/arrow/chrome_left.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.previousButton.setIcon(icon8)
		self.previousButton.setFlat(True)
		self.previousButton.setObjectName(_fromUtf8("previousButton"))
		self.horizontalLayout_4.addWidget(self.previousButton)

		self.nextButton = QtGui.QPushButton(self.subTopBar)
		self.nextButton.setMinimumSize(QtCore.QSize(20, 0))
		self.nextButton.setMaximumSize(QtCore.QSize(20, 16777215))
		self.nextButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.nextButton.setText(_fromUtf8(""))

		icon9 = QtGui.QIcon()
		icon9.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/arrow/chrome_right.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.nextButton.setIcon(icon9)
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
		self.subTopBar_widgetContents.setGeometry(QtCore.QRect(0, 0, 995, 24))
		self.subTopBar_widgetContents.setObjectName(_fromUtf8("subTopBar_widgetContents"))

		self.horizontalLayout_9 = QtGui.QHBoxLayout(self.subTopBar_widgetContents)
		self.horizontalLayout_9.setSpacing(11)
		self.horizontalLayout_9.setContentsMargins(7, 0, 0, 0)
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

		self.pageLink_Playlist = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLink_Playlist.setMinimumSize(QtCore.QSize(60, 0))
		self.pageLink_Playlist.setMaximumSize(QtCore.QSize(60, 24))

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

		self.pageLink_Cut = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLink_Cut.setMinimumSize(QtCore.QSize(32, 0))
		self.pageLink_Cut.setMaximumSize(QtCore.QSize(32, 24))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(False)
		font.setWeight(50)
		font.setKerning(True)
		self.pageLink_Cut.setFont(font)
		self.pageLink_Cut.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLink_Cut.setCheckable(True)
		self.pageLink_Cut.setChecked(False)
		self.pageLink_Cut.setFlat(True)
		self.pageLink_Cut.setObjectName(_fromUtf8("pageLink_Cut"))
		self.buttonGroup.addButton(self.pageLink_Cut)
		self.horizontalLayout_9.addWidget(self.pageLink_Cut)

		self.pageLinkSep_Cut = QtGui.QPushButton(self.subTopBar_widgetContents)
		self.pageLinkSep_Cut.setMaximumSize(QtCore.QSize(10, 16777215))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Modern"))
		font.setPointSize(10)
		self.pageLinkSep_Cut.setFont(font)
		self.pageLinkSep_Cut.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pageLinkSep_Cut.setStyleSheet(_fromUtf8("color: grey;\n"
"background-color: transparent"))
		self.pageLinkSep_Cut.setFlat(True)
		self.pageLinkSep_Cut.setObjectName(_fromUtf8("pageLinkSep_Cut"))
		self.horizontalLayout_9.addWidget(self.pageLinkSep_Cut)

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

		spacerItem9 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_9.addItem(spacerItem9)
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

		icon10 = QtGui.QIcon()
		icon10.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/actions/nounproject_folder_open.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_open_projectdir.setIcon(icon10)
		self.button_open_projectdir.setFlat(True)
		self.button_open_projectdir.setObjectName(_fromUtf8("button_open_projectdir"))
		self.horizontalLayout_4.addWidget(self.button_open_projectdir)

		self.linkButton = QtGui.QPushButton(self.subTopBar)
		self.linkButton.setMaximumSize(QtCore.QSize(20, 16777215))
		self.linkButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.linkButton.setStyleSheet(_fromUtf8("QPushButton{\n"
"               color:rgb(64,64,64);\n"
"               background-color: transparent;\n"
"}\n"
"QPushButton:hover{color:orange;}"))
		self.linkButton.setText(_fromUtf8(""))

		icon11 = QtGui.QIcon()
		icon11.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/link.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.linkButton.setIcon(icon11)
		self.linkButton.setObjectName(_fromUtf8("linkButton"))
		self.horizontalLayout_4.addWidget(self.linkButton)
		self.verticalLayout_3.addWidget(self.subTopBar)
		self.verticalLayout.addWidget(self.widget)

		self.restartWarningWidget = QtGui.QWidget(self.centralwidget)
		self.restartWarningWidget.setMaximumSize(QtCore.QSize(16777215, 35))
		self.restartWarningWidget.setStyleSheet(_fromUtf8("background-color: rgb(255, 255, 127);"))
		self.restartWarningWidget.setObjectName(_fromUtf8("restartWarningWidget"))

		self.horizontalLayout_11 = QtGui.QHBoxLayout(self.restartWarningWidget)
		self.horizontalLayout_11.setMargin(0)
		self.horizontalLayout_11.setObjectName(_fromUtf8("horizontalLayout_11"))

		spacerItem10 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_11.addItem(spacerItem10)

		self.restartLabel_2 = QtGui.QLabel(self.restartWarningWidget)
		self.restartLabel_2.setStyleSheet(_fromUtf8("color:red"))
		self.restartLabel_2.setObjectName(_fromUtf8("restartLabel_2"))
		self.horizontalLayout_11.addWidget(self.restartLabel_2)

		self.restartButton_2 = QtGui.QPushButton(self.restartWarningWidget)
		self.restartButton_2.setMaximumSize(QtCore.QSize(66, 25))
		self.restartButton_2.setStyleSheet(_fromUtf8("color:black"))

		icon12 = QtGui.QIcon()
		icon12.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/actions/undo_grey_16.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.restartButton_2.setIcon(icon12)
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

		self.url_frame = QtGui.QFrame(self.centralwidget)
		self.url_frame.setFrameShape(QtGui.QFrame.NoFrame)
		self.url_frame.setFrameShadow(QtGui.QFrame.Raised)
		self.url_frame.setObjectName(_fromUtf8("url_frame"))

		self.horizontalLayout_8 = QtGui.QHBoxLayout(self.url_frame)
		self.horizontalLayout_8.setContentsMargins(-1, 1, 9, 0)
		self.horizontalLayout_8.setObjectName(_fromUtf8("horizontalLayout_8"))
		self.verticalLayout.addWidget(self.url_frame)

		self.horizontalLayout_10 = QtGui.QHBoxLayout()
		self.horizontalLayout_10.setSpacing(6)
		self.horizontalLayout_10.setContentsMargins(6, 2, 6, -1)
		self.horizontalLayout_10.setObjectName(_fromUtf8("horizontalLayout_10"))

		self.url = QtGui.QLineEdit(self.centralwidget)
		self.url.setMinimumSize(QtCore.QSize(0, 18))
		self.url.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.url.setStyleSheet(_fromUtf8("color: rgb(139, 139, 139); background-color:rgb(55,55,55)"))
		self.url.setFrame(False)
		self.url.setObjectName(_fromUtf8("url"))
		self.horizontalLayout_10.addWidget(self.url)

		self.pushButton_3 = QtGui.QPushButton(self.centralwidget)
		self.pushButton_3.setMinimumSize(QtCore.QSize(65, 0))
		self.pushButton_3.setMaximumSize(QtCore.QSize(65, 18))
		self.pushButton_3.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 2px;\n"
"    background: rgb(80,80,80);\n"
"    color: rgb(222,222,222); \n"
"    border:  1px  solid rgb(55,55,55);\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: rgb(110,110,110);\n"
"    color: rgb(239,239,239); \n"
"    border:  1px  solid rgb(80,80,80);\n"
"   /*border: 1px solid rgb(110,192,255); blue*/\n"
" }\n"
"/*\n"
"color: rgb(139, 139, 139); background-color:rgb(55,55,55)\n"
"*/"))
		self.pushButton_3.setObjectName(_fromUtf8("pushButton_3"))
		self.horizontalLayout_10.addWidget(self.pushButton_3)

		self.pushButton_4 = QtGui.QPushButton(self.centralwidget)
		self.pushButton_4.setMinimumSize(QtCore.QSize(65, 0))
		self.pushButton_4.setMaximumSize(QtCore.QSize(65, 18))
		self.pushButton_4.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 2px;\n"
"    background: rgb(80,80,80);\n"
"    color: rgb(222,222,222); \n"
"    border:  1px  solid rgb(55,55,55);\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: rgb(110,110,110);\n"
"    color: rgb(239,239,239); \n"
"    border:  1px  solid rgb(80,80,80);\n"
"   /*border: 1px solid rgb(110,192,255); blue*/\n"
" }\n"
"/*\n"
"color: rgb(139, 139, 139); background-color:rgb(55,55,55)\n"
"*/"))
		self.pushButton_4.setObjectName(_fromUtf8("pushButton_4"))
		self.horizontalLayout_10.addWidget(self.pushButton_4)

		self.pushButton_5 = QtGui.QPushButton(self.centralwidget)
		self.pushButton_5.setMinimumSize(QtCore.QSize(70, 0))
		self.pushButton_5.setMaximumSize(QtCore.QSize(70, 18))
		self.pushButton_5.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 2px;\n"
"    background: rgb(80,80,80);\n"
"    color: rgb(222,222,222); \n"
"    border:  1px  solid rgb(55,55,55);\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: rgb(110,110,110);\n"
"    color: rgb(239,239,239); \n"
"    border:  1px  solid rgb(80,80,80);\n"
"   /*border: 1px solid rgb(110,192,255); blue*/\n"
" }\n"
"/*\n"
"color: rgb(139, 139, 139); background-color:rgb(55,55,55)\n"
"*/"))
		self.pushButton_5.setObjectName(_fromUtf8("pushButton_5"))
		self.horizontalLayout_10.addWidget(self.pushButton_5)
		self.verticalLayout.addLayout(self.horizontalLayout_10)

		spacerItem11 = QtGui.QSpacerItem(30, 10, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.verticalLayout.addItem(spacerItem11)
		MainWindow.setCentralWidget(self.centralwidget)

		self.statusBar = QtGui.QStatusBar(MainWindow)
		self.statusBar.setObjectName(_fromUtf8("statusBar"))
		MainWindow.setStatusBar(self.statusBar)

		self.menuBar = QtGui.QMenuBar(MainWindow)
		self.menuBar.setGeometry(QtCore.QRect(0, 0, 882, 21))
		self.menuBar.setStyleSheet(_fromUtf8("background-color:rgb(245,245,245);color:rgb(40,40,40)"))
		self.menuBar.setObjectName(_fromUtf8("menuBar"))

		self.menuGo = QtGui.QMenu(self.menuBar)
		self.menuGo.setObjectName(_fromUtf8("menuGo"))

		self.menuCopy = QtGui.QMenu(self.menuBar)
		self.menuCopy.setObjectName(_fromUtf8("menuCopy"))

		self.menuEdit = QtGui.QMenu(self.menuBar)
		self.menuEdit.setObjectName(_fromUtf8("menuEdit"))

		self.menuFolders = QtGui.QMenu(self.menuBar)
		self.menuFolders.setObjectName(_fromUtf8("menuFolders"))

		self.menuCommands = QtGui.QMenu(self.menuBar)
		self.menuCommands.setObjectName(_fromUtf8("menuCommands"))

		self.menuExport = QtGui.QMenu(self.menuBar)
		self.menuExport.setObjectName(_fromUtf8("menuExport"))

		self.menuTools = QtGui.QMenu(self.menuBar)
		self.menuTools.setObjectName(_fromUtf8("menuTools"))

		self.menuDebug = QtGui.QMenu(self.menuBar)
		self.menuDebug.setObjectName(_fromUtf8("menuDebug"))

		self.menuAdvanced = QtGui.QMenu(self.menuBar)
		self.menuAdvanced.setObjectName(_fromUtf8("menuAdvanced"))

		self.menuHelp = QtGui.QMenu(self.menuBar)
		self.menuHelp.setObjectName(_fromUtf8("menuHelp"))
		MainWindow.setMenuBar(self.menuBar)

		self.actionPlay_All = QtGui.QAction(MainWindow)
		self.actionPlay_All.setObjectName(_fromUtf8("actionPlay_All"))

		self.actionPlay_Selected = QtGui.QAction(MainWindow)
		self.actionPlay_Selected.setObjectName(_fromUtf8("actionPlay_Selected"))

		self.actionPlay_Versions = QtGui.QAction(MainWindow)
		self.actionPlay_Versions.setObjectName(_fromUtf8("actionPlay_Versions"))

		self.actionPlay_Audio = QtGui.QAction(MainWindow)
		self.actionPlay_Audio.setCheckable(True)
		self.actionPlay_Audio.setObjectName(_fromUtf8("actionPlay_Audio"))

		self.actionPlay_Fullres = QtGui.QAction(MainWindow)
		self.actionPlay_Fullres.setCheckable(True)
		self.actionPlay_Fullres.setObjectName(_fromUtf8("actionPlay_Fullres"))

		self.actionPlay_Proxy = QtGui.QAction(MainWindow)
		self.actionPlay_Proxy.setCheckable(True)
		self.actionPlay_Proxy.setObjectName(_fromUtf8("actionPlay_Proxy"))

		self.actionXml = QtGui.QAction(MainWindow)
		self.actionXml.setObjectName(_fromUtf8("actionXml"))

		self.actionHtml = QtGui.QAction(MainWindow)
		self.actionHtml.setObjectName(_fromUtf8("actionHtml"))

		self.actionCreateProject = QtGui.QAction(MainWindow)
		self.actionCreateProject.setObjectName(_fromUtf8("actionCreateProject"))

		self.actionCreateUser = QtGui.QAction(MainWindow)
		self.actionCreateUser.setObjectName(_fromUtf8("actionCreateUser"))

		self.actionCreateSequence = QtGui.QAction(MainWindow)
		self.actionCreateSequence.setObjectName(_fromUtf8("actionCreateSequence"))

		self.actionCreateShot = QtGui.QAction(MainWindow)
		self.actionCreateShot.setObjectName(_fromUtf8("actionCreateShot"))

		self.actionCreateAsset = QtGui.QAction(MainWindow)
		self.actionCreateAsset.setObjectName(_fromUtf8("actionCreateAsset"))

		self.actionProjects = QtGui.QAction(MainWindow)
		self.actionProjects.setObjectName(_fromUtf8("actionProjects"))

		self.actionUsers = QtGui.QAction(MainWindow)
		self.actionUsers.setObjectName(_fromUtf8("actionUsers"))

		self.actionMachines = QtGui.QAction(MainWindow)
		self.actionMachines.setObjectName(_fromUtf8("actionMachines"))

		self.actionConform = QtGui.QAction(MainWindow)
		self.actionConform.setObjectName(_fromUtf8("actionConform"))

		self.actionRestore_Defaults = QtGui.QAction(MainWindow)

		icon13 = QtGui.QIcon()
		icon13.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/actions/undo_grey_14.gif")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.actionRestore_Defaults.setIcon(icon13)
		self.actionRestore_Defaults.setObjectName(_fromUtf8("actionRestore_Defaults"))

		self.actionExport_Csv = QtGui.QAction(MainWindow)
		self.actionExport_Csv.setObjectName(_fromUtf8("actionExport_Csv"))

		self.actionExport_Html = QtGui.QAction(MainWindow)
		self.actionExport_Html.setObjectName(_fromUtf8("actionExport_Html"))

		self.actionShow_Log_Window = QtGui.QAction(MainWindow)

		icon14 = QtGui.QIcon()
		icon14.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../external/logview/atagar.com__section_devLog.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.actionShow_Log_Window.setIcon(icon14)
		self.actionShow_Log_Window.setObjectName(_fromUtf8("actionShow_Log_Window"))

		self.actionShow_Database_Connections = QtGui.QAction(MainWindow)

		icon15 = QtGui.QIcon()
		icon15.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/database.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.actionShow_Database_Connections.setIcon(icon15)
		self.actionShow_Database_Connections.setObjectName(_fromUtf8("actionShow_Database_Connections"))

		self.actionSubmit_Slap = QtGui.QAction(MainWindow)
		self.actionSubmit_Slap.setObjectName(_fromUtf8("actionSubmit_Slap"))

		self.actionQRead = QtGui.QAction(MainWindow)
		self.actionQRead.setObjectName(_fromUtf8("actionQRead"))

		self.actionBuild_Project = QtGui.QAction(MainWindow)
		self.actionBuild_Project.setObjectName(_fromUtf8("actionBuild_Project"))

		self.actionNuke_Licenses = QtGui.QAction(MainWindow)
		self.actionNuke_Licenses.setObjectName(_fromUtf8("actionNuke_Licenses"))

		self.actionEnvironment_Setup = QtGui.QAction(MainWindow)
		self.actionEnvironment_Setup.setObjectName(_fromUtf8("actionEnvironment_Setup"))

		self.actionRv = QtGui.QAction(MainWindow)
		self.actionRv.setObjectName(_fromUtf8("actionRv"))

		self.actionRv_32 = QtGui.QAction(MainWindow)
		self.actionRv_32.setObjectName(_fromUtf8("actionRv_32"))

		self.actionShow_License_Usage = QtGui.QAction(MainWindow)
		self.actionShow_License_Usage.setObjectName(_fromUtf8("actionShow_License_Usage"))

		self.actionOpen_Rv_Folder = QtGui.QAction(MainWindow)
		self.actionOpen_Rv_Folder.setObjectName(_fromUtf8("actionOpen_Rv_Folder"))

		self.actionRv_3 = QtGui.QAction(MainWindow)
		self.actionRv_3.setObjectName(_fromUtf8("actionRv_3"))

		self.actionRv_33 = QtGui.QAction(MainWindow)
		self.actionRv_33.setObjectName(_fromUtf8("actionRv_33"))

		self.actionShow_License_Usage_2 = QtGui.QAction(MainWindow)
		self.actionShow_License_Usage_2.setObjectName(_fromUtf8("actionShow_License_Usage_2"))

		self.actionOpen_Rv_Folder_2 = QtGui.QAction(MainWindow)
		self.actionOpen_Rv_Folder_2.setObjectName(_fromUtf8("actionOpen_Rv_Folder_2"))

		self.actionQube_2 = QtGui.QAction(MainWindow)
		self.actionQube_2.setObjectName(_fromUtf8("actionQube_2"))

		self.actionQubeLocker = QtGui.QAction(MainWindow)
		self.actionQubeLocker.setObjectName(_fromUtf8("actionQubeLocker"))

		self.actionConfigure_Groups = QtGui.QAction(MainWindow)
		self.actionConfigure_Groups.setObjectName(_fromUtf8("actionConfigure_Groups"))

		self.actionHealthCheck = QtGui.QAction(MainWindow)
		self.actionHealthCheck.setObjectName(_fromUtf8("actionHealthCheck"))

		self.actionProject = QtGui.QAction(MainWindow)
		self.actionProject.setObjectName(_fromUtf8("actionProject"))

		self.actionAsset = QtGui.QAction(MainWindow)
		self.actionAsset.setObjectName(_fromUtf8("actionAsset"))

		self.actionSequence = QtGui.QAction(MainWindow)
		self.actionSequence.setObjectName(_fromUtf8("actionSequence"))

		self.actionShot = QtGui.QAction(MainWindow)
		self.actionShot.setObjectName(_fromUtf8("actionShot"))

		self.actionNote = QtGui.QAction(MainWindow)
		self.actionNote.setObjectName(_fromUtf8("actionNote"))

		self.actionTask = QtGui.QAction(MainWindow)
		self.actionTask.setObjectName(_fromUtf8("actionTask"))

		self.actionCopy_Link = QtGui.QAction(MainWindow)
		self.actionCopy_Link.setObjectName(_fromUtf8("actionCopy_Link"))

		self.actionCopy_Shot_Names = QtGui.QAction(MainWindow)
		self.actionCopy_Shot_Names.setObjectName(_fromUtf8("actionCopy_Shot_Names"))

		self.actionCopy_SHot_names_comma_separated = QtGui.QAction(MainWindow)
		self.actionCopy_SHot_names_comma_separated.setObjectName(_fromUtf8("actionCopy_SHot_names_comma_separated"))

		self.actionCopy_COlumn_Data = QtGui.QAction(MainWindow)
		self.actionCopy_COlumn_Data.setObjectName(_fromUtf8("actionCopy_COlumn_Data"))

		self.actionCopy_Latest_Version_Path = QtGui.QAction(MainWindow)
		self.actionCopy_Latest_Version_Path.setObjectName(_fromUtf8("actionCopy_Latest_Version_Path"))

		self.actionCopy_Python_ids = QtGui.QAction(MainWindow)
		self.actionCopy_Python_ids.setObjectName(_fromUtf8("actionCopy_Python_ids"))

		self.actionCopy_SQL_command = QtGui.QAction(MainWindow)
		self.actionCopy_SQL_command.setObjectName(_fromUtf8("actionCopy_SQL_command"))

		self.actionMove_Selected_to_Sequence = QtGui.QAction(MainWindow)
		self.actionMove_Selected_to_Sequence.setObjectName(_fromUtf8("actionMove_Selected_to_Sequence"))

		self.actionChange_Sequence_Prefix = QtGui.QAction(MainWindow)
		self.actionChange_Sequence_Prefix.setObjectName(_fromUtf8("actionChange_Sequence_Prefix"))

		self.actionApply_Audio = QtGui.QAction(MainWindow)
		self.actionApply_Audio.setObjectName(_fromUtf8("actionApply_Audio"))
		self.menuGo.addAction(self.actionProject)
		self.menuGo.addAction(self.actionAsset)
		self.menuGo.addAction(self.actionSequence)
		self.menuGo.addAction(self.actionShot)
		self.menuGo.addAction(self.actionNote)
		self.menuGo.addAction(self.actionTask)
		self.menuCopy.addAction(self.actionCopy_Link)
		self.menuCopy.addSeparator()
		self.menuCopy.addAction(self.actionCopy_Shot_Names)
		self.menuCopy.addAction(self.actionCopy_SHot_names_comma_separated)
		self.menuCopy.addAction(self.actionCopy_Latest_Version_Path)
		self.menuCopy.addSeparator()
		self.menuCopy.addAction(self.actionCopy_COlumn_Data)
		self.menuCopy.addSeparator()
		self.menuCopy.addAction(self.actionCopy_Python_ids)
		self.menuCopy.addAction(self.actionCopy_SQL_command)
		self.menuEdit.addAction(self.actionMove_Selected_to_Sequence)
		self.menuEdit.addAction(self.actionChange_Sequence_Prefix)
		self.menuEdit.addAction(self.actionApply_Audio)
		self.menuBar.addAction(self.menuGo.menuAction())
		self.menuBar.addAction(self.menuCopy.menuAction())
		self.menuBar.addAction(self.menuEdit.menuAction())
		self.menuBar.addAction(self.menuFolders.menuAction())
		self.menuBar.addAction(self.menuCommands.menuAction())
		self.menuBar.addAction(self.menuExport.menuAction())
		self.menuBar.addAction(self.menuTools.menuAction())
		self.menuBar.addAction(self.menuDebug.menuAction())
		self.menuBar.addAction(self.menuAdvanced.menuAction())
		self.menuBar.addAction(self.menuHelp.menuAction())

		self.retranslateUi(MainWindow)
		QtCore.QObject.connect(self.window_closeButton, QtCore.SIGNAL(_fromUtf8("clicked()")), MainWindow.close)
		QtCore.QMetaObject.connectSlotsByName(MainWindow)

	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(_translate("MainWindow", "Tree Model/View", None))
		self.top_navBar_scrollArea.setWhatsThis(_translate("MainWindow", "background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1, stop:0 rgba(55, 55, 55, 255), stop:1 rgba(32, 32, 32, 255));\n"
"/*\n"
"background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1, stop:0 rgba(88, 88,88, 255), stop:1 rgba(38, 38, 38, 255));\n"
"*/\n"
"border-bottom-color: rgb(0, 0, 0);", None))
		self.pageLink_Project.setWhatsThis(_translate("MainWindow", "top", None))
		self.pageLink_Project.setText(_translate("MainWindow", "Projects", None))
		self.pageLink_User.setWhatsThis(_translate("MainWindow", "top", None))
		self.pageLink_User.setText(_translate("MainWindow", "People", None))
		self.pageLink_MyTasks.setWhatsThis(_translate("MainWindow", "top", None))
		self.pageLink_MyTasks.setText(_translate("MainWindow", "Tasks", None))
		self.pageLink_Note.setWhatsThis(_translate("MainWindow", "top", None))
		self.pageLink_Note.setText(_translate("MainWindow", "Notes", None))
		self.noteCountLabel.setText(_translate("MainWindow", "1", None))
		self.pageLink_Qube.setWhatsThis(_translate("MainWindow", "top", None))
		self.pageLink_Qube.setText(_translate("MainWindow", "Qube", None))
		self.pageLink_Pages.setWhatsThis(_translate("MainWindow", "top", None))
		self.pageLink_Pages.setText(_translate("MainWindow", "Pages", None))
		self.linkButton_2.setText(_translate("MainWindow", "Links", None))
		self.login_button.setText(_translate("MainWindow", "Not Logged In", None))
		self.toolButton.setText(_translate("MainWindow", "Tools", None))
		self.pageLink_Overview.setText(_translate("MainWindow", "Overview", None))
		self.pageLinkSep_Overview.setText(_translate("MainWindow", "|", None))
		self.pageLink_Asset.setText(_translate("MainWindow", "Assets", None))
		self.pageLinkSep_Asset.setText(_translate("MainWindow", "|", None))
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
		self.pageLink_Playlist.setText(_translate("MainWindow", "PlayLists", None))
		self.pageLinkSep_Playlist.setText(_translate("MainWindow", "|", None))
		self.pageLink_Cut.setText(_translate("MainWindow", "Cuts", None))
		self.pageLinkSep_Cut.setText(_translate("MainWindow", "|", None))
		self.pageLink_Assetfile.setText(_translate("MainWindow", "Gallery", None))
		self.pageLinkSep_Movie.setText(_translate("MainWindow", "|", None))
		self.pageLink_Movie.setText(_translate("MainWindow", "Movies", None))
		self.projectButton.setText(_translate("MainWindow", "Knutsen og Ludvigsen", None))
		self.restartLabel_2.setText(_translate("MainWindow", "Qshot has been updated   ", None))
		self.restartButton_2.setText(_translate("MainWindow", "Restart", None))
		self.restartDismissButton_2.setText(_translate("MainWindow", "x", None))
		self.pushButton_3.setText(_translate("MainWindow", "Copy Link", None))
		self.pushButton_4.setText(_translate("MainWindow", "Paste Link", None))
		self.pushButton_5.setText(_translate("MainWindow", "Favorites", None))
		self.menuGo.setTitle(_translate("MainWindow", "Create", None))
		self.menuCopy.setTitle(_translate("MainWindow", "Copy", None))
		self.menuEdit.setTitle(_translate("MainWindow", "Edit", None))
		self.menuFolders.setTitle(_translate("MainWindow", "Folders", None))
		self.menuCommands.setTitle(_translate("MainWindow", "Commands", None))
		self.menuExport.setTitle(_translate("MainWindow", "Export", None))
		self.menuTools.setTitle(_translate("MainWindow", "Tools", None))
		self.menuDebug.setTitle(_translate("MainWindow", "Debug", None))
		self.menuAdvanced.setTitle(_translate("MainWindow", "Advanced", None))
		self.menuHelp.setTitle(_translate("MainWindow", "Help", None))
		self.actionPlay_All.setText(_translate("MainWindow", "Play All", None))
		self.actionPlay_Selected.setText(_translate("MainWindow", "Play Selected", None))
		self.actionPlay_Versions.setText(_translate("MainWindow", "Play Versions", None))
		self.actionPlay_Audio.setText(_translate("MainWindow", "Play Audio", None))
		self.actionPlay_Fullres.setText(_translate("MainWindow", "Play Fullres", None))
		self.actionPlay_Proxy.setText(_translate("MainWindow", "Play Proxy", None))
		self.actionXml.setText(_translate("MainWindow", "Csv", None))
		self.actionHtml.setText(_translate("MainWindow", "Html", None))
		self.actionCreateProject.setText(_translate("MainWindow", "Project", None))
		self.actionCreateUser.setText(_translate("MainWindow", "User", None))
		self.actionCreateSequence.setText(_translate("MainWindow", "Sequence", None))
		self.actionCreateShot.setText(_translate("MainWindow", "Shot", None))
		self.actionCreateAsset.setText(_translate("MainWindow", "Asset", None))
		self.actionProjects.setText(_translate("MainWindow", "Projects", None))
		self.actionUsers.setText(_translate("MainWindow", "Users", None))
		self.actionMachines.setText(_translate("MainWindow", "Machines", None))
		self.actionConform.setText(_translate("MainWindow", "Conform", None))
		self.actionRestore_Defaults.setText(_translate("MainWindow", "Restore Defaults", None))
		self.actionExport_Csv.setText(_translate("MainWindow", "Export Csv", None))
		self.actionExport_Html.setText(_translate("MainWindow", "Export Html", None))
		self.actionShow_Log_Window.setText(_translate("MainWindow", "Show Log Window", None))
		self.actionShow_Database_Connections.setText(_translate("MainWindow", "Show Database Connections", None))
		self.actionSubmit_Slap.setText(_translate("MainWindow", "Submit Slap", None))
		self.actionQRead.setText(_translate("MainWindow", "QRead", None))
		self.actionBuild_Project.setText(_translate("MainWindow", "Build Project", None))
		self.actionNuke_Licenses.setText(_translate("MainWindow", "Nuke Licenses", None))
		self.actionEnvironment_Setup.setText(_translate("MainWindow", "Environment Setup", None))
		self.actionRv.setText(_translate("MainWindow", "Rv", None))
		self.actionRv_32.setText(_translate("MainWindow", "Rv 32", None))
		self.actionShow_License_Usage.setText(_translate("MainWindow", "Show License Usage", None))
		self.actionOpen_Rv_Folder.setText(_translate("MainWindow", "Open Rv Folder", None))
		self.actionRv_3.setText(_translate("MainWindow", "Rv", None))
		self.actionRv_33.setText(_translate("MainWindow", "Rv 32", None))
		self.actionShow_License_Usage_2.setText(_translate("MainWindow", "Show License Usage", None))
		self.actionOpen_Rv_Folder_2.setText(_translate("MainWindow", "Open Rv Folder", None))
		self.actionQube_2.setText(_translate("MainWindow", "Qube", None))
		self.actionQubeLocker.setText(_translate("MainWindow", "QubeLocker", None))
		self.actionConfigure_Groups.setText(_translate("MainWindow", "Configure ", None))
		self.actionHealthCheck.setText(_translate("MainWindow", "HealthCheck", None))
		self.actionProject.setText(_translate("MainWindow", "Project", None))
		self.actionAsset.setText(_translate("MainWindow", "Asset", None))
		self.actionSequence.setText(_translate("MainWindow", "Sequence", None))
		self.actionShot.setText(_translate("MainWindow", "Shot", None))
		self.actionNote.setText(_translate("MainWindow", "Note", None))
		self.actionTask.setText(_translate("MainWindow", "Task", None))
		self.actionCopy_Link.setText(_translate("MainWindow", "Copy Link", None))
		self.actionCopy_Shot_Names.setText(_translate("MainWindow", "Copy Shot Names", None))
		self.actionCopy_SHot_names_comma_separated.setText(_translate("MainWindow", "Copy Shot names (comma separated)", None))
		self.actionCopy_COlumn_Data.setText(_translate("MainWindow", "Copy Column Data", None))
		self.actionCopy_Latest_Version_Path.setText(_translate("MainWindow", "Copy Latest Version Path", None))
		self.actionCopy_Python_ids.setText(_translate("MainWindow", "Copy Python ids", None))
		self.actionCopy_SQL_command.setText(_translate("MainWindow", "Copy SQL command", None))
		self.actionMove_Selected_to_Sequence.setText(_translate("MainWindow", "Move Selected to Sequence...", None))
		self.actionChange_Sequence_Prefix.setText(_translate("MainWindow", "Change Sequence Prefix", None))
		self.actionApply_Audio.setText(_translate("MainWindow", "Apply Audio", None))


if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	MainWindow = QtGui.QMainWindow()

	ui = Ui_MainWindow()
	ui.setupUi(MainWindow)
	MainWindow.show()
	sys.exit(app.exec_())

