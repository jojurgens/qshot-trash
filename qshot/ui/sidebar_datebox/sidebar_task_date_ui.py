
from qshot.qt import QtCore, QtGui
from qshot.qsix import unicode
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_Form(object):
	def setupUi(self, Form):
		Form.setObjectName(_fromUtf8("Form"))

		Form.resize(220, 299)
		Form.setMaximumSize(QtCore.QSize(220, 16777215))
		self.verticalLayout_2 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.enableFilters = QtGui.QCheckBox(Form)
		self.enableFilters.setChecked(False)
		self.enableFilters.setObjectName(_fromUtf8("enableFilters"))

		self.verticalLayout_2.addWidget(self.enableFilters)
		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.start = QtGui.QRadioButton(Form)
		self.start.setEnabled(False)
		self.start.setObjectName(_fromUtf8("start"))

		self.horizontalLayout.addWidget(self.start)
		self.end = QtGui.QRadioButton(Form)
		self.end.setEnabled(False)
		self.end.setObjectName(_fromUtf8("end"))

		self.horizontalLayout.addWidget(self.end)
		self.ip = QtGui.QRadioButton(Form)
		self.ip.setEnabled(False)
		self.ip.setChecked(True)
		self.ip.setObjectName(_fromUtf8("ip"))

		self.horizontalLayout.addWidget(self.ip)
		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)
		self.verticalLayout_2.addLayout(self.horizontalLayout)
		self.comboBox = QtGui.QComboBox(Form)
		self.comboBox.setEnabled(False)
		self.comboBox.setObjectName(_fromUtf8("comboBox"))

		self.comboBox.addItem(_fromUtf8(""))
		self.comboBox.addItem(_fromUtf8(""))
		self.comboBox.addItem(_fromUtf8(""))
		self.comboBox.addItem(_fromUtf8(""))
		self.comboBox.setItemText(3, _fromUtf8(""))
		self.comboBox.addItem(_fromUtf8(""))
		self.comboBox.addItem(_fromUtf8(""))
		self.comboBox.addItem(_fromUtf8(""))
		self.comboBox.addItem(_fromUtf8(""))
		self.comboBox.addItem(_fromUtf8(""))
		self.comboBox.addItem(_fromUtf8(""))
		self.verticalLayout_2.addWidget(self.comboBox)
		self.frame = QtGui.QFrame(Form)
		self.frame.setFrameShape(QtGui.QFrame.StyledPanel)
		self.frame.setFrameShadow(QtGui.QFrame.Plain)
		self.frame.setObjectName(_fromUtf8("frame"))

		self.verticalLayout = QtGui.QVBoxLayout(self.frame)
		self.verticalLayout.setSpacing(0)
		self.verticalLayout.setMargin(0)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.calendarWidget = QtGui.QCalendarWidget(self.frame)
		self.calendarWidget.setEnabled(False)
		self.calendarWidget.setMaximumSize(QtCore.QSize(66666, 66666))
		self.calendarWidget.setFirstDayOfWeek(QtCore.Qt.Monday)
		self.calendarWidget.setGridVisible(True)
		self.calendarWidget.setHorizontalHeaderFormat(QtGui.QCalendarWidget.SingleLetterDayNames)
		self.calendarWidget.setVerticalHeaderFormat(QtGui.QCalendarWidget.NoVerticalHeader)
		self.calendarWidget.setObjectName(_fromUtf8("calendarWidget"))

		self.verticalLayout.addWidget(self.calendarWidget)
		self.verticalLayout_2.addWidget(self.frame)
		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.selectToday = QtGui.QPushButton(Form)
		self.selectToday.setEnabled(False)
		self.selectToday.setCheckable(True)
		self.selectToday.setObjectName(_fromUtf8("selectToday"))

		self.horizontalLayout_5.addWidget(self.selectToday)
		self.verticalLayout_2.addLayout(self.horizontalLayout_5)

		self.retranslateUi(Form)
		self.enableFilters.clicked[bool].connect(self.calendarWidget.setEnabled)
		self.enableFilters.clicked[bool].connect(self.comboBox.setEnabled)
		self.enableFilters.clicked[bool].connect(self.ip.setEnabled)
		self.enableFilters.clicked[bool].connect(self.end.setEnabled)
		self.enableFilters.clicked[bool].connect(self.selectToday.setEnabled)
		self.enableFilters.clicked[bool].connect(self.start.setEnabled)

		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(QtGui.QApplication.translate("Form", "Form", None))
		self.enableFilters.setText(QtGui.QApplication.translate("Form", "Search by date", None))
		self.start.setText(QtGui.QApplication.translate("Form", "Start", None))
		self.end.setText(QtGui.QApplication.translate("Form", "End", None))
		self.ip.setText(QtGui.QApplication.translate("Form", "In Progress", None))
		self.comboBox.setItemText(0, QtGui.QApplication.translate("Form", "On Selected Date", None))
		self.comboBox.setItemText(1, QtGui.QApplication.translate("Form", "Before Selected Date", None))
		self.comboBox.setItemText(2, QtGui.QApplication.translate("Form", "After Selected Date", None))
		self.comboBox.setItemText(4, QtGui.QApplication.translate("Form", "Previous Week", None))
		self.comboBox.setItemText(5, QtGui.QApplication.translate("Form", "This Week", None))
		self.comboBox.setItemText(6, QtGui.QApplication.translate("Form", "Next Week", None))
		self.comboBox.setItemText(7, QtGui.QApplication.translate("Form", "Previous Month", None))
		self.comboBox.setItemText(8, QtGui.QApplication.translate("Form", "This Month", None))
		self.comboBox.setItemText(9, QtGui.QApplication.translate("Form", "Next Month", None))
		self.selectToday.setText(QtGui.QApplication.translate("Form", "Select Today", None))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

