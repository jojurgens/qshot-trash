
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

		Form.resize(423, 720)
		self.verticalLayout_9 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_9.setObjectName(_fromUtf8("verticalLayout_9"))

		self._widget2_middle = _NoteWidget(Form)
		self._widget2_middle.setObjectName(_fromUtf8("_widget2_middle"))

		self.verticalLayout_8 = QtGui.QVBoxLayout(self._widget2_middle)
		self.verticalLayout_8.setObjectName(_fromUtf8("verticalLayout_8"))

		self.scrollArea = _NoteScrollArea(self._widget2_middle)
		self.scrollArea.setFrameShape(QtGui.QFrame.NoFrame)
		self.scrollArea.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOn)
		self.scrollArea.setWidgetResizable(True)
		self.scrollArea.setObjectName(_fromUtf8("scrollArea"))

		self.scrollAreaWidgetContents = QtGui.QWidget()
		self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 370, 610))
		self.scrollAreaWidgetContents.setObjectName(_fromUtf8("scrollAreaWidgetContents"))

		self.verticalLayout_7 = QtGui.QVBoxLayout(self.scrollAreaWidgetContents)
		self.verticalLayout_7.setObjectName(_fromUtf8("verticalLayout_7"))

		self.row_authorDate = _NoteWidget(self.scrollAreaWidgetContents)
		self.row_authorDate.setMinimumSize(QtCore.QSize(0, 20))
		self.row_authorDate.setObjectName(_fromUtf8("row_authorDate"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout(self.row_authorDate)
		self.horizontalLayout_2.setSpacing(0)
		self.horizontalLayout_2.setMargin(0)
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		spacerItem = QtGui.QSpacerItem(13, 13, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem)
		self.f_author = _NoteLabel(self.row_authorDate)
		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Segoe UI"))
		font.setPointSize(11)
		font.setBold(True)
		font.setWeight(75)
		self.f_author.setFont(font)
		self.f_author.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft)
		self.f_author.setObjectName(_fromUtf8("f_author"))

		self.horizontalLayout_2.addWidget(self.f_author)
		spacerItem1 = QtGui.QSpacerItem(13, 13, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem1)
		spacerItem2 = QtGui.QSpacerItem(72, 17, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem2)
		self.f_created_at = _NoteLabel(self.row_authorDate)
		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Segoe UI"))
		self.f_created_at.setFont(font)
		self.f_created_at.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_created_at.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.f_created_at.setObjectName(_fromUtf8("f_created_at"))

		self.horizontalLayout_2.addWidget(self.f_created_at)
		spacerItem3 = QtGui.QSpacerItem(13, 13, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem3)
		self.button_status = _NoteButton(self.row_authorDate)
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
		self.button_type = _NoteButton(self.row_authorDate)
		self.button_type.setMinimumSize(QtCore.QSize(20, 0))
		self.button_type.setMaximumSize(QtCore.QSize(20, 15))
		self.button_type.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_type.setText(_fromUtf8(""))
		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/qshot/status/info.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_type.setIcon(icon1)
		self.button_type.setFlat(True)
		self.button_type.setObjectName(_fromUtf8("button_type"))

		self.horizontalLayout_2.addWidget(self.button_type)
		self.step_button = _NoteButton(self.row_authorDate)
		self.step_button.setMinimumSize(QtCore.QSize(20, 0))
		self.step_button.setMaximumSize(QtCore.QSize(20, 15))
		self.step_button.setFocusPolicy(QtCore.Qt.NoFocus)
		self.step_button.setText(_fromUtf8(""))
		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/qshot/step/model.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.step_button.setIcon(icon2)
		self.step_button.setFlat(True)
		self.step_button.setObjectName(_fromUtf8("step_button"))

		self.horizontalLayout_2.addWidget(self.step_button)
		self.verticalLayout_7.addWidget(self.row_authorDate)
		self.widget = _NoteWidget(self.scrollAreaWidgetContents)
		self.widget.setMinimumSize(QtCore.QSize(0, 49))
		self.widget.setMaximumSize(QtCore.QSize(16777215, 49))
		self.widget.setObjectName(_fromUtf8("widget"))

		self.verticalLayout_4 = QtGui.QVBoxLayout(self.widget)
		self.verticalLayout_4.setSpacing(0)
		self.verticalLayout_4.setMargin(0)
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.type_radioButtons = _NoteScrollArea(self.widget)
		self.type_radioButtons.setMaximumSize(QtCore.QSize(16777215, 18))
		self.type_radioButtons.setFrameShape(QtGui.QFrame.NoFrame)
		self.type_radioButtons.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.type_radioButtons.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.type_radioButtons.setWidgetResizable(True)
		self.type_radioButtons.setObjectName(_fromUtf8("type_radioButtons"))

		self.scrollAreaWidgetContents_3 = QtGui.QWidget()
		self.scrollAreaWidgetContents_3.setGeometry(QtCore.QRect(0, 0, 352, 20))
		self.scrollAreaWidgetContents_3.setObjectName(_fromUtf8("scrollAreaWidgetContents_3"))

		self.horizontalLayout_13 = QtGui.QHBoxLayout(self.scrollAreaWidgetContents_3)
		self.horizontalLayout_13.setMargin(0)
		self.horizontalLayout_13.setObjectName(_fromUtf8("horizontalLayout_13"))

		self.type_todo = _NoteRadioButton(self.scrollAreaWidgetContents_3)
		self.type_todo.setMinimumSize(QtCore.QSize(0, 0))
		self.type_todo.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.type_todo.setFocusPolicy(QtCore.Qt.NoFocus)
		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(_fromUtf8("todo.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.type_todo.setIcon(icon3)
		self.type_todo.setChecked(True)
		self.type_todo.setObjectName(_fromUtf8("type_todo"))

		self.horizontalLayout_13.addWidget(self.type_todo)
		self.type_sticky = _NoteRadioButton(self.scrollAreaWidgetContents_3)
		self.type_sticky.setMinimumSize(QtCore.QSize(0, 0))
		self.type_sticky.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.type_sticky.setFocusPolicy(QtCore.Qt.NoFocus)
		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(_fromUtf8("sticky.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.type_sticky.setIcon(icon4)
		self.type_sticky.setObjectName(_fromUtf8("type_sticky"))

		self.horizontalLayout_13.addWidget(self.type_sticky)
		self.type_info = _NoteRadioButton(self.scrollAreaWidgetContents_3)
		self.type_info.setMinimumSize(QtCore.QSize(0, 0))
		self.type_info.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.type_info.setFocusPolicy(QtCore.Qt.NoFocus)
		icon5 = QtGui.QIcon()
		icon5.addPixmap(QtGui.QPixmap(_fromUtf8("info.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.type_info.setIcon(icon5)
		self.type_info.setObjectName(_fromUtf8("type_info"))

		self.horizontalLayout_13.addWidget(self.type_info)
		self.type_radioButtons.setWidget(self.scrollAreaWidgetContents_3)
		self.verticalLayout_4.addWidget(self.type_radioButtons)
		self.horizontalLayout_8 = QtGui.QHBoxLayout()
		self.horizontalLayout_8.setContentsMargins(-1, 9, -1, -1)
		self.horizontalLayout_8.setObjectName(_fromUtf8("horizontalLayout_8"))

		spacerItem4 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_8.addItem(spacerItem4)
		self.step_label = QtGui.QLabel(self.widget)
		self.step_label.setObjectName(_fromUtf8("step_label"))

		self.horizontalLayout_8.addWidget(self.step_label)
		self.step_combo = EntityCombo(self.widget)
		self.step_combo.setFocusPolicy(QtCore.Qt.NoFocus)
		self.step_combo.setObjectName(_fromUtf8("step_combo"))

		self.horizontalLayout_8.addWidget(self.step_combo)
		self.verticalLayout_4.addLayout(self.horizontalLayout_8)
		self.verticalLayout_7.addWidget(self.widget)
		self.frame_edit_note = DroppableFrame(self.scrollAreaWidgetContents)
		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.frame_edit_note.sizePolicy().hasHeightForWidth())
		self.frame_edit_note.setSizePolicy(sizePolicy)
		self.frame_edit_note.setMaximumSize(QtCore.QSize(16777215, 200))
		self.frame_edit_note.setAcceptDrops(True)
		self.frame_edit_note.setStyleSheet(_fromUtf8("background-color: rgb(63, 63, 63);\n"
"border: 1px solid rgb(54,54,54);"))
		self.frame_edit_note.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame_edit_note.setFrameShadow(QtGui.QFrame.Plain)
		self.frame_edit_note.setObjectName(_fromUtf8("frame_edit_note"))

		self.verticalLayout_3 = QtGui.QVBoxLayout(self.frame_edit_note)
		self.verticalLayout_3.setSpacing(5)
		self.verticalLayout_3.setMargin(5)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.f_subject = PlainTextEdit(self.frame_edit_note)
		self.f_subject.setMaximumSize(QtCore.QSize(16777215, 25))
		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Segoe UI"))
		font.setPointSize(9)
		font.setBold(True)
		font.setWeight(75)
		self.f_subject.setFont(font)
		self.f_subject.setMouseTracking(True)
		self.f_subject.setAcceptDrops(False)
		self.f_subject.setStyleSheet(_fromUtf8("border: 1px solid transparent"))
		self.f_subject.setFrameShape(QtGui.QFrame.NoFrame)
		self.f_subject.setLineWidth(0)
		self.f_subject.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.f_subject.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.f_subject.setTabChangesFocus(True)
		self.f_subject.setLineWrapMode(QtGui.QPlainTextEdit.NoWrap)
		self.f_subject.setObjectName(_fromUtf8("f_subject"))

		self.verticalLayout_3.addWidget(self.f_subject)
		self.f_content = PlainTextEdit(self.frame_edit_note)
		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Fixed)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.f_content.sizePolicy().hasHeightForWidth())
		self.f_content.setSizePolicy(sizePolicy)
		self.f_content.setMinimumSize(QtCore.QSize(0, 0))
		self.f_content.setMaximumSize(QtCore.QSize(16777215, 70))
		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Segoe UI"))
		font.setPointSize(9)
		self.f_content.setFont(font)
		self.f_content.setStyleSheet(_fromUtf8("border: 1px solid transparent"))
		self.f_content.setFrameShape(QtGui.QFrame.NoFrame)
		self.f_content.setFrameShadow(QtGui.QFrame.Plain)
		self.f_content.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.f_content.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.f_content.setTabChangesFocus(True)
		self.f_content.setReadOnly(False)
		self.f_content.setTabStopWidth(30)
		self.f_content.setBackgroundVisible(False)
		self.f_content.setObjectName(_fromUtf8("f_content"))

		self.verticalLayout_3.addWidget(self.f_content)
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
		spacerItem5 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_3.addItem(spacerItem5)
		self.verticalLayout_3.addLayout(self.horizontalLayout_3)
		self.verticalLayout_7.addWidget(self.frame_edit_note)
		self.noteSaveButtonsWidget = _NoteWidget(self.scrollAreaWidgetContents)
		self.noteSaveButtonsWidget.setMinimumSize(QtCore.QSize(0, 0))
		self.noteSaveButtonsWidget.setObjectName(_fromUtf8("noteSaveButtonsWidget"))

		self.horizontalLayout_4 = QtGui.QHBoxLayout(self.noteSaveButtonsWidget)
		self.horizontalLayout_4.setMargin(0)
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		spacerItem6 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_4.addItem(spacerItem6)
		self.button_add_note = _NoteButton(self.noteSaveButtonsWidget)
		self.button_add_note.setMinimumSize(QtCore.QSize(82, 25))
		self.button_add_note.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_add_note.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
"     min-width: 80px;\n"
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
		self.button_add_note.setFlat(True)
		self.button_add_note.setObjectName(_fromUtf8("button_add_note"))

		self.horizontalLayout_4.addWidget(self.button_add_note)
		self.button_cancel = _NoteButton(self.noteSaveButtonsWidget)
		self.button_cancel.setMinimumSize(QtCore.QSize(82, 25))
		self.button_cancel.setMaximumSize(QtCore.QSize(62, 16777215))
		self.button_cancel.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_cancel.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
"     min-width: 80px;\n"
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

		self.horizontalLayout_4.addWidget(self.button_cancel)
		self.button_revert = _NoteButton(self.noteSaveButtonsWidget)
		self.button_revert.setMinimumSize(QtCore.QSize(82, 25))
		self.button_revert.setMaximumSize(QtCore.QSize(62, 16777215))
		self.button_revert.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_revert.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
"     min-width: 80px;\n"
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

		self.horizontalLayout_4.addWidget(self.button_revert)
		self.button_save = _NoteButton(self.noteSaveButtonsWidget)
		self.button_save.setMinimumSize(QtCore.QSize(82, 25))
		self.button_save.setMaximumSize(QtCore.QSize(62, 16777215))
		self.button_save.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_save.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
"     min-width: 80px;\n"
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

		self.horizontalLayout_4.addWidget(self.button_save)
		self.verticalLayout_7.addWidget(self.noteSaveButtonsWidget)
		self.noteCreateButtonsWidget = _NoteWidget(self.scrollAreaWidgetContents)
		self.noteCreateButtonsWidget.setObjectName(_fromUtf8("noteCreateButtonsWidget"))

		self.horizontalLayout_5 = QtGui.QHBoxLayout(self.noteCreateButtonsWidget)
		self.horizontalLayout_5.setMargin(0)
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		spacerItem7 = QtGui.QSpacerItem(40, 13, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_5.addItem(spacerItem7)
		self.button_tools = _NoteButton(self.noteCreateButtonsWidget)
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
		self.button_screenGrab = _NoteButton(self.noteCreateButtonsWidget)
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
		self.button_reopen_note = _NoteButton(self.noteCreateButtonsWidget)
		self.button_reopen_note.setMinimumSize(QtCore.QSize(82, 25))
		self.button_reopen_note.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_reopen_note.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
"     min-width: 80px;\n"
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
		self.button_reopen_note.setFlat(True)
		self.button_reopen_note.setObjectName(_fromUtf8("button_reopen_note"))

		self.horizontalLayout_5.addWidget(self.button_reopen_note)
		self.button_close_note = _NoteButton(self.noteCreateButtonsWidget)
		self.button_close_note.setMinimumSize(QtCore.QSize(82, 25))
		self.button_close_note.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_close_note.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
"     min-width: 80px;\n"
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
		self.button_close_note.setFlat(True)
		self.button_close_note.setObjectName(_fromUtf8("button_close_note"))

		self.horizontalLayout_5.addWidget(self.button_close_note)
		self.button_reply_add = _NoteButton(self.noteCreateButtonsWidget)
		self.button_reply_add.setMinimumSize(QtCore.QSize(82, 25))
		self.button_reply_add.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_reply_add.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
"     min-width: 80px;\n"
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
		self.verticalLayout_7.addWidget(self.noteCreateButtonsWidget)
		self.frame_replies_2 = _NoteWidget(self.scrollAreaWidgetContents)
		self.frame_replies_2.setObjectName(_fromUtf8("frame_replies_2"))

		self.verticalLayout_10 = QtGui.QVBoxLayout(self.frame_replies_2)
		self.verticalLayout_10.setObjectName(_fromUtf8("verticalLayout_10"))

		self.verticalLayout_7.addWidget(self.frame_replies_2)
		self.frame_replies = _NoteWidget(self.scrollAreaWidgetContents)
		self.frame_replies.setObjectName(_fromUtf8("frame_replies"))

		self.verticalLayout_6 = QtGui.QVBoxLayout(self.frame_replies)
		self.verticalLayout_6.setObjectName(_fromUtf8("verticalLayout_6"))

		self.reply_label = _NoteLabel(self.frame_replies)
		self.reply_label.setObjectName(_fromUtf8("reply_label"))

		self.verticalLayout_6.addWidget(self.reply_label)
		self.frame_add_reply = _NoteWidget(self.frame_replies)
		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.frame_add_reply.sizePolicy().hasHeightForWidth())
		self.frame_add_reply.setSizePolicy(sizePolicy)
		self.frame_add_reply.setStyleSheet(_fromUtf8("background-color: rgb(63, 63, 63);\n"
"border: 1px solid rgb(54,54,54);"))
		self.frame_add_reply.setObjectName(_fromUtf8("frame_add_reply"))

		self.verticalLayout_5 = QtGui.QVBoxLayout(self.frame_add_reply)
		self.verticalLayout_5.setSpacing(5)
		self.verticalLayout_5.setMargin(5)
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.add_reply_textedit = PlainTextEdit(self.frame_add_reply)
		self.add_reply_textedit.setMinimumSize(QtCore.QSize(0, 0))
		self.add_reply_textedit.setMaximumSize(QtCore.QSize(16777215, 70))
		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Segoe UI"))
		font.setPointSize(9)
		self.add_reply_textedit.setFont(font)
		self.add_reply_textedit.setStyleSheet(_fromUtf8("border: 1px solid transparent"))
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

		self.verticalLayout_5.addWidget(self.add_reply_textedit)
		self.verticalLayout_6.addWidget(self.frame_add_reply)
		self.replySaveButtonsWidget = _NoteWidget(self.frame_replies)
		self.replySaveButtonsWidget.setObjectName(_fromUtf8("replySaveButtonsWidget"))

		self.horizontalLayout_6 = QtGui.QHBoxLayout(self.replySaveButtonsWidget)
		self.horizontalLayout_6.setMargin(0)
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		spacerItem8 = QtGui.QSpacerItem(40, 13, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_6.addItem(spacerItem8)
		self.to_label = _NoteLabel(self.replySaveButtonsWidget)
		self.to_label.setObjectName(_fromUtf8("to_label"))

		self.horizontalLayout_6.addWidget(self.to_label)
		self.to_combo = EntityCombo(self.replySaveButtonsWidget)
		self.to_combo.setFocusPolicy(QtCore.Qt.NoFocus)
		self.to_combo.setObjectName(_fromUtf8("to_combo"))

		self.horizontalLayout_6.addWidget(self.to_combo)
		self.to_button = QtGui.QPushButton(self.replySaveButtonsWidget)
		self.to_button.setMinimumSize(QtCore.QSize(20, 0))
		self.to_button.setMaximumSize(QtCore.QSize(20, 15))
		self.to_button.setFocusPolicy(QtCore.Qt.NoFocus)
		self.to_button.setText(_fromUtf8(""))
		icon9 = QtGui.QIcon()
		icon9.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/qshot/step/shading2.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.to_button.setIcon(icon9)
		self.to_button.setFlat(True)
		self.to_button.setObjectName(_fromUtf8("to_button"))

		self.horizontalLayout_6.addWidget(self.to_button)
		self.button_reply_cancel = _NoteButton(self.replySaveButtonsWidget)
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
		self.button_reply_save = _NoteButton(self.replySaveButtonsWidget)
		self.button_reply_save.setMinimumSize(QtCore.QSize(82, 25))
		self.button_reply_save.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_reply_save.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
"     min-width: 80px;\n"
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
		self.verticalLayout_6.addWidget(self.replySaveButtonsWidget)
		self.verticalLayout_7.addWidget(self.frame_replies)
		spacerItem9 = QtGui.QSpacerItem(20, 60, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_7.addItem(spacerItem9)
		self.scrollArea.setWidget(self.scrollAreaWidgetContents)
		self.verticalLayout_8.addWidget(self.scrollArea)
		self.verticalLayout_9.addWidget(self._widget2_middle)
		self._widget3_bottom = _NoteWidget(Form)
		self._widget3_bottom.setObjectName(_fromUtf8("_widget3_bottom"))

		self.verticalLayout_2 = QtGui.QVBoxLayout(self._widget3_bottom)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.line = QtGui.QFrame(self._widget3_bottom)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))

		self.verticalLayout_2.addWidget(self.line)
		self.label_3 = _NoteLabel(self._widget3_bottom)
		self.label_3.setObjectName(_fromUtf8("label_3"))

		self.verticalLayout_2.addWidget(self.label_3)
		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		spacerItem10 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem10)
		self.label = _NoteLabel(self._widget3_bottom)
		self.label.setObjectName(_fromUtf8("label"))

		self.horizontalLayout.addWidget(self.label)
		self.f_task_id = _NoteLabel(self._widget3_bottom)
		self.f_task_id.setObjectName(_fromUtf8("f_task_id"))

		self.horizontalLayout.addWidget(self.f_task_id)
		self.label_2 = _NoteLabel(self._widget3_bottom)
		self.label_2.setObjectName(_fromUtf8("label_2"))

		self.horizontalLayout.addWidget(self.label_2)
		self.f_note_id = _NoteLabel(self._widget3_bottom)
		self.f_note_id.setObjectName(_fromUtf8("f_note_id"))

		self.horizontalLayout.addWidget(self.f_note_id)
		self.verticalLayout_2.addLayout(self.horizontalLayout)
		self.verticalLayout_9.addWidget(self._widget3_bottom)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.f_author.setText(_translate("Form", "{author}", None))
		self.f_created_at.setText(_translate("Form", "{created_at}", None))
		self.type_todo.setText(_translate("Form", "To Do", None))
		self.type_sticky.setText(_translate("Form", "Sticky", None))
		self.type_info.setText(_translate("Form", "Comment", None))
		self.step_label.setText(_translate("Form", " Step:  ", None))
		self.f_subject.setPlainText(_translate("Form", "{f_subject}", None))
		self.f_content.setPlainText(_translate("Form", "{f_content}", None))
		self.button_add_note.setText(_translate("Form", "Add Note", None))
		self.button_cancel.setText(_translate("Form", "Cancel", None))
		self.button_revert.setText(_translate("Form", "Revert", None))
		self.button_save.setText(_translate("Form", "Save", None))
		self.button_reopen_note.setText(_translate("Form", "Open Note", None))
		self.button_close_note.setText(_translate("Form", "Close Note", None))
		self.button_reply_add.setText(_translate("Form", "Add Reply", None))
		self.reply_label.setText(_translate("Form", "Reply:", None))
		self.to_label.setText(_translate("Form", "To :", None))
		self.button_reply_cancel.setText(_translate("Form", "Cancel", None))
		self.button_reply_save.setText(_translate("Form", "Save", None))
		self.label_3.setText(_translate("Form", "CockSucker", None))
		self.label.setText(_translate("Form", "id:", None))
		self.f_task_id.setText(_translate("Form", "f_task_id", None))
		self.label_2.setText(_translate("Form", "note_id:", None))
		self.f_note_id.setText(_translate("Form", "f_note_id", None))

from qshot.gui.widgets import EntityCombo
from qshot.entities.note.note_widgets import _NoteRadioButton, _NoteButton, DroppableFrame, _NoteWidget, _NoteScrollArea, _NoteLabel, ThumbnailButton, PlainTextEdit

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

