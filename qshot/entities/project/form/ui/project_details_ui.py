from qshot.qsix import unicode
from qshot import PACKAGE_ROOT
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text

_translate = tr

utf8 = unicode

utf = unicode

_fromUtf8 = unicode

class Ui_FormDriteBolle(object):

	def __getitem__(self, key):
		return self.__dict__[key]

	def setupUi(self, FormDriteBolle):
		FormDriteBolle.setObjectName(_fromUtf8("FormDriteBolle"))
		FormDriteBolle.resize(1294, 1010)
		FormDriteBolle.setStyleSheet(_fromUtf8(""))

		self.horizontalLayout_4 = QtGui.QHBoxLayout(FormDriteBolle)
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.shotList_scrollArea = QtGui.QScrollArea(FormDriteBolle)
		self.shotList_scrollArea.setMaximumSize(QtCore.QSize(450, 16777215))
		self.shotList_scrollArea.setFocusPolicy(QtCore.Qt.NoFocus)
		self.shotList_scrollArea.setFrameShape(QtGui.QFrame.Panel)
		self.shotList_scrollArea.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.shotList_scrollArea.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.shotList_scrollArea.setWidgetResizable(True)
		self.shotList_scrollArea.setObjectName(_fromUtf8("shotList_scrollArea"))

		self.shotList_scrollArea_2 = QtGui.QWidget()
		self.shotList_scrollArea_2.setGeometry(QtCore.QRect(0, 0, 654, 990))
		self.shotList_scrollArea_2.setObjectName(_fromUtf8("shotList_scrollArea_2"))

		self.horizontalLayout_8 = QtGui.QHBoxLayout(self.shotList_scrollArea_2)
		self.horizontalLayout_8.setContentsMargins(0, 0, 7, 0)
		self.horizontalLayout_8.setSpacing(0)
		self.horizontalLayout_8.setObjectName(_fromUtf8("horizontalLayout_8"))

		self.mainFrame_shotList = QtGui.QWidget(self.shotList_scrollArea_2)
		self.mainFrame_shotList.setFocusPolicy(QtCore.Qt.NoFocus)
		self.mainFrame_shotList.setObjectName(_fromUtf8("mainFrame_shotList"))

		self.verticalLayout_5 = QtGui.QVBoxLayout(self.mainFrame_shotList)
		self.verticalLayout_5.setMargin(0)
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.shotList_header = QtGui.QWidget(self.mainFrame_shotList)
		self.shotList_header.setMinimumSize(QtCore.QSize(0, 36))
		self.shotList_header.setFocusPolicy(QtCore.Qt.NoFocus)
		self.shotList_header.setStyleSheet(_fromUtf8(""))
		self.shotList_header.setObjectName(_fromUtf8("shotList_header"))

		self.horizontalLayout = QtGui.QHBoxLayout(self.shotList_header)
		self.horizontalLayout.setMargin(0)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.horizontalLayout_23 = QtGui.QHBoxLayout()
		self.horizontalLayout_23.setSpacing(4)
		self.horizontalLayout_23.setObjectName(_fromUtf8("horizontalLayout_23"))
		self.horizontalLayout.addLayout(self.horizontalLayout_23)

		spacerItem = QtGui.QSpacerItem(469, 19, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)

		self.fontSizeButton = QtGui.QPushButton(self.shotList_header)
		self.fontSizeButton.setMinimumSize(QtCore.QSize(16, 0))
		self.fontSizeButton.setMaximumSize(QtCore.QSize(20, 20))
		self.fontSizeButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.fontSizeButton.setStyleSheet(_fromUtf8("QPushButton::menu-indicator {\n"
"    right:97px;\n"
"}"))
		self.fontSizeButton.setText(_fromUtf8(""))

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8(":/icons/view/fontsize.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.fontSizeButton.setIcon(icon)
		self.fontSizeButton.setCheckable(False)
		self.fontSizeButton.setFlat(True)
		self.fontSizeButton.setObjectName(_fromUtf8("fontSizeButton"))
		self.horizontalLayout.addWidget(self.fontSizeButton)

		self.helpButton = QtGui.QPushButton(self.shotList_header)
		self.helpButton.setMinimumSize(QtCore.QSize(16, 0))
		self.helpButton.setMaximumSize(QtCore.QSize(28, 20))
		self.helpButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.helpButton.setText(_fromUtf8(""))

		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8(":/icons/help.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8(PACKAGE_ROOT+"/iconsicons/kukmerke.png")), QtGui.QIcon.Normal, QtGui.QIcon.On)
		self.helpButton.setIcon(icon1)
		self.helpButton.setCheckable(True)
		self.helpButton.setFlat(True)
		self.helpButton.setObjectName(_fromUtf8("helpButton"))
		self.horizontalLayout.addWidget(self.helpButton)

		self.button_create_take = QtGui.QPushButton(self.shotList_header)
		self.button_create_take.setMinimumSize(QtCore.QSize(80, 30))
		self.button_create_take.setMaximumSize(QtCore.QSize(80, 16777215))
		self.button_create_take.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_create_take.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"	font-size: 8pt;\n"
"    background: rgb(100,100,100);\n"
"   /* background: rgb(69,121,186);	#4479BA*/\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    /*background:  rgb(90,158,242); 5a9ef2*/\n"
"	background:  rgb(69,121,186);	/*#4479BA*/\n"
" }\n"
"QPushButton::pressed {\n"
"    background:  rgb(47,109,186); /*2f6dba*/\n"
" }\n"
"QPushButton::menu-indicator {\n"
"    subcontrol-origin: padding;\n"
"    subcontrol-position: right center;\n"
"    left:0px;\n"
"    right:7px;\n"
"}"))

		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(_fromUtf8("../../icons/icons/film/camera_negative.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_create_take.setIcon(icon2)
		self.button_create_take.setObjectName(_fromUtf8("button_create_take"))
		self.horizontalLayout.addWidget(self.button_create_take)
		self.verticalLayout_5.addWidget(self.shotList_header)

		self.previewSplitter = StatefulSplitter(self.mainFrame_shotList)
		self.previewSplitter.setOrientation(QtCore.Qt.Vertical)
		self.previewSplitter.setObjectName(_fromUtf8("previewSplitter"))

		self.layoutWidget = QtGui.QWidget(self.previewSplitter)
		self.layoutWidget.setObjectName(_fromUtf8("layoutWidget"))

		self.BOTTOM_SHITBANG = QtGui.QVBoxLayout(self.layoutWidget)
		self.BOTTOM_SHITBANG.setObjectName(_fromUtf8("BOTTOM_SHITBANG"))

		self.placeholder_shot_tab = QtGui.QLabel(self.layoutWidget)
		self.placeholder_shot_tab.setObjectName(_fromUtf8("placeholder_shot_tab"))
		self.BOTTOM_SHITBANG.addWidget(self.placeholder_shot_tab)

		self.f_id = QtGui.QLineEdit(self.layoutWidget)
		self.f_id.setMaximumSize(QtCore.QSize(66, 16777215))

		palette = QtGui.QPalette()

		brush = QtGui.QBrush(QtGui.QColor(80, 80, 80))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(80, 80, 80))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(80, 80, 80))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(80, 80, 80))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(80, 80, 80))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(80, 80, 80))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(80, 80, 80))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(80, 80, 80))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(80, 80, 80))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Window, brush)
		self.f_id.setPalette(palette)
		self.f_id.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_id.setLocale(QtCore.QLocale(QtCore.QLocale.English, QtCore.QLocale.UnitedStates))
		self.f_id.setFrame(False)
		self.f_id.setReadOnly(True)
		self.f_id.setObjectName(_fromUtf8("f_id"))
		self.BOTTOM_SHITBANG.addWidget(self.f_id)
		self.verticalLayout_5.addWidget(self.previewSplitter)

		self.stupidStuff = QtGui.QWidget(self.mainFrame_shotList)
		self.stupidStuff.setObjectName(_fromUtf8("stupidStuff"))

		self.verticalLayout_15 = QtGui.QVBoxLayout(self.stupidStuff)
		self.verticalLayout_15.setMargin(0)
		self.verticalLayout_15.setObjectName(_fromUtf8("verticalLayout_15"))

		self.horizontalLayout_11 = QtGui.QHBoxLayout()
		self.horizontalLayout_11.setObjectName(_fromUtf8("horizontalLayout_11"))

		self.titleWidget = QtGui.QWidget(self.stupidStuff)
		self.titleWidget.setMaximumSize(QtCore.QSize(720, 33))
		self.titleWidget.setObjectName(_fromUtf8("titleWidget"))

		self.horizontalLayout_5 = QtGui.QHBoxLayout(self.titleWidget)
		self.horizontalLayout_5.setMargin(0)
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.f_title = LineEdit(self.titleWidget)
		self.f_title.setMinimumSize(QtCore.QSize(0, 0))

		palette = QtGui.QPalette()

		brush = QtGui.QBrush(QtGui.QColor(230, 230, 230))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(67, 67, 67))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(100, 100, 100))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(83, 83, 83))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Midlight, brush)

		brush = QtGui.QBrush(QtGui.QColor(33, 33, 33))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(44, 44, 44))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Mid, brush)

		brush = QtGui.QBrush(QtGui.QColor(230, 230, 230))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.BrightText, brush)

		brush = QtGui.QBrush(QtGui.QColor(230, 230, 230))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(67, 67, 67))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Shadow, brush)

		brush = QtGui.QBrush(QtGui.QColor(33, 33, 33))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.AlternateBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ToolTipBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ToolTipText, brush)

		brush = QtGui.QBrush(QtGui.QColor(230, 230, 230))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(67, 67, 67))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(100, 100, 100))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(83, 83, 83))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Midlight, brush)

		brush = QtGui.QBrush(QtGui.QColor(33, 33, 33))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(44, 44, 44))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Mid, brush)

		brush = QtGui.QBrush(QtGui.QColor(230, 230, 230))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.BrightText, brush)

		brush = QtGui.QBrush(QtGui.QColor(230, 230, 230))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(67, 67, 67))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Shadow, brush)

		brush = QtGui.QBrush(QtGui.QColor(33, 33, 33))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.AlternateBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ToolTipBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ToolTipText, brush)

		brush = QtGui.QBrush(QtGui.QColor(230, 230, 230))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(67, 67, 67))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(100, 100, 100))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(83, 83, 83))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Midlight, brush)

		brush = QtGui.QBrush(QtGui.QColor(33, 33, 33))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(44, 44, 44))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Mid, brush)

		brush = QtGui.QBrush(QtGui.QColor(230, 230, 230))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.BrightText, brush)

		brush = QtGui.QBrush(QtGui.QColor(230, 230, 230))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(67, 67, 67))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(67, 67, 67))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Shadow, brush)

		brush = QtGui.QBrush(QtGui.QColor(67, 67, 67))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.AlternateBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ToolTipBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ToolTipText, brush)
		self.f_title.setPalette(palette)
		self.f_title.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_title.setAutoFillBackground(False)
		self.f_title.setStyleSheet(_fromUtf8("font-size:12pt; color:rgb(230,230,230)"))
		self.f_title.setFrame(False)
		self.f_title.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.f_title.setObjectName(_fromUtf8("f_title"))
		self.horizontalLayout_5.addWidget(self.f_title)

		self.singleShot = QtGui.QCheckBox(self.titleWidget)
		self.singleShot.setText(_fromUtf8(""))
		self.singleShot.setChecked(True)
		self.singleShot.setObjectName(_fromUtf8("singleShot"))
		self.horizontalLayout_5.addWidget(self.singleShot)

		self.editButton_clear = QtGui.QPushButton(self.titleWidget)
		self.editButton_clear.setMinimumSize(QtCore.QSize(60, 25))
		self.editButton_clear.setMaximumSize(QtCore.QSize(80, 16777215))
		self.editButton_clear.setFocusPolicy(QtCore.Qt.NoFocus)
		self.editButton_clear.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"	font-size: 8pt;\n"
"    background: rgb(100,100,100);\n"
"   /* background: rgb(69,121,186);	#4479BA*/\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    /*background:  rgb(90,158,242); 5a9ef2*/\n"
"	background:  rgb(69,121,186);	/*#4479BA*/\n"
" }\n"
"QPushButton::pressed {\n"
"    background:  rgb(47,109,186); /*2f6dba*/\n"
" }\n"
"QPushButton::menu-indicator {\n"
"    subcontrol-origin: padding;\n"
"    subcontrol-position: right center;\n"
"    left:0px;\n"
"    right:2px;\n"
"}"))

		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(_fromUtf8(":/icons/close.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.editButton_clear.setIcon(icon3)
		self.editButton_clear.setObjectName(_fromUtf8("editButton_clear"))
		self.horizontalLayout_5.addWidget(self.editButton_clear)

		self.editButton_copy = QtGui.QPushButton(self.titleWidget)
		self.editButton_copy.setMinimumSize(QtCore.QSize(60, 25))
		self.editButton_copy.setMaximumSize(QtCore.QSize(80, 16777215))
		self.editButton_copy.setFocusPolicy(QtCore.Qt.NoFocus)
		self.editButton_copy.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"	font-size: 8pt;\n"
"    background: rgb(100,100,100);\n"
"   /* background: rgb(69,121,186);	#4479BA*/\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    /*background:  rgb(90,158,242); 5a9ef2*/\n"
"	background:  rgb(69,121,186);	/*#4479BA*/\n"
" }\n"
"QPushButton::pressed {\n"
"    background:  rgb(47,109,186); /*2f6dba*/\n"
" }\n"
"QPushButton::menu-indicator {\n"
"    subcontrol-origin: padding;\n"
"    subcontrol-position: right center;\n"
"    left:0px;\n"
"    right:2px;\n"
"}"))

		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(_fromUtf8(":/icons/actions/copy.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.editButton_copy.setIcon(icon4)
		self.editButton_copy.setObjectName(_fromUtf8("editButton_copy"))
		self.horizontalLayout_5.addWidget(self.editButton_copy)

		self.editButton_paste = QtGui.QPushButton(self.titleWidget)
		self.editButton_paste.setMinimumSize(QtCore.QSize(80, 25))
		self.editButton_paste.setMaximumSize(QtCore.QSize(80, 16777215))
		self.editButton_paste.setFocusPolicy(QtCore.Qt.NoFocus)
		self.editButton_paste.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"	font-size: 8pt;\n"
"    background: rgb(100,100,100);\n"
"   /* background: rgb(69,121,186);	#4479BA*/\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    /*background:  rgb(90,158,242); 5a9ef2*/\n"
"	background:  rgb(69,121,186);	/*#4479BA*/\n"
" }\n"
"QPushButton::pressed {\n"
"    background:  rgb(47,109,186); /*2f6dba*/\n"
" }\n"
"QPushButton::menu-indicator {\n"
"    subcontrol-origin: padding;\n"
"    subcontrol-position: right center;\n"
"    left:0px;\n"
"    right:2px;\n"
"}"))

		icon5 = QtGui.QIcon()
		icon5.addPixmap(QtGui.QPixmap(_fromUtf8(":/icons/actions/paste.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.editButton_paste.setIcon(icon5)
		self.editButton_paste.setObjectName(_fromUtf8("editButton_paste"))
		self.horizontalLayout_5.addWidget(self.editButton_paste)

		self.gridCombo_2 = GridSelectCombo(self.titleWidget)
		self.gridCombo_2.setMinimumSize(QtCore.QSize(165, 0))

		palette = QtGui.QPalette()

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 10))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 10))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 10))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 10))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 10))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 10))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 10))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 10))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 10))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Window, brush)
		self.gridCombo_2.setPalette(palette)
		self.gridCombo_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.gridCombo_2.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.gridCombo_2.setObjectName(_fromUtf8("gridCombo_2"))
		self.horizontalLayout_5.addWidget(self.gridCombo_2)

		spacerItem1 = QtGui.QSpacerItem(209, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_5.addItem(spacerItem1)

		self.verticalLayout_7 = QtGui.QVBoxLayout()
		self.verticalLayout_7.setObjectName(_fromUtf8("verticalLayout_7"))

		spacerItem2 = QtGui.QSpacerItem(0, 7, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.verticalLayout_7.addItem(spacerItem2)

		self.gridCombo = GridSelectCombo(self.titleWidget)
		self.gridCombo.setMinimumSize(QtCore.QSize(165, 0))

		palette = QtGui.QPalette()

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 10))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 10))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 10))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 10))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 10))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 10))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 10))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 10))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0, 10))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Window, brush)
		self.gridCombo.setPalette(palette)
		self.gridCombo.setFocusPolicy(QtCore.Qt.NoFocus)
		self.gridCombo.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.gridCombo.setObjectName(_fromUtf8("gridCombo"))
		self.verticalLayout_7.addWidget(self.gridCombo)
		self.horizontalLayout_5.addLayout(self.verticalLayout_7)

		self.label_length = QtGui.QLabel(self.titleWidget)
		self.label_length.setStyleSheet(_fromUtf8("font-size:11pt; color:rgb(230,230,230)"))
		self.label_length.setText(_fromUtf8(""))
		self.label_length.setObjectName(_fromUtf8("label_length"))
		self.horizontalLayout_5.addWidget(self.label_length)
		self.horizontalLayout_11.addWidget(self.titleWidget)

		spacerItem3 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_11.addItem(spacerItem3)
		self.verticalLayout_15.addLayout(self.horizontalLayout_11)
		self.verticalLayout_5.addWidget(self.stupidStuff)
		self.horizontalLayout_8.addWidget(self.mainFrame_shotList)
		self.shotList_scrollArea.setWidget(self.shotList_scrollArea_2)
		self.horizontalLayout_4.addWidget(self.shotList_scrollArea)

		self.verticalLayout_12 = QtGui.QVBoxLayout()
		self.verticalLayout_12.setObjectName(_fromUtf8("verticalLayout_12"))

		self.mainFrame_header = QtGui.QFrame(FormDriteBolle)
		self.mainFrame_header.setMaximumSize(QtCore.QSize(16777215, 50))
		self.mainFrame_header.setFrameShape(QtGui.QFrame.NoFrame)
		self.mainFrame_header.setObjectName(_fromUtf8("mainFrame_header"))

		self.horizontalLayout_3 = QtGui.QHBoxLayout(self.mainFrame_header)
		self.horizontalLayout_3.setContentsMargins(0, 0, 0, -1)
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.horizontalLayout_22 = QtGui.QHBoxLayout()
		self.horizontalLayout_22.setSpacing(0)
		self.horizontalLayout_22.setObjectName(_fromUtf8("horizontalLayout_22"))

		self.verticalLayout_23 = QtGui.QVBoxLayout()
		self.verticalLayout_23.setObjectName(_fromUtf8("verticalLayout_23"))

		self.titleHeader_widget = QtGui.QWidget(self.mainFrame_header)
		self.titleHeader_widget.setObjectName(_fromUtf8("titleHeader_widget"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout(self.titleHeader_widget)
		self.horizontalLayout_2.setMargin(0)
		self.horizontalLayout_2.setSpacing(6)
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.f_code = QtGui.QLabel(self.titleHeader_widget)
		self.f_code.setMinimumSize(QtCore.QSize(200, 29))

		font = QtGui.QFont()
		font.setPointSize(20)
		font.setBold(True)
		font.setWeight(75)
		self.f_code.setFont(font)
		self.f_code.setStyleSheet(_fromUtf8("color: rgb(250, 250, 250);font-size:20pt;font-weight:bold"))
		self.f_code.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft)
		self.f_code.setObjectName(_fromUtf8("f_code"))
		self.horizontalLayout_2.addWidget(self.f_code)

		spacerItem4 = QtGui.QSpacerItem(13, 20, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem4)

		spacerItem5 = QtGui.QSpacerItem(84, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem5)

		self.multiSelectWarning = QtGui.QLabel(self.titleHeader_widget)
		self.multiSelectWarning.setStyleSheet(_fromUtf8("color:yellow"))
		self.multiSelectWarning.setObjectName(_fromUtf8("multiSelectWarning"))
		self.horizontalLayout_2.addWidget(self.multiSelectWarning)
		self.verticalLayout_23.addWidget(self.titleHeader_widget)
		self.horizontalLayout_22.addLayout(self.verticalLayout_23)

		self.frame_aboveScrollBar = QtGui.QFrame(self.mainFrame_header)
		self.frame_aboveScrollBar.setMinimumSize(QtCore.QSize(25, 0))
		self.frame_aboveScrollBar.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame_aboveScrollBar.setFrameShadow(QtGui.QFrame.Raised)
		self.frame_aboveScrollBar.setObjectName(_fromUtf8("frame_aboveScrollBar"))

		self.verticalLayout_19 = QtGui.QVBoxLayout(self.frame_aboveScrollBar)
		self.verticalLayout_19.setMargin(7)
		self.verticalLayout_19.setSpacing(7)
		self.verticalLayout_19.setObjectName(_fromUtf8("verticalLayout_19"))
		self.horizontalLayout_22.addWidget(self.frame_aboveScrollBar)
		self.horizontalLayout_3.addLayout(self.horizontalLayout_22)
		self.verticalLayout_12.addWidget(self.mainFrame_header)

		self.scrollArea = QtGui.QScrollArea(FormDriteBolle)
		self.scrollArea.setFocusPolicy(QtCore.Qt.NoFocus)
		self.scrollArea.setWidgetResizable(True)
		self.scrollArea.setObjectName(_fromUtf8("scrollArea"))

		self.scrollAreaWidgetContents = QtGui.QWidget()
		self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 816, 936))
		self.scrollAreaWidgetContents.setObjectName(_fromUtf8("scrollAreaWidgetContents"))

		self.verticalLayout_4 = QtGui.QVBoxLayout(self.scrollAreaWidgetContents)
		self.verticalLayout_4.setMargin(0)
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.formContainer = QtGui.QWidget(self.scrollAreaWidgetContents)
		self.formContainer.setObjectName(_fromUtf8("formContainer"))
		self.verticalLayout_4.addWidget(self.formContainer)
		self.scrollArea.setWidget(self.scrollAreaWidgetContents)
		self.verticalLayout_12.addWidget(self.scrollArea)
		self.horizontalLayout_4.addLayout(self.verticalLayout_12)

		self.actionSetFocus_anim = QtGui.QAction(FormDriteBolle)
		self.actionSetFocus_anim.setObjectName(_fromUtf8("actionSetFocus_anim"))

		self.retranslateUi(FormDriteBolle)
		QtCore.QObject.connect(self.singleShot, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.button_create_take.setEnabled)
		QtCore.QMetaObject.connectSlotsByName(FormDriteBolle)

	def retranslateUi(self, FormDriteBolle):
		FormDriteBolle.setWindowTitle(_translate("FormDriteBolle", "Form", None))
		self.button_create_take.setText(_translate("FormDriteBolle", " QTake", None))
		self.placeholder_shot_tab.setText(_translate("FormDriteBolle", "PLACEHOLDER SHOT TAB", None))
		self.f_title.setStatusTip(_translate("FormDriteBolle", "Alt+I", None))
		self.f_title.setWhatsThis(_translate("FormDriteBolle", "Ql", None))
		self.editButton_clear.setText(_translate("FormDriteBolle", "Clear   ", None))
		self.editButton_copy.setText(_translate("FormDriteBolle", "Copy", None))
		self.editButton_paste.setText(_translate("FormDriteBolle", "Paste    ", None))
		self.gridCombo_2.setStatusTip(_translate("FormDriteBolle", "Select shot to display, out of the list of shots that match the current filters.", None))
		self.gridCombo.setStatusTip(_translate("FormDriteBolle", "Select shot to display, out of the list of shots that match the current filters.", None))
		self.f_code.setText(_translate("FormDriteBolle", "q001.0_s001.0", None))
		self.multiSelectWarning.setText(_translate("FormDriteBolle", "Multiple Shots\n"
"Selected", None))
		self.actionSetFocus_anim.setText(_translate("FormDriteBolle", "setFocus_anim", None))
		self.actionSetFocus_anim.setShortcut(_translate("FormDriteBolle", "Alt+A", None))

from qshot.entities.shot.form.shotform_widgets import LineEdit
from qshot.qgrid2.gridCombo import GridSelectCombo
from qshot.qt.widgets.stateful import StatefulSplitter
import qshot.ui.icons_gui.gui_qrc
import qshot.ui.icons.qrc

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	FormDriteBolle = QtGui.QWidget()

	ui = Ui_FormDriteBolle()
	ui.setupUi(FormDriteBolle)
	FormDriteBolle.show()
	sys.exit(app.exec_())

