
from qshot import ROOT_PACKAGE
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
		Form.resize(220, 160)
		Form.setMaximumSize(QtCore.QSize(220, 16777215))

		self.verticalLayout_2 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.enable_filters = QtGui.QRadioButton(Form)
		self.enable_filters.setChecked(True)
		self.enable_filters.setObjectName(_fromUtf8("enable_filters"))
		self.horizontalLayout_5.addWidget(self.enable_filters)

		self.w_file_date = QtGui.QRadioButton(Form)
		self.w_file_date.setObjectName(_fromUtf8("w_file_date"))
		self.horizontalLayout_5.addWidget(self.w_file_date)

		self.w_date_added = QtGui.QRadioButton(Form)
		self.w_date_added.setObjectName(_fromUtf8("w_date_added"))
		self.horizontalLayout_5.addWidget(self.w_date_added)
		self.verticalLayout_2.addLayout(self.horizontalLayout_5)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.label = QtGui.QLabel(Form)
		self.label.setEnabled(False)
		self.label.setObjectName(_fromUtf8("label"))
		self.horizontalLayout_3.addWidget(self.label)

		self.comboBox = QtGui.QComboBox(Form)
		self.comboBox.setEnabled(False)
		self.comboBox.setObjectName(_fromUtf8("comboBox"))
		self.comboBox.addItem(_fromUtf8(""))
		self.comboBox.addItem(_fromUtf8(""))
		self.comboBox.addItem(_fromUtf8(""))
		self.comboBox.setItemText(2, _fromUtf8(""))
		self.comboBox.addItem(_fromUtf8(""))
		self.comboBox.addItem(_fromUtf8(""))
		self.comboBox.addItem(_fromUtf8(""))
		self.comboBox.addItem(_fromUtf8(""))
		self.comboBox.setItemText(6, _fromUtf8(""))
		self.comboBox.addItem(_fromUtf8(""))
		self.comboBox.addItem(_fromUtf8(""))
		self.comboBox.addItem(_fromUtf8(""))
		self.comboBox.addItem(_fromUtf8(""))
		self.comboBox.addItem(_fromUtf8(""))
		self.comboBox.addItem(_fromUtf8(""))
		self.horizontalLayout_3.addWidget(self.comboBox)
		self.verticalLayout_2.addLayout(self.horizontalLayout_3)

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
		self.verticalLayout_2.addWidget(self.widget)

		self.retranslateUi(Form)
		self.w_before_after.setCurrentIndex(2)
		QtCore.QObject.connect(self.w_until, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_until_date.setEnabled)
		QtCore.QObject.connect(self.w_until, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_before_after.setDisabled)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.enable_filters.setText(_translate("Form", "None", None))
		self.w_file_date.setText(_translate("Form", "File Date", None))
		self.w_date_added.setText(_translate("Form", "Date Added", None))
		self.label.setText(_translate("Form", "Changed On/After", None))
		self.comboBox.setItemText(0, _translate("Form", "Today", None))
		self.comboBox.setItemText(1, _translate("Form", "Yesterday", None))
		self.comboBox.setItemText(3, _translate("Form", "Thursday Last Week", None))
		self.comboBox.setItemText(4, _translate("Form", "Friday Last Week", None))
		self.comboBox.setItemText(5, _translate("Form", "Last Week", None))
		self.comboBox.setItemText(7, _translate("Form", "Monday", None))
		self.comboBox.setItemText(8, _translate("Form", "Tuesday", None))
		self.comboBox.setItemText(9, _translate("Form", "Wednesday", None))
		self.comboBox.setItemText(10, _translate("Form", "Thursday", None))
		self.comboBox.setItemText(11, _translate("Form", "Friday", None))
		self.comboBox.setItemText(12, _translate("Form", "Saturday", None))
		self.w_started.setText(_translate("Form", "Oldest", None))
		self.w_finished.setText(_translate("Form", "Newest", None))
		self.w_started_or_finished.setText(_translate("Form", "Either", None))
		self.w_before_after.setItemText(0, _translate("Form", "On/Before", None))
		self.w_before_after.setItemText(1, _translate("Form", "On", None))
		self.w_before_after.setItemText(2, _translate("Form", "On/After", None))
		self.w_until.setText(_translate("Form", "Until", None))


if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

