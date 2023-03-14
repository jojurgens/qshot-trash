
from qshot.qsix import unicode
from qshot import PACKAGE_ROOT
from qshot.qt import QtCore, QtGui
from qshot.qsix import unicode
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
		Form.resize(399, 50)

		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Preferred, QtGui.QSizePolicy.Minimum)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(Form.sizePolicy().hasHeightForWidth())
		Form.setSizePolicy(sizePolicy)

		self.widget = QtGui.QWidget(Form)
		self.widget.setObjectName(_fromUtf8("widget"))

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.widget)
		self.verticalLayout_2.setSpacing(0)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.f_author = QtGui.QLabel(self.widget)
		self.f_author.setMaximumSize(QtCore.QSize(16777215, 16777215))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Segoe UI"))
		font.setPointSize(9)
		font.setBold(True)
		font.setWeight(75)
		self.f_author.setFont(font)
		self.f_author.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.f_author.setObjectName(_fromUtf8("f_author"))
		self.horizontalLayout_5.addWidget(self.f_author)

		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_5.addItem(spacerItem)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setSpacing(0)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.label = QtGui.QLabel(self.widget)
		self.label.setStyleSheet(_fromUtf8("color: grey"))
		self.label.setObjectName(_fromUtf8("label"))
		self.horizontalLayout.addWidget(self.label)

		self.f_note_id = QtGui.QLabel(self.widget)
		self.f_note_id.setStyleSheet(_fromUtf8("color: grey"))
		self.f_note_id.setText(_fromUtf8(""))
		self.f_note_id.setObjectName(_fromUtf8("f_note_id"))
		self.horizontalLayout.addWidget(self.f_note_id)

		self.label_2 = QtGui.QLabel(self.widget)
		self.label_2.setStyleSheet(_fromUtf8("color: grey"))
		self.label_2.setObjectName(_fromUtf8("label_2"))
		self.horizontalLayout.addWidget(self.label_2)

		self.f_created_at = QtGui.QLabel(self.widget)
		self.f_created_at.setMaximumSize(QtCore.QSize(16777215, 16777215))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Segoe UI"))
		self.f_created_at.setFont(font)
		self.f_created_at.setObjectName(_fromUtf8("f_created_at"))
		self.horizontalLayout.addWidget(self.f_created_at)

		self.f_id = QtGui.QLabel(self.widget)
		self.f_id.setStyleSheet(_fromUtf8("color: grey"))
		self.f_id.setText(_fromUtf8(""))
		self.f_id.setObjectName(_fromUtf8("f_id"))
		self.horizontalLayout.addWidget(self.f_id)
		self.horizontalLayout_5.addLayout(self.horizontalLayout)
		self.verticalLayout_2.addLayout(self.horizontalLayout_5)

		self.horizontalLayout_7 = QtGui.QHBoxLayout()
		self.horizontalLayout_7.setObjectName(_fromUtf8("horizontalLayout_7"))

		self.f_content = AutoSizeTextEdit(self.widget)
		self.f_content.setMaximumSize(QtCore.QSize(16777215, 24))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Segoe UI"))
		font.setPointSize(9)
		self.f_content.setFont(font)
		self.f_content.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_content.setFrameShape(QtGui.QFrame.NoFrame)
		self.f_content.setFrameShadow(QtGui.QFrame.Plain)
		self.f_content.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.f_content.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.f_content.setReadOnly(True)
		self.f_content.setObjectName(_fromUtf8("f_content"))
		self.horizontalLayout_7.addWidget(self.f_content)
		self.verticalLayout_2.addLayout(self.horizontalLayout_7)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.f_author.setToolTip(_translate("Form", "shit in your head", None))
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

