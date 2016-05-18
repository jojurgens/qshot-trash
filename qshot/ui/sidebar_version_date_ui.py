
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
_translate = tr
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_Form(object):
	def setupUi(self, Form):
		Form.setObjectName(_fromUtf8("Form"))

		Form.resize(220, 158)
		Form.setMaximumSize(QtCore.QSize(220, 16777215))
		self.verticalLayout_2 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.enable_filters = QtGui.QCheckBox(Form)
		self.enable_filters.setChecked(False)
		self.enable_filters.setObjectName(_fromUtf8("enable_filters"))

		self.verticalLayout_2.addWidget(self.enable_filters)
		self.line = QtGui.QFrame(Form)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))

		self.verticalLayout_2.addWidget(self.line)
		self.widget = QtGui.QWidget(Form)
		self.widget.setEnabled(False)
		self.widget.setObjectName(_fromUtf8("widget"))

		self.verticalLayout_4 = QtGui.QVBoxLayout(self.widget)
		self.verticalLayout_4.setMargin(0)
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.w_started = QtGui.QRadioButton(self.widget)
		self.w_started.setObjectName(_fromUtf8("w_started"))

		self.horizontalLayout.addWidget(self.w_started)
		self.w_finished = QtGui.QRadioButton(self.widget)
		self.w_finished.setChecked(True)
		self.w_finished.setObjectName(_fromUtf8("w_finished"))

		self.horizontalLayout.addWidget(self.w_finished)
		self.w_started_or_finished = QtGui.QRadioButton(self.widget)
		self.w_started_or_finished.setObjectName(_fromUtf8("w_started_or_finished"))

		self.horizontalLayout.addWidget(self.w_started_or_finished)
		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)
		self.verticalLayout_4.addLayout(self.horizontalLayout)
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
		self.w_until = QtGui.QCheckBox(self.widget)
		self.w_until.setMaximumSize(QtCore.QSize(45, 16777215))
		self.w_until.setObjectName(_fromUtf8("w_until"))

		self.horizontalLayout_2.addWidget(self.w_until)
		self.verticalLayout.addLayout(self.horizontalLayout_2)
		self.horizontalLayout_4.addLayout(self.verticalLayout)
		self.verticalLayout_3 = QtGui.QVBoxLayout()
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.w_from_date = QtGui.QDateEdit(self.widget)
		self.w_from_date.setMinimumSize(QtCore.QSize(101, 0))
		self.w_from_date.setDate(QtCore.QDate(2016, 6, 1))
		self.w_from_date.setCalendarPopup(True)
		self.w_from_date.setObjectName(_fromUtf8("w_from_date"))

		self.verticalLayout_3.addWidget(self.w_from_date)
		self.w_until_date = QtGui.QDateEdit(self.widget)
		self.w_until_date.setEnabled(False)
		self.w_until_date.setMinimumSize(QtCore.QSize(101, 0))
		self.w_until_date.setDate(QtCore.QDate(2016, 6, 1))
		self.w_until_date.setCalendarPopup(True)
		self.w_until_date.setObjectName(_fromUtf8("w_until_date"))

		self.verticalLayout_3.addWidget(self.w_until_date)
		self.horizontalLayout_4.addLayout(self.verticalLayout_3)
		self.verticalLayout_4.addLayout(self.horizontalLayout_4)
		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.w_shortcuts = QtGui.QComboBox(self.widget)
		self.w_shortcuts.setEnabled(False)
		self.w_shortcuts.setObjectName(_fromUtf8("w_shortcuts"))

		self.w_shortcuts.addItem(_fromUtf8(""))
		self.w_shortcuts.setItemText(0, _fromUtf8(""))
		self.w_shortcuts.addItem(_fromUtf8(""))
		self.w_shortcuts.addItem(_fromUtf8(""))
		self.w_shortcuts.addItem(_fromUtf8(""))
		self.w_shortcuts.addItem(_fromUtf8(""))
		self.w_shortcuts.addItem(_fromUtf8(""))
		self.w_shortcuts.addItem(_fromUtf8(""))
		self.horizontalLayout_3.addWidget(self.w_shortcuts)
		self.verticalLayout_4.addLayout(self.horizontalLayout_3)
		self.verticalLayout_2.addWidget(self.widget)

		self.retranslateUi(Form)
		self.w_before_after.setCurrentIndex(1)
		QtCore.QObject.connect(self.enable_filters, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.widget.setEnabled)
		QtCore.QObject.connect(self.w_until, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_until_date.setEnabled)
		QtCore.QObject.connect(self.w_until, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_before_after.setDisabled)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.enable_filters.setText(_translate("Form", "Search by frame date", None))
		self.w_started.setText(_translate("Form", "Oldest", None))
		self.w_finished.setText(_translate("Form", "Newest", None))
		self.w_started_or_finished.setText(_translate("Form", "Either", None))
		self.w_before_after.setItemText(0, _translate("Form", "On/Before", None))
		self.w_before_after.setItemText(1, _translate("Form", "On", None))
		self.w_before_after.setItemText(2, _translate("Form", "On/After", None))
		self.w_until.setText(_translate("Form", "Until", None))
		self.w_shortcuts.setItemText(1, _translate("Form", "This Week", None))
		self.w_shortcuts.setItemText(2, _translate("Form", "Previous Week", None))
		self.w_shortcuts.setItemText(3, _translate("Form", "This Month", None))
		self.w_shortcuts.setItemText(4, _translate("Form", "Previous Month", None))
		self.w_shortcuts.setItemText(5, _translate("Form", "More than a month ago", None))
		self.w_shortcuts.setItemText(6, _translate("Form", "This Year", None))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

