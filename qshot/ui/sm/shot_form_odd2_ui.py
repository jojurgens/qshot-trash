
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

		Form.resize(1031, 657)
		Form.setStyleSheet(_fromUtf8(""))
		self.horizontalLayout_5 = QtGui.QHBoxLayout(Form)
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.main_scrollArea = QtGui.QScrollArea(Form)
		self.main_scrollArea.setFocusPolicy(QtCore.Qt.NoFocus)
		self.main_scrollArea.setFrameShape(QtGui.QFrame.NoFrame)
		self.main_scrollArea.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.main_scrollArea.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.main_scrollArea.setWidgetResizable(True)
		self.main_scrollArea.setObjectName(_fromUtf8("main_scrollArea"))

		self.scrollAreaWidgetContents_3 = QtGui.QWidget()
		self.scrollAreaWidgetContents_3.setGeometry(QtCore.QRect(0, 0, 1013, 639))
		self.scrollAreaWidgetContents_3.setObjectName(_fromUtf8("scrollAreaWidgetContents_3"))

		self.horizontalLayout_8 = QtGui.QHBoxLayout(self.scrollAreaWidgetContents_3)
		self.horizontalLayout_8.setSpacing(0)
		self.horizontalLayout_8.setContentsMargins(0, 0, 7, 0)
		self.horizontalLayout_8.setObjectName(_fromUtf8("horizontalLayout_8"))

		self.splitter = StatefulSplitter(self.scrollAreaWidgetContents_3)
		self.splitter.setOrientation(QtCore.Qt.Horizontal)
		self.splitter.setHandleWidth(5)
		self.splitter.setObjectName(_fromUtf8("splitter"))

		self.verticalLayoutWidget = QtGui.QWidget(self.splitter)
		self.verticalLayoutWidget.setObjectName(_fromUtf8("verticalLayoutWidget"))

		self.verticalLayout_4 = QtGui.QVBoxLayout(self.verticalLayoutWidget)
		self.verticalLayout_4.setContentsMargins(-1, -1, 10, -1)
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.mainFrame_right = QtGui.QWidget(self.verticalLayoutWidget)
		self.mainFrame_right.setFocusPolicy(QtCore.Qt.NoFocus)
		self.mainFrame_right.setObjectName(_fromUtf8("mainFrame_right"))

		self.verticalLayout_5 = QtGui.QVBoxLayout(self.mainFrame_right)
		self.verticalLayout_5.setMargin(0)
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.widget_2 = QtGui.QWidget(self.mainFrame_right)
		self.widget_2.setMinimumSize(QtCore.QSize(0, 36))
		self.widget_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.widget_2.setStyleSheet(_fromUtf8(""))
		self.widget_2.setObjectName(_fromUtf8("widget_2"))

		self.horizontalLayout = QtGui.QHBoxLayout(self.widget_2)
		self.horizontalLayout.setContentsMargins(0, 9, 0, 0)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.f_code = QtGui.QLabel(self.widget_2)
		self.f_code.setMinimumSize(QtCore.QSize(200, 29))
		font = QtGui.QFont()
		font.setPointSize(20)
		font.setWeight(75)
		font.setBold(True)
		self.f_code.setFont(font)
		self.f_code.setStyleSheet(_fromUtf8("color: rgb(250, 250, 250);font-size:20pt;font-weight:bold"))
		self.f_code.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft)
		self.f_code.setObjectName(_fromUtf8("f_code"))

		self.horizontalLayout.addWidget(self.f_code)
		spacerItem = QtGui.QSpacerItem(10, 20, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)
		self.verticalLayout_23 = QtGui.QVBoxLayout()
		self.verticalLayout_23.setObjectName(_fromUtf8("verticalLayout_23"))

		spacerItem1 = QtGui.QSpacerItem(0, 7, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.verticalLayout_23.addItem(spacerItem1)
		self.label_length = QtGui.QLabel(self.widget_2)
		self.label_length.setMinimumSize(QtCore.QSize(150, 0))
		font = QtGui.QFont()
		font.setPointSize(10)
		self.label_length.setFont(font)
		self.label_length.setStyleSheet(_fromUtf8("font-size:10pt; color:rgb(230,230,230)"))
		self.label_length.setObjectName(_fromUtf8("label_length"))

		self.verticalLayout_23.addWidget(self.label_length)
		self.horizontalLayout.addLayout(self.verticalLayout_23)
		spacerItem2 = QtGui.QSpacerItem(469, 19, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem2)
		self.verticalLayout_7 = QtGui.QVBoxLayout()
		self.verticalLayout_7.setObjectName(_fromUtf8("verticalLayout_7"))

		spacerItem3 = QtGui.QSpacerItem(0, 7, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.verticalLayout_7.addItem(spacerItem3)
		self.gridCombo = GridSelectCombo(self.widget_2)
		self.gridCombo.setMinimumSize(QtCore.QSize(165, 0))
		palette = QtGui.QPalette()
		brush = QtGui.QBrush(QtGui.QColor(65, 65, 65))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Base, brush)
		brush = QtGui.QBrush(QtGui.QColor(65, 65, 65))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Base, brush)
		brush = QtGui.QBrush(QtGui.QColor(240, 240, 240))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Base, brush)
		self.gridCombo.setPalette(palette)
		self.gridCombo.setFocusPolicy(QtCore.Qt.NoFocus)
		self.gridCombo.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.gridCombo.setObjectName(_fromUtf8("gridCombo"))

		self.verticalLayout_7.addWidget(self.gridCombo)
		self.horizontalLayout.addLayout(self.verticalLayout_7)
		self.verticalLayout_5.addWidget(self.widget_2)
		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.f_title = LineEdit(self.mainFrame_right)
		self.f_title.setMinimumSize(QtCore.QSize(365, 0))
		self.f_title.setMaximumSize(QtCore.QSize(16777215, 16777215))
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
		self.f_title.setAutoFillBackground(False)
		self.f_title.setStyleSheet(_fromUtf8("font-size:11pt; color:rgb(230,230,230)"))
		self.f_title.setFrame(False)
		self.f_title.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.f_title.setObjectName(_fromUtf8("f_title"))

		self.horizontalLayout_2.addWidget(self.f_title)
		spacerItem4 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem4)
		self.quicktimeSettingsButton = QtGui.QPushButton(self.mainFrame_right)
		self.quicktimeSettingsButton.setMinimumSize(QtCore.QSize(69, 21))
		self.quicktimeSettingsButton.setMaximumSize(QtCore.QSize(40, 25))
		self.quicktimeSettingsButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.quicktimeSettingsButton.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 0px;\n"
"	font-size: 8pt;\n"
"    background: rgb(100,100,100);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 2px;\n"
" }\n"
"QPushButton::hover {\n"
"	background:  rgb(69,121,186);\n"
" }\n"
"QPushButton::pressed {\n"
"    background:  rgb(47,109,186);\n"
" }\n"
"QPushButton::menu-indicator {\n"
"    subcontrol-origin: padding;\n"
"    subcontrol-position: right center;\n"
"    left:21px;\n"
"    right:21px;\n"
"}"))
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/applications/quicktime_grey.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.quicktimeSettingsButton.setIcon(icon)
		self.quicktimeSettingsButton.setFlat(True)
		self.quicktimeSettingsButton.setObjectName(_fromUtf8("quicktimeSettingsButton"))

		self.horizontalLayout_2.addWidget(self.quicktimeSettingsButton)
		self.verticalLayout_5.addLayout(self.horizontalLayout_2)
		self.splitter_2 = QtGui.QSplitter(self.mainFrame_right)
		self.splitter_2.setOrientation(QtCore.Qt.Vertical)
		self.splitter_2.setObjectName(_fromUtf8("splitter_2"))

		self.TOP_SHITBANG = QtGui.QScrollArea(self.splitter_2)
		self.TOP_SHITBANG.setFocusPolicy(QtCore.Qt.NoFocus)
		self.TOP_SHITBANG.setStyleSheet(_fromUtf8(""))
		self.TOP_SHITBANG.setFrameShape(QtGui.QFrame.NoFrame)
		self.TOP_SHITBANG.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)
		self.TOP_SHITBANG.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.TOP_SHITBANG.setWidgetResizable(True)
		self.TOP_SHITBANG.setObjectName(_fromUtf8("TOP_SHITBANG"))

		self.filmStripAndWebView_scrollAreaWidgetContents = QtGui.QWidget()
		self.filmStripAndWebView_scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 663, 242))
		self.filmStripAndWebView_scrollAreaWidgetContents.setStyleSheet(_fromUtf8(""))
		self.filmStripAndWebView_scrollAreaWidgetContents.setObjectName(_fromUtf8("filmStripAndWebView_scrollAreaWidgetContents"))

		self.verticalLayout_21 = QtGui.QVBoxLayout(self.filmStripAndWebView_scrollAreaWidgetContents)
		self.verticalLayout_21.setSpacing(0)
		self.verticalLayout_21.setMargin(0)
		self.verticalLayout_21.setObjectName(_fromUtf8("verticalLayout_21"))

		self.thumbnailContainer = QtGui.QFrame(self.filmStripAndWebView_scrollAreaWidgetContents)
		self.thumbnailContainer.setFocusPolicy(QtCore.Qt.NoFocus)
		self.thumbnailContainer.setStyleSheet(_fromUtf8("background-color: rgb(60, 66, 66);"))
		self.thumbnailContainer.setFrameShape(QtGui.QFrame.NoFrame)
		self.thumbnailContainer.setFrameShadow(QtGui.QFrame.Raised)
		self.thumbnailContainer.setObjectName(_fromUtf8("thumbnailContainer"))

		self.verticalLayout_22 = QtGui.QVBoxLayout(self.thumbnailContainer)
		self.verticalLayout_22.setMargin(0)
		self.verticalLayout_22.setObjectName(_fromUtf8("verticalLayout_22"))

		self.thumbSucker23 = FilmStripButton(self.thumbnailContainer)
		self.thumbSucker23.setMaximumSize(QtCore.QSize(720, 16777215))
		self.thumbSucker23.setFocusPolicy(QtCore.Qt.NoFocus)
		self.thumbSucker23.setText(_fromUtf8(""))
		self.thumbSucker23.setFlat(True)
		self.thumbSucker23.setObjectName(_fromUtf8("thumbSucker23"))

		self.verticalLayout_22.addWidget(self.thumbSucker23)
		self.verticalLayout_21.addWidget(self.thumbnailContainer)
		self.webView = WebView(self.filmStripAndWebView_scrollAreaWidgetContents)
		self.webView.setStyleSheet(_fromUtf8("background-color: rgb(66, 66, 66);"))
		self.webView.setObjectName(_fromUtf8("webView"))

		self.verticalLayout_21.addWidget(self.webView)
		self.TOP_SHITBANG.setWidget(self.filmStripAndWebView_scrollAreaWidgetContents)
		self.widget = QtGui.QWidget(self.splitter_2)
		self.widget.setObjectName(_fromUtf8("widget"))

		self.BOTTOM_SHITBANG = QtGui.QVBoxLayout(self.widget)
		self.BOTTOM_SHITBANG.setMargin(0)
		self.BOTTOM_SHITBANG.setObjectName(_fromUtf8("BOTTOM_SHITBANG"))

		self.placeholder_shot_tab = QtGui.QLabel(self.widget)
		self.placeholder_shot_tab.setObjectName(_fromUtf8("placeholder_shot_tab"))

		self.BOTTOM_SHITBANG.addWidget(self.placeholder_shot_tab)
		self.f_id = QtGui.QLineEdit(self.widget)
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
		self.f_sm_breakdown_status = LineEdit(self.widget)
		self.f_sm_breakdown_status.setMaximumSize(QtCore.QSize(60, 16777215))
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
		self.f_sm_breakdown_status.setPalette(palette)
		self.f_sm_breakdown_status.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_sm_breakdown_status.setFrame(False)
		self.f_sm_breakdown_status.setObjectName(_fromUtf8("f_sm_breakdown_status"))

		self.BOTTOM_SHITBANG.addWidget(self.f_sm_breakdown_status)
		self.verticalLayout_5.addWidget(self.splitter_2)
		self.widget_3 = QtGui.QWidget(self.mainFrame_right)
		self.widget_3.setObjectName(_fromUtf8("widget_3"))

		self.verticalLayout_15 = QtGui.QVBoxLayout(self.widget_3)
		self.verticalLayout_15.setMargin(0)
		self.verticalLayout_15.setMargin(0)
		self.verticalLayout_15.setObjectName(_fromUtf8("verticalLayout_15"))

		self.horizontalLayout_11 = QtGui.QHBoxLayout()
		self.horizontalLayout_11.setSpacing(0)
		self.horizontalLayout_11.setObjectName(_fromUtf8("horizontalLayout_11"))

		self.breakdown_same = QtGui.QPushButton(self.widget_3)
		self.breakdown_same.setMaximumSize(QtCore.QSize(5, 16777215))
		self.breakdown_same.setFocusPolicy(QtCore.Qt.NoFocus)
		self.breakdown_same.setStyleSheet(_fromUtf8("QPushButton {\n"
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
"    background: green;\n"
"	color: white;\n"
" }"))
		self.breakdown_same.setCheckable(True)
		self.breakdown_same.setObjectName(_fromUtf8("breakdown_same"))

		self.horizontalLayout_11.addWidget(self.breakdown_same)
		self.f_shortname = QtGui.QLabel(self.widget_3)
		self.f_shortname.setMinimumSize(QtCore.QSize(39, 0))
		self.f_shortname.setMaximumSize(QtCore.QSize(50, 16))
		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Trebuchet MS"))
		font.setPointSize(11)
		font.setWeight(50)
		font.setBold(False)
		self.f_shortname.setFont(font)
		self.f_shortname.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_shortname.setStyleSheet(_fromUtf8("color: orange;"))
		self.f_shortname.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignTop)
		self.f_shortname.setObjectName(_fromUtf8("f_shortname"))

		self.horizontalLayout_11.addWidget(self.f_shortname)
		self.breakdown_reject = QtGui.QPushButton(self.widget_3)
		self.breakdown_reject.setMaximumSize(QtCore.QSize(5, 16777215))
		self.breakdown_reject.setFocusPolicy(QtCore.Qt.NoFocus)
		self.breakdown_reject.setStyleSheet(_fromUtf8("QPushButton {\n"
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
"    background: red;\n"
"	color: white;\n"
" }"))
		self.breakdown_reject.setCheckable(True)
		self.breakdown_reject.setObjectName(_fromUtf8("breakdown_reject"))

		self.horizontalLayout_11.addWidget(self.breakdown_reject)
		self.breakdown_missing = QtGui.QPushButton(self.widget_3)
		self.breakdown_missing.setMaximumSize(QtCore.QSize(5, 16777215))
		self.breakdown_missing.setFocusPolicy(QtCore.Qt.NoFocus)
		self.breakdown_missing.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: rgb(100,100,100);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background:rgb(140,140,140);\n"
"	color: black;\n"
" }\n"
"QPushButton::checked {\n"
"    background: orange;\n"
"	color: white;\n"
" }"))
		self.breakdown_missing.setCheckable(True)
		self.breakdown_missing.setObjectName(_fromUtf8("breakdown_missing"))

		self.horizontalLayout_11.addWidget(self.breakdown_missing)
		self.breakdown_copy = QtGui.QPushButton(self.widget_3)
		self.breakdown_copy.setMaximumSize(QtCore.QSize(5, 16777215))
		self.breakdown_copy.setFocusPolicy(QtCore.Qt.NoFocus)
		self.breakdown_copy.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: #4479BA;\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::pressed {\n"
"    background: yellow;\n"
"	color: black;\n"
" }"))
		self.breakdown_copy.setObjectName(_fromUtf8("breakdown_copy"))

		self.horizontalLayout_11.addWidget(self.breakdown_copy)
		self.breakdown_clear = QtGui.QPushButton(self.widget_3)
		self.breakdown_clear.setMaximumSize(QtCore.QSize(5, 16777215))
		self.breakdown_clear.setFocusPolicy(QtCore.Qt.NoFocus)
		self.breakdown_clear.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: #4479BA;\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::pressed {\n"
"    background: yellow;\n"
"	color: black;\n"
" }"))
		self.breakdown_clear.setObjectName(_fromUtf8("breakdown_clear"))

		self.horizontalLayout_11.addWidget(self.breakdown_clear)
		self.guiTrash = QtGui.QWidget(self.widget_3)
		self.guiTrash.setStyleSheet(_fromUtf8("background-color: rgb(173, 173, 173);"))
		self.guiTrash.setObjectName(_fromUtf8("guiTrash"))

		self.layoutWidget = QtGui.QWidget(self.guiTrash)
		self.layoutWidget.setGeometry(QtCore.QRect(120, 20, 161, 26))
		self.layoutWidget.setObjectName(_fromUtf8("layoutWidget"))

		self.horizontalLayout_19 = QtGui.QHBoxLayout(self.layoutWidget)
		self.horizontalLayout_19.setSpacing(7)
		self.horizontalLayout_19.setMargin(0)
		self.horizontalLayout_19.setObjectName(_fromUtf8("horizontalLayout_19"))

		self.label_13 = QtGui.QLabel(self.layoutWidget)
		self.label_13.setMinimumSize(QtCore.QSize(36, 0))
		font = QtGui.QFont()
		font.setPointSize(9)
		font.setWeight(75)
		font.setBold(True)
		self.label_13.setFont(font)
		self.label_13.setStyleSheet(_fromUtf8("font-size:9pt; font-weight:bold"))
		self.label_13.setObjectName(_fromUtf8("label_13"))

		self.horizontalLayout_19.addWidget(self.label_13)
		self.shot_group = QtGui.QLineEdit(self.layoutWidget)
		self.shot_group.setMinimumSize(QtCore.QSize(0, 0))
		self.shot_group.setMaximumSize(QtCore.QSize(195, 16777215))
		font = QtGui.QFont()
		font.setPointSize(8)
		self.shot_group.setFont(font)
		self.shot_group.setFocusPolicy(QtCore.Qt.NoFocus)
		self.shot_group.setStyleSheet(_fromUtf8("background-color: rgb(57, 57, 57);font-size:8pt;"))
		self.shot_group.setText(_fromUtf8(""))
		self.shot_group.setFrame(True)
		self.shot_group.setReadOnly(True)
		self.shot_group.setObjectName(_fromUtf8("shot_group"))

		self.horizontalLayout_19.addWidget(self.shot_group)
		self.shotGroupButtons_widget = QtGui.QWidget(self.layoutWidget)
		self.shotGroupButtons_widget.setMinimumSize(QtCore.QSize(0, 0))
		self.shotGroupButtons_widget.setMaximumSize(QtCore.QSize(30, 16777215))
		self.shotGroupButtons_widget.setObjectName(_fromUtf8("shotGroupButtons_widget"))

		self.horizontalLayout_18 = QtGui.QHBoxLayout(self.shotGroupButtons_widget)
		self.horizontalLayout_18.setSpacing(0)
		self.horizontalLayout_18.setMargin(0)
		self.horizontalLayout_18.setMargin(0)
		self.horizontalLayout_18.setObjectName(_fromUtf8("horizontalLayout_18"))

		self.button_showShotGroup = QtGui.QPushButton(self.shotGroupButtons_widget)
		self.button_showShotGroup.setMaximumSize(QtCore.QSize(20, 16777215))
		self.button_showShotGroup.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_showShotGroup.setFlat(True)
		self.button_showShotGroup.setObjectName(_fromUtf8("button_showShotGroup"))

		self.horizontalLayout_18.addWidget(self.button_showShotGroup)
		self.button_loadShotGroup = QtGui.QPushButton(self.shotGroupButtons_widget)
		self.button_loadShotGroup.setMaximumSize(QtCore.QSize(20, 16777215))
		self.button_loadShotGroup.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_loadShotGroup.setText(_fromUtf8(""))
		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/arrow/thin_right_8.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_loadShotGroup.setIcon(icon1)
		self.button_loadShotGroup.setFlat(True)
		self.button_loadShotGroup.setObjectName(_fromUtf8("button_loadShotGroup"))

		self.horizontalLayout_18.addWidget(self.button_loadShotGroup)
		self.horizontalLayout_19.addWidget(self.shotGroupButtons_widget)
		self.prop_paste = QtGui.QPushButton(self.guiTrash)
		self.prop_paste.setGeometry(QtCore.QRect(330, 0, 14, 14))
		self.prop_paste.setMaximumSize(QtCore.QSize(14, 14))
		self.prop_paste.setFocusPolicy(QtCore.Qt.NoFocus)
		self.prop_paste.setText(_fromUtf8(""))
		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(_fromUtf8(":/icons/actions/paste.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.prop_paste.setIcon(icon2)
		self.prop_paste.setFlat(True)
		self.prop_paste.setObjectName(_fromUtf8("prop_paste"))

		self.puppet_copy = QtGui.QPushButton(self.guiTrash)
		self.puppet_copy.setGeometry(QtCore.QRect(-208, 167, 16, 20))
		self.puppet_copy.setMinimumSize(QtCore.QSize(14, 14))
		self.puppet_copy.setMaximumSize(QtCore.QSize(16, 16777215))
		self.puppet_copy.setFocusPolicy(QtCore.Qt.NoFocus)
		self.puppet_copy.setText(_fromUtf8(""))
		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(_fromUtf8(":/icons/actions/copy.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.puppet_copy.setIcon(icon3)
		self.puppet_copy.setFlat(True)
		self.puppet_copy.setObjectName(_fromUtf8("puppet_copy"))

		self.puppet_paste = QtGui.QPushButton(self.guiTrash)
		self.puppet_paste.setGeometry(QtCore.QRect(-188, 167, 16, 20))
		self.puppet_paste.setMinimumSize(QtCore.QSize(16, 14))
		self.puppet_paste.setMaximumSize(QtCore.QSize(16, 16777215))
		self.puppet_paste.setFocusPolicy(QtCore.Qt.NoFocus)
		self.puppet_paste.setText(_fromUtf8(""))
		self.puppet_paste.setIcon(icon2)
		self.puppet_paste.setFlat(True)
		self.puppet_paste.setObjectName(_fromUtf8("puppet_paste"))

		self.prop_copy_2 = QtGui.QPushButton(self.guiTrash)
		self.prop_copy_2.setEnabled(False)
		self.prop_copy_2.setGeometry(QtCore.QRect(270, 0, 14, 14))
		self.prop_copy_2.setMaximumSize(QtCore.QSize(14, 14))
		self.prop_copy_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.prop_copy_2.setText(_fromUtf8(""))
		self.prop_copy_2.setIcon(icon3)
		self.prop_copy_2.setFlat(True)
		self.prop_copy_2.setObjectName(_fromUtf8("prop_copy_2"))

		self.prop_copy = QtGui.QPushButton(self.guiTrash)
		self.prop_copy.setGeometry(QtCore.QRect(310, 0, 14, 14))
		self.prop_copy.setMaximumSize(QtCore.QSize(14, 14))
		self.prop_copy.setFocusPolicy(QtCore.Qt.NoFocus)
		self.prop_copy.setText(_fromUtf8(""))
		self.prop_copy.setIcon(icon3)
		self.prop_copy.setFlat(True)
		self.prop_copy.setObjectName(_fromUtf8("prop_copy"))

		self.prop_paste_2 = QtGui.QPushButton(self.guiTrash)
		self.prop_paste_2.setGeometry(QtCore.QRect(290, 0, 14, 14))
		self.prop_paste_2.setMaximumSize(QtCore.QSize(14, 14))
		self.prop_paste_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.prop_paste_2.setText(_fromUtf8(""))
		self.prop_paste_2.setIcon(icon2)
		self.prop_paste_2.setFlat(True)
		self.prop_paste_2.setObjectName(_fromUtf8("prop_paste_2"))

		self.box_layers = QtGui.QFrame(self.guiTrash)
		self.box_layers.setEnabled(True)
		self.box_layers.setGeometry(QtCore.QRect(0, 20, 121, 71))
		self.box_layers.setMaximumSize(QtCore.QSize(16777215, 95))
		self.box_layers.setStyleSheet(_fromUtf8("background-color: rgb(70, 70, 70);"))
		self.box_layers.setFrameShape(QtGui.QFrame.StyledPanel)
		self.box_layers.setFrameShadow(QtGui.QFrame.Plain)
		self.box_layers.setObjectName(_fromUtf8("box_layers"))

		self.verticalLayout = QtGui.QVBoxLayout(self.box_layers)
		self.verticalLayout.setSpacing(6)
		self.verticalLayout.setMargin(7)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.label_7 = QtGui.QLabel(self.box_layers)
		font = QtGui.QFont()
		font.setWeight(75)
		font.setBold(True)
		self.label_7.setFont(font)
		self.label_7.setObjectName(_fromUtf8("label_7"))

		self.verticalLayout.addWidget(self.label_7)
		self.f_sm_passes = CompletionTextEdit(self.box_layers)
		self.f_sm_passes.setMinimumSize(QtCore.QSize(0, 0))
		font = QtGui.QFont()
		font.setFamily(_fromUtf8("MS Shell Dlg 2"))
		font.setPointSize(9)
		self.f_sm_passes.setFont(font)
		self.f_sm_passes.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_passes.setStyleSheet(_fromUtf8("background-color: rgb(57, 57, 57);"))
		self.f_sm_passes.setTabChangesFocus(True)
		self.f_sm_passes.setObjectName(_fromUtf8("f_sm_passes"))

		self.verticalLayout.addWidget(self.f_sm_passes)
		self.f_sm_mattepaint = ComboBox(self.guiTrash)
		self.f_sm_mattepaint.setGeometry(QtCore.QRect(270, 50, 171, 18))
		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_sm_mattepaint.setFont(font)
		self.f_sm_mattepaint.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_sm_mattepaint.setStyleSheet(_fromUtf8("background-color: rgb(57, 57, 57);font-size:9pt;"))
		self.f_sm_mattepaint.setEditable(True)
		self.f_sm_mattepaint.setSizeAdjustPolicy(QtGui.QComboBox.AdjustToMinimumContentsLength)
		self.f_sm_mattepaint.setObjectName(_fromUtf8("f_sm_mattepaint"))

		self.f_sm_mattepaint.addItem(_fromUtf8(""))
		self.f_sm_mattepaint.setItemText(0, _fromUtf8(""))
		self.f_sm_mattepaint.addItem(_fromUtf8(""))
		self.f_sm_mattepaint.addItem(_fromUtf8(""))
		self.f_sm_mattepaint.addItem(_fromUtf8(""))
		self.button_create_take = QtGui.QPushButton(self.guiTrash)
		self.button_create_take.setGeometry(QtCore.QRect(420, 0, 80, 30))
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
		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/film/camera_negative.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_create_take.setIcon(icon4)
		self.button_create_take.setObjectName(_fromUtf8("button_create_take"))

		self.puppet_combo = QtGui.QComboBox(self.guiTrash)
		self.puppet_combo.setGeometry(QtCore.QRect(350, 0, 68, 18))
		self.puppet_combo.setMinimumSize(QtCore.QSize(68, 0))
		self.puppet_combo.setMaximumSize(QtCore.QSize(69, 16777215))
		self.puppet_combo.setFocusPolicy(QtCore.Qt.NoFocus)
		self.puppet_combo.setStyleSheet(_fromUtf8("font-size:8pt;"))
		self.puppet_combo.setMaxVisibleItems(50)
		self.puppet_combo.setObjectName(_fromUtf8("puppet_combo"))

		self.puppet_combo.addItem(_fromUtf8(""))
		self.puppet_combo.setItemText(0, _fromUtf8(""))
		self.f_location = QtGui.QComboBox(self.guiTrash)
		self.f_location.setGeometry(QtCore.QRect(0, 0, 101, 20))
		self.f_location.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_location.setStyleSheet(_fromUtf8("font-size:8pt;"))
		self.f_location.setEditable(False)
		self.f_location.setMaxVisibleItems(20)
		self.f_location.setInsertPolicy(QtGui.QComboBox.InsertAtTop)
		self.f_location.setObjectName(_fromUtf8("f_location"))

		self.f_location.addItem(_fromUtf8(""))
		self.f_location.setItemText(0, _fromUtf8(""))
		self.rb_dialogueNo = QtGui.QRadioButton(self.guiTrash)
		self.rb_dialogueNo.setGeometry(QtCore.QRect(230, 0, 36, 17))
		font = QtGui.QFont()
		font.setPointSize(8)
		self.rb_dialogueNo.setFont(font)
		self.rb_dialogueNo.setFocusPolicy(QtCore.Qt.NoFocus)
		self.rb_dialogueNo.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.rb_dialogueNo.setObjectName(_fromUtf8("rb_dialogueNo"))

		self.label_6 = QtGui.QLabel(self.guiTrash)
		self.label_6.setGeometry(QtCore.QRect(110, 0, 48, 20))
		font = QtGui.QFont()
		font.setPointSize(8)
		font.setWeight(50)
		font.setBold(False)
		self.label_6.setFont(font)
		self.label_6.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.label_6.setObjectName(_fromUtf8("label_6"))

		self.rb_dialogueUnknown = QtGui.QRadioButton(self.guiTrash)
		self.rb_dialogueUnknown.setGeometry(QtCore.QRect(160, 0, 28, 17))
		font = QtGui.QFont()
		font.setPointSize(8)
		self.rb_dialogueUnknown.setFont(font)
		self.rb_dialogueUnknown.setFocusPolicy(QtCore.Qt.NoFocus)
		self.rb_dialogueUnknown.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.rb_dialogueUnknown.setChecked(True)
		self.rb_dialogueUnknown.setObjectName(_fromUtf8("rb_dialogueUnknown"))

		self.rb_dialogueYes = QtGui.QRadioButton(self.guiTrash)
		self.rb_dialogueYes.setGeometry(QtCore.QRect(190, 0, 39, 17))
		font = QtGui.QFont()
		font.setPointSize(8)
		self.rb_dialogueYes.setFont(font)
		self.rb_dialogueYes.setFocusPolicy(QtCore.Qt.NoFocus)
		self.rb_dialogueYes.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.rb_dialogueYes.setObjectName(_fromUtf8("rb_dialogueYes"))

		self.f_assets_set = TagWidget(self.guiTrash)
		self.f_assets_set.setGeometry(QtCore.QRect(130, 50, 139, 40))
		self.f_assets_set.setMinimumSize(QtCore.QSize(110, 40))
		self.f_assets_set.setMaximumSize(QtCore.QSize(16777215, 16777215))
		font = QtGui.QFont()
		font.setFamily(_fromUtf8("MS Shell Dlg 2"))
		font.setPointSize(8)
		self.f_assets_set.setFont(font)
		self.f_assets_set.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_assets_set.setStyleSheet(_fromUtf8("background-color: rgb(57, 57, 57)"))
		self.f_assets_set.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.f_assets_set.setObjectName(_fromUtf8("f_assets_set"))

		self.frame_3_set_prop_camera_puppet_vfx = QtGui.QFrame(self.guiTrash)
		self.frame_3_set_prop_camera_puppet_vfx.setGeometry(QtCore.QRect(310, 80, 221, 190))
		self.frame_3_set_prop_camera_puppet_vfx.setMinimumSize(QtCore.QSize(0, 190))
		self.frame_3_set_prop_camera_puppet_vfx.setStyleSheet(_fromUtf8(""))
		self.frame_3_set_prop_camera_puppet_vfx.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame_3_set_prop_camera_puppet_vfx.setFrameShadow(QtGui.QFrame.Plain)
		self.frame_3_set_prop_camera_puppet_vfx.setObjectName(_fromUtf8("frame_3_set_prop_camera_puppet_vfx"))

		self.horizontalLayout_7 = QtGui.QHBoxLayout(self.frame_3_set_prop_camera_puppet_vfx)
		self.horizontalLayout_7.setObjectName(_fromUtf8("horizontalLayout_7"))

		self.box_post = QtGui.QFrame(self.frame_3_set_prop_camera_puppet_vfx)
		self.box_post.setEnabled(False)
		self.box_post.setStyleSheet(_fromUtf8("background-color: rgb(70, 70, 70);"))
		self.box_post.setFrameShape(QtGui.QFrame.StyledPanel)
		self.box_post.setFrameShadow(QtGui.QFrame.Plain)
		self.box_post.setObjectName(_fromUtf8("box_post"))

		self.verticalLayout_16 = QtGui.QVBoxLayout(self.box_post)
		self.verticalLayout_16.setContentsMargins(-1, 4, -1, -1)
		self.verticalLayout_16.setObjectName(_fromUtf8("verticalLayout_16"))

		self.horizontalLayout_20 = QtGui.QHBoxLayout()
		self.horizontalLayout_20.setObjectName(_fromUtf8("horizontalLayout_20"))

		self.label_12 = QtGui.QLabel(self.box_post)
		font = QtGui.QFont()
		font.setPointSize(12)
		font.setWeight(75)
		font.setBold(True)
		self.label_12.setFont(font)
		self.label_12.setStyleSheet(_fromUtf8("color: rgb(170, 170, 170); font-size: 12pt; font-weight: bold"))
		self.label_12.setObjectName(_fromUtf8("label_12"))

		self.horizontalLayout_20.addWidget(self.label_12)
		spacerItem5 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_20.addItem(spacerItem5)
		self.verticalLayout_16.addLayout(self.horizontalLayout_20)
		self.horizontalLayout_17 = QtGui.QHBoxLayout()
		self.horizontalLayout_17.setObjectName(_fromUtf8("horizontalLayout_17"))

		self.verticalLayout_20 = QtGui.QVBoxLayout()
		self.verticalLayout_20.setObjectName(_fromUtf8("verticalLayout_20"))

		self.f_vfx_chromakey = QtGui.QCheckBox(self.box_post)
		self.f_vfx_chromakey.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_chromakey.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_chromakey.setObjectName(_fromUtf8("f_vfx_chromakey"))

		self.verticalLayout_20.addWidget(self.f_vfx_chromakey)
		self.f_vfx_setextension = QtGui.QCheckBox(self.box_post)
		self.f_vfx_setextension.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_setextension.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_setextension.setObjectName(_fromUtf8("f_vfx_setextension"))

		self.verticalLayout_20.addWidget(self.f_vfx_setextension)
		self.f_vfx_rigremoval = QtGui.QCheckBox(self.box_post)
		self.f_vfx_rigremoval.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_rigremoval.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_rigremoval.setObjectName(_fromUtf8("f_vfx_rigremoval"))

		self.verticalLayout_20.addWidget(self.f_vfx_rigremoval)
		self.horizontalLayout_17.addLayout(self.verticalLayout_20)
		self.verticalLayout_25 = QtGui.QVBoxLayout()
		self.verticalLayout_25.setObjectName(_fromUtf8("verticalLayout_25"))

		self.f_vfx_roto = QtGui.QCheckBox(self.box_post)
		self.f_vfx_roto.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_roto.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_roto.setObjectName(_fromUtf8("f_vfx_roto"))

		self.verticalLayout_25.addWidget(self.f_vfx_roto)
		self.f_vfx_tracking = QtGui.QCheckBox(self.box_post)
		self.f_vfx_tracking.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_tracking.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_tracking.setObjectName(_fromUtf8("f_vfx_tracking"))

		self.verticalLayout_25.addWidget(self.f_vfx_tracking)
		self.f_vfx_prep = QtGui.QCheckBox(self.box_post)
		self.f_vfx_prep.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_prep.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_prep.setObjectName(_fromUtf8("f_vfx_prep"))

		self.verticalLayout_25.addWidget(self.f_vfx_prep)
		spacerItem6 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_25.addItem(spacerItem6)
		self.horizontalLayout_17.addLayout(self.verticalLayout_25)
		self.verticalLayout_28 = QtGui.QVBoxLayout()
		self.verticalLayout_28.setObjectName(_fromUtf8("verticalLayout_28"))

		self.f_vfx_deflicker = QtGui.QCheckBox(self.box_post)
		self.f_vfx_deflicker.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_deflicker.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_deflicker.setObjectName(_fromUtf8("f_vfx_deflicker"))

		self.verticalLayout_28.addWidget(self.f_vfx_deflicker)
		self.f_vfx_5k = QtGui.QCheckBox(self.box_post)
		self.f_vfx_5k.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_5k.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_5k.setObjectName(_fromUtf8("f_vfx_5k"))

		self.verticalLayout_28.addWidget(self.f_vfx_5k)
		self.f_vfx_cg = QtGui.QCheckBox(self.box_post)
		self.f_vfx_cg.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_cg.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_cg.setObjectName(_fromUtf8("f_vfx_cg"))

		self.verticalLayout_28.addWidget(self.f_vfx_cg)
		spacerItem7 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_28.addItem(spacerItem7)
		self.horizontalLayout_17.addLayout(self.verticalLayout_28)
		self.verticalLayout_29 = QtGui.QVBoxLayout()
		self.verticalLayout_29.setObjectName(_fromUtf8("verticalLayout_29"))

		self.f_vfx_comp = QtGui.QCheckBox(self.box_post)
		self.f_vfx_comp.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_comp.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_comp.setObjectName(_fromUtf8("f_vfx_comp"))

		self.verticalLayout_29.addWidget(self.f_vfx_comp)
		self.f_vfx_backdrop = QtGui.QCheckBox(self.box_post)
		self.f_vfx_backdrop.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_backdrop.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_backdrop.setObjectName(_fromUtf8("f_vfx_backdrop"))

		self.verticalLayout_29.addWidget(self.f_vfx_backdrop)
		self.f_vfx_mattepainting = QtGui.QCheckBox(self.box_post)
		self.f_vfx_mattepainting.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_mattepainting.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_mattepainting.setObjectName(_fromUtf8("f_vfx_mattepainting"))

		self.verticalLayout_29.addWidget(self.f_vfx_mattepainting)
		spacerItem8 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_29.addItem(spacerItem8)
		self.horizontalLayout_17.addLayout(self.verticalLayout_29)
		spacerItem9 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_17.addItem(spacerItem9)
		self.verticalLayout_16.addLayout(self.horizontalLayout_17)
		self.f_sm_vfx = CompletionTextEdit(self.box_post)
		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_sm_vfx.setFont(font)
		self.f_sm_vfx.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_vfx.setStyleSheet(_fromUtf8("background-color: rgb(57, 57, 57);"))
		self.f_sm_vfx.setTabChangesFocus(True)
		self.f_sm_vfx.setObjectName(_fromUtf8("f_sm_vfx"))

		self.verticalLayout_16.addWidget(self.f_sm_vfx)
		self.horizontalLayout_7.addWidget(self.box_post)
		self.helpButton = QtGui.QPushButton(self.guiTrash)
		self.helpButton.setGeometry(QtCore.QRect(710, 70, 16, 20))
		self.helpButton.setMinimumSize(QtCore.QSize(16, 0))
		self.helpButton.setMaximumSize(QtCore.QSize(28, 20))
		self.helpButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.helpButton.setText(_fromUtf8(""))
		icon5 = QtGui.QIcon()
		icon5.addPixmap(QtGui.QPixmap(_fromUtf8(":/icons/help.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		icon5.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/kukmerke.png")), QtGui.QIcon.Normal, QtGui.QIcon.On)
		self.helpButton.setIcon(icon5)
		self.helpButton.setCheckable(True)
		self.helpButton.setFlat(True)
		self.helpButton.setObjectName(_fromUtf8("helpButton"))

		self.fontSizeButton = QtGui.QPushButton(self.guiTrash)
		self.fontSizeButton.setGeometry(QtCore.QRect(510, 0, 16, 20))
		self.fontSizeButton.setMinimumSize(QtCore.QSize(16, 0))
		self.fontSizeButton.setMaximumSize(QtCore.QSize(20, 20))
		self.fontSizeButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.fontSizeButton.setStyleSheet(_fromUtf8("QPushButton::menu-indicator {\n"
"    right:97px;\n"
"}"))
		self.fontSizeButton.setText(_fromUtf8(""))
		icon6 = QtGui.QIcon()
		icon6.addPixmap(QtGui.QPixmap(_fromUtf8(":/icons/view/fontsize.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.fontSizeButton.setIcon(icon6)
		self.fontSizeButton.setCheckable(False)
		self.fontSizeButton.setFlat(True)
		self.fontSizeButton.setObjectName(_fromUtf8("fontSizeButton"))

		self.box_camera = QtGui.QFrame(self.guiTrash)
		self.box_camera.setEnabled(False)
		self.box_camera.setGeometry(QtCore.QRect(0, 100, 300, 101))
		self.box_camera.setMinimumSize(QtCore.QSize(300, 0))
		self.box_camera.setMaximumSize(QtCore.QSize(300, 16777215))
		self.box_camera.setStyleSheet(_fromUtf8("background-color: rgb(70, 70, 70);"))
		self.box_camera.setFrameShape(QtGui.QFrame.StyledPanel)
		self.box_camera.setFrameShadow(QtGui.QFrame.Plain)
		self.box_camera.setObjectName(_fromUtf8("box_camera"))

		self.verticalLayout_10 = QtGui.QVBoxLayout(self.box_camera)
		self.verticalLayout_10.setContentsMargins(7, 4, -1, -1)
		self.verticalLayout_10.setObjectName(_fromUtf8("verticalLayout_10"))

		self.horizontalLayout_16 = QtGui.QHBoxLayout()
		self.horizontalLayout_16.setObjectName(_fromUtf8("horizontalLayout_16"))

		self.label_3 = QtGui.QLabel(self.box_camera)
		font = QtGui.QFont()
		font.setPointSize(12)
		font.setWeight(75)
		font.setBold(True)
		self.label_3.setFont(font)
		self.label_3.setStyleSheet(_fromUtf8("color: rgb(170, 170, 170); font-size: 12pt; font-weight: bold"))
		self.label_3.setObjectName(_fromUtf8("label_3"))

		self.horizontalLayout_16.addWidget(self.label_3)
		spacerItem10 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_16.addItem(spacerItem10)
		self.button_cameraAttachment = QtGui.QPushButton(self.box_camera)
		self.button_cameraAttachment.setMaximumSize(QtCore.QSize(20, 20))
		self.button_cameraAttachment.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_cameraAttachment.setText(_fromUtf8(""))
		icon7 = QtGui.QIcon()
		icon7.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/fileicons/image.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_cameraAttachment.setIcon(icon7)
		self.button_cameraAttachment.setFlat(True)
		self.button_cameraAttachment.setObjectName(_fromUtf8("button_cameraAttachment"))

		self.horizontalLayout_16.addWidget(self.button_cameraAttachment)
		self.verticalLayout_10.addLayout(self.horizontalLayout_16)
		self.horizontalLayout_28 = QtGui.QHBoxLayout()
		self.horizontalLayout_28.setObjectName(_fromUtf8("horizontalLayout_28"))

		self.focalLengthLabel_4 = QtGui.QLabel(self.box_camera)
		self.focalLengthLabel_4.setMaximumSize(QtCore.QSize(82, 16777215))
		font = QtGui.QFont()
		font.setPointSize(9)
		font.setWeight(75)
		font.setBold(True)
		self.focalLengthLabel_4.setFont(font)
		self.focalLengthLabel_4.setStyleSheet(_fromUtf8("font-size:9pt; font-weight:bold"))
		self.focalLengthLabel_4.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.focalLengthLabel_4.setObjectName(_fromUtf8("focalLengthLabel_4"))

		self.horizontalLayout_28.addWidget(self.focalLengthLabel_4)
		self.f_time_of_day = ComboBox(self.box_camera)
		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_time_of_day.setFont(font)
		self.f_time_of_day.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_time_of_day.setStyleSheet(_fromUtf8("background-color: rgb(57, 57, 57);font-size:9pt;"))
		self.f_time_of_day.setEditable(True)
		self.f_time_of_day.setObjectName(_fromUtf8("f_time_of_day"))

		self.f_time_of_day.addItem(_fromUtf8(""))
		self.f_time_of_day.setItemText(0, _fromUtf8(""))
		self.f_time_of_day.addItem(_fromUtf8(""))
		self.f_time_of_day.addItem(_fromUtf8(""))
		self.f_time_of_day.addItem(_fromUtf8(""))
		self.f_time_of_day.addItem(_fromUtf8(""))
		self.f_time_of_day.addItem(_fromUtf8(""))
		self.f_time_of_day.addItem(_fromUtf8(""))
		self.f_time_of_day.addItem(_fromUtf8(""))
		self.f_time_of_day.addItem(_fromUtf8(""))
		self.horizontalLayout_28.addWidget(self.f_time_of_day)
		self.verticalLayout_10.addLayout(self.horizontalLayout_28)
		self.horizontalLayout_12 = QtGui.QHBoxLayout()
		self.horizontalLayout_12.setObjectName(_fromUtf8("horizontalLayout_12"))

		self.verticalLayout_8 = QtGui.QVBoxLayout()
		self.verticalLayout_8.setObjectName(_fromUtf8("verticalLayout_8"))

		self.label_15 = QtGui.QLabel(self.box_camera)
		font = QtGui.QFont()
		font.setPointSize(9)
		font.setWeight(75)
		font.setBold(True)
		self.label_15.setFont(font)
		self.label_15.setStyleSheet(_fromUtf8("font-size:9pt; font-weight:bold"))
		self.label_15.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.label_15.setObjectName(_fromUtf8("label_15"))

		self.verticalLayout_8.addWidget(self.label_15)
		self.f_sm_camera = CompletionTextEdit(self.box_camera)
		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_sm_camera.setFont(font)
		self.f_sm_camera.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_camera.setStyleSheet(_fromUtf8("background-color: rgb(57, 57, 57);"))
		self.f_sm_camera.setTabChangesFocus(True)
		self.f_sm_camera.setObjectName(_fromUtf8("f_sm_camera"))

		self.verticalLayout_8.addWidget(self.f_sm_camera)
		self.horizontalLayout_12.addLayout(self.verticalLayout_8)
		self.verticalLayout_9 = QtGui.QVBoxLayout()
		self.verticalLayout_9.setObjectName(_fromUtf8("verticalLayout_9"))

		self.label_10 = QtGui.QLabel(self.box_camera)
		font = QtGui.QFont()
		font.setPointSize(9)
		font.setWeight(75)
		font.setBold(True)
		self.label_10.setFont(font)
		self.label_10.setStyleSheet(_fromUtf8("font-size:9pt; font-weight:bold"))
		self.label_10.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.label_10.setObjectName(_fromUtf8("label_10"))

		self.verticalLayout_9.addWidget(self.label_10)
		self.f_sm_moco = CompletionTextEdit(self.box_camera)
		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_sm_moco.setFont(font)
		self.f_sm_moco.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_moco.setStyleSheet(_fromUtf8("background-color: rgb(57, 57, 57);"))
		self.f_sm_moco.setTabChangesFocus(True)
		self.f_sm_moco.setObjectName(_fromUtf8("f_sm_moco"))

		self.verticalLayout_9.addWidget(self.f_sm_moco)
		self.horizontalLayout_12.addLayout(self.verticalLayout_9)
		self.verticalLayout_10.addLayout(self.horizontalLayout_12)
		self.horizontalLayout_11.addWidget(self.guiTrash)
		self.verticalLayout_15.addLayout(self.horizontalLayout_11)
		self.verticalLayout_5.addWidget(self.widget_3)
		self.verticalLayout_4.addWidget(self.mainFrame_right)
		self.verticalLayoutWidget_2 = QtGui.QWidget(self.splitter)
		self.verticalLayoutWidget_2.setObjectName(_fromUtf8("verticalLayoutWidget_2"))

		self.verticalLayout_19 = QtGui.QVBoxLayout(self.verticalLayoutWidget_2)
		self.verticalLayout_19.setMargin(0)
		self.verticalLayout_19.setObjectName(_fromUtf8("verticalLayout_19"))

		self.mainFrame_left = QtGui.QWidget(self.verticalLayoutWidget_2)
		self.mainFrame_left.setMinimumSize(QtCore.QSize(0, 0))
		self.mainFrame_left.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.mainFrame_left.setObjectName(_fromUtf8("mainFrame_left"))

		self.verticalLayout_17 = QtGui.QVBoxLayout(self.mainFrame_left)
		self.verticalLayout_17.setMargin(0)
		self.verticalLayout_17.setObjectName(_fromUtf8("verticalLayout_17"))

		self.left_scrollArea = QtGui.QScrollArea(self.mainFrame_left)
		self.left_scrollArea.setFocusPolicy(QtCore.Qt.NoFocus)
		self.left_scrollArea.setFrameShape(QtGui.QFrame.NoFrame)
		self.left_scrollArea.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOn)
		self.left_scrollArea.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.left_scrollArea.setWidgetResizable(True)
		self.left_scrollArea.setObjectName(_fromUtf8("left_scrollArea"))

		self.scrollAreaWidgetContents = QtGui.QWidget()
		self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 272, 696))
		self.scrollAreaWidgetContents.setObjectName(_fromUtf8("scrollAreaWidgetContents"))

		self.verticalLayout_12 = QtGui.QVBoxLayout(self.scrollAreaWidgetContents)
		self.verticalLayout_12.setSpacing(0)
		self.verticalLayout_12.setMargin(0)
		self.verticalLayout_12.setObjectName(_fromUtf8("verticalLayout_12"))

		self.widget1 = QtGui.QWidget(self.scrollAreaWidgetContents)
		self.widget1.setStyleSheet(_fromUtf8(""))
		self.widget1.setObjectName(_fromUtf8("widget1"))

		self.verticalLayout_18 = QtGui.QVBoxLayout(self.widget1)
		self.verticalLayout_18.setSpacing(0)
		self.verticalLayout_18.setMargin(0)
		self.verticalLayout_18.setMargin(0)
		self.verticalLayout_18.setObjectName(_fromUtf8("verticalLayout_18"))

		self.frame_1_layers_anim_notes = QtGui.QFrame(self.widget1)
		self.frame_1_layers_anim_notes.setStyleSheet(_fromUtf8(""))
		self.frame_1_layers_anim_notes.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame_1_layers_anim_notes.setFrameShadow(QtGui.QFrame.Plain)
		self.frame_1_layers_anim_notes.setObjectName(_fromUtf8("frame_1_layers_anim_notes"))

		self.verticalLayout_14 = QtGui.QVBoxLayout(self.frame_1_layers_anim_notes)
		self.verticalLayout_14.setContentsMargins(9, -1, -1, 0)
		self.verticalLayout_14.setObjectName(_fromUtf8("verticalLayout_14"))

		self.box_notes = QtGui.QFrame(self.frame_1_layers_anim_notes)
		self.box_notes.setMinimumSize(QtCore.QSize(0, 0))
		self.box_notes.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.box_notes.setStyleSheet(_fromUtf8("background-color: rgb(70, 70, 70);"))
		self.box_notes.setFrameShape(QtGui.QFrame.StyledPanel)
		self.box_notes.setFrameShadow(QtGui.QFrame.Plain)
		self.box_notes.setObjectName(_fromUtf8("box_notes"))

		self.verticalLayout_13 = QtGui.QVBoxLayout(self.box_notes)
		self.verticalLayout_13.setSpacing(6)
		self.verticalLayout_13.setMargin(7)
		self.verticalLayout_13.setObjectName(_fromUtf8("verticalLayout_13"))

		self.label_8 = QtGui.QLabel(self.box_notes)
		font = QtGui.QFont()
		font.setPointSize(9)
		font.setWeight(75)
		font.setBold(True)
		self.label_8.setFont(font)
		self.label_8.setStyleSheet(_fromUtf8("font-size:9pt; font-weight:bold"))
		self.label_8.setObjectName(_fromUtf8("label_8"))

		self.verticalLayout_13.addWidget(self.label_8)
		self.f_sm_notes = CompletionTextEdit(self.box_notes)
		font = QtGui.QFont()
		font.setFamily(_fromUtf8("MS Shell Dlg 2"))
		self.f_sm_notes.setFont(font)
		self.f_sm_notes.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_notes.setToolTip(_fromUtf8(""))
		self.f_sm_notes.setStyleSheet(_fromUtf8("background-color: rgb(57, 57, 57);"))
		self.f_sm_notes.setTabChangesFocus(True)
		self.f_sm_notes.setAcceptRichText(False)
		self.f_sm_notes.setObjectName(_fromUtf8("f_sm_notes"))

		self.verticalLayout_13.addWidget(self.f_sm_notes)
		self.label_14 = QtGui.QLabel(self.box_notes)
		font = QtGui.QFont()
		font.setPointSize(9)
		font.setWeight(75)
		font.setBold(True)
		self.label_14.setFont(font)
		self.label_14.setStyleSheet(_fromUtf8("font-size:9pt; font-weight:bold"))
		self.label_14.setObjectName(_fromUtf8("label_14"))

		self.verticalLayout_13.addWidget(self.label_14)
		self.horizontalLayout_21 = QtGui.QHBoxLayout()
		self.horizontalLayout_21.setSpacing(6)
		self.horizontalLayout_21.setContentsMargins(-1, 0, -1, -1)
		self.horizontalLayout_21.setObjectName(_fromUtf8("horizontalLayout_21"))

		self.f_tagstr = TagWidget(self.box_notes)
		self.f_tagstr.setMinimumSize(QtCore.QSize(0, 59))
		self.f_tagstr.setMaximumSize(QtCore.QSize(16777215, 87))
		font = QtGui.QFont()
		font.setPointSize(8)
		self.f_tagstr.setFont(font)
		self.f_tagstr.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_tagstr.setStyleSheet(_fromUtf8("background-color: rgb(57, 57, 57)"))
		self.f_tagstr.setObjectName(_fromUtf8("f_tagstr"))

		self.horizontalLayout_21.addWidget(self.f_tagstr)
		self.verticalLayout_13.addLayout(self.horizontalLayout_21)
		self.verticalLayout_14.addWidget(self.box_notes)
		self.box_animation = QtGui.QFrame(self.frame_1_layers_anim_notes)
		self.box_animation.setEnabled(True)
		self.box_animation.setStyleSheet(_fromUtf8("background-color: rgb(70, 70, 70)"))
		self.box_animation.setFrameShape(QtGui.QFrame.StyledPanel)
		self.box_animation.setFrameShadow(QtGui.QFrame.Plain)
		self.box_animation.setObjectName(_fromUtf8("box_animation"))

		self.verticalLayout_11 = QtGui.QVBoxLayout(self.box_animation)
		self.verticalLayout_11.setSpacing(6)
		self.verticalLayout_11.setMargin(7)
		self.verticalLayout_11.setObjectName(_fromUtf8("verticalLayout_11"))

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.label_2 = QtGui.QLabel(self.box_animation)
		font = QtGui.QFont()
		font.setPointSize(9)
		font.setWeight(75)
		font.setBold(True)
		self.label_2.setFont(font)
		self.label_2.setStyleSheet(_fromUtf8("font-size:9pt; font-weight:bold"))
		self.label_2.setObjectName(_fromUtf8("label_2"))

		self.horizontalLayout_4.addWidget(self.label_2)
		spacerItem11 = QtGui.QSpacerItem(28, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_4.addItem(spacerItem11)
		self.verticalLayout_11.addLayout(self.horizontalLayout_4)
		self.f_sm_anim = CompletionTextEdit(self.box_animation)
		self.f_sm_anim.setMinimumSize(QtCore.QSize(0, 71))
		font = QtGui.QFont()
		font.setFamily(_fromUtf8("MS Shell Dlg 2"))
		self.f_sm_anim.setFont(font)
		self.f_sm_anim.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_anim.setStyleSheet(_fromUtf8("background-color: rgb(57, 57, 57);"))
		self.f_sm_anim.setTabChangesFocus(True)
		self.f_sm_anim.setObjectName(_fromUtf8("f_sm_anim"))

		self.verticalLayout_11.addWidget(self.f_sm_anim)
		self.verticalLayout_14.addWidget(self.box_animation)
		self.box_puppets_rig = QtGui.QFrame(self.frame_1_layers_anim_notes)
		self.box_puppets_rig.setEnabled(True)
		self.box_puppets_rig.setMinimumSize(QtCore.QSize(0, 0))
		self.box_puppets_rig.setMaximumSize(QtCore.QSize(16777215, 16777215))
		font = QtGui.QFont()
		self.box_puppets_rig.setFont(font)
		self.box_puppets_rig.setMouseTracking(True)
		self.box_puppets_rig.setStyleSheet(_fromUtf8("background-color: rgb(70, 70, 70);"))
		self.box_puppets_rig.setFrameShape(QtGui.QFrame.StyledPanel)
		self.box_puppets_rig.setFrameShadow(QtGui.QFrame.Plain)
		self.box_puppets_rig.setObjectName(_fromUtf8("box_puppets_rig"))

		self.verticalLayout_30 = QtGui.QVBoxLayout(self.box_puppets_rig)
		self.verticalLayout_30.setContentsMargins(9, 4, -1, -1)
		self.verticalLayout_30.setObjectName(_fromUtf8("verticalLayout_30"))

		self.horizontalLayout_24 = QtGui.QHBoxLayout()
		self.horizontalLayout_24.setSpacing(4)
		self.horizontalLayout_24.setObjectName(_fromUtf8("horizontalLayout_24"))

		self.label_5 = QtGui.QLabel(self.box_puppets_rig)
		font = QtGui.QFont()
		font.setPointSize(9)
		font.setWeight(75)
		font.setBold(True)
		self.label_5.setFont(font)
		self.label_5.setStyleSheet(_fromUtf8("font-size:9pt; font-weight:bold"))
		self.label_5.setObjectName(_fromUtf8("label_5"))

		self.horizontalLayout_24.addWidget(self.label_5)
		spacerItem12 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_24.addItem(spacerItem12)
		self.frame_3 = QtGui.QFrame(self.box_puppets_rig)
		self.frame_3.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame_3.setFrameShadow(QtGui.QFrame.Raised)
		self.frame_3.setObjectName(_fromUtf8("frame_3"))

		self.horizontalLayout_10 = QtGui.QHBoxLayout(self.frame_3)
		self.horizontalLayout_10.setSpacing(6)
		self.horizontalLayout_10.setMargin(0)
		self.horizontalLayout_10.setObjectName(_fromUtf8("horizontalLayout_10"))

		self.horizontalLayout_24.addWidget(self.frame_3)
		self.verticalLayout_30.addLayout(self.horizontalLayout_24)
		self.f_sm_rig = CompletionTextEdit(self.box_puppets_rig)
		font = QtGui.QFont()
		font.setFamily(_fromUtf8("MS Shell Dlg 2"))
		self.f_sm_rig.setFont(font)
		self.f_sm_rig.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_rig.setStyleSheet(_fromUtf8("background-color: rgb(57, 57, 57);"))
		self.f_sm_rig.setTabChangesFocus(True)
		self.f_sm_rig.setObjectName(_fromUtf8("f_sm_rig"))

		self.verticalLayout_30.addWidget(self.f_sm_rig)
		self.verticalLayout_14.addWidget(self.box_puppets_rig)
		self.box_sets_props = QtGui.QFrame(self.frame_1_layers_anim_notes)
		self.box_sets_props.setMinimumSize(QtCore.QSize(0, 246))
		self.box_sets_props.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.box_sets_props.setMouseTracking(True)
		self.box_sets_props.setStyleSheet(_fromUtf8("background-color: rgb(70, 70, 70);"))
		self.box_sets_props.setFrameShape(QtGui.QFrame.StyledPanel)
		self.box_sets_props.setFrameShadow(QtGui.QFrame.Plain)
		self.box_sets_props.setObjectName(_fromUtf8("box_sets_props"))

		self.verticalLayout_6 = QtGui.QVBoxLayout(self.box_sets_props)
		self.verticalLayout_6.setContentsMargins(9, 4, -1, -1)
		self.verticalLayout_6.setObjectName(_fromUtf8("verticalLayout_6"))

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.horizontalLayout_27 = QtGui.QHBoxLayout()
		self.horizontalLayout_27.setSpacing(6)
		self.horizontalLayout_27.setObjectName(_fromUtf8("horizontalLayout_27"))

		self.label_11 = QtGui.QLabel(self.box_sets_props)
		font = QtGui.QFont()
		font.setPointSize(9)
		font.setWeight(75)
		font.setBold(True)
		self.label_11.setFont(font)
		self.label_11.setStyleSheet(_fromUtf8("font-size:9pt; font-weight:bold"))
		self.label_11.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.label_11.setObjectName(_fromUtf8("label_11"))

		self.horizontalLayout_27.addWidget(self.label_11)
		spacerItem13 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_27.addItem(spacerItem13)
		self.verticalLayout_2.addLayout(self.horizontalLayout_27)
		self.f_sm_puppet = TagWidget(self.box_sets_props)
		self.f_sm_puppet.setMinimumSize(QtCore.QSize(0, 0))
		self.f_sm_puppet.setMaximumSize(QtCore.QSize(16777215, 16777215))
		font = QtGui.QFont()
		font.setPointSize(8)
		self.f_sm_puppet.setFont(font)
		self.f_sm_puppet.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_puppet.setStyleSheet(_fromUtf8("background-color: rgb(57, 57, 57)"))
		self.f_sm_puppet.setObjectName(_fromUtf8("f_sm_puppet"))

		self.verticalLayout_2.addWidget(self.f_sm_puppet)
		self.horizontalLayout_3.addLayout(self.verticalLayout_2)
		self.verticalLayout_3 = QtGui.QVBoxLayout()
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.horizontalLayout_25 = QtGui.QHBoxLayout()
		self.horizontalLayout_25.setSpacing(6)
		self.horizontalLayout_25.setObjectName(_fromUtf8("horizontalLayout_25"))

		self.label_9 = QtGui.QLabel(self.box_sets_props)
		font = QtGui.QFont()
		font.setPointSize(9)
		font.setWeight(75)
		font.setBold(True)
		self.label_9.setFont(font)
		self.label_9.setStyleSheet(_fromUtf8("font-size:9pt; font-weight:bold"))
		self.label_9.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.label_9.setObjectName(_fromUtf8("label_9"))

		self.horizontalLayout_25.addWidget(self.label_9)
		spacerItem14 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_25.addItem(spacerItem14)
		self.verticalLayout_3.addLayout(self.horizontalLayout_25)
		self.f_sm_prop_anim = TagWidget(self.box_sets_props)
		self.f_sm_prop_anim.setMinimumSize(QtCore.QSize(110, 71))
		self.f_sm_prop_anim.setMaximumSize(QtCore.QSize(16777215, 16777215))
		font = QtGui.QFont()
		font.setFamily(_fromUtf8("MS Shell Dlg 2"))
		font.setPointSize(8)
		self.f_sm_prop_anim.setFont(font)
		self.f_sm_prop_anim.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_prop_anim.setStyleSheet(_fromUtf8("background-color: rgb(57, 57, 57)"))
		self.f_sm_prop_anim.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.f_sm_prop_anim.setObjectName(_fromUtf8("f_sm_prop_anim"))

		self.verticalLayout_3.addWidget(self.f_sm_prop_anim)
		self.horizontalLayout_3.addLayout(self.verticalLayout_3)
		self.verticalLayout_6.addLayout(self.horizontalLayout_3)
		self.horizontalLayout_6 = QtGui.QHBoxLayout()
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		spacerItem15 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_6.addItem(spacerItem15)
		self.button_edit = QtGui.QPushButton(self.box_sets_props)
		self.button_edit.setMinimumSize(QtCore.QSize(93, 25))
		self.button_edit.setMaximumSize(QtCore.QSize(80, 16777215))
		self.button_edit.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_edit.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 3px;\n"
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
		self.button_edit.setObjectName(_fromUtf8("button_edit"))

		self.horizontalLayout_6.addWidget(self.button_edit)
		self.verticalLayout_6.addLayout(self.horizontalLayout_6)
		self.label_4 = QtGui.QLabel(self.box_sets_props)
		self.label_4.setMinimumSize(QtCore.QSize(0, 20))
		font = QtGui.QFont()
		font.setPointSize(9)
		font.setWeight(75)
		font.setBold(True)
		self.label_4.setFont(font)
		self.label_4.setStyleSheet(_fromUtf8("font-size:9pt; font-weight:bold"))
		self.label_4.setObjectName(_fromUtf8("label_4"))

		self.verticalLayout_6.addWidget(self.label_4)
		self.f_sm_set = CompletionTextEdit(self.box_sets_props)
		self.f_sm_set.setMinimumSize(QtCore.QSize(0, 0))
		self.f_sm_set.setMaximumSize(QtCore.QSize(16777215, 50))
		font = QtGui.QFont()
		font.setFamily(_fromUtf8("MS Shell Dlg 2"))
		self.f_sm_set.setFont(font)
		self.f_sm_set.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_set.setToolTip(_fromUtf8(""))
		self.f_sm_set.setStyleSheet(_fromUtf8("background-color: rgb(57, 57, 57);"))
		self.f_sm_set.setTabChangesFocus(True)
		self.f_sm_set.setObjectName(_fromUtf8("f_sm_set"))

		self.verticalLayout_6.addWidget(self.f_sm_set)
		self.verticalLayout_14.addWidget(self.box_sets_props)
		self.verticalLayout_18.addWidget(self.frame_1_layers_anim_notes)
		self.verticalLayout_12.addWidget(self.widget1)
		self.left_scrollArea.setWidget(self.scrollAreaWidgetContents)
		self.verticalLayout_17.addWidget(self.left_scrollArea)
		self.verticalLayout_19.addWidget(self.mainFrame_left)
		self.horizontalLayout_8.addWidget(self.splitter)
		self.main_scrollArea.setWidget(self.scrollAreaWidgetContents_3)
		self.horizontalLayout_5.addWidget(self.main_scrollArea)
		self.actionSetFocus_anim = QtGui.QAction(Form)
		self.actionSetFocus_anim.setObjectName(_fromUtf8("actionSetFocus_anim"))


		self.retranslateUi(Form)
		self.f_location.setCurrentIndex(0)
		self.f_time_of_day.setCurrentIndex(7)
		QtCore.QMetaObject.connectSlotsByName(Form)
		Form.setTabOrder(self.f_sm_notes, self.f_sm_anim)
		Form.setTabOrder(self.f_sm_anim, self.f_tagstr)
		Form.setTabOrder(self.f_tagstr, self.f_sm_passes)
		Form.setTabOrder(self.f_sm_passes, self.f_sm_prop_anim)
		Form.setTabOrder(self.f_sm_prop_anim, self.f_sm_camera)
		Form.setTabOrder(self.f_sm_camera, self.f_sm_moco)
		Form.setTabOrder(self.f_sm_moco, self.f_sm_vfx)

	def retranslateUi(self, Form):
		Form.setWindowTitle(QtGui.QApplication.translate("Form", "Form", None, QtGui.QApplication.UnicodeUTF8))
		self.f_code.setText(QtGui.QApplication.translate("Form", "q001.0_s001.0", None, QtGui.QApplication.UnicodeUTF8))
		self.label_length.setText(QtGui.QApplication.translate("Form", "888 frames / 367 sec", None, QtGui.QApplication.UnicodeUTF8))
		self.gridCombo.setStatusTip(QtGui.QApplication.translate("Form", "Select shot to display, out of the list of shots that match the current filters.", None, QtGui.QApplication.UnicodeUTF8))
		self.f_title.setStatusTip(QtGui.QApplication.translate("Form", "Alt+I", None, QtGui.QApplication.UnicodeUTF8))
		self.f_title.setWhatsThis(QtGui.QApplication.translate("Form", "Ql", None, QtGui.QApplication.UnicodeUTF8))
		self.quicktimeSettingsButton.setText(QtGui.QApplication.translate("Form", "Movie", None, QtGui.QApplication.UnicodeUTF8))
		self.thumbnailContainer.setToolTip(QtGui.QApplication.translate("Form", "thumbnailContainer", None, QtGui.QApplication.UnicodeUTF8))
		self.thumbnailContainer.setStatusTip(QtGui.QApplication.translate("Form", "Filmstrip thumbnail. Drag mouse horizontally to \"scrub\" the shot. Click to see the Quicktime", None, QtGui.QApplication.UnicodeUTF8))
		self.thumbSucker23.setToolTip(QtGui.QApplication.translate("Form", "filmStripButton", None, QtGui.QApplication.UnicodeUTF8))
		self.thumbSucker23.setStatusTip(QtGui.QApplication.translate("Form", "filmStripButton", None, QtGui.QApplication.UnicodeUTF8))
		self.webView.setToolTip(QtGui.QApplication.translate("Form", "webView", None, QtGui.QApplication.UnicodeUTF8))
		self.webView.setStatusTip(QtGui.QApplication.translate("Form", "webView", None, QtGui.QApplication.UnicodeUTF8))
		self.placeholder_shot_tab.setText(QtGui.QApplication.translate("Form", "PLACEHOLDER SHOT TAB", None, QtGui.QApplication.UnicodeUTF8))
		self.breakdown_same.setText(QtGui.QApplication.translate("Form", "  Same  ", None, QtGui.QApplication.UnicodeUTF8))
		self.f_shortname.setText(QtGui.QApplication.translate("Form", "m88", None, QtGui.QApplication.UnicodeUTF8))
		self.breakdown_reject.setText(QtGui.QApplication.translate("Form", "  Reject  ", None, QtGui.QApplication.UnicodeUTF8))
		self.breakdown_missing.setText(QtGui.QApplication.translate("Form", "  Missing  ", None, QtGui.QApplication.UnicodeUTF8))
		self.breakdown_copy.setText(QtGui.QApplication.translate("Form", "  Copy  ", None, QtGui.QApplication.UnicodeUTF8))
		self.breakdown_clear.setText(QtGui.QApplication.translate("Form", "  Clear  ", None, QtGui.QApplication.UnicodeUTF8))
		self.label_13.setText(QtGui.QApplication.translate("Form", "Same as", None, QtGui.QApplication.UnicodeUTF8))
		self.button_showShotGroup.setToolTip(QtGui.QApplication.translate("Form", "Add shots to Shot Groups", None, QtGui.QApplication.UnicodeUTF8))
		self.button_showShotGroup.setStatusTip(QtGui.QApplication.translate("Form", "Add shots to Shot Groups", None, QtGui.QApplication.UnicodeUTF8))
		self.button_showShotGroup.setText(QtGui.QApplication.translate("Form", "+", None, QtGui.QApplication.UnicodeUTF8))
		self.button_loadShotGroup.setToolTip(QtGui.QApplication.translate("Form", "Load all shots belonging to same Shot Group as current", None, QtGui.QApplication.UnicodeUTF8))
		self.button_loadShotGroup.setStatusTip(QtGui.QApplication.translate("Form", "Load all shots belonging to same Shot Group as current", None, QtGui.QApplication.UnicodeUTF8))
		self.prop_paste.setToolTip(QtGui.QApplication.translate("Form", "Paste props", None, QtGui.QApplication.UnicodeUTF8))
		self.prop_paste.setStatusTip(QtGui.QApplication.translate("Form", "Paste props", None, QtGui.QApplication.UnicodeUTF8))
		self.puppet_copy.setToolTip(QtGui.QApplication.translate("Form", "Copy ALL assets", None, QtGui.QApplication.UnicodeUTF8))
		self.puppet_copy.setStatusTip(QtGui.QApplication.translate("Form", "Copy ALL assets", None, QtGui.QApplication.UnicodeUTF8))
		self.puppet_paste.setToolTip(QtGui.QApplication.translate("Form", "Paste puppets", None, QtGui.QApplication.UnicodeUTF8))
		self.puppet_paste.setStatusTip(QtGui.QApplication.translate("Form", "Paste puppets", None, QtGui.QApplication.UnicodeUTF8))
		self.prop_copy_2.setToolTip(QtGui.QApplication.translate("Form", "Copy ALL assets", None, QtGui.QApplication.UnicodeUTF8))
		self.prop_copy_2.setStatusTip(QtGui.QApplication.translate("Form", "Copy ALL assets", None, QtGui.QApplication.UnicodeUTF8))
		self.prop_copy_2.setWhatsThis(QtGui.QApplication.translate("Form", "asset:set 3d", None, QtGui.QApplication.UnicodeUTF8))
		self.prop_copy.setToolTip(QtGui.QApplication.translate("Form", "Copy ALL assets", None, QtGui.QApplication.UnicodeUTF8))
		self.prop_copy.setStatusTip(QtGui.QApplication.translate("Form", "Copy ALL assets", None, QtGui.QApplication.UnicodeUTF8))
		self.prop_paste_2.setToolTip(QtGui.QApplication.translate("Form", "Paste props", None, QtGui.QApplication.UnicodeUTF8))
		self.prop_paste_2.setStatusTip(QtGui.QApplication.translate("Form", "Paste props", None, QtGui.QApplication.UnicodeUTF8))
		self.prop_paste_2.setWhatsThis(QtGui.QApplication.translate("Form", "asset:set 3d", None, QtGui.QApplication.UnicodeUTF8))
		self.label_7.setText(QtGui.QApplication.translate("Form", "Extra Layers", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_passes.setStatusTip(QtGui.QApplication.translate("Form", "Alt+A - Notes for the animator", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_passes.setHtml(QtGui.QApplication.translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\"><br /></span></p></body></html>", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_mattepaint.setItemText(1, QtGui.QApplication.translate("Form", "Good Painting", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_mattepaint.setItemText(2, QtGui.QApplication.translate("Form", "Bad Painting", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_mattepaint.setItemText(3, QtGui.QApplication.translate("Form", "Ugly Painting", None, QtGui.QApplication.UnicodeUTF8))
		self.button_create_take.setText(QtGui.QApplication.translate("Form", "ODD", None, QtGui.QApplication.UnicodeUTF8))
		self.rb_dialogueNo.setText(QtGui.QApplication.translate("Form", "No", None, QtGui.QApplication.UnicodeUTF8))
		self.label_6.setText(QtGui.QApplication.translate("Form", "Dialogue: ", None, QtGui.QApplication.UnicodeUTF8))
		self.rb_dialogueUnknown.setText(QtGui.QApplication.translate("Form", "?", None, QtGui.QApplication.UnicodeUTF8))
		self.rb_dialogueYes.setText(QtGui.QApplication.translate("Form", "Yes", None, QtGui.QApplication.UnicodeUTF8))
		self.f_assets_set.setWhatsThis(QtGui.QApplication.translate("Form", "asset:set 3d", None, QtGui.QApplication.UnicodeUTF8))
		self.label_12.setText(QtGui.QApplication.translate("Form", "Post", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_chromakey.setText(QtGui.QApplication.translate("Form", "Chroma", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_setextension.setText(QtGui.QApplication.translate("Form", "Set Ext", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_rigremoval.setText(QtGui.QApplication.translate("Form", "Rig Rem", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_roto.setText(QtGui.QApplication.translate("Form", "Roto", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_tracking.setText(QtGui.QApplication.translate("Form", "Tracking", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_prep.setText(QtGui.QApplication.translate("Form", "Prep", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_deflicker.setText(QtGui.QApplication.translate("Form", "Deflick", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_5k.setText(QtGui.QApplication.translate("Form", "5k", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_cg.setText(QtGui.QApplication.translate("Form", "CG", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_comp.setText(QtGui.QApplication.translate("Form", "Comp", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_backdrop.setText(QtGui.QApplication.translate("Form", "Backdrop", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_mattepainting.setText(QtGui.QApplication.translate("Form", "Mattepaint", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_vfx.setStatusTip(QtGui.QApplication.translate("Form", "Alt+V", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_vfx.setHtml(QtGui.QApplication.translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\"><br /></span></p></body></html>", None, QtGui.QApplication.UnicodeUTF8))
		self.label_3.setText(QtGui.QApplication.translate("Form", "Camera", None, QtGui.QApplication.UnicodeUTF8))
		self.focalLengthLabel_4.setText(QtGui.QApplication.translate("Form", "Time of day", None, QtGui.QApplication.UnicodeUTF8))
		self.f_time_of_day.setStatusTip(QtGui.QApplication.translate("Form", "Alt+D - Time of day", None, QtGui.QApplication.UnicodeUTF8))
		self.f_time_of_day.setWhatsThis(QtGui.QApplication.translate("Form", "Alt+D", None, QtGui.QApplication.UnicodeUTF8))
		self.f_time_of_day.setItemText(1, QtGui.QApplication.translate("Form", "Sunrise", None, QtGui.QApplication.UnicodeUTF8))
		self.f_time_of_day.setItemText(2, QtGui.QApplication.translate("Form", "Morning", None, QtGui.QApplication.UnicodeUTF8))
		self.f_time_of_day.setItemText(3, QtGui.QApplication.translate("Form", "Noon", None, QtGui.QApplication.UnicodeUTF8))
		self.f_time_of_day.setItemText(4, QtGui.QApplication.translate("Form", "Day", None, QtGui.QApplication.UnicodeUTF8))
		self.f_time_of_day.setItemText(5, QtGui.QApplication.translate("Form", "Afternoon", None, QtGui.QApplication.UnicodeUTF8))
		self.f_time_of_day.setItemText(6, QtGui.QApplication.translate("Form", "Sunset", None, QtGui.QApplication.UnicodeUTF8))
		self.f_time_of_day.setItemText(7, QtGui.QApplication.translate("Form", "Evening", None, QtGui.QApplication.UnicodeUTF8))
		self.f_time_of_day.setItemText(8, QtGui.QApplication.translate("Form", "Night", None, QtGui.QApplication.UnicodeUTF8))
		self.label_15.setText(QtGui.QApplication.translate("Form", "Camera/Light", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_camera.setStatusTip(QtGui.QApplication.translate("Form", "Alt+C - Notes for the camera crew", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_camera.setHtml(QtGui.QApplication.translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\"><br /></span></p></body></html>", None, QtGui.QApplication.UnicodeUTF8))
		self.label_10.setText(QtGui.QApplication.translate("Form", "Camera Move", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_moco.setStatusTip(QtGui.QApplication.translate("Form", "Alt+M - Camera moves", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_moco.setHtml(QtGui.QApplication.translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\"><br /></span></p></body></html>", None, QtGui.QApplication.UnicodeUTF8))
		self.label_8.setText(QtGui.QApplication.translate("Form", "Notes", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_notes.setStatusTip(QtGui.QApplication.translate("Form", "Alt+N - This will be converted into Notes - equivalent to ActionPoints in FilmTracker", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_notes.setHtml(QtGui.QApplication.translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:8.25pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\"><br /></span></p></body></html>", None, QtGui.QApplication.UnicodeUTF8))
		self.label_14.setText(QtGui.QApplication.translate("Form", "Tags", None, QtGui.QApplication.UnicodeUTF8))
		self.label_2.setText(QtGui.QApplication.translate("Form", "3d Animation", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_anim.setStatusTip(QtGui.QApplication.translate("Form", "Alt+A - Notes for the animator", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_anim.setHtml(QtGui.QApplication.translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:8.25pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\"><br /></span></p></body></html>", None, QtGui.QApplication.UnicodeUTF8))
		self.label_5.setText(QtGui.QApplication.translate("Form", "2d Animation", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_rig.setStatusTip(QtGui.QApplication.translate("Form", "Alt+R", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_rig.setHtml(QtGui.QApplication.translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:8.25pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\"><br /></span></p></body></html>", None, QtGui.QApplication.UnicodeUTF8))
		self.label_11.setText(QtGui.QApplication.translate("Form", "Char", None, QtGui.QApplication.UnicodeUTF8))
		self.label_9.setText(QtGui.QApplication.translate("Form", "Props", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_prop_anim.setWhatsThis(QtGui.QApplication.translate("Form", "asset:prop", None, QtGui.QApplication.UnicodeUTF8))
		self.button_edit.setText(QtGui.QApplication.translate("Form", "Copy/Paste", None, QtGui.QApplication.UnicodeUTF8))
		self.label_4.setText(QtGui.QApplication.translate("Form", "BG comments", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_set.setStatusTip(QtGui.QApplication.translate("Form", "Alt+E - Set comments", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_set.setHtml(QtGui.QApplication.translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:8.25pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\"><br /></span></p></body></html>", None, QtGui.QApplication.UnicodeUTF8))
		self.actionSetFocus_anim.setText(QtGui.QApplication.translate("Form", "setFocus_anim", None, QtGui.QApplication.UnicodeUTF8))
		self.actionSetFocus_anim.setShortcut(QtGui.QApplication.translate("Form", "Alt+A", None, QtGui.QApplication.UnicodeUTF8))

from qshot.qt.widgets.stateful import StatefulSplitter
from qshot.qt.widgets.filmstrip import FilmStripButton
from qshot.qgrid.gridCombo import GridSelectCombo
from qshot.gui.pages.details_widgets import CompletionTextEdit, ComboBox, TagWidget, LineEdit
from qshot.gui.pages.details_moviepanel import WebView
import qshot.ui.icons.qrc
import qshot.ui.icons_gui.gui_qrc

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

