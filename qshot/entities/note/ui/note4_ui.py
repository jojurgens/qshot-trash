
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
		Form.resize(551, 1010)

		self._verticalLayout_9 = QtGui.QVBoxLayout(Form)
		self._verticalLayout_9.setMargin(0)
		self._verticalLayout_9.setObjectName(_fromUtf8("_verticalLayout_9"))

		self._mainWidget = _NoteWidget(Form)
		self._mainWidget.setObjectName(_fromUtf8("_mainWidget"))

		self._verticalLayout_8 = QtGui.QVBoxLayout(self._mainWidget)
		self._verticalLayout_8.setContentsMargins(-1, 0, -1, -1)
		self._verticalLayout_8.setSpacing(6)
		self._verticalLayout_8.setObjectName(_fromUtf8("_verticalLayout_8"))

		self._scrollArea = _NoteScrollArea(self._mainWidget)
		self._scrollArea.setFocusPolicy(QtCore.Qt.NoFocus)
		self._scrollArea.setFrameShape(QtGui.QFrame.NoFrame)
		self._scrollArea.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOn)
		self._scrollArea.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self._scrollArea.setWidgetResizable(True)
		self._scrollArea.setObjectName(_fromUtf8("_scrollArea"))

		self._scrollAreaWidgetContents = QtGui.QWidget()
		self._scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 516, 903))
		self._scrollAreaWidgetContents.setObjectName(_fromUtf8("_scrollAreaWidgetContents"))

		self._verticalLayout_7 = QtGui.QVBoxLayout(self._scrollAreaWidgetContents)
		self._verticalLayout_7.setContentsMargins(0, 0, 9, 0)
		self._verticalLayout_7.setObjectName(_fromUtf8("_verticalLayout_7"))

		self._row1_typeRadioButtons = QtGui.QScrollArea(self._scrollAreaWidgetContents)
		self._row1_typeRadioButtons.setMaximumSize(QtCore.QSize(16777215, 18))
		self._row1_typeRadioButtons.setFocusPolicy(QtCore.Qt.NoFocus)
		self._row1_typeRadioButtons.setFrameShape(QtGui.QFrame.NoFrame)
		self._row1_typeRadioButtons.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self._row1_typeRadioButtons.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self._row1_typeRadioButtons.setWidgetResizable(True)
		self._row1_typeRadioButtons.setObjectName(_fromUtf8("_row1_typeRadioButtons"))

		self._row1__scrollAreaWidgetContents = QtGui.QWidget()
		self._row1__scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 507, 20))
		self._row1__scrollAreaWidgetContents.setObjectName(_fromUtf8("_row1__scrollAreaWidgetContents"))

		self._horizontalLayout_13 = QtGui.QHBoxLayout(self._row1__scrollAreaWidgetContents)
		self._horizontalLayout_13.setMargin(0)
		self._horizontalLayout_13.setObjectName(_fromUtf8("_horizontalLayout_13"))

		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self._horizontalLayout_13.addItem(spacerItem)

		self.xx_lineEdit_3 = QtGui.QLineEdit(self._row1__scrollAreaWidgetContents)
		self.xx_lineEdit_3.setFocusPolicy(QtCore.Qt.NoFocus)
		self.xx_lineEdit_3.setObjectName(_fromUtf8("xx_lineEdit_3"))
		self._horizontalLayout_13.addWidget(self.xx_lineEdit_3)

		self.button_type_todo = _NoteRadioButton(self._row1__scrollAreaWidgetContents)
		self.button_type_todo.setMinimumSize(QtCore.QSize(0, 0))
		self.button_type_todo.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.button_type_todo.setFocusPolicy(QtCore.Qt.NoFocus)

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../Users/joju/.designer/backup/todo.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_type_todo.setIcon(icon)
		self.button_type_todo.setChecked(True)
		self.button_type_todo.setObjectName(_fromUtf8("button_type_todo"))
		self._horizontalLayout_13.addWidget(self.button_type_todo)

		self.button_type_sticky = _NoteRadioButton(self._row1__scrollAreaWidgetContents)
		self.button_type_sticky.setMinimumSize(QtCore.QSize(0, 0))
		self.button_type_sticky.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.button_type_sticky.setFocusPolicy(QtCore.Qt.NoFocus)

		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../Users/joju/.designer/backup/sticky.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_type_sticky.setIcon(icon1)
		self.button_type_sticky.setObjectName(_fromUtf8("button_type_sticky"))
		self._horizontalLayout_13.addWidget(self.button_type_sticky)

		self.button_type_info = _NoteRadioButton(self._row1__scrollAreaWidgetContents)
		self.button_type_info.setMinimumSize(QtCore.QSize(0, 0))
		self.button_type_info.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.button_type_info.setFocusPolicy(QtCore.Qt.NoFocus)

		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../Users/joju/.designer/backup/info.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_type_info.setIcon(icon2)
		self.button_type_info.setObjectName(_fromUtf8("button_type_info"))
		self._horizontalLayout_13.addWidget(self.button_type_info)
		self._row1_typeRadioButtons.setWidget(self._row1__scrollAreaWidgetContents)
		self._verticalLayout_7.addWidget(self._row1_typeRadioButtons)

		self._row2_saveCancel_createNote = QtGui.QWidget(self._scrollAreaWidgetContents)
		self._row2_saveCancel_createNote.setMinimumSize(QtCore.QSize(0, 0))
		self._row2_saveCancel_createNote.setObjectName(_fromUtf8("_row2_saveCancel_createNote"))

		self.horizontalLayout_4 = QtGui.QHBoxLayout(self._row2_saveCancel_createNote)
		self.horizontalLayout_4.setMargin(0)
		self.horizontalLayout_4.setSpacing(6)
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.verticalLayout_7 = QtGui.QVBoxLayout()
		self.verticalLayout_7.setObjectName(_fromUtf8("verticalLayout_7"))

		spacerItem1 = QtGui.QSpacerItem(22, 22, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Minimum)
		self.verticalLayout_7.addItem(spacerItem1)
		self.horizontalLayout_4.addLayout(self.verticalLayout_7)

		self.verticalLayout_8 = QtGui.QVBoxLayout()
		self.verticalLayout_8.setObjectName(_fromUtf8("verticalLayout_8"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		spacerItem2 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem2)

		self._label_step = QtGui.QLabel(self._row2_saveCancel_createNote)
		self._label_step.setObjectName(_fromUtf8("_label_step"))
		self.horizontalLayout_2.addWidget(self._label_step)

		self.combo_step = EntityCombo(self._row2_saveCancel_createNote)
		self.combo_step.setMinimumSize(QtCore.QSize(69, 0))
		self.combo_step.setMaximumSize(QtCore.QSize(69, 16777215))
		self.combo_step.setFocusPolicy(QtCore.Qt.NoFocus)
		self.combo_step.setObjectName(_fromUtf8("combo_step"))
		self.horizontalLayout_2.addWidget(self.combo_step)
		self.verticalLayout_8.addLayout(self.horizontalLayout_2)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		spacerItem3 = QtGui.QSpacerItem(215, 22, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_3.addItem(spacerItem3)

		self.button_save_new_note = _NoteButton(self._row2_saveCancel_createNote)
		self.button_save_new_note.setMinimumSize(QtCore.QSize(50, 25))
		self.button_save_new_note.setMaximumSize(QtCore.QSize(51, 16777215))
		self.button_save_new_note.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_save_new_note.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: rgb(77,77,77);\n"
" }\n"
" QPushButton:hover{ background-color:  rgb(99,99,99);}\n"
" QPushButton:pressed {background-color: rgb(121,121,121);}"))
		self.button_save_new_note.setFlat(True)
		self.button_save_new_note.setObjectName(_fromUtf8("button_save_new_note"))
		self.horizontalLayout_3.addWidget(self.button_save_new_note)

		self.button_cancel = _NoteButton(self._row2_saveCancel_createNote)
		self.button_cancel.setMinimumSize(QtCore.QSize(50, 25))
		self.button_cancel.setMaximumSize(QtCore.QSize(51, 16777215))
		self.button_cancel.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_cancel.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: rgb(77,77,77);\n"
" }\n"
" QPushButton:hover{ background-color:  rgb(99,99,99);}\n"
" QPushButton:pressed {background-color: rgb(121,121,121);}"))
		self.button_cancel.setFlat(True)
		self.button_cancel.setObjectName(_fromUtf8("button_cancel"))
		self.horizontalLayout_3.addWidget(self.button_cancel)
		self.verticalLayout_8.addLayout(self.horizontalLayout_3)
		self.horizontalLayout_4.addLayout(self.verticalLayout_8)
		self._verticalLayout_7.addWidget(self._row2_saveCancel_createNote)

		self._row3_authorDateStatus = QtGui.QWidget(self._scrollAreaWidgetContents)
		self._row3_authorDateStatus.setMinimumSize(QtCore.QSize(0, 20))
		self._row3_authorDateStatus.setObjectName(_fromUtf8("_row3_authorDateStatus"))

		self._horizontalLayout_2 = QtGui.QHBoxLayout(self._row3_authorDateStatus)
		self._horizontalLayout_2.setMargin(0)
		self._horizontalLayout_2.setSpacing(0)
		self._horizontalLayout_2.setObjectName(_fromUtf8("_horizontalLayout_2"))

		self.xx_lineEdit_1 = QtGui.QLineEdit(self._row3_authorDateStatus)
		self.xx_lineEdit_1.setFocusPolicy(QtCore.Qt.NoFocus)
		self.xx_lineEdit_1.setObjectName(_fromUtf8("xx_lineEdit_1"))
		self._horizontalLayout_2.addWidget(self.xx_lineEdit_1)

		self.f_author = _NoteLabel(self._row3_authorDateStatus)

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Segoe UI"))
		font.setPointSize(11)
		font.setBold(True)
		font.setWeight(75)
		self.f_author.setFont(font)
		self.f_author.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft)
		self.f_author.setObjectName(_fromUtf8("f_author"))
		self._horizontalLayout_2.addWidget(self.f_author)

		spacerItem4 = QtGui.QSpacerItem(72, 17, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self._horizontalLayout_2.addItem(spacerItem4)

		self.f_created_at = _NoteLabel(self._row3_authorDateStatus)

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Segoe UI"))
		self.f_created_at.setFont(font)
		self.f_created_at.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_created_at.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.f_created_at.setObjectName(_fromUtf8("f_created_at"))
		self._horizontalLayout_2.addWidget(self.f_created_at)

		self.stepStatusTypeButtonsWidget = StepStatusTypeButtons(self._row3_authorDateStatus)
		self.stepStatusTypeButtonsWidget.setObjectName(_fromUtf8("stepStatusTypeButtonsWidget"))

		self.horizontalLayout_5 = QtGui.QHBoxLayout(self.stepStatusTypeButtonsWidget)
		self.horizontalLayout_5.setContentsMargins(4, 0, 0, 0)
		self.horizontalLayout_5.setSpacing(0)
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.button_status = _NoteButton(self.stepStatusTypeButtonsWidget)
		self.button_status.setMinimumSize(QtCore.QSize(20, 0))
		self.button_status.setMaximumSize(QtCore.QSize(20, 15))
		self.button_status.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_status.setStyleSheet(_fromUtf8("QPushButton::menu-indicator {\n"
"		subcontrol-origin: padding;\n"
"		subcontrol-position: right center;\n"
"		left:21px; /* push ugly pulldown arrow out of the way */\n"
"	}"))
		self.button_status.setText(_fromUtf8(""))

		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(_fromUtf8(":/status/ip")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_status.setIcon(icon3)
		self.button_status.setFlat(True)
		self.button_status.setObjectName(_fromUtf8("button_status"))
		self.horizontalLayout_5.addWidget(self.button_status)

		self.button_type = _NoteButton(self.stepStatusTypeButtonsWidget)
		self.button_type.setMinimumSize(QtCore.QSize(20, 0))
		self.button_type.setMaximumSize(QtCore.QSize(20, 15))
		self.button_type.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_type.setStyleSheet(_fromUtf8("QPushButton::menu-indicator {\n"
"		subcontrol-origin: padding;\n"
"		subcontrol-position: right center;\n"
"		left:21px; /* push ugly pulldown arrow out of the way */\n"
"	}"))
		self.button_type.setText(_fromUtf8(""))

		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(_fromUtf8(":/note/info")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_type.setIcon(icon4)
		self.button_type.setFlat(True)
		self.button_type.setObjectName(_fromUtf8("button_type"))
		self.horizontalLayout_5.addWidget(self.button_type)

		self.button_step = _NoteButton(self.stepStatusTypeButtonsWidget)
		self.button_step.setMinimumSize(QtCore.QSize(20, 0))
		self.button_step.setMaximumSize(QtCore.QSize(20, 16))
		self.button_step.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_step.setStyleSheet(_fromUtf8("QPushButton::menu-indicator {\n"
"		subcontrol-origin: padding;\n"
"		subcontrol-position: right center;\n"
"		left:21px; /* push ugly pulldown arrow out of the way */\n"
"	}"))
		self.button_step.setText(_fromUtf8(""))

		icon5 = QtGui.QIcon()
		icon5.addPixmap(QtGui.QPixmap(_fromUtf8(":/step/focus")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_step.setIcon(icon5)
		self.button_step.setFlat(True)
		self.button_step.setObjectName(_fromUtf8("button_step"))
		self.horizontalLayout_5.addWidget(self.button_step)
		self._horizontalLayout_2.addWidget(self.stepStatusTypeButtonsWidget)
		self._verticalLayout_7.addWidget(self._row3_authorDateStatus)

		self._row3_saveCancel_newNote = _NoteWidget(self._scrollAreaWidgetContents)
		self._row3_saveCancel_newNote.setMinimumSize(QtCore.QSize(0, 0))
		self._row3_saveCancel_newNote.setMaximumSize(QtCore.QSize(16777215, 49))
		self._row3_saveCancel_newNote.setStyleSheet(_fromUtf8("border: 1px solid rgb(40,40,40);"))
		self._row3_saveCancel_newNote.setObjectName(_fromUtf8("_row3_saveCancel_newNote"))

		self._verticalLayout_4 = QtGui.QVBoxLayout(self._row3_saveCancel_newNote)
		self._verticalLayout_4.setMargin(0)
		self._verticalLayout_4.setSpacing(0)
		self._verticalLayout_4.setObjectName(_fromUtf8("_verticalLayout_4"))
		self._verticalLayout_7.addWidget(self._row3_saveCancel_newNote)

		self._row4_noteContent = DroppableFrame(self._scrollAreaWidgetContents)

		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self._row4_noteContent.sizePolicy().hasHeightForWidth())
		self._row4_noteContent.setSizePolicy(sizePolicy)
		self._row4_noteContent.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self._row4_noteContent.setAcceptDrops(True)
		self._row4_noteContent.setStyleSheet(_fromUtf8("#_row4_noteContent{\n"
"	background-color: rgb(60, 60, 60);\n"
"	border: 1px solid rgb(45,45,45);}"))
		self._row4_noteContent.setObjectName(_fromUtf8("_row4_noteContent"))

		self.verticalLayout_10 = QtGui.QVBoxLayout(self._row4_noteContent)
		self.verticalLayout_10.setMargin(9)
		self.verticalLayout_10.setObjectName(_fromUtf8("verticalLayout_10"))

		self.css_inheritance_driving_me_crazy = QtGui.QWidget(self._row4_noteContent)
		self.css_inheritance_driving_me_crazy.setStyleSheet(_fromUtf8("border: 1px solid transparent;\n"
"background-color: rgb(60, 60, 60);"))
		self.css_inheritance_driving_me_crazy.setObjectName(_fromUtf8("css_inheritance_driving_me_crazy"))

		self.verticalLayout_11 = QtGui.QVBoxLayout(self.css_inheritance_driving_me_crazy)
		self.verticalLayout_11.setMargin(0)
		self.verticalLayout_11.setObjectName(_fromUtf8("verticalLayout_11"))

		self._row4_noteContent_vLayout = QtGui.QVBoxLayout()
		self._row4_noteContent_vLayout.setObjectName(_fromUtf8("_row4_noteContent_vLayout"))

		self.f_subject_edit = NoteSubjectLineEdit(self.css_inheritance_driving_me_crazy)

		font = QtGui.QFont()
		font.setBold(True)
		font.setWeight(75)
		self.f_subject_edit.setFont(font)
		self.f_subject_edit.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.f_subject_edit.setStyleSheet(_fromUtf8("border: 1px solid transparent;\n"
"background-color: rgb(60, 60, 60);"))
		self.f_subject_edit.setFrame(False)
		self.f_subject_edit.setObjectName(_fromUtf8("f_subject_edit"))
		self._row4_noteContent_vLayout.addWidget(self.f_subject_edit)

		self.f_content_edit = AutoSizeTextEdit(self.css_inheritance_driving_me_crazy)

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
		self.f_content_edit.setStyleSheet(_fromUtf8("border: 1px solid transparent;\n"
"background-color: rgb(60, 60, 60);"))
		self.f_content_edit.setFrameShape(QtGui.QFrame.NoFrame)
		self.f_content_edit.setFrameShadow(QtGui.QFrame.Plain)
		self.f_content_edit.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.f_content_edit.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.f_content_edit.setTabChangesFocus(True)
		self.f_content_edit.setObjectName(_fromUtf8("f_content_edit"))
		self._row4_noteContent_vLayout.addWidget(self.f_content_edit)
		self.verticalLayout_11.addLayout(self._row4_noteContent_vLayout)
		self.verticalLayout_10.addWidget(self.css_inheritance_driving_me_crazy)
		self._verticalLayout_7.addWidget(self._row4_noteContent)

		self._row5_saveCancel_editNote = _NoteWidget(self._scrollAreaWidgetContents)
		self._row5_saveCancel_editNote.setMinimumSize(QtCore.QSize(0, 0))
		self._row5_saveCancel_editNote.setMaximumSize(QtCore.QSize(16777215, 49))
		self._row5_saveCancel_editNote.setObjectName(_fromUtf8("_row5_saveCancel_editNote"))

		self._verticalLayout_11 = QtGui.QVBoxLayout(self._row5_saveCancel_editNote)
		self._verticalLayout_11.setMargin(0)
		self._verticalLayout_11.setSpacing(0)
		self._verticalLayout_11.setObjectName(_fromUtf8("_verticalLayout_11"))

		self._horizontalLayout_11 = QtGui.QHBoxLayout()
		self._horizontalLayout_11.setContentsMargins(-1, 0, -1, -1)
		self._horizontalLayout_11.setSpacing(6)
		self._horizontalLayout_11.setObjectName(_fromUtf8("_horizontalLayout_11"))

		self.xx_lineEdit_4 = QtGui.QLineEdit(self._row5_saveCancel_editNote)
		self.xx_lineEdit_4.setFocusPolicy(QtCore.Qt.NoFocus)
		self.xx_lineEdit_4.setObjectName(_fromUtf8("xx_lineEdit_4"))
		self._horizontalLayout_11.addWidget(self.xx_lineEdit_4)

		spacerItem5 = QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self._horizontalLayout_11.addItem(spacerItem5)

		self.button_screenGrab_2 = _NoteButton(self._row5_saveCancel_editNote)
		self.button_screenGrab_2.setMinimumSize(QtCore.QSize(35, 25))
		self.button_screenGrab_2.setMaximumSize(QtCore.QSize(35, 16777215))
		self.button_screenGrab_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_screenGrab_2.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: rgb(77,77,77);\n"
" }\n"
" QPushButton:hover{ background-color:  rgb(99,99,99);}\n"
" QPushButton:pressed {background-color: rgb(121,121,121);}"))
		self.button_screenGrab_2.setText(_fromUtf8(""))

		icon6 = QtGui.QIcon()
		icon6.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../qshot/icons/icons/film/camera_negative.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_screenGrab_2.setIcon(icon6)
		self.button_screenGrab_2.setFlat(True)
		self.button_screenGrab_2.setObjectName(_fromUtf8("button_screenGrab_2"))
		self._horizontalLayout_11.addWidget(self.button_screenGrab_2)

		self.button_save_edited_note = _NoteButton(self._row5_saveCancel_editNote)
		self.button_save_edited_note.setMinimumSize(QtCore.QSize(50, 25))
		self.button_save_edited_note.setMaximumSize(QtCore.QSize(51, 16777215))
		self.button_save_edited_note.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_save_edited_note.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: rgb(77,77,77);\n"
" }\n"
" QPushButton:hover{ background-color:  rgb(99,99,99);}\n"
" QPushButton:pressed {background-color: rgb(121,121,121);}"))
		self.button_save_edited_note.setFlat(True)
		self.button_save_edited_note.setObjectName(_fromUtf8("button_save_edited_note"))
		self._horizontalLayout_11.addWidget(self.button_save_edited_note)

		self.button_cancel_edit_note = _NoteButton(self._row5_saveCancel_editNote)
		self.button_cancel_edit_note.setMinimumSize(QtCore.QSize(50, 25))
		self.button_cancel_edit_note.setMaximumSize(QtCore.QSize(51, 16777215))
		self.button_cancel_edit_note.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_cancel_edit_note.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: rgb(77,77,77);\n"
" }\n"
" QPushButton:hover{ background-color:  rgb(99,99,99);}\n"
" QPushButton:pressed {background-color: rgb(121,121,121);}"))
		self.button_cancel_edit_note.setFlat(True)
		self.button_cancel_edit_note.setObjectName(_fromUtf8("button_cancel_edit_note"))
		self._horizontalLayout_11.addWidget(self.button_cancel_edit_note)
		self._verticalLayout_11.addLayout(self._horizontalLayout_11)
		self._verticalLayout_7.addWidget(self._row5_saveCancel_editNote)

		self._row6_toolsEditClose = QtGui.QWidget(self._scrollAreaWidgetContents)
		self._row6_toolsEditClose.setObjectName(_fromUtf8("_row6_toolsEditClose"))

		self._horizontalLayout_5 = QtGui.QHBoxLayout(self._row6_toolsEditClose)
		self._horizontalLayout_5.setMargin(0)
		self._horizontalLayout_5.setObjectName(_fromUtf8("_horizontalLayout_5"))

		self.xx_lineEdit_5 = QtGui.QLineEdit(self._row6_toolsEditClose)
		self.xx_lineEdit_5.setFocusPolicy(QtCore.Qt.NoFocus)
		self.xx_lineEdit_5.setObjectName(_fromUtf8("xx_lineEdit_5"))
		self._horizontalLayout_5.addWidget(self.xx_lineEdit_5)

		spacerItem6 = QtGui.QSpacerItem(40, 13, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self._horizontalLayout_5.addItem(spacerItem6)

		self.button_toolsMenu = _NoteButton(self._row6_toolsEditClose)
		self.button_toolsMenu.setMinimumSize(QtCore.QSize(35, 25))
		self.button_toolsMenu.setMaximumSize(QtCore.QSize(35, 16777215))
		self.button_toolsMenu.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_toolsMenu.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: rgb(77,77,77);\n"
" }\n"
"QPushButton:hover{ background-color:  rgb(99,99,99);}\n"
"QPushButton:pressed {background-color: rgb(121,121,121);}\n"
"QPushButton::menu-indicator {\n"
"                    image: url(:nada.png);\n"
"                    subcontrol-origin: padding;\n"
"                    subcontrol-position: right bottom;\n"
"                    left: 6px;}"))
		self.button_toolsMenu.setText(_fromUtf8(""))

		icon7 = QtGui.QIcon()
		icon7.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../qshot/icons/icons/actions/hammer_wrench.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_toolsMenu.setIcon(icon7)
		self.button_toolsMenu.setFlat(True)
		self.button_toolsMenu.setObjectName(_fromUtf8("button_toolsMenu"))
		self._horizontalLayout_5.addWidget(self.button_toolsMenu)

		self.button_screenGrab = _NoteButton(self._row6_toolsEditClose)
		self.button_screenGrab.setMinimumSize(QtCore.QSize(35, 25))
		self.button_screenGrab.setMaximumSize(QtCore.QSize(35, 16777215))
		self.button_screenGrab.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_screenGrab.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: rgb(77,77,77);\n"
" }\n"
" QPushButton:hover{ background-color:  rgb(99,99,99);}\n"
" QPushButton:pressed {background-color: rgb(121,121,121);}"))
		self.button_screenGrab.setText(_fromUtf8(""))
		self.button_screenGrab.setIcon(icon6)
		self.button_screenGrab.setFlat(True)
		self.button_screenGrab.setObjectName(_fromUtf8("button_screenGrab"))
		self._horizontalLayout_5.addWidget(self.button_screenGrab)

		self.button_show_mail = _NoteButton(self._row6_toolsEditClose)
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

		icon8 = QtGui.QIcon()
		icon8.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../qshot/icons/icons/actions/mail.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_show_mail.setIcon(icon8)
		self.button_show_mail.setCheckable(False)
		self.button_show_mail.setChecked(False)
		self.button_show_mail.setFlat(True)
		self.button_show_mail.setObjectName(_fromUtf8("button_show_mail"))
		self._horizontalLayout_5.addWidget(self.button_show_mail)

		self.button_reply = _NoteButton(self._row6_toolsEditClose)
		self.button_reply.setMinimumSize(QtCore.QSize(45, 25))
		self.button_reply.setMaximumSize(QtCore.QSize(45, 16777215))
		self.button_reply.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_reply.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: rgb(77,77,77);\n"
" }\n"
" QPushButton:hover{ background-color:  rgb(99,99,99);}\n"
" QPushButton:pressed {background-color: rgb(121,121,121);}"))
		self.button_reply.setFlat(True)
		self.button_reply.setObjectName(_fromUtf8("button_reply"))
		self._horizontalLayout_5.addWidget(self.button_reply)

		self.button_close_note = _NoteButton(self._row6_toolsEditClose)
		self.button_close_note.setMinimumSize(QtCore.QSize(45, 25))
		self.button_close_note.setMaximumSize(QtCore.QSize(45, 16777215))
		self.button_close_note.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_close_note.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: rgb(77,77,77);\n"
" }\n"
" QPushButton:hover{ background-color:  rgb(99,99,99);}\n"
" QPushButton:pressed {background-color: rgb(121,121,121);}"))
		self.button_close_note.setFlat(True)
		self.button_close_note.setObjectName(_fromUtf8("button_close_note"))
		self._horizontalLayout_5.addWidget(self.button_close_note)

		self.button_reopen_note = _NoteButton(self._row6_toolsEditClose)
		self.button_reopen_note.setMinimumSize(QtCore.QSize(90, 25))
		self.button_reopen_note.setMaximumSize(QtCore.QSize(45, 16777215))
		self.button_reopen_note.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_reopen_note.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: rgb(77,77,77);\n"
" }\n"
" QPushButton:hover{ background-color:  rgb(99,99,99);}\n"
" QPushButton:pressed {background-color: rgb(121,121,121);}"))
		self.button_reopen_note.setFlat(True)
		self.button_reopen_note.setObjectName(_fromUtf8("button_reopen_note"))
		self._horizontalLayout_5.addWidget(self.button_reopen_note)
		self._verticalLayout_7.addWidget(self._row6_toolsEditClose)

		self._row7_sendMail = QtGui.QWidget(self._scrollAreaWidgetContents)
		self._row7_sendMail.setMinimumSize(QtCore.QSize(0, 124))
		self._row7_sendMail.setMaximumSize(QtCore.QSize(16777215, 91))
		self._row7_sendMail.setObjectName(_fromUtf8("_row7_sendMail"))

		self.verticalLayout_6 = QtGui.QVBoxLayout(self._row7_sendMail)
		self.verticalLayout_6.setMargin(0)
		self.verticalLayout_6.setObjectName(_fromUtf8("verticalLayout_6"))

		self.label_email_to = QtGui.QLabel(self._row7_sendMail)
		self.label_email_to.setMinimumSize(QtCore.QSize(55, 0))
		self.label_email_to.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.label_email_to.setObjectName(_fromUtf8("label_email_to"))
		self.verticalLayout_6.addWidget(self.label_email_to)

		self.email_recipients = UserTagWidget(self._row7_sendMail)
		self.email_recipients.setMinimumSize(QtCore.QSize(0, 47))
		self.email_recipients.setMaximumSize(QtCore.QSize(16777215, 47))
		self.email_recipients.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.email_recipients.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.email_recipients.setObjectName(_fromUtf8("email_recipients"))
		self.verticalLayout_6.addWidget(self.email_recipients)

		self.email_comment = QtGui.QLineEdit(self._row7_sendMail)
		self.email_comment.setMaxLength(80)
		self.email_comment.setObjectName(_fromUtf8("email_comment"))
		self.verticalLayout_6.addWidget(self.email_comment)

		self.mailButtonsWidget = QtGui.QWidget(self._row7_sendMail)
		self.mailButtonsWidget.setMinimumSize(QtCore.QSize(0, 35))
		self.mailButtonsWidget.setObjectName(_fromUtf8("mailButtonsWidget"))

		self.horizontalLayout_11 = QtGui.QHBoxLayout(self.mailButtonsWidget)
		self.horizontalLayout_11.setContentsMargins(0, 0, 0, 6)
		self.horizontalLayout_11.setSpacing(0)
		self.horizontalLayout_11.setObjectName(_fromUtf8("horizontalLayout_11"))

		spacerItem7 = QtGui.QSpacerItem(266, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_11.addItem(spacerItem7)

		self.spinnerWidget = Busy_Indicator_Widget(self.mailButtonsWidget)
		self.spinnerWidget.setMinimumSize(QtCore.QSize(20, 20))
		self.spinnerWidget.setMaximumSize(QtCore.QSize(20, 20))
		self.spinnerWidget.setObjectName(_fromUtf8("spinnerWidget"))
		self.horizontalLayout_11.addWidget(self.spinnerWidget)

		self.button_send_mail = QtGui.QPushButton(self.mailButtonsWidget)
		self.button_send_mail.setMinimumSize(QtCore.QSize(69, 27))
		self.button_send_mail.setMaximumSize(QtCore.QSize(16777215, 27))
		self.button_send_mail.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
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

		icon9 = QtGui.QIcon()
		icon9.addPixmap(QtGui.QPixmap(_fromUtf8(":/misc/mail")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_send_mail.setIcon(icon9)
		self.button_send_mail.setObjectName(_fromUtf8("button_send_mail"))
		self.horizontalLayout_11.addWidget(self.button_send_mail)
		self.verticalLayout_6.addWidget(self.mailButtonsWidget)
		self._verticalLayout_7.addWidget(self._row7_sendMail)

		self.noteAttachmentsWidget = QtGui.QWidget(self._scrollAreaWidgetContents)
		self.noteAttachmentsWidget.setMinimumSize(QtCore.QSize(0, 0))
		self.noteAttachmentsWidget.setStyleSheet(_fromUtf8("border: solid 1px red"))
		self.noteAttachmentsWidget.setObjectName(_fromUtf8("noteAttachmentsWidget"))

		self._verticalLayout_2 = QtGui.QVBoxLayout(self.noteAttachmentsWidget)
		self._verticalLayout_2.setMargin(0)
		self._verticalLayout_2.setObjectName(_fromUtf8("_verticalLayout_2"))

		self.noteAttachmentsWidget_placeholder = QtGui.QLabel(self.noteAttachmentsWidget)
		self.noteAttachmentsWidget_placeholder.setStyleSheet(_fromUtf8("border: 1px solid transparent;background-color:yellow"))
		self.noteAttachmentsWidget_placeholder.setObjectName(_fromUtf8("noteAttachmentsWidget_placeholder"))
		self._verticalLayout_2.addWidget(self.noteAttachmentsWidget_placeholder)
		self._verticalLayout_7.addWidget(self.noteAttachmentsWidget)

		self.widget = QtGui.QWidget(self._scrollAreaWidgetContents)
		self.widget.setMinimumSize(QtCore.QSize(0, 66))
		self.widget.setObjectName(_fromUtf8("widget"))

		self.horizontalLayout = QtGui.QHBoxLayout(self.widget)
		self.horizontalLayout.setContentsMargins(0, 9, 0, 0)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		spacerItem8 = QtGui.QSpacerItem(30, 20, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem8)

		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self._row8_replyBoxes = QtGui.QWidget(self.widget)
		self._row8_replyBoxes.setObjectName(_fromUtf8("_row8_replyBoxes"))

		self._verticalLayout = QtGui.QVBoxLayout(self._row8_replyBoxes)
		self._verticalLayout.setMargin(0)
		self._verticalLayout.setObjectName(_fromUtf8("_verticalLayout"))

		self._replyBoxes_placeholder = QtGui.QLabel(self._row8_replyBoxes)
		self._replyBoxes_placeholder.setStyleSheet(_fromUtf8("border: 1px solid transparent;background-color:yellow"))
		self._replyBoxes_placeholder.setObjectName(_fromUtf8("_replyBoxes_placeholder"))
		self._verticalLayout.addWidget(self._replyBoxes_placeholder)
		self.verticalLayout.addWidget(self._row8_replyBoxes)

		self._row8_writeReply = _NoteWidget(self.widget)
		self._row8_writeReply.setObjectName(_fromUtf8("_row8_writeReply"))

		self._verticalLayout_6 = QtGui.QVBoxLayout(self._row8_writeReply)
		self._verticalLayout_6.setContentsMargins(0, -1, 0, -1)
		self._verticalLayout_6.setObjectName(_fromUtf8("_verticalLayout_6"))

		self._frame_add_reply = _NoteWidget(self._row8_writeReply)

		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self._frame_add_reply.sizePolicy().hasHeightForWidth())
		self._frame_add_reply.setSizePolicy(sizePolicy)
		self._frame_add_reply.setStyleSheet(_fromUtf8("background-color: rgb(60, 60, 60);\n"
"border: 1px solid rgb(45,45,45);"))
		self._frame_add_reply.setObjectName(_fromUtf8("_frame_add_reply"))

		self._verticalLayout_5 = QtGui.QVBoxLayout(self._frame_add_reply)
		self._verticalLayout_5.setContentsMargins(0, 5, 0, 5)
		self._verticalLayout_5.setSpacing(5)
		self._verticalLayout_5.setObjectName(_fromUtf8("_verticalLayout_5"))

		self.add_reply_textedit = AutoSizeTextEdit(self._frame_add_reply)
		self.add_reply_textedit.setMinimumSize(QtCore.QSize(0, 0))
		self.add_reply_textedit.setMaximumSize(QtCore.QSize(16777215, 16777215))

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
		self._verticalLayout_6.addWidget(self._frame_add_reply)

		self._replySaveCancel_buttonRow = QtGui.QWidget(self._row8_writeReply)
		self._replySaveCancel_buttonRow.setMinimumSize(QtCore.QSize(0, 25))
		self._replySaveCancel_buttonRow.setObjectName(_fromUtf8("_replySaveCancel_buttonRow"))

		self._horizontalLayout_6 = QtGui.QHBoxLayout(self._replySaveCancel_buttonRow)
		self._horizontalLayout_6.setMargin(0)
		self._horizontalLayout_6.setObjectName(_fromUtf8("_horizontalLayout_6"))

		self.xx_lineEdit_6 = QtGui.QLineEdit(self._replySaveCancel_buttonRow)
		self.xx_lineEdit_6.setFocusPolicy(QtCore.Qt.NoFocus)
		self.xx_lineEdit_6.setObjectName(_fromUtf8("xx_lineEdit_6"))
		self._horizontalLayout_6.addWidget(self.xx_lineEdit_6)

		spacerItem9 = QtGui.QSpacerItem(40, 25, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self._horizontalLayout_6.addItem(spacerItem9)

		self.button_reply_cancel = _NoteButton(self._replySaveCancel_buttonRow)
		self.button_reply_cancel.setEnabled(True)
		self.button_reply_cancel.setMinimumSize(QtCore.QSize(66, 25))
		self.button_reply_cancel.setMaximumSize(QtCore.QSize(62, 16777215))
		self.button_reply_cancel.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_reply_cancel.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: rgb(77,77,77);\n"
" }\n"
" QPushButton:hover{ background-color:  rgb(99,99,99);}\n"
" QPushButton:pressed {background-color: rgb(121,121,121);}"))
		self.button_reply_cancel.setFlat(True)
		self.button_reply_cancel.setObjectName(_fromUtf8("button_reply_cancel"))
		self._horizontalLayout_6.addWidget(self.button_reply_cancel)

		self.button_reply_save = _NoteButton(self._replySaveCancel_buttonRow)
		self.button_reply_save.setMinimumSize(QtCore.QSize(66, 25))
		self.button_reply_save.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_reply_save.setStyleSheet(_fromUtf8("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: rgb(77,77,77);\n"
" }\n"
" QPushButton:hover{ background-color:  rgb(99,99,99);}\n"
" QPushButton:pressed {background-color: rgb(121,121,121);}"))
		self.button_reply_save.setFlat(True)
		self.button_reply_save.setObjectName(_fromUtf8("button_reply_save"))
		self._horizontalLayout_6.addWidget(self.button_reply_save)
		self._verticalLayout_6.addWidget(self._replySaveCancel_buttonRow)
		self.verticalLayout.addWidget(self._row8_writeReply)
		self.horizontalLayout.addLayout(self.verticalLayout)
		self._verticalLayout_7.addWidget(self.widget)

		spacerItem10 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self._verticalLayout_7.addItem(spacerItem10)

		spacerItem11 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self._verticalLayout_7.addItem(spacerItem11)

		spacerItem12 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self._verticalLayout_7.addItem(spacerItem12)

		spacerItem13 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self._verticalLayout_7.addItem(spacerItem13)

		spacerItem14 = QtGui.QSpacerItem(20, 60, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self._verticalLayout_7.addItem(spacerItem14)

		spacerItem15 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self._verticalLayout_7.addItem(spacerItem15)
		self._row1_typeRadioButtons.raise_()
		self._row2_saveCancel_createNote.raise_()
		self._row3_authorDateStatus.raise_()
		self._row3_saveCancel_newNote.raise_()
		self._row4_noteContent.raise_()
		self._row5_saveCancel_editNote.raise_()
		self._row6_toolsEditClose.raise_()
		self.widget.raise_()
		self.noteAttachmentsWidget.raise_()
		self._row7_sendMail.raise_()
		self._scrollArea.setWidget(self._scrollAreaWidgetContents)
		self._verticalLayout_8.addWidget(self._scrollArea)
		self._verticalLayout_9.addWidget(self._mainWidget)

		self.horizontalLayout_7 = QtGui.QHBoxLayout()
		self.horizontalLayout_7.setObjectName(_fromUtf8("horizontalLayout_7"))

		spacerItem16 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_7.addItem(spacerItem16)
		self._verticalLayout_9.addLayout(self.horizontalLayout_7)

		self.scrollArea = QtGui.QScrollArea(Form)
		self.scrollArea.setMaximumSize(QtCore.QSize(16777215, 64))
		self.scrollArea.setFrameShape(QtGui.QFrame.NoFrame)
		self.scrollArea.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.scrollArea.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.scrollArea.setWidgetResizable(True)
		self.scrollArea.setObjectName(_fromUtf8("scrollArea"))

		self.debugBottom = QtGui.QWidget()
		self.debugBottom.setGeometry(QtCore.QRect(0, 0, 551, 85))
		self.debugBottom.setObjectName(_fromUtf8("debugBottom"))

		self.verticalLayout_9 = QtGui.QVBoxLayout(self.debugBottom)
		self.verticalLayout_9.setMargin(0)
		self.verticalLayout_9.setObjectName(_fromUtf8("verticalLayout_9"))

		self.horizontalLayout_6 = QtGui.QHBoxLayout()
		self.horizontalLayout_6.setContentsMargins(0, -1, -1, -1)
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		self.verticalLayout_5 = QtGui.QVBoxLayout()
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.xx_label_task = _NoteLabel(self.debugBottom)
		self.xx_label_task.setStyleSheet(_fromUtf8("color:grey"))
		self.xx_label_task.setObjectName(_fromUtf8("xx_label_task"))
		self.verticalLayout_5.addWidget(self.xx_label_task)

		self.f_task_id = _NoteLabel(self.debugBottom)
		self.f_task_id.setStyleSheet(_fromUtf8("color:grey"))
		self.f_task_id.setObjectName(_fromUtf8("f_task_id"))
		self.verticalLayout_5.addWidget(self.f_task_id)
		self.horizontalLayout_6.addLayout(self.verticalLayout_5)

		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.xx_label_enity = _NoteLabel(self.debugBottom)
		self.xx_label_enity.setStyleSheet(_fromUtf8("color:grey"))
		self.xx_label_enity.setObjectName(_fromUtf8("xx_label_enity"))
		self.verticalLayout_2.addWidget(self.xx_label_enity)

		self.f_entity_id = _NoteLabel(self.debugBottom)
		self.f_entity_id.setStyleSheet(_fromUtf8("color:grey"))
		self.f_entity_id.setObjectName(_fromUtf8("f_entity_id"))
		self.verticalLayout_2.addWidget(self.f_entity_id)
		self.horizontalLayout_6.addLayout(self.verticalLayout_2)

		self.verticalLayout_3 = QtGui.QVBoxLayout()
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.xx_label_note = _NoteLabel(self.debugBottom)
		self.xx_label_note.setStyleSheet(_fromUtf8("color:grey"))
		self.xx_label_note.setObjectName(_fromUtf8("xx_label_note"))
		self.verticalLayout_3.addWidget(self.xx_label_note)

		self.f_note_id = _NoteLabel(self.debugBottom)
		self.f_note_id.setStyleSheet(_fromUtf8("color:grey"))
		self.f_note_id.setObjectName(_fromUtf8("f_note_id"))
		self.verticalLayout_3.addWidget(self.f_note_id)
		self.horizontalLayout_6.addLayout(self.verticalLayout_3)

		spacerItem17 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_6.addItem(spacerItem17)

		self.pushButton_2 = QtGui.QPushButton(self.debugBottom)
		self.pushButton_2.setMaximumSize(QtCore.QSize(20, 20))
		self.pushButton_2.setFlat(True)
		self.pushButton_2.setObjectName(_fromUtf8("pushButton_2"))
		self.horizontalLayout_6.addWidget(self.pushButton_2)
		self.verticalLayout_9.addLayout(self.horizontalLayout_6)

		self.horizontalLayout_8 = QtGui.QHBoxLayout()
		self.horizontalLayout_8.setObjectName(_fromUtf8("horizontalLayout_8"))

		self.combo_state = QtGui.QComboBox(self.debugBottom)
		self.combo_state.setMaximumSize(QtCore.QSize(108, 16777215))
		self.combo_state.setFocusPolicy(QtCore.Qt.NoFocus)
		self.combo_state.setStyleSheet(_fromUtf8("color:yellow"))
		self.combo_state.setObjectName(_fromUtf8("combo_state"))
		self.combo_state.addItem(_fromUtf8(""))
		self.combo_state.addItem(_fromUtf8(""))
		self.combo_state.addItem(_fromUtf8(""))
		self.combo_state.addItem(_fromUtf8(""))
		self.combo_state.addItem(_fromUtf8(""))
		self.combo_state.addItem(_fromUtf8(""))
		self.horizontalLayout_8.addWidget(self.combo_state)

		spacerItem18 = QtGui.QSpacerItem(60, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_8.addItem(spacerItem18)

		self.xx_label_dirty = QtGui.QLabel(self.debugBottom)
		self.xx_label_dirty.setStyleSheet(_fromUtf8("color: rgb(255, 255, 0);"))
		self.xx_label_dirty.setObjectName(_fromUtf8("xx_label_dirty"))
		self.horizontalLayout_8.addWidget(self.xx_label_dirty)
		self.verticalLayout_9.addLayout(self.horizontalLayout_8)

		self.button_to = QtGui.QPushButton(self.debugBottom)
		self.button_to.setMinimumSize(QtCore.QSize(20, 0))
		self.button_to.setMaximumSize(QtCore.QSize(20, 15))
		self.button_to.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_to.setText(_fromUtf8(""))

		icon10 = QtGui.QIcon()
		icon10.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/qshot/step/shading2.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_to.setIcon(icon10)
		self.button_to.setFlat(True)
		self.button_to.setObjectName(_fromUtf8("button_to"))
		self.verticalLayout_9.addWidget(self.button_to)
		self.scrollArea.setWidget(self.debugBottom)
		self._verticalLayout_9.addWidget(self.scrollArea)

		self.retranslateUi(Form)
		self.combo_state.setCurrentIndex(2)
		QtCore.QMetaObject.connectSlotsByName(Form)
		Form.setTabOrder(self._scrollArea, self.add_reply_textedit)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.xx_lineEdit_3.setText(_translate("Form", "_row1_typeRadioButtons", None))
		self.button_type_todo.setText(_translate("Form", "To Do  ", None))
		self.button_type_sticky.setText(_translate("Form", "Sticky  ", None))
		self.button_type_info.setText(_translate("Form", "Comment", None))
		self._label_step.setText(_translate("Form", " Step:  ", None))
		self.button_save_new_note.setText(_translate("Form", "Save", None))
		self.button_cancel.setText(_translate("Form", "Cancel", None))
		self.xx_lineEdit_1.setText(_translate("Form", "_row3_authorDateStatus", None))
		self.f_author.setText(_translate("Form", "{author}", None))
		self.f_created_at.setText(_translate("Form", "{created_at}", None))
		self.xx_lineEdit_4.setText(_translate("Form", "_row5_saveCancel_editNote", None))
		self.button_save_edited_note.setText(_translate("Form", "Save", None))
		self.button_cancel_edit_note.setText(_translate("Form", "Cancel", None))
		self.xx_lineEdit_5.setText(_translate("Form", "_row6_toolsEditClose", None))
		self.button_reply.setText(_translate("Form", "Reply", None))
		self.button_close_note.setText(_translate("Form", "Close", None))
		self.button_reopen_note.setText(_translate("Form", "Re-Open Note", None))
		self.label_email_to.setText(_translate("Form", "To:", None))
		self.email_comment.setPlaceholderText(_translate("Form", "Short Comment", None))
		self.button_send_mail.setText(_translate("Form", "Send", None))
		self.noteAttachmentsWidget_placeholder.setText(_translate("Form", "noteAttachmentsWidget", None))
		self._replyBoxes_placeholder.setText(_translate("Form", "replyBoxes", None))
		self.xx_lineEdit_6.setText(_translate("Form", "_row6_replies", None))
		self.button_reply_cancel.setText(_translate("Form", "Cancel", None))
		self.button_reply_save.setText(_translate("Form", "Save", None))
		self.xx_label_task.setText(_translate("Form", "task:", None))
		self.f_task_id.setText(_translate("Form", "0000", None))
		self.xx_label_enity.setText(_translate("Form", "entity:", None))
		self.f_entity_id.setText(_translate("Form", "0000", None))
		self.xx_label_note.setText(_translate("Form", "note:", None))
		self.f_note_id.setText(_translate("Form", "0000", None))
		self.pushButton_2.setText(_translate("Form", "x", None))
		self.combo_state.setItemText(0, _translate("Form", "no_entity", None))
		self.combo_state.setItemText(1, _translate("Form", "no_notes", None))
		self.combo_state.setItemText(2, _translate("Form", "create_note", None))
		self.combo_state.setItemText(3, _translate("Form", "read_note", None))
		self.combo_state.setItemText(4, _translate("Form", "edit_note", None))
		self.combo_state.setItemText(5, _translate("Form", "add_reply", None))
		self.xx_label_dirty.setText(_translate("Form", "dirty", None))

from qshot.entities.note.note_widgets import AutoSizeTextEdit, DroppableFrame, NoteSubjectLineEdit, StepStatusTypeButtons, _NoteButton, _NoteLabel, _NoteRadioButton, _NoteScrollArea, _NoteWidget
from qshot.gui.widgets import EntityCombo
from qshot.gui.widgets.userWidgets import UserTagWidget
from qshot.qt.widgets.busySpinner import Busy_Indicator_Widget
import qshot.ui.icons.qrc

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

