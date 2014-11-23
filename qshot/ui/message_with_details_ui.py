
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_Form(object):
	def setupUi(self, Form):
		Form.setObjectName(_fromUtf8("Form"))

		Form.setWindowModality(QtCore.Qt.ApplicationModal)
		Form.resize(472, 180)
		self.verticalLayout = QtGui.QVBoxLayout(Form)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.unicorn = QtGui.QLabel(Form)
		self.unicorn.setText(_fromUtf8(""))
		self.unicorn.setPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/rails_unicorn.png")))
		self.unicorn.setObjectName(_fromUtf8("unicorn"))

		self.horizontalLayout_4.addWidget(self.unicorn)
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
		self.plainTextEdit.setFocusPolicy(QtCore.Qt.NoFocus)
		self.plainTextEdit.setReadOnly(True)
		self.plainTextEdit.setObjectName(_fromUtf8("plainTextEdit"))

		self.verticalLayout_2.addWidget(self.plainTextEdit)
		self.message2 = QtGui.QLabel(Form)
		font = QtGui.QFont()
		font.setPointSize(10)
		self.message2.setFont(font)
		self.message2.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.message2.setWordWrap(True)
		self.message2.setOpenExternalLinks(True)
		self.message2.setObjectName(_fromUtf8("message2"))

		self.verticalLayout_2.addWidget(self.message2)
		self.horizontalLayout_4.addLayout(self.verticalLayout_2)
		self.verticalLayout.addLayout(self.horizontalLayout_4)
		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.buttonArea = QtGui.QWidget(Form)
		self.buttonArea.setMinimumSize(QtCore.QSize(30, 0))
		self.buttonArea.setObjectName(_fromUtf8("buttonArea"))

		self.horizontalLayout_3 = QtGui.QHBoxLayout(self.buttonArea)
		self.horizontalLayout_3.setMargin(0)
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.showDetails = QtGui.QCheckBox(self.buttonArea)
		self.showDetails.setObjectName(_fromUtf8("showDetails"))

		self.horizontalLayout_3.addWidget(self.showDetails)
		spacerItem = QtGui.QSpacerItem(269, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_3.addItem(spacerItem)
		self.buttonBox = QtGui.QDialogButtonBox(self.buttonArea)
		self.buttonBox.setMaximumSize(QtCore.QSize(156, 16777215))
		self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.NoButton)
		self.buttonBox.setObjectName(_fromUtf8("buttonBox"))

		self.horizontalLayout_3.addWidget(self.buttonBox)
		self.horizontalLayout.addWidget(self.buttonArea)
		self.verticalLayout.addLayout(self.horizontalLayout)

		self.retranslateUi(Form)
		QtCore.QObject.connect(self.showDetails, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.plainTextEdit.setVisible)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(QtGui.QApplication.translate("Form", "No no, Bobby", None, QtGui.QApplication.UnicodeUTF8))
		self.message.setText(QtGui.QApplication.translate("Form", "x", None, QtGui.QApplication.UnicodeUTF8))
		self.plainTextEdit.setPlainText(QtGui.QApplication.translate("Form", "sdadfaf", None, QtGui.QApplication.UnicodeUTF8))
		self.message2.setText(QtGui.QApplication.translate("Form", "x", None, QtGui.QApplication.UnicodeUTF8))
		self.showDetails.setText(QtGui.QApplication.translate("Form", "Show Details", None, QtGui.QApplication.UnicodeUTF8))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

