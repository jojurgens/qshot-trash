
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
		Form.resize(755, 96)
		Form.setStyleSheet(_fromUtf8("background-color:rgb(40,40,40)"))

		self.verticalLayout_2 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_2.setMargin(0)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.widget = QtGui.QWidget(Form)
		self.widget.setObjectName(_fromUtf8("widget"))

		self.horizontalLayout = QtGui.QHBoxLayout(self.widget)
		self.horizontalLayout.setMargin(0)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setSpacing(12)
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setContentsMargins(9, 9, -1, -1)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.logoButton = QtGui.QPushButton(self.widget)
		self.logoButton.setMinimumSize(QtCore.QSize(50, 50))
		self.logoButton.setMaximumSize(QtCore.QSize(41, 41))
		self.logoButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.logoButton.setText(_fromUtf8(""))

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../icons/icons/clocks/pngaaa.com-329592.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.logoButton.setIcon(icon)
		self.logoButton.setIconSize(QtCore.QSize(50, 50))
		self.logoButton.setFlat(True)
		self.logoButton.setObjectName(_fromUtf8("logoButton"))
		self.verticalLayout.addWidget(self.logoButton)

		spacerItem = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem)
		self.horizontalLayout_3.addLayout(self.verticalLayout)

		self.verticalLayout_7 = QtGui.QVBoxLayout()
		self.verticalLayout_7.setSpacing(0)
		self.verticalLayout_7.setObjectName(_fromUtf8("verticalLayout_7"))

		spacerItem1 = QtGui.QSpacerItem(20, 26, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_7.addItem(spacerItem1)

		self.l_qlaunch = QtGui.QLabel(self.widget)

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Trebuchet MS"))
		font.setPointSize(16)
		font.setBold(True)
		font.setWeight(75)
		self.l_qlaunch.setFont(font)
		self.l_qlaunch.setStyleSheet(_fromUtf8("color: rgb(225, 225, 225)"))
		self.l_qlaunch.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft)
		self.l_qlaunch.setObjectName(_fromUtf8("l_qlaunch"))
		self.verticalLayout_7.addWidget(self.l_qlaunch)

		spacerItem2 = QtGui.QSpacerItem(20, 13, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_7.addItem(spacerItem2)
		self.horizontalLayout_3.addLayout(self.verticalLayout_7)
		self.horizontalLayout.addLayout(self.horizontalLayout_3)

		spacerItem3 = QtGui.QSpacerItem(587, 24, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem3)

		self.verticalLayout_22 = QtGui.QVBoxLayout()
		self.verticalLayout_22.setSpacing(0)
		self.verticalLayout_22.setObjectName(_fromUtf8("verticalLayout_22"))

		self.b_tearoff = QtGui.QPushButton(self.widget)
		self.b_tearoff.setMaximumSize(QtCore.QSize(20, 20))
		self.b_tearoff.setText(_fromUtf8(""))

		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8(PACKAGE_ROOT+"/icons/gui/open_in_new_window.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_tearoff.setIcon(icon1)
		self.b_tearoff.setIconSize(QtCore.QSize(20, 20))
		self.b_tearoff.setFlat(True)
		self.b_tearoff.setObjectName(_fromUtf8("b_tearoff"))
		self.verticalLayout_22.addWidget(self.b_tearoff)

		spacerItem4 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.verticalLayout_22.addItem(spacerItem4)
		self.horizontalLayout.addLayout(self.verticalLayout_22)

		self.verticalLayout_10 = QtGui.QVBoxLayout()
		self.verticalLayout_10.setContentsMargins(-1, -1, 9, -1)
		self.verticalLayout_10.setSpacing(0)
		self.verticalLayout_10.setObjectName(_fromUtf8("verticalLayout_10"))

		self.b_close = QtGui.QPushButton(self.widget)
		self.b_close.setMaximumSize(QtCore.QSize(20, 20))
		self.b_close.setText(_fromUtf8(""))

		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(_fromUtf8(PACKAGE_ROOT+"/icons/gui/circle_close.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_close.setIcon(icon2)
		self.b_close.setIconSize(QtCore.QSize(20, 20))
		self.b_close.setFlat(True)
		self.b_close.setObjectName(_fromUtf8("b_close"))
		self.verticalLayout_10.addWidget(self.b_close)

		spacerItem5 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.verticalLayout_10.addItem(spacerItem5)
		self.horizontalLayout.addLayout(self.verticalLayout_10)
		self.verticalLayout_2.addWidget(self.widget)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.l_qlaunch.setText(_translate("Form", "TripleQ", None))


if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

