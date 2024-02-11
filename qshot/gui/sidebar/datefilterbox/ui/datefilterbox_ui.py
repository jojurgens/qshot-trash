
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
		Form.resize(298, 751)
		Form.setMaximumSize(QtCore.QSize(338, 16777215))

		self.verticalLayout_7 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_7.setObjectName(_fromUtf8("verticalLayout_7"))

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.enableFilters = QtGui.QCheckBox(Form)
		self.enableFilters.setChecked(False)
		self.enableFilters.setObjectName(_fromUtf8("enableFilters"))
		self.horizontalLayout_3.addWidget(self.enableFilters)

		self.debug_saveStateButton = QtGui.QPushButton(Form)
		self.debug_saveStateButton.setMaximumSize(QtCore.QSize(20, 20))
		self.debug_saveStateButton.setObjectName(_fromUtf8("debug_saveStateButton"))
		self.horizontalLayout_3.addWidget(self.debug_saveStateButton)

		self.debug_applyStateButton = QtGui.QPushButton(Form)
		self.debug_applyStateButton.setMaximumSize(QtCore.QSize(20, 20))
		self.debug_applyStateButton.setObjectName(_fromUtf8("debug_applyStateButton"))
		self.horizontalLayout_3.addWidget(self.debug_applyStateButton)

		self.debug_applyDefaultStateButton = QtGui.QPushButton(Form)
		self.debug_applyDefaultStateButton.setMaximumSize(QtCore.QSize(20, 20))
		self.debug_applyDefaultStateButton.setObjectName(_fromUtf8("debug_applyDefaultStateButton"))
		self.horizontalLayout_3.addWidget(self.debug_applyDefaultStateButton)

		self.showDebugWidgets = QtGui.QPushButton(Form)
		self.showDebugWidgets.setMaximumSize(QtCore.QSize(20, 20))
		self.showDebugWidgets.setWhatsThis(_fromUtf8(""))
		self.showDebugWidgets.setText(_fromUtf8(""))
		self.showDebugWidgets.setCheckable(True)
		self.showDebugWidgets.setFlat(True)
		self.showDebugWidgets.setObjectName(_fromUtf8("showDebugWidgets"))
		self.horizontalLayout_3.addWidget(self.showDebugWidgets)
		self.verticalLayout_7.addLayout(self.horizontalLayout_3)

		self.separator1 = QtGui.QFrame(Form)
		self.separator1.setFrameShape(QtGui.QFrame.HLine)
		self.separator1.setFrameShadow(QtGui.QFrame.Sunken)
		self.separator1.setObjectName(_fromUtf8("separator1"))
		self.verticalLayout_7.addWidget(self.separator1)

		self.horizontalLayout_8 = QtGui.QHBoxLayout()
		self.horizontalLayout_8.setObjectName(_fromUtf8("horizontalLayout_8"))

		self.verticalLayout_6 = QtGui.QVBoxLayout()
		self.verticalLayout_6.setObjectName(_fromUtf8("verticalLayout_6"))

		self.this_month = QtGui.QPushButton(Form)
		self.this_month.setMaximumSize(QtCore.QSize(69, 16777215))

		font = QtGui.QFont()
		font.setBold(True)
		font.setWeight(75)
		self.this_month.setFont(font)
		self.this_month.setFlat(True)
		self.this_month.setObjectName(_fromUtf8("this_month"))
		self.verticalLayout_6.addWidget(self.this_month)

		self.w_month = QtGui.QComboBox(Form)
		self.w_month.setObjectName(_fromUtf8("w_month"))
		self.w_month.addItem(_fromUtf8(""))
		self.w_month.setItemText(0, _fromUtf8(""))
		self.w_month.addItem(_fromUtf8(""))
		self.w_month.addItem(_fromUtf8(""))
		self.w_month.addItem(_fromUtf8(""))
		self.w_month.addItem(_fromUtf8(""))
		self.w_month.addItem(_fromUtf8(""))
		self.w_month.addItem(_fromUtf8(""))
		self.w_month.addItem(_fromUtf8(""))
		self.w_month.addItem(_fromUtf8(""))
		self.w_month.addItem(_fromUtf8(""))
		self.w_month.addItem(_fromUtf8(""))
		self.w_month.addItem(_fromUtf8(""))
		self.w_month.addItem(_fromUtf8(""))
		self.verticalLayout_6.addWidget(self.w_month)

		self.horizontalLayout_7 = QtGui.QHBoxLayout()
		self.horizontalLayout_7.setSpacing(1)
		self.horizontalLayout_7.setObjectName(_fromUtf8("horizontalLayout_7"))

		self.prev_month = QtGui.QPushButton(Form)
		self.prev_month.setMinimumSize(QtCore.QSize(25, 0))
		self.prev_month.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.prev_month.setFlat(False)
		self.prev_month.setObjectName(_fromUtf8("prev_month"))
		self.horizontalLayout_7.addWidget(self.prev_month)

		self.next_month = QtGui.QPushButton(Form)
		self.next_month.setMinimumSize(QtCore.QSize(25, 0))
		self.next_month.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.next_month.setFlat(False)
		self.next_month.setObjectName(_fromUtf8("next_month"))
		self.horizontalLayout_7.addWidget(self.next_month)
		self.verticalLayout_6.addLayout(self.horizontalLayout_7)
		self.horizontalLayout_8.addLayout(self.verticalLayout_6)

		self.verticalLayout_5 = QtGui.QVBoxLayout()
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.this_week = QtGui.QPushButton(Form)
		self.this_week.setMaximumSize(QtCore.QSize(69, 16777215))

		font = QtGui.QFont()
		font.setBold(True)
		font.setWeight(75)
		self.this_week.setFont(font)
		self.this_week.setFlat(True)
		self.this_week.setObjectName(_fromUtf8("this_week"))
		self.verticalLayout_5.addWidget(self.this_week)

		self.w_week = QtGui.QComboBox(Form)
		self.w_week.setObjectName(_fromUtf8("w_week"))
		self.w_week.addItem(_fromUtf8(""))
		self.w_week.setItemText(0, _fromUtf8(""))
		self.w_week.addItem(_fromUtf8(""))
		self.w_week.addItem(_fromUtf8(""))
		self.w_week.addItem(_fromUtf8(""))
		self.w_week.addItem(_fromUtf8(""))
		self.w_week.addItem(_fromUtf8(""))
		self.w_week.addItem(_fromUtf8(""))
		self.w_week.addItem(_fromUtf8(""))
		self.w_week.addItem(_fromUtf8(""))
		self.w_week.addItem(_fromUtf8(""))
		self.w_week.addItem(_fromUtf8(""))
		self.w_week.addItem(_fromUtf8(""))
		self.w_week.addItem(_fromUtf8(""))
		self.w_week.addItem(_fromUtf8(""))
		self.verticalLayout_5.addWidget(self.w_week)

		self.horizontalLayout_6 = QtGui.QHBoxLayout()
		self.horizontalLayout_6.setSpacing(1)
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		self.prev_week = QtGui.QPushButton(Form)
		self.prev_week.setMinimumSize(QtCore.QSize(25, 0))
		self.prev_week.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.prev_week.setFlat(False)
		self.prev_week.setObjectName(_fromUtf8("prev_week"))
		self.horizontalLayout_6.addWidget(self.prev_week)

		self.next_week = QtGui.QPushButton(Form)
		self.next_week.setMinimumSize(QtCore.QSize(25, 0))
		self.next_week.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.next_week.setFlat(False)
		self.next_week.setObjectName(_fromUtf8("next_week"))
		self.horizontalLayout_6.addWidget(self.next_week)
		self.verticalLayout_5.addLayout(self.horizontalLayout_6)
		self.horizontalLayout_8.addLayout(self.verticalLayout_5)

		self.verticalLayout_3 = QtGui.QVBoxLayout()
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.today = QtGui.QPushButton(Form)
		self.today.setMaximumSize(QtCore.QSize(69, 16777215))

		font = QtGui.QFont()
		font.setBold(True)
		font.setWeight(75)
		self.today.setFont(font)
		self.today.setFlat(True)
		self.today.setObjectName(_fromUtf8("today"))
		self.verticalLayout_3.addWidget(self.today)

		self.w_day = QtGui.QComboBox(Form)
		self.w_day.setObjectName(_fromUtf8("w_day"))
		self.w_day.addItem(_fromUtf8(""))
		self.w_day.setItemText(0, _fromUtf8(""))
		self.w_day.addItem(_fromUtf8(""))
		self.w_day.addItem(_fromUtf8(""))
		self.w_day.addItem(_fromUtf8(""))
		self.w_day.addItem(_fromUtf8(""))
		self.w_day.addItem(_fromUtf8(""))
		self.w_day.addItem(_fromUtf8(""))
		self.w_day.addItem(_fromUtf8(""))
		self.w_day.addItem(_fromUtf8(""))
		self.w_day.addItem(_fromUtf8(""))
		self.w_day.addItem(_fromUtf8(""))
		self.verticalLayout_3.addWidget(self.w_day)

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setSpacing(1)
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.prev_day = QtGui.QPushButton(Form)
		self.prev_day.setMinimumSize(QtCore.QSize(25, 0))
		self.prev_day.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.prev_day.setFlat(False)
		self.prev_day.setObjectName(_fromUtf8("prev_day"))
		self.horizontalLayout_5.addWidget(self.prev_day)

		self.next_day = QtGui.QPushButton(Form)
		self.next_day.setMinimumSize(QtCore.QSize(25, 0))
		self.next_day.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.next_day.setFlat(False)
		self.next_day.setObjectName(_fromUtf8("next_day"))
		self.horizontalLayout_5.addWidget(self.next_day)
		self.verticalLayout_3.addLayout(self.horizontalLayout_5)
		self.horizontalLayout_8.addLayout(self.verticalLayout_3)
		self.verticalLayout_7.addLayout(self.horizontalLayout_8)

		self.separator2 = QtGui.QFrame(Form)
		self.separator2.setFrameShape(QtGui.QFrame.HLine)
		self.separator2.setFrameShadow(QtGui.QFrame.Sunken)
		self.separator2.setObjectName(_fromUtf8("separator2"))
		self.verticalLayout_7.addWidget(self.separator2)

		self.widget = QtGui.QWidget(Form)
		self.widget.setEnabled(True)
		self.widget.setObjectName(_fromUtf8("widget"))

		self.verticalLayout_4 = QtGui.QVBoxLayout(self.widget)
		self.verticalLayout_4.setMargin(0)
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.widget_2 = QtGui.QWidget(self.widget)
		self.widget_2.setMaximumSize(QtCore.QSize(80, 16777215))
		self.widget_2.setObjectName(_fromUtf8("widget_2"))

		self.verticalLayout = QtGui.QVBoxLayout(self.widget_2)
		self.verticalLayout.setMargin(0)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.label = QtGui.QLabel(self.widget_2)
		self.label.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.label.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label.setObjectName(_fromUtf8("label"))
		self.verticalLayout.addWidget(self.label)

		self.label_2 = QtGui.QLabel(self.widget_2)
		self.label_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_2.setObjectName(_fromUtf8("label_2"))
		self.verticalLayout.addWidget(self.label_2)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		spacerItem = QtGui.QSpacerItem(555, 20, QtGui.QSizePolicy.Maximum, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem)

		self.w_end_date_enable = QtGui.QCheckBox(self.widget_2)
		self.w_end_date_enable.setMaximumSize(QtCore.QSize(54, 16777215))
		self.w_end_date_enable.setObjectName(_fromUtf8("w_end_date_enable"))
		self.horizontalLayout_2.addWidget(self.w_end_date_enable)
		self.verticalLayout.addLayout(self.horizontalLayout_2)
		self.horizontalLayout.addWidget(self.widget_2)

		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.w_dateRange = QtGui.QComboBox(self.widget)
		self.w_dateRange.setObjectName(_fromUtf8("w_dateRange"))
		self.w_dateRange.addItem(_fromUtf8(""))
		self.w_dateRange.setItemText(0, _fromUtf8(""))
		self.w_dateRange.addItem(_fromUtf8(""))
		self.w_dateRange.addItem(_fromUtf8(""))
		self.w_dateRange.addItem(_fromUtf8(""))
		self.w_dateRange.addItem(_fromUtf8(""))
		self.w_dateRange.addItem(_fromUtf8(""))
		self.w_dateRange.addItem(_fromUtf8(""))
		self.w_dateRange.setItemText(6, _fromUtf8(""))
		self.w_dateRange.addItem(_fromUtf8(""))
		self.w_dateRange.addItem(_fromUtf8(""))
		self.w_dateRange.addItem(_fromUtf8(""))
		self.w_dateRange.addItem(_fromUtf8(""))
		self.w_dateRange.addItem(_fromUtf8(""))
		self.w_dateRange.addItem(_fromUtf8(""))
		self.verticalLayout_2.addWidget(self.w_dateRange)

		self.w_start_date = QtGui.QDateEdit(self.widget)
		self.w_start_date.setMinimumSize(QtCore.QSize(101, 0))
		self.w_start_date.setDateTime(QtCore.QDateTime(QtCore.QDate(1940, 4, 9), QtCore.QTime(0, 0, 0)))
		self.w_start_date.setDate(QtCore.QDate(1940, 4, 9))
		self.w_start_date.setCalendarPopup(True)
		self.w_start_date.setObjectName(_fromUtf8("w_start_date"))
		self.verticalLayout_2.addWidget(self.w_start_date)

		self.w_end_date = QtGui.QDateEdit(self.widget)
		self.w_end_date.setEnabled(False)
		self.w_end_date.setMinimumSize(QtCore.QSize(101, 0))
		self.w_end_date.setDateTime(QtCore.QDateTime(QtCore.QDate(1945, 5, 8), QtCore.QTime(0, 0, 0)))
		self.w_end_date.setDate(QtCore.QDate(1945, 5, 8))
		self.w_end_date.setCalendarPopup(True)
		self.w_end_date.setObjectName(_fromUtf8("w_end_date"))
		self.verticalLayout_2.addWidget(self.w_end_date)
		self.horizontalLayout.addLayout(self.verticalLayout_2)
		self.verticalLayout_4.addLayout(self.horizontalLayout)
		self.verticalLayout_7.addWidget(self.widget)

		self.line = QtGui.QFrame(Form)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))
		self.verticalLayout_7.addWidget(self.line)

		self.calendarStart = QtGui.QCalendarWidget(Form)
		self.calendarStart.setObjectName(_fromUtf8("calendarStart"))
		self.verticalLayout_7.addWidget(self.calendarStart)

		self.calendarEnd = QtGui.QCalendarWidget(Form)
		self.calendarEnd.setObjectName(_fromUtf8("calendarEnd"))
		self.verticalLayout_7.addWidget(self.calendarEnd)

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.l_column = QtGui.QLabel(Form)
		self.l_column.setMaximumSize(QtCore.QSize(70, 16777215))
		self.l_column.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_column.setObjectName(_fromUtf8("l_column"))
		self.horizontalLayout_4.addWidget(self.l_column)

		self.w_filter_column = QtGui.QComboBox(Form)
		self.w_filter_column.setObjectName(_fromUtf8("w_filter_column"))
		self.w_filter_column.addItem(_fromUtf8(""))
		self.w_filter_column.addItem(_fromUtf8(""))
		self.w_filter_column.addItem(_fromUtf8(""))
		self.horizontalLayout_4.addWidget(self.w_filter_column)
		self.verticalLayout_7.addLayout(self.horizontalLayout_4)

		self.debugBoooBoo = QtGui.QPlainTextEdit(Form)
		self.debugBoooBoo.setMinimumSize(QtCore.QSize(0, 130))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Courier"))
		self.debugBoooBoo.setFont(font)
		self.debugBoooBoo.setLineWrapMode(QtGui.QPlainTextEdit.NoWrap)
		self.debugBoooBoo.setObjectName(_fromUtf8("debugBoooBoo"))
		self.verticalLayout_7.addWidget(self.debugBoooBoo)

		self.w_before_after = QtGui.QComboBox(Form)
		self.w_before_after.setMaximumSize(QtCore.QSize(16777215, 70))
		self.w_before_after.setObjectName(_fromUtf8("w_before_after"))
		self.w_before_after.addItem(_fromUtf8(""))
		self.w_before_after.addItem(_fromUtf8(""))
		self.w_before_after.addItem(_fromUtf8(""))
		self.verticalLayout_7.addWidget(self.w_before_after)

		self.retranslateUi(Form)
		self.w_dateRange.setCurrentIndex(2)
		self.w_before_after.setCurrentIndex(2)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.enableFilters.setText(_translate("Form", "Search by Date", None))
		self.debug_saveStateButton.setToolTip(_translate("Form", "Save box state (debug only)", None))
		self.debug_saveStateButton.setWhatsThis(_translate("Form", "debug", None))
		self.debug_saveStateButton.setText(_translate("Form", "s", None))
		self.debug_applyStateButton.setToolTip(_translate("Form", "Apply box state (debug only)", None))
		self.debug_applyStateButton.setWhatsThis(_translate("Form", "debug", None))
		self.debug_applyStateButton.setText(_translate("Form", "a", None))
		self.debug_applyDefaultStateButton.setToolTip(_translate("Form", "Apply default box state (debug only)", None))
		self.debug_applyDefaultStateButton.setWhatsThis(_translate("Form", "debug", None))
		self.debug_applyDefaultStateButton.setText(_translate("Form", "d", None))
		self.showDebugWidgets.setToolTip(_translate("Form", "Apply default box state (debug only)", None))
		self.this_month.setText(_translate("Form", "Month", None))
		self.w_month.setItemText(1, _translate("Form", "January", None))
		self.w_month.setItemText(2, _translate("Form", "February", None))
		self.w_month.setItemText(3, _translate("Form", "March", None))
		self.w_month.setItemText(4, _translate("Form", "April", None))
		self.w_month.setItemText(5, _translate("Form", "May", None))
		self.w_month.setItemText(6, _translate("Form", "June", None))
		self.w_month.setItemText(7, _translate("Form", "July", None))
		self.w_month.setItemText(8, _translate("Form", "August", None))
		self.w_month.setItemText(9, _translate("Form", "September", None))
		self.w_month.setItemText(10, _translate("Form", "October", None))
		self.w_month.setItemText(11, _translate("Form", "November", None))
		self.w_month.setItemText(12, _translate("Form", "December", None))
		self.prev_month.setToolTip(_translate("Form", "Step through months", None))
		self.prev_month.setStatusTip(_translate("Form", "Step through months", None))
		self.prev_month.setText(_translate("Form", "<", None))
		self.next_month.setToolTip(_translate("Form", "Step through months", None))
		self.next_month.setStatusTip(_translate("Form", "Step through months", None))
		self.next_month.setText(_translate("Form", ">", None))
		self.this_week.setText(_translate("Form", "Week", None))
		self.w_week.setItemText(1, _translate("Form", "1", None))
		self.w_week.setItemText(2, _translate("Form", "2", None))
		self.w_week.setItemText(3, _translate("Form", "3", None))
		self.w_week.setItemText(4, _translate("Form", "4", None))
		self.w_week.setItemText(5, _translate("Form", "5", None))
		self.w_week.setItemText(6, _translate("Form", "6", None))
		self.w_week.setItemText(7, _translate("Form", "7", None))
		self.w_week.setItemText(8, _translate("Form", "8", None))
		self.w_week.setItemText(9, _translate("Form", "9", None))
		self.w_week.setItemText(10, _translate("Form", "10", None))
		self.w_week.setItemText(11, _translate("Form", "11", None))
		self.w_week.setItemText(12, _translate("Form", "12", None))
		self.w_week.setItemText(13, _translate("Form", "13", None))
		self.prev_week.setToolTip(_translate("Form", "Step through weeks", None))
		self.prev_week.setStatusTip(_translate("Form", "Step through weeks", None))
		self.prev_week.setText(_translate("Form", "<", None))
		self.next_week.setToolTip(_translate("Form", "Step through weeks", None))
		self.next_week.setStatusTip(_translate("Form", "Step through weeks", None))
		self.next_week.setText(_translate("Form", ">", None))
		self.today.setText(_translate("Form", "Day", None))
		self.w_day.setItemText(1, _translate("Form", "1", None))
		self.w_day.setItemText(2, _translate("Form", "2", None))
		self.w_day.setItemText(3, _translate("Form", "3", None))
		self.w_day.setItemText(4, _translate("Form", "4", None))
		self.w_day.setItemText(5, _translate("Form", "5", None))
		self.w_day.setItemText(6, _translate("Form", "6", None))
		self.w_day.setItemText(7, _translate("Form", "7", None))
		self.w_day.setItemText(8, _translate("Form", "8", None))
		self.w_day.setItemText(9, _translate("Form", "9", None))
		self.w_day.setItemText(10, _translate("Form", "10", None))
		self.prev_day.setToolTip(_translate("Form", "Step through days", None))
		self.prev_day.setStatusTip(_translate("Form", "Step through days", None))
		self.prev_day.setText(_translate("Form", "<", None))
		self.next_day.setToolTip(_translate("Form", "Step through days", None))
		self.next_day.setStatusTip(_translate("Form", "Step through days", None))
		self.next_day.setText(_translate("Form", ">", None))
		self.label.setText(_translate("Form", "Range:", None))
		self.label_2.setText(_translate("Form", "From ", None))
		self.w_end_date_enable.setText(_translate("Form", "Until", None))
		self.w_dateRange.setItemText(1, _translate("Form", "This Year", None))
		self.w_dateRange.setItemText(2, _translate("Form", "This Month", None))
		self.w_dateRange.setItemText(3, _translate("Form", "This Week", None))
		self.w_dateRange.setItemText(4, _translate("Form", "Yesterday", None))
		self.w_dateRange.setItemText(5, _translate("Form", "Today", None))
		self.w_dateRange.setItemText(7, _translate("Form", "January", None))
		self.w_dateRange.setItemText(8, _translate("Form", "February", None))
		self.w_dateRange.setItemText(9, _translate("Form", "March", None))
		self.w_dateRange.setItemText(10, _translate("Form", "April", None))
		self.w_dateRange.setItemText(11, _translate("Form", "May", None))
		self.w_dateRange.setItemText(12, _translate("Form", "June", None))
		self.w_start_date.setToolTip(_translate("Form", "Select the text for year, month or day and then\n"
"use the scroll wheel to cycle through values.\n"
"Click on the right to show the calendar.", None))
		self.w_start_date.setStatusTip(_translate("Form", "Select the text for year, month or day and then\\nuse the scroll wheel to cycle through values.\\nClick on the right to show the calendar.", None))
		self.w_start_date.setDisplayFormat(_translate("Form", "dd MMM, yyyy - dddd", None))
		self.w_end_date.setToolTip(_translate("Form", "Select the text for year, month or day and then\n"
"use the scroll wheel to cycle through values.\n"
"Click on the right to show the calendar.", None))
		self.w_end_date.setStatusTip(_translate("Form", "Select the text for year, month or day and then\\nuse the scroll wheel to cycle through values.\\nClick on the right to show the calendar.", None))
		self.w_end_date.setDisplayFormat(_translate("Form", "dd MMM, yyyy - dddd", None))
		self.l_column.setWhatsThis(_translate("Form", "debug", None))
		self.l_column.setText(_translate("Form", "Column", None))
		self.w_filter_column.setWhatsThis(_translate("Form", "debug", None))
		self.w_filter_column.setItemText(0, _translate("Form", "Date", None))
		self.w_filter_column.setItemText(1, _translate("Form", "Created At", None))
		self.w_filter_column.setItemText(2, _translate("Form", "Updated At", None))
		self.debugBoooBoo.setWhatsThis(_translate("Form", "debug", None))

		self.debugBoooBoo.setPlainText(_translate("Form", "before_after = \'On/After\',\n"

"dateRange\' = \',\n"

"enabled\' = True,\n"

"end_date\' = \'1945-05-08\',\n"

"end_date_enable\' = True,\n"

"filter_column\' = \'date\',\n"

"start_date\' = \'1940-04-09\'", None))
		self.w_before_after.setItemText(0, _translate("Form", "On/Before", None))
		self.w_before_after.setItemText(1, _translate("Form", "On", None))
		self.w_before_after.setItemText(2, _translate("Form", "On/After", None))


if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

