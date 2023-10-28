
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
		Form.setWindowModality(QtCore.Qt.ApplicationModal)
		Form.resize(543, 350)

		self.verticalLayout_2 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.unicorn = QtGui.QLabel(Form)
		self.unicorn.setText(_fromUtf8(""))
		self.unicorn.setPixmap(QtGui.QPixmap(_fromUtf8("../../icons/rails_unicorn.png")))
		self.unicorn.setObjectName(_fromUtf8("unicorn"))
		self.verticalLayout.addWidget(self.unicorn)

		spacerItem = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem)
		self.horizontalLayout_2.addLayout(self.verticalLayout)

		self.plainTextEdit = QtGui.QPlainTextEdit(Form)
		self.plainTextEdit.setFrameShape(QtGui.QFrame.NoFrame)
		self.plainTextEdit.setReadOnly(True)
		self.plainTextEdit.setObjectName(_fromUtf8("plainTextEdit"))
		self.horizontalLayout_2.addWidget(self.plainTextEdit)
		self.verticalLayout_2.addLayout(self.horizontalLayout_2)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		spacerItem1 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem1)

		self.okButton = QtGui.QPushButton(Form)
		self.okButton.setObjectName(_fromUtf8("okButton"))
		self.horizontalLayout.addWidget(self.okButton)
		self.verticalLayout_2.addLayout(self.horizontalLayout)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Message", None))
		self.okButton.setText(_translate("Form", "Ok", None))


if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

