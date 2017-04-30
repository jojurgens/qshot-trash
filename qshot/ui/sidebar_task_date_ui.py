
from qshot.qt import QtCore, QtGui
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

		self.enable_filters = QtGui.QCheckBox(Form)
		self.enable_filters.setChecked(False)
		self.enable_filters.setObjectName(_fromUtf8("enable_filters"))

		self.verticalLayout_2.addWidget(self.enable_filters)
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
		try:
			QtCore.QObject.connect(self.enable_filters, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.calendarWidget.setEnabled)
			QtCore.QObject.connect(self.enable_filters, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.comboBox.setEnabled)
			QtCore.QObject.connect(self.enable_filters, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.ip.setEnabled)
			QtCore.QObject.connect(self.enable_filters, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.end.setEnabled)
			QtCore.QObject.connect(self.enable_filters, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.selectToday.setEnabled)
			QtCore.QObject.connect(self.enable_filters, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.start.setEnabled)
		except:
			self.enable_filters.clicked.connect(self.calendarWidget.setEnabled)
			self.enable_filters.clicked.connect(self.comboBox.setEnabled)
			self.enable_filters.clicked.connect(self.ip.setEnabled)
			self.enable_filters.clicked.connect(self.end.setEnabled)
			self.enable_filters.clicked.connect(self.selectToday.setEnabled)
			self.enable_filters.clicked.connect(self.start.setEnabled)

		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(QtGui.QApplication.translate("Form", "Form", None, QtGui.QApplication.UnicodeUTF8))
		self.enable_filters.setText(QtGui.QApplication.translate("Form", "Search by date", None, QtGui.QApplication.UnicodeUTF8))
		self.start.setText(QtGui.QApplication.translate("Form", "Start", None, QtGui.QApplication.UnicodeUTF8))
		self.end.setText(QtGui.QApplication.translate("Form", "End", None, QtGui.QApplication.UnicodeUTF8))
		self.ip.setText(QtGui.QApplication.translate("Form", "In Progress", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox.setItemText(0, QtGui.QApplication.translate("Form", "On Selected Date", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox.setItemText(1, QtGui.QApplication.translate("Form", "Before Selected Date", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox.setItemText(2, QtGui.QApplication.translate("Form", "After Selected Date", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox.setItemText(4, QtGui.QApplication.translate("Form", "Previous Week", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox.setItemText(5, QtGui.QApplication.translate("Form", "This Week", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox.setItemText(6, QtGui.QApplication.translate("Form", "Next Week", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox.setItemText(7, QtGui.QApplication.translate("Form", "Previous Month", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox.setItemText(8, QtGui.QApplication.translate("Form", "This Month", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox.setItemText(9, QtGui.QApplication.translate("Form", "Next Month", None, QtGui.QApplication.UnicodeUTF8))
		self.selectToday.setText(QtGui.QApplication.translate("Form", "Select Today", None, QtGui.QApplication.UnicodeUTF8))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

