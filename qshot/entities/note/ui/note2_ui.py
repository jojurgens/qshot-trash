# -*- coding: utf-8 -*-

# Form implementation generated from reading ui file 'note2.ui'
#
# Created: Wed Oct 30 16:20:16 2013
#      by: PyQt4 UI code generator 4.8.3
#
# WARNING! All changes made in this file will be lost!

from qshot.qt import QtGui, QtCore

try:
	utf = QtCore.QString.fromUtf8
except AttributeError:
	utf = lambda s: s

tr = QtGui.QApplication.translate
utf8 = QtGui.QApplication.UnicodeUTF8


class Ui_ScrollArea(object):
	def setupUi(self, ScrollArea):
		ScrollArea.resize(512, 933)
		ScrollArea.setMinimumSize(QtCore.QSize(0, 0))
		ScrollArea.setFrameShape(QtGui.QFrame.NoFrame)
		ScrollArea.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOn)
		ScrollArea.setWidgetResizable(True)

		self.scrollAreaWidgetContents = QtGui.QWidget()
		self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 495, 933))

		self.verticalLayout_3 = QtGui.QVBoxLayout(self.scrollAreaWidgetContents)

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
		self.verticalLayout_3.addWidget(self.line_23)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setSpacing(0)

		spacerItem = QtGui.QSpacerItem(3, 1, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem)

		self.f_author = QtGui.QLabel(self.scrollAreaWidgetContents)

		font = QtGui.QFont()
		font.setFamily(utf("Segoe UI"))
		font.setPointSize(11)
		font.setWeight(75)
		font.setBold(True)
		self.f_author.setFont(font)
		self.f_author.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft)
		self.horizontalLayout_2.addWidget(self.f_author)

		spacerItem1 = QtGui.QSpacerItem(10, 1, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem1)

		spacerItem2 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem2)

		self.f_created_at = QtGui.QLabel(self.scrollAreaWidgetContents)

		font = QtGui.QFont()
		font.setFamily(utf("Segoe UI"))
		self.f_created_at.setFont(font)
		self.f_created_at.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.horizontalLayout_2.addWidget(self.f_created_at)

		spacerItem3 = QtGui.QSpacerItem(13, 13, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem3)

		self.button_status = QtGui.QPushButton(self.scrollAreaWidgetContents)
		self.button_status.setMinimumSize(QtCore.QSize(20, 0))
		self.button_status.setMaximumSize(QtCore.QSize(20, 15))
		self.button_status.setText(utf(""))

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(utf("../../../../..//shotgun/status/icon_apr.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_status.setIcon(icon)
		self.button_status.setFlat(True)
		self.horizontalLayout_2.addWidget(self.button_status)

		self.button_type = QtGui.QPushButton(self.scrollAreaWidgetContents)
		self.button_type.setMinimumSize(QtCore.QSize(20, 0))
		self.button_type.setMaximumSize(QtCore.QSize(20, 15))
		self.button_type.setText(utf(""))

		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(utf("../../../../..//icons/medicine.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_type.setIcon(icon1)
		self.button_type.setFlat(True)
		self.horizontalLayout_2.addWidget(self.button_type)

		self.step_button = QtGui.QPushButton(self.scrollAreaWidgetContents)
		self.step_button.setMinimumSize(QtCore.QSize(20, 0))
		self.step_button.setMaximumSize(QtCore.QSize(20, 15))
		self.step_button.setText(utf(""))

		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(utf("../../../../..//qshot/step/shading2.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.step_button.setIcon(icon2)
		self.step_button.setFlat(True)
		self.horizontalLayout_2.addWidget(self.step_button)

		self.to_button = QtGui.QPushButton(self.scrollAreaWidgetContents)
		self.to_button.setMinimumSize(QtCore.QSize(20, 0))
		self.to_button.setMaximumSize(QtCore.QSize(20, 15))
		self.to_button.setText(utf(""))
		self.to_button.setIcon(icon2)
		self.to_button.setFlat(True)
		self.horizontalLayout_2.addWidget(self.to_button)

		self.to_label = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.horizontalLayout_2.addWidget(self.to_label)
		self.to_combo = EntityCombo(self.scrollAreaWidgetContents)
		self.horizontalLayout_2.addWidget(self.to_combo)

		self.step_label = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.horizontalLayout_2.addWidget(self.step_label)
		self.step_combo = EntityCombo(self.scrollAreaWidgetContents)
		self.horizontalLayout_2.addWidget(self.step_combo)
		self.verticalLayout_3.addLayout(self.horizontalLayout_2)

		self.type_radioButtons = QtGui.QScrollArea(self.scrollAreaWidgetContents)
		self.type_radioButtons.setMaximumSize(QtCore.QSize(16777215, 18))
		self.type_radioButtons.setFrameShape(QtGui.QFrame.NoFrame)
		self.type_radioButtons.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.type_radioButtons.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.type_radioButtons.setWidgetResizable(True)

		self.scrollAreaWidgetContents_3 = QtGui.QWidget()
		self.scrollAreaWidgetContents_3.setGeometry(QtCore.QRect(0, 0, 477, 20))

		self.horizontalLayout_13 = QtGui.QHBoxLayout(self.scrollAreaWidgetContents_3)
		self.horizontalLayout_13.setMargin(0)

		self.type_todo = QtGui.QRadioButton(self.scrollAreaWidgetContents_3)
		self.type_todo.setMinimumSize(QtCore.QSize(0, 0))
		self.type_todo.setMaximumSize(QtCore.QSize(16777215, 16777215))

		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(utf("todo.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.type_todo.setIcon(icon3)
		self.type_todo.setChecked(True)
		self.horizontalLayout_13.addWidget(self.type_todo)

		self.type_sticky = QtGui.QRadioButton(self.scrollAreaWidgetContents_3)
		self.type_sticky.setMinimumSize(QtCore.QSize(0, 0))
		self.type_sticky.setMaximumSize(QtCore.QSize(16777215, 16777215))

		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(utf("sticky.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.type_sticky.setIcon(icon4)
		self.horizontalLayout_13.addWidget(self.type_sticky)

		self.type_info = QtGui.QRadioButton(self.scrollAreaWidgetContents_3)
		self.type_info.setMinimumSize(QtCore.QSize(0, 0))
		self.type_info.setMaximumSize(QtCore.QSize(16777215, 16777215))

		icon5 = QtGui.QIcon()
		icon5.addPixmap(QtGui.QPixmap(utf("info.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.type_info.setIcon(icon5)
		self.horizontalLayout_13.addWidget(self.type_info)
		self.type_radioButtons.setWidget(self.scrollAreaWidgetContents_3)
		self.verticalLayout_3.addWidget(self.type_radioButtons)
		self.frame_edit_note = DroppableFrame(self.scrollAreaWidgetContents)

		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.frame_edit_note.sizePolicy().hasHeightForWidth())
		self.frame_edit_note.setSizePolicy(sizePolicy)
		self.frame_edit_note.setAcceptDrops(True)
		self.frame_edit_note.setStyleSheet(utf("background-color: rgb(63, 63, 63);\n"
"border: 1px solid rgb(54,54,54);"))
		self.frame_edit_note.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame_edit_note.setFrameShadow(QtGui.QFrame.Plain)

		self.verticalLayout = QtGui.QVBoxLayout(self.frame_edit_note)
		self.verticalLayout.setSpacing(5)
		self.verticalLayout.setMargin(5)
		self.f_subject = QtGui.QPlainTextEdit(self.frame_edit_note)
		self.f_subject.setMaximumSize(QtCore.QSize(16777215, 25))

		font = QtGui.QFont()
		font.setFamily(utf("Segoe UI"))
		font.setPointSize(9)
		font.setWeight(75)
		font.setBold(True)
		self.f_subject.setFont(font)
		self.f_subject.setMouseTracking(True)
		self.f_subject.setAcceptDrops(False)
		self.f_subject.setStyleSheet(utf("border: 1px solid transparent"))
		self.f_subject.setFrameShape(QtGui.QFrame.NoFrame)
		self.f_subject.setLineWidth(0)
		self.f_subject.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.f_subject.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.f_subject.setTabChangesFocus(True)
		self.f_subject.setLineWrapMode(QtGui.QPlainTextEdit.NoWrap)
		self.verticalLayout.addWidget(self.f_subject)
		self.f_content = PlainTextEdit(self.frame_edit_note)
		self.f_content.setMinimumSize(QtCore.QSize(0, 0))
		self.f_content.setMaximumSize(QtCore.QSize(16777215, 70))

		font = QtGui.QFont()
		font.setFamily(utf("Segoe UI"))
		font.setPointSize(9)
		self.f_content.setFont(font)
		self.f_content.setStyleSheet(utf("border: 1px solid transparent"))
		self.f_content.setFrameShape(QtGui.QFrame.NoFrame)
		self.f_content.setFrameShadow(QtGui.QFrame.Plain)
		self.f_content.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.f_content.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.f_content.setTabChangesFocus(True)
		self.f_content.setReadOnly(False)
		self.f_content.setTabStopWidth(30)
		self.f_content.setBackgroundVisible(False)
		self.verticalLayout.addWidget(self.f_content)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setSpacing(0)
		self.note_picture = ThumbnailButton(self.frame_edit_note)
		self.note_picture.setMinimumSize(QtCore.QSize(0, 0))
		self.note_picture.setMaximumSize(QtCore.QSize(320, 320))
		self.note_picture.setAcceptDrops(True)
		self.note_picture.setStyleSheet(utf(""))
		self.note_picture.setText(utf(""))

		icon6 = QtGui.QIcon()
		icon6.addPixmap(QtGui.QPixmap(utf("S:/pipeline/qshot_storage/thumbnails/Shot/1777/thumbnail_320.jpg")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.note_picture.setIcon(icon6)
		self.note_picture.setIconSize(QtCore.QSize(250, 160))
		self.note_picture.setFlat(True)
		self.horizontalLayout_3.addWidget(self.note_picture)

		spacerItem4 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_3.addItem(spacerItem4)
		self.verticalLayout.addLayout(self.horizontalLayout_3)
		self.verticalLayout_3.addWidget(self.frame_edit_note)

		self.horizontalLayout_4 = QtGui.QHBoxLayout()

		spacerItem5 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_4.addItem(spacerItem5)

		self.button_cancel = QtGui.QPushButton(self.scrollAreaWidgetContents)
		self.button_cancel.setMinimumSize(QtCore.QSize(82, 25))
		self.button_cancel.setMaximumSize(QtCore.QSize(62, 16777215))
		self.button_cancel.setStyleSheet(utf("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
"     min-width: 80px;\n"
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
		self.horizontalLayout_4.addWidget(self.button_cancel)

		self.button_revert = QtGui.QPushButton(self.scrollAreaWidgetContents)
		self.button_revert.setMinimumSize(QtCore.QSize(82, 25))
		self.button_revert.setMaximumSize(QtCore.QSize(62, 16777215))
		self.button_revert.setStyleSheet(utf("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
"     min-width: 80px;\n"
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
		self.horizontalLayout_4.addWidget(self.button_revert)

		self.button_save = QtGui.QPushButton(self.scrollAreaWidgetContents)
		self.button_save.setMinimumSize(QtCore.QSize(82, 25))
		self.button_save.setMaximumSize(QtCore.QSize(62, 16777215))
		self.button_save.setStyleSheet(utf("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
"     min-width: 80px;\n"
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
		self.horizontalLayout_4.addWidget(self.button_save)
		self.verticalLayout_3.addLayout(self.horizontalLayout_4)

		self.frame_replies = QtGui.QWidget(self.scrollAreaWidgetContents)

		self.verticalLayout_6 = QtGui.QVBoxLayout(self.frame_replies)
		self.verticalLayout_6.setMargin(0)
		self.verticalLayout_3.addWidget(self.frame_replies)

		self.horizontalLayout_6 = QtGui.QHBoxLayout()

		spacerItem6 = QtGui.QSpacerItem(40, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_6.addItem(spacerItem6)

		self.button_close = QtGui.QPushButton(self.scrollAreaWidgetContents)
		self.button_close.setMinimumSize(QtCore.QSize(82, 25))
		self.button_close.setMaximumSize(QtCore.QSize(62, 16777215))
		self.button_close.setStyleSheet(utf("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
"     min-width: 80px;\n"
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
		self.button_close.setFlat(True)
		self.horizontalLayout_6.addWidget(self.button_close)

		self.button_reply_add = QtGui.QPushButton(self.scrollAreaWidgetContents)
		self.button_reply_add.setMinimumSize(QtCore.QSize(82, 25))
		self.button_reply_add.setStyleSheet(utf("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
"     min-width: 80px;\n"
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
		self.horizontalLayout_6.addWidget(self.button_reply_add)
		self.verticalLayout_3.addLayout(self.horizontalLayout_6)

		self.reply_label = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.verticalLayout_3.addWidget(self.reply_label)

		self.frame_add_reply = QtGui.QFrame(self.scrollAreaWidgetContents)

		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.frame_add_reply.sizePolicy().hasHeightForWidth())
		self.frame_add_reply.setSizePolicy(sizePolicy)
		self.frame_add_reply.setStyleSheet(utf("background-color: rgb(63, 63, 63);\n"
"border: 1px solid rgb(54,54,54);"))
		self.frame_add_reply.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame_add_reply.setFrameShadow(QtGui.QFrame.Plain)

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.frame_add_reply)
		self.verticalLayout_2.setSpacing(5)
		self.verticalLayout_2.setMargin(5)
		self.add_reply_textedit = PlainTextEdit(self.frame_add_reply)
		self.add_reply_textedit.setMinimumSize(QtCore.QSize(0, 0))
		self.add_reply_textedit.setMaximumSize(QtCore.QSize(16777215, 70))

		font = QtGui.QFont()
		font.setFamily(utf("Segoe UI"))
		font.setPointSize(9)
		self.add_reply_textedit.setFont(font)
		self.add_reply_textedit.setStyleSheet(utf("border: 1px solid transparent"))
		self.add_reply_textedit.setFrameShape(QtGui.QFrame.NoFrame)
		self.add_reply_textedit.setFrameShadow(QtGui.QFrame.Plain)
		self.add_reply_textedit.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.add_reply_textedit.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.add_reply_textedit.setTabChangesFocus(True)
		self.add_reply_textedit.setReadOnly(False)
		self.add_reply_textedit.setPlainText(utf(""))
		self.add_reply_textedit.setTabStopWidth(30)
		self.add_reply_textedit.setBackgroundVisible(False)
		self.verticalLayout_2.addWidget(self.add_reply_textedit)
		self.verticalLayout_3.addWidget(self.frame_add_reply)

		self.horizontalLayout_7 = QtGui.QHBoxLayout()

		spacerItem7 = QtGui.QSpacerItem(40, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_7.addItem(spacerItem7)

		self.button_reply_cancel = QtGui.QPushButton(self.scrollAreaWidgetContents)
		self.button_reply_cancel.setEnabled(True)
		self.button_reply_cancel.setMinimumSize(QtCore.QSize(82, 25))
		self.button_reply_cancel.setMaximumSize(QtCore.QSize(62, 16777215))
		self.button_reply_cancel.setStyleSheet(utf("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
"     min-width: 80px;\n"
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
		self.horizontalLayout_7.addWidget(self.button_reply_cancel)

		self.button_reply_save = QtGui.QPushButton(self.scrollAreaWidgetContents)
		self.button_reply_save.setMinimumSize(QtCore.QSize(82, 25))
		self.button_reply_save.setStyleSheet(utf("QPushButton {\n"
"     border: 1px solid rgb(54,54,54);\n"
"     border-radius: 6px;\n"
"     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                       stop: 0 rgb(77,77,77), stop: 1 rgb(77,77,77));\n"
"     min-width: 80px;\n"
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
		self.horizontalLayout_7.addWidget(self.button_reply_save)
		self.verticalLayout_3.addLayout(self.horizontalLayout_7)

		spacerItem8 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_3.addItem(spacerItem8)
		ScrollArea.setWidget(self.scrollAreaWidgetContents)

		self.retranslateUi(ScrollArea)
		QtCore.QMetaObject.connectSlotsByName(ScrollArea)

	def retranslateUi(self, ScrollArea):
		ScrollArea.setWindowTitle(tr("ScrollArea", "ScrollArea", None, utf8))
		self.f_author.setText(tr("ScrollArea", "{author}", None, utf8))
		self.f_created_at.setText(tr("ScrollArea", "{created_at}", None, utf8))
		self.to_label.setText(tr("ScrollArea", "To :", None, utf8))
		self.step_label.setText(tr("ScrollArea", " Step:  ", None, utf8))
		self.type_todo.setText(tr("ScrollArea", "To Do", None, utf8))
		self.type_sticky.setText(tr("ScrollArea", "Sticky", None, utf8))
		self.type_info.setText(tr("ScrollArea", "Comment", None, utf8))
		self.f_subject.setPlainText(tr("ScrollArea", "{f_subject}", None, utf8))
		self.f_content.setPlainText(tr("ScrollArea", "a\n"
"b\n"
"c\n"
"d", None, utf8))
		self.button_cancel.setText(tr("ScrollArea", "Cancel", None, utf8))
		self.button_revert.setText(tr("ScrollArea", "Revert", None, utf8))
		self.button_save.setText(tr("ScrollArea", "Save", None, utf8))
		self.button_close.setText(tr("ScrollArea", "Closex", None, utf8))
		self.button_reply_add.setText(tr("ScrollArea", "Add Reply", None, utf8))
		self.reply_label.setText(tr("ScrollArea", "Reply:", None, utf8))
		self.button_reply_cancel.setText(tr("ScrollArea", "Cancel", None, utf8))
		self.button_reply_save.setText(tr("ScrollArea", "Save", None, utf8))

from qshot.gui.widgets import EntityCombo
from qshot.entities.note.note_widgets import PlainTextEdit, DroppableFrame, ThumbnailButton

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	app.setStyle("Plastique")
	ScrollArea = QtGui.QScrollArea()
	ui = Ui_ScrollArea()
	ui.setupUi(ScrollArea)
	ScrollArea.show()
	sys.exit(app.exec_())

