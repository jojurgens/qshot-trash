
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
_translate = tr
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_ScrollArea(object):
	def setupUi(self, ScrollArea):
		ScrollArea.setObjectName(_fromUtf8("ScrollArea"))

		ScrollArea.resize(697, 900)
		ScrollArea.setMinimumSize(QtCore.QSize(0, 0))
		ScrollArea.setFrameShape(QtGui.QFrame.NoFrame)
		ScrollArea.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)
		ScrollArea.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		ScrollArea.setWidgetResizable(True)
		self.scrollAreaWidgetContents = QtGui.QWidget()
		self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 697, 900))
		self.scrollAreaWidgetContents.setObjectName(_fromUtf8("scrollAreaWidgetContents"))

		self.verticalLayout_3 = QtGui.QVBoxLayout(self.scrollAreaWidgetContents)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.line_23 = QtGui.QFrame(self.scrollAreaWidgetContents)
		palette = QtGui.QPalette()
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.WindowText, brush)
		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Button, brush)
		brush = QtGui.QBrush(QtGui.QColor(102, 102, 102))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Light, brush)
		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Dark, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Text, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ButtonText, brush)
		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Base, brush)
		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Window, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.WindowText, brush)
		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Button, brush)
		brush = QtGui.QBrush(QtGui.QColor(102, 102, 102))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Light, brush)
		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Dark, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Text, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ButtonText, brush)
		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Base, brush)
		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Window, brush)
		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.WindowText, brush)
		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Button, brush)
		brush = QtGui.QBrush(QtGui.QColor(102, 102, 102))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Light, brush)
		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Dark, brush)
		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Text, brush)
		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ButtonText, brush)
		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Base, brush)
		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Window, brush)
		self.line_23.setPalette(palette)
		self.line_23.setFrameShape(QtGui.QFrame.HLine)
		self.line_23.setFrameShadow(QtGui.QFrame.Sunken)
		self.line_23.setObjectName(_fromUtf8("line_23"))

		self.verticalLayout_3.addWidget(self.line_23)
		self.widget = QtGui.QWidget(self.scrollAreaWidgetContents)
		self.widget.setMinimumSize(QtCore.QSize(0, 49))
		self.widget.setMaximumSize(QtCore.QSize(16777215, 49))
		self.widget.setObjectName(_fromUtf8("widget"))

		self.verticalLayout_4 = QtGui.QVBoxLayout(self.widget)
		self.verticalLayout_4.setSpacing(0)
		self.verticalLayout_4.setMargin(0)
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setSpacing(0)
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.f_author = QtGui.QLabel(self.widget)
		font = QtGui.QFont()
		font.setPointSize(-1)
		font.setBold(True)
		font.setWeight(75)
		self.f_author.setFont(font)
		self.f_author.setStyleSheet(_fromUtf8("font-size:15px;font-weight:bold"))
		self.f_author.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft)
		self.f_author.setObjectName(_fromUtf8("f_author"))

		self.horizontalLayout_2.addWidget(self.f_author)
		spacerItem = QtGui.QSpacerItem(13, 13, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem)
		spacerItem1 = QtGui.QSpacerItem(13, 17, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem1)
		self.f_created_at = QtGui.QLabel(self.widget)
		font = QtGui.QFont()
		font.setPointSize(-1)
		self.f_created_at.setFont(font)
		self.f_created_at.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_created_at.setStyleSheet(_fromUtf8("font-size:11px"))
		self.f_created_at.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.f_created_at.setObjectName(_fromUtf8("f_created_at"))

		self.horizontalLayout_2.addWidget(self.f_created_at)
		spacerItem2 = QtGui.QSpacerItem(13, 13, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem2)
		self.button_status = QtGui.QPushButton(self.widget)
		self.button_status.setMinimumSize(QtCore.QSize(20, 0))
		self.button_status.setMaximumSize(QtCore.QSize(20, 15))
		self.button_status.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_status.setText(_fromUtf8(""))
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/shotgun/status/icon_apr.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_status.setIcon(icon)
		self.button_status.setFlat(True)
		self.button_status.setObjectName(_fromUtf8("button_status"))

		self.horizontalLayout_2.addWidget(self.button_status)
		self.button_type = QtGui.QPushButton(self.widget)
		self.button_type.setMinimumSize(QtCore.QSize(20, 0))
		self.button_type.setMaximumSize(QtCore.QSize(20, 15))
		self.button_type.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_type.setText(_fromUtf8(""))
		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/medicine.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_type.setIcon(icon1)
		self.button_type.setFlat(True)
		self.button_type.setObjectName(_fromUtf8("button_type"))

		self.horizontalLayout_2.addWidget(self.button_type)
		self.step_button = QtGui.QPushButton(self.widget)
		self.step_button.setMinimumSize(QtCore.QSize(20, 0))
		self.step_button.setMaximumSize(QtCore.QSize(20, 15))
		self.step_button.setFocusPolicy(QtCore.Qt.NoFocus)
		self.step_button.setText(_fromUtf8(""))
		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/qshot/step/shading2.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.step_button.setIcon(icon2)
		self.step_button.setFlat(True)
		self.step_button.setObjectName(_fromUtf8("step_button"))

		self.horizontalLayout_2.addWidget(self.step_button)
		self.to_button = QtGui.QPushButton(self.widget)
		self.to_button.setMinimumSize(QtCore.QSize(20, 0))
		self.to_button.setMaximumSize(QtCore.QSize(20, 15))
		self.to_button.setFocusPolicy(QtCore.Qt.NoFocus)
		self.to_button.setText(_fromUtf8(""))
		self.to_button.setIcon(icon2)
		self.to_button.setFlat(True)
		self.to_button.setObjectName(_fromUtf8("to_button"))

		self.horizontalLayout_2.addWidget(self.to_button)
		self.to_label = QtGui.QLabel(self.widget)
		self.to_label.setStyleSheet(_fromUtf8("font-size:11px"))
		self.to_label.setObjectName(_fromUtf8("to_label"))

		self.horizontalLayout_2.addWidget(self.to_label)
		self.to_combo = EntityCombo(self.widget)
		self.to_combo.setFocusPolicy(QtCore.Qt.NoFocus)
		self.to_combo.setStyleSheet(_fromUtf8("font-size:11px"))
		self.to_combo.setObjectName(_fromUtf8("to_combo"))

		self.horizontalLayout_2.addWidget(self.to_combo)
		self.step_label = QtGui.QLabel(self.widget)
		self.step_label.setStyleSheet(_fromUtf8("font-size:11px"))
		self.step_label.setObjectName(_fromUtf8("step_label"))

		self.horizontalLayout_2.addWidget(self.step_label)
		self.step_combo = EntityCombo(self.widget)
		self.step_combo.setFocusPolicy(QtCore.Qt.NoFocus)
		self.step_combo.setStyleSheet(_fromUtf8("font-size:11px"))
		self.step_combo.setObjectName(_fromUtf8("step_combo"))

		self.horizontalLayout_2.addWidget(self.step_combo)
		self.verticalLayout_4.addLayout(self.horizontalLayout_2)
		self.type_radioButtons = QtGui.QScrollArea(self.widget)
		self.type_radioButtons.setMaximumSize(QtCore.QSize(16777215, 18))
		self.type_radioButtons.setFrameShape(QtGui.QFrame.NoFrame)
		self.type_radioButtons.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.type_radioButtons.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.type_radioButtons.setWidgetResizable(True)
		self.type_radioButtons.setObjectName(_fromUtf8("type_radioButtons"))

		self.scrollAreaWidgetContents_3 = QtGui.QWidget()
		self.scrollAreaWidgetContents_3.setGeometry(QtCore.QRect(0, 0, 679, 20))
		self.scrollAreaWidgetContents_3.setObjectName(_fromUtf8("scrollAreaWidgetContents_3"))

		self.horizontalLayout_13 = QtGui.QHBoxLayout(self.scrollAreaWidgetContents_3)
		self.horizontalLayout_13.setMargin(0)
		self.horizontalLayout_13.setObjectName(_fromUtf8("horizontalLayout_13"))

		self.type_todo = QtGui.QRadioButton(self.scrollAreaWidgetContents_3)
		self.type_todo.setMinimumSize(QtCore.QSize(0, 0))
		self.type_todo.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.type_todo.setFocusPolicy(QtCore.Qt.NoFocus)
		self.type_todo.setStyleSheet(_fromUtf8("font-size:11px"))
		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(_fromUtf8("todo.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.type_todo.setIcon(icon3)
		self.type_todo.setChecked(True)
		self.type_todo.setObjectName(_fromUtf8("type_todo"))

		self.horizontalLayout_13.addWidget(self.type_todo)
		self.type_sticky = QtGui.QRadioButton(self.scrollAreaWidgetContents_3)
		self.type_sticky.setMinimumSize(QtCore.QSize(0, 0))
		self.type_sticky.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.type_sticky.setFocusPolicy(QtCore.Qt.NoFocus)
		self.type_sticky.setStyleSheet(_fromUtf8("font-size:11px"))
		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(_fromUtf8("sticky.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.type_sticky.setIcon(icon4)
		self.type_sticky.setObjectName(_fromUtf8("type_sticky"))

		self.horizontalLayout_13.addWidget(self.type_sticky)
		self.type_info = QtGui.QRadioButton(self.scrollAreaWidgetContents_3)
		self.type_info.setMinimumSize(QtCore.QSize(0, 0))
		self.type_info.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.type_info.setFocusPolicy(QtCore.Qt.NoFocus)
		self.type_info.setStyleSheet(_fromUtf8("font-size:11px"))
		icon5 = QtGui.QIcon()
		icon5.addPixmap(QtGui.QPixmap(_fromUtf8("info.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.type_info.setIcon(icon5)
		self.type_info.setObjectName(_fromUtf8("type_info"))

		self.horizontalLayout_13.addWidget(self.type_info)
		self.type_radioButtons.setWidget(self.scrollAreaWidgetContents_3)
		self.verticalLayout_4.addWidget(self.type_radioButtons)
		self.verticalLayout_3.addWidget(self.widget)
		self.frame_edit_note = DroppableFrame(self.scrollAreaWidgetContents)
		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.frame_edit_note.sizePolicy().hasHeightForWidth())
		self.frame_edit_note.setSizePolicy(sizePolicy)
		self.frame_edit_note.setAcceptDrops(True)
		self.frame_edit_note.setStyleSheet(_fromUtf8("background-color: rgb(63, 63, 63);\n"
"border: 1px solid rgb(54,54,54);"))
		self.frame_edit_note.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame_edit_note.setFrameShadow(QtGui.QFrame.Plain)
		self.frame_edit_note.setObjectName(_fromUtf8("frame_edit_note"))

		self.verticalLayout = QtGui.QVBoxLayout(self.frame_edit_note)
		self.verticalLayout.setSpacing(5)
		self.verticalLayout.setMargin(5)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.f_subject = PlainTextEdit(self.frame_edit_note)
		self.f_subject.setMaximumSize(QtCore.QSize(16777215, 25))
		font = QtGui.QFont()
		font.setPointSize(-1)
		font.setBold(True)
		font.setWeight(75)
		self.f_subject.setFont(font)
		self.f_subject.setMouseTracking(True)
		self.f_subject.setAcceptDrops(False)
		self.f_subject.setStyleSheet(_fromUtf8("border: 1px solid transparent;font-size:11px;font-weight:bold"))
		self.f_subject.setFrameShape(QtGui.QFrame.NoFrame)
		self.f_subject.setLineWidth(0)
		self.f_subject.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.f_subject.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.f_subject.setTabChangesFocus(True)
		self.f_subject.setLineWrapMode(QtGui.QPlainTextEdit.NoWrap)
		self.f_subject.setObjectName(_fromUtf8("f_subject"))

		self.verticalLayout.addWidget(self.f_subject)
		self.f_content = PlainTextEdit(self.frame_edit_note)
		self.f_content.setMinimumSize(QtCore.QSize(0, 0))
		self.f_content.setMaximumSize(QtCore.QSize(16777215, 70))
		font = QtGui.QFont()
		font.setPointSize(-1)
		self.f_content.setFont(font)
		self.f_content.setStyleSheet(_fromUtf8("border: 1px solid transparent;font-size:11px"))
		self.f_content.setFrameShape(QtGui.QFrame.NoFrame)
		self.f_content.setFrameShadow(QtGui.QFrame.Plain)
		self.f_content.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.f_content.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.f_content.setTabChangesFocus(True)
		self.f_content.setReadOnly(False)
		self.f_content.setTabStopWidth(30)
		self.f_content.setBackgroundVisible(False)
		self.f_content.setObjectName(_fromUtf8("f_content"))

		self.verticalLayout.addWidget(self.f_content)
		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setSpacing(0)
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.note_picture = ThumbnailButton(self.frame_edit_note)
		self.note_picture.setMinimumSize(QtCore.QSize(0, 0))
		self.note_picture.setMaximumSize(QtCore.QSize(320, 320))
		self.note_picture.setFocusPolicy(QtCore.Qt.NoFocus)
		self.note_picture.setAcceptDrops(True)
		self.note_picture.setStyleSheet(_fromUtf8(""))
		self.note_picture.setText(_fromUtf8(""))
		icon6 = QtGui.QIcon()
		icon6.addPixmap(QtGui.QPixmap(_fromUtf8("S:/pipeline/qshot_storage/thumbnails/Shot/1777/thumbnail_320.jpg")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.note_picture.setIcon(icon6)
		self.note_picture.setIconSize(QtCore.QSize(250, 160))
		self.note_picture.setFlat(True)
		self.note_picture.setObjectName(_fromUtf8("note_picture"))

		self.horizontalLayout_3.addWidget(self.note_picture)
		spacerItem3 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_3.addItem(spacerItem3)
		self.verticalLayout.addLayout(self.horizontalLayout_3)
		self.verticalLayout_3.addWidget(self.frame_edit_note)
		self.noteSaveButtonsWidget = QtGui.QWidget(self.scrollAreaWidgetContents)
		self.noteSaveButtonsWidget.setMinimumSize(QtCore.QSize(0, 0))
		self.noteSaveButtonsWidget.setObjectName(_fromUtf8("noteSaveButtonsWidget"))

		self.horizontalLayout = QtGui.QHBoxLayout(self.noteSaveButtonsWidget)
		self.horizontalLayout.setMargin(0)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		spacerItem4 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem4)
		self.button_cancel = QtGui.QPushButton(self.noteSaveButtonsWidget)
		self.button_cancel.setMinimumSize(QtCore.QSize(82, 25))
		self.button_cancel.setMaximumSize(QtCore.QSize(62, 16777215))
		self.button_cancel.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_cancel.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
"     min-width: 80px;\n"
"    font-size:11px;\n"
" }\n"
"\n"
" QPushButton:hover {\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(99,99,99), stop: 1 rgb(77,77,77));\n"
" }\n"
"\n"
" QPushButton:pressed {\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(120,120,120), stop: 1 rgb(99,99,99));\n"
" }\n"
"/*\n"
" QPushButton:flat {\n"
"     border: none;  no border for a flat push button\n"
" }\n"
"*/\n"
" QPushButton:default {\n"
"     border-color: navy; /* make the default button prominent */\n"
" }"))
		self.button_cancel.setFlat(True)
		self.button_cancel.setObjectName(_fromUtf8("button_cancel"))

		self.horizontalLayout.addWidget(self.button_cancel)
		self.button_revert = QtGui.QPushButton(self.noteSaveButtonsWidget)
		self.button_revert.setMinimumSize(QtCore.QSize(82, 25))
		self.button_revert.setMaximumSize(QtCore.QSize(62, 16777215))
		self.button_revert.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_revert.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
"     min-width: 80px;\n"
"    font-size:11px;\n"
" }\n"
"\n"
" QPushButton:hover {\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(99,99,99), stop: 1 rgb(77,77,77));\n"
" }\n"
"\n"
" QPushButton:pressed {\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(120,120,120), stop: 1 rgb(99,99,99));\n"
" }\n"
"/*\n"
" QPushButton:flat {\n"
"     border: none;  no border for a flat push button\n"
" }\n"
"*/\n"
" QPushButton:default {\n"
"     border-color: navy; /* make the default button prominent */\n"
" }"))
		self.button_revert.setFlat(True)
		self.button_revert.setObjectName(_fromUtf8("button_revert"))

		self.horizontalLayout.addWidget(self.button_revert)
		self.button_save = QtGui.QPushButton(self.noteSaveButtonsWidget)
		self.button_save.setMinimumSize(QtCore.QSize(82, 25))
		self.button_save.setMaximumSize(QtCore.QSize(62, 16777215))
		self.button_save.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_save.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
"     min-width: 80px;\n"
"    font-size:11px;\n"
" }\n"
"\n"
" QPushButton:hover {\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(99,99,99), stop: 1 rgb(77,77,77));\n"
" }\n"
"\n"
" QPushButton:pressed {\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(120,120,120), stop: 1 rgb(99,99,99));\n"
" }\n"
"/*\n"
" QPushButton:flat {\n"
"     border: none;  no border for a flat push button\n"
" }\n"
"*/\n"
" QPushButton:default {\n"
"     border-color: navy; /* make the default button prominent */\n"
" }"))
		self.button_save.setFlat(True)
		self.button_save.setObjectName(_fromUtf8("button_save"))

		self.horizontalLayout.addWidget(self.button_save)
		self.verticalLayout_3.addWidget(self.noteSaveButtonsWidget)
		self.noteCreateButtonsWidget = QtGui.QWidget(self.scrollAreaWidgetContents)
		self.noteCreateButtonsWidget.setObjectName(_fromUtf8("noteCreateButtonsWidget"))

		self.horizontalLayout_5 = QtGui.QHBoxLayout(self.noteCreateButtonsWidget)
		self.horizontalLayout_5.setMargin(0)
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		spacerItem5 = QtGui.QSpacerItem(40, 13, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_5.addItem(spacerItem5)
		self.button_tools = QtGui.QPushButton(self.noteCreateButtonsWidget)
		self.button_tools.setMinimumSize(QtCore.QSize(35, 25))
		self.button_tools.setMaximumSize(QtCore.QSize(35, 16777215))
		self.button_tools.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_tools.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
" }\n"
"\n"
"\n"
" QPushButton:hover {\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(99,99,99), stop: 1 rgb(77,77,77));\n"
" }\n"
"\n"
" QPushButton:pressed {\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(120,120,120), stop: 1 rgb(99,99,99));\n"
" }\n"
"/*\n"
" QPushButton:flat {\n"
"     border: none;  no border for a flat push button\n"
" }\n"
"*/\n"
" QPushButton:default {\n"
"     border-color: navy; /* make the default button prominent */\n"
" }\n"
"QPushButton::menu-indicator {\n"
"                    image: url(:ice.png);\n"
"                    subcontrol-origin: padding;\n"
"                    subcontrol-position: right bottom;\n"
"                    left: 6px;\n"
"                }"))
		self.button_tools.setText(_fromUtf8(""))
		icon7 = QtGui.QIcon()
		icon7.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/actions/hammer_wrench.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_tools.setIcon(icon7)
		self.button_tools.setFlat(True)
		self.button_tools.setObjectName(_fromUtf8("button_tools"))

		self.horizontalLayout_5.addWidget(self.button_tools)
		self.button_screenGrab = QtGui.QPushButton(self.noteCreateButtonsWidget)
		self.button_screenGrab.setMinimumSize(QtCore.QSize(35, 25))
		self.button_screenGrab.setMaximumSize(QtCore.QSize(35, 16777215))
		self.button_screenGrab.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_screenGrab.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
" }\n"
"\n"
"\n"
" QPushButton:hover {\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(99,99,99), stop: 1 rgb(77,77,77));\n"
" }\n"
"\n"
" QPushButton:pressed {\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(120,120,120), stop: 1 rgb(99,99,99));\n"
" }\n"
"/*\n"
" QPushButton:flat {\n"
"     border: none;  no border for a flat push button\n"
" }\n"
"*/\n"
" QPushButton:default {\n"
"     border-color: navy; /* make the default button prominent */\n"
" }"))
		self.button_screenGrab.setText(_fromUtf8(""))
		icon8 = QtGui.QIcon()
		icon8.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/film/camera_negative.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_screenGrab.setIcon(icon8)
		self.button_screenGrab.setFlat(True)
		self.button_screenGrab.setObjectName(_fromUtf8("button_screenGrab"))

		self.horizontalLayout_5.addWidget(self.button_screenGrab)
		self.button_show_mail = QtGui.QPushButton(self.noteCreateButtonsWidget)
		self.button_show_mail.setMinimumSize(QtCore.QSize(35, 25))
		self.button_show_mail.setMaximumSize(QtCore.QSize(35, 16777215))
		self.button_show_mail.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_show_mail.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: rgb(77,77,77);\n"
" }\n"
"QPushButton:hover{ background-color:  rgb(99,99,99);}\n"
"QPushButton:pressed {background-color: rgb(121,121,121);}\n"
"QPushButton:pressed {background-color: rgb(141,141,141);}\n"
"QPushButton::menu-indicator {\n"
"                    image: url(:nada.png);\n"
"                    subcontrol-origin: padding;\n"
"                    subcontrol-position: right bottom;\n"
"                    left: 6px;}"))
		self.button_show_mail.setText(_fromUtf8(""))
		icon9 = QtGui.QIcon()
		icon9.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/actions/mail.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_show_mail.setIcon(icon9)
		self.button_show_mail.setCheckable(False)
		self.button_show_mail.setChecked(False)
		self.button_show_mail.setFlat(True)
		self.button_show_mail.setObjectName(_fromUtf8("button_show_mail"))

		self.horizontalLayout_5.addWidget(self.button_show_mail)
		self.button_reply_add = QtGui.QPushButton(self.noteCreateButtonsWidget)
		self.button_reply_add.setMinimumSize(QtCore.QSize(82, 25))
		self.button_reply_add.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_reply_add.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
"     min-width: 80px;\n"
"    font-size:11px;\n"
" }\n"
"\n"
" QPushButton:hover {\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(99,99,99), stop: 1 rgb(77,77,77));\n"
" }\n"
"\n"
" QPushButton:pressed {\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(120,120,120), stop: 1 rgb(99,99,99));\n"
" }\n"
"/*\n"
" QPushButton:flat {\n"
"     border: none;  no border for a flat push button\n"
" }\n"
"*/\n"
" QPushButton:default {\n"
"     border-color: navy; /* make the default button prominent */\n"
" }"))
		self.button_reply_add.setFlat(True)
		self.button_reply_add.setObjectName(_fromUtf8("button_reply_add"))

		self.horizontalLayout_5.addWidget(self.button_reply_add)
		self.verticalLayout_3.addWidget(self.noteCreateButtonsWidget)
		self._row7_sendMail = QtGui.QWidget(self.scrollAreaWidgetContents)
		self._row7_sendMail.setMinimumSize(QtCore.QSize(0, 124))
		self._row7_sendMail.setMaximumSize(QtCore.QSize(16777215, 91))
		self._row7_sendMail.setObjectName(_fromUtf8("_row7_sendMail"))

		self.verticalLayout_5 = QtGui.QVBoxLayout(self._row7_sendMail)
		self.verticalLayout_5.setMargin(0)
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.label_email_to = QtGui.QLabel(self._row7_sendMail)
		self.label_email_to.setMinimumSize(QtCore.QSize(55, 0))
		self.label_email_to.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.label_email_to.setObjectName(_fromUtf8("label_email_to"))

		self.verticalLayout_5.addWidget(self.label_email_to)
		self.email_recipients = UserTagWidget(self._row7_sendMail)
		self.email_recipients.setMinimumSize(QtCore.QSize(0, 47))
		self.email_recipients.setMaximumSize(QtCore.QSize(16777215, 47))
		self.email_recipients.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.email_recipients.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.email_recipients.setObjectName(_fromUtf8("email_recipients"))

		self.verticalLayout_5.addWidget(self.email_recipients)
		self.email_comment = QtGui.QLineEdit(self._row7_sendMail)
		self.email_comment.setStyleSheet(_fromUtf8("font-size:11px"))
		self.email_comment.setMaxLength(80)
		self.email_comment.setObjectName(_fromUtf8("email_comment"))

		self.verticalLayout_5.addWidget(self.email_comment)
		self.mailButtonsWidget = QtGui.QWidget(self._row7_sendMail)
		self.mailButtonsWidget.setMinimumSize(QtCore.QSize(0, 31))
		self.mailButtonsWidget.setObjectName(_fromUtf8("mailButtonsWidget"))

		self.horizontalLayout_10 = QtGui.QHBoxLayout(self.mailButtonsWidget)
		self.horizontalLayout_10.setSpacing(0)
		self.horizontalLayout_10.setContentsMargins(0, 0, 0, 6)
		self.horizontalLayout_10.setObjectName(_fromUtf8("horizontalLayout_10"))

		spacerItem6 = QtGui.QSpacerItem(266, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_10.addItem(spacerItem6)
		self.spinnerWidget = Busy_Indicator_Widget(self.mailButtonsWidget)
		self.spinnerWidget.setMinimumSize(QtCore.QSize(20, 20))
		self.spinnerWidget.setMaximumSize(QtCore.QSize(20, 20))
		self.spinnerWidget.setObjectName(_fromUtf8("spinnerWidget"))

		self.horizontalLayout_10.addWidget(self.spinnerWidget)
		self.button_send_mail = QtGui.QPushButton(self.mailButtonsWidget)
		self.button_send_mail.setMinimumSize(QtCore.QSize(53, 27))
		self.button_send_mail.setMaximumSize(QtCore.QSize(16777215, 27))
		self.button_send_mail.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    font-size:11px;\n"
"    background: #4479BA;\n"
"    color:  white;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.button_send_mail.setObjectName(_fromUtf8("button_send_mail"))

		self.horizontalLayout_10.addWidget(self.button_send_mail)
		self.verticalLayout_5.addWidget(self.mailButtonsWidget)
		self.verticalLayout_3.addWidget(self._row7_sendMail)
		self.frame_replies = QtGui.QWidget(self.scrollAreaWidgetContents)
		self.frame_replies.setObjectName(_fromUtf8("frame_replies"))

		self.verticalLayout_6 = QtGui.QVBoxLayout(self.frame_replies)
		self.verticalLayout_6.setMargin(0)
		self.verticalLayout_6.setObjectName(_fromUtf8("verticalLayout_6"))

		self.verticalLayout_3.addWidget(self.frame_replies)
		self.reply_label = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.reply_label.setObjectName(_fromUtf8("reply_label"))

		self.verticalLayout_3.addWidget(self.reply_label)
		self.frame_add_reply = QtGui.QFrame(self.scrollAreaWidgetContents)
		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.frame_add_reply.sizePolicy().hasHeightForWidth())
		self.frame_add_reply.setSizePolicy(sizePolicy)
		self.frame_add_reply.setStyleSheet(_fromUtf8("background-color: rgb(63, 63, 63);\n"
"border: 1px solid rgb(54,54,54);"))
		self.frame_add_reply.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame_add_reply.setFrameShadow(QtGui.QFrame.Plain)
		self.frame_add_reply.setObjectName(_fromUtf8("frame_add_reply"))

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.frame_add_reply)
		self.verticalLayout_2.setSpacing(5)
		self.verticalLayout_2.setMargin(5)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.add_reply_textedit = PlainTextEdit(self.frame_add_reply)
		self.add_reply_textedit.setMinimumSize(QtCore.QSize(0, 0))
		self.add_reply_textedit.setMaximumSize(QtCore.QSize(16777215, 70))
		font = QtGui.QFont()
		font.setPointSize(-1)
		self.add_reply_textedit.setFont(font)
		self.add_reply_textedit.setStyleSheet(_fromUtf8("border: 1px solid transparent;font-size:12px"))
		self.add_reply_textedit.setFrameShape(QtGui.QFrame.NoFrame)
		self.add_reply_textedit.setFrameShadow(QtGui.QFrame.Plain)
		self.add_reply_textedit.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.add_reply_textedit.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.add_reply_textedit.setTabChangesFocus(True)
		self.add_reply_textedit.setReadOnly(False)
		self.add_reply_textedit.setPlainText(_fromUtf8(""))
		self.add_reply_textedit.setTabStopWidth(30)
		self.add_reply_textedit.setBackgroundVisible(False)
		self.add_reply_textedit.setObjectName(_fromUtf8("add_reply_textedit"))

		self.verticalLayout_2.addWidget(self.add_reply_textedit)
		self.verticalLayout_3.addWidget(self.frame_add_reply)
		self.replySaveButtonsWidget = QtGui.QWidget(self.scrollAreaWidgetContents)
		self.replySaveButtonsWidget.setObjectName(_fromUtf8("replySaveButtonsWidget"))

		self.horizontalLayout_6 = QtGui.QHBoxLayout(self.replySaveButtonsWidget)
		self.horizontalLayout_6.setMargin(0)
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		spacerItem7 = QtGui.QSpacerItem(40, 13, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_6.addItem(spacerItem7)
		self.button_reply_cancel = QtGui.QPushButton(self.replySaveButtonsWidget)
		self.button_reply_cancel.setEnabled(True)
		self.button_reply_cancel.setMinimumSize(QtCore.QSize(82, 25))
		self.button_reply_cancel.setMaximumSize(QtCore.QSize(62, 16777215))
		self.button_reply_cancel.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_reply_cancel.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
"     min-width: 80px;\n"
"    font-size:11px;\n"
" }\n"
"\n"
" QPushButton:hover {\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(99,99,99), stop: 1 rgb(77,77,77));\n"
" }\n"
"\n"
" QPushButton:pressed {\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(120,120,120), stop: 1 rgb(99,99,99));\n"
" }\n"
"/*\n"
" QPushButton:flat {\n"
"     border: none;  no border for a flat push button\n"
" }\n"
"*/\n"
" QPushButton:default {\n"
"     border-color: navy; /* make the default button prominent */\n"
" }"))
		self.button_reply_cancel.setFlat(True)
		self.button_reply_cancel.setObjectName(_fromUtf8("button_reply_cancel"))

		self.horizontalLayout_6.addWidget(self.button_reply_cancel)
		self.button_reply_save = QtGui.QPushButton(self.replySaveButtonsWidget)
		self.button_reply_save.setMinimumSize(QtCore.QSize(82, 25))
		self.button_reply_save.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_reply_save.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
"     min-width: 80px;\n"
"    font-size:11px;\n"
" }\n"
"\n"
" QPushButton:hover {\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(99,99,99), stop: 1 rgb(77,77,77));\n"
" }\n"
"\n"
" QPushButton:pressed {\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(120,120,120), stop: 1 rgb(99,99,99));\n"
" }\n"
"/*\n"
" QPushButton:flat {\n"
"     border: none;  no border for a flat push button\n"
" }\n"
"*/\n"
" QPushButton:default {\n"
"     border-color: navy; /* make the default button prominent */\n"
" }"))
		self.button_reply_save.setFlat(True)
		self.button_reply_save.setObjectName(_fromUtf8("button_reply_save"))

		self.horizontalLayout_6.addWidget(self.button_reply_save)
		self.verticalLayout_3.addWidget(self.replySaveButtonsWidget)
		self.putWidgetShitHere = QtGui.QWidget(self.scrollAreaWidgetContents)
		self.putWidgetShitHere.setObjectName(_fromUtf8("putWidgetShitHere"))

		self.horizontalLayout_4 = QtGui.QHBoxLayout(self.putWidgetShitHere)
		self.horizontalLayout_4.setMargin(0)
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.verticalLayout_3.addWidget(self.putWidgetShitHere)
		spacerItem8 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_3.addItem(spacerItem8)
		spacerItem9 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_3.addItem(spacerItem9)
		spacerItem10 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_3.addItem(spacerItem10)
		spacerItem11 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_3.addItem(spacerItem11)
		spacerItem12 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_3.addItem(spacerItem12)
		self.label = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.label.setStyleSheet(_fromUtf8("color:grey;font-size:11"))
		self.label.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label.setObjectName(_fromUtf8("label"))

		self.verticalLayout_3.addWidget(self.label)
		self.label_2 = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.label_2.setStyleSheet(_fromUtf8("color:grey;font-size:11"))
		self.label_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_2.setObjectName(_fromUtf8("label_2"))

		self.verticalLayout_3.addWidget(self.label_2)
		ScrollArea.setWidget(self.scrollAreaWidgetContents)

		self.retranslateUi(ScrollArea)
		QtCore.QMetaObject.connectSlotsByName(ScrollArea)

	def retranslateUi(self, ScrollArea):
		ScrollArea.setWindowTitle(_translate("ScrollArea", "ScrollArea", None))
		self.f_author.setText(_translate("ScrollArea", "{author}", None))
		self.f_created_at.setText(_translate("ScrollArea", "{created_at}", None))
		self.to_label.setText(_translate("ScrollArea", "To :", None))
		self.step_label.setText(_translate("ScrollArea", " Step:  ", None))
		self.type_todo.setText(_translate("ScrollArea", "To Do", None))
		self.type_sticky.setText(_translate("ScrollArea", "Sticky", None))
		self.type_info.setText(_translate("ScrollArea", "Comment", None))
		self.f_subject.setPlainText(_translate("ScrollArea", "{f_subject}", None))
		self.f_content.setPlainText(_translate("ScrollArea", "a\n"
"b\n"
"c\n"
"d", None))
		self.button_cancel.setText(_translate("ScrollArea", "Cancel", None))
		self.button_revert.setText(_translate("ScrollArea", "Revert", None))
		self.button_save.setText(_translate("ScrollArea", "Save", None))
		self.button_reply_add.setText(_translate("ScrollArea", "Add Reply", None))
		self.label_email_to.setText(_translate("ScrollArea", "To:", None))
		self.email_comment.setPlaceholderText(_translate("ScrollArea", "Short Comment", None))
		self.button_send_mail.setText(_translate("ScrollArea", "Send", None))
		self.reply_label.setText(_translate("ScrollArea", "Reply:", None))
		self.button_reply_cancel.setText(_translate("ScrollArea", "Cancel", None))
		self.button_reply_save.setText(_translate("ScrollArea", "Save", None))
		self.label.setText(_translate("ScrollArea", "Tip: Type the step first in the subject line to set", None))
		self.label_2.setText(_translate("ScrollArea", "<html><head/><body><p>the pipeline step. For example <span style=\" font-style:italic;\">anim: Fix walk</span></p></body></html>", None))

from qshot.gui.widgets.userWidgets import UserTagWidget
from qshot.gui.widgets import EntityCombo
from qshot.qt.widgets.busySpinner import Busy_Indicator_Widget
from qshot.entities.note.note_widgets import DroppableFrame, ThumbnailButton, PlainTextEdit

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	ScrollArea = QtGui.QScrollArea()
	ui = Ui_ScrollArea()
	ui.setupUi(ScrollArea)
	ScrollArea.show()
	sys.exit(app.exec_())

