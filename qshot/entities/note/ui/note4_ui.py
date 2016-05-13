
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

		Form.resize(438, 927)
		self._verticalLayout_9 = QtGui.QVBoxLayout(Form)
		self._verticalLayout_9.setMargin(0)
		self._verticalLayout_9.setObjectName(_fromUtf8("_verticalLayout_9"))

		self._widget2_middle = _NoteWidget(Form)
		self._widget2_middle.setObjectName(_fromUtf8("_widget2_middle"))

		self._verticalLayout_8 = QtGui.QVBoxLayout(self._widget2_middle)
		self._verticalLayout_8.setSpacing(6)
		self._verticalLayout_8.setContentsMargins(-1, 0, -1, -1)
		self._verticalLayout_8.setObjectName(_fromUtf8("_verticalLayout_8"))

		self._scrollArea = _NoteScrollArea(self._widget2_middle)
		self._scrollArea.setFocusPolicy(QtCore.Qt.NoFocus)
		self._scrollArea.setFrameShape(QtGui.QFrame.NoFrame)
		self._scrollArea.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOn)
		self._scrollArea.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self._scrollArea.setWidgetResizable(True)
		self._scrollArea.setObjectName(_fromUtf8("_scrollArea"))

		self._scrollAreaWidgetContents = QtGui.QWidget()
		self._scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 403, 846))
		self._scrollAreaWidgetContents.setObjectName(_fromUtf8("_scrollAreaWidgetContents"))

		self._verticalLayout_7 = QtGui.QVBoxLayout(self._scrollAreaWidgetContents)
		self._verticalLayout_7.setContentsMargins(0, 0, 9, 0)
		self._verticalLayout_7.setObjectName(_fromUtf8("_verticalLayout_7"))

		self._row2_typeRadioButtonRow = QtGui.QScrollArea(self._scrollAreaWidgetContents)
		self._row2_typeRadioButtonRow.setMaximumSize(QtCore.QSize(16777215, 18))
		self._row2_typeRadioButtonRow.setFocusPolicy(QtCore.Qt.NoFocus)
		self._row2_typeRadioButtonRow.setFrameShape(QtGui.QFrame.NoFrame)
		self._row2_typeRadioButtonRow.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self._row2_typeRadioButtonRow.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self._row2_typeRadioButtonRow.setWidgetResizable(True)
		self._row2_typeRadioButtonRow.setObjectName(_fromUtf8("_row2_typeRadioButtonRow"))

		self._scrollAreaWidgetContents_3 = QtGui.QWidget()
		self._scrollAreaWidgetContents_3.setGeometry(QtCore.QRect(0, 0, 394, 20))
		self._scrollAreaWidgetContents_3.setObjectName(_fromUtf8("_scrollAreaWidgetContents_3"))

		self._horizontalLayout_13 = QtGui.QHBoxLayout(self._scrollAreaWidgetContents_3)
		self._horizontalLayout_13.setMargin(0)
		self._horizontalLayout_13.setObjectName(_fromUtf8("_horizontalLayout_13"))

		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self._horizontalLayout_13.addItem(spacerItem)
		self.xx_lineEdit_3 = QtGui.QLineEdit(self._scrollAreaWidgetContents_3)
		self.xx_lineEdit_3.setFocusPolicy(QtCore.Qt.NoFocus)
		self.xx_lineEdit_3.setObjectName(_fromUtf8("xx_lineEdit_3"))

		self._horizontalLayout_13.addWidget(self.xx_lineEdit_3)
		self.type_todo = _NoteRadioButton(self._scrollAreaWidgetContents_3)
		self.type_todo.setMinimumSize(QtCore.QSize(0, 0))
		self.type_todo.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.type_todo.setFocusPolicy(QtCore.Qt.NoFocus)
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../Users/joju/.designer/backup/todo.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.type_todo.setIcon(icon)
		self.type_todo.setChecked(True)
		self.type_todo.setObjectName(_fromUtf8("type_todo"))

		self._horizontalLayout_13.addWidget(self.type_todo)
		self.type_sticky = _NoteRadioButton(self._scrollAreaWidgetContents_3)
		self.type_sticky.setMinimumSize(QtCore.QSize(0, 0))
		self.type_sticky.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.type_sticky.setFocusPolicy(QtCore.Qt.NoFocus)
		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../Users/joju/.designer/backup/sticky.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.type_sticky.setIcon(icon1)
		self.type_sticky.setObjectName(_fromUtf8("type_sticky"))

		self._horizontalLayout_13.addWidget(self.type_sticky)
		self.type_info = _NoteRadioButton(self._scrollAreaWidgetContents_3)
		self.type_info.setMinimumSize(QtCore.QSize(0, 0))
		self.type_info.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.type_info.setFocusPolicy(QtCore.Qt.NoFocus)
		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../Users/joju/.designer/backup/info.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.type_info.setIcon(icon2)
		self.type_info.setObjectName(_fromUtf8("type_info"))

		self._horizontalLayout_13.addWidget(self.type_info)
		self._row2_typeRadioButtonRow.setWidget(self._scrollAreaWidgetContents_3)
		self._verticalLayout_7.addWidget(self._row2_typeRadioButtonRow)
		self._row1b_saveCancel_createNote = QtGui.QWidget(self._scrollAreaWidgetContents)
		self._row1b_saveCancel_createNote.setObjectName(_fromUtf8("_row1b_saveCancel_createNote"))

		self.horizontalLayout = QtGui.QHBoxLayout(self._row1b_saveCancel_createNote)
		self.horizontalLayout.setContentsMargins(0, 9, 0, 0)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.xx_lineEdit_2 = QtGui.QLineEdit(self._row1b_saveCancel_createNote)
		self.xx_lineEdit_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.xx_lineEdit_2.setObjectName(_fromUtf8("xx_lineEdit_2"))

		self.horizontalLayout.addWidget(self.xx_lineEdit_2)
		spacerItem1 = QtGui.QSpacerItem(273, 22, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem1)
		self.step_label = QtGui.QLabel(self._row1b_saveCancel_createNote)
		self.step_label.setObjectName(_fromUtf8("step_label"))

		self.horizontalLayout.addWidget(self.step_label)
		self.step_combo = EntityCombo(self._row1b_saveCancel_createNote)
		self.step_combo.setFocusPolicy(QtCore.Qt.NoFocus)
		self.step_combo.setObjectName(_fromUtf8("step_combo"))

		self.horizontalLayout.addWidget(self.step_combo)
		spacerItem2 = QtGui.QSpacerItem(33, 20, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem2)
		self.button_save = _NoteButton(self._row1b_saveCancel_createNote)
		self.button_save.setMinimumSize(QtCore.QSize(50, 25))
		self.button_save.setMaximumSize(QtCore.QSize(51, 16777215))
		self.button_save.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_save.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(88,88,88), stop: 1 rgb(77,77,77));\n"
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
		self.button_cancel = _NoteButton(self._row1b_saveCancel_createNote)
		self.button_cancel.setMinimumSize(QtCore.QSize(50, 25))
		self.button_cancel.setMaximumSize(QtCore.QSize(51, 16777215))
		self.button_cancel.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_cancel.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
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
		self._verticalLayout_7.addWidget(self._row1b_saveCancel_createNote)
		self._row1_authorDateStatus = QtGui.QWidget(self._scrollAreaWidgetContents)
		self._row1_authorDateStatus.setMinimumSize(QtCore.QSize(0, 20))
		self._row1_authorDateStatus.setObjectName(_fromUtf8("_row1_authorDateStatus"))

		self._horizontalLayout_2 = QtGui.QHBoxLayout(self._row1_authorDateStatus)
		self._horizontalLayout_2.setSpacing(0)
		self._horizontalLayout_2.setMargin(0)
		self._horizontalLayout_2.setObjectName(_fromUtf8("_horizontalLayout_2"))

		self.xx_lineEdit_1 = QtGui.QLineEdit(self._row1_authorDateStatus)
		self.xx_lineEdit_1.setFocusPolicy(QtCore.Qt.NoFocus)
		self.xx_lineEdit_1.setObjectName(_fromUtf8("xx_lineEdit_1"))

		self._horizontalLayout_2.addWidget(self.xx_lineEdit_1)
		self.f_author = _NoteLabel(self._row1_authorDateStatus)
		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Segoe UI"))
		font.setPointSize(11)
		font.setBold(True)
		font.setWeight(75)
		self.f_author.setFont(font)
		self.f_author.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft)
		self.f_author.setObjectName(_fromUtf8("f_author"))

		self._horizontalLayout_2.addWidget(self.f_author)
		spacerItem3 = QtGui.QSpacerItem(72, 17, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self._horizontalLayout_2.addItem(spacerItem3)
		self.f_created_at = _NoteLabel(self._row1_authorDateStatus)
		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Segoe UI"))
		self.f_created_at.setFont(font)
		self.f_created_at.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_created_at.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.f_created_at.setObjectName(_fromUtf8("f_created_at"))

		self._horizontalLayout_2.addWidget(self.f_created_at)
		spacerItem4 = QtGui.QSpacerItem(13, 13, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Minimum)
		self._horizontalLayout_2.addItem(spacerItem4)
		self.button_status = _NoteButton(self._row1_authorDateStatus)
		self.button_status.setMinimumSize(QtCore.QSize(20, 0))
		self.button_status.setMaximumSize(QtCore.QSize(20, 15))
		self.button_status.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_status.setText(_fromUtf8(""))
		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/shotgun/status/icon_apr.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_status.setIcon(icon3)
		self.button_status.setFlat(True)
		self.button_status.setObjectName(_fromUtf8("button_status"))

		self._horizontalLayout_2.addWidget(self.button_status)
		self.button_type = _NoteButton(self._row1_authorDateStatus)
		self.button_type.setMinimumSize(QtCore.QSize(20, 0))
		self.button_type.setMaximumSize(QtCore.QSize(20, 15))
		self.button_type.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_type.setText(_fromUtf8(""))
		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/qshot/status/info.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_type.setIcon(icon4)
		self.button_type.setFlat(True)
		self.button_type.setObjectName(_fromUtf8("button_type"))

		self._horizontalLayout_2.addWidget(self.button_type)
		self.step_button = _NoteButton(self._row1_authorDateStatus)
		self.step_button.setMinimumSize(QtCore.QSize(20, 0))
		self.step_button.setMaximumSize(QtCore.QSize(20, 15))
		self.step_button.setFocusPolicy(QtCore.Qt.NoFocus)
		self.step_button.setText(_fromUtf8(""))
		icon5 = QtGui.QIcon()
		icon5.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/qshot/step/model.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.step_button.setIcon(icon5)
		self.step_button.setFlat(True)
		self.step_button.setObjectName(_fromUtf8("step_button"))

		self._horizontalLayout_2.addWidget(self.step_button)
		self._verticalLayout_7.addWidget(self._row1_authorDateStatus)
		self._row3_saveCancel_newNote = _NoteWidget(self._scrollAreaWidgetContents)
		self._row3_saveCancel_newNote.setMinimumSize(QtCore.QSize(0, 0))
		self._row3_saveCancel_newNote.setMaximumSize(QtCore.QSize(16777215, 49))
		self._row3_saveCancel_newNote.setObjectName(_fromUtf8("_row3_saveCancel_newNote"))

		self._verticalLayout_4 = QtGui.QVBoxLayout(self._row3_saveCancel_newNote)
		self._verticalLayout_4.setSpacing(0)
		self._verticalLayout_4.setMargin(0)
		self._verticalLayout_4.setObjectName(_fromUtf8("_verticalLayout_4"))

		self._verticalLayout_7.addWidget(self._row3_saveCancel_newNote)
		self._row4_noteTextWidgets = DroppableFrame(self._scrollAreaWidgetContents)
		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self._row4_noteTextWidgets.sizePolicy().hasHeightForWidth())
		self._row4_noteTextWidgets.setSizePolicy(sizePolicy)
		self._row4_noteTextWidgets.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self._row4_noteTextWidgets.setAcceptDrops(True)
		self._row4_noteTextWidgets.setStyleSheet(_fromUtf8("background-color: rgb(60, 60, 60);\n"
"border: 1px solid rgb(50,50,50);"))
		self._row4_noteTextWidgets.setFrameShape(QtGui.QFrame.NoFrame)
		self._row4_noteTextWidgets.setFrameShadow(QtGui.QFrame.Plain)
		self._row4_noteTextWidgets.setObjectName(_fromUtf8("_row4_noteTextWidgets"))

		self._horizontalLayout_7 = QtGui.QHBoxLayout(self._row4_noteTextWidgets)
		self._horizontalLayout_7.setSpacing(3)
		self._horizontalLayout_7.setMargin(5)
		self._horizontalLayout_7.setObjectName(_fromUtf8("_horizontalLayout_7"))

		self._verticalLayout_10 = QtGui.QVBoxLayout()
		self._verticalLayout_10.setContentsMargins(-1, -1, -1, 0)
		self._verticalLayout_10.setObjectName(_fromUtf8("_verticalLayout_10"))

		self.f_subject_edit = NoteSubjectLineEdit(self._row4_noteTextWidgets)
		font = QtGui.QFont()
		font.setBold(True)
		font.setWeight(75)
		self.f_subject_edit.setFont(font)
		self.f_subject_edit.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_subject_edit.setStyleSheet(_fromUtf8("border: 1px solid transparent"))
		self.f_subject_edit.setFrame(False)
		self.f_subject_edit.setObjectName(_fromUtf8("f_subject_edit"))

		self._verticalLayout_10.addWidget(self.f_subject_edit)
		self.f_content_edit = AutoSizeTextEdit(self._row4_noteTextWidgets)
		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Fixed)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.f_content_edit.sizePolicy().hasHeightForWidth())
		self.f_content_edit.setSizePolicy(sizePolicy)
		self.f_content_edit.setMinimumSize(QtCore.QSize(0, 0))
		self.f_content_edit.setMaximumSize(QtCore.QSize(16777215, 200))
		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Segoe UI"))
		font.setPointSize(9)
		self.f_content_edit.setFont(font)
		self.f_content_edit.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_content_edit.setStyleSheet(_fromUtf8("border: 1px solid transparent"))
		self.f_content_edit.setFrameShape(QtGui.QFrame.NoFrame)
		self.f_content_edit.setFrameShadow(QtGui.QFrame.Plain)
		self.f_content_edit.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.f_content_edit.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.f_content_edit.setTabChangesFocus(True)
		self.f_content_edit.setObjectName(_fromUtf8("f_content_edit"))

		self._verticalLayout_10.addWidget(self.f_content_edit)
		self.noteAttachmentsWidget = QtGui.QWidget(self._row4_noteTextWidgets)
		self.noteAttachmentsWidget.setMinimumSize(QtCore.QSize(0, 0))
		self.noteAttachmentsWidget.setStyleSheet(_fromUtf8("border: solid 1px red"))
		self.noteAttachmentsWidget.setObjectName(_fromUtf8("noteAttachmentsWidget"))

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.noteAttachmentsWidget)
		self.verticalLayout_2.setMargin(0)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.noteAttachmentsWidget_placeholder = QtGui.QLabel(self.noteAttachmentsWidget)
		self.noteAttachmentsWidget_placeholder.setStyleSheet(_fromUtf8("border: 1px solid transparent;background-color:yellow"))
		self.noteAttachmentsWidget_placeholder.setObjectName(_fromUtf8("noteAttachmentsWidget_placeholder"))

		self.verticalLayout_2.addWidget(self.noteAttachmentsWidget_placeholder)
		self._verticalLayout_10.addWidget(self.noteAttachmentsWidget)
		self._horizontalLayout_7.addLayout(self._verticalLayout_10)
		self._verticalLayout_7.addWidget(self._row4_noteTextWidgets)
		self._row4b_saveCancel_editNote = _NoteWidget(self._scrollAreaWidgetContents)
		self._row4b_saveCancel_editNote.setMinimumSize(QtCore.QSize(0, 0))
		self._row4b_saveCancel_editNote.setMaximumSize(QtCore.QSize(16777215, 49))
		self._row4b_saveCancel_editNote.setObjectName(_fromUtf8("_row4b_saveCancel_editNote"))

		self._verticalLayout_11 = QtGui.QVBoxLayout(self._row4b_saveCancel_editNote)
		self._verticalLayout_11.setSpacing(0)
		self._verticalLayout_11.setMargin(0)
		self._verticalLayout_11.setObjectName(_fromUtf8("_verticalLayout_11"))

		self._horizontalLayout_11 = QtGui.QHBoxLayout()
		self._horizontalLayout_11.setSpacing(6)
		self._horizontalLayout_11.setContentsMargins(-1, 0, -1, -1)
		self._horizontalLayout_11.setObjectName(_fromUtf8("_horizontalLayout_11"))

		self.xx_lineEdit_4 = QtGui.QLineEdit(self._row4b_saveCancel_editNote)
		self.xx_lineEdit_4.setFocusPolicy(QtCore.Qt.NoFocus)
		self.xx_lineEdit_4.setObjectName(_fromUtf8("xx_lineEdit_4"))

		self._horizontalLayout_11.addWidget(self.xx_lineEdit_4)
		spacerItem5 = QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self._horizontalLayout_11.addItem(spacerItem5)
		self.button_screenGrab_2 = _NoteButton(self._row4b_saveCancel_editNote)
		self.button_screenGrab_2.setMinimumSize(QtCore.QSize(35, 25))
		self.button_screenGrab_2.setMaximumSize(QtCore.QSize(35, 16777215))
		self.button_screenGrab_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_screenGrab_2.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.button_screenGrab_2.setText(_fromUtf8(""))
		icon6 = QtGui.QIcon()
		icon6.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/film/camera_negative.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_screenGrab_2.setIcon(icon6)
		self.button_screenGrab_2.setFlat(True)
		self.button_screenGrab_2.setObjectName(_fromUtf8("button_screenGrab_2"))

		self._horizontalLayout_11.addWidget(self.button_screenGrab_2)
		self.button_saveEditedNote = _NoteButton(self._row4b_saveCancel_editNote)
		self.button_saveEditedNote.setMinimumSize(QtCore.QSize(50, 25))
		self.button_saveEditedNote.setMaximumSize(QtCore.QSize(51, 16777215))
		self.button_saveEditedNote.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_saveEditedNote.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(88,88,88), stop: 1 rgb(77,77,77));\n"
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
		self.button_saveEditedNote.setFlat(True)
		self.button_saveEditedNote.setObjectName(_fromUtf8("button_saveEditedNote"))

		self._horizontalLayout_11.addWidget(self.button_saveEditedNote)
		self.button_cancelEditNote = _NoteButton(self._row4b_saveCancel_editNote)
		self.button_cancelEditNote.setMinimumSize(QtCore.QSize(50, 25))
		self.button_cancelEditNote.setMaximumSize(QtCore.QSize(51, 16777215))
		self.button_cancelEditNote.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_cancelEditNote.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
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
		self.button_cancelEditNote.setFlat(True)
		self.button_cancelEditNote.setObjectName(_fromUtf8("button_cancelEditNote"))

		self._horizontalLayout_11.addWidget(self.button_cancelEditNote)
		self._verticalLayout_11.addLayout(self._horizontalLayout_11)
		self._verticalLayout_7.addWidget(self._row4b_saveCancel_editNote)
		self._row5_toolsEditClose = QtGui.QWidget(self._scrollAreaWidgetContents)
		self._row5_toolsEditClose.setObjectName(_fromUtf8("_row5_toolsEditClose"))

		self._horizontalLayout_5 = QtGui.QHBoxLayout(self._row5_toolsEditClose)
		self._horizontalLayout_5.setMargin(0)
		self._horizontalLayout_5.setObjectName(_fromUtf8("_horizontalLayout_5"))

		self.xx_lineEdit_5 = QtGui.QLineEdit(self._row5_toolsEditClose)
		self.xx_lineEdit_5.setFocusPolicy(QtCore.Qt.NoFocus)
		self.xx_lineEdit_5.setObjectName(_fromUtf8("xx_lineEdit_5"))

		self._horizontalLayout_5.addWidget(self.xx_lineEdit_5)
		spacerItem6 = QtGui.QSpacerItem(40, 13, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self._horizontalLayout_5.addItem(spacerItem6)
		self.button_tools = _NoteButton(self._row5_toolsEditClose)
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

		self._horizontalLayout_5.addWidget(self.button_tools)
		self.button_screenGrab = _NoteButton(self._row5_toolsEditClose)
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
		self.button_screenGrab.setIcon(icon6)
		self.button_screenGrab.setFlat(True)
		self.button_screenGrab.setObjectName(_fromUtf8("button_screenGrab"))

		self._horizontalLayout_5.addWidget(self.button_screenGrab)
		self.button_close_note = _NoteButton(self._row5_toolsEditClose)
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

		self._horizontalLayout_5.addWidget(self.button_close_note)
		self._verticalLayout_7.addWidget(self._row5_toolsEditClose)
		self._row6_replyBoxes = QtGui.QWidget(self._scrollAreaWidgetContents)
		self._row6_replyBoxes.setObjectName(_fromUtf8("_row6_replyBoxes"))

		self.verticalLayout = QtGui.QVBoxLayout(self._row6_replyBoxes)
		self.verticalLayout.setMargin(0)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.replyBoxes_placeholder = QtGui.QLabel(self._row6_replyBoxes)
		self.replyBoxes_placeholder.setStyleSheet(_fromUtf8("border: 1px solid transparent;background-color:yellow"))
		self.replyBoxes_placeholder.setObjectName(_fromUtf8("replyBoxes_placeholder"))

		self.verticalLayout.addWidget(self.replyBoxes_placeholder)
		self._verticalLayout_7.addWidget(self._row6_replyBoxes)
		self._row7_writeReply = _NoteWidget(self._scrollAreaWidgetContents)
		self._row7_writeReply.setObjectName(_fromUtf8("_row7_writeReply"))

		self._verticalLayout_6 = QtGui.QVBoxLayout(self._row7_writeReply)
		self._verticalLayout_6.setContentsMargins(0, -1, 0, -1)
		self._verticalLayout_6.setObjectName(_fromUtf8("_verticalLayout_6"))

		self.reply_label = _NoteLabel(self._row7_writeReply)
		self.reply_label.setObjectName(_fromUtf8("reply_label"))

		self._verticalLayout_6.addWidget(self.reply_label)
		self.frame_add_reply = _NoteWidget(self._row7_writeReply)
		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.frame_add_reply.sizePolicy().hasHeightForWidth())
		self.frame_add_reply.setSizePolicy(sizePolicy)
		self.frame_add_reply.setStyleSheet(_fromUtf8("background-color: rgb(60, 60, 60);\n"
"border: 1px solid rgb(50,50,50);"))
		self.frame_add_reply.setObjectName(_fromUtf8("frame_add_reply"))

		self._verticalLayout_5 = QtGui.QVBoxLayout(self.frame_add_reply)
		self._verticalLayout_5.setSpacing(5)
		self._verticalLayout_5.setMargin(5)
		self._verticalLayout_5.setObjectName(_fromUtf8("_verticalLayout_5"))

		self.add_reply_textedit = AutoSizeTextEdit(self.frame_add_reply)
		self.add_reply_textedit.setMinimumSize(QtCore.QSize(0, 0))
		self.add_reply_textedit.setMaximumSize(QtCore.QSize(16777215, 70))
		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Segoe UI"))
		font.setPointSize(9)
		self.add_reply_textedit.setFont(font)
		self.add_reply_textedit.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.add_reply_textedit.setStyleSheet(_fromUtf8("border: 1px solid transparent"))
		self.add_reply_textedit.setFrameShape(QtGui.QFrame.NoFrame)
		self.add_reply_textedit.setFrameShadow(QtGui.QFrame.Plain)
		self.add_reply_textedit.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.add_reply_textedit.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.add_reply_textedit.setTabChangesFocus(True)
		self.add_reply_textedit.setObjectName(_fromUtf8("add_reply_textedit"))

		self._verticalLayout_5.addWidget(self.add_reply_textedit)
		self._verticalLayout_6.addWidget(self.frame_add_reply)
		self._replySaveCancel_buttonRow = QtGui.QWidget(self._row7_writeReply)
		self._replySaveCancel_buttonRow.setObjectName(_fromUtf8("_replySaveCancel_buttonRow"))

		self._horizontalLayout_6 = QtGui.QHBoxLayout(self._replySaveCancel_buttonRow)
		self._horizontalLayout_6.setMargin(0)
		self._horizontalLayout_6.setObjectName(_fromUtf8("_horizontalLayout_6"))

		self.xx_lineEdit_6 = QtGui.QLineEdit(self._replySaveCancel_buttonRow)
		self.xx_lineEdit_6.setFocusPolicy(QtCore.Qt.NoFocus)
		self.xx_lineEdit_6.setObjectName(_fromUtf8("xx_lineEdit_6"))

		self._horizontalLayout_6.addWidget(self.xx_lineEdit_6)
		spacerItem7 = QtGui.QSpacerItem(40, 13, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self._horizontalLayout_6.addItem(spacerItem7)
		self.button_reply_cancel = _NoteButton(self._replySaveCancel_buttonRow)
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

		self._horizontalLayout_6.addWidget(self.button_reply_cancel)
		self.button_reply_save = _NoteButton(self._replySaveCancel_buttonRow)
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

		self._horizontalLayout_6.addWidget(self.button_reply_save)
		self._verticalLayout_6.addWidget(self._replySaveCancel_buttonRow)
		self._verticalLayout_7.addWidget(self._row7_writeReply)
		spacerItem8 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self._verticalLayout_7.addItem(spacerItem8)
		spacerItem9 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self._verticalLayout_7.addItem(spacerItem9)
		spacerItem10 = QtGui.QSpacerItem(20, 60, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self._verticalLayout_7.addItem(spacerItem10)
		self._scrollArea.setWidget(self._scrollAreaWidgetContents)
		self._verticalLayout_8.addWidget(self._scrollArea)
		self._verticalLayout_9.addWidget(self._widget2_middle)
		self.line = QtGui.QFrame(Form)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))

		self._verticalLayout_9.addWidget(self.line)
		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self._horizontalLayout_9 = QtGui.QHBoxLayout()
		self._horizontalLayout_9.setObjectName(_fromUtf8("_horizontalLayout_9"))

		self.button_reopen_note = _NoteButton(Form)
		self.button_reopen_note.setMinimumSize(QtCore.QSize(0, 25))
		self.button_reopen_note.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_reopen_note.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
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

		self._horizontalLayout_9.addWidget(self.button_reopen_note)
		self.button_reply_add = _NoteButton(Form)
		self.button_reply_add.setMinimumSize(QtCore.QSize(0, 25))
		self.button_reply_add.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_reply_add.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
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

		self._horizontalLayout_9.addWidget(self.button_reply_add)
		self.button_revert = _NoteButton(Form)
		self.button_revert.setMinimumSize(QtCore.QSize(50, 25))
		self.button_revert.setMaximumSize(QtCore.QSize(51, 16777215))
		self.button_revert.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_revert.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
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

		self._horizontalLayout_9.addWidget(self.button_revert)
		self.button_add_note = _NoteButton(Form)
		self.button_add_note.setMinimumSize(QtCore.QSize(0, 25))
		self.button_add_note.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_add_note.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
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

		self._horizontalLayout_9.addWidget(self.button_add_note)
		self.horizontalLayout_2.addLayout(self._horizontalLayout_9)
		self._horizontalLayout_10 = QtGui.QHBoxLayout()
		self._horizontalLayout_10.setObjectName(_fromUtf8("_horizontalLayout_10"))

		self.to_label = _NoteLabel(Form)
		self.to_label.setObjectName(_fromUtf8("to_label"))

		self._horizontalLayout_10.addWidget(self.to_label)
		self.to_combo = EntityCombo(Form)
		self.to_combo.setFocusPolicy(QtCore.Qt.NoFocus)
		self.to_combo.setObjectName(_fromUtf8("to_combo"))

		self._horizontalLayout_10.addWidget(self.to_combo)
		self.horizontalLayout_2.addLayout(self._horizontalLayout_10)
		spacerItem11 = QtGui.QSpacerItem(40, 13, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem11)
		self._verticalLayout_9.addLayout(self.horizontalLayout_2)
		self._widget3_bottom = QtGui.QScrollArea(Form)
		self._widget3_bottom.setMaximumSize(QtCore.QSize(16777215, 22))
		self._widget3_bottom.setFocusPolicy(QtCore.Qt.NoFocus)
		self._widget3_bottom.setFrameShape(QtGui.QFrame.NoFrame)
		self._widget3_bottom.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self._widget3_bottom.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self._widget3_bottom.setWidgetResizable(True)
		self._widget3_bottom.setObjectName(_fromUtf8("_widget3_bottom"))

		self.scrollAreaWidgetContents3 = QtGui.QWidget()
		self.scrollAreaWidgetContents3.setGeometry(QtCore.QRect(0, 0, 438, 22))
		self.scrollAreaWidgetContents3.setObjectName(_fromUtf8("scrollAreaWidgetContents3"))

		self.horizontalLayout_4 = QtGui.QHBoxLayout(self.scrollAreaWidgetContents3)
		self.horizontalLayout_4.setMargin(0)
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.state_combo = QtGui.QComboBox(self.scrollAreaWidgetContents3)
		self.state_combo.setMaximumSize(QtCore.QSize(84, 16777215))
		self.state_combo.setFocusPolicy(QtCore.Qt.NoFocus)
		self.state_combo.setObjectName(_fromUtf8("state_combo"))

		self.state_combo.addItem(_fromUtf8(""))
		self.state_combo.addItem(_fromUtf8(""))
		self.state_combo.addItem(_fromUtf8(""))
		self.state_combo.addItem(_fromUtf8(""))
		self.state_combo.addItem(_fromUtf8(""))
		self.state_combo.addItem(_fromUtf8(""))
		self.horizontalLayout_4.addWidget(self.state_combo)
		self.label_dirty = QtGui.QLabel(self.scrollAreaWidgetContents3)
		self.label_dirty.setStyleSheet(_fromUtf8("color: rgb(173, 173, 173);"))
		self.label_dirty.setObjectName(_fromUtf8("label_dirty"))

		self.horizontalLayout_4.addWidget(self.label_dirty)
		spacerItem12 = QtGui.QSpacerItem(60, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_4.addItem(spacerItem12)
		self.to_button = QtGui.QPushButton(self.scrollAreaWidgetContents3)
		self.to_button.setMinimumSize(QtCore.QSize(20, 0))
		self.to_button.setMaximumSize(QtCore.QSize(20, 15))
		self.to_button.setFocusPolicy(QtCore.Qt.NoFocus)
		self.to_button.setText(_fromUtf8(""))
		icon8 = QtGui.QIcon()
		icon8.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/qshot/step/shading2.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.to_button.setIcon(icon8)
		self.to_button.setFlat(True)
		self.to_button.setObjectName(_fromUtf8("to_button"))

		self.horizontalLayout_4.addWidget(self.to_button)
		self.label_5 = _NoteLabel(self.scrollAreaWidgetContents3)
		self.label_5.setStyleSheet(_fromUtf8("color:lightgrey"))
		self.label_5.setObjectName(_fromUtf8("label_5"))

		self.horizontalLayout_4.addWidget(self.label_5)
		self.f_entity_id = _NoteLabel(self.scrollAreaWidgetContents3)
		self.f_entity_id.setObjectName(_fromUtf8("f_entity_id"))

		self.horizontalLayout_4.addWidget(self.f_entity_id)
		self.label_3 = _NoteLabel(self.scrollAreaWidgetContents3)
		self.label_3.setStyleSheet(_fromUtf8("color:lightgrey"))
		self.label_3.setObjectName(_fromUtf8("label_3"))

		self.horizontalLayout_4.addWidget(self.label_3)
		self.f_task_id = _NoteLabel(self.scrollAreaWidgetContents3)
		self.f_task_id.setObjectName(_fromUtf8("f_task_id"))

		self.horizontalLayout_4.addWidget(self.f_task_id)
		self.label_4 = _NoteLabel(self.scrollAreaWidgetContents3)
		self.label_4.setStyleSheet(_fromUtf8("color:lightgrey"))
		self.label_4.setObjectName(_fromUtf8("label_4"))

		self.horizontalLayout_4.addWidget(self.label_4)
		self.f_note_id = _NoteLabel(self.scrollAreaWidgetContents3)
		self.f_note_id.setObjectName(_fromUtf8("f_note_id"))

		self.horizontalLayout_4.addWidget(self.f_note_id)
		self._widget3_bottom.setWidget(self.scrollAreaWidgetContents3)
		self._verticalLayout_9.addWidget(self._widget3_bottom)

		self.retranslateUi(Form)
		self.state_combo.setCurrentIndex(2)
		QtCore.QMetaObject.connectSlotsByName(Form)
		Form.setTabOrder(self._scrollArea, self._widget3_bottom)
		Form.setTabOrder(self._widget3_bottom, self.f_subject_edit)
		Form.setTabOrder(self.f_subject_edit, self.f_content_edit)
		Form.setTabOrder(self.f_content_edit, self.add_reply_textedit)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.xx_lineEdit_3.setText(_translate("Form", "_row2_typeRadioButtonRow", None))
		self.type_todo.setText(_translate("Form", "To Do  ", None))
		self.type_sticky.setText(_translate("Form", "Sticky  ", None))
		self.type_info.setText(_translate("Form", "Comment", None))
		self.xx_lineEdit_2.setText(_translate("Form", "_row1b_saveCancel_createNote", None))
		self.step_label.setText(_translate("Form", " Step:  ", None))
		self.button_save.setText(_translate("Form", "Save", None))
		self.button_cancel.setText(_translate("Form", "Cancel", None))
		self.xx_lineEdit_1.setText(_translate("Form", "_row1_authorDateStatus", None))
		self.f_author.setText(_translate("Form", "{author}", None))
		self.f_created_at.setText(_translate("Form", "{created_at}", None))
		self.noteAttachmentsWidget_placeholder.setText(_translate("Form", "noteAttachmentsWidget", None))
		self.xx_lineEdit_4.setText(_translate("Form", "_row4b_saveCancel_editNote", None))
		self.button_saveEditedNote.setText(_translate("Form", "Save", None))
		self.button_cancelEditNote.setText(_translate("Form", "Cancel", None))
		self.xx_lineEdit_5.setText(_translate("Form", "_row5_toolsEditClose", None))
		self.button_close_note.setText(_translate("Form", "Close Note", None))
		self.replyBoxes_placeholder.setText(_translate("Form", "replyBoxes", None))
		self.reply_label.setText(_translate("Form", "Reply:", None))
		self.xx_lineEdit_6.setText(_translate("Form", "_row6_replies", None))
		self.button_reply_cancel.setText(_translate("Form", "Cancel", None))
		self.button_reply_save.setText(_translate("Form", "Save", None))
		self.button_reopen_note.setText(_translate("Form", "Open Note", None))
		self.button_reply_add.setText(_translate("Form", "Reply", None))
		self.button_revert.setText(_translate("Form", "Revert", None))
		self.button_add_note.setText(_translate("Form", "Add Note", None))
		self.to_label.setText(_translate("Form", "To :", None))
		self.state_combo.setItemText(0, _translate("Form", "no_entity", None))
		self.state_combo.setItemText(1, _translate("Form", "no_notes", None))
		self.state_combo.setItemText(2, _translate("Form", "create_note", None))
		self.state_combo.setItemText(3, _translate("Form", "read_note", None))
		self.state_combo.setItemText(4, _translate("Form", "edit_note", None))
		self.state_combo.setItemText(5, _translate("Form", "add_reply", None))
		self.label_dirty.setText(_translate("Form", "cunt", None))
		self.label_5.setText(_translate("Form", "entity:", None))
		self.f_entity_id.setText(_translate("Form", "0000", None))
		self.label_3.setText(_translate("Form", "task:", None))
		self.f_task_id.setText(_translate("Form", "0000", None))
		self.label_4.setText(_translate("Form", "note:", None))
		self.f_note_id.setText(_translate("Form", "0000", None))

from qshot.gui.widgets import EntityCombo
from qshot.entities.note.note_widgets import _NoteRadioButton, _NoteButton, DroppableFrame, _NoteWidget, _NoteScrollArea, AutoSizeTextEdit, _NoteLabel, NoteSubjectLineEdit
import qshot.ui.icons.qrc

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

