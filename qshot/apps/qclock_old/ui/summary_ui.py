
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
		Form.resize(589, 81)

		self.horizontalLayout_2 = QtGui.QHBoxLayout(Form)
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.widget = QtGui.QWidget(Form)
		self.widget.setObjectName(_fromUtf8("widget"))

		self.horizontalLayout_4 = QtGui.QHBoxLayout(self.widget)
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.l_linkname = QtGui.QLabel(self.widget)

		font = QtGui.QFont()
		font.setPointSize(9)
		font.setBold(True)
		font.setWeight(75)
		self.l_linkname.setFont(font)
		self.l_linkname.setStyleSheet(_fromUtf8("color:grey"))
		self.l_linkname.setObjectName(_fromUtf8("l_linkname"))
		self.horizontalLayout_3.addWidget(self.l_linkname)

		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_3.addItem(spacerItem)
		self.verticalLayout_2.addLayout(self.horizontalLayout_3)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setSpacing(20)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.l_bid_days = QtGui.QLabel(self.widget)
		self.l_bid_days.setStyleSheet(_fromUtf8("color:grey"))
		self.l_bid_days.setObjectName(_fromUtf8("l_bid_days"))
		self.horizontalLayout.addWidget(self.l_bid_days)

		self.l_remaining = QtGui.QLabel(self.widget)
		self.l_remaining.setStyleSheet(_fromUtf8("color:grey"))
		self.l_remaining.setObjectName(_fromUtf8("l_remaining"))
		self.horizontalLayout.addWidget(self.l_remaining)

		self.l_total_worked = QtGui.QLabel(self.widget)
		self.l_total_worked.setStyleSheet(_fromUtf8("color:grey"))
		self.l_total_worked.setObjectName(_fromUtf8("l_total_worked"))
		self.horizontalLayout.addWidget(self.l_total_worked)

		spacerItem1 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem1)
		self.verticalLayout_2.addLayout(self.horizontalLayout)
		self.horizontalLayout_4.addLayout(self.verticalLayout_2)

		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.l_selected = QtGui.QLabel(self.widget)

		font = QtGui.QFont()
		font.setPointSize(10)
		self.l_selected.setFont(font)
		self.l_selected.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_selected.setObjectName(_fromUtf8("l_selected"))
		self.verticalLayout.addWidget(self.l_selected)

		self.l_total = QtGui.QLabel(self.widget)

		font = QtGui.QFont()
		font.setPointSize(13)
		self.l_total.setFont(font)
		self.l_total.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_total.setObjectName(_fromUtf8("l_total"))
		self.verticalLayout.addWidget(self.l_total)
		self.horizontalLayout_4.addLayout(self.verticalLayout)
		self.horizontalLayout_2.addWidget(self.widget)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.l_linkname.setText(_translate("Form", "bobby_rig", None))
		self.l_bid_days.setText(_translate("Form", "Bid days: 2", None))
		self.l_remaining.setText(_translate("Form", "Remaining: 2.1 days", None))
		self.l_total_worked.setText(_translate("Form", "Total Worked: 1.5 days", None))
		self.l_selected.setText(_translate("Form", "Selected: 3.1 hrs", None))
		self.l_total.setText(_translate("Form", "Total: 5.8 hrs", None))


if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

