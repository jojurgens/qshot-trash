
from qshot.qsix import unicode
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
		Form.resize(264, 79)

		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Preferred, QtGui.QSizePolicy.Minimum)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(Form.sizePolicy().hasHeightForWidth())
		Form.setSizePolicy(sizePolicy)
		Form.setStyleSheet(_fromUtf8(""))

		self.verticalLayout = QtGui.QVBoxLayout(Form)
		self.verticalLayout.setMargin(0)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.line = QtGui.QFrame(Form)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))
		self.verticalLayout.addWidget(self.line)

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.f_author = QtGui.QLabel(Form)
		self.f_author.setMaximumSize(QtCore.QSize(16777215, 20))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Segoe UI"))
		font.setPointSize(9)
		font.setBold(True)
		font.setWeight(75)
		self.f_author.setFont(font)
		self.f_author.setStyleSheet(_fromUtf8(""))
		self.f_author.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.f_author.setObjectName(_fromUtf8("f_author"))
		self.horizontalLayout_5.addWidget(self.f_author)

		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_5.addItem(spacerItem)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setSpacing(0)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.label = QtGui.QLabel(Form)
		self.label.setMaximumSize(QtCore.QSize(16777215, 20))
		self.label.setStyleSheet(_fromUtf8(""))
		self.label.setObjectName(_fromUtf8("label"))
		self.horizontalLayout.addWidget(self.label)

		self.f_note_id = QtGui.QLabel(Form)
		self.f_note_id.setMaximumSize(QtCore.QSize(16777215, 20))
		self.f_note_id.setStyleSheet(_fromUtf8(""))
		self.f_note_id.setText(_fromUtf8(""))
		self.f_note_id.setObjectName(_fromUtf8("f_note_id"))
		self.horizontalLayout.addWidget(self.f_note_id)

		self.label_2 = QtGui.QLabel(Form)
		self.label_2.setMaximumSize(QtCore.QSize(16777215, 20))
		self.label_2.setStyleSheet(_fromUtf8(""))
		self.label_2.setObjectName(_fromUtf8("label_2"))
		self.horizontalLayout.addWidget(self.label_2)

		self.f_created_at = QtGui.QLabel(Form)
		self.f_created_at.setMaximumSize(QtCore.QSize(16777215, 20))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Segoe UI"))
		self.f_created_at.setFont(font)
		self.f_created_at.setStyleSheet(_fromUtf8(""))
		self.f_created_at.setObjectName(_fromUtf8("f_created_at"))
		self.horizontalLayout.addWidget(self.f_created_at)

		self.f_id = QtGui.QLabel(Form)
		self.f_id.setMaximumSize(QtCore.QSize(16777215, 20))
		self.f_id.setStyleSheet(_fromUtf8(""))
		self.f_id.setText(_fromUtf8(""))
		self.f_id.setObjectName(_fromUtf8("f_id"))
		self.horizontalLayout.addWidget(self.f_id)
		self.horizontalLayout_5.addLayout(self.horizontalLayout)
		self.verticalLayout.addLayout(self.horizontalLayout_5)

		self.f_content = AutoSizeTextEdit(Form)
		self.f_content.setMaximumSize(QtCore.QSize(16777215, 24))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Segoe UI"))
		font.setPointSize(9)
		self.f_content.setFont(font)
		self.f_content.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_content.setStyleSheet(_fromUtf8(""))
		self.f_content.setFrameShape(QtGui.QFrame.NoFrame)
		self.f_content.setFrameShadow(QtGui.QFrame.Plain)
		self.f_content.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)
		self.f_content.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)
		self.f_content.setReadOnly(True)
		self.f_content.setObjectName(_fromUtf8("f_content"))
		self.verticalLayout.addWidget(self.f_content)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.f_author.setText(_translate("Form", "{author}", None))
		self.label.setText(_translate("Form", "Note id: ", None))
		self.label_2.setText(_translate("Form", "   Reply id: ", None))
		self.f_created_at.setText(_translate("Form", "{date}", None))

from qshot.entities.note.widgets.text import AutoSizeTextEdit

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

