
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
		Form.resize(829, 753)
		Form.setStyleSheet(_fromUtf8("QComboBox {\n"
"    background-color: rgb(80, 80, 80);\n"
"    border-style: solid;\n"
"    border: 1px solid rgb(55, 55, 55);\n"
"    border-radius: 2px;\n"
"    padding: 1px;\n"
"    padding-left: 4px;\n"
"}\n"
"\n"
"QComboBox:disabled {\n"
"    background-color: rgb(65,65,65);\n"
"}\n"
"\n"
"QComboBox:hover{\n"
"    border: 1px solid #148CD2;\n"
"}\n"
"\n"
"QComboBox:on {\n"
"    background-color: rgb(85, 85, 85);\n"
"}\n"
"\n"
"QComboBox::drop-down {\n"
"    subcontrol-origin: padding;\n"
"    subcontrol-position: top right;\n"
"    width: 15px;\n"
"    border-left: 1px solid rgb(60, 60, 60);\n"
"    border-top-right-radius: 3px;\n"
"    border-bottom-right-radius: 3px;\n"
"}\n"
"\n"
"QComboBox::drop-down:disabled {\n"
"    border-left: 1px solid rgb(45,45,45);\n"
"}\n"
"\n"
"QComboBox::down-arrow {\n"
"    image: url(:/qss_icons/rc/down_arrow_disabled.png);\n"
"}\n"
"\n"
"QComboBox QLineEdit {\n"
"    background-color: [BASE];\n"
"    border: 1px solid rgb(40,40,40);\n"
"}\n"
"\n"
"QComboBox::down-arrow:on,\n"
"QComboBox::down-arrow:hover,\n"
"QComboBox::down-arrow:focus {\n"
"    image: url(:/qss_icons/rc/down_arrow.png);\n"
"}"))

		self.horizontalLayout_12 = QtGui.QHBoxLayout(Form)
		self.horizontalLayout_12.setObjectName(_fromUtf8("horizontalLayout_12"))

		self.splitter_5 = QtGui.QSplitter(Form)
		self.splitter_5.setEnabled(True)
		self.splitter_5.setOrientation(QtCore.Qt.Horizontal)
		self.splitter_5.setObjectName(_fromUtf8("splitter_5"))

		self.layoutWidget = QtGui.QWidget(self.splitter_5)
		self.layoutWidget.setEnabled(True)
		self.layoutWidget.setObjectName(_fromUtf8("layoutWidget"))

		self.verticalLayout_12 = QtGui.QVBoxLayout(self.layoutWidget)
		self.verticalLayout_12.setObjectName(_fromUtf8("verticalLayout_12"))

		self.mainFrame_header = QtGui.QFrame(self.layoutWidget)
		self.mainFrame_header.setEnabled(True)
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
		self.titleHeader_widget.setEnabled(True)
		self.titleHeader_widget.setObjectName(_fromUtf8("titleHeader_widget"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout(self.titleHeader_widget)
		self.horizontalLayout_2.setMargin(0)
		self.horizontalLayout_2.setSpacing(6)
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.f_code = QtGui.QLabel(self.titleHeader_widget)
		self.f_code.setEnabled(True)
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

		self.verticalLayout_7 = QtGui.QVBoxLayout()
		self.verticalLayout_7.setObjectName(_fromUtf8("verticalLayout_7"))

		spacerItem1 = QtGui.QSpacerItem(0, 7, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.verticalLayout_7.addItem(spacerItem1)

		self.gridCombo = GridSelectCombo(self.titleHeader_widget)
		self.gridCombo.setEnabled(True)
		self.gridCombo.setMinimumSize(QtCore.QSize(165, 0))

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

		brush = QtGui.QBrush(QtGui.QColor(65, 65, 65))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(65, 65, 65))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(65, 65, 65))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Window, brush)
		self.gridCombo.setPalette(palette)
		self.gridCombo.setFocusPolicy(QtCore.Qt.NoFocus)
		self.gridCombo.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.gridCombo.setObjectName(_fromUtf8("gridCombo"))
		self.verticalLayout_7.addWidget(self.gridCombo)
		self.horizontalLayout_2.addLayout(self.verticalLayout_7)

		spacerItem2 = QtGui.QSpacerItem(84, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem2)

		self.button_create_take = QtGui.QPushButton(self.titleHeader_widget)
		self.button_create_take.setEnabled(True)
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

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("../../icons/icons/film/camera_negative.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_create_take.setIcon(icon)
		self.button_create_take.setObjectName(_fromUtf8("button_create_take"))
		self.horizontalLayout_2.addWidget(self.button_create_take)

		self.button_edit = QtGui.QPushButton(self.titleHeader_widget)
		self.button_edit.setEnabled(True)
		self.button_edit.setMinimumSize(QtCore.QSize(60, 30))
		self.button_edit.setMaximumSize(QtCore.QSize(80, 16777215))
		self.button_edit.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_edit.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.button_edit.setObjectName(_fromUtf8("button_edit"))
		self.horizontalLayout_2.addWidget(self.button_edit)
		self.verticalLayout_23.addWidget(self.titleHeader_widget)
		self.horizontalLayout_22.addLayout(self.verticalLayout_23)

		self.frame_aboveScrollBar = QtGui.QFrame(self.mainFrame_header)
		self.frame_aboveScrollBar.setEnabled(True)
		self.frame_aboveScrollBar.setMinimumSize(QtCore.QSize(25, 0))
		self.frame_aboveScrollBar.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame_aboveScrollBar.setFrameShadow(QtGui.QFrame.Raised)
		self.frame_aboveScrollBar.setObjectName(_fromUtf8("frame_aboveScrollBar"))

		self.verticalLayout_19 = QtGui.QVBoxLayout(self.frame_aboveScrollBar)
		self.verticalLayout_19.setMargin(7)
		self.verticalLayout_19.setSpacing(7)
		self.verticalLayout_19.setObjectName(_fromUtf8("verticalLayout_19"))

		spacerItem3 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.verticalLayout_19.addItem(spacerItem3)
		self.horizontalLayout_22.addWidget(self.frame_aboveScrollBar)
		self.horizontalLayout_3.addLayout(self.horizontalLayout_22)
		self.verticalLayout_12.addWidget(self.mainFrame_header)

		self.scrollArea = QtGui.QScrollArea(self.layoutWidget)
		self.scrollArea.setEnabled(True)
		self.scrollArea.setWidgetResizable(True)
		self.scrollArea.setObjectName(_fromUtf8("scrollArea"))

		self.scrollAreaWidgetContents = QtGui.QWidget()
		self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 577, 675))
		self.scrollAreaWidgetContents.setObjectName(_fromUtf8("scrollAreaWidgetContents"))

		self.verticalLayout_4 = QtGui.QVBoxLayout(self.scrollAreaWidgetContents)
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.splitter_4 = QtGui.QSplitter(self.scrollAreaWidgetContents)
		self.splitter_4.setEnabled(True)
		self.splitter_4.setOrientation(QtCore.Qt.Vertical)
		self.splitter_4.setObjectName(_fromUtf8("splitter_4"))

		self.frame_1_layers_anim_notes = QtGui.QFrame(self.splitter_4)
		self.frame_1_layers_anim_notes.setEnabled(True)
		self.frame_1_layers_anim_notes.setStyleSheet(_fromUtf8(""))
		self.frame_1_layers_anim_notes.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame_1_layers_anim_notes.setFrameShadow(QtGui.QFrame.Plain)
		self.frame_1_layers_anim_notes.setObjectName(_fromUtf8("frame_1_layers_anim_notes"))

		self.horizontalLayout_6 = QtGui.QHBoxLayout(self.frame_1_layers_anim_notes)
		self.horizontalLayout_6.setMargin(0)
		self.horizontalLayout_6.setSpacing(6)
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		self.box_notes = QtGui.QFrame(self.frame_1_layers_anim_notes)
		self.box_notes.setEnabled(True)
		self.box_notes.setMinimumSize(QtCore.QSize(300, 0))
		self.box_notes.setMaximumSize(QtCore.QSize(300, 16777215))
		self.box_notes.setStyleSheet(_fromUtf8("background-color: rgb(70, 70, 70);"))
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
		font.setPointSize(9)
		font.setBold(True)
		font.setWeight(75)
		self.label_8.setFont(font)
		self.label_8.setStyleSheet(_fromUtf8("font-size:9pt; font-weight:bold"))
		self.label_8.setObjectName(_fromUtf8("label_8"))
		self.verticalLayout_13.addWidget(self.label_8)

		self.f_sm_notes = CompletionTextEdit(self.box_notes)
		self.f_sm_notes.setEnabled(True)

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("MS Shell Dlg 2"))
		font.setPointSize(9)
		self.f_sm_notes.setFont(font)
		self.f_sm_notes.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_notes.setToolTip(_fromUtf8(""))
		self.f_sm_notes.setStyleSheet(_fromUtf8("background-color: rgb(57, 57, 57);"))
		self.f_sm_notes.setTabChangesFocus(True)
		self.f_sm_notes.setAcceptRichText(False)
		self.f_sm_notes.setObjectName(_fromUtf8("f_sm_notes"))
		self.verticalLayout_13.addWidget(self.f_sm_notes)

		self.horizontalLayout_21 = QtGui.QHBoxLayout()
		self.horizontalLayout_21.setContentsMargins(-1, 0, -1, -1)
		self.horizontalLayout_21.setSpacing(6)
		self.horizontalLayout_21.setObjectName(_fromUtf8("horizontalLayout_21"))

		self.f_tagstr = TagEditor(self.box_notes)
		self.f_tagstr.setEnabled(True)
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
		self.horizontalLayout_6.addWidget(self.box_notes)

		self.verticalLayout_14 = QtGui.QVBoxLayout()
		self.verticalLayout_14.setMargin(0)
		self.verticalLayout_14.setObjectName(_fromUtf8("verticalLayout_14"))

		self.box_animation = QtGui.QFrame(self.frame_1_layers_anim_notes)
		self.box_animation.setEnabled(True)
		self.box_animation.setStyleSheet(_fromUtf8("background-color: rgb(70, 70, 70)"))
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
		font.setPointSize(9)
		font.setBold(True)
		font.setWeight(75)
		self.label_2.setFont(font)
		self.label_2.setStyleSheet(_fromUtf8("font-size:9pt; font-weight:bold"))
		self.label_2.setObjectName(_fromUtf8("label_2"))
		self.horizontalLayout_4.addWidget(self.label_2)

		spacerItem4 = QtGui.QSpacerItem(28, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_4.addItem(spacerItem4)
		self.verticalLayout_11.addLayout(self.horizontalLayout_4)

		self.f_sm_anim = CompletionTextEdit(self.box_animation)
		self.f_sm_anim.setEnabled(True)
		self.f_sm_anim.setMinimumSize(QtCore.QSize(0, 71))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("MS Shell Dlg 2"))
		font.setPointSize(9)
		self.f_sm_anim.setFont(font)
		self.f_sm_anim.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_anim.setStyleSheet(_fromUtf8("background-color: rgb(57, 57, 57);"))
		self.f_sm_anim.setTabChangesFocus(True)
		self.f_sm_anim.setObjectName(_fromUtf8("f_sm_anim"))
		self.verticalLayout_11.addWidget(self.f_sm_anim)
		self.verticalLayout_14.addWidget(self.box_animation)

		self.box_layers = QtGui.QFrame(self.frame_1_layers_anim_notes)
		self.box_layers.setEnabled(True)
		self.box_layers.setMaximumSize(QtCore.QSize(16777215, 95))
		self.box_layers.setStyleSheet(_fromUtf8("background-color: rgb(70, 70, 70);"))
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
		font.setBold(True)
		font.setWeight(75)
		self.label_7.setFont(font)
		self.label_7.setObjectName(_fromUtf8("label_7"))
		self.verticalLayout.addWidget(self.label_7)

		self.f_sm_passes = CompletionTextEdit(self.box_layers)
		self.f_sm_passes.setEnabled(True)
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
		self.verticalLayout_14.addWidget(self.box_layers)
		self.horizontalLayout_6.addLayout(self.verticalLayout_14)

		self.tabWidget = QtGui.QTabWidget(self.splitter_4)
		self.tabWidget.setEnabled(True)
		self.tabWidget.setDocumentMode(True)
		self.tabWidget.setObjectName(_fromUtf8("tabWidget"))

		self.Assets = QtGui.QWidget()
		self.Assets.setObjectName(_fromUtf8("Assets"))

		self.horizontalLayout_7 = QtGui.QHBoxLayout(self.Assets)
		self.horizontalLayout_7.setObjectName(_fromUtf8("horizontalLayout_7"))

		self.splitter = QtGui.QSplitter(self.Assets)
		self.splitter.setOrientation(QtCore.Qt.Vertical)
		self.splitter.setObjectName(_fromUtf8("splitter"))

		self.mainFrame_char = QtGui.QWidget(self.splitter)
		self.mainFrame_char.setObjectName(_fromUtf8("mainFrame_char"))

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.mainFrame_char)
		self.verticalLayout_2.setMargin(0)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.horizontalLayout_16 = QtGui.QHBoxLayout()
		self.horizontalLayout_16.setObjectName(_fromUtf8("horizontalLayout_16"))

		self.focalLengthLabel_37 = QtGui.QLabel(self.mainFrame_char)

		font = QtGui.QFont()
		font.setPointSize(11)
		font.setBold(True)
		font.setWeight(75)
		self.focalLengthLabel_37.setFont(font)
		self.focalLengthLabel_37.setStyleSheet(_fromUtf8("color: rgb(170, 170, 170); font-weight: bold"))
		self.focalLengthLabel_37.setObjectName(_fromUtf8("focalLengthLabel_37"))
		self.horizontalLayout_16.addWidget(self.focalLengthLabel_37)

		spacerItem5 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_16.addItem(spacerItem5)

		self.puppet_combo = QtGui.QComboBox(self.mainFrame_char)
		self.puppet_combo.setMinimumSize(QtCore.QSize(68, 0))
		self.puppet_combo.setMaximumSize(QtCore.QSize(69, 16777215))
		self.puppet_combo.setFocusPolicy(QtCore.Qt.NoFocus)
		self.puppet_combo.setStyleSheet(_fromUtf8("QComboBox {\n"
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
		self.puppet_combo.setMaxVisibleItems(50)
		self.puppet_combo.setObjectName(_fromUtf8("puppet_combo"))
		self.puppet_combo.addItem(_fromUtf8(""))
		self.puppet_combo.setItemText(0, _fromUtf8(""))
		self.horizontalLayout_16.addWidget(self.puppet_combo)

		self.puppet_copy = QtGui.QPushButton(self.mainFrame_char)
		self.puppet_copy.setMinimumSize(QtCore.QSize(14, 14))
		self.puppet_copy.setMaximumSize(QtCore.QSize(16, 16777215))
		self.puppet_copy.setFocusPolicy(QtCore.Qt.NoFocus)
		self.puppet_copy.setText(_fromUtf8(""))

		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8(":/icons/actions/copy.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.puppet_copy.setIcon(icon1)
		self.puppet_copy.setFlat(True)
		self.puppet_copy.setObjectName(_fromUtf8("puppet_copy"))
		self.horizontalLayout_16.addWidget(self.puppet_copy)

		self.puppet_paste = QtGui.QPushButton(self.mainFrame_char)
		self.puppet_paste.setMinimumSize(QtCore.QSize(16, 14))
		self.puppet_paste.setMaximumSize(QtCore.QSize(16, 16777215))
		self.puppet_paste.setFocusPolicy(QtCore.Qt.NoFocus)
		self.puppet_paste.setText(_fromUtf8(""))

		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(_fromUtf8(":/icons/actions/paste.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.puppet_paste.setIcon(icon2)
		self.puppet_paste.setFlat(True)
		self.puppet_paste.setObjectName(_fromUtf8("puppet_paste"))
		self.horizontalLayout_16.addWidget(self.puppet_paste)
		self.verticalLayout_2.addLayout(self.horizontalLayout_16)

		self.f_asset_char = TagEditor(self.mainFrame_char)
		self.f_asset_char.setMinimumSize(QtCore.QSize(0, 50))
		self.f_asset_char.setMaximumSize(QtCore.QSize(16777215, 200))

		font = QtGui.QFont()
		font.setPointSize(8)
		self.f_asset_char.setFont(font)
		self.f_asset_char.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_asset_char.setStyleSheet(_fromUtf8("background-color: rgb(57, 57, 57)"))
		self.f_asset_char.setObjectName(_fromUtf8("f_asset_char"))
		self.verticalLayout_2.addWidget(self.f_asset_char)

		self.container_prop = QtGui.QWidget(self.splitter)
		self.container_prop.setObjectName(_fromUtf8("container_prop"))

		self.verticalLayout_6 = QtGui.QVBoxLayout(self.container_prop)
		self.verticalLayout_6.setMargin(0)
		self.verticalLayout_6.setObjectName(_fromUtf8("verticalLayout_6"))

		self.horizontalLayout_25 = QtGui.QHBoxLayout()
		self.horizontalLayout_25.setSpacing(6)
		self.horizontalLayout_25.setObjectName(_fromUtf8("horizontalLayout_25"))

		self.label_9 = QtGui.QLabel(self.container_prop)

		font = QtGui.QFont()
		font.setPointSize(11)
		font.setBold(True)
		font.setWeight(75)
		self.label_9.setFont(font)
		self.label_9.setStyleSheet(_fromUtf8("color: rgb(170, 170, 170); font-weight: bold"))
		self.label_9.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.label_9.setObjectName(_fromUtf8("label_9"))
		self.horizontalLayout_25.addWidget(self.label_9)

		spacerItem6 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_25.addItem(spacerItem6)

		self.prop_copy = QtGui.QPushButton(self.container_prop)
		self.prop_copy.setMaximumSize(QtCore.QSize(14, 14))
		self.prop_copy.setFocusPolicy(QtCore.Qt.NoFocus)
		self.prop_copy.setText(_fromUtf8(""))
		self.prop_copy.setIcon(icon1)
		self.prop_copy.setFlat(True)
		self.prop_copy.setObjectName(_fromUtf8("prop_copy"))
		self.horizontalLayout_25.addWidget(self.prop_copy)

		self.prop_paste = QtGui.QPushButton(self.container_prop)
		self.prop_paste.setMaximumSize(QtCore.QSize(14, 14))
		self.prop_paste.setFocusPolicy(QtCore.Qt.NoFocus)
		self.prop_paste.setText(_fromUtf8(""))
		self.prop_paste.setIcon(icon2)
		self.prop_paste.setFlat(True)
		self.prop_paste.setObjectName(_fromUtf8("prop_paste"))
		self.horizontalLayout_25.addWidget(self.prop_paste)
		self.verticalLayout_6.addLayout(self.horizontalLayout_25)

		self.f_asset_prop = TagEditor(self.container_prop)
		self.f_asset_prop.setMinimumSize(QtCore.QSize(110, 71))
		self.f_asset_prop.setMaximumSize(QtCore.QSize(16777215, 16777215))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("MS Shell Dlg 2"))
		font.setPointSize(8)
		self.f_asset_prop.setFont(font)
		self.f_asset_prop.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_asset_prop.setStyleSheet(_fromUtf8("background-color: rgb(57, 57, 57)"))
		self.f_asset_prop.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.f_asset_prop.setObjectName(_fromUtf8("f_asset_prop"))
		self.verticalLayout_6.addWidget(self.f_asset_prop)
		self.horizontalLayout_7.addWidget(self.splitter)

		self.splitter_2 = QtGui.QSplitter(self.Assets)
		self.splitter_2.setOrientation(QtCore.Qt.Vertical)
		self.splitter_2.setObjectName(_fromUtf8("splitter_2"))

		self.container_set = QtGui.QWidget(self.splitter_2)
		self.container_set.setObjectName(_fromUtf8("container_set"))

		self.verticalLayout_3 = QtGui.QVBoxLayout(self.container_set)
		self.verticalLayout_3.setMargin(0)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.horizontalLayout_26 = QtGui.QHBoxLayout()
		self.horizontalLayout_26.setSpacing(6)
		self.horizontalLayout_26.setObjectName(_fromUtf8("horizontalLayout_26"))

		self.label_4 = QtGui.QLabel(self.container_set)
		self.label_4.setMinimumSize(QtCore.QSize(0, 20))

		font = QtGui.QFont()
		font.setPointSize(11)
		font.setBold(True)
		font.setWeight(75)
		self.label_4.setFont(font)
		self.label_4.setStyleSheet(_fromUtf8("color: rgb(170, 170, 170); font-weight: bold"))
		self.label_4.setObjectName(_fromUtf8("label_4"))
		self.horizontalLayout_26.addWidget(self.label_4)

		self.f_location = QtGui.QComboBox(self.container_set)
		self.f_location.setEnabled(False)
		self.f_location.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_location.setStyleSheet(_fromUtf8("font-size:8pt;"))
		self.f_location.setEditable(False)
		self.f_location.setMaxVisibleItems(20)
		self.f_location.setInsertPolicy(QtGui.QComboBox.InsertAtTop)
		self.f_location.setObjectName(_fromUtf8("f_location"))
		self.f_location.addItem(_fromUtf8(""))
		self.f_location.setItemText(0, _fromUtf8(""))
		self.horizontalLayout_26.addWidget(self.f_location)

		self.set_copy = QtGui.QPushButton(self.container_set)
		self.set_copy.setMaximumSize(QtCore.QSize(14, 14))
		self.set_copy.setFocusPolicy(QtCore.Qt.NoFocus)
		self.set_copy.setText(_fromUtf8(""))
		self.set_copy.setIcon(icon1)
		self.set_copy.setFlat(True)
		self.set_copy.setObjectName(_fromUtf8("set_copy"))
		self.horizontalLayout_26.addWidget(self.set_copy)

		self.set_paste = QtGui.QPushButton(self.container_set)
		self.set_paste.setMaximumSize(QtCore.QSize(14, 14))
		self.set_paste.setFocusPolicy(QtCore.Qt.NoFocus)
		self.set_paste.setText(_fromUtf8(""))
		self.set_paste.setIcon(icon2)
		self.set_paste.setFlat(True)
		self.set_paste.setObjectName(_fromUtf8("set_paste"))
		self.horizontalLayout_26.addWidget(self.set_paste)
		self.verticalLayout_3.addLayout(self.horizontalLayout_26)

		self.f_asset_set = TagEditor(self.container_set)
		self.f_asset_set.setMinimumSize(QtCore.QSize(0, 71))
		self.f_asset_set.setMaximumSize(QtCore.QSize(16777215, 16777215))

		font = QtGui.QFont()
		font.setPointSize(8)
		self.f_asset_set.setFont(font)
		self.f_asset_set.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_asset_set.setStyleSheet(_fromUtf8("background-color: rgb(57, 57, 57)"))
		self.f_asset_set.setObjectName(_fromUtf8("f_asset_set"))
		self.verticalLayout_3.addWidget(self.f_asset_set)

		self.container_setprop = QtGui.QWidget(self.splitter_2)
		self.container_setprop.setObjectName(_fromUtf8("container_setprop"))

		self.verticalLayout_8 = QtGui.QVBoxLayout(self.container_setprop)
		self.verticalLayout_8.setObjectName(_fromUtf8("verticalLayout_8"))

		self.horizontalLayout_9 = QtGui.QHBoxLayout()
		self.horizontalLayout_9.setObjectName(_fromUtf8("horizontalLayout_9"))

		self.label_10 = QtGui.QLabel(self.container_setprop)

		font = QtGui.QFont()
		font.setPointSize(11)
		font.setBold(True)
		font.setWeight(75)
		self.label_10.setFont(font)
		self.label_10.setStyleSheet(_fromUtf8("color: rgb(170, 170, 170); font-weight: bold"))
		self.label_10.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.label_10.setObjectName(_fromUtf8("label_10"))
		self.horizontalLayout_9.addWidget(self.label_10)

		spacerItem7 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_9.addItem(spacerItem7)

		self.setdress_copy = QtGui.QPushButton(self.container_setprop)
		self.setdress_copy.setMaximumSize(QtCore.QSize(14, 14))
		self.setdress_copy.setFocusPolicy(QtCore.Qt.NoFocus)
		self.setdress_copy.setText(_fromUtf8(""))
		self.setdress_copy.setIcon(icon1)
		self.setdress_copy.setFlat(True)
		self.setdress_copy.setObjectName(_fromUtf8("setdress_copy"))
		self.horizontalLayout_9.addWidget(self.setdress_copy)

		self.setdress_paste = QtGui.QPushButton(self.container_setprop)
		self.setdress_paste.setMaximumSize(QtCore.QSize(14, 14))
		self.setdress_paste.setFocusPolicy(QtCore.Qt.NoFocus)
		self.setdress_paste.setText(_fromUtf8(""))
		self.setdress_paste.setIcon(icon2)
		self.setdress_paste.setFlat(True)
		self.setdress_paste.setObjectName(_fromUtf8("setdress_paste"))
		self.horizontalLayout_9.addWidget(self.setdress_paste)
		self.verticalLayout_8.addLayout(self.horizontalLayout_9)

		self.f_asset_setprop = TagEditor(self.container_setprop)
		self.f_asset_setprop.setMinimumSize(QtCore.QSize(0, 71))
		self.f_asset_setprop.setMaximumSize(QtCore.QSize(16777215, 16777215))

		font = QtGui.QFont()
		font.setPointSize(8)
		self.f_asset_setprop.setFont(font)
		self.f_asset_setprop.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_asset_setprop.setStyleSheet(_fromUtf8("background-color: rgb(57, 57, 57)"))
		self.f_asset_setprop.setObjectName(_fromUtf8("f_asset_setprop"))
		self.verticalLayout_8.addWidget(self.f_asset_setprop)

		self.container_setext = QtGui.QWidget(self.splitter_2)
		self.container_setext.setObjectName(_fromUtf8("container_setext"))

		self.verticalLayout_9 = QtGui.QVBoxLayout(self.container_setext)
		self.verticalLayout_9.setObjectName(_fromUtf8("verticalLayout_9"))

		self.horizontalLayout_10 = QtGui.QHBoxLayout()
		self.horizontalLayout_10.setObjectName(_fromUtf8("horizontalLayout_10"))

		self.label_11 = QtGui.QLabel(self.container_setext)

		font = QtGui.QFont()
		font.setPointSize(11)
		font.setBold(True)
		font.setWeight(75)
		self.label_11.setFont(font)
		self.label_11.setStyleSheet(_fromUtf8("color: rgb(170, 170, 170); font-weight: bold"))
		self.label_11.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.label_11.setObjectName(_fromUtf8("label_11"))
		self.horizontalLayout_10.addWidget(self.label_11)

		spacerItem8 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_10.addItem(spacerItem8)

		self.setext_copy = QtGui.QPushButton(self.container_setext)
		self.setext_copy.setMaximumSize(QtCore.QSize(14, 14))
		self.setext_copy.setFocusPolicy(QtCore.Qt.NoFocus)
		self.setext_copy.setText(_fromUtf8(""))
		self.setext_copy.setIcon(icon1)
		self.setext_copy.setFlat(True)
		self.setext_copy.setObjectName(_fromUtf8("setext_copy"))
		self.horizontalLayout_10.addWidget(self.setext_copy)

		self.setext_paste = QtGui.QPushButton(self.container_setext)
		self.setext_paste.setMaximumSize(QtCore.QSize(14, 14))
		self.setext_paste.setFocusPolicy(QtCore.Qt.NoFocus)
		self.setext_paste.setText(_fromUtf8(""))
		self.setext_paste.setIcon(icon2)
		self.setext_paste.setFlat(True)
		self.setext_paste.setObjectName(_fromUtf8("setext_paste"))
		self.horizontalLayout_10.addWidget(self.setext_paste)
		self.verticalLayout_9.addLayout(self.horizontalLayout_10)

		self.f_asset_setext = TagEditor(self.container_setext)
		self.f_asset_setext.setMinimumSize(QtCore.QSize(0, 71))
		self.f_asset_setext.setMaximumSize(QtCore.QSize(16777215, 16777215))

		font = QtGui.QFont()
		font.setPointSize(8)
		self.f_asset_setext.setFont(font)
		self.f_asset_setext.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_asset_setext.setStyleSheet(_fromUtf8("background-color: rgb(57, 57, 57)"))
		self.f_asset_setext.setObjectName(_fromUtf8("f_asset_setext"))
		self.verticalLayout_9.addWidget(self.f_asset_setext)
		self.horizontalLayout_7.addWidget(self.splitter_2)

		self.splitter_3 = QtGui.QSplitter(self.Assets)
		self.splitter_3.setOrientation(QtCore.Qt.Vertical)
		self.splitter_3.setObjectName(_fromUtf8("splitter_3"))

		self.container_vfx = QtGui.QWidget(self.splitter_3)
		self.container_vfx.setObjectName(_fromUtf8("container_vfx"))

		self.verticalLayout_10 = QtGui.QVBoxLayout(self.container_vfx)
		self.verticalLayout_10.setMargin(0)
		self.verticalLayout_10.setObjectName(_fromUtf8("verticalLayout_10"))

		self.horizontalLayout_14 = QtGui.QHBoxLayout()
		self.horizontalLayout_14.setObjectName(_fromUtf8("horizontalLayout_14"))

		self.focalLengthLabel_36 = QtGui.QLabel(self.container_vfx)

		font = QtGui.QFont()
		font.setPointSize(11)
		font.setBold(True)
		font.setWeight(75)
		self.focalLengthLabel_36.setFont(font)
		self.focalLengthLabel_36.setStyleSheet(_fromUtf8("color: rgb(170, 170, 170); font-weight: bold"))
		self.focalLengthLabel_36.setObjectName(_fromUtf8("focalLengthLabel_36"))
		self.horizontalLayout_14.addWidget(self.focalLengthLabel_36)

		spacerItem9 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_14.addItem(spacerItem9)

		self.vfx_copy = QtGui.QPushButton(self.container_vfx)
		self.vfx_copy.setMinimumSize(QtCore.QSize(14, 14))
		self.vfx_copy.setMaximumSize(QtCore.QSize(16, 16777215))
		self.vfx_copy.setFocusPolicy(QtCore.Qt.NoFocus)
		self.vfx_copy.setText(_fromUtf8(""))
		self.vfx_copy.setIcon(icon1)
		self.vfx_copy.setFlat(True)
		self.vfx_copy.setObjectName(_fromUtf8("vfx_copy"))
		self.horizontalLayout_14.addWidget(self.vfx_copy)

		self.vfx_paste = QtGui.QPushButton(self.container_vfx)
		self.vfx_paste.setMinimumSize(QtCore.QSize(16, 14))
		self.vfx_paste.setMaximumSize(QtCore.QSize(16, 16777215))
		self.vfx_paste.setFocusPolicy(QtCore.Qt.NoFocus)
		self.vfx_paste.setText(_fromUtf8(""))
		self.vfx_paste.setIcon(icon2)
		self.vfx_paste.setFlat(True)
		self.vfx_paste.setObjectName(_fromUtf8("vfx_paste"))
		self.horizontalLayout_14.addWidget(self.vfx_paste)
		self.verticalLayout_10.addLayout(self.horizontalLayout_14)

		self.f_asset_vfx = TagEditor(self.container_vfx)
		self.f_asset_vfx.setMinimumSize(QtCore.QSize(0, 0))
		self.f_asset_vfx.setMaximumSize(QtCore.QSize(16777215, 16777215))

		font = QtGui.QFont()
		font.setPointSize(8)
		self.f_asset_vfx.setFont(font)
		self.f_asset_vfx.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_asset_vfx.setStyleSheet(_fromUtf8("background-color: rgb(57, 57, 57)"))
		self.f_asset_vfx.setObjectName(_fromUtf8("f_asset_vfx"))
		self.verticalLayout_10.addWidget(self.f_asset_vfx)

		self.container_vehicle = QtGui.QWidget(self.splitter_3)
		self.container_vehicle.setObjectName(_fromUtf8("container_vehicle"))

		self.verticalLayout_16 = QtGui.QVBoxLayout(self.container_vehicle)
		self.verticalLayout_16.setObjectName(_fromUtf8("verticalLayout_16"))

		self.horizontalLayout_17 = QtGui.QHBoxLayout()
		self.horizontalLayout_17.setObjectName(_fromUtf8("horizontalLayout_17"))

		self.focalLengthLabel_38 = QtGui.QLabel(self.container_vehicle)

		font = QtGui.QFont()
		font.setPointSize(11)
		font.setBold(True)
		font.setWeight(75)
		self.focalLengthLabel_38.setFont(font)
		self.focalLengthLabel_38.setStyleSheet(_fromUtf8("color: rgb(170, 170, 170); font-weight: bold"))
		self.focalLengthLabel_38.setObjectName(_fromUtf8("focalLengthLabel_38"))
		self.horizontalLayout_17.addWidget(self.focalLengthLabel_38)

		spacerItem10 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_17.addItem(spacerItem10)

		self.vehicle_copy = QtGui.QPushButton(self.container_vehicle)
		self.vehicle_copy.setMinimumSize(QtCore.QSize(14, 14))
		self.vehicle_copy.setMaximumSize(QtCore.QSize(16, 16777215))
		self.vehicle_copy.setFocusPolicy(QtCore.Qt.NoFocus)
		self.vehicle_copy.setText(_fromUtf8(""))
		self.vehicle_copy.setIcon(icon1)
		self.vehicle_copy.setFlat(True)
		self.vehicle_copy.setObjectName(_fromUtf8("vehicle_copy"))
		self.horizontalLayout_17.addWidget(self.vehicle_copy)

		self.vehicle_paste = QtGui.QPushButton(self.container_vehicle)
		self.vehicle_paste.setMinimumSize(QtCore.QSize(16, 14))
		self.vehicle_paste.setMaximumSize(QtCore.QSize(16, 16777215))
		self.vehicle_paste.setFocusPolicy(QtCore.Qt.NoFocus)
		self.vehicle_paste.setText(_fromUtf8(""))
		self.vehicle_paste.setIcon(icon2)
		self.vehicle_paste.setFlat(True)
		self.vehicle_paste.setObjectName(_fromUtf8("vehicle_paste"))
		self.horizontalLayout_17.addWidget(self.vehicle_paste)
		self.verticalLayout_16.addLayout(self.horizontalLayout_17)

		self.f_asset_vehicle = TagEditor(self.container_vehicle)
		self.f_asset_vehicle.setMinimumSize(QtCore.QSize(0, 40))
		self.f_asset_vehicle.setMaximumSize(QtCore.QSize(16777215, 50))

		font = QtGui.QFont()
		font.setPointSize(8)
		self.f_asset_vehicle.setFont(font)
		self.f_asset_vehicle.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_asset_vehicle.setStyleSheet(_fromUtf8("background-color: rgb(57, 57, 57)"))
		self.f_asset_vehicle.setObjectName(_fromUtf8("f_asset_vehicle"))
		self.verticalLayout_16.addWidget(self.f_asset_vehicle)
		self.horizontalLayout_7.addWidget(self.splitter_3)

		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/shotgun/entities/icon_Asset.png")), QtGui.QIcon.Normal, QtGui.QIcon.On)
		self.tabWidget.addTab(self.Assets, icon3, _fromUtf8(""))

		self.Shoot = QtGui.QWidget()
		self.Shoot.setObjectName(_fromUtf8("Shoot"))

		self.horizontalLayout_28 = QtGui.QHBoxLayout(self.Shoot)
		self.horizontalLayout_28.setObjectName(_fromUtf8("horizontalLayout_28"))

		self.verticalLayout_27 = QtGui.QVBoxLayout()
		self.verticalLayout_27.setObjectName(_fromUtf8("verticalLayout_27"))

		self.box_camera = QtGui.QFrame(self.Shoot)
		self.box_camera.setMinimumSize(QtCore.QSize(335, 0))
		self.box_camera.setMaximumSize(QtCore.QSize(300, 16777215))
		self.box_camera.setStyleSheet(_fromUtf8("background-color: rgb(70, 70, 70);"))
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
		font.setPointSize(12)
		font.setBold(True)
		font.setWeight(75)
		self.label_3.setFont(font)
		self.label_3.setStyleSheet(_fromUtf8("color: rgb(170, 170, 170); font-size: 12pt; font-weight: bold"))
		self.label_3.setObjectName(_fromUtf8("label_3"))
		self.horizontalLayout_18.addWidget(self.label_3)

		spacerItem11 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_18.addItem(spacerItem11)

		self.button_loadShotGroup = QtGui.QPushButton(self.box_camera)
		self.button_loadShotGroup.setMaximumSize(QtCore.QSize(20, 16777215))
		self.button_loadShotGroup.setFocusPolicy(QtCore.Qt.NoFocus)

		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(_fromUtf8("../../icons/icons/arrow/thin_right_8.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_loadShotGroup.setIcon(icon4)
		self.button_loadShotGroup.setFlat(True)
		self.button_loadShotGroup.setObjectName(_fromUtf8("button_loadShotGroup"))
		self.horizontalLayout_18.addWidget(self.button_loadShotGroup)

		self.button_cameraAttachment = QtGui.QPushButton(self.box_camera)
		self.button_cameraAttachment.setMaximumSize(QtCore.QSize(20, 20))
		self.button_cameraAttachment.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_cameraAttachment.setText(_fromUtf8(""))

		icon5 = QtGui.QIcon()
		icon5.addPixmap(QtGui.QPixmap(_fromUtf8("../../icons/fileicons/image.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_cameraAttachment.setIcon(icon5)
		self.button_cameraAttachment.setFlat(True)
		self.button_cameraAttachment.setObjectName(_fromUtf8("button_cameraAttachment"))
		self.horizontalLayout_18.addWidget(self.button_cameraAttachment)
		self.verticalLayout_17.addLayout(self.horizontalLayout_18)

		self.horizontalLayout_19 = QtGui.QHBoxLayout()
		self.horizontalLayout_19.setSpacing(7)
		self.horizontalLayout_19.setObjectName(_fromUtf8("horizontalLayout_19"))

		self.label_13 = QtGui.QLabel(self.box_camera)
		self.label_13.setMinimumSize(QtCore.QSize(36, 0))

		font = QtGui.QFont()
		font.setPointSize(9)
		font.setBold(True)
		font.setWeight(75)
		self.label_13.setFont(font)
		self.label_13.setStyleSheet(_fromUtf8("font-size:9pt; font-weight:bold"))
		self.label_13.setObjectName(_fromUtf8("label_13"))
		self.horizontalLayout_19.addWidget(self.label_13)

		self.shot_group = QtGui.QLineEdit(self.box_camera)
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
		self.f_sm_camera.setStyleSheet(_fromUtf8("background-color: rgb(57, 57, 57);"))
		self.f_sm_camera.setTabChangesFocus(True)
		self.f_sm_camera.setObjectName(_fromUtf8("f_sm_camera"))
		self.verticalLayout_18.addWidget(self.f_sm_camera)
		self.horizontalLayout_13.addLayout(self.verticalLayout_18)

		self.verticalLayout_20 = QtGui.QVBoxLayout()
		self.verticalLayout_20.setObjectName(_fromUtf8("verticalLayout_20"))

		self.label_12 = QtGui.QLabel(self.box_camera)

		font = QtGui.QFont()
		font.setPointSize(9)
		font.setBold(True)
		font.setWeight(75)
		self.label_12.setFont(font)
		self.label_12.setStyleSheet(_fromUtf8("font-size:9pt; font-weight:bold"))
		self.label_12.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.label_12.setObjectName(_fromUtf8("label_12"))
		self.verticalLayout_20.addWidget(self.label_12)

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

		self.label_17 = QtGui.QLabel(self.box_camera)
		self.label_17.setEnabled(False)

		font = QtGui.QFont()
		font.setPointSize(9)
		font.setBold(True)
		font.setWeight(75)
		self.label_17.setFont(font)
		self.label_17.setStyleSheet(_fromUtf8("font-size:9pt; font-weight:bold"))
		self.label_17.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.label_17.setObjectName(_fromUtf8("label_17"))
		self.verticalLayout_20.addWidget(self.label_17)

		self.f_sm_mocoXXX = CompletionTextEdit(self.box_camera)
		self.f_sm_mocoXXX.setEnabled(False)

		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_sm_mocoXXX.setFont(font)
		self.f_sm_mocoXXX.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_mocoXXX.setStyleSheet(_fromUtf8("background-color: rgb(57, 57, 57);"))
		self.f_sm_mocoXXX.setTabChangesFocus(True)
		self.f_sm_mocoXXX.setObjectName(_fromUtf8("f_sm_mocoXXX"))
		self.verticalLayout_20.addWidget(self.f_sm_mocoXXX)
		self.horizontalLayout_13.addLayout(self.verticalLayout_20)
		self.verticalLayout_17.addLayout(self.horizontalLayout_13)
		self.verticalLayout_27.addWidget(self.box_camera)
		self.horizontalLayout_28.addLayout(self.verticalLayout_27)

		spacerItem12 = QtGui.QSpacerItem(215, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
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
		self.box_post.setStyleSheet(_fromUtf8("background-color: rgb(70, 70, 70);"))
		self.box_post.setFrameShape(QtGui.QFrame.StyledPanel)
		self.box_post.setFrameShadow(QtGui.QFrame.Plain)
		self.box_post.setObjectName(_fromUtf8("box_post"))

		self.verticalLayout_24 = QtGui.QVBoxLayout(self.box_post)
		self.verticalLayout_24.setContentsMargins(-1, 4, -1, -1)
		self.verticalLayout_24.setObjectName(_fromUtf8("verticalLayout_24"))

		self.horizontalLayout_24 = QtGui.QHBoxLayout()
		self.horizontalLayout_24.setObjectName(_fromUtf8("horizontalLayout_24"))

		self.label_14 = QtGui.QLabel(self.box_post)
		self.label_14.setEnabled(True)

		font = QtGui.QFont()
		font.setPointSize(12)
		font.setBold(True)
		font.setWeight(75)
		self.label_14.setFont(font)
		self.label_14.setStyleSheet(_fromUtf8("color: rgb(170, 170, 170); font-size: 12pt; font-weight: bold"))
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
		self.f_vfx_chromakey.setEnabled(False)
		self.f_vfx_chromakey.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_chromakey.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_chromakey.setObjectName(_fromUtf8("f_vfx_chromakey"))
		self.verticalLayout_25.addWidget(self.f_vfx_chromakey)

		self.f_vfx_setextension = QtGui.QCheckBox(self.box_post)
		self.f_vfx_setextension.setEnabled(False)
		self.f_vfx_setextension.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_setextension.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_setextension.setObjectName(_fromUtf8("f_vfx_setextension"))
		self.verticalLayout_25.addWidget(self.f_vfx_setextension)

		self.f_vfx_rigremoval = QtGui.QCheckBox(self.box_post)
		self.f_vfx_rigremoval.setEnabled(False)
		self.f_vfx_rigremoval.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_rigremoval.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_rigremoval.setObjectName(_fromUtf8("f_vfx_rigremoval"))
		self.verticalLayout_25.addWidget(self.f_vfx_rigremoval)
		self.horizontalLayout_27.addLayout(self.verticalLayout_25)

		self.verticalLayout_26 = QtGui.QVBoxLayout()
		self.verticalLayout_26.setObjectName(_fromUtf8("verticalLayout_26"))

		self.f_vfx_roto = QtGui.QCheckBox(self.box_post)
		self.f_vfx_roto.setEnabled(False)
		self.f_vfx_roto.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_roto.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_roto.setObjectName(_fromUtf8("f_vfx_roto"))
		self.verticalLayout_26.addWidget(self.f_vfx_roto)

		self.f_vfx_tracking = QtGui.QCheckBox(self.box_post)
		self.f_vfx_tracking.setEnabled(False)
		self.f_vfx_tracking.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_tracking.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_tracking.setObjectName(_fromUtf8("f_vfx_tracking"))
		self.verticalLayout_26.addWidget(self.f_vfx_tracking)

		self.f_vfx_prep = QtGui.QCheckBox(self.box_post)
		self.f_vfx_prep.setEnabled(False)
		self.f_vfx_prep.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_prep.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_prep.setObjectName(_fromUtf8("f_vfx_prep"))
		self.verticalLayout_26.addWidget(self.f_vfx_prep)

		spacerItem14 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_26.addItem(spacerItem14)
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

		spacerItem15 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_28.addItem(spacerItem15)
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

		self.f_vfx_mattepainting = QtGui.QCheckBox(self.box_post)
		self.f_vfx_mattepainting.setEnabled(False)
		self.f_vfx_mattepainting.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_mattepainting.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_mattepainting.setObjectName(_fromUtf8("f_vfx_mattepainting"))
		self.verticalLayout_29.addWidget(self.f_vfx_mattepainting)

		spacerItem16 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_29.addItem(spacerItem16)
		self.horizontalLayout_27.addLayout(self.verticalLayout_29)

		spacerItem17 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_27.addItem(spacerItem17)
		self.verticalLayout_24.addLayout(self.horizontalLayout_27)

		self.label_18 = QtGui.QLabel(self.box_post)

		font = QtGui.QFont()
		font.setPointSize(9)
		font.setBold(True)
		font.setWeight(75)
		self.label_18.setFont(font)
		self.label_18.setStyleSheet(_fromUtf8("font-size:9pt; font-weight:bold"))
		self.label_18.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.label_18.setObjectName(_fromUtf8("label_18"))
		self.verticalLayout_24.addWidget(self.label_18)

		self.f_sm_mattepaint = ComboBox(self.box_post)
		self.f_sm_mattepaint.setEnabled(True)

		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_sm_mattepaint.setFont(font)
		self.f_sm_mattepaint.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.f_sm_mattepaint.setStyleSheet(_fromUtf8("QComboBox {\n"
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
		self.f_sm_mattepaint.setEditable(False)
		self.f_sm_mattepaint.setSizeAdjustPolicy(QtGui.QComboBox.AdjustToMinimumContentsLength)
		self.f_sm_mattepaint.setObjectName(_fromUtf8("f_sm_mattepaint"))
		self.f_sm_mattepaint.addItem(_fromUtf8(""))
		self.f_sm_mattepaint.setItemText(0, _fromUtf8(""))
		self.f_sm_mattepaint.addItem(_fromUtf8(""))
		self.f_sm_mattepaint.addItem(_fromUtf8(""))
		self.f_sm_mattepaint.addItem(_fromUtf8(""))
		self.verticalLayout_24.addWidget(self.f_sm_mattepaint)

		self.label_19 = QtGui.QLabel(self.box_post)

		font = QtGui.QFont()
		font.setPointSize(9)
		font.setBold(True)
		font.setWeight(75)
		self.label_19.setFont(font)
		self.label_19.setStyleSheet(_fromUtf8("font-size:9pt; font-weight:bold"))
		self.label_19.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.label_19.setObjectName(_fromUtf8("label_19"))
		self.verticalLayout_24.addWidget(self.label_19)

		self.f_sm_vfx = CompletionTextEdit(self.box_post)
		self.f_sm_vfx.setEnabled(True)

		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_sm_vfx.setFont(font)
		self.f_sm_vfx.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_vfx.setStyleSheet(_fromUtf8("background-color: rgb(57, 57, 57);"))
		self.f_sm_vfx.setTabChangesFocus(True)
		self.f_sm_vfx.setObjectName(_fromUtf8("f_sm_vfx"))
		self.verticalLayout_24.addWidget(self.f_sm_vfx)
		self.verticalLayout_30.addWidget(self.box_post)

		spacerItem18 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_30.addItem(spacerItem18)
		self.horizontalLayout_15.addLayout(self.verticalLayout_30)

		spacerItem19 = QtGui.QSpacerItem(252, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_15.addItem(spacerItem19)

		icon8 = QtGui.QIcon()
		icon8.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/icons/tasks/comp_12.png")), QtGui.QIcon.Normal, QtGui.QIcon.On)
		self.tabWidget.addTab(self.Post, icon8, _fromUtf8(""))
		self.verticalLayout_4.addWidget(self.splitter_4)
		self.scrollArea.setWidget(self.scrollAreaWidgetContents)
		self.verticalLayout_12.addWidget(self.scrollArea)

		self.shotList_scrollArea = QtGui.QScrollArea(self.splitter_5)
		self.shotList_scrollArea.setEnabled(True)
		self.shotList_scrollArea.setFocusPolicy(QtCore.Qt.NoFocus)
		self.shotList_scrollArea.setFrameShape(QtGui.QFrame.Panel)
		self.shotList_scrollArea.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.shotList_scrollArea.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.shotList_scrollArea.setWidgetResizable(True)
		self.shotList_scrollArea.setObjectName(_fromUtf8("shotList_scrollArea"))

		self.shotList_scrollArea_2 = QtGui.QWidget()
		self.shotList_scrollArea_2.setGeometry(QtCore.QRect(0, 0, 647, 733))
		self.shotList_scrollArea_2.setObjectName(_fromUtf8("shotList_scrollArea_2"))

		self.horizontalLayout_8 = QtGui.QHBoxLayout(self.shotList_scrollArea_2)
		self.horizontalLayout_8.setContentsMargins(0, 0, 7, 0)
		self.horizontalLayout_8.setSpacing(0)
		self.horizontalLayout_8.setObjectName(_fromUtf8("horizontalLayout_8"))

		self.mainFrame_shotList = QtGui.QWidget(self.shotList_scrollArea_2)
		self.mainFrame_shotList.setEnabled(True)
		self.mainFrame_shotList.setFocusPolicy(QtCore.Qt.NoFocus)
		self.mainFrame_shotList.setObjectName(_fromUtf8("mainFrame_shotList"))

		self.verticalLayout_5 = QtGui.QVBoxLayout(self.mainFrame_shotList)
		self.verticalLayout_5.setMargin(0)
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.shotList_header = QtGui.QWidget(self.mainFrame_shotList)
		self.shotList_header.setEnabled(True)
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

		spacerItem20 = QtGui.QSpacerItem(469, 19, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem20)

		self.fontSizeButton = QtGui.QPushButton(self.shotList_header)
		self.fontSizeButton.setEnabled(True)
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
		self.helpButton.setEnabled(True)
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
		self.verticalLayout_5.addWidget(self.shotList_header)

		self.previewSplitter = StatefulSplitter(self.mainFrame_shotList)
		self.previewSplitter.setEnabled(True)
		self.previewSplitter.setOrientation(QtCore.Qt.Vertical)
		self.previewSplitter.setObjectName(_fromUtf8("previewSplitter"))

		self.layoutWidget1 = QtGui.QWidget(self.previewSplitter)
		self.layoutWidget1.setEnabled(True)
		self.layoutWidget1.setObjectName(_fromUtf8("layoutWidget1"))

		self.BOTTOM_SHITBANG = QtGui.QVBoxLayout(self.layoutWidget1)
		self.BOTTOM_SHITBANG.setObjectName(_fromUtf8("BOTTOM_SHITBANG"))

		self.placeholder_shot_tab = QtGui.QLabel(self.layoutWidget1)
		self.placeholder_shot_tab.setEnabled(True)
		self.placeholder_shot_tab.setObjectName(_fromUtf8("placeholder_shot_tab"))
		self.BOTTOM_SHITBANG.addWidget(self.placeholder_shot_tab)

		self.f_id = QtGui.QLineEdit(self.layoutWidget1)
		self.f_id.setEnabled(True)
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
		self.stupidStuff.setEnabled(True)
		self.stupidStuff.setObjectName(_fromUtf8("stupidStuff"))

		self.verticalLayout_15 = QtGui.QVBoxLayout(self.stupidStuff)
		self.verticalLayout_15.setMargin(0)
		self.verticalLayout_15.setObjectName(_fromUtf8("verticalLayout_15"))

		self.horizontalLayout_11 = QtGui.QHBoxLayout()
		self.horizontalLayout_11.setObjectName(_fromUtf8("horizontalLayout_11"))

		self.titleWidget = QtGui.QWidget(self.stupidStuff)
		self.titleWidget.setEnabled(True)
		self.titleWidget.setMaximumSize(QtCore.QSize(720, 33))
		self.titleWidget.setObjectName(_fromUtf8("titleWidget"))

		self.horizontalLayout_5 = QtGui.QHBoxLayout(self.titleWidget)
		self.horizontalLayout_5.setMargin(0)
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.f_title = LineEdit(self.titleWidget)
		self.f_title.setEnabled(True)
		self.f_title.setMinimumSize(QtCore.QSize(345, 0))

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
		self.f_title.setStyleSheet(_fromUtf8("font-size:12pt; color:rgb(230,230,230)"))
		self.f_title.setFrame(False)
		self.f_title.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.f_title.setObjectName(_fromUtf8("f_title"))
		self.horizontalLayout_5.addWidget(self.f_title)

		spacerItem21 = QtGui.QSpacerItem(209, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_5.addItem(spacerItem21)

		self.label_length = QtGui.QLabel(self.titleWidget)
		self.label_length.setEnabled(True)
		self.label_length.setStyleSheet(_fromUtf8("font-size:11pt; color:rgb(230,230,230)"))
		self.label_length.setText(_fromUtf8(""))
		self.label_length.setObjectName(_fromUtf8("label_length"))
		self.horizontalLayout_5.addWidget(self.label_length)
		self.horizontalLayout_11.addWidget(self.titleWidget)

		self.breakdown_same = QtGui.QPushButton(self.stupidStuff)
		self.breakdown_same.setEnabled(True)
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

		self.breakdown_reject = QtGui.QPushButton(self.stupidStuff)
		self.breakdown_reject.setEnabled(True)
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

		self.breakdown_missing = QtGui.QPushButton(self.stupidStuff)
		self.breakdown_missing.setEnabled(True)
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

		self.breakdown_clear = QtGui.QPushButton(self.stupidStuff)
		self.breakdown_clear.setEnabled(True)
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

		spacerItem22 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_11.addItem(spacerItem22)
		self.verticalLayout_15.addLayout(self.horizontalLayout_11)
		self.verticalLayout_5.addWidget(self.stupidStuff)
		self.horizontalLayout_8.addWidget(self.mainFrame_shotList)
		self.shotList_scrollArea.setWidget(self.shotList_scrollArea_2)
		self.horizontalLayout_12.addWidget(self.splitter_5)

		self.actionSetFocus_anim = QtGui.QAction(Form)
		self.actionSetFocus_anim.setObjectName(_fromUtf8("actionSetFocus_anim"))

		self.retranslateUi(Form)
		self.tabWidget.setCurrentIndex(1)
		self.f_location.setCurrentIndex(0)
		self.f_time_of_day.setCurrentIndex(0)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.f_code.setText(_translate("Form", "q001.0_s001.0", None))
		self.gridCombo.setStatusTip(_translate("Form", "Select shot to display, out of the list of shots that match the current filters.", None))
		self.button_create_take.setText(_translate("Form", " QTake", None))
		self.button_edit.setText(_translate("Form", "Edit", None))
		self.label_8.setText(_translate("Form", "Comments/Tags", None))
		self.f_sm_notes.setStatusTip(_translate("Form", "Alt+N - This will be converted into Notes - equivalent to ActionPoints in FilmTracker", None))
		self.f_sm_notes.setHtml(_translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\"><br /></span></p></body></html>", None))
		self.label_2.setText(_translate("Form", "Animation Comments", None))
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
		self.focalLengthLabel_37.setText(_translate("Form", "Char", None))
		self.puppet_copy.setToolTip(_translate("Form", "Copy ALL assets", None))
		self.puppet_copy.setStatusTip(_translate("Form", "Copy ALL assets", None))
		self.puppet_paste.setToolTip(_translate("Form", "Paste puppets", None))
		self.puppet_paste.setStatusTip(_translate("Form", "Paste puppets", None))
		self.label_9.setText(_translate("Form", "Props", None))
		self.prop_copy.setToolTip(_translate("Form", "Copy ALL assets", None))
		self.prop_copy.setStatusTip(_translate("Form", "Copy ALL assets", None))
		self.prop_paste.setToolTip(_translate("Form", "Paste props", None))
		self.prop_paste.setStatusTip(_translate("Form", "Paste props", None))
		self.label_4.setText(_translate("Form", "Set", None))
		self.set_copy.setToolTip(_translate("Form", "Copy ALL assets", None))
		self.set_copy.setStatusTip(_translate("Form", "Copy ALL assets", None))
		self.set_paste.setToolTip(_translate("Form", "Paste props", None))
		self.set_paste.setStatusTip(_translate("Form", "Paste props", None))
		self.label_10.setToolTip(_translate("Form", "Assign Vehicles, SetDress, Vfx etc to selected shot", None))
		self.label_10.setStatusTip(_translate("Form", "Assign Vehicles, SetDress, Vfx etc to selected shot", None))
		self.label_10.setText(_translate("Form", "SetProps", None))
		self.setdress_copy.setToolTip(_translate("Form", "Copy ALL assets", None))
		self.setdress_copy.setStatusTip(_translate("Form", "Copy ALL assets", None))
		self.setdress_paste.setToolTip(_translate("Form", "Paste Vehicles, SetDress, Vfx, etc", None))
		self.setdress_paste.setStatusTip(_translate("Form", "Paste Vehicles, SetDress, Vfx, etc", None))
		self.f_asset_setprop.setToolTip(_translate("Form", "Assign Vehicles, SetDress, Vfx etc to selected shot", None))
		self.f_asset_setprop.setStatusTip(_translate("Form", "Assign Vehicles, SetDress, Vfx etc to selected shot", None))
		self.label_11.setToolTip(_translate("Form", "Assign Vehicles, SetDress, Vfx etc to selected shot", None))
		self.label_11.setStatusTip(_translate("Form", "Assign Vehicles, SetDress, Vfx etc to selected shot", None))
		self.label_11.setText(_translate("Form", "3d SetExtensions", None))
		self.setext_copy.setToolTip(_translate("Form", "Copy ALL assets", None))
		self.setext_copy.setStatusTip(_translate("Form", "Copy ALL assets", None))
		self.setext_paste.setToolTip(_translate("Form", "Paste Vehicles, SetDress, Vfx, etc", None))
		self.setext_paste.setStatusTip(_translate("Form", "Paste Vehicles, SetDress, Vfx, etc", None))
		self.f_asset_setext.setToolTip(_translate("Form", "Assign Vehicles, SetDress, Vfx etc to selected shot", None))
		self.f_asset_setext.setStatusTip(_translate("Form", "Assign Vehicles, SetDress, Vfx etc to selected shot", None))
		self.focalLengthLabel_36.setText(_translate("Form", "Vfx", None))
		self.vfx_copy.setToolTip(_translate("Form", "Copy ALL assets", None))
		self.vfx_copy.setStatusTip(_translate("Form", "Copy ALL assets", None))
		self.vfx_paste.setToolTip(_translate("Form", "Paste puppets", None))
		self.vfx_paste.setStatusTip(_translate("Form", "Paste puppets", None))
		self.focalLengthLabel_38.setText(_translate("Form", "Vehicles", None))
		self.vehicle_copy.setToolTip(_translate("Form", "Copy ALL assets", None))
		self.vehicle_copy.setStatusTip(_translate("Form", "Copy ALL assets", None))
		self.vehicle_paste.setToolTip(_translate("Form", "Paste puppets", None))
		self.vehicle_paste.setStatusTip(_translate("Form", "Paste puppets", None))
		self.tabWidget.setTabText(self.tabWidget.indexOf(self.Assets), _translate("Form", "Assets", None))
		self.label_3.setText(_translate("Form", "Camera", None))
		self.button_loadShotGroup.setToolTip(_translate("Form", "Load all shots belonging to same Shot Group as current", None))
		self.button_loadShotGroup.setStatusTip(_translate("Form", "Load all shots belonging to same Shot Group as current", None))
		self.button_loadShotGroup.setText(_translate("Form", ">", None))
		self.label_13.setText(_translate("Form", "Same as", None))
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
		self.label_15.setText(_translate("Form", "Camera/Light Notes", None))
		self.f_sm_camera.setStatusTip(_translate("Form", "Alt+C - Notes for the camera crew", None))
		self.f_sm_camera.setHtml(_translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\"><br /></span></p></body></html>", None))
		self.label_12.setText(_translate("Form", "Camera Move", None))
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
		self.label_17.setText(_translate("Form", "Moco Notes", None))
		self.f_sm_mocoXXX.setStatusTip(_translate("Form", "Alt+M - Camera moves", None))
		self.f_sm_mocoXXX.setHtml(_translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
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
		self.f_vfx_prep.setText(_translate("Form", "Prep", None))
		self.f_vfx_deflicker.setText(_translate("Form", "Deflick", None))
		self.f_vfx_5k.setText(_translate("Form", "5k", None))
		self.f_vfx_cg.setText(_translate("Form", "CG", None))
		self.f_vfx_comp.setText(_translate("Form", "Comp", None))
		self.f_vfx_backdrop.setText(_translate("Form", "Backdrop", None))
		self.f_vfx_mattepainting.setText(_translate("Form", "Mattepaint", None))
		self.label_18.setText(_translate("Form", "Mattepaint", None))
		self.f_sm_mattepaint.setItemText(1, _translate("Form", "Good Painting", None))
		self.f_sm_mattepaint.setItemText(2, _translate("Form", "Bad Painting", None))
		self.f_sm_mattepaint.setItemText(3, _translate("Form", "Ugly Painting", None))
		self.label_19.setText(_translate("Form", "Vfx Notes", None))
		self.f_sm_vfx.setStatusTip(_translate("Form", "Alt+V", None))
		self.f_sm_vfx.setHtml(_translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\"><br /></span></p></body></html>", None))
		self.tabWidget.setTabText(self.tabWidget.indexOf(self.Post), _translate("Form", "Post", None))
		self.placeholder_shot_tab.setText(_translate("Form", "PLACEHOLDER SHOT TAB", None))
		self.f_title.setStatusTip(_translate("Form", "Alt+I", None))
		self.f_title.setWhatsThis(_translate("Form", "Ql", None))
		self.breakdown_same.setText(_translate("Form", "  Same  ", None))
		self.breakdown_reject.setText(_translate("Form", "  Reject  ", None))
		self.breakdown_missing.setText(_translate("Form", "  Missing  ", None))
		self.breakdown_clear.setText(_translate("Form", "  Clear  ", None))
		self.actionSetFocus_anim.setText(_translate("Form", "setFocus_anim", None))
		self.actionSetFocus_anim.setShortcut(_translate("Form", "Alt+A", None))

from qshot.entities.shot.form.shotform_widgets import ComboBox, CompletionTextEdit, LineEdit
from qshot.gui.widgets.tagEditor import TagEditor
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

