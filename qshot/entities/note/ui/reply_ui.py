
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_Form(object):
	def setupUi(self, Form):
		Form.setObjectName(_fromUtf8("Form"))

		Form.resize(399, 158)
		self.verticalLayout = QtGui.QVBoxLayout(Form)
		self.verticalLayout.setSpacing(0)
		self.verticalLayout.setMargin(0)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setSpacing(0)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.f_author = QtGui.QLabel(Form)
		self.f_author.setMaximumSize(QtCore.QSize(16777215, 16777215))
		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Segoe UI"))
		font.setPointSize(9)
		font.setWeight(75)
		font.setBold(True)
		self.f_author.setFont(font)
		self.f_author.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.f_author.setObjectName(_fromUtf8("f_author"))

		self.horizontalLayout_5.addWidget(self.f_author)
		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_5.addItem(spacerItem)
		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setSpacing(0)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.label = QtGui.QLabel(Form)
		self.label.setStyleSheet(_fromUtf8("color: grey"))
		self.label.setObjectName(_fromUtf8("label"))

		self.horizontalLayout.addWidget(self.label)
		self.f_note_id = QtGui.QLabel(Form)
		self.f_note_id.setStyleSheet(_fromUtf8("color: grey"))
		self.f_note_id.setText(_fromUtf8(""))
		self.f_note_id.setObjectName(_fromUtf8("f_note_id"))

		self.horizontalLayout.addWidget(self.f_note_id)
		self.label_2 = QtGui.QLabel(Form)
		self.label_2.setStyleSheet(_fromUtf8("color: grey"))
		self.label_2.setObjectName(_fromUtf8("label_2"))

		self.horizontalLayout.addWidget(self.label_2)
		self.f_created_at = QtGui.QLabel(Form)
		self.f_created_at.setMaximumSize(QtCore.QSize(16777215, 16777215))
		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Segoe UI"))
		self.f_created_at.setFont(font)
		self.f_created_at.setObjectName(_fromUtf8("f_created_at"))

		self.horizontalLayout.addWidget(self.f_created_at)
		self.f_id = QtGui.QLabel(Form)
		self.f_id.setStyleSheet(_fromUtf8("color: grey"))
		self.f_id.setText(_fromUtf8(""))
		self.f_id.setObjectName(_fromUtf8("f_id"))

		self.horizontalLayout.addWidget(self.f_id)
		self.horizontalLayout_5.addLayout(self.horizontalLayout)
		self.verticalLayout_2.addLayout(self.horizontalLayout_5)
		self.frame = QtGui.QFrame(Form)
		self.frame.setMinimumSize(QtCore.QSize(0, 1))
		self.frame.setMaximumSize(QtCore.QSize(16777215, 1))
		self.frame.setStyleSheet(_fromUtf8("background-color: rgb(50,50,50);"))
		self.frame.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame.setFrameShadow(QtGui.QFrame.Raised)
		self.frame.setObjectName(_fromUtf8("frame"))

		self.verticalLayout_2.addWidget(self.frame)
		self.horizontalLayout_7 = QtGui.QHBoxLayout()
		self.horizontalLayout_7.setObjectName(_fromUtf8("horizontalLayout_7"))

		spacerItem1 = QtGui.QSpacerItem(20, 20, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_7.addItem(spacerItem1)
		self.f_content = PlainTextEdit(Form)
		self.f_content.setMaximumSize(QtCore.QSize(16777215, 24))
		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Segoe UI"))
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
		self.f_content.setObjectName(_fromUtf8("f_content"))

		self.horizontalLayout_7.addWidget(self.f_content)
		self.verticalLayout_2.addLayout(self.horizontalLayout_7)
		self.verticalLayout.addLayout(self.verticalLayout_2)
		spacerItem2 = QtGui.QSpacerItem(20, 76, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem2)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(QtGui.QApplication.translate("Form", "Form", None, QtGui.QApplication.UnicodeUTF8))
		self.f_author.setText(QtGui.QApplication.translate("Form", "{author}", None, QtGui.QApplication.UnicodeUTF8))
		self.label.setText(QtGui.QApplication.translate("Form", "Note id: ", None, QtGui.QApplication.UnicodeUTF8))
		self.label_2.setText(QtGui.QApplication.translate("Form", "   Reply id: ", None, QtGui.QApplication.UnicodeUTF8))
		self.f_created_at.setText(QtGui.QApplication.translate("Form", "{date}", None, QtGui.QApplication.UnicodeUTF8))
		self.f_content.setPlainText(QtGui.QApplication.translate("Form", "{content}\n"
"a\n"
"b\n"
"c", None, QtGui.QApplication.UnicodeUTF8))

from qshot.entities.note.note_widgets import PlainTextEdit

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

