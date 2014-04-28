# -*- coding: utf-8 -*-

# Form implementation generated from reading ui file 'reply.ui'
#
# Created: Wed Oct 30 16:20:17 2013
#      by: PyQt4 UI code generator 4.8.3
#
# WARNING! All changes made in this file will be lost!

from qshot.qt import QtCore, QtGui

try:
	utf = QtCore.QString.fromUtf8
except AttributeError:
	utf = lambda s: s

tr = QtGui.QApplication.translate
utf8 = QtGui.QApplication.UnicodeUTF8


class Ui_Form(object):
	def setupUi(self, Form):
		#Form.resize(399, 60)

		self.verticalLayout = QtGui.QVBoxLayout(Form)
		self.verticalLayout.setSpacing(0)
		self.verticalLayout.setMargin(0)

		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setSpacing(0)

		self.horizontalLayout_5 = QtGui.QHBoxLayout()

		self.f_author = QtGui.QLabel(Form)
		self.f_author.setMaximumSize(QtCore.QSize(16777215, 16777215))

		font = QtGui.QFont()
		font.setFamily(utf("Segoe UI"))
		font.setPointSize(9)
		font.setWeight(75)
		font.setBold(True)
		self.f_author.setFont(font)
		self.f_author.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.horizontalLayout_5.addWidget(self.f_author)

		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_5.addItem(spacerItem)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setSpacing(0)

		self.label = QtGui.QLabel(Form)
		self.label.setStyleSheet(utf("color: grey"))
		self.horizontalLayout.addWidget(self.label)

		self.f_note_id = QtGui.QLabel(Form)
		self.f_note_id.setStyleSheet(utf("color: grey"))
		self.f_note_id.setText(utf(""))
		self.horizontalLayout.addWidget(self.f_note_id)

		self.label_2 = QtGui.QLabel(Form)
		self.label_2.setStyleSheet(utf("color: grey"))
		self.horizontalLayout.addWidget(self.label_2)

		self.f_created_at = QtGui.QLabel(Form)
		self.f_created_at.setMaximumSize(QtCore.QSize(16777215, 16777215))

		font = QtGui.QFont()
		font.setFamily(utf("Segoe UI"))
		self.f_created_at.setFont(font)
		self.horizontalLayout.addWidget(self.f_created_at)

		self.f_id = QtGui.QLabel(Form)
		self.f_id.setStyleSheet(utf("color: grey"))
		self.f_id.setText(utf(""))
		self.horizontalLayout.addWidget(self.f_id)
		self.horizontalLayout_5.addLayout(self.horizontalLayout)
		self.verticalLayout_2.addLayout(self.horizontalLayout_5)

		self.frame = QtGui.QFrame(Form)
		self.frame.setMinimumSize(QtCore.QSize(0, 1))
		self.frame.setMaximumSize(QtCore.QSize(16777215, 1))
		self.frame.setStyleSheet(utf("background-color: rgb(50,50,50);"))
		self.frame.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame.setFrameShadow(QtGui.QFrame.Raised)
		self.verticalLayout_2.addWidget(self.frame)

		self.horizontalLayout_7 = QtGui.QHBoxLayout()

		spacerItem1 = QtGui.QSpacerItem(20, 20, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_7.addItem(spacerItem1)
		self.f_content = PlainTextEdit(Form)
		self.f_content.setMaximumSize(QtCore.QSize(16777215, 24))

		font = QtGui.QFont()
		font.setFamily(utf("Segoe UI"))
		font.setPointSize(9)
		self.f_content.setFont(font)
		self.f_content.setFrameShape(QtGui.QFrame.NoFrame)
		self.f_content.setFrameShadow(QtGui.QFrame.Plain)
		self.f_content.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.f_content.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.f_content.setTabChangesFocus(True)
		self.f_content.setReadOnly(False)
		self.f_content.setTabStopWidth(30)
		self.f_content.setBackgroundVisible(False)
		self.horizontalLayout_7.addWidget(self.f_content)
		self.verticalLayout_2.addLayout(self.horizontalLayout_7)
		self.verticalLayout.addLayout(self.verticalLayout_2)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(tr("Form", "Form", None, utf8))
		self.f_author.setText(tr("Form", "{author}", None, utf8))
		self.label.setText(tr("Form", "Note id: ", None, utf8))
		self.label_2.setText(tr("Form", "   Reply id: ", None, utf8))
		self.f_created_at.setText(tr("Form", "{date}", None, utf8))
		self.f_content.setPlainText(tr("Form", "{content}\n"
"a\n"
"b\n"
"c", None, utf8))

from qshot.entities.note.note_widgets import PlainTextEdit

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	app.setStyle("Plastique")
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

