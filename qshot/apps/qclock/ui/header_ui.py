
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
		Form.setStyleSheet(_fromUtf8(""))

		self.mainLayout = QtGui.QVBoxLayout(Form)
		self.mainLayout.setMargin(0)
		self.mainLayout.setObjectName(_fromUtf8("mainLayout"))

		self.widget = QtGui.QWidget(Form)
		self.widget.setStyleSheet(_fromUtf8("background-color:#243961"))
		self.widget.setObjectName(_fromUtf8("widget"))

		self.horizontalLayout = QtGui.QHBoxLayout(self.widget)
		self.horizontalLayout.setMargin(0)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.gkljgkgkhg = QtGui.QHBoxLayout()
		self.gkljgkgkhg.setSpacing(12)
		self.gkljgkgkhg.setObjectName(_fromUtf8("gkljgkgkhg"))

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
		self.gkljgkgkhg.addLayout(self.verticalLayout)

		self.verticalLayout_7 = QtGui.QVBoxLayout()
		self.verticalLayout_7.setSpacing(0)
		self.verticalLayout_7.setObjectName(_fromUtf8("verticalLayout_7"))

		spacerItem1 = QtGui.QSpacerItem(20, 26, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_7.addItem(spacerItem1)

		self.label = QtGui.QLabel(self.widget)

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Trebuchet MS"))
		font.setPointSize(16)
		font.setBold(True)
		font.setWeight(75)
		self.label.setFont(font)
		self.label.setStyleSheet(_fromUtf8("color: rgb(225, 225, 225)"))
		self.label.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft)
		self.label.setObjectName(_fromUtf8("label"))
		self.verticalLayout_7.addWidget(self.label)

		spacerItem2 = QtGui.QSpacerItem(20, 13, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_7.addItem(spacerItem2)
		self.gkljgkgkhg.addLayout(self.verticalLayout_7)
		self.horizontalLayout.addLayout(self.gkljgkgkhg)

		spacerItem3 = QtGui.QSpacerItem(587, 24, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem3)

		self.topRightLayout1 = QtGui.QVBoxLayout()
		self.topRightLayout1.setSpacing(0)
		self.topRightLayout1.setObjectName(_fromUtf8("topRightLayout1"))

		self.dateEdit = QtGui.QDateEdit(self.widget)
		self.dateEdit.setCurrentSection(QtGui.QDateTimeEdit.DaySection)
		self.dateEdit.setCalendarPopup(True)
		self.dateEdit.setObjectName(_fromUtf8("dateEdit"))
		self.topRightLayout1.addWidget(self.dateEdit)

		spacerItem4 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.topRightLayout1.addItem(spacerItem4)
		self.horizontalLayout.addLayout(self.topRightLayout1)

		self.topRightLayout2 = QtGui.QVBoxLayout()
		self.topRightLayout2.setContentsMargins(-1, -1, 9, -1)
		self.topRightLayout2.setSpacing(0)
		self.topRightLayout2.setObjectName(_fromUtf8("topRightLayout2"))

		self.userCombo = SelectUserButton(self.widget)
		self.userCombo.setObjectName(_fromUtf8("userCombo"))
		self.topRightLayout2.addWidget(self.userCombo)

		spacerItem5 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.topRightLayout2.addItem(spacerItem5)
		self.horizontalLayout.addLayout(self.topRightLayout2)
		self.mainLayout.addWidget(self.widget)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.label.setText(_translate("Form", "QClock", None))

from qshot.gui.widgets.loginWidget import SelectUserButton

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

