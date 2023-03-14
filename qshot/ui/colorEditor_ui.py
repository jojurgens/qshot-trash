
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
		Form.resize(616, 85)

		self.horizontalLayout_2 = QtGui.QHBoxLayout(Form)
		self.horizontalLayout_2.setMargin(0)
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.groupBox = QtGui.QGroupBox(Form)
		self.groupBox.setObjectName(_fromUtf8("groupBox"))

		self.verticalLayout = QtGui.QVBoxLayout(self.groupBox)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.copyButton = QtGui.QPushButton(self.groupBox)
		self.copyButton.setObjectName(_fromUtf8("copyButton"))
		self.verticalLayout.addWidget(self.copyButton)

		self.pasteButton = QtGui.QPushButton(self.groupBox)
		self.pasteButton.setObjectName(_fromUtf8("pasteButton"))
		self.verticalLayout.addWidget(self.pasteButton)
		self.horizontalLayout_2.addWidget(self.groupBox)

		self.groupBox_2 = QtGui.QGroupBox(Form)
		self.groupBox_2.setObjectName(_fromUtf8("groupBox_2"))

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.groupBox_2)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.darkTextRB = QtGui.QRadioButton(self.groupBox_2)
		self.darkTextRB.setChecked(True)
		self.darkTextRB.setObjectName(_fromUtf8("darkTextRB"))
		self.verticalLayout_2.addWidget(self.darkTextRB)

		self.lightTextRB = QtGui.QRadioButton(self.groupBox_2)
		self.lightTextRB.setObjectName(_fromUtf8("lightTextRB"))
		self.verticalLayout_2.addWidget(self.lightTextRB)
		self.horizontalLayout_2.addWidget(self.groupBox_2)

		self.groupBox_3 = QtGui.QGroupBox(Form)
		self.groupBox_3.setEnabled(False)
		self.groupBox_3.setObjectName(_fromUtf8("groupBox_3"))

		self.horizontalLayout = QtGui.QHBoxLayout(self.groupBox_3)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.verticalLayout_3 = QtGui.QVBoxLayout()
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.label = QtGui.QLabel(self.groupBox_3)
		self.label.setObjectName(_fromUtf8("label"))
		self.verticalLayout_3.addWidget(self.label)

		self.label_2 = QtGui.QLabel(self.groupBox_3)
		self.label_2.setObjectName(_fromUtf8("label_2"))
		self.verticalLayout_3.addWidget(self.label_2)
		self.horizontalLayout.addLayout(self.verticalLayout_3)

		self.verticalLayout_4 = QtGui.QVBoxLayout()
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.brigthnessSlider = QtGui.QSlider(self.groupBox_3)
		self.brigthnessSlider.setProperty("value", 50)
		self.brigthnessSlider.setOrientation(QtCore.Qt.Horizontal)
		self.brigthnessSlider.setObjectName(_fromUtf8("brigthnessSlider"))
		self.verticalLayout_4.addWidget(self.brigthnessSlider)

		self.saturationSlider = QtGui.QSlider(self.groupBox_3)
		self.saturationSlider.setProperty("value", 50)
		self.saturationSlider.setOrientation(QtCore.Qt.Horizontal)
		self.saturationSlider.setObjectName(_fromUtf8("saturationSlider"))
		self.verticalLayout_4.addWidget(self.saturationSlider)
		self.horizontalLayout.addLayout(self.verticalLayout_4)
		self.horizontalLayout_2.addWidget(self.groupBox_3)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.groupBox.setTitle(_translate("Form", "Colors", None))
		self.copyButton.setText(_translate("Form", "Copy", None))
		self.pasteButton.setText(_translate("Form", "Paste", None))
		self.groupBox_2.setTitle(_translate("Form", "Text", None))
		self.darkTextRB.setText(_translate("Form", "Dark Text", None))
		self.lightTextRB.setText(_translate("Form", "Light Text", None))
		self.groupBox_3.setTitle(_translate("Form", "Modify All", None))
		self.label.setText(_translate("Form", "Brighness", None))
		self.label_2.setText(_translate("Form", "Saturation", None))


if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

