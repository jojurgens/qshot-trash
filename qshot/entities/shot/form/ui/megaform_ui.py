
from qshot.qsix import unicode
from qshot import PACKAGE_ROOT
from qshot.qt import QtCore, QtGui
from qshot.qsix import unicode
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
		Form.resize(974, 745)
		Form.setStyleSheet(_fromUtf8(""))

		self.verticalLayout_21 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_21.setObjectName(_fromUtf8("verticalLayout_21"))

		self.mainSplitter = QtGui.QSplitter(Form)
		self.mainSplitter.setOrientation(QtCore.Qt.Horizontal)
		self.mainSplitter.setObjectName(_fromUtf8("mainSplitter"))

		self.layoutWidget = QtGui.QWidget(self.mainSplitter)
		self.layoutWidget.setObjectName(_fromUtf8("layoutWidget"))

		self.verticalLayout_12 = QtGui.QVBoxLayout(self.layoutWidget)
		self.verticalLayout_12.setObjectName(_fromUtf8("verticalLayout_12"))

		self.mainFrame_header = QtGui.QFrame(self.layoutWidget)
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

		spacerItem = QtGui.QSpacerItem(13, 20, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem)

		spacerItem1 = QtGui.QSpacerItem(84, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem1)

		self.singleShot = QtGui.QCheckBox(self.titleHeader_widget)
		self.singleShot.setText(_fromUtf8(""))
		self.singleShot.setChecked(True)
		self.singleShot.setObjectName(_fromUtf8("singleShot"))
		self.horizontalLayout_2.addWidget(self.singleShot)

		self.multiSelectWarning = QtGui.QLabel(self.titleHeader_widget)
		self.multiSelectWarning.setStyleSheet(_fromUtf8("color:yellow"))
		self.multiSelectWarning.setObjectName(_fromUtf8("multiSelectWarning"))
		self.horizontalLayout_2.addWidget(self.multiSelectWarning)

		self.gridCombo_2 = GridSelectCombo(self.titleHeader_widget)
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
		self.horizontalLayout_2.addWidget(self.gridCombo_2)

		self.editButton_clear = QtGui.QPushButton(self.titleHeader_widget)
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

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8(":/icons/close.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.editButton_clear.setIcon(icon)
		self.editButton_clear.setObjectName(_fromUtf8("editButton_clear"))
		self.horizontalLayout_2.addWidget(self.editButton_clear)

		self.editButton_copy = QtGui.QPushButton(self.titleHeader_widget)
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

		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8(":/icons/actions/copy.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.editButton_copy.setIcon(icon1)
		self.editButton_copy.setObjectName(_fromUtf8("editButton_copy"))
		self.horizontalLayout_2.addWidget(self.editButton_copy)

		self.editButton_paste = QtGui.QPushButton(self.titleHeader_widget)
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

		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(_fromUtf8(":/icons/actions/paste.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.editButton_paste.setIcon(icon2)
		self.editButton_paste.setObjectName(_fromUtf8("editButton_paste"))
		self.horizontalLayout_2.addWidget(self.editButton_paste)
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

		self.scrollArea = QtGui.QScrollArea(self.layoutWidget)
		self.scrollArea.setFocusPolicy(QtCore.Qt.NoFocus)
		self.scrollArea.setWidgetResizable(True)
		self.scrollArea.setObjectName(_fromUtf8("scrollArea"))

		self.scrollAreaWidgetContents = QtGui.QWidget()
		self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 732, 674))
		self.scrollAreaWidgetContents.setObjectName(_fromUtf8("scrollAreaWidgetContents"))

		self.verticalLayout_4 = QtGui.QVBoxLayout(self.scrollAreaWidgetContents)
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.splitter_4 = QtGui.QSplitter(self.scrollAreaWidgetContents)
		self.splitter_4.setOrientation(QtCore.Qt.Vertical)
		self.splitter_4.setObjectName(_fromUtf8("splitter_4"))

		self.frame_1_layers_anim_notes = QtGui.QFrame(self.splitter_4)
		self.frame_1_layers_anim_notes.setStyleSheet(_fromUtf8(""))
		self.frame_1_layers_anim_notes.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame_1_layers_anim_notes.setFrameShadow(QtGui.QFrame.Plain)
		self.frame_1_layers_anim_notes.setObjectName(_fromUtf8("frame_1_layers_anim_notes"))

		self.horizontalLayout_6 = QtGui.QHBoxLayout(self.frame_1_layers_anim_notes)
		self.horizontalLayout_6.setMargin(0)
		self.horizontalLayout_6.setSpacing(6)
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		self.box_notes = QtGui.QFrame(self.frame_1_layers_anim_notes)
		self.box_notes.setMinimumSize(QtCore.QSize(300, 0))
		self.box_notes.setMaximumSize(QtCore.QSize(300, 16777215))
		self.box_notes.setStyleSheet(_fromUtf8(""))
		self.box_notes.setFrameShape(QtGui.QFrame.StyledPanel)
		self.box_notes.setFrameShadow(QtGui.QFrame.Plain)
		self.box_notes.setObjectName(_fromUtf8("box_notes"))

		self.verticalLayout_13 = QtGui.QVBoxLayout(self.box_notes)
		self.verticalLayout_13.setMargin(7)
		self.verticalLayout_13.setSpacing(6)
		self.verticalLayout_13.setObjectName(_fromUtf8("verticalLayout_13"))

		self.label_8 = QtGui.QLabel(self.box_notes)
		self.label_8.setEnabled(True)

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(True)
		font.setWeight(75)
		self.label_8.setFont(font)
		self.label_8.setStyleSheet(_fromUtf8(""))
		self.label_8.setObjectName(_fromUtf8("label_8"))
		self.verticalLayout_13.addWidget(self.label_8)

		self.f_sm_notes = CompletionTextEdit(self.box_notes)

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("MS Shell Dlg 2"))
		font.setPointSize(9)
		self.f_sm_notes.setFont(font)
		self.f_sm_notes.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_notes.setToolTip(_fromUtf8(""))
		self.f_sm_notes.setStyleSheet(_fromUtf8(""))
		self.f_sm_notes.setTabChangesFocus(True)
		self.f_sm_notes.setAcceptRichText(False)
		self.f_sm_notes.setObjectName(_fromUtf8("f_sm_notes"))
		self.verticalLayout_13.addWidget(self.f_sm_notes)

		self.horizontalLayout_21 = QtGui.QHBoxLayout()
		self.horizontalLayout_21.setContentsMargins(-1, 0, -1, -1)
		self.horizontalLayout_21.setSpacing(6)
		self.horizontalLayout_21.setObjectName(_fromUtf8("horizontalLayout_21"))

		self.f_tagstr = ShotformTagEditor(self.box_notes)
		self.f_tagstr.setMinimumSize(QtCore.QSize(0, 59))
		self.f_tagstr.setMaximumSize(QtCore.QSize(16777215, 87))

		font = QtGui.QFont()
		font.setPointSize(8)
		self.f_tagstr.setFont(font)
		self.f_tagstr.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_tagstr.setStyleSheet(_fromUtf8(""))
		self.f_tagstr.setObjectName(_fromUtf8("f_tagstr"))
		self.horizontalLayout_21.addWidget(self.f_tagstr)
		self.verticalLayout_13.addLayout(self.horizontalLayout_21)
		self.horizontalLayout_6.addWidget(self.box_notes)

		self.verticalLayout_14 = QtGui.QVBoxLayout()
		self.verticalLayout_14.setMargin(0)
		self.verticalLayout_14.setObjectName(_fromUtf8("verticalLayout_14"))

		self.box_animation = QtGui.QFrame(self.frame_1_layers_anim_notes)
		self.box_animation.setStyleSheet(_fromUtf8(""))
		self.box_animation.setFrameShape(QtGui.QFrame.StyledPanel)
		self.box_animation.setFrameShadow(QtGui.QFrame.Plain)
		self.box_animation.setObjectName(_fromUtf8("box_animation"))

		self.verticalLayout_11 = QtGui.QVBoxLayout(self.box_animation)
		self.verticalLayout_11.setMargin(7)
		self.verticalLayout_11.setSpacing(6)
		self.verticalLayout_11.setObjectName(_fromUtf8("verticalLayout_11"))

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.label_2 = QtGui.QLabel(self.box_animation)
		self.label_2.setEnabled(True)

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(True)
		font.setWeight(75)
		self.label_2.setFont(font)
		self.label_2.setStyleSheet(_fromUtf8("QLabel {color: rgb(200, 200, 200)}\n"
"QLabel::disabled {color: rgb(120, 120, 120)}"))
		self.label_2.setObjectName(_fromUtf8("label_2"))
		self.horizontalLayout_4.addWidget(self.label_2)

		spacerItem2 = QtGui.QSpacerItem(28, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_4.addItem(spacerItem2)
		self.verticalLayout_11.addLayout(self.horizontalLayout_4)

		self.f_sm_anim = CompletionTextEdit(self.box_animation)
		self.f_sm_anim.setMinimumSize(QtCore.QSize(0, 71))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("MS Shell Dlg 2"))
		font.setPointSize(9)
		self.f_sm_anim.setFont(font)
		self.f_sm_anim.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_anim.setStyleSheet(_fromUtf8(""))
		self.f_sm_anim.setTabChangesFocus(True)
		self.f_sm_anim.setObjectName(_fromUtf8("f_sm_anim"))
		self.verticalLayout_11.addWidget(self.f_sm_anim)
		self.verticalLayout_14.addWidget(self.box_animation)

		self.box_layers = QtGui.QFrame(self.frame_1_layers_anim_notes)
		self.box_layers.setEnabled(True)
		self.box_layers.setMaximumSize(QtCore.QSize(16777215, 95))
		self.box_layers.setStyleSheet(_fromUtf8(""))
		self.box_layers.setFrameShape(QtGui.QFrame.StyledPanel)
		self.box_layers.setFrameShadow(QtGui.QFrame.Plain)
		self.box_layers.setObjectName(_fromUtf8("box_layers"))

		self.verticalLayout = QtGui.QVBoxLayout(self.box_layers)
		self.verticalLayout.setMargin(7)
		self.verticalLayout.setSpacing(6)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.label_7 = QtGui.QLabel(self.box_layers)
		self.label_7.setEnabled(True)

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(True)
		font.setWeight(75)
		self.label_7.setFont(font)
		self.label_7.setStyleSheet(_fromUtf8("QLabel {color: rgb(200, 200, 200)}\n"
"QLabel::disabled {color: rgb(120, 120, 120)}"))
		self.label_7.setObjectName(_fromUtf8("label_7"))
		self.verticalLayout.addWidget(self.label_7)

		self.f_sm_passes = CompletionTextEdit(self.box_layers)
		self.f_sm_passes.setMinimumSize(QtCore.QSize(0, 0))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("MS Shell Dlg 2"))
		font.setPointSize(9)
		self.f_sm_passes.setFont(font)
		self.f_sm_passes.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_passes.setStyleSheet(_fromUtf8(""))
		self.f_sm_passes.setTabChangesFocus(True)
		self.f_sm_passes.setObjectName(_fromUtf8("f_sm_passes"))
		self.verticalLayout.addWidget(self.f_sm_passes)
		self.verticalLayout_14.addWidget(self.box_layers)
		self.horizontalLayout_6.addLayout(self.verticalLayout_14)

		self.tabWidget = QtGui.QTabWidget(self.splitter_4)
		self.tabWidget.setFocusPolicy(QtCore.Qt.NoFocus)
		self.tabWidget.setDocumentMode(True)
		self.tabWidget.setObjectName(_fromUtf8("tabWidget"))

		self.assetTab = AssetTab()
		self.assetTab.setObjectName(_fromUtf8("assetTab"))

		self.horizontalLayout_7_noItsVertical = QtGui.QVBoxLayout(self.assetTab)
		self.horizontalLayout_7_noItsVertical.setMargin(0)
		self.horizontalLayout_7_noItsVertical.setObjectName(_fromUtf8("horizontalLayout_7_noItsVertical"))

		self.assetToolbarWidget = QtGui.QWidget(self.assetTab)
		self.assetToolbarWidget.setObjectName(_fromUtf8("assetToolbarWidget"))

		self.horizontalLayout_12 = QtGui.QHBoxLayout(self.assetToolbarWidget)
		self.horizontalLayout_12.setContentsMargins(0, -1, 0, 0)
		self.horizontalLayout_12.setObjectName(_fromUtf8("horizontalLayout_12"))

		self.label = QtGui.QLabel(self.assetToolbarWidget)
		self.label.setObjectName(_fromUtf8("label"))
		self.horizontalLayout_12.addWidget(self.label)

		self.setAssetGroupCombo = QtGui.QComboBox(self.assetToolbarWidget)
		self.setAssetGroupCombo.setFocusPolicy(QtCore.Qt.NoFocus)
		self.setAssetGroupCombo.setObjectName(_fromUtf8("setAssetGroupCombo"))
		self.horizontalLayout_12.addWidget(self.setAssetGroupCombo)

		spacerItem3 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_12.addItem(spacerItem3)

		self.clearAssetButton = QtGui.QPushButton(self.assetToolbarWidget)
		self.clearAssetButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.clearAssetButton.setIcon(icon)
		self.clearAssetButton.setObjectName(_fromUtf8("clearAssetButton"))
		self.horizontalLayout_12.addWidget(self.clearAssetButton)

		self.copyAssetButton = QtGui.QPushButton(self.assetToolbarWidget)
		self.copyAssetButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.copyAssetButton.setIcon(icon1)
		self.copyAssetButton.setObjectName(_fromUtf8("copyAssetButton"))
		self.horizontalLayout_12.addWidget(self.copyAssetButton)

		self.pasteAssetButton = QtGui.QPushButton(self.assetToolbarWidget)
		self.pasteAssetButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pasteAssetButton.setIcon(icon2)
		self.pasteAssetButton.setObjectName(_fromUtf8("pasteAssetButton"))
		self.horizontalLayout_12.addWidget(self.pasteAssetButton)

		self.optionsButton = QtGui.QPushButton(self.assetToolbarWidget)
		self.optionsButton.setText(_fromUtf8(""))

		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(_fromUtf8(":/status_qshot/processing")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.optionsButton.setIcon(icon3)
		self.optionsButton.setFlat(True)
		self.optionsButton.setObjectName(_fromUtf8("optionsButton"))
		self.horizontalLayout_12.addWidget(self.optionsButton)
		self.horizontalLayout_7_noItsVertical.addWidget(self.assetToolbarWidget)

		self.line_2 = QtGui.QFrame(self.assetTab)

		palette = QtGui.QPalette()

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(63, 63, 63))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(94, 94, 94))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(78, 78, 78))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Midlight, brush)

		brush = QtGui.QBrush(QtGui.QColor(31, 31, 31))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(42, 42, 42))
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

		brush = QtGui.QBrush(QtGui.QColor(63, 63, 63))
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

		brush = QtGui.QBrush(QtGui.QColor(63, 63, 63))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(94, 94, 94))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(78, 78, 78))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Midlight, brush)

		brush = QtGui.QBrush(QtGui.QColor(31, 31, 31))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(42, 42, 42))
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

		brush = QtGui.QBrush(QtGui.QColor(63, 63, 63))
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

		brush = QtGui.QBrush(QtGui.QColor(63, 63, 63))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(94, 94, 94))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(78, 78, 78))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Midlight, brush)

		brush = QtGui.QBrush(QtGui.QColor(31, 31, 31))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(42, 42, 42))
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

		brush = QtGui.QBrush(QtGui.QColor(63, 63, 63))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(63, 63, 63))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Shadow, brush)

		brush = QtGui.QBrush(QtGui.QColor(63, 63, 63))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.AlternateBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ToolTipBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ToolTipText, brush)
		self.line_2.setPalette(palette)
		self.line_2.setFrameShape(QtGui.QFrame.HLine)
		self.line_2.setFrameShadow(QtGui.QFrame.Sunken)
		self.line_2.setObjectName(_fromUtf8("line_2"))
		self.horizontalLayout_7_noItsVertical.addWidget(self.line_2)

		self.assetSplitters = QtGui.QWidget(self.assetTab)
		self.assetSplitters.setMinimumSize(QtCore.QSize(0, 79))
		self.assetSplitters.setObjectName(_fromUtf8("assetSplitters"))

		self.horizontalLayout_7 = QtGui.QHBoxLayout(self.assetSplitters)
		self.horizontalLayout_7.setMargin(0)
		self.horizontalLayout_7.setSpacing(10)
		self.horizontalLayout_7.setObjectName(_fromUtf8("horizontalLayout_7"))

		self.assetSplitter1 = QtGui.QSplitter(self.assetSplitters)
		self.assetSplitter1.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.assetSplitter1.setOrientation(QtCore.Qt.Vertical)
		self.assetSplitter1.setObjectName(_fromUtf8("assetSplitter1"))

		self.container_char = AssetBox(self.assetSplitter1)
		self.container_char.setObjectName(_fromUtf8("container_char"))

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.container_char)
		self.verticalLayout_2.setContentsMargins(0, 0, 0, 5)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.horizontalLayout_16 = QtGui.QHBoxLayout()
		self.horizontalLayout_16.setObjectName(_fromUtf8("horizontalLayout_16"))

		self.headerLabel_char = QtGui.QLabel(self.container_char)
		self.headerLabel_char.setEnabled(True)

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(True)
		font.setWeight(75)
		self.headerLabel_char.setFont(font)
		self.headerLabel_char.setStyleSheet(_fromUtf8("QLabel {color: rgb(200, 200, 200)}\n"
"QLabel::disabled {color: rgb(120, 120, 120)}"))
		self.headerLabel_char.setObjectName(_fromUtf8("headerLabel_char"))
		self.horizontalLayout_16.addWidget(self.headerLabel_char)

		spacerItem4 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_16.addItem(spacerItem4)

		self.selectCombo_char = QtGui.QComboBox(self.container_char)
		self.selectCombo_char.setMinimumSize(QtCore.QSize(60, 0))
		self.selectCombo_char.setMaximumSize(QtCore.QSize(80, 16777215))
		self.selectCombo_char.setFocusPolicy(QtCore.Qt.NoFocus)
		self.selectCombo_char.setStyleSheet(_fromUtf8("font-size:8pt;"))
		self.selectCombo_char.setMaxVisibleItems(50)
		self.selectCombo_char.setObjectName(_fromUtf8("selectCombo_char"))
		self.selectCombo_char.addItem(_fromUtf8(""))
		self.selectCombo_char.setItemText(0, _fromUtf8(""))
		self.horizontalLayout_16.addWidget(self.selectCombo_char)

		self.clearAssetBox_2 = QtGui.QPushButton(self.container_char)
		self.clearAssetBox_2.setMinimumSize(QtCore.QSize(14, 14))
		self.clearAssetBox_2.setMaximumSize(QtCore.QSize(16, 16777215))
		self.clearAssetBox_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.clearAssetBox_2.setText(_fromUtf8(""))
		self.clearAssetBox_2.setIcon(icon)
		self.clearAssetBox_2.setFlat(True)
		self.clearAssetBox_2.setObjectName(_fromUtf8("clearAssetBox_2"))
		self.horizontalLayout_16.addWidget(self.clearAssetBox_2)

		self.pasteAsset_1 = QtGui.QPushButton(self.container_char)
		self.pasteAsset_1.setMinimumSize(QtCore.QSize(16, 14))
		self.pasteAsset_1.setMaximumSize(QtCore.QSize(16, 16777215))
		self.pasteAsset_1.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pasteAsset_1.setText(_fromUtf8(""))
		self.pasteAsset_1.setIcon(icon2)
		self.pasteAsset_1.setFlat(True)
		self.pasteAsset_1.setObjectName(_fromUtf8("pasteAsset_1"))
		self.horizontalLayout_16.addWidget(self.pasteAsset_1)
		self.verticalLayout_2.addLayout(self.horizontalLayout_16)

		self.tagEditor_char = CrashyAssetEditor(self.container_char)
		self.tagEditor_char.setMinimumSize(QtCore.QSize(0, 50))
		self.tagEditor_char.setMaximumSize(QtCore.QSize(16777215, 200))

		font = QtGui.QFont()
		font.setPointSize(8)
		self.tagEditor_char.setFont(font)
		self.tagEditor_char.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.tagEditor_char.setStyleSheet(_fromUtf8("background-color: rgb(50, 50, 50)"))
		self.tagEditor_char.setObjectName(_fromUtf8("tagEditor_char"))
		self.verticalLayout_2.addWidget(self.tagEditor_char)

		self.container_prop = AssetBox(self.assetSplitter1)
		self.container_prop.setObjectName(_fromUtf8("container_prop"))

		self.verticalLayout_6 = QtGui.QVBoxLayout(self.container_prop)
		self.verticalLayout_6.setContentsMargins(0, 5, 0, 0)
		self.verticalLayout_6.setObjectName(_fromUtf8("verticalLayout_6"))

		self.horizontalLayout_25 = QtGui.QHBoxLayout()
		self.horizontalLayout_25.setSpacing(6)
		self.horizontalLayout_25.setObjectName(_fromUtf8("horizontalLayout_25"))

		self.headerLabel_prop = QtGui.QLabel(self.container_prop)
		self.headerLabel_prop.setEnabled(True)

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(True)
		font.setWeight(75)
		self.headerLabel_prop.setFont(font)
		self.headerLabel_prop.setStyleSheet(_fromUtf8("QLabel {color: rgb(200, 200, 200)}\n"
"QLabel::disabled {color: rgb(120, 120, 120)}"))
		self.headerLabel_prop.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.headerLabel_prop.setObjectName(_fromUtf8("headerLabel_prop"))
		self.horizontalLayout_25.addWidget(self.headerLabel_prop)

		spacerItem5 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_25.addItem(spacerItem5)

		self.selectCombo_prop = QtGui.QComboBox(self.container_prop)
		self.selectCombo_prop.setMinimumSize(QtCore.QSize(60, 0))
		self.selectCombo_prop.setMaximumSize(QtCore.QSize(80, 16777215))
		self.selectCombo_prop.setFocusPolicy(QtCore.Qt.NoFocus)
		self.selectCombo_prop.setStyleSheet(_fromUtf8("font-size:8pt;"))
		self.selectCombo_prop.setMaxVisibleItems(50)
		self.selectCombo_prop.setObjectName(_fromUtf8("selectCombo_prop"))
		self.selectCombo_prop.addItem(_fromUtf8(""))
		self.selectCombo_prop.setItemText(0, _fromUtf8(""))
		self.horizontalLayout_25.addWidget(self.selectCombo_prop)

		self.clearAssetBox_5 = QtGui.QPushButton(self.container_prop)
		self.clearAssetBox_5.setMaximumSize(QtCore.QSize(14, 14))
		self.clearAssetBox_5.setFocusPolicy(QtCore.Qt.NoFocus)
		self.clearAssetBox_5.setText(_fromUtf8(""))
		self.clearAssetBox_5.setIcon(icon)
		self.clearAssetBox_5.setFlat(True)
		self.clearAssetBox_5.setObjectName(_fromUtf8("clearAssetBox_5"))
		self.horizontalLayout_25.addWidget(self.clearAssetBox_5)

		self.pasteAsset_7 = QtGui.QPushButton(self.container_prop)
		self.pasteAsset_7.setMaximumSize(QtCore.QSize(14, 14))
		self.pasteAsset_7.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pasteAsset_7.setText(_fromUtf8(""))
		self.pasteAsset_7.setIcon(icon2)
		self.pasteAsset_7.setFlat(True)
		self.pasteAsset_7.setObjectName(_fromUtf8("pasteAsset_7"))
		self.horizontalLayout_25.addWidget(self.pasteAsset_7)
		self.verticalLayout_6.addLayout(self.horizontalLayout_25)

		self.tagEditor_prop = CrashyAssetEditor(self.container_prop)
		self.tagEditor_prop.setMinimumSize(QtCore.QSize(110, 71))
		self.tagEditor_prop.setMaximumSize(QtCore.QSize(16777215, 16777215))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("MS Shell Dlg 2"))
		font.setPointSize(8)
		self.tagEditor_prop.setFont(font)
		self.tagEditor_prop.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.tagEditor_prop.setStyleSheet(_fromUtf8("background-color: rgb(50, 50, 50)"))
		self.tagEditor_prop.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.tagEditor_prop.setObjectName(_fromUtf8("tagEditor_prop"))
		self.verticalLayout_6.addWidget(self.tagEditor_prop)
		self.horizontalLayout_7.addWidget(self.assetSplitter1)

		self.assetSplitter2 = QtGui.QSplitter(self.assetSplitters)
		self.assetSplitter2.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.assetSplitter2.setOrientation(QtCore.Qt.Vertical)
		self.assetSplitter2.setObjectName(_fromUtf8("assetSplitter2"))

		self.container_set = AssetBox(self.assetSplitter2)
		self.container_set.setObjectName(_fromUtf8("container_set"))

		self.verticalLayout_3 = QtGui.QVBoxLayout(self.container_set)
		self.verticalLayout_3.setContentsMargins(0, 0, 0, 5)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.horizontalLayout_26 = QtGui.QHBoxLayout()
		self.horizontalLayout_26.setSpacing(6)
		self.horizontalLayout_26.setObjectName(_fromUtf8("horizontalLayout_26"))

		self.headerLabel_set = QtGui.QLabel(self.container_set)
		self.headerLabel_set.setEnabled(True)
		self.headerLabel_set.setMinimumSize(QtCore.QSize(0, 20))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(True)
		font.setWeight(75)
		self.headerLabel_set.setFont(font)
		self.headerLabel_set.setStyleSheet(_fromUtf8("QLabel {color: rgb(200, 200, 200)}\n"
"QLabel::disabled {color: rgb(120, 120, 120)}"))
		self.headerLabel_set.setObjectName(_fromUtf8("headerLabel_set"))
		self.horizontalLayout_26.addWidget(self.headerLabel_set)

		self.selectCombo_set = QtGui.QComboBox(self.container_set)
		self.selectCombo_set.setEnabled(True)
		self.selectCombo_set.setMinimumSize(QtCore.QSize(30, 0))
		self.selectCombo_set.setMaximumSize(QtCore.QSize(80, 16777215))
		self.selectCombo_set.setFocusPolicy(QtCore.Qt.NoFocus)
		self.selectCombo_set.setStyleSheet(_fromUtf8("font-size:8pt;"))
		self.selectCombo_set.setEditable(False)
		self.selectCombo_set.setMaxVisibleItems(20)
		self.selectCombo_set.setInsertPolicy(QtGui.QComboBox.InsertAtTop)
		self.selectCombo_set.setObjectName(_fromUtf8("selectCombo_set"))
		self.selectCombo_set.addItem(_fromUtf8(""))
		self.selectCombo_set.setItemText(0, _fromUtf8(""))
		self.horizontalLayout_26.addWidget(self.selectCombo_set)

		self.clearAssetBox_3 = QtGui.QPushButton(self.container_set)
		self.clearAssetBox_3.setMaximumSize(QtCore.QSize(14, 14))
		self.clearAssetBox_3.setFocusPolicy(QtCore.Qt.NoFocus)
		self.clearAssetBox_3.setText(_fromUtf8(""))
		self.clearAssetBox_3.setIcon(icon)
		self.clearAssetBox_3.setFlat(True)
		self.clearAssetBox_3.setObjectName(_fromUtf8("clearAssetBox_3"))
		self.horizontalLayout_26.addWidget(self.clearAssetBox_3)

		self.pasteAsset_2 = QtGui.QPushButton(self.container_set)
		self.pasteAsset_2.setMaximumSize(QtCore.QSize(14, 14))
		self.pasteAsset_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pasteAsset_2.setText(_fromUtf8(""))
		self.pasteAsset_2.setIcon(icon2)
		self.pasteAsset_2.setFlat(True)
		self.pasteAsset_2.setObjectName(_fromUtf8("pasteAsset_2"))
		self.horizontalLayout_26.addWidget(self.pasteAsset_2)
		self.verticalLayout_3.addLayout(self.horizontalLayout_26)

		self.tagEditor_set = CrashyAssetEditor(self.container_set)
		self.tagEditor_set.setMinimumSize(QtCore.QSize(0, 71))
		self.tagEditor_set.setMaximumSize(QtCore.QSize(16777215, 16777215))

		font = QtGui.QFont()
		font.setPointSize(8)
		self.tagEditor_set.setFont(font)
		self.tagEditor_set.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.tagEditor_set.setStyleSheet(_fromUtf8("background-color: rgb(50, 50, 50)"))
		self.tagEditor_set.setObjectName(_fromUtf8("tagEditor_set"))
		self.verticalLayout_3.addWidget(self.tagEditor_set)

		self.container_setprop = AssetBox(self.assetSplitter2)
		self.container_setprop.setObjectName(_fromUtf8("container_setprop"))

		self.verticalLayout_8 = QtGui.QVBoxLayout(self.container_setprop)
		self.verticalLayout_8.setContentsMargins(0, 5, 0, 5)
		self.verticalLayout_8.setObjectName(_fromUtf8("verticalLayout_8"))

		self.horizontalLayout_9 = QtGui.QHBoxLayout()
		self.horizontalLayout_9.setObjectName(_fromUtf8("horizontalLayout_9"))

		self.headerLabel_setprop = QtGui.QLabel(self.container_setprop)
		self.headerLabel_setprop.setEnabled(True)

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(True)
		font.setWeight(75)
		self.headerLabel_setprop.setFont(font)
		self.headerLabel_setprop.setStyleSheet(_fromUtf8("QLabel {color: rgb(200, 200, 200)}\n"
"QLabel::disabled {color: rgb(120, 120, 120)}"))
		self.headerLabel_setprop.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.headerLabel_setprop.setObjectName(_fromUtf8("headerLabel_setprop"))
		self.horizontalLayout_9.addWidget(self.headerLabel_setprop)

		spacerItem6 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_9.addItem(spacerItem6)

		self.selectCombo_setprop = QtGui.QComboBox(self.container_setprop)
		self.selectCombo_setprop.setEnabled(True)
		self.selectCombo_setprop.setMinimumSize(QtCore.QSize(60, 0))
		self.selectCombo_setprop.setMaximumSize(QtCore.QSize(80, 16777215))
		self.selectCombo_setprop.setFocusPolicy(QtCore.Qt.NoFocus)
		self.selectCombo_setprop.setStyleSheet(_fromUtf8("font-size:8pt;"))
		self.selectCombo_setprop.setEditable(False)
		self.selectCombo_setprop.setMaxVisibleItems(20)
		self.selectCombo_setprop.setInsertPolicy(QtGui.QComboBox.InsertAtTop)
		self.selectCombo_setprop.setObjectName(_fromUtf8("selectCombo_setprop"))
		self.selectCombo_setprop.addItem(_fromUtf8(""))
		self.selectCombo_setprop.setItemText(0, _fromUtf8(""))
		self.horizontalLayout_9.addWidget(self.selectCombo_setprop)

		self.clearAssetBox_setprop = QtGui.QPushButton(self.container_setprop)
		self.clearAssetBox_setprop.setMaximumSize(QtCore.QSize(14, 14))
		self.clearAssetBox_setprop.setFocusPolicy(QtCore.Qt.NoFocus)
		self.clearAssetBox_setprop.setText(_fromUtf8(""))
		self.clearAssetBox_setprop.setIcon(icon)
		self.clearAssetBox_setprop.setFlat(True)
		self.clearAssetBox_setprop.setObjectName(_fromUtf8("clearAssetBox_setprop"))
		self.horizontalLayout_9.addWidget(self.clearAssetBox_setprop)

		self.pasteAsset_setprop = QtGui.QPushButton(self.container_setprop)
		self.pasteAsset_setprop.setMaximumSize(QtCore.QSize(14, 14))
		self.pasteAsset_setprop.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pasteAsset_setprop.setText(_fromUtf8(""))
		self.pasteAsset_setprop.setIcon(icon2)
		self.pasteAsset_setprop.setFlat(True)
		self.pasteAsset_setprop.setObjectName(_fromUtf8("pasteAsset_setprop"))
		self.horizontalLayout_9.addWidget(self.pasteAsset_setprop)
		self.verticalLayout_8.addLayout(self.horizontalLayout_9)

		self.tagEditor_setprop = CrashyAssetEditor(self.container_setprop)
		self.tagEditor_setprop.setMinimumSize(QtCore.QSize(0, 71))
		self.tagEditor_setprop.setMaximumSize(QtCore.QSize(16777215, 16777215))

		font = QtGui.QFont()
		font.setPointSize(8)
		self.tagEditor_setprop.setFont(font)
		self.tagEditor_setprop.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.tagEditor_setprop.setStyleSheet(_fromUtf8("background-color: rgb(50, 50, 50)"))
		self.tagEditor_setprop.setObjectName(_fromUtf8("tagEditor_setprop"))
		self.verticalLayout_8.addWidget(self.tagEditor_setprop)

		self.container_setext = AssetBox(self.assetSplitter2)
		self.container_setext.setObjectName(_fromUtf8("container_setext"))

		self.verticalLayout_9 = QtGui.QVBoxLayout(self.container_setext)
		self.verticalLayout_9.setContentsMargins(0, 5, 0, 0)
		self.verticalLayout_9.setObjectName(_fromUtf8("verticalLayout_9"))

		self.horizontalLayout_10 = QtGui.QHBoxLayout()
		self.horizontalLayout_10.setObjectName(_fromUtf8("horizontalLayout_10"))

		self.headerLabel_setext = QtGui.QLabel(self.container_setext)
		self.headerLabel_setext.setEnabled(True)

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(True)
		font.setWeight(75)
		self.headerLabel_setext.setFont(font)
		self.headerLabel_setext.setStyleSheet(_fromUtf8("QLabel {color: rgb(200, 200, 200)}\n"
"QLabel::disabled {color: rgb(120, 120, 120)}"))
		self.headerLabel_setext.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.headerLabel_setext.setObjectName(_fromUtf8("headerLabel_setext"))
		self.horizontalLayout_10.addWidget(self.headerLabel_setext)

		spacerItem7 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_10.addItem(spacerItem7)

		self.selectCombo_setdress = QtGui.QComboBox(self.container_setext)
		self.selectCombo_setdress.setMinimumSize(QtCore.QSize(60, 0))
		self.selectCombo_setdress.setMaximumSize(QtCore.QSize(80, 16777215))
		self.selectCombo_setdress.setFocusPolicy(QtCore.Qt.NoFocus)
		self.selectCombo_setdress.setStyleSheet(_fromUtf8("font-size:8pt;"))
		self.selectCombo_setdress.setMaxVisibleItems(50)
		self.selectCombo_setdress.setObjectName(_fromUtf8("selectCombo_setdress"))
		self.selectCombo_setdress.addItem(_fromUtf8(""))
		self.selectCombo_setdress.setItemText(0, _fromUtf8(""))
		self.horizontalLayout_10.addWidget(self.selectCombo_setdress)

		self.clearAssetBox_7 = QtGui.QPushButton(self.container_setext)
		self.clearAssetBox_7.setMaximumSize(QtCore.QSize(14, 14))
		self.clearAssetBox_7.setFocusPolicy(QtCore.Qt.NoFocus)
		self.clearAssetBox_7.setText(_fromUtf8(""))
		self.clearAssetBox_7.setIcon(icon)
		self.clearAssetBox_7.setFlat(True)
		self.clearAssetBox_7.setObjectName(_fromUtf8("clearAssetBox_7"))
		self.horizontalLayout_10.addWidget(self.clearAssetBox_7)

		self.pasteAsset_5 = QtGui.QPushButton(self.container_setext)
		self.pasteAsset_5.setMaximumSize(QtCore.QSize(14, 14))
		self.pasteAsset_5.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pasteAsset_5.setText(_fromUtf8(""))
		self.pasteAsset_5.setIcon(icon2)
		self.pasteAsset_5.setFlat(True)
		self.pasteAsset_5.setObjectName(_fromUtf8("pasteAsset_5"))
		self.horizontalLayout_10.addWidget(self.pasteAsset_5)
		self.verticalLayout_9.addLayout(self.horizontalLayout_10)

		self.tagEditor_setdress = CrashyAssetEditor(self.container_setext)
		self.tagEditor_setdress.setMinimumSize(QtCore.QSize(0, 71))
		self.tagEditor_setdress.setMaximumSize(QtCore.QSize(16777215, 16777215))

		font = QtGui.QFont()
		font.setPointSize(8)
		self.tagEditor_setdress.setFont(font)
		self.tagEditor_setdress.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.tagEditor_setdress.setStyleSheet(_fromUtf8("background-color: rgb(50, 50, 50)"))
		self.tagEditor_setdress.setObjectName(_fromUtf8("tagEditor_setdress"))
		self.verticalLayout_9.addWidget(self.tagEditor_setdress)
		self.horizontalLayout_7.addWidget(self.assetSplitter2)

		self.assetSplitter3 = QtGui.QSplitter(self.assetSplitters)
		self.assetSplitter3.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.assetSplitter3.setOrientation(QtCore.Qt.Vertical)
		self.assetSplitter3.setObjectName(_fromUtf8("assetSplitter3"))

		self.container_vfx = AssetBox(self.assetSplitter3)
		self.container_vfx.setObjectName(_fromUtf8("container_vfx"))

		self.verticalLayout_10 = QtGui.QVBoxLayout(self.container_vfx)
		self.verticalLayout_10.setContentsMargins(0, 0, 0, 5)
		self.verticalLayout_10.setObjectName(_fromUtf8("verticalLayout_10"))

		self.horizontalLayout_14 = QtGui.QHBoxLayout()
		self.horizontalLayout_14.setObjectName(_fromUtf8("horizontalLayout_14"))

		self.headerLabel_vfx = QtGui.QLabel(self.container_vfx)
		self.headerLabel_vfx.setEnabled(True)

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(True)
		font.setWeight(75)
		self.headerLabel_vfx.setFont(font)
		self.headerLabel_vfx.setStyleSheet(_fromUtf8("QLabel {color: rgb(200, 200, 200)}\n"
"QLabel::disabled {color: rgb(120, 120, 120)}"))
		self.headerLabel_vfx.setObjectName(_fromUtf8("headerLabel_vfx"))
		self.horizontalLayout_14.addWidget(self.headerLabel_vfx)

		spacerItem8 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_14.addItem(spacerItem8)

		self.selectCombo_vfx = QtGui.QComboBox(self.container_vfx)
		self.selectCombo_vfx.setMinimumSize(QtCore.QSize(60, 0))
		self.selectCombo_vfx.setMaximumSize(QtCore.QSize(80, 16777215))
		self.selectCombo_vfx.setFocusPolicy(QtCore.Qt.NoFocus)
		self.selectCombo_vfx.setStyleSheet(_fromUtf8("font-size:8pt;"))
		self.selectCombo_vfx.setMaxVisibleItems(50)
		self.selectCombo_vfx.setObjectName(_fromUtf8("selectCombo_vfx"))
		self.selectCombo_vfx.addItem(_fromUtf8(""))
		self.selectCombo_vfx.setItemText(0, _fromUtf8(""))
		self.horizontalLayout_14.addWidget(self.selectCombo_vfx)

		self.clearAssetBox_4 = QtGui.QPushButton(self.container_vfx)
		self.clearAssetBox_4.setMinimumSize(QtCore.QSize(14, 14))
		self.clearAssetBox_4.setMaximumSize(QtCore.QSize(16, 16777215))
		self.clearAssetBox_4.setFocusPolicy(QtCore.Qt.NoFocus)
		self.clearAssetBox_4.setText(_fromUtf8(""))
		self.clearAssetBox_4.setIcon(icon)
		self.clearAssetBox_4.setFlat(True)
		self.clearAssetBox_4.setObjectName(_fromUtf8("clearAssetBox_4"))
		self.horizontalLayout_14.addWidget(self.clearAssetBox_4)

		self.pasteAsset_3 = QtGui.QPushButton(self.container_vfx)
		self.pasteAsset_3.setMinimumSize(QtCore.QSize(16, 14))
		self.pasteAsset_3.setMaximumSize(QtCore.QSize(16, 16777215))
		self.pasteAsset_3.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pasteAsset_3.setText(_fromUtf8(""))
		self.pasteAsset_3.setIcon(icon2)
		self.pasteAsset_3.setFlat(True)
		self.pasteAsset_3.setObjectName(_fromUtf8("pasteAsset_3"))
		self.horizontalLayout_14.addWidget(self.pasteAsset_3)
		self.verticalLayout_10.addLayout(self.horizontalLayout_14)

		self.tagEditor_vfx = CrashyAssetEditor(self.container_vfx)
		self.tagEditor_vfx.setMinimumSize(QtCore.QSize(0, 0))
		self.tagEditor_vfx.setMaximumSize(QtCore.QSize(16777215, 16777215))

		font = QtGui.QFont()
		font.setPointSize(8)
		self.tagEditor_vfx.setFont(font)
		self.tagEditor_vfx.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.tagEditor_vfx.setStyleSheet(_fromUtf8("background-color: rgb(50, 50, 50)"))
		self.tagEditor_vfx.setObjectName(_fromUtf8("tagEditor_vfx"))
		self.verticalLayout_10.addWidget(self.tagEditor_vfx)

		self.container_element = AssetBox(self.container_vfx)
		self.container_element.setObjectName(_fromUtf8("container_element"))

		self.verticalLayout_22 = QtGui.QVBoxLayout(self.container_element)
		self.verticalLayout_22.setContentsMargins(0, 5, 0, 0)
		self.verticalLayout_22.setObjectName(_fromUtf8("verticalLayout_22"))

		self.horizontalLayout_29 = QtGui.QHBoxLayout()
		self.horizontalLayout_29.setObjectName(_fromUtf8("horizontalLayout_29"))

		self.headerLabel_setext_2 = QtGui.QLabel(self.container_element)
		self.headerLabel_setext_2.setEnabled(True)

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(True)
		font.setWeight(75)
		self.headerLabel_setext_2.setFont(font)
		self.headerLabel_setext_2.setStyleSheet(_fromUtf8("QLabel {color: rgb(200, 200, 200)}\n"
"QLabel::disabled {color: rgb(120, 120, 120)}"))
		self.headerLabel_setext_2.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.headerLabel_setext_2.setObjectName(_fromUtf8("headerLabel_setext_2"))
		self.horizontalLayout_29.addWidget(self.headerLabel_setext_2)

		spacerItem9 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_29.addItem(spacerItem9)

		self.selectCombo_element = QtGui.QComboBox(self.container_element)
		self.selectCombo_element.setMinimumSize(QtCore.QSize(60, 0))
		self.selectCombo_element.setMaximumSize(QtCore.QSize(80, 16777215))
		self.selectCombo_element.setFocusPolicy(QtCore.Qt.NoFocus)
		self.selectCombo_element.setStyleSheet(_fromUtf8("font-size:8pt;"))
		self.selectCombo_element.setMaxVisibleItems(50)
		self.selectCombo_element.setObjectName(_fromUtf8("selectCombo_element"))
		self.selectCombo_element.addItem(_fromUtf8(""))
		self.selectCombo_element.setItemText(0, _fromUtf8(""))
		self.horizontalLayout_29.addWidget(self.selectCombo_element)

		self.clearAssetBox_8 = QtGui.QPushButton(self.container_element)
		self.clearAssetBox_8.setMaximumSize(QtCore.QSize(14, 14))
		self.clearAssetBox_8.setFocusPolicy(QtCore.Qt.NoFocus)
		self.clearAssetBox_8.setText(_fromUtf8(""))
		self.clearAssetBox_8.setIcon(icon)
		self.clearAssetBox_8.setFlat(True)
		self.clearAssetBox_8.setObjectName(_fromUtf8("clearAssetBox_8"))
		self.horizontalLayout_29.addWidget(self.clearAssetBox_8)

		self.pasteAsset_8 = QtGui.QPushButton(self.container_element)
		self.pasteAsset_8.setMaximumSize(QtCore.QSize(14, 14))
		self.pasteAsset_8.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pasteAsset_8.setText(_fromUtf8(""))
		self.pasteAsset_8.setIcon(icon2)
		self.pasteAsset_8.setFlat(True)
		self.pasteAsset_8.setObjectName(_fromUtf8("pasteAsset_8"))
		self.horizontalLayout_29.addWidget(self.pasteAsset_8)
		self.verticalLayout_22.addLayout(self.horizontalLayout_29)

		self.tagEditor_element = CrashyAssetEditor(self.container_element)
		self.tagEditor_element.setMinimumSize(QtCore.QSize(0, 71))
		self.tagEditor_element.setMaximumSize(QtCore.QSize(16777215, 16777215))

		font = QtGui.QFont()
		font.setPointSize(8)
		self.tagEditor_element.setFont(font)
		self.tagEditor_element.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.tagEditor_element.setStyleSheet(_fromUtf8("background-color: rgb(50, 50, 50)"))
		self.tagEditor_element.setObjectName(_fromUtf8("tagEditor_element"))
		self.verticalLayout_22.addWidget(self.tagEditor_element)
		self.verticalLayout_10.addWidget(self.container_element)

		self.container_vehicle = AssetBox(self.assetSplitter3)
		self.container_vehicle.setObjectName(_fromUtf8("container_vehicle"))

		self.verticalLayout_16 = QtGui.QVBoxLayout(self.container_vehicle)
		self.verticalLayout_16.setContentsMargins(0, 5, 0, 0)
		self.verticalLayout_16.setObjectName(_fromUtf8("verticalLayout_16"))

		self.horizontalLayout_17 = QtGui.QHBoxLayout()
		self.horizontalLayout_17.setObjectName(_fromUtf8("horizontalLayout_17"))

		self.headerLabel_vehicle = QtGui.QLabel(self.container_vehicle)
		self.headerLabel_vehicle.setEnabled(True)

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(True)
		font.setWeight(75)
		self.headerLabel_vehicle.setFont(font)
		self.headerLabel_vehicle.setStyleSheet(_fromUtf8("QLabel {color: rgb(200, 200, 200)}\n"
"QLabel::disabled {color: rgb(120, 120, 120)}"))
		self.headerLabel_vehicle.setObjectName(_fromUtf8("headerLabel_vehicle"))
		self.horizontalLayout_17.addWidget(self.headerLabel_vehicle)

		spacerItem10 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_17.addItem(spacerItem10)

		self.selectCombo_vehicle = QtGui.QComboBox(self.container_vehicle)
		self.selectCombo_vehicle.setMinimumSize(QtCore.QSize(60, 0))
		self.selectCombo_vehicle.setMaximumSize(QtCore.QSize(80, 16777215))
		self.selectCombo_vehicle.setFocusPolicy(QtCore.Qt.NoFocus)
		self.selectCombo_vehicle.setStyleSheet(_fromUtf8("font-size:8pt;"))
		self.selectCombo_vehicle.setMaxVisibleItems(50)
		self.selectCombo_vehicle.setObjectName(_fromUtf8("selectCombo_vehicle"))
		self.selectCombo_vehicle.addItem(_fromUtf8(""))
		self.selectCombo_vehicle.setItemText(0, _fromUtf8(""))
		self.horizontalLayout_17.addWidget(self.selectCombo_vehicle)

		self.clearAssetBox_1 = QtGui.QPushButton(self.container_vehicle)
		self.clearAssetBox_1.setMinimumSize(QtCore.QSize(14, 14))
		self.clearAssetBox_1.setMaximumSize(QtCore.QSize(16, 16777215))
		self.clearAssetBox_1.setFocusPolicy(QtCore.Qt.NoFocus)
		self.clearAssetBox_1.setText(_fromUtf8(""))
		self.clearAssetBox_1.setIcon(icon)
		self.clearAssetBox_1.setFlat(True)
		self.clearAssetBox_1.setObjectName(_fromUtf8("clearAssetBox_1"))
		self.horizontalLayout_17.addWidget(self.clearAssetBox_1)

		self.pasteAsset_6 = QtGui.QPushButton(self.container_vehicle)
		self.pasteAsset_6.setMinimumSize(QtCore.QSize(16, 14))
		self.pasteAsset_6.setMaximumSize(QtCore.QSize(16, 16777215))
		self.pasteAsset_6.setFocusPolicy(QtCore.Qt.NoFocus)
		self.pasteAsset_6.setText(_fromUtf8(""))
		self.pasteAsset_6.setIcon(icon2)
		self.pasteAsset_6.setFlat(True)
		self.pasteAsset_6.setObjectName(_fromUtf8("pasteAsset_6"))
		self.horizontalLayout_17.addWidget(self.pasteAsset_6)
		self.verticalLayout_16.addLayout(self.horizontalLayout_17)

		self.tagEditor_vehicle = CrashyAssetEditor(self.container_vehicle)
		self.tagEditor_vehicle.setMinimumSize(QtCore.QSize(0, 40))
		self.tagEditor_vehicle.setMaximumSize(QtCore.QSize(16777215, 50))

		font = QtGui.QFont()
		font.setPointSize(8)
		self.tagEditor_vehicle.setFont(font)
		self.tagEditor_vehicle.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.tagEditor_vehicle.setStyleSheet(_fromUtf8("background-color: rgb(50, 50, 50)"))
		self.tagEditor_vehicle.setObjectName(_fromUtf8("tagEditor_vehicle"))
		self.verticalLayout_16.addWidget(self.tagEditor_vehicle)
		self.horizontalLayout_7.addWidget(self.assetSplitter3)
		self.horizontalLayout_7_noItsVertical.addWidget(self.assetSplitters)

		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/shotgun/entities/icon_Asset.png")), QtGui.QIcon.Normal, QtGui.QIcon.On)
		self.tabWidget.addTab(self.assetTab, icon4, _fromUtf8(""))

		self.Shoot = QtGui.QWidget()
		self.Shoot.setObjectName(_fromUtf8("Shoot"))

		self.horizontalLayout_28 = QtGui.QHBoxLayout(self.Shoot)
		self.horizontalLayout_28.setObjectName(_fromUtf8("horizontalLayout_28"))

		self.verticalLayout_27 = QtGui.QVBoxLayout()
		self.verticalLayout_27.setObjectName(_fromUtf8("verticalLayout_27"))

		self.box_camera = QtGui.QFrame(self.Shoot)
		self.box_camera.setMinimumSize(QtCore.QSize(300, 0))
		self.box_camera.setMaximumSize(QtCore.QSize(300, 16777215))
		self.box_camera.setStyleSheet(_fromUtf8("background-color: rgb(60, 60, 60);"))
		self.box_camera.setFrameShape(QtGui.QFrame.StyledPanel)
		self.box_camera.setFrameShadow(QtGui.QFrame.Plain)
		self.box_camera.setObjectName(_fromUtf8("box_camera"))

		self.verticalLayout_17 = QtGui.QVBoxLayout(self.box_camera)
		self.verticalLayout_17.setContentsMargins(7, 4, -1, -1)
		self.verticalLayout_17.setObjectName(_fromUtf8("verticalLayout_17"))

		self.horizontalLayout_18 = QtGui.QHBoxLayout()
		self.horizontalLayout_18.setObjectName(_fromUtf8("horizontalLayout_18"))

		self.label_3 = QtGui.QLabel(self.box_camera)

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(True)
		font.setWeight(75)
		self.label_3.setFont(font)
		self.label_3.setStyleSheet(_fromUtf8("QLabel {color: rgb(200, 200, 200)}\n"
"QLabel::disabled {color: rgb(120, 120, 120)}"))
		self.label_3.setObjectName(_fromUtf8("label_3"))
		self.horizontalLayout_18.addWidget(self.label_3)

		spacerItem11 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_18.addItem(spacerItem11)

		self.button_loadShotGroup = QtGui.QPushButton(self.box_camera)
		self.button_loadShotGroup.setMaximumSize(QtCore.QSize(20, 16777215))
		self.button_loadShotGroup.setFocusPolicy(QtCore.Qt.NoFocus)

		icon5 = QtGui.QIcon()
		icon5.addPixmap(QtGui.QPixmap(_fromUtf8("../../icons/icons/arrow/thin_right_8.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_loadShotGroup.setIcon(icon5)
		self.button_loadShotGroup.setFlat(True)
		self.button_loadShotGroup.setObjectName(_fromUtf8("button_loadShotGroup"))
		self.horizontalLayout_18.addWidget(self.button_loadShotGroup)
		self.verticalLayout_17.addLayout(self.horizontalLayout_18)

		self.horizontalLayout_19 = QtGui.QHBoxLayout()
		self.horizontalLayout_19.setSpacing(7)
		self.horizontalLayout_19.setObjectName(_fromUtf8("horizontalLayout_19"))

		self.shot_group_label = QtGui.QLabel(self.box_camera)
		self.shot_group_label.setMinimumSize(QtCore.QSize(36, 0))

		font = QtGui.QFont()
		font.setPointSize(9)
		font.setBold(True)
		font.setWeight(75)
		self.shot_group_label.setFont(font)
		self.shot_group_label.setStyleSheet(_fromUtf8("font-size:9pt; font-weight:bold"))
		self.shot_group_label.setObjectName(_fromUtf8("shot_group_label"))
		self.horizontalLayout_19.addWidget(self.shot_group_label)

		self.shot_group = QtGui.QLineEdit(self.box_camera)
		self.shot_group.setMinimumSize(QtCore.QSize(0, 0))
		self.shot_group.setMaximumSize(QtCore.QSize(195, 16777215))

		font = QtGui.QFont()
		font.setPointSize(8)
		self.shot_group.setFont(font)
		self.shot_group.setFocusPolicy(QtCore.Qt.NoFocus)
		self.shot_group.setStyleSheet(_fromUtf8("background-color: rgb(50, 50, 50);font-size:8pt;"))
		self.shot_group.setText(_fromUtf8(""))
		self.shot_group.setFrame(True)
		self.shot_group.setReadOnly(True)
		self.shot_group.setObjectName(_fromUtf8("shot_group"))
		self.horizontalLayout_19.addWidget(self.shot_group)

		self.shotGroupButtons_widget = QtGui.QWidget(self.box_camera)
		self.shotGroupButtons_widget.setMinimumSize(QtCore.QSize(0, 0))
		self.shotGroupButtons_widget.setMaximumSize(QtCore.QSize(30, 16777215))
		self.shotGroupButtons_widget.setObjectName(_fromUtf8("shotGroupButtons_widget"))

		self.horizontalLayout_20 = QtGui.QHBoxLayout(self.shotGroupButtons_widget)
		self.horizontalLayout_20.setMargin(0)
		self.horizontalLayout_20.setSpacing(0)
		self.horizontalLayout_20.setObjectName(_fromUtf8("horizontalLayout_20"))

		self.button_showShotGroup = QtGui.QPushButton(self.shotGroupButtons_widget)
		self.button_showShotGroup.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.button_showShotGroup.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_showShotGroup.setText(_fromUtf8(""))

		icon6 = QtGui.QIcon()
		icon6.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/icons/actions/edit_document.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_showShotGroup.setIcon(icon6)
		self.button_showShotGroup.setFlat(True)
		self.button_showShotGroup.setObjectName(_fromUtf8("button_showShotGroup"))
		self.horizontalLayout_20.addWidget(self.button_showShotGroup)
		self.horizontalLayout_19.addWidget(self.shotGroupButtons_widget)
		self.verticalLayout_17.addLayout(self.horizontalLayout_19)

		self.line = QtGui.QFrame(self.box_camera)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))
		self.verticalLayout_17.addWidget(self.line)

		self.horizontalLayout_13 = QtGui.QHBoxLayout()
		self.horizontalLayout_13.setObjectName(_fromUtf8("horizontalLayout_13"))

		self.verticalLayout_18 = QtGui.QVBoxLayout()
		self.verticalLayout_18.setObjectName(_fromUtf8("verticalLayout_18"))

		self.focalLengthLabel_4 = QtGui.QLabel(self.box_camera)

		font = QtGui.QFont()
		font.setPointSize(9)
		font.setBold(True)
		font.setWeight(75)
		self.focalLengthLabel_4.setFont(font)
		self.focalLengthLabel_4.setStyleSheet(_fromUtf8("font-size:9pt; font-weight:bold"))
		self.focalLengthLabel_4.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.focalLengthLabel_4.setObjectName(_fromUtf8("focalLengthLabel_4"))
		self.verticalLayout_18.addWidget(self.focalLengthLabel_4)

		self.f_time_of_day = ComboBox(self.box_camera)

		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_time_of_day.setFont(font)
		self.f_time_of_day.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.f_time_of_day.setStyleSheet(_fromUtf8("background-color: rgb(50, 50, 50);font-size:9pt;"))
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
		self.verticalLayout_18.addWidget(self.f_time_of_day)

		self.label_15 = QtGui.QLabel(self.box_camera)

		font = QtGui.QFont()
		font.setPointSize(9)
		font.setBold(True)
		font.setWeight(75)
		self.label_15.setFont(font)
		self.label_15.setStyleSheet(_fromUtf8("font-size:9pt; font-weight:bold"))
		self.label_15.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.label_15.setObjectName(_fromUtf8("label_15"))
		self.verticalLayout_18.addWidget(self.label_15)

		self.f_sm_camera = CompletionTextEdit(self.box_camera)

		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_sm_camera.setFont(font)
		self.f_sm_camera.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_camera.setStyleSheet(_fromUtf8("background-color: rgb(50, 50, 50);"))
		self.f_sm_camera.setTabChangesFocus(True)
		self.f_sm_camera.setObjectName(_fromUtf8("f_sm_camera"))
		self.verticalLayout_18.addWidget(self.f_sm_camera)
		self.horizontalLayout_13.addLayout(self.verticalLayout_18)

		self.verticalLayout_20 = QtGui.QVBoxLayout()
		self.verticalLayout_20.setObjectName(_fromUtf8("verticalLayout_20"))

		self.label_17 = QtGui.QLabel(self.box_camera)

		font = QtGui.QFont()
		font.setPointSize(9)
		font.setBold(True)
		font.setWeight(75)
		self.label_17.setFont(font)
		self.label_17.setStyleSheet(_fromUtf8("font-size:9pt; font-weight:bold"))
		self.label_17.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.label_17.setObjectName(_fromUtf8("label_17"))
		self.verticalLayout_20.addWidget(self.label_17)

		self.f_sm_moco = QtGui.QComboBox(self.box_camera)
		self.f_sm_moco.setStyleSheet(_fromUtf8("QComboBox {\n"
"    background-color: rgb(75, 75, 75);\n"
"    border-style: solid;\n"
"    border: 1px solid rgb(55, 55, 55);\n"
"    border-radius: 2px;\n"
"    padding: 1px;\n"
"    padding-left: 4px;\n"
"}\n"
"\n"
"QComboBox:disabled {\n"
"    background-color: rgb(60,60,60);\n"
"    border: 1px solid rgb(60, 60, 60);\n"
"}\n"
"\n"
"QComboBox:hover{\n"
"    border: 1px solid #148CD2;\n"
"}\n"
"\n"
"QComboBox:on {\n"
"    background-color: rgb(85, 85, 85);\n"
"}\n"
"QComboBox::drop-down {\n"
"    subcontrol-origin: padding;\n"
"    subcontrol-position: top right;\n"
"    width: 15px;\n"
"    border-left: 1px solid rgb(55, 55, 55);\n"
"    border-top-right-radius: 3px;\n"
"    border-bottom-right-radius: 3px;\n"
"}\n"
"\n"
"QComboBox::drop-down:disabled {\n"
"    border-left: 1px solid rgb(45,45,45);\n"
"}\n"
"\n"
"QComboBox::down-arrow:disabled {\n"
"    image: url(:/qss_icons/rc/down_arrow_disabled.png);\n"
"}\n"
"\n"
"QComboBox::down-arrow:on,\n"
"QComboBox::down-arrow:hover,\n"
"QComboBox::down-arrow:focus {\n"
"    image: url(:/qss_icons/rc/down_arrow.png);\n"
"}"))
		self.f_sm_moco.setEditable(False)
		self.f_sm_moco.setObjectName(_fromUtf8("f_sm_moco"))
		self.f_sm_moco.addItem(_fromUtf8(""))
		self.f_sm_moco.setItemText(0, _fromUtf8(""))
		self.f_sm_moco.addItem(_fromUtf8(""))
		self.f_sm_moco.addItem(_fromUtf8(""))
		self.f_sm_moco.addItem(_fromUtf8(""))
		self.f_sm_moco.addItem(_fromUtf8(""))
		self.verticalLayout_20.addWidget(self.f_sm_moco)

		self.label_16 = QtGui.QLabel(self.box_camera)

		font = QtGui.QFont()
		font.setPointSize(9)
		font.setBold(True)
		font.setWeight(75)
		self.label_16.setFont(font)
		self.label_16.setStyleSheet(_fromUtf8("font-size:9pt; font-weight:bold"))
		self.label_16.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.label_16.setObjectName(_fromUtf8("label_16"))
		self.verticalLayout_20.addWidget(self.label_16)

		self.f_sm_framing = QtGui.QComboBox(self.box_camera)
		self.f_sm_framing.setStyleSheet(_fromUtf8("QComboBox {\n"
"    background-color: rgb(75, 75, 75);\n"
"    border-style: solid;\n"
"    border: 1px solid rgb(55, 55, 55);\n"
"    border-radius: 2px;\n"
"    padding: 1px;\n"
"    padding-left: 4px;\n"
"}\n"
"\n"
"QComboBox:disabled {\n"
"    background-color: rgb(60,60,60);\n"
"    border: 1px solid rgb(60, 60, 60);\n"
"}\n"
"\n"
"QComboBox:hover{\n"
"    border: 1px solid #148CD2;\n"
"}\n"
"\n"
"QComboBox:on {\n"
"    background-color: rgb(85, 85, 85);\n"
"}\n"
"QComboBox::drop-down {\n"
"    subcontrol-origin: padding;\n"
"    subcontrol-position: top right;\n"
"    width: 15px;\n"
"    border-left: 1px solid rgb(55, 55, 55);\n"
"    border-top-right-radius: 3px;\n"
"    border-bottom-right-radius: 3px;\n"
"}\n"
"\n"
"QComboBox::drop-down:disabled {\n"
"    border-left: 1px solid rgb(45,45,45);\n"
"}\n"
"\n"
"QComboBox::down-arrow:disabled {\n"
"    image: url(:/qss_icons/rc/down_arrow_disabled.png);\n"
"}\n"
"\n"
"QComboBox::down-arrow:on,\n"
"QComboBox::down-arrow:hover,\n"
"QComboBox::down-arrow:focus {\n"
"    image: url(:/qss_icons/rc/down_arrow.png);\n"
"}"))
		self.f_sm_framing.setEditable(False)
		self.f_sm_framing.setObjectName(_fromUtf8("f_sm_framing"))
		self.f_sm_framing.addItem(_fromUtf8(""))
		self.f_sm_framing.setItemText(0, _fromUtf8(""))
		self.f_sm_framing.addItem(_fromUtf8(""))
		self.f_sm_framing.addItem(_fromUtf8(""))
		self.f_sm_framing.addItem(_fromUtf8(""))
		self.f_sm_framing.addItem(_fromUtf8(""))
		self.f_sm_framing.addItem(_fromUtf8(""))
		self.f_sm_framing.addItem(_fromUtf8(""))
		self.f_sm_framing.addItem(_fromUtf8(""))
		self.verticalLayout_20.addWidget(self.f_sm_framing)

		self.f_sm_focuspull = QtGui.QCheckBox(self.box_camera)
		self.f_sm_focuspull.setObjectName(_fromUtf8("f_sm_focuspull"))
		self.verticalLayout_20.addWidget(self.f_sm_focuspull)

		self.label_12 = QtGui.QLabel(self.box_camera)
		self.label_12.setEnabled(False)

		font = QtGui.QFont()
		font.setPointSize(9)
		font.setBold(True)
		font.setWeight(75)
		self.label_12.setFont(font)
		self.label_12.setStyleSheet(_fromUtf8("font-size:9pt; font-weight:bold"))
		self.label_12.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.label_12.setObjectName(_fromUtf8("label_12"))
		self.verticalLayout_20.addWidget(self.label_12)

		self.f_sm_mocoXXXX = CompletionTextEdit(self.box_camera)
		self.f_sm_mocoXXXX.setEnabled(False)

		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_sm_mocoXXXX.setFont(font)
		self.f_sm_mocoXXXX.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_mocoXXXX.setStyleSheet(_fromUtf8("background-color: rgb(50, 50, 50);"))
		self.f_sm_mocoXXXX.setTabChangesFocus(True)
		self.f_sm_mocoXXXX.setObjectName(_fromUtf8("f_sm_mocoXXXX"))
		self.verticalLayout_20.addWidget(self.f_sm_mocoXXXX)
		self.horizontalLayout_13.addLayout(self.verticalLayout_20)
		self.verticalLayout_17.addLayout(self.horizontalLayout_13)
		self.verticalLayout_27.addWidget(self.box_camera)
		self.horizontalLayout_28.addLayout(self.verticalLayout_27)

		spacerItem12 = QtGui.QSpacerItem(298, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_28.addItem(spacerItem12)

		icon7 = QtGui.QIcon()
		icon7.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/icons/film/camera_negative.png")), QtGui.QIcon.Normal, QtGui.QIcon.On)
		self.tabWidget.addTab(self.Shoot, icon7, _fromUtf8(""))

		self.Post = QtGui.QWidget()
		self.Post.setObjectName(_fromUtf8("Post"))

		self.horizontalLayout_15 = QtGui.QHBoxLayout(self.Post)
		self.horizontalLayout_15.setObjectName(_fromUtf8("horizontalLayout_15"))

		self.verticalLayout_30 = QtGui.QVBoxLayout()
		self.verticalLayout_30.setObjectName(_fromUtf8("verticalLayout_30"))

		self.box_post = QtGui.QFrame(self.Post)
		self.box_post.setEnabled(True)
		self.box_post.setStyleSheet(_fromUtf8(""))
		self.box_post.setFrameShape(QtGui.QFrame.StyledPanel)
		self.box_post.setFrameShadow(QtGui.QFrame.Plain)
		self.box_post.setObjectName(_fromUtf8("box_post"))

		self.verticalLayout_24 = QtGui.QVBoxLayout(self.box_post)
		self.verticalLayout_24.setContentsMargins(-1, 4, -1, -1)
		self.verticalLayout_24.setObjectName(_fromUtf8("verticalLayout_24"))

		self.horizontalLayout_24 = QtGui.QHBoxLayout()
		self.horizontalLayout_24.setObjectName(_fromUtf8("horizontalLayout_24"))

		self.label_14 = QtGui.QLabel(self.box_post)

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(True)
		font.setWeight(75)
		self.label_14.setFont(font)
		self.label_14.setStyleSheet(_fromUtf8("QLabel {color: rgb(200, 200, 200)}\n"
"QLabel::disabled {color: rgb(120, 120, 120)}"))
		self.label_14.setObjectName(_fromUtf8("label_14"))
		self.horizontalLayout_24.addWidget(self.label_14)

		spacerItem13 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_24.addItem(spacerItem13)
		self.verticalLayout_24.addLayout(self.horizontalLayout_24)

		self.horizontalLayout_27 = QtGui.QHBoxLayout()
		self.horizontalLayout_27.setObjectName(_fromUtf8("horizontalLayout_27"))

		self.verticalLayout_25 = QtGui.QVBoxLayout()
		self.verticalLayout_25.setObjectName(_fromUtf8("verticalLayout_25"))

		self.f_vfx_chromakey = QtGui.QCheckBox(self.box_post)
		self.f_vfx_chromakey.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_chromakey.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_chromakey.setObjectName(_fromUtf8("f_vfx_chromakey"))
		self.verticalLayout_25.addWidget(self.f_vfx_chromakey)

		self.f_vfx_setextension = QtGui.QCheckBox(self.box_post)
		self.f_vfx_setextension.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_setextension.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_setextension.setObjectName(_fromUtf8("f_vfx_setextension"))
		self.verticalLayout_25.addWidget(self.f_vfx_setextension)

		self.f_vfx_rigremoval = QtGui.QCheckBox(self.box_post)
		self.f_vfx_rigremoval.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_rigremoval.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_rigremoval.setObjectName(_fromUtf8("f_vfx_rigremoval"))
		self.verticalLayout_25.addWidget(self.f_vfx_rigremoval)

		spacerItem14 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_25.addItem(spacerItem14)
		self.horizontalLayout_27.addLayout(self.verticalLayout_25)

		self.verticalLayout_26 = QtGui.QVBoxLayout()
		self.verticalLayout_26.setObjectName(_fromUtf8("verticalLayout_26"))

		self.f_vfx_roto = QtGui.QCheckBox(self.box_post)
		self.f_vfx_roto.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_roto.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_roto.setObjectName(_fromUtf8("f_vfx_roto"))
		self.verticalLayout_26.addWidget(self.f_vfx_roto)

		self.f_vfx_tracking = QtGui.QCheckBox(self.box_post)
		self.f_vfx_tracking.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_tracking.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_tracking.setObjectName(_fromUtf8("f_vfx_tracking"))
		self.verticalLayout_26.addWidget(self.f_vfx_tracking)

		self.f_vfx_mattepainting = QtGui.QCheckBox(self.box_post)
		self.f_vfx_mattepainting.setEnabled(True)
		self.f_vfx_mattepainting.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_mattepainting.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_mattepainting.setObjectName(_fromUtf8("f_vfx_mattepainting"))
		self.verticalLayout_26.addWidget(self.f_vfx_mattepainting)

		spacerItem15 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_26.addItem(spacerItem15)
		self.horizontalLayout_27.addLayout(self.verticalLayout_26)

		self.verticalLayout_28 = QtGui.QVBoxLayout()
		self.verticalLayout_28.setObjectName(_fromUtf8("verticalLayout_28"))

		self.f_vfx_deflicker = QtGui.QCheckBox(self.box_post)
		self.f_vfx_deflicker.setEnabled(False)
		self.f_vfx_deflicker.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_deflicker.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_deflicker.setObjectName(_fromUtf8("f_vfx_deflicker"))
		self.verticalLayout_28.addWidget(self.f_vfx_deflicker)

		self.f_vfx_5k = QtGui.QCheckBox(self.box_post)
		self.f_vfx_5k.setEnabled(False)
		self.f_vfx_5k.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_5k.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_5k.setObjectName(_fromUtf8("f_vfx_5k"))
		self.verticalLayout_28.addWidget(self.f_vfx_5k)

		self.f_vfx_cg = QtGui.QCheckBox(self.box_post)
		self.f_vfx_cg.setEnabled(False)
		self.f_vfx_cg.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_cg.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_cg.setObjectName(_fromUtf8("f_vfx_cg"))
		self.verticalLayout_28.addWidget(self.f_vfx_cg)

		spacerItem16 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_28.addItem(spacerItem16)
		self.horizontalLayout_27.addLayout(self.verticalLayout_28)

		self.verticalLayout_29 = QtGui.QVBoxLayout()
		self.verticalLayout_29.setObjectName(_fromUtf8("verticalLayout_29"))

		self.f_vfx_comp = QtGui.QCheckBox(self.box_post)
		self.f_vfx_comp.setEnabled(False)
		self.f_vfx_comp.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_comp.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_comp.setObjectName(_fromUtf8("f_vfx_comp"))
		self.verticalLayout_29.addWidget(self.f_vfx_comp)

		self.f_vfx_backdrop = QtGui.QCheckBox(self.box_post)
		self.f_vfx_backdrop.setEnabled(False)
		self.f_vfx_backdrop.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_backdrop.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_backdrop.setObjectName(_fromUtf8("f_vfx_backdrop"))
		self.verticalLayout_29.addWidget(self.f_vfx_backdrop)

		self.f_vfx_prep = QtGui.QCheckBox(self.box_post)
		self.f_vfx_prep.setEnabled(False)
		self.f_vfx_prep.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_prep.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_prep.setObjectName(_fromUtf8("f_vfx_prep"))
		self.verticalLayout_29.addWidget(self.f_vfx_prep)

		spacerItem17 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_29.addItem(spacerItem17)
		self.horizontalLayout_27.addLayout(self.verticalLayout_29)

		spacerItem18 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_27.addItem(spacerItem18)
		self.verticalLayout_24.addLayout(self.horizontalLayout_27)

		self.f_sm_mattepaint = ComboBox(self.box_post)

		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_sm_mattepaint.setFont(font)
		self.f_sm_mattepaint.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.f_sm_mattepaint.setStyleSheet(_fromUtf8(""))
		self.f_sm_mattepaint.setEditable(True)
		self.f_sm_mattepaint.setSizeAdjustPolicy(QtGui.QComboBox.AdjustToMinimumContentsLength)
		self.f_sm_mattepaint.setObjectName(_fromUtf8("f_sm_mattepaint"))
		self.f_sm_mattepaint.addItem(_fromUtf8(""))
		self.f_sm_mattepaint.setItemText(0, _fromUtf8(""))
		self.f_sm_mattepaint.addItem(_fromUtf8(""))
		self.f_sm_mattepaint.addItem(_fromUtf8(""))
		self.f_sm_mattepaint.addItem(_fromUtf8(""))
		self.verticalLayout_24.addWidget(self.f_sm_mattepaint)

		self.f_sm_vfx = CompletionTextEdit(self.box_post)

		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_sm_vfx.setFont(font)
		self.f_sm_vfx.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_vfx.setStyleSheet(_fromUtf8(""))
		self.f_sm_vfx.setTabChangesFocus(True)
		self.f_sm_vfx.setObjectName(_fromUtf8("f_sm_vfx"))
		self.verticalLayout_24.addWidget(self.f_sm_vfx)
		self.verticalLayout_30.addWidget(self.box_post)

		spacerItem19 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_30.addItem(spacerItem19)
		self.horizontalLayout_15.addLayout(self.verticalLayout_30)

		spacerItem20 = QtGui.QSpacerItem(252, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_15.addItem(spacerItem20)

		icon8 = QtGui.QIcon()
		icon8.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/icons/tasks/comp_12.png")), QtGui.QIcon.Normal, QtGui.QIcon.On)
		self.tabWidget.addTab(self.Post, icon8, _fromUtf8(""))
		self.verticalLayout_4.addWidget(self.splitter_4)
		self.scrollArea.setWidget(self.scrollAreaWidgetContents)
		self.verticalLayout_12.addWidget(self.scrollArea)

		self.shotList_scrollArea = QtGui.QScrollArea(self.mainSplitter)
		self.shotList_scrollArea.setFocusPolicy(QtCore.Qt.NoFocus)
		self.shotList_scrollArea.setFrameShape(QtGui.QFrame.Panel)
		self.shotList_scrollArea.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.shotList_scrollArea.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.shotList_scrollArea.setWidgetResizable(True)
		self.shotList_scrollArea.setObjectName(_fromUtf8("shotList_scrollArea"))

		self.shotList_scrollArea_2 = QtGui.QWidget()
		self.shotList_scrollArea_2.setGeometry(QtCore.QRect(0, 0, 246, 725))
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

		spacerItem21 = QtGui.QSpacerItem(469, 19, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem21)

		self.fontSizeButton = QtGui.QPushButton(self.shotList_header)
		self.fontSizeButton.setMinimumSize(QtCore.QSize(16, 0))
		self.fontSizeButton.setMaximumSize(QtCore.QSize(20, 20))
		self.fontSizeButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.fontSizeButton.setStyleSheet(_fromUtf8("QPushButton::menu-indicator {\n"
"    right:97px;\n"
"}"))
		self.fontSizeButton.setText(_fromUtf8(""))

		icon9 = QtGui.QIcon()
		icon9.addPixmap(QtGui.QPixmap(_fromUtf8(":/icons/view/fontsize.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.fontSizeButton.setIcon(icon9)
		self.fontSizeButton.setCheckable(False)
		self.fontSizeButton.setFlat(True)
		self.fontSizeButton.setObjectName(_fromUtf8("fontSizeButton"))
		self.horizontalLayout.addWidget(self.fontSizeButton)

		self.helpButton = QtGui.QPushButton(self.shotList_header)
		self.helpButton.setMinimumSize(QtCore.QSize(16, 0))
		self.helpButton.setMaximumSize(QtCore.QSize(28, 20))
		self.helpButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.helpButton.setText(_fromUtf8(""))

		icon10 = QtGui.QIcon()
		icon10.addPixmap(QtGui.QPixmap(_fromUtf8(":/icons/help.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		icon10.addPixmap(QtGui.QPixmap(_fromUtf8(PACKAGE_ROOT+"/iconsicons/kukmerke.png")), QtGui.QIcon.Normal, QtGui.QIcon.On)
		self.helpButton.setIcon(icon10)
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

		icon11 = QtGui.QIcon()
		icon11.addPixmap(QtGui.QPixmap(_fromUtf8("../../icons/icons/film/camera_negative.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_create_take.setIcon(icon11)
		self.button_create_take.setObjectName(_fromUtf8("button_create_take"))
		self.horizontalLayout.addWidget(self.button_create_take)
		self.verticalLayout_5.addWidget(self.shotList_header)

		self.previewSplitter = StatefulSplitter(self.mainFrame_shotList)
		self.previewSplitter.setOrientation(QtCore.Qt.Vertical)
		self.previewSplitter.setObjectName(_fromUtf8("previewSplitter"))

		self.layoutWidget1 = QtGui.QWidget(self.previewSplitter)
		self.layoutWidget1.setObjectName(_fromUtf8("layoutWidget1"))

		self.BOTTOM_SHITBANG = QtGui.QVBoxLayout(self.layoutWidget1)
		self.BOTTOM_SHITBANG.setObjectName(_fromUtf8("BOTTOM_SHITBANG"))

		self.placeholder_shot_tab = QtGui.QLabel(self.layoutWidget1)
		self.placeholder_shot_tab.setObjectName(_fromUtf8("placeholder_shot_tab"))
		self.BOTTOM_SHITBANG.addWidget(self.placeholder_shot_tab)

		self.f_id = QtGui.QLineEdit(self.layoutWidget1)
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

		spacerItem22 = QtGui.QSpacerItem(209, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_5.addItem(spacerItem22)

		self.verticalLayout_7 = QtGui.QVBoxLayout()
		self.verticalLayout_7.setObjectName(_fromUtf8("verticalLayout_7"))

		spacerItem23 = QtGui.QSpacerItem(0, 7, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.verticalLayout_7.addItem(spacerItem23)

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

		spacerItem24 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_11.addItem(spacerItem24)
		self.verticalLayout_15.addLayout(self.horizontalLayout_11)
		self.verticalLayout_5.addWidget(self.stupidStuff)
		self.horizontalLayout_8.addWidget(self.mainFrame_shotList)
		self.shotList_scrollArea.setWidget(self.shotList_scrollArea_2)
		self.verticalLayout_21.addWidget(self.mainSplitter)

		self.actionSetFocus_anim = QtGui.QAction(Form)
		self.actionSetFocus_anim.setObjectName(_fromUtf8("actionSetFocus_anim"))

		self.retranslateUi(Form)
		self.tabWidget.setCurrentIndex(0)
		self.selectCombo_set.setCurrentIndex(0)
		self.selectCombo_setprop.setCurrentIndex(0)
		self.f_time_of_day.setCurrentIndex(0)
		QtCore.QObject.connect(self.singleShot, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.box_notes.setEnabled)
		QtCore.QObject.connect(self.singleShot, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.box_animation.setEnabled)
		QtCore.QObject.connect(self.singleShot, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.box_layers.setEnabled)
		QtCore.QObject.connect(self.singleShot, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.box_camera.setEnabled)
		QtCore.QObject.connect(self.singleShot, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.button_create_take.setEnabled)
		QtCore.QObject.connect(self.singleShot, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.box_post.setEnabled)
		QtCore.QObject.connect(self.singleShot, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.assetSplitters.setDisabled)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.f_code.setText(_translate("Form", "q001.0_s001.0", None))
		self.multiSelectWarning.setText(_translate("Form", "Multiple Shots\n"
"Selected", None))
		self.gridCombo_2.setStatusTip(_translate("Form", "Select shot to display, out of the list of shots that match the current filters.", None))
		self.editButton_clear.setText(_translate("Form", "Clear   ", None))
		self.editButton_copy.setText(_translate("Form", "Copy", None))
		self.editButton_paste.setText(_translate("Form", "Paste    ", None))
		self.label_8.setText(_translate("Form", "Comments/Tags", None))
		self.f_sm_notes.setStatusTip(_translate("Form", "Alt+N - This will be converted into Notes - equivalent to ActionPoints in FilmTracker", None))
		self.f_sm_notes.setHtml(_translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\"><br /></span></p></body></html>", None))
		self.label_2.setText(_translate("Form", "Animation", None))
		self.f_sm_anim.setStatusTip(_translate("Form", "Alt+A - Notes for the animator", None))
		self.f_sm_anim.setHtml(_translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\"><br /></span></p></body></html>", None))
		self.label_7.setText(_translate("Form", "Extra Layers", None))
		self.f_sm_passes.setStatusTip(_translate("Form", "Alt+A - Notes for the animator", None))
		self.f_sm_passes.setHtml(_translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\"><br /></span></p></body></html>", None))
		self.label.setText(_translate("Form", "Asset Groups", None))
		self.clearAssetButton.setText(_translate("Form", "Clear Assets", None))
		self.copyAssetButton.setText(_translate("Form", "Copy Assets", None))
		self.pasteAssetButton.setText(_translate("Form", "Paste Assets", None))
		self.container_char.setWhatsThis(_translate("Form", "char", None))
		self.headerLabel_char.setText(_translate("Form", "Char", None))
		self.clearAssetBox_2.setToolTip(_translate("Form", "Clear assets", None))
		self.clearAssetBox_2.setStatusTip(_translate("Form", "Clear assets", None))
		self.pasteAsset_1.setToolTip(_translate("Form", "Paste puppets", None))
		self.pasteAsset_1.setStatusTip(_translate("Form", "Paste puppets", None))
		self.container_prop.setWhatsThis(_translate("Form", "prop", None))
		self.headerLabel_prop.setText(_translate("Form", "Props", None))
		self.clearAssetBox_5.setToolTip(_translate("Form", "Clear assets", None))
		self.clearAssetBox_5.setStatusTip(_translate("Form", "Clear assets", None))
		self.pasteAsset_7.setToolTip(_translate("Form", "Paste props", None))
		self.pasteAsset_7.setStatusTip(_translate("Form", "Paste props", None))
		self.container_set.setWhatsThis(_translate("Form", "set", None))
		self.headerLabel_set.setText(_translate("Form", "Set", None))
		self.clearAssetBox_3.setToolTip(_translate("Form", "Clear assets", None))
		self.clearAssetBox_3.setStatusTip(_translate("Form", "Clear assets", None))
		self.pasteAsset_2.setToolTip(_translate("Form", "Paste props", None))
		self.pasteAsset_2.setStatusTip(_translate("Form", "Paste props", None))
		self.container_setprop.setWhatsThis(_translate("Form", "setprop", None))
		self.headerLabel_setprop.setToolTip(_translate("Form", "Assign Vehicles, SetDress, Vfx etc to selected shot", None))
		self.headerLabel_setprop.setStatusTip(_translate("Form", "Assign Vehicles, SetDress, Vfx etc to selected shot", None))
		self.headerLabel_setprop.setText(_translate("Form", "SetProps", None))
		self.clearAssetBox_setprop.setToolTip(_translate("Form", "Clear assets", None))
		self.clearAssetBox_setprop.setStatusTip(_translate("Form", "Clear assets", None))
		self.pasteAsset_setprop.setToolTip(_translate("Form", "Paste Vehicles, SetDress, Vfx, etc", None))
		self.pasteAsset_setprop.setStatusTip(_translate("Form", "Paste Vehicles, SetDress, Vfx, etc", None))
		self.tagEditor_setprop.setToolTip(_translate("Form", "Assign Vehicles, SetDress, Vfx etc to selected shot", None))
		self.tagEditor_setprop.setStatusTip(_translate("Form", "Assign Vehicles, SetDress, Vfx etc to selected shot", None))
		self.container_setext.setWhatsThis(_translate("Form", "setdress", None))
		self.headerLabel_setext.setToolTip(_translate("Form", "Assign Vehicles, SetDress, Vfx etc to selected shot", None))
		self.headerLabel_setext.setStatusTip(_translate("Form", "Assign Vehicles, SetDress, Vfx etc to selected shot", None))
		self.headerLabel_setext.setText(_translate("Form", "SetDress", None))
		self.clearAssetBox_7.setToolTip(_translate("Form", "Clear assets", None))
		self.clearAssetBox_7.setStatusTip(_translate("Form", "Clear assets", None))
		self.pasteAsset_5.setToolTip(_translate("Form", "Paste Vehicles, SetDress, Vfx, etc", None))
		self.pasteAsset_5.setStatusTip(_translate("Form", "Paste Vehicles, SetDress, Vfx, etc", None))
		self.tagEditor_setdress.setToolTip(_translate("Form", "Assign Vehicles, SetDress, Vfx etc to selected shot", None))
		self.tagEditor_setdress.setStatusTip(_translate("Form", "Assign Vehicles, SetDress, Vfx etc to selected shot", None))
		self.container_vfx.setWhatsThis(_translate("Form", "vfx", None))
		self.headerLabel_vfx.setText(_translate("Form", "Vfx", None))
		self.clearAssetBox_4.setToolTip(_translate("Form", "Clear assets", None))
		self.clearAssetBox_4.setStatusTip(_translate("Form", "Clear assets", None))
		self.pasteAsset_3.setToolTip(_translate("Form", "Paste puppets", None))
		self.pasteAsset_3.setStatusTip(_translate("Form", "Paste puppets", None))
		self.container_element.setWhatsThis(_translate("Form", "element", None))
		self.headerLabel_setext_2.setToolTip(_translate("Form", "Assign Vehicles, SetDress, Vfx etc to selected shot", None))
		self.headerLabel_setext_2.setStatusTip(_translate("Form", "Assign Vehicles, SetDress, Vfx etc to selected shot", None))
		self.headerLabel_setext_2.setText(_translate("Form", "Elements", None))
		self.clearAssetBox_8.setToolTip(_translate("Form", "Clear assets", None))
		self.clearAssetBox_8.setStatusTip(_translate("Form", "Clear assets", None))
		self.pasteAsset_8.setToolTip(_translate("Form", "Paste Vehicles, SetDress, Vfx, etc", None))
		self.pasteAsset_8.setStatusTip(_translate("Form", "Paste Vehicles, SetDress, Vfx, etc", None))
		self.tagEditor_element.setToolTip(_translate("Form", "Assign Vehicles, SetDress, Vfx etc to selected shot", None))
		self.tagEditor_element.setStatusTip(_translate("Form", "Assign Vehicles, SetDress, Vfx etc to selected shot", None))
		self.container_vehicle.setWhatsThis(_translate("Form", "vehicle", None))
		self.headerLabel_vehicle.setText(_translate("Form", "Vehicles", None))
		self.clearAssetBox_1.setToolTip(_translate("Form", "Clear assets", None))
		self.clearAssetBox_1.setStatusTip(_translate("Form", "Clear assets", None))
		self.pasteAsset_6.setToolTip(_translate("Form", "Paste puppets", None))
		self.pasteAsset_6.setStatusTip(_translate("Form", "Paste puppets", None))
		self.tabWidget.setTabText(self.tabWidget.indexOf(self.assetTab), _translate("Form", "Assets", None))
		self.label_3.setText(_translate("Form", "Camera", None))
		self.button_loadShotGroup.setToolTip(_translate("Form", "Load all shots belonging to same Shot Group as current", None))
		self.button_loadShotGroup.setStatusTip(_translate("Form", "Load all shots belonging to same Shot Group as current", None))
		self.button_loadShotGroup.setText(_translate("Form", ">", None))
		self.shot_group_label.setText(_translate("Form", "Same as", None))
		self.button_showShotGroup.setToolTip(_translate("Form", "Add shots to Shot Groups", None))
		self.button_showShotGroup.setStatusTip(_translate("Form", "Add shots to Shot Groups", None))
		self.focalLengthLabel_4.setText(_translate("Form", "Time of day", None))
		self.f_time_of_day.setStatusTip(_translate("Form", "Alt+D - Time of day", None))
		self.f_time_of_day.setWhatsThis(_translate("Form", "Alt+D", None))
		self.f_time_of_day.setItemText(1, _translate("Form", "Sunrise", None))
		self.f_time_of_day.setItemText(2, _translate("Form", "Morning", None))
		self.f_time_of_day.setItemText(3, _translate("Form", "Noon", None))
		self.f_time_of_day.setItemText(4, _translate("Form", "Day", None))
		self.f_time_of_day.setItemText(5, _translate("Form", "Afternoon", None))
		self.f_time_of_day.setItemText(6, _translate("Form", "Sunset", None))
		self.f_time_of_day.setItemText(7, _translate("Form", "Evening", None))
		self.f_time_of_day.setItemText(8, _translate("Form", "Night", None))
		self.label_15.setText(_translate("Form", "Camera/Light", None))
		self.f_sm_camera.setStatusTip(_translate("Form", "Alt+C - Notes for the camera crew", None))
		self.f_sm_camera.setHtml(_translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\"><br /></span></p></body></html>", None))
		self.label_17.setText(_translate("Form", "Camera Move", None))
		self.f_sm_moco.setToolTip(_translate("Form", "- Fixed (Stationary locked camera)\n"
"- Overscan (Same as fixed but shot wider with overscan for 2D pans/tilts/zooms)\n"
"- Pantilt (Fixed camera, only rotation)\n"
"- Track (Camera moves in, out, up, down or sideways like on a dolly or jib)", None))
		self.f_sm_moco.setItemText(1, _translate("Form", "Fixed", None))
		self.f_sm_moco.setItemText(2, _translate("Form", "Overscan", None))
		self.f_sm_moco.setItemText(3, _translate("Form", "Pan/Tilt", None))
		self.f_sm_moco.setItemText(4, _translate("Form", "Track", None))
		self.label_16.setText(_translate("Form", "Camera Framing", None))
		self.f_sm_framing.setToolTip(_translate("Form", "- Fixed (Stationary locked camera)\n"
"- Overscan (Same as fixed but shot wider with overscan for 2D pans/tilts/zooms)\n"
"- Pantilt (Fixed camera, only rotation)\n"
"- Track (Camera moves in, out, up, down or sideways like on a dolly or jib)", None))
		self.f_sm_framing.setItemText(1, _translate("Form", "ECU", None))
		self.f_sm_framing.setItemText(2, _translate("Form", "CU", None))
		self.f_sm_framing.setItemText(3, _translate("Form", "MCU", None))
		self.f_sm_framing.setItemText(4, _translate("Form", "MS", None))
		self.f_sm_framing.setItemText(5, _translate("Form", "WS", None))
		self.f_sm_framing.setItemText(6, _translate("Form", "LS", None))
		self.f_sm_framing.setItemText(7, _translate("Form", "ELS", None))
		self.f_sm_focuspull.setText(_translate("Form", "Focus Pull", None))
		self.label_12.setText(_translate("Form", "Moco Comments", None))
		self.f_sm_mocoXXXX.setStatusTip(_translate("Form", "Alt+M - Camera moves", None))
		self.f_sm_mocoXXXX.setHtml(_translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\"><br /></span></p></body></html>", None))
		self.tabWidget.setTabText(self.tabWidget.indexOf(self.Shoot), _translate("Form", "Shoot", None))
		self.label_14.setText(_translate("Form", "Post", None))
		self.f_vfx_chromakey.setText(_translate("Form", "Chroma", None))
		self.f_vfx_setextension.setText(_translate("Form", "Set Ext", None))
		self.f_vfx_rigremoval.setText(_translate("Form", "Rig Rem", None))
		self.f_vfx_roto.setText(_translate("Form", "Roto", None))
		self.f_vfx_tracking.setText(_translate("Form", "Tracking", None))
		self.f_vfx_mattepainting.setText(_translate("Form", "Mattepaint", None))
		self.f_vfx_deflicker.setText(_translate("Form", "Deflick", None))
		self.f_vfx_5k.setText(_translate("Form", "5k", None))
		self.f_vfx_cg.setText(_translate("Form", "CG", None))
		self.f_vfx_comp.setText(_translate("Form", "Comp", None))
		self.f_vfx_backdrop.setText(_translate("Form", "Backdrop", None))
		self.f_vfx_prep.setText(_translate("Form", "Prep", None))
		self.f_sm_mattepaint.setItemText(1, _translate("Form", "Good Painting", None))
		self.f_sm_mattepaint.setItemText(2, _translate("Form", "Bad Painting", None))
		self.f_sm_mattepaint.setItemText(3, _translate("Form", "Ugly Painting", None))
		self.f_sm_vfx.setStatusTip(_translate("Form", "Alt+V", None))
		self.f_sm_vfx.setHtml(_translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\"><br /></span></p></body></html>", None))
		self.tabWidget.setTabText(self.tabWidget.indexOf(self.Post), _translate("Form", "Post", None))
		self.button_create_take.setText(_translate("Form", " QTake", None))
		self.placeholder_shot_tab.setText(_translate("Form", "PLACEHOLDER SHOT TAB", None))
		self.f_title.setStatusTip(_translate("Form", "Alt+I", None))
		self.f_title.setWhatsThis(_translate("Form", "Ql", None))
		self.gridCombo.setStatusTip(_translate("Form", "Select shot to display, out of the list of shots that match the current filters.", None))
		self.actionSetFocus_anim.setText(_translate("Form", "setFocus_anim", None))
		self.actionSetFocus_anim.setShortcut(_translate("Form", "Alt+A", None))

from qshot.entities.shot.form.shotform_assetboxes import AssetBox, AssetTab
from qshot.entities.shot.form.shotform_widgets import ComboBox, CompletionTextEdit, LineEdit
from qshot.gui.widgets.tagEditor import CrashyAssetEditor, ShotformTagEditor
from qshot.qgrid2.gridCombo import GridSelectCombo
from qshot.qt.widgets.stateful import StatefulSplitter
import qshot.ui.icons_gui.gui_qrc
import qshot.ui.icons.qrc

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

