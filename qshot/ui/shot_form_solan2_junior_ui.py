
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_Form(object):
	def setupUi(self, Form):
		Form.setObjectName(_fromUtf8("Form"))

		Form.resize(993, 817)
		Form.setMaximumSize(QtCore.QSize(16777215, 16777215))
		Form.setStyleSheet(_fromUtf8(""))
		self.verticalLayout_4 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_4.setContentsMargins(0, -1, -1, -1)
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.main_scrollArea = QtGui.QScrollArea(Form)
		self.main_scrollArea.setFocusPolicy(QtCore.Qt.NoFocus)
		self.main_scrollArea.setFrameShape(QtGui.QFrame.Panel)
		self.main_scrollArea.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.main_scrollArea.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.main_scrollArea.setWidgetResizable(True)
		self.main_scrollArea.setObjectName(_fromUtf8("main_scrollArea"))

		self.scrollAreaWidgetContents_3 = QtGui.QWidget()
		self.scrollAreaWidgetContents_3.setGeometry(QtCore.QRect(0, 0, 982, 797))
		self.scrollAreaWidgetContents_3.setObjectName(_fromUtf8("scrollAreaWidgetContents_3"))

		self.horizontalLayout_8 = QtGui.QHBoxLayout(self.scrollAreaWidgetContents_3)
		self.horizontalLayout_8.setMargin(0)
		self.horizontalLayout_8.setObjectName(_fromUtf8("horizontalLayout_8"))

		self.left_scrollArea = QtGui.QScrollArea(self.scrollAreaWidgetContents_3)
		self.left_scrollArea.setMinimumSize(QtCore.QSize(334, 0))
		self.left_scrollArea.setMaximumSize(QtCore.QSize(332, 16777215))
		self.left_scrollArea.setFocusPolicy(QtCore.Qt.NoFocus)
		self.left_scrollArea.setFrameShape(QtGui.QFrame.NoFrame)
		self.left_scrollArea.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOn)
		self.left_scrollArea.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.left_scrollArea.setWidgetResizable(True)
		self.left_scrollArea.setObjectName(_fromUtf8("left_scrollArea"))

		self.scrollAreaWidgetContents = QtGui.QWidget()
		self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, -247, 384, 1044))
		self.scrollAreaWidgetContents.setObjectName(_fromUtf8("scrollAreaWidgetContents"))

		self.verticalLayout_12 = QtGui.QVBoxLayout(self.scrollAreaWidgetContents)
		self.verticalLayout_12.setSpacing(0)
		self.verticalLayout_12.setContentsMargins(0, 0, 20, 0)
		self.verticalLayout_12.setObjectName(_fromUtf8("verticalLayout_12"))

		self.widget = QtGui.QWidget(self.scrollAreaWidgetContents)
		self.widget.setStyleSheet(_fromUtf8(""))
		self.widget.setObjectName(_fromUtf8("widget"))

		self.verticalLayout_7 = QtGui.QVBoxLayout(self.widget)
		self.verticalLayout_7.setMargin(0)
		self.verticalLayout_7.setMargin(0)
		self.verticalLayout_7.setObjectName(_fromUtf8("verticalLayout_7"))

		self.line_3 = QtGui.QFrame(self.widget)
		self.line_3.setFrameShape(QtGui.QFrame.HLine)
		self.line_3.setFrameShadow(QtGui.QFrame.Sunken)
		self.line_3.setObjectName(_fromUtf8("line_3"))

		self.verticalLayout_7.addWidget(self.line_3)
		self.horizontalLayout_14 = QtGui.QHBoxLayout()
		self.horizontalLayout_14.setObjectName(_fromUtf8("horizontalLayout_14"))

		self.f_code = QtGui.QLabel(self.widget)
		self.f_code.setMinimumSize(QtCore.QSize(0, 29))
		font = QtGui.QFont()
		font.setPointSize(20)
		font.setWeight(75)
		font.setBold(True)
		self.f_code.setFont(font)
		self.f_code.setStyleSheet(_fromUtf8("color: rgb(250, 250, 250);"))
		self.f_code.setObjectName(_fromUtf8("f_code"))

		self.horizontalLayout_14.addWidget(self.f_code)
		spacerItem = QtGui.QSpacerItem(84, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_14.addItem(spacerItem)
		self.verticalLayout_7.addLayout(self.horizontalLayout_14)
		self.infoFrame = QtGui.QFrame(self.widget)
		self.infoFrame.setMinimumSize(QtCore.QSize(0, 0))
		self.infoFrame.setMaximumSize(QtCore.QSize(720, 666))
		self.infoFrame.setFrameShape(QtGui.QFrame.NoFrame)
		self.infoFrame.setFrameShadow(QtGui.QFrame.Raised)
		self.infoFrame.setObjectName(_fromUtf8("infoFrame"))

		self.horizontalLayout_5 = QtGui.QHBoxLayout(self.infoFrame)
		self.horizontalLayout_5.setMargin(0)
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.f_title = LineEdit(self.infoFrame)
		self.f_title.setMinimumSize(QtCore.QSize(345, 0))
		palette = QtGui.QPalette()
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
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
		brush = QtGui.QBrush(QtGui.QColor(240, 240, 240))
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
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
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
		brush = QtGui.QBrush(QtGui.QColor(240, 240, 240))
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
		brush = QtGui.QBrush(QtGui.QColor(33, 33, 33))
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
		brush = QtGui.QBrush(QtGui.QColor(33, 33, 33))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Text, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.BrightText, brush)
		brush = QtGui.QBrush(QtGui.QColor(33, 33, 33))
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
		font = QtGui.QFont()
		font.setPointSize(11)
		font.setWeight(75)
		font.setBold(True)
		self.f_title.setFont(font)
		self.f_title.setAutoFillBackground(True)
		self.f_title.setFrame(False)
		self.f_title.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.f_title.setObjectName(_fromUtf8("f_title"))

		self.horizontalLayout_5.addWidget(self.f_title)
		spacerItem1 = QtGui.QSpacerItem(209, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_5.addItem(spacerItem1)
		self.label_length = QtGui.QLabel(self.infoFrame)
		font = QtGui.QFont()
		font.setPointSize(12)
		self.label_length.setFont(font)
		self.label_length.setText(_fromUtf8(""))
		self.label_length.setObjectName(_fromUtf8("label_length"))

		self.horizontalLayout_5.addWidget(self.label_length)
		self.verticalLayout_7.addWidget(self.infoFrame)
		self.solan_demoFrame = QtGui.QFrame(self.widget)
		self.solan_demoFrame.setMinimumSize(QtCore.QSize(0, 0))
		self.solan_demoFrame.setMaximumSize(QtCore.QSize(320, 16777215))
		self.solan_demoFrame.setFrameShape(QtGui.QFrame.NoFrame)
		self.solan_demoFrame.setFrameShadow(QtGui.QFrame.Raised)
		self.solan_demoFrame.setObjectName(_fromUtf8("solan_demoFrame"))

		self.verticalLayout_14 = QtGui.QVBoxLayout(self.solan_demoFrame)
		self.verticalLayout_14.setObjectName(_fromUtf8("verticalLayout_14"))

		self.label_9 = QtGui.QLabel(self.solan_demoFrame)
		font = QtGui.QFont()
		font.setWeight(75)
		font.setBold(True)
		self.label_9.setFont(font)
		self.label_9.setObjectName(_fromUtf8("label_9"))

		self.verticalLayout_14.addWidget(self.label_9)
		self.f_sm_passes = CompletionTextEdit(self.solan_demoFrame)
		self.f_sm_passes.setMinimumSize(QtCore.QSize(0, 71))
		self.f_sm_passes.setMaximumSize(QtCore.QSize(16777215, 16777215))
		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_sm_passes.setFont(font)
		self.f_sm_passes.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_passes.setStatusTip(_fromUtf8(""))
		self.f_sm_passes.setTabChangesFocus(False)
		self.f_sm_passes.setObjectName(_fromUtf8("f_sm_passes"))

		self.verticalLayout_14.addWidget(self.f_sm_passes)
		self.verticalLayout_18 = QtGui.QVBoxLayout()
		self.verticalLayout_18.setObjectName(_fromUtf8("verticalLayout_18"))

		self.horizontalLayout_10 = QtGui.QHBoxLayout()
		self.horizontalLayout_10.setObjectName(_fromUtf8("horizontalLayout_10"))

		self.label_3 = QtGui.QLabel(self.solan_demoFrame)
		font = QtGui.QFont()
		font.setWeight(75)
		font.setBold(True)
		self.label_3.setFont(font)
		self.label_3.setObjectName(_fromUtf8("label_3"))

		self.horizontalLayout_10.addWidget(self.label_3)
		spacerItem2 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_10.addItem(spacerItem2)
		self.label_13 = QtGui.QLabel(self.solan_demoFrame)
		self.label_13.setObjectName(_fromUtf8("label_13"))

		self.horizontalLayout_10.addWidget(self.label_13)
		self.rb_dialogueUnknown = QtGui.QRadioButton(self.solan_demoFrame)
		self.rb_dialogueUnknown.setFocusPolicy(QtCore.Qt.NoFocus)
		self.rb_dialogueUnknown.setChecked(True)
		self.rb_dialogueUnknown.setObjectName(_fromUtf8("rb_dialogueUnknown"))

		self.horizontalLayout_10.addWidget(self.rb_dialogueUnknown)
		self.rb_dialogueYes = QtGui.QRadioButton(self.solan_demoFrame)
		self.rb_dialogueYes.setFocusPolicy(QtCore.Qt.NoFocus)
		self.rb_dialogueYes.setObjectName(_fromUtf8("rb_dialogueYes"))

		self.horizontalLayout_10.addWidget(self.rb_dialogueYes)
		self.rb_dialogueNo = QtGui.QRadioButton(self.solan_demoFrame)
		self.rb_dialogueNo.setFocusPolicy(QtCore.Qt.NoFocus)
		self.rb_dialogueNo.setObjectName(_fromUtf8("rb_dialogueNo"))

		self.horizontalLayout_10.addWidget(self.rb_dialogueNo)
		self.verticalLayout_18.addLayout(self.horizontalLayout_10)
		self.f_sm_anim = CompletionTextEdit(self.solan_demoFrame)
		self.f_sm_anim.setMinimumSize(QtCore.QSize(0, 71))
		self.f_sm_anim.setMaximumSize(QtCore.QSize(16777215, 16777215))
		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_sm_anim.setFont(font)
		self.f_sm_anim.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_anim.setTabChangesFocus(True)
		self.f_sm_anim.setObjectName(_fromUtf8("f_sm_anim"))

		self.verticalLayout_18.addWidget(self.f_sm_anim)
		self.verticalLayout_14.addLayout(self.verticalLayout_18)
		self.label_14 = QtGui.QLabel(self.solan_demoFrame)
		font = QtGui.QFont()
		font.setWeight(75)
		font.setBold(True)
		self.label_14.setFont(font)
		self.label_14.setObjectName(_fromUtf8("label_14"))

		self.verticalLayout_14.addWidget(self.label_14)
		self.f_sm_notes = CompletionTextEdit(self.solan_demoFrame)
		self.f_sm_notes.setMinimumSize(QtCore.QSize(0, 0))
		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_sm_notes.setFont(font)
		self.f_sm_notes.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_notes.setToolTip(_fromUtf8(""))
		self.f_sm_notes.setStyleSheet(_fromUtf8("a:hover {\n"
"  color: #1ab2ff;\n"
"}"))
		self.f_sm_notes.setTabChangesFocus(False)
		self.f_sm_notes.setAcceptRichText(False)
		self.f_sm_notes.setObjectName(_fromUtf8("f_sm_notes"))

		self.verticalLayout_14.addWidget(self.f_sm_notes)
		self.frame_7 = QtGui.QFrame(self.solan_demoFrame)
		self.frame_7.setMinimumSize(QtCore.QSize(0, 0))
		self.frame_7.setMaximumSize(QtCore.QSize(320, 16777215))
		self.frame_7.setFrameShape(QtGui.QFrame.StyledPanel)
		self.frame_7.setFrameShadow(QtGui.QFrame.Raised)
		self.frame_7.setObjectName(_fromUtf8("frame_7"))

		self.verticalLayout_19 = QtGui.QVBoxLayout(self.frame_7)
		self.verticalLayout_19.setMargin(0)
		self.verticalLayout_19.setObjectName(_fromUtf8("verticalLayout_19"))

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.verticalLayout_23 = QtGui.QVBoxLayout()
		self.verticalLayout_23.setObjectName(_fromUtf8("verticalLayout_23"))

		self.label_16 = QtGui.QLabel(self.frame_7)
		font = QtGui.QFont()
		font.setWeight(75)
		font.setBold(True)
		self.label_16.setFont(font)
		self.label_16.setObjectName(_fromUtf8("label_16"))

		self.verticalLayout_23.addWidget(self.label_16)
		self.f_sm_set = CompletionTextEdit(self.frame_7)
		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_sm_set.setFont(font)
		self.f_sm_set.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_set.setToolTip(_fromUtf8(""))
		self.f_sm_set.setTabChangesFocus(True)
		self.f_sm_set.setObjectName(_fromUtf8("f_sm_set"))

		self.verticalLayout_23.addWidget(self.f_sm_set)
		self.f_location = QtGui.QComboBox(self.frame_7)
		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_location.setFont(font)
		self.f_location.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_location.setEditable(False)
		self.f_location.setMaxVisibleItems(20)
		self.f_location.setInsertPolicy(QtGui.QComboBox.InsertAtTop)
		self.f_location.setObjectName(_fromUtf8("f_location"))

		self.f_location.addItem(_fromUtf8(""))
		self.f_location.setItemText(0, _fromUtf8(""))
		self.f_location.addItem(_fromUtf8(""))
		self.f_location.addItem(_fromUtf8(""))
		self.f_location.addItem(_fromUtf8(""))
		self.f_location.addItem(_fromUtf8(""))
		self.f_location.addItem(_fromUtf8(""))
		self.f_location.addItem(_fromUtf8(""))
		self.f_location.addItem(_fromUtf8(""))
		self.f_location.addItem(_fromUtf8(""))
		self.f_location.addItem(_fromUtf8(""))
		self.f_location.addItem(_fromUtf8(""))
		self.f_location.addItem(_fromUtf8(""))
		self.f_location.addItem(_fromUtf8(""))
		self.f_location.addItem(_fromUtf8(""))
		self.f_location.addItem(_fromUtf8(""))
		self.f_location.addItem(_fromUtf8(""))
		self.f_location.addItem(_fromUtf8(""))
		self.f_location.addItem(_fromUtf8(""))
		self.f_location.addItem(_fromUtf8(""))
		self.verticalLayout_23.addWidget(self.f_location)
		self.horizontalLayout_4.addLayout(self.verticalLayout_23)
		self.verticalLayout_24 = QtGui.QVBoxLayout()
		self.verticalLayout_24.setObjectName(_fromUtf8("verticalLayout_24"))

		self.label_17 = QtGui.QLabel(self.frame_7)
		font = QtGui.QFont()
		font.setWeight(75)
		font.setBold(True)
		self.label_17.setFont(font)
		self.label_17.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.label_17.setObjectName(_fromUtf8("label_17"))

		self.verticalLayout_24.addWidget(self.label_17)
		self.f_sm_prop_anim = CompletionTextEdit(self.frame_7)
		self.f_sm_prop_anim.setMinimumSize(QtCore.QSize(0, 0))
		self.f_sm_prop_anim.setMaximumSize(QtCore.QSize(16777215, 16777215))
		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_sm_prop_anim.setFont(font)
		self.f_sm_prop_anim.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_prop_anim.setTabChangesFocus(False)
		self.f_sm_prop_anim.setObjectName(_fromUtf8("f_sm_prop_anim"))

		self.verticalLayout_24.addWidget(self.f_sm_prop_anim)
		self.horizontalLayout_4.addLayout(self.verticalLayout_24)
		self.verticalLayout_19.addLayout(self.horizontalLayout_4)
		self.verticalLayout_14.addWidget(self.frame_7)
		self.frame_8 = QtGui.QFrame(self.solan_demoFrame)
		self.frame_8.setMinimumSize(QtCore.QSize(0, 0))
		self.frame_8.setMaximumSize(QtCore.QSize(320, 16777215))
		self.frame_8.setFrameShape(QtGui.QFrame.StyledPanel)
		self.frame_8.setFrameShadow(QtGui.QFrame.Raised)
		self.frame_8.setObjectName(_fromUtf8("frame_8"))

		self.verticalLayout_25 = QtGui.QVBoxLayout(self.frame_8)
		self.verticalLayout_25.setMargin(0)
		self.verticalLayout_25.setObjectName(_fromUtf8("verticalLayout_25"))

		self.horizontalLayout_15 = QtGui.QHBoxLayout()
		self.horizontalLayout_15.setObjectName(_fromUtf8("horizontalLayout_15"))

		self.verticalLayout_27 = QtGui.QVBoxLayout()
		self.verticalLayout_27.setObjectName(_fromUtf8("verticalLayout_27"))

		self.label_18 = QtGui.QLabel(self.frame_8)
		font = QtGui.QFont()
		font.setWeight(75)
		font.setBold(True)
		self.label_18.setFont(font)
		self.label_18.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.label_18.setObjectName(_fromUtf8("label_18"))

		self.verticalLayout_27.addWidget(self.label_18)
		self.f_sm_camera = CompletionTextEdit(self.frame_8)
		self.f_sm_camera.setMaximumSize(QtCore.QSize(16777215, 16777215))
		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_sm_camera.setFont(font)
		self.f_sm_camera.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_camera.setTabChangesFocus(True)
		self.f_sm_camera.setObjectName(_fromUtf8("f_sm_camera"))

		self.verticalLayout_27.addWidget(self.f_sm_camera)
		self.horizontalLayout_15.addLayout(self.verticalLayout_27)
		self.verticalLayout_28 = QtGui.QVBoxLayout()
		self.verticalLayout_28.setObjectName(_fromUtf8("verticalLayout_28"))

		self.focalLengthLabel_5 = QtGui.QLabel(self.frame_8)
		font = QtGui.QFont()
		font.setWeight(75)
		font.setBold(True)
		self.focalLengthLabel_5.setFont(font)
		self.focalLengthLabel_5.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.focalLengthLabel_5.setObjectName(_fromUtf8("focalLengthLabel_5"))

		self.verticalLayout_28.addWidget(self.focalLengthLabel_5)
		self.f_time_of_day = ComboBox(self.frame_8)
		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_time_of_day.setFont(font)
		self.f_time_of_day.setFocusPolicy(QtCore.Qt.StrongFocus)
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
		self.verticalLayout_28.addWidget(self.f_time_of_day)
		self.label_19 = QtGui.QLabel(self.frame_8)
		font = QtGui.QFont()
		font.setWeight(75)
		font.setBold(True)
		self.label_19.setFont(font)
		self.label_19.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.label_19.setObjectName(_fromUtf8("label_19"))

		self.verticalLayout_28.addWidget(self.label_19)
		self.f_sm_moco = CompletionTextEdit(self.frame_8)
		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_sm_moco.setFont(font)
		self.f_sm_moco.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_moco.setTabChangesFocus(False)
		self.f_sm_moco.setObjectName(_fromUtf8("f_sm_moco"))

		self.verticalLayout_28.addWidget(self.f_sm_moco)
		self.horizontalLayout_15.addLayout(self.verticalLayout_28)
		self.verticalLayout_25.addLayout(self.horizontalLayout_15)
		self.verticalLayout_14.addWidget(self.frame_8)
		self.frame_9 = QtGui.QFrame(self.solan_demoFrame)
		self.frame_9.setMinimumSize(QtCore.QSize(0, 0))
		self.frame_9.setMaximumSize(QtCore.QSize(320, 16777215))
		self.frame_9.setFrameShape(QtGui.QFrame.StyledPanel)
		self.frame_9.setFrameShadow(QtGui.QFrame.Raised)
		self.frame_9.setObjectName(_fromUtf8("frame_9"))

		self.verticalLayout_30 = QtGui.QVBoxLayout(self.frame_9)
		self.verticalLayout_30.setMargin(0)
		self.verticalLayout_30.setObjectName(_fromUtf8("verticalLayout_30"))

		self.horizontalLayout_21 = QtGui.QHBoxLayout()
		self.horizontalLayout_21.setObjectName(_fromUtf8("horizontalLayout_21"))

		spacerItem3 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_21.addItem(spacerItem3)
		self.frame = QtGui.QFrame(self.frame_9)
		self.frame.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame.setFrameShadow(QtGui.QFrame.Raised)
		self.frame.setObjectName(_fromUtf8("frame"))

		self.horizontalLayout_7 = QtGui.QHBoxLayout(self.frame)
		self.horizontalLayout_7.setMargin(0)
		self.horizontalLayout_7.setObjectName(_fromUtf8("horizontalLayout_7"))

		self.add_puppet_11 = QtGui.QPushButton(self.frame)
		self.add_puppet_11.setMaximumSize(QtCore.QSize(5, 20))
		self.add_puppet_11.setFocusPolicy(QtCore.Qt.NoFocus)
		self.add_puppet_11.setStyleSheet(_fromUtf8("background-color: rgb(170, 170, 255);"))
		self.add_puppet_11.setText(_fromUtf8(""))
		self.add_puppet_11.setFlat(True)
		self.add_puppet_11.setObjectName(_fromUtf8("add_puppet_11"))

		self.horizontalLayout_7.addWidget(self.add_puppet_11)
		self.add_puppet_12 = QtGui.QPushButton(self.frame)
		self.add_puppet_12.setMaximumSize(QtCore.QSize(5, 20))
		self.add_puppet_12.setFocusPolicy(QtCore.Qt.NoFocus)
		self.add_puppet_12.setStyleSheet(_fromUtf8("background-color: rgb(170, 170, 255);"))
		self.add_puppet_12.setText(_fromUtf8(""))
		self.add_puppet_12.setFlat(True)
		self.add_puppet_12.setObjectName(_fromUtf8("add_puppet_12"))

		self.horizontalLayout_7.addWidget(self.add_puppet_12)
		self.add_puppet_13 = QtGui.QPushButton(self.frame)
		self.add_puppet_13.setMaximumSize(QtCore.QSize(5, 20))
		self.add_puppet_13.setFocusPolicy(QtCore.Qt.NoFocus)
		self.add_puppet_13.setStyleSheet(_fromUtf8("background-color: rgb(170, 170, 255);"))
		self.add_puppet_13.setText(_fromUtf8(""))
		self.add_puppet_13.setFlat(True)
		self.add_puppet_13.setObjectName(_fromUtf8("add_puppet_13"))

		self.horizontalLayout_7.addWidget(self.add_puppet_13)
		self.add_puppet_14 = QtGui.QPushButton(self.frame)
		self.add_puppet_14.setMaximumSize(QtCore.QSize(5, 20))
		self.add_puppet_14.setFocusPolicy(QtCore.Qt.NoFocus)
		self.add_puppet_14.setStyleSheet(_fromUtf8("background-color: rgb(170, 170, 255);"))
		self.add_puppet_14.setText(_fromUtf8(""))
		self.add_puppet_14.setFlat(True)
		self.add_puppet_14.setObjectName(_fromUtf8("add_puppet_14"))

		self.horizontalLayout_7.addWidget(self.add_puppet_14)
		self.add_puppet_15 = QtGui.QPushButton(self.frame)
		self.add_puppet_15.setMaximumSize(QtCore.QSize(5, 20))
		self.add_puppet_15.setFocusPolicy(QtCore.Qt.NoFocus)
		self.add_puppet_15.setStyleSheet(_fromUtf8("background-color: rgb(170, 170, 255);"))
		self.add_puppet_15.setText(_fromUtf8(""))
		self.add_puppet_15.setFlat(True)
		self.add_puppet_15.setObjectName(_fromUtf8("add_puppet_15"))

		self.horizontalLayout_7.addWidget(self.add_puppet_15)
		self.add_puppet_16 = QtGui.QPushButton(self.frame)
		self.add_puppet_16.setMaximumSize(QtCore.QSize(5, 20))
		self.add_puppet_16.setFocusPolicy(QtCore.Qt.NoFocus)
		self.add_puppet_16.setStyleSheet(_fromUtf8("background-color: rgb(170, 170, 255);"))
		self.add_puppet_16.setText(_fromUtf8(""))
		self.add_puppet_16.setFlat(True)
		self.add_puppet_16.setObjectName(_fromUtf8("add_puppet_16"))

		self.horizontalLayout_7.addWidget(self.add_puppet_16)
		self.add_puppet_17 = QtGui.QPushButton(self.frame)
		self.add_puppet_17.setMaximumSize(QtCore.QSize(5, 20))
		self.add_puppet_17.setFocusPolicy(QtCore.Qt.NoFocus)
		self.add_puppet_17.setStyleSheet(_fromUtf8("background-color: rgb(170, 170, 255);"))
		self.add_puppet_17.setText(_fromUtf8(""))
		self.add_puppet_17.setFlat(True)
		self.add_puppet_17.setObjectName(_fromUtf8("add_puppet_17"))

		self.horizontalLayout_7.addWidget(self.add_puppet_17)
		self.add_puppet_18 = QtGui.QPushButton(self.frame)
		self.add_puppet_18.setMaximumSize(QtCore.QSize(5, 20))
		self.add_puppet_18.setFocusPolicy(QtCore.Qt.NoFocus)
		self.add_puppet_18.setStyleSheet(_fromUtf8("background-color: rgb(170, 170, 255);"))
		self.add_puppet_18.setText(_fromUtf8(""))
		self.add_puppet_18.setFlat(True)
		self.add_puppet_18.setObjectName(_fromUtf8("add_puppet_18"))

		self.horizontalLayout_7.addWidget(self.add_puppet_18)
		self.add_puppet_19 = QtGui.QPushButton(self.frame)
		self.add_puppet_19.setMaximumSize(QtCore.QSize(5, 20))
		font = QtGui.QFont()
		font.setItalic(True)
		self.add_puppet_19.setFont(font)
		self.add_puppet_19.setFocusPolicy(QtCore.Qt.NoFocus)
		self.add_puppet_19.setStyleSheet(_fromUtf8("background-color: rgb(170, 170, 255);"))
		self.add_puppet_19.setText(_fromUtf8(""))
		self.add_puppet_19.setFlat(True)
		self.add_puppet_19.setObjectName(_fromUtf8("add_puppet_19"))

		self.horizontalLayout_7.addWidget(self.add_puppet_19)
		self.add_puppet_20 = QtGui.QPushButton(self.frame)
		self.add_puppet_20.setMaximumSize(QtCore.QSize(5, 20))
		font = QtGui.QFont()
		font.setItalic(True)
		self.add_puppet_20.setFont(font)
		self.add_puppet_20.setFocusPolicy(QtCore.Qt.NoFocus)
		self.add_puppet_20.setStyleSheet(_fromUtf8("background-color: rgb(170, 170, 255);"))
		self.add_puppet_20.setText(_fromUtf8(""))
		self.add_puppet_20.setFlat(True)
		self.add_puppet_20.setObjectName(_fromUtf8("add_puppet_20"))

		self.horizontalLayout_7.addWidget(self.add_puppet_20)
		self.horizontalLayout_21.addWidget(self.frame)
		self.verticalLayout_30.addLayout(self.horizontalLayout_21)
		self.f_sm_puppet = CompletionTextEdit(self.frame_9)
		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_sm_puppet.setFont(font)
		self.f_sm_puppet.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_puppet.setToolTip(_fromUtf8(""))
		self.f_sm_puppet.setTabChangesFocus(False)
		self.f_sm_puppet.setAcceptRichText(False)
		self.f_sm_puppet.setObjectName(_fromUtf8("f_sm_puppet"))

		self.verticalLayout_30.addWidget(self.f_sm_puppet)
		self.horizontalLayout_16 = QtGui.QHBoxLayout()
		self.horizontalLayout_16.setObjectName(_fromUtf8("horizontalLayout_16"))

		self.focalLengthLabel_36 = QtGui.QLabel(self.frame_9)
		font = QtGui.QFont()
		font.setWeight(75)
		font.setBold(True)
		self.focalLengthLabel_36.setFont(font)
		self.focalLengthLabel_36.setObjectName(_fromUtf8("focalLengthLabel_36"))

		self.horizontalLayout_16.addWidget(self.focalLengthLabel_36)
		spacerItem4 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_16.addItem(spacerItem4)
		self.cheeseLabel = QtGui.QLabel(self.frame_9)
		self.cheeseLabel.setText(_fromUtf8(""))
		self.cheeseLabel.setPixmap(QtGui.QPixmap(_fromUtf8("icons/cheese.png")))
		self.cheeseLabel.setObjectName(_fromUtf8("cheeseLabel"))

		self.horizontalLayout_16.addWidget(self.cheeseLabel)
		self.f_sm_cheese = ComboBox(self.frame_9)
		self.f_sm_cheese.setMaximumSize(QtCore.QSize(150, 16777215))
		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_sm_cheese.setFont(font)
		self.f_sm_cheese.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.f_sm_cheese.setEditable(True)
		self.f_sm_cheese.setMaxVisibleItems(50)
		self.f_sm_cheese.setObjectName(_fromUtf8("f_sm_cheese"))

		self.f_sm_cheese.addItem(_fromUtf8(""))
		self.f_sm_cheese.setItemText(0, _fromUtf8(""))
		self.f_sm_cheese.addItem(_fromUtf8(""))
		self.f_sm_cheese.addItem(_fromUtf8(""))
		self.f_sm_cheese.addItem(_fromUtf8(""))
		self.f_sm_cheese.addItem(_fromUtf8(""))
		self.f_sm_cheese.addItem(_fromUtf8(""))
		self.f_sm_cheese.setItemText(5, _fromUtf8(""))
		self.f_sm_cheese.addItem(_fromUtf8(""))
		self.f_sm_cheese.addItem(_fromUtf8(""))
		self.f_sm_cheese.addItem(_fromUtf8(""))
		self.f_sm_cheese.addItem(_fromUtf8(""))
		self.f_sm_cheese.addItem(_fromUtf8(""))
		self.f_sm_cheese.addItem(_fromUtf8(""))
		self.f_sm_cheese.setItemText(11, _fromUtf8(""))
		self.f_sm_cheese.addItem(_fromUtf8(""))
		self.f_sm_cheese.addItem(_fromUtf8(""))
		self.f_sm_cheese.addItem(_fromUtf8(""))
		self.f_sm_cheese.addItem(_fromUtf8(""))
		self.f_sm_cheese.addItem(_fromUtf8(""))
		self.f_sm_cheese.addItem(_fromUtf8(""))
		self.f_sm_cheese.addItem(_fromUtf8(""))
		self.f_sm_cheese.addItem(_fromUtf8(""))
		self.f_sm_cheese.addItem(_fromUtf8(""))
		self.horizontalLayout_16.addWidget(self.f_sm_cheese)
		self.label_20 = QtGui.QLabel(self.frame_9)
		self.label_20.setObjectName(_fromUtf8("label_20"))

		self.horizontalLayout_16.addWidget(self.label_20)
		self.puppet_combo = QtGui.QComboBox(self.frame_9)
		self.puppet_combo.setMaximumSize(QtCore.QSize(66, 16777215))
		font = QtGui.QFont()
		font.setPointSize(9)
		self.puppet_combo.setFont(font)
		self.puppet_combo.setFocusPolicy(QtCore.Qt.NoFocus)
		self.puppet_combo.setMaxVisibleItems(50)
		self.puppet_combo.setObjectName(_fromUtf8("puppet_combo"))

		self.puppet_combo.addItem(_fromUtf8(""))
		self.puppet_combo.setItemText(0, _fromUtf8(""))
		self.puppet_combo.addItem(_fromUtf8(""))
		self.puppet_combo.addItem(_fromUtf8(""))
		self.puppet_combo.addItem(_fromUtf8(""))
		self.puppet_combo.addItem(_fromUtf8(""))
		self.puppet_combo.setItemText(4, _fromUtf8(""))
		self.puppet_combo.addItem(_fromUtf8(""))
		self.puppet_combo.addItem(_fromUtf8(""))
		self.puppet_combo.addItem(_fromUtf8(""))
		self.puppet_combo.addItem(_fromUtf8(""))
		self.puppet_combo.addItem(_fromUtf8(""))
		self.puppet_combo.addItem(_fromUtf8(""))
		self.puppet_combo.setItemText(10, _fromUtf8(""))
		self.puppet_combo.addItem(_fromUtf8(""))
		self.puppet_combo.addItem(_fromUtf8(""))
		self.puppet_combo.addItem(_fromUtf8(""))
		self.puppet_combo.addItem(_fromUtf8(""))
		self.puppet_combo.addItem(_fromUtf8(""))
		self.puppet_combo.addItem(_fromUtf8(""))
		self.puppet_combo.addItem(_fromUtf8(""))
		self.puppet_combo.addItem(_fromUtf8(""))
		self.puppet_combo.addItem(_fromUtf8(""))
		self.horizontalLayout_16.addWidget(self.puppet_combo)
		self.verticalLayout_30.addLayout(self.horizontalLayout_16)
		self.f_sm_rig = CompletionTextEdit(self.frame_9)
		self.f_sm_rig.setMaximumSize(QtCore.QSize(16777215, 16777215))
		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_sm_rig.setFont(font)
		self.f_sm_rig.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_rig.setTabChangesFocus(False)
		self.f_sm_rig.setObjectName(_fromUtf8("f_sm_rig"))

		self.verticalLayout_30.addWidget(self.f_sm_rig)
		self.verticalLayout_31 = QtGui.QVBoxLayout()
		self.verticalLayout_31.setObjectName(_fromUtf8("verticalLayout_31"))

		self.horizontalLayout_17 = QtGui.QHBoxLayout()
		self.horizontalLayout_17.setObjectName(_fromUtf8("horizontalLayout_17"))

		self.verticalLayout_32 = QtGui.QVBoxLayout()
		self.verticalLayout_32.setObjectName(_fromUtf8("verticalLayout_32"))

		self.f_vfx_chromakey = QtGui.QCheckBox(self.frame_9)
		self.f_vfx_chromakey.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_chromakey.setObjectName(_fromUtf8("f_vfx_chromakey"))

		self.verticalLayout_32.addWidget(self.f_vfx_chromakey)
		self.f_vfx_setextension = QtGui.QCheckBox(self.frame_9)
		self.f_vfx_setextension.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_setextension.setObjectName(_fromUtf8("f_vfx_setextension"))

		self.verticalLayout_32.addWidget(self.f_vfx_setextension)
		self.horizontalLayout_17.addLayout(self.verticalLayout_32)
		self.verticalLayout_33 = QtGui.QVBoxLayout()
		self.verticalLayout_33.setObjectName(_fromUtf8("verticalLayout_33"))

		self.f_vfx_rigremoval = QtGui.QCheckBox(self.frame_9)
		self.f_vfx_rigremoval.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_rigremoval.setObjectName(_fromUtf8("f_vfx_rigremoval"))

		self.verticalLayout_33.addWidget(self.f_vfx_rigremoval)
		self.f_vfx_cg = QtGui.QCheckBox(self.frame_9)
		self.f_vfx_cg.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_cg.setObjectName(_fromUtf8("f_vfx_cg"))

		self.verticalLayout_33.addWidget(self.f_vfx_cg)
		self.horizontalLayout_17.addLayout(self.verticalLayout_33)
		self.verticalLayout_34 = QtGui.QVBoxLayout()
		self.verticalLayout_34.setObjectName(_fromUtf8("verticalLayout_34"))

		self.f_vfx_roto = QtGui.QCheckBox(self.frame_9)
		self.f_vfx_roto.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_roto.setObjectName(_fromUtf8("f_vfx_roto"))

		self.verticalLayout_34.addWidget(self.f_vfx_roto)
		self.f_vfx_tracking = QtGui.QCheckBox(self.frame_9)
		self.f_vfx_tracking.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_tracking.setObjectName(_fromUtf8("f_vfx_tracking"))

		self.verticalLayout_34.addWidget(self.f_vfx_tracking)
		spacerItem5 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_34.addItem(spacerItem5)
		self.horizontalLayout_17.addLayout(self.verticalLayout_34)
		self.verticalLayout_35 = QtGui.QVBoxLayout()
		self.verticalLayout_35.setObjectName(_fromUtf8("verticalLayout_35"))

		self.f_vfx_prep = QtGui.QCheckBox(self.frame_9)
		self.f_vfx_prep.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_prep.setObjectName(_fromUtf8("f_vfx_prep"))

		self.verticalLayout_35.addWidget(self.f_vfx_prep)
		self.f_vfx_comp = QtGui.QCheckBox(self.frame_9)
		self.f_vfx_comp.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_comp.setObjectName(_fromUtf8("f_vfx_comp"))

		self.verticalLayout_35.addWidget(self.f_vfx_comp)
		self.horizontalLayout_17.addLayout(self.verticalLayout_35)
		spacerItem6 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_17.addItem(spacerItem6)
		self.verticalLayout_31.addLayout(self.horizontalLayout_17)
		self.f_sm_mattepaint = ComboBox(self.frame_9)
		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_sm_mattepaint.setFont(font)
		self.f_sm_mattepaint.setEditable(True)
		self.f_sm_mattepaint.setObjectName(_fromUtf8("f_sm_mattepaint"))

		self.f_sm_mattepaint.addItem(_fromUtf8(""))
		self.f_sm_mattepaint.setItemText(0, _fromUtf8(""))
		self.f_sm_mattepaint.addItem(_fromUtf8(""))
		self.f_sm_mattepaint.addItem(_fromUtf8(""))
		self.f_sm_mattepaint.addItem(_fromUtf8(""))
		self.verticalLayout_31.addWidget(self.f_sm_mattepaint)
		self.f_sm_vfx = CompletionTextEdit(self.frame_9)
		self.f_sm_vfx.setMaximumSize(QtCore.QSize(16777215, 16777215))
		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_sm_vfx.setFont(font)
		self.f_sm_vfx.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_sm_vfx.setTabChangesFocus(True)
		self.f_sm_vfx.setObjectName(_fromUtf8("f_sm_vfx"))

		self.verticalLayout_31.addWidget(self.f_sm_vfx)
		self.verticalLayout_30.addLayout(self.verticalLayout_31)
		self.verticalLayout_14.addWidget(self.frame_9)
		self.verticalLayout_7.addWidget(self.solan_demoFrame)
		self.line = QtGui.QFrame(self.widget)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))

		self.verticalLayout_7.addWidget(self.line)
		self.verticalLayout_12.addWidget(self.widget)
		self.left_scrollArea.setWidget(self.scrollAreaWidgetContents)
		self.horizontalLayout_8.addWidget(self.left_scrollArea)
		self.mainFrame_right = QtGui.QWidget(self.scrollAreaWidgetContents_3)
		self.mainFrame_right.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.mainFrame_right.setFocusPolicy(QtCore.Qt.NoFocus)
		self.mainFrame_right.setObjectName(_fromUtf8("mainFrame_right"))

		self.verticalLayout_5 = QtGui.QVBoxLayout(self.mainFrame_right)
		self.verticalLayout_5.setContentsMargins(-1, 0, 0, -1)
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.widget1 = QtGui.QWidget(self.mainFrame_right)
		self.widget1.setMaximumSize(QtCore.QSize(16777215, 40))
		self.widget1.setFocusPolicy(QtCore.Qt.NoFocus)
		self.widget1.setObjectName(_fromUtf8("widget1"))

		self.horizontalLayout = QtGui.QHBoxLayout(self.widget1)
		self.horizontalLayout.setMargin(0)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.label_11 = QtGui.QLabel(self.widget1)
		self.label_11.setFocusPolicy(QtCore.Qt.NoFocus)
		self.label_11.setObjectName(_fromUtf8("label_11"))

		self.horizontalLayout.addWidget(self.label_11)
		self.gridCombo = GridSelectCombo(self.widget1)
		self.gridCombo.setMinimumSize(QtCore.QSize(202, 0))
		self.gridCombo.setFocusPolicy(QtCore.Qt.NoFocus)
		self.gridCombo.setObjectName(_fromUtf8("gridCombo"))

		self.horizontalLayout.addWidget(self.gridCombo)
		self.button_create_take = QtGui.QPushButton(self.widget1)
		self.button_create_take.setMinimumSize(QtCore.QSize(1, 0))
		self.button_create_take.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_create_take.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.button_create_take.setObjectName(_fromUtf8("button_create_take"))

		self.horizontalLayout.addWidget(self.button_create_take)
		spacerItem7 = QtGui.QSpacerItem(469, 19, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem7)
		self.quicktimeSettingsButton = QtGui.QPushButton(self.widget1)
		self.quicktimeSettingsButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.quicktimeSettingsButton.setObjectName(_fromUtf8("quicktimeSettingsButton"))

		self.horizontalLayout.addWidget(self.quicktimeSettingsButton)
		self.helpButton = QtGui.QPushButton(self.widget1)
		self.helpButton.setMaximumSize(QtCore.QSize(30, 16777215))
		self.helpButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.helpButton.setCheckable(True)
		self.helpButton.setObjectName(_fromUtf8("helpButton"))

		self.horizontalLayout.addWidget(self.helpButton)
		self.tearOff = QtGui.QPushButton(self.widget1)
		self.tearOff.setMaximumSize(QtCore.QSize(20, 20))
		self.tearOff.setFocusPolicy(QtCore.Qt.NoFocus)
		self.tearOff.setText(_fromUtf8(""))
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot-dev/icons/gui/open_in_new_window.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.tearOff.setIcon(icon)
		self.tearOff.setFlat(True)
		self.tearOff.setObjectName(_fromUtf8("tearOff"))

		self.horizontalLayout.addWidget(self.tearOff)
		self.verticalLayout_5.addWidget(self.widget1)
		self.scrollArea = QtGui.QScrollArea(self.mainFrame_right)
		self.scrollArea.setFocusPolicy(QtCore.Qt.NoFocus)
		self.scrollArea.setFrameShape(QtGui.QFrame.NoFrame)
		self.scrollArea.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)
		self.scrollArea.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.scrollArea.setWidgetResizable(True)
		self.scrollArea.setObjectName(_fromUtf8("scrollArea"))

		self.scrollAreaWidgetContents1 = QtGui.QWidget()
		self.scrollAreaWidgetContents1.setGeometry(QtCore.QRect(0, 0, 633, 351))
		self.scrollAreaWidgetContents1.setObjectName(_fromUtf8("scrollAreaWidgetContents1"))

		self.verticalLayout_21 = QtGui.QVBoxLayout(self.scrollAreaWidgetContents1)
		self.verticalLayout_21.setSpacing(0)
		self.verticalLayout_21.setContentsMargins(0, 0, 9, 0)
		self.verticalLayout_21.setObjectName(_fromUtf8("verticalLayout_21"))

		self.thumbnailContainer = QtGui.QFrame(self.scrollAreaWidgetContents1)
		self.thumbnailContainer.setMinimumSize(QtCore.QSize(0, 66))
		self.thumbnailContainer.setFocusPolicy(QtCore.Qt.NoFocus)
		self.thumbnailContainer.setFrameShape(QtGui.QFrame.NoFrame)
		self.thumbnailContainer.setFrameShadow(QtGui.QFrame.Raised)
		self.thumbnailContainer.setObjectName(_fromUtf8("thumbnailContainer"))

		self.verticalLayout_22 = QtGui.QVBoxLayout(self.thumbnailContainer)
		self.verticalLayout_22.setContentsMargins(-1, 0, 0, 0)
		self.verticalLayout_22.setObjectName(_fromUtf8("verticalLayout_22"))

		self.thumbSucker23 = FilmStripButton(self.thumbnailContainer)
		self.thumbSucker23.setMinimumSize(QtCore.QSize(0, 0))
		self.thumbSucker23.setMaximumSize(QtCore.QSize(720, 16777215))
		self.thumbSucker23.setFocusPolicy(QtCore.Qt.NoFocus)
		self.thumbSucker23.setText(_fromUtf8(""))
		self.thumbSucker23.setFlat(True)
		self.thumbSucker23.setObjectName(_fromUtf8("thumbSucker23"))

		self.verticalLayout_22.addWidget(self.thumbSucker23)
		self.verticalLayout_21.addWidget(self.thumbnailContainer)
		self.webView = QtWebKit.QWebView(self.scrollAreaWidgetContents1)
		self.webView.setMinimumSize(QtCore.QSize(300, 200))
		self.webView.setMaximumSize(QtCore.QSize(720, 405))
		self.webView.setFocusPolicy(QtCore.Qt.NoFocus)
		self.webView.setUrl(QtCore.QUrl(_fromUtf8("file:///C:/Users/joju/SkyDrive/pipeline/qscripts/qscripts_jj2/qscripts/packages/qshot/qshot_2_1/qshot/ui/images/q013.0_s009.0_thumbnail_720.jpg")))
		self.webView.setObjectName(_fromUtf8("webView"))

		self.verticalLayout_21.addWidget(self.webView)
		self.scrollArea.setWidget(self.scrollAreaWidgetContents1)
		self.verticalLayout_5.addWidget(self.scrollArea)
		self.horizontalLayout_11 = QtGui.QHBoxLayout()
		self.horizontalLayout_11.setObjectName(_fromUtf8("horizontalLayout_11"))

		self.breakdown_same = QtGui.QPushButton(self.mainFrame_right)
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
		self.breakdown_reject = QtGui.QPushButton(self.mainFrame_right)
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
		self.breakdown_missing = QtGui.QPushButton(self.mainFrame_right)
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
		self.breakdown_copy = QtGui.QPushButton(self.mainFrame_right)
		self.breakdown_copy.setMinimumSize(QtCore.QSize(0, 0))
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
		self.breakdown_clear = QtGui.QPushButton(self.mainFrame_right)
		self.breakdown_clear.setMinimumSize(QtCore.QSize(0, 0))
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
		self.f_id = QtGui.QLineEdit(self.mainFrame_right)
		self.f_id.setMaximumSize(QtCore.QSize(66, 16777215))
		self.f_id.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_id.setLocale(QtCore.QLocale(QtCore.QLocale.English, QtCore.QLocale.UnitedStates))
		self.f_id.setFrame(False)
		self.f_id.setReadOnly(True)
		self.f_id.setObjectName(_fromUtf8("f_id"))

		self.horizontalLayout_11.addWidget(self.f_id)
		self.f_sm_breakdown_status = LineEdit(self.mainFrame_right)
		self.f_sm_breakdown_status.setMaximumSize(QtCore.QSize(60, 16777215))
		self.f_sm_breakdown_status.setObjectName(_fromUtf8("f_sm_breakdown_status"))

		self.horizontalLayout_11.addWidget(self.f_sm_breakdown_status)
		spacerItem8 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_11.addItem(spacerItem8)
		self.verticalLayout_5.addLayout(self.horizontalLayout_11)
		self.tabWidget = QtGui.QTabWidget(self.mainFrame_right)
		self.tabWidget.setFocusPolicy(QtCore.Qt.NoFocus)
		self.tabWidget.setDocumentMode(True)
		self.tabWidget.setObjectName(_fromUtf8("tabWidget"))

		self.tab_shot = QtGui.QWidget()
		self.tab_shot.setObjectName(_fromUtf8("tab_shot"))

		self.verticalLayout_20 = QtGui.QVBoxLayout(self.tab_shot)
		self.verticalLayout_20.setContentsMargins(0, 9, 0, 0)
		self.verticalLayout_20.setObjectName(_fromUtf8("verticalLayout_20"))

		self.debugLabel = QtGui.QLabel(self.tab_shot)
		self.debugLabel.setObjectName(_fromUtf8("debugLabel"))

		self.verticalLayout_20.addWidget(self.debugLabel)
		self.placeholder_shot_tab = QtGui.QLabel(self.tab_shot)
		self.placeholder_shot_tab.setObjectName(_fromUtf8("placeholder_shot_tab"))

		self.verticalLayout_20.addWidget(self.placeholder_shot_tab)
		self.tabWidget.addTab(self.tab_shot, _fromUtf8(""))
		self.verticalLayout_5.addWidget(self.tabWidget)
		self.horizontalLayout_8.addWidget(self.mainFrame_right)
		self.main_scrollArea.setWidget(self.scrollAreaWidgetContents_3)
		self.verticalLayout_4.addWidget(self.main_scrollArea)
		self.actionSetFocus_anim = QtGui.QAction(Form)
		self.actionSetFocus_anim.setObjectName(_fromUtf8("actionSetFocus_anim"))


		self.retranslateUi(Form)
		self.f_location.setCurrentIndex(0)
		self.f_time_of_day.setCurrentIndex(0)
		self.tabWidget.setCurrentIndex(0)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(QtGui.QApplication.translate("Form", "Form", None, QtGui.QApplication.UnicodeUTF8))
		self.f_code.setText(QtGui.QApplication.translate("Form", "q001.0_s001.0", None, QtGui.QApplication.UnicodeUTF8))
		self.f_title.setStatusTip(QtGui.QApplication.translate("Form", "Alt+I", None, QtGui.QApplication.UnicodeUTF8))
		self.f_title.setWhatsThis(QtGui.QApplication.translate("Form", "Ql", None, QtGui.QApplication.UnicodeUTF8))
		self.label_9.setText(QtGui.QApplication.translate("Form", "Passes", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_passes.setHtml(QtGui.QApplication.translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">f_sm_passes</span></p></body></html>", None, QtGui.QApplication.UnicodeUTF8))
		self.label_3.setText(QtGui.QApplication.translate("Form", "Animation", None, QtGui.QApplication.UnicodeUTF8))
		self.label_13.setText(QtGui.QApplication.translate("Form", "Dialogue", None, QtGui.QApplication.UnicodeUTF8))
		self.rb_dialogueUnknown.setText(QtGui.QApplication.translate("Form", "?", None, QtGui.QApplication.UnicodeUTF8))
		self.rb_dialogueYes.setText(QtGui.QApplication.translate("Form", "Yes", None, QtGui.QApplication.UnicodeUTF8))
		self.rb_dialogueNo.setText(QtGui.QApplication.translate("Form", "No", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_anim.setStatusTip(QtGui.QApplication.translate("Form", "Alt+A - Notes for the animator", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_anim.setHtml(QtGui.QApplication.translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">f_sm_anim (Alt+A)</span></p></body></html>", None, QtGui.QApplication.UnicodeUTF8))
		self.label_14.setText(QtGui.QApplication.translate("Form", "Notes", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_notes.setStatusTip(QtGui.QApplication.translate("Form", "Alt+N - This will be converted into Notes - equivalent to ActionPoints in FilmTracker", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_notes.setHtml(QtGui.QApplication.translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">f_sm_notes (Alt+N)</span></p></body></html>", None, QtGui.QApplication.UnicodeUTF8))
		self.label_16.setText(QtGui.QApplication.translate("Form", "Set", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_set.setStatusTip(QtGui.QApplication.translate("Form", "Alt+E - Set comments", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_set.setHtml(QtGui.QApplication.translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">f_sm_set (Alt+E)</span></p></body></html>", None, QtGui.QApplication.UnicodeUTF8))
		self.f_location.setItemText(1, QtGui.QApplication.translate("Form", "Reodor House", None, QtGui.QApplication.UnicodeUTF8))
		self.f_location.setItemText(2, QtGui.QApplication.translate("Form", "Flaaklypa Town", None, QtGui.QApplication.UnicodeUTF8))
		self.f_location.setItemText(3, QtGui.QApplication.translate("Form", "Flaaklypa Tidene", None, QtGui.QApplication.UnicodeUTF8))
		self.f_location.setItemText(4, QtGui.QApplication.translate("Form", "Slidre Town", None, QtGui.QApplication.UnicodeUTF8))
		self.f_location.setItemText(5, QtGui.QApplication.translate("Form", "Mountaintop", None, QtGui.QApplication.UnicodeUTF8))
		self.f_location.setItemText(6, QtGui.QApplication.translate("Form", "Frozen Riverbed", None, QtGui.QApplication.UnicodeUTF8))
		self.f_location.setItemText(7, QtGui.QApplication.translate("Form", "Frozen Lake", None, QtGui.QApplication.UnicodeUTF8))
		self.f_location.setItemText(8, QtGui.QApplication.translate("Form", "Forest Ruin", None, QtGui.QApplication.UnicodeUTF8))
		self.f_location.setItemText(9, QtGui.QApplication.translate("Form", "Forest Reodor Camp1", None, QtGui.QApplication.UnicodeUTF8))
		self.f_location.setItemText(10, QtGui.QApplication.translate("Form", "Forest modules", None, QtGui.QApplication.UnicodeUTF8))
		self.f_location.setItemText(11, QtGui.QApplication.translate("Form", "Forest Kleppvold Camp1", None, QtGui.QApplication.UnicodeUTF8))
		self.f_location.setItemText(12, QtGui.QApplication.translate("Form", "Forest Kleppvold Camp2", None, QtGui.QApplication.UnicodeUTF8))
		self.f_location.setItemText(13, QtGui.QApplication.translate("Form", "Flaaklypa extention", None, QtGui.QApplication.UnicodeUTF8))
		self.f_location.setItemText(14, QtGui.QApplication.translate("Form", "Farm int", None, QtGui.QApplication.UnicodeUTF8))
		self.f_location.setItemText(15, QtGui.QApplication.translate("Form", "Farm hillside", None, QtGui.QApplication.UnicodeUTF8))
		self.f_location.setItemText(16, QtGui.QApplication.translate("Form", "Farm ext", None, QtGui.QApplication.UnicodeUTF8))
		self.f_location.setItemText(17, QtGui.QApplication.translate("Form", "Cabin_gorge", None, QtGui.QApplication.UnicodeUTF8))
		self.f_location.setItemText(18, QtGui.QApplication.translate("Form", "Cabin int", None, QtGui.QApplication.UnicodeUTF8))
		self.label_17.setText(QtGui.QApplication.translate("Form", "Props", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_prop_anim.setStatusTip(QtGui.QApplication.translate("Form", "Alt+O - General props", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_prop_anim.setHtml(QtGui.QApplication.translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">f_sm_prop_anim (Alt+O)</span></p></body></html>", None, QtGui.QApplication.UnicodeUTF8))
		self.label_18.setText(QtGui.QApplication.translate("Form", "Camera/Light", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_camera.setStatusTip(QtGui.QApplication.translate("Form", "Alt+C - Notes for the camera crew", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_camera.setHtml(QtGui.QApplication.translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">f_sm_camera (Alt+C)</span></p></body></html>", None, QtGui.QApplication.UnicodeUTF8))
		self.focalLengthLabel_5.setText(QtGui.QApplication.translate("Form", "Time of day", None, QtGui.QApplication.UnicodeUTF8))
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
		self.label_19.setText(QtGui.QApplication.translate("Form", "Camera Move", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_moco.setStatusTip(QtGui.QApplication.translate("Form", "Alt+M - Camera moves", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_moco.setHtml(QtGui.QApplication.translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">f_sm_moco (Alt+M)</span></p></body></html>", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_11.setToolTip(QtGui.QApplication.translate("Form", "Reodor Felgen", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_11.setStatusTip(QtGui.QApplication.translate("Form", "Reodor Felgen", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_11.setWhatsThis(QtGui.QApplication.translate("Form", "Reodor Felgen", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_12.setToolTip(QtGui.QApplication.translate("Form", "Solan", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_12.setStatusTip(QtGui.QApplication.translate("Form", "Solan", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_12.setWhatsThis(QtGui.QApplication.translate("Form", "Solan", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_13.setToolTip(QtGui.QApplication.translate("Form", "Ludvig", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_13.setStatusTip(QtGui.QApplication.translate("Form", "Ludvig", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_13.setWhatsThis(QtGui.QApplication.translate("Form", "Ludvig", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_14.setToolTip(QtGui.QApplication.translate("Form", "Frimand Plosen", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_14.setStatusTip(QtGui.QApplication.translate("Form", "Frimand Plosen", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_14.setWhatsThis(QtGui.QApplication.translate("Form", "Frimand Plosen", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_15.setToolTip(QtGui.QApplication.translate("Form", "Melvind Snerken", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_15.setStatusTip(QtGui.QApplication.translate("Form", "Melvind Snerken", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_15.setWhatsThis(QtGui.QApplication.translate("Form", "Melvind Snerken", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_16.setToolTip(QtGui.QApplication.translate("Form", "Emanuel Desperados", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_16.setStatusTip(QtGui.QApplication.translate("Form", "Emanuel Desperados", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_16.setWhatsThis(QtGui.QApplication.translate("Form", "Emanuel Desperados", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_17.setToolTip(QtGui.QApplication.translate("Form", "Olram Slaapen", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_17.setStatusTip(QtGui.QApplication.translate("Form", "Olram Slaapen", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_17.setWhatsThis(QtGui.QApplication.translate("Form", "Olram Slaapen", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_18.setToolTip(QtGui.QApplication.translate("Form", "Olvar Kleppvold", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_18.setStatusTip(QtGui.QApplication.translate("Form", "Olvar Kleppvold", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_18.setWhatsThis(QtGui.QApplication.translate("Form", "Olvar Kleppvold", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_19.setToolTip(QtGui.QApplication.translate("Form", "No Hat", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_19.setStatusTip(QtGui.QApplication.translate("Form", "No Hat", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_19.setWhatsThis(QtGui.QApplication.translate("Form", "no hat", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_20.setToolTip(QtGui.QApplication.translate("Form", "No Backpack", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_20.setStatusTip(QtGui.QApplication.translate("Form", "No Backpack", None, QtGui.QApplication.UnicodeUTF8))
		self.add_puppet_20.setWhatsThis(QtGui.QApplication.translate("Form", "no backpack", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_puppet.setStatusTip(QtGui.QApplication.translate("Form", "Alt+P - List of puppets and puppet properties. - This will be converted into a proper list of Assets.", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_puppet.setHtml(QtGui.QApplication.translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">f_sm_puppet (Alt+P)</span></p></body></html>", None, QtGui.QApplication.UnicodeUTF8))
		self.focalLengthLabel_36.setText(QtGui.QApplication.translate("Form", "Rig", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_cheese.setItemText(1, QtGui.QApplication.translate("Form", "None", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_cheese.setItemText(2, QtGui.QApplication.translate("Form", "Solan", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_cheese.setItemText(3, QtGui.QApplication.translate("Form", "Ludvig", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_cheese.setItemText(4, QtGui.QApplication.translate("Form", "Reodor Felgen", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_cheese.setItemText(6, QtGui.QApplication.translate("Form", "Emanuel Desperados", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_cheese.setItemText(7, QtGui.QApplication.translate("Form", "Frimand Plosen", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_cheese.setItemText(8, QtGui.QApplication.translate("Form", "Melvind Snerken", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_cheese.setItemText(9, QtGui.QApplication.translate("Form", "Olvar Kleppvold", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_cheese.setItemText(10, QtGui.QApplication.translate("Form", "Olram Slaapen", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_cheese.setItemText(12, QtGui.QApplication.translate("Form", "Builder", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_cheese.setItemText(13, QtGui.QApplication.translate("Form", "coffeseller/shop lady", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_cheese.setItemText(14, QtGui.QApplication.translate("Form", "cow", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_cheese.setItemText(15, QtGui.QApplication.translate("Form", "Goat", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_cheese.setItemText(16, QtGui.QApplication.translate("Form", "Lumberjack", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_cheese.setItemText(17, QtGui.QApplication.translate("Form", "Old Man", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_cheese.setItemText(18, QtGui.QApplication.translate("Form", "Oliana", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_cheese.setItemText(19, QtGui.QApplication.translate("Form", "Postmann", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_cheese.setItemText(20, QtGui.QApplication.translate("Form", "Vusvol", None, QtGui.QApplication.UnicodeUTF8))
		self.label_20.setText(QtGui.QApplication.translate("Form", "    P:", None, QtGui.QApplication.UnicodeUTF8))
		self.puppet_combo.setItemText(1, QtGui.QApplication.translate("Form", "Solan", None, QtGui.QApplication.UnicodeUTF8))
		self.puppet_combo.setItemText(2, QtGui.QApplication.translate("Form", "Ludvig", None, QtGui.QApplication.UnicodeUTF8))
		self.puppet_combo.setItemText(3, QtGui.QApplication.translate("Form", "Reodor Felgen", None, QtGui.QApplication.UnicodeUTF8))
		self.puppet_combo.setItemText(5, QtGui.QApplication.translate("Form", "Emanuel Desperados", None, QtGui.QApplication.UnicodeUTF8))
		self.puppet_combo.setItemText(6, QtGui.QApplication.translate("Form", "Frimand Plosen", None, QtGui.QApplication.UnicodeUTF8))
		self.puppet_combo.setItemText(7, QtGui.QApplication.translate("Form", "Melvind Snerken", None, QtGui.QApplication.UnicodeUTF8))
		self.puppet_combo.setItemText(8, QtGui.QApplication.translate("Form", "Olvar Kleppvold", None, QtGui.QApplication.UnicodeUTF8))
		self.puppet_combo.setItemText(9, QtGui.QApplication.translate("Form", "Olram Slaapen", None, QtGui.QApplication.UnicodeUTF8))
		self.puppet_combo.setItemText(11, QtGui.QApplication.translate("Form", "Builder", None, QtGui.QApplication.UnicodeUTF8))
		self.puppet_combo.setItemText(12, QtGui.QApplication.translate("Form", "coffeseller/shop lady", None, QtGui.QApplication.UnicodeUTF8))
		self.puppet_combo.setItemText(13, QtGui.QApplication.translate("Form", "cow", None, QtGui.QApplication.UnicodeUTF8))
		self.puppet_combo.setItemText(14, QtGui.QApplication.translate("Form", "Goat", None, QtGui.QApplication.UnicodeUTF8))
		self.puppet_combo.setItemText(15, QtGui.QApplication.translate("Form", "Lumberjack", None, QtGui.QApplication.UnicodeUTF8))
		self.puppet_combo.setItemText(16, QtGui.QApplication.translate("Form", "Old Man", None, QtGui.QApplication.UnicodeUTF8))
		self.puppet_combo.setItemText(17, QtGui.QApplication.translate("Form", "Oliana", None, QtGui.QApplication.UnicodeUTF8))
		self.puppet_combo.setItemText(18, QtGui.QApplication.translate("Form", "Postmann", None, QtGui.QApplication.UnicodeUTF8))
		self.puppet_combo.setItemText(19, QtGui.QApplication.translate("Form", "Vusvol", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_rig.setStatusTip(QtGui.QApplication.translate("Form", "Alt+R", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_rig.setHtml(QtGui.QApplication.translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">f_sm_rig (Alt+R)</span></p></body></html>", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_chromakey.setText(QtGui.QApplication.translate("Form", "Chroma", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_setextension.setText(QtGui.QApplication.translate("Form", "Set Ext", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_rigremoval.setText(QtGui.QApplication.translate("Form", "Rig Rem", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_cg.setText(QtGui.QApplication.translate("Form", "CG", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_roto.setText(QtGui.QApplication.translate("Form", "Roto", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_tracking.setText(QtGui.QApplication.translate("Form", "Tracking", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_prep.setText(QtGui.QApplication.translate("Form", "Prep", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_comp.setText(QtGui.QApplication.translate("Form", "Comp", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_mattepaint.setItemText(1, QtGui.QApplication.translate("Form", "Good Painting", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_mattepaint.setItemText(2, QtGui.QApplication.translate("Form", "Bad Painting", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_mattepaint.setItemText(3, QtGui.QApplication.translate("Form", "Ugly Painting", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_vfx.setStatusTip(QtGui.QApplication.translate("Form", "Alt+V", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_vfx.setHtml(QtGui.QApplication.translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">f_sm_vfx (Alt+V)</span></p></body></html>", None, QtGui.QApplication.UnicodeUTF8))
		self.label_11.setText(QtGui.QApplication.translate("Form", "Shot:", None, QtGui.QApplication.UnicodeUTF8))
		self.gridCombo.setStatusTip(QtGui.QApplication.translate("Form", "Select shot to display, out of the list of shots that match the current filters.", None, QtGui.QApplication.UnicodeUTF8))
		self.button_create_take.setText(QtGui.QApplication.translate("Form", "Create Takes", None, QtGui.QApplication.UnicodeUTF8))
		self.quicktimeSettingsButton.setText(QtGui.QApplication.translate("Form", "Quicktime Settings", None, QtGui.QApplication.UnicodeUTF8))
		self.helpButton.setText(QtGui.QApplication.translate("Form", "?", None, QtGui.QApplication.UnicodeUTF8))
		self.tearOff.setStatusTip(QtGui.QApplication.translate("Form", "Show movie in separate window", None, QtGui.QApplication.UnicodeUTF8))
		self.thumbnailContainer.setStatusTip(QtGui.QApplication.translate("Form", "Filmstrip thumbnail. Drag mouse horizontally to \"scrub\" the shot. Click to see the Quicktime", None, QtGui.QApplication.UnicodeUTF8))
		self.breakdown_same.setText(QtGui.QApplication.translate("Form", "  Same  ", None, QtGui.QApplication.UnicodeUTF8))
		self.breakdown_reject.setText(QtGui.QApplication.translate("Form", "  Reject  ", None, QtGui.QApplication.UnicodeUTF8))
		self.breakdown_missing.setText(QtGui.QApplication.translate("Form", "  Missing  ", None, QtGui.QApplication.UnicodeUTF8))
		self.breakdown_copy.setText(QtGui.QApplication.translate("Form", "  Copy  ", None, QtGui.QApplication.UnicodeUTF8))
		self.breakdown_clear.setText(QtGui.QApplication.translate("Form", "  Clear  ", None, QtGui.QApplication.UnicodeUTF8))
		self.debugLabel.setText(QtGui.QApplication.translate("Form", "debugLabel", None, QtGui.QApplication.UnicodeUTF8))
		self.placeholder_shot_tab.setText(QtGui.QApplication.translate("Form", "tab_shot", None, QtGui.QApplication.UnicodeUTF8))
		self.tabWidget.setTabText(self.tabWidget.indexOf(self.tab_shot), QtGui.QApplication.translate("Form", "Shots", None, QtGui.QApplication.UnicodeUTF8))
		self.actionSetFocus_anim.setText(QtGui.QApplication.translate("Form", "setFocus_anim", None, QtGui.QApplication.UnicodeUTF8))
		self.actionSetFocus_anim.setShortcut(QtGui.QApplication.translate("Form", "Alt+A", None, QtGui.QApplication.UnicodeUTF8))

from qshot.qt import QtWebKit
from qshot.qt.widgets.filmstrip import FilmStripButton
from qshot.qgrid.gridCombo import GridSelectCombo
from qshot.gui.pages.details_widgets import CompletionTextEdit, LineEdit, ComboBox

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

