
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
		Form.resize(234, 161)
		Form.setMaximumSize(QtCore.QSize(234, 16777215))

		self.verticalLayout_2 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.enableFilters = QtGui.QCheckBox(Form)
		self.enableFilters.setChecked(False)
		self.enableFilters.setObjectName(_fromUtf8("enableFilters"))
		self.verticalLayout_2.addWidget(self.enableFilters)

		self.line = QtGui.QFrame(Form)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))
		self.verticalLayout_2.addWidget(self.line)

		self.widget = QtGui.QWidget(Form)
		self.widget.setEnabled(True)
		self.widget.setObjectName(_fromUtf8("widget"))

		self.verticalLayout_4 = QtGui.QVBoxLayout(self.widget)
		self.verticalLayout_4.setMargin(0)
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.w_oldest = QtGui.QRadioButton(self.widget)
		self.w_oldest.setObjectName(_fromUtf8("w_oldest"))

		self.buttonGroup = QtGui.QButtonGroup(Form)
		self.buttonGroup.setObjectName(_fromUtf8("buttonGroup"))
		self.buttonGroup.addButton(self.w_oldest)
		self.horizontalLayout.addWidget(self.w_oldest)

		self.w_newest = QtGui.QRadioButton(self.widget)
		self.w_newest.setChecked(True)
		self.w_newest.setObjectName(_fromUtf8("w_newest"))
		self.buttonGroup.addButton(self.w_newest)
		self.horizontalLayout.addWidget(self.w_newest)

		self.w_oldest_or_newest = QtGui.QRadioButton(self.widget)
		self.w_oldest_or_newest.setObjectName(_fromUtf8("w_oldest_or_newest"))
		self.buttonGroup.addButton(self.w_oldest_or_newest)
		self.horizontalLayout.addWidget(self.w_oldest_or_newest)

		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)
		self.verticalLayout_4.addLayout(self.horizontalLayout)

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.b_setThisMonth = QtGui.QPushButton(self.widget)
		self.b_setThisMonth.setObjectName(_fromUtf8("b_setThisMonth"))
		self.horizontalLayout_5.addWidget(self.b_setThisMonth)

		self.b_setThisWeek = QtGui.QPushButton(self.widget)
		self.b_setThisWeek.setObjectName(_fromUtf8("b_setThisWeek"))
		self.horizontalLayout_5.addWidget(self.b_setThisWeek)

		self.b_setToday = QtGui.QPushButton(self.widget)
		self.b_setToday.setObjectName(_fromUtf8("b_setToday"))
		self.horizontalLayout_5.addWidget(self.b_setToday)
		self.verticalLayout_4.addLayout(self.horizontalLayout_5)

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.w_before_after = QtGui.QComboBox(self.widget)
		self.w_before_after.setObjectName(_fromUtf8("w_before_after"))
		self.w_before_after.addItem(_fromUtf8(""))
		self.w_before_after.addItem(_fromUtf8(""))
		self.w_before_after.addItem(_fromUtf8(""))
		self.verticalLayout.addWidget(self.w_before_after)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		spacerItem1 = QtGui.QSpacerItem(32, 20, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem1)

		self.w_end_date_enable = QtGui.QCheckBox(self.widget)
		self.w_end_date_enable.setMaximumSize(QtCore.QSize(45, 16777215))
		self.w_end_date_enable.setObjectName(_fromUtf8("w_end_date_enable"))
		self.horizontalLayout_2.addWidget(self.w_end_date_enable)
		self.verticalLayout.addLayout(self.horizontalLayout_2)
		self.horizontalLayout_4.addLayout(self.verticalLayout)

		self.verticalLayout_3 = QtGui.QVBoxLayout()
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.w_start_date = QtGui.QDateEdit(self.widget)
		self.w_start_date.setMinimumSize(QtCore.QSize(101, 0))
		self.w_start_date.setDate(QtCore.QDate(2016, 6, 1))
		self.w_start_date.setCalendarPopup(True)
		self.w_start_date.setObjectName(_fromUtf8("w_start_date"))
		self.verticalLayout_3.addWidget(self.w_start_date)

		self.w_end_date = QtGui.QDateEdit(self.widget)
		self.w_end_date.setEnabled(False)
		self.w_end_date.setMinimumSize(QtCore.QSize(101, 0))
		self.w_end_date.setDate(QtCore.QDate(2016, 6, 1))
		self.w_end_date.setCalendarPopup(True)
		self.w_end_date.setObjectName(_fromUtf8("w_end_date"))
		self.verticalLayout_3.addWidget(self.w_end_date)
		self.horizontalLayout_4.addLayout(self.verticalLayout_3)
		self.verticalLayout_4.addLayout(self.horizontalLayout_4)
		self.verticalLayout_2.addWidget(self.widget)

		self.retranslateUi(Form)
		self.w_before_after.setCurrentIndex(1)
		QtCore.QObject.connect(self.w_end_date_enable, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_end_date.setEnabled)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.enableFilters.setText(_translate("Form", "Search by Shoot Date", None))
		self.w_oldest.setToolTip(_translate("Form", "Filter by oldest frame in Version", None))
		self.w_oldest.setText(_translate("Form", "Shoot Start", None))
		self.w_newest.setText(_translate("Form", "Shoot End", None))
		self.w_oldest_or_newest.setText(_translate("Form", "Either", None))
		self.b_setThisMonth.setText(_translate("Form", "This Month", None))
		self.b_setThisWeek.setText(_translate("Form", "This Week", None))
		self.b_setToday.setText(_translate("Form", "Today", None))
		self.w_before_after.setItemText(0, _translate("Form", "On/Before", None))
		self.w_before_after.setItemText(1, _translate("Form", "On", None))
		self.w_before_after.setItemText(2, _translate("Form", "On/After", None))
		self.w_end_date_enable.setText(_translate("Form", "Until", None))


if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

