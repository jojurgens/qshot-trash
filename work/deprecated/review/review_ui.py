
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
		Form.resize(908, 872)

		self.mainLayout = QtGui.QVBoxLayout(Form)
		self.mainLayout.setMargin(0)
		self.mainLayout.setObjectName(_fromUtf8("mainLayout"))

		self.placeHolderButton = QtGui.QPushButton(Form)
		self.placeHolderButton.setMinimumSize(QtCore.QSize(890, 536))
		self.placeHolderButton.setText(_fromUtf8(""))

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../Users/jo/Documents/ShareX/Screenshots/2021-09/2021-09-19_23.35.29-rv.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.placeHolderButton.setIcon(icon)
		self.placeHolderButton.setIconSize(QtCore.QSize(890, 536))
		self.placeHolderButton.setFlat(True)
		self.placeHolderButton.setObjectName(_fromUtf8("placeHolderButton"))
		self.mainLayout.addWidget(self.placeHolderButton)

		self.widget = QtGui.QWidget(Form)
		self.widget.setMinimumSize(QtCore.QSize(0, 70))
		self.widget.setMaximumSize(QtCore.QSize(16777215, 70))
		self.widget.setObjectName(_fromUtf8("widget"))

		self.horizontalLayout_4 = QtGui.QHBoxLayout(self.widget)
		self.horizontalLayout_4.setMargin(0)
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.label = QtGui.QLabel(self.widget)

		font = QtGui.QFont()
		font.setPointSize(14)
		font.setBold(True)
		font.setWeight(75)
		self.label.setFont(font)
		self.label.setObjectName(_fromUtf8("label"))
		self.horizontalLayout.addWidget(self.label)

		self.label_2 = QtGui.QLabel(self.widget)

		font = QtGui.QFont()
		font.setPointSize(10)
		self.label_2.setFont(font)
		self.label_2.setObjectName(_fromUtf8("label_2"))
		self.horizontalLayout.addWidget(self.label_2)

		self.label_3 = QtGui.QLabel(self.widget)

		font = QtGui.QFont()
		font.setPointSize(10)
		self.label_3.setFont(font)
		self.label_3.setObjectName(_fromUtf8("label_3"))
		self.horizontalLayout.addWidget(self.label_3)
		self.verticalLayout.addLayout(self.horizontalLayout)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.label_6 = QtGui.QLabel(self.widget)

		font = QtGui.QFont()
		font.setPointSize(10)
		self.label_6.setFont(font)
		self.label_6.setObjectName(_fromUtf8("label_6"))
		self.horizontalLayout_2.addWidget(self.label_6)

		self.comboBox_3 = QtGui.QComboBox(self.widget)
		self.comboBox_3.setObjectName(_fromUtf8("comboBox_3"))

		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8(":/status_shotgun/apr")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.comboBox_3.addItem(icon1, _fromUtf8(""))
		self.horizontalLayout_2.addWidget(self.comboBox_3)

		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem)

		self.label_5 = QtGui.QLabel(self.widget)

		font = QtGui.QFont()
		font.setPointSize(10)
		self.label_5.setFont(font)
		self.label_5.setObjectName(_fromUtf8("label_5"))
		self.horizontalLayout_2.addWidget(self.label_5)

		self.comboBox = QtGui.QComboBox(self.widget)
		self.comboBox.setObjectName(_fromUtf8("comboBox"))
		self.comboBox.addItem(_fromUtf8(""))
		self.horizontalLayout_2.addWidget(self.comboBox)

		self.comboBox_2 = QtGui.QComboBox(self.widget)
		self.comboBox_2.setObjectName(_fromUtf8("comboBox_2"))

		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(_fromUtf8(":/status/ip")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.comboBox_2.addItem(icon2, _fromUtf8(""))
		self.horizontalLayout_2.addWidget(self.comboBox_2)
		self.verticalLayout.addLayout(self.horizontalLayout_2)
		self.horizontalLayout_4.addLayout(self.verticalLayout)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.plainTextEdit = QtGui.QPlainTextEdit(self.widget)
		self.plainTextEdit.setObjectName(_fromUtf8("plainTextEdit"))
		self.horizontalLayout_3.addWidget(self.plainTextEdit)

		self.verticalLayout_3 = QtGui.QVBoxLayout()
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.label_4 = QtGui.QLabel(self.widget)
		self.label_4.setObjectName(_fromUtf8("label_4"))
		self.verticalLayout_3.addWidget(self.label_4)

		self.radioButton = QtGui.QRadioButton(self.widget)
		self.radioButton.setChecked(True)
		self.radioButton.setObjectName(_fromUtf8("radioButton"))
		self.verticalLayout_3.addWidget(self.radioButton)

		self.radioButton_2 = QtGui.QRadioButton(self.widget)
		self.radioButton_2.setObjectName(_fromUtf8("radioButton_2"))
		self.verticalLayout_3.addWidget(self.radioButton_2)
		self.horizontalLayout_3.addLayout(self.verticalLayout_3)
		self.horizontalLayout_4.addLayout(self.horizontalLayout_3)
		self.mainLayout.addWidget(self.widget)

		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.mainLayout.addItem(spacerItem1)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.label.setText(_translate("Form", "q001.0_s003.1", None))
		self.label_2.setText(_translate("Form", "anim", None))
		self.label_3.setText(_translate("Form", "Rendered Aug 37 (2 months ago)", None))
		self.label_6.setText(_translate("Form", "Version Status", None))
		self.comboBox_3.setItemText(0, _translate("Form", "Approved", None))
		self.label_5.setText(_translate("Form", "Anim Task:", None))
		self.comboBox.setItemText(0, _translate("Form", "Billy Balle", None))
		self.comboBox_2.setItemText(0, _translate("Form", "In Progress", None))
		self.label_4.setText(_translate("Form", "Add Comment", None))
		self.radioButton.setText(_translate("Form", "General", None))
		self.radioButton_2.setText(_translate("Form", "Current Frame", None))

import qshot.gui.ui.icons.qrc

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

