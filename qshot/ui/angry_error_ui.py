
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

		Form.setWindowModality(QtCore.Qt.ApplicationModal)
		Form.resize(448, 435)
		self.verticalLayout_3 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.unicorn = QtGui.QLabel(Form)
		self.unicorn.setText(_fromUtf8(""))
		self.unicorn.setPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/rails_unicorn.png")))
		self.unicorn.setObjectName(_fromUtf8("unicorn"))

		self.verticalLayout.addWidget(self.unicorn)
		spacerItem = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem)
		self.horizontalLayout_2.addLayout(self.verticalLayout)
		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.message = QtGui.QLabel(Form)
		font = QtGui.QFont()
		font.setPointSize(10)
		self.message.setFont(font)
		self.message.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.message.setWordWrap(True)
		self.message.setOpenExternalLinks(True)
		self.message.setObjectName(_fromUtf8("message"))

		self.verticalLayout_2.addWidget(self.message)
		self.plainTextEdit = QtGui.QPlainTextEdit(Form)
		self.plainTextEdit.setObjectName(_fromUtf8("plainTextEdit"))

		self.verticalLayout_2.addWidget(self.plainTextEdit)
		self.horizontalLayout_2.addLayout(self.verticalLayout_2)
		self.verticalLayout_3.addLayout(self.horizontalLayout_2)
		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.buttonArea = QtGui.QWidget(Form)
		self.buttonArea.setMinimumSize(QtCore.QSize(30, 0))
		self.buttonArea.setObjectName(_fromUtf8("buttonArea"))

		self.horizontalLayout_3 = QtGui.QHBoxLayout(self.buttonArea)
		self.horizontalLayout_3.setMargin(0)
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		spacerItem1 = QtGui.QSpacerItem(269, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_3.addItem(spacerItem1)
		self.buttonBox = QtGui.QDialogButtonBox(self.buttonArea)
		self.buttonBox.setMaximumSize(QtCore.QSize(156, 16777215))
		self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.NoButton)
		self.buttonBox.setObjectName(_fromUtf8("buttonBox"))

		self.horizontalLayout_3.addWidget(self.buttonBox)
		self.horizontalLayout.addWidget(self.buttonArea)
		self.verticalLayout_3.addLayout(self.horizontalLayout)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "No no, Bobby", None))
		self.message.setText(_translate("Form", "x", None))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

