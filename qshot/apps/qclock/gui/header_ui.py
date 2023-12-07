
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
		Form.resize(755, 68)
		Form.setStyleSheet(_fromUtf8(""))

		self.mainLayout = QtGui.QVBoxLayout(Form)
		self.mainLayout.setMargin(0)
		self.mainLayout.setObjectName(_fromUtf8("mainLayout"))

		self.widget = QtGui.QWidget(Form)
		self.widget.setAutoFillBackground(False)
		self.widget.setStyleSheet(_fromUtf8("background-color:#243961"))
		self.widget.setObjectName(_fromUtf8("widget"))

		self.horizontalLayout_3 = QtGui.QHBoxLayout(self.widget)
		self.horizontalLayout_3.setContentsMargins(0, 0, -1, 0)
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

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
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../icons/icons/stupid/clown.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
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

		spacerItem1 = QtGui.QSpacerItem(1, 30, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_7.addItem(spacerItem1)

		self.label = QtGui.QLabel(self.widget)

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Trebuchet MS"))
		font.setPointSize(16)
		font.setBold(True)
		font.setWeight(75)
		self.label.setFont(font)
		self.label.setFocusPolicy(QtCore.Qt.NoFocus)
		self.label.setStyleSheet(_fromUtf8("color: rgb(225, 225, 225)"))
		self.label.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft)
		self.label.setObjectName(_fromUtf8("label"))
		self.verticalLayout_7.addWidget(self.label)

		spacerItem2 = QtGui.QSpacerItem(20, 13, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_7.addItem(spacerItem2)
		self.gkljgkgkhg.addLayout(self.verticalLayout_7)
		self.horizontalLayout_3.addLayout(self.gkljgkgkhg)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		spacerItem3 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem3)

		self.verticalLayout_3 = QtGui.QVBoxLayout()
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		spacerItem4 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_3.addItem(spacerItem4)
		self.horizontalLayout.addLayout(self.verticalLayout_3)

		spacerItem5 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem5)
		self.horizontalLayout_3.addLayout(self.horizontalLayout)

		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setContentsMargins(-1, 9, -1, -1)
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.logButton = QtGui.QPushButton(self.widget)
		self.logButton.setMaximumSize(QtCore.QSize(44, 16777215))
		self.logButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.logButton.setStyleSheet(_fromUtf8("QToolTip {color: black; background-color: rgb(255,255,225)}"))
		self.logButton.setText(_fromUtf8(""))

		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../icons/icons/log.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.logButton.setIcon(icon1)
		self.logButton.setFlat(True)
		self.logButton.setObjectName(_fromUtf8("logButton"))
		self.horizontalLayout_2.addWidget(self.logButton)

		self.helpButton = QtGui.QPushButton(self.widget)
		self.helpButton.setMaximumSize(QtCore.QSize(51, 16777215))
		self.helpButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.helpButton.setStyleSheet(_fromUtf8("QToolTip {color: black; background-color: rgb(255,255,225)}"))
		self.helpButton.setText(_fromUtf8(""))

		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../qshot/resources/icons/icons/kukmerke.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.helpButton.setIcon(icon2)
		self.helpButton.setFlat(True)
		self.helpButton.setObjectName(_fromUtf8("helpButton"))
		self.horizontalLayout_2.addWidget(self.helpButton)

		self.userCombo = SelectUserButton(self.widget)
		self.userCombo.setFocusPolicy(QtCore.Qt.NoFocus)
		self.userCombo.setStyleSheet(_fromUtf8("QToolTip {color: black; background-color: rgb(255,255,225)}"))
		self.userCombo.setObjectName(_fromUtf8("userCombo"))
		self.horizontalLayout_2.addWidget(self.userCombo)

		self.reloadButton = QtGui.QPushButton(self.widget)
		self.reloadButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.reloadButton.setStyleSheet(_fromUtf8("QToolTip {color: black; background-color: rgb(255,255,225)}"))

		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(_fromUtf8(":/icons/actions/reload_blue.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.reloadButton.setIcon(icon3)
		self.reloadButton.setFlat(True)
		self.reloadButton.setObjectName(_fromUtf8("reloadButton"))
		self.horizontalLayout_2.addWidget(self.reloadButton)
		self.verticalLayout_2.addLayout(self.horizontalLayout_2)

		spacerItem6 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem6)
		self.horizontalLayout_3.addLayout(self.verticalLayout_2)
		self.mainLayout.addWidget(self.widget)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.logoButton.setStatusTip(_translate("Form", "Have  you ever tried to eat a clock? It\'s very time consuming!", None))
		self.label.setText(_translate("Form", "QClock", None))
		self.logButton.setToolTip(_translate("Form", "Reload list of hour entries", None))
		self.logButton.setStatusTip(_translate("Form", "Reload list of hour entries", None))
		self.helpButton.setToolTip(_translate("Form", "Reload list of hour entries", None))
		self.helpButton.setStatusTip(_translate("Form", "Reload list of hour entries", None))
		self.reloadButton.setToolTip(_translate("Form", "Reload list of hour entries", None))
		self.reloadButton.setStatusTip(_translate("Form", "Reload list of hour entries", None))
		self.reloadButton.setText(_translate("Form", "Reload", None))

from qshot.gui.widgets.loginWidget import SelectUserButton
import qshot.gui.ui.icons_gui.gui_qrc

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

