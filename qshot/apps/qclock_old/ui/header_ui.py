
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
		Form.resize(755, 92)
		Form.setStyleSheet(_fromUtf8(""))

		self.mainLayout = QtGui.QVBoxLayout(Form)
		self.mainLayout.setMargin(0)
		self.mainLayout.setObjectName(_fromUtf8("mainLayout"))

		self.widget = QtGui.QWidget(Form)
		self.widget.setStyleSheet(_fromUtf8("background-color:#243961"))
		self.widget.setObjectName(_fromUtf8("widget"))

		self.horizontalLayout_3 = QtGui.QHBoxLayout(self.widget)
		self.horizontalLayout_3.setContentsMargins(0, 0, -1, -1)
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
		self.label.setFocusPolicy(QtCore.Qt.NoFocus)
		self.label.setStyleSheet(_fromUtf8("color: rgb(225, 225, 225)"))
		self.label.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft)
		self.label.setObjectName(_fromUtf8("label"))
		self.verticalLayout_7.addWidget(self.label)

		spacerItem2 = QtGui.QSpacerItem(20, 13, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_7.addItem(spacerItem2)
		self.gkljgkgkhg.addLayout(self.verticalLayout_7)
		self.horizontalLayout_3.addLayout(self.gkljgkgkhg)

		spacerItem3 = QtGui.QSpacerItem(587, 24, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_3.addItem(spacerItem3)

		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setContentsMargins(-1, 9, -1, -1)
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setSpacing(0)
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.datePrevious = QtGui.QPushButton(self.widget)
		self.datePrevious.setMaximumSize(QtCore.QSize(20, 25))
		self.datePrevious.setFocusPolicy(QtCore.Qt.NoFocus)
		self.datePrevious.setStyleSheet(_fromUtf8("QToolTip {color: black; background-color: rgb(255,255,225)}"))
		self.datePrevious.setFlat(True)
		self.datePrevious.setObjectName(_fromUtf8("datePrevious"))
		self.horizontalLayout_4.addWidget(self.datePrevious)

		self.dateNext = QtGui.QPushButton(self.widget)
		self.dateNext.setMaximumSize(QtCore.QSize(20, 25))
		self.dateNext.setFocusPolicy(QtCore.Qt.NoFocus)
		self.dateNext.setStyleSheet(_fromUtf8("QToolTip {color: black; background-color: rgb(255,255,225)}"))
		self.dateNext.setFlat(True)
		self.dateNext.setObjectName(_fromUtf8("dateNext"))
		self.horizontalLayout_4.addWidget(self.dateNext)
		self.horizontalLayout_2.addLayout(self.horizontalLayout_4)

		self.dateEdit = QtGui.QDateEdit(self.widget)
		self.dateEdit.setFocusPolicy(QtCore.Qt.NoFocus)
		self.dateEdit.setStyleSheet(_fromUtf8("QToolTip {color: black; background-color: rgb(255,255,225)}"))
		self.dateEdit.setCurrentSection(QtGui.QDateTimeEdit.DaySection)
		self.dateEdit.setCalendarPopup(True)
		self.dateEdit.setObjectName(_fromUtf8("dateEdit"))
		self.horizontalLayout_2.addWidget(self.dateEdit)

		self.userCombo = SelectUserButton(self.widget)
		self.userCombo.setFocusPolicy(QtCore.Qt.NoFocus)
		self.userCombo.setStyleSheet(_fromUtf8("QToolTip {color: black; background-color: rgb(255,255,225)}"))
		self.userCombo.setObjectName(_fromUtf8("userCombo"))
		self.horizontalLayout_2.addWidget(self.userCombo)

		self.reloadButton = QtGui.QPushButton(self.widget)
		self.reloadButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.reloadButton.setStyleSheet(_fromUtf8("QToolTip {color: black; background-color: rgb(255,255,225)}"))
		self.reloadButton.setText(_fromUtf8(""))

		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8(":/icons/actions/reload_blue.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.reloadButton.setIcon(icon1)
		self.reloadButton.setFlat(True)
		self.reloadButton.setObjectName(_fromUtf8("reloadButton"))
		self.horizontalLayout_2.addWidget(self.reloadButton)
		self.verticalLayout_2.addLayout(self.horizontalLayout_2)

		spacerItem4 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem4)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		spacerItem5 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem5)

		self.submitButton = QtGui.QPushButton(self.widget)
		self.submitButton.setEnabled(True)
		self.submitButton.setMinimumSize(QtCore.QSize(0, 32))
		self.submitButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.submitButton.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background:rgb(90,90,90);\n"
"    color: white;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: orange;\n"
"    color:black;\n"
" }\n"
"QPushButton::pressed {\n"
"    background: yellow;\n"
"    color:black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background: darkgrey;\n"
"    color:grey;\n"
" }\n"
"QToolTip {color: black; background-color: rgb(255,255,225)}"))
		self.submitButton.setObjectName(_fromUtf8("submitButton"))
		self.horizontalLayout.addWidget(self.submitButton)
		self.verticalLayout_2.addLayout(self.horizontalLayout)
		self.horizontalLayout_3.addLayout(self.verticalLayout_2)
		self.mainLayout.addWidget(self.widget)

		self.retranslateUi(Form)
		QtCore.QObject.connect(self.datePrevious, QtCore.SIGNAL(_fromUtf8("clicked()")), self.dateEdit.stepDown)
		QtCore.QObject.connect(self.dateNext, QtCore.SIGNAL(_fromUtf8("clicked()")), self.dateEdit.stepUp)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.logoButton.setStatusTip(_translate("Form", "Have  you ever tried to eat a clock? It\'s very time consuming!", None))
		self.label.setText(_translate("Form", "QClock", None))
		self.datePrevious.setToolTip(_translate("Form", "Go to previous day", None))
		self.datePrevious.setStatusTip(_translate("Form", "Go to previous day", None))
		self.datePrevious.setText(_translate("Form", "<", None))
		self.dateNext.setToolTip(_translate("Form", "Go to next day, unless it\'s in the future. Because that would be silly", None))
		self.dateNext.setStatusTip(_translate("Form", "Go to next day, unless it\'s in the future. Because that would be silly", None))
		self.dateNext.setText(_translate("Form", ">", None))
		self.dateEdit.setToolTip(_translate("Form", "Select date to add hours for", None))
		self.dateEdit.setStatusTip(_translate("Form", "Select date to add hours for", None))
		self.userCombo.setToolTip(_translate("Form", "Select yourself here if QClock has failed to log you in", None))
		self.userCombo.setStatusTip(_translate("Form", "Select yourself here if QClock has failed to log you in", None))
		self.reloadButton.setToolTip(_translate("Form", "Reload list of hour entries", None))
		self.reloadButton.setStatusTip(_translate("Form", "Reload list of hour entries", None))
		self.submitButton.setToolTip(_translate("Form", "Sync hours to Qore. Only entries for the day that is currently shown will be synced", None))
		self.submitButton.setStatusTip(_translate("Form", "Sync hours to Qore. Only entries for the day that is currently shown will be synced", None))
		self.submitButton.setText(_translate("Form", " Submit to Qore ", None))

from qshot.gui.widgets.loginWidget import SelectUserButton
import qshot.ui.icons_gui.gui_qrc

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

