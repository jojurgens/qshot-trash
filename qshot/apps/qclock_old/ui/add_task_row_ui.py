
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
		Form.resize(549, 182)

		self.verticalLayout_5 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.label = QtGui.QLabel(Form)

		font = QtGui.QFont()
		font.setPointSize(12)
		font.setBold(True)
		font.setWeight(75)
		self.label.setFont(font)
		self.label.setObjectName(_fromUtf8("label"))
		self.verticalLayout_5.addWidget(self.label)

		spacerItem = QtGui.QSpacerItem(40, 5, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.verticalLayout_5.addItem(spacerItem)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.horizontalLayout_3.addItem(spacerItem1)

		self.verticalLayout_4 = QtGui.QVBoxLayout()
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.label_2 = QtGui.QLabel(Form)

		font = QtGui.QFont()
		font.setBold(True)
		font.setWeight(75)
		self.label_2.setFont(font)
		self.label_2.setObjectName(_fromUtf8("label_2"))
		self.verticalLayout.addWidget(self.label_2)

		self.lineEdit_2 = QtGui.QLineEdit(Form)
		self.lineEdit_2.setMaximumSize(QtCore.QSize(100, 16777215))
		self.lineEdit_2.setAutoFillBackground(True)
		self.lineEdit_2.setReadOnly(True)
		self.lineEdit_2.setObjectName(_fromUtf8("lineEdit_2"))
		self.verticalLayout.addWidget(self.lineEdit_2)

		self.lineEdit_3 = QtGui.QLineEdit(Form)
		self.lineEdit_3.setMaximumSize(QtCore.QSize(100, 16777215))
		self.lineEdit_3.setAutoFillBackground(True)
		self.lineEdit_3.setReadOnly(True)
		self.lineEdit_3.setObjectName(_fromUtf8("lineEdit_3"))
		self.verticalLayout.addWidget(self.lineEdit_3)

		self.selectProjectCombo = QtGui.QComboBox(Form)
		self.selectProjectCombo.setMinimumSize(QtCore.QSize(0, 0))
		self.selectProjectCombo.setMaximumSize(QtCore.QSize(100, 16777215))
		self.selectProjectCombo.setObjectName(_fromUtf8("selectProjectCombo"))
		self.selectProjectCombo.addItem(_fromUtf8(""))
		self.selectProjectCombo.setItemText(0, _fromUtf8(""))
		self.selectProjectCombo.addItem(_fromUtf8(""))
		self.selectProjectCombo.addItem(_fromUtf8(""))
		self.selectProjectCombo.addItem(_fromUtf8(""))
		self.selectProjectCombo.addItem(_fromUtf8(""))
		self.selectProjectCombo.addItem(_fromUtf8(""))
		self.verticalLayout.addWidget(self.selectProjectCombo)
		self.horizontalLayout_2.addLayout(self.verticalLayout)

		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.label_3 = QtGui.QLabel(Form)

		font = QtGui.QFont()
		font.setBold(True)
		font.setWeight(75)
		self.label_3.setFont(font)
		self.label_3.setObjectName(_fromUtf8("label_3"))
		self.verticalLayout_2.addWidget(self.label_3)

		self.lineEdit = QtGui.QLineEdit(Form)
		self.lineEdit.setAutoFillBackground(True)
		self.lineEdit.setReadOnly(True)
		self.lineEdit.setObjectName(_fromUtf8("lineEdit"))
		self.verticalLayout_2.addWidget(self.lineEdit)

		self.lineEdit_4 = QtGui.QLineEdit(Form)
		self.lineEdit_4.setAutoFillBackground(True)
		self.lineEdit_4.setReadOnly(True)
		self.lineEdit_4.setObjectName(_fromUtf8("lineEdit_4"))
		self.verticalLayout_2.addWidget(self.lineEdit_4)

		self.SelectTaskCombo = QtGui.QComboBox(Form)
		self.SelectTaskCombo.setMinimumSize(QtCore.QSize(100, 0))
		self.SelectTaskCombo.setObjectName(_fromUtf8("SelectTaskCombo"))
		self.SelectTaskCombo.addItem(_fromUtf8(""))
		self.SelectTaskCombo.setItemText(0, _fromUtf8(""))
		self.verticalLayout_2.addWidget(self.SelectTaskCombo)
		self.horizontalLayout_2.addLayout(self.verticalLayout_2)

		self.verticalLayout_3 = QtGui.QVBoxLayout()
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.label_4 = QtGui.QLabel(Form)

		font = QtGui.QFont()
		font.setBold(True)
		font.setWeight(75)
		self.label_4.setFont(font)
		self.label_4.setObjectName(_fromUtf8("label_4"))
		self.verticalLayout_3.addWidget(self.label_4)

		self.doubleSpinBox = QtGui.QDoubleSpinBox(Form)
		self.doubleSpinBox.setDecimals(1)
		self.doubleSpinBox.setMaximum(24.0)
		self.doubleSpinBox.setProperty("value", 1.5)
		self.doubleSpinBox.setObjectName(_fromUtf8("doubleSpinBox"))
		self.verticalLayout_3.addWidget(self.doubleSpinBox)

		self.doubleSpinBox_2 = QtGui.QDoubleSpinBox(Form)
		self.doubleSpinBox_2.setDecimals(1)
		self.doubleSpinBox_2.setMaximum(24.0)
		self.doubleSpinBox_2.setProperty("value", 2.3)
		self.doubleSpinBox_2.setObjectName(_fromUtf8("doubleSpinBox_2"))
		self.verticalLayout_3.addWidget(self.doubleSpinBox_2)

		self.pushButton = QtGui.QPushButton(Form)
		self.pushButton.setMaximumSize(QtCore.QSize(50, 16777215))
		self.pushButton.setObjectName(_fromUtf8("pushButton"))
		self.verticalLayout_3.addWidget(self.pushButton)
		self.horizontalLayout_2.addLayout(self.verticalLayout_3)
		self.verticalLayout_4.addLayout(self.horizontalLayout_2)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))
		self.verticalLayout_4.addLayout(self.horizontalLayout)
		self.horizontalLayout_3.addLayout(self.verticalLayout_4)
		self.verticalLayout_5.addLayout(self.horizontalLayout_3)

		spacerItem2 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_5.addItem(spacerItem2)

		spacerItem3 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_5.addItem(spacerItem3)

		spacerItem4 = QtGui.QSpacerItem(20, 1, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_5.addItem(spacerItem4)
		self.label.raise_()
		self.pushButton.raise_()

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.label.setText(_translate("Form", "Other Tasks", None))
		self.label_2.setText(_translate("Form", "Project", None))
		self.lineEdit_2.setText(_translate("Form", "Helt Super", None))
		self.lineEdit_3.setText(_translate("Form", "Helt Super", None))
		self.selectProjectCombo.setItemText(1, _translate("Form", "Kardemommeby", None))
		self.selectProjectCombo.setItemText(2, _translate("Form", "Helt Super", None))
		self.selectProjectCombo.setItemText(3, _translate("Form", "Accelerator", None))
		self.selectProjectCombo.setItemText(4, _translate("Form", "Commercial 1", None))
		self.selectProjectCombo.setItemText(5, _translate("Form", "Commercial 2", None))
		self.label_3.setText(_translate("Form", "Task", None))
		self.lineEdit.setText(_translate("Form", "Pre-Prod: Asset R&D", None))
		self.lineEdit_4.setText(_translate("Form", "Pre-Prod: Storyboard/Animatic", None))
		self.label_4.setText(_translate("Form", "Hours", None))
		self.pushButton.setText(_translate("Form", "Add", None))


if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

