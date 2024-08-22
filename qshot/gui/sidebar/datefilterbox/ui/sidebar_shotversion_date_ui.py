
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
		Form.resize(234, 221)
		Form.setMaximumSize(QtCore.QSize(234, 16777215))

		self.verticalLayout_5 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.enableFilters = QtGui.QCheckBox(Form)
		self.enableFilters.setChecked(False)
		self.enableFilters.setObjectName(_fromUtf8("enableFilters"))
		self.verticalLayout_5.addWidget(self.enableFilters)

		self.line = QtGui.QFrame(Form)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))
		self.verticalLayout_5.addWidget(self.line)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.l_step = QtGui.QLabel(Form)
		self.l_step.setEnabled(True)
		self.l_step.setMaximumSize(QtCore.QSize(30, 16777215))
		self.l_step.setObjectName(_fromUtf8("l_step"))
		self.horizontalLayout_3.addWidget(self.l_step)

		self.w_step = StepCombo(Form)
		self.w_step.setEnabled(True)
		self.w_step.setObjectName(_fromUtf8("w_step"))
		self.horizontalLayout_3.addWidget(self.w_step)
		self.verticalLayout_5.addLayout(self.horizontalLayout_3)

		self.widget = QtGui.QWidget(Form)
		self.widget.setEnabled(True)
		self.widget.setObjectName(_fromUtf8("widget"))

		self.verticalLayout_4 = QtGui.QVBoxLayout(self.widget)
		self.verticalLayout_4.setMargin(0)
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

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

		spacerItem = QtGui.QSpacerItem(32, 20, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem)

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
		self.verticalLayout_5.addWidget(self.widget)

		self.line_2 = QtGui.QFrame(Form)
		self.line_2.setFrameShape(QtGui.QFrame.HLine)
		self.line_2.setFrameShadow(QtGui.QFrame.Sunken)
		self.line_2.setObjectName(_fromUtf8("line_2"))
		self.verticalLayout_5.addWidget(self.line_2)

		self.widget_2 = QtGui.QWidget(Form)
		self.widget_2.setObjectName(_fromUtf8("widget_2"))

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.widget_2)
		self.verticalLayout_2.setMargin(0)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.enableDateCompare = QtGui.QCheckBox(self.widget_2)
		self.enableDateCompare.setObjectName(_fromUtf8("enableDateCompare"))
		self.verticalLayout_2.addWidget(self.enableDateCompare)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.currentStep = QtGui.QComboBox(self.widget_2)
		self.currentStep.setEnabled(True)
		self.currentStep.setObjectName(_fromUtf8("currentStep"))
		self.currentStep.addItem(_fromUtf8(""))
		self.currentStep.addItem(_fromUtf8(""))
		self.currentStep.addItem(_fromUtf8(""))
		self.currentStep.addItem(_fromUtf8(""))
		self.currentStep.addItem(_fromUtf8(""))
		self.currentStep.addItem(_fromUtf8(""))
		self.currentStep.addItem(_fromUtf8(""))
		self.currentStep.addItem(_fromUtf8(""))
		self.horizontalLayout.addWidget(self.currentStep)

		self.compareWhat = QtGui.QComboBox(self.widget_2)
		self.compareWhat.setEnabled(True)
		self.compareWhat.setObjectName(_fromUtf8("compareWhat"))
		self.compareWhat.addItem(_fromUtf8(""))
		self.compareWhat.addItem(_fromUtf8(""))
		self.horizontalLayout.addWidget(self.compareWhat)

		self.otherStep = QtGui.QComboBox(self.widget_2)
		self.otherStep.setEnabled(True)
		self.otherStep.setObjectName(_fromUtf8("otherStep"))
		self.otherStep.addItem(_fromUtf8(""))
		self.otherStep.addItem(_fromUtf8(""))
		self.otherStep.addItem(_fromUtf8(""))
		self.otherStep.addItem(_fromUtf8(""))
		self.otherStep.addItem(_fromUtf8(""))
		self.otherStep.addItem(_fromUtf8(""))
		self.otherStep.addItem(_fromUtf8(""))
		self.otherStep.addItem(_fromUtf8(""))
		self.horizontalLayout.addWidget(self.otherStep)
		self.verticalLayout_2.addLayout(self.horizontalLayout)
		self.verticalLayout_5.addWidget(self.widget_2)

		self.horizontalLayout_6 = QtGui.QHBoxLayout()
		self.horizontalLayout_6.setSpacing(1)
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		spacerItem1 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_6.addItem(spacerItem1)

		self.enableMaxVersionAge = QtGui.QCheckBox(Form)
		self.enableMaxVersionAge.setChecked(True)
		self.enableMaxVersionAge.setAutoRepeatDelay(14)
		self.enableMaxVersionAge.setObjectName(_fromUtf8("enableMaxVersionAge"))
		self.horizontalLayout_6.addWidget(self.enableMaxVersionAge)

		self.maxVersionAge = QtGui.QSpinBox(Form)
		self.maxVersionAge.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.maxVersionAge.setPrefix(_fromUtf8(""))
		self.maxVersionAge.setMinimum(1)
		self.maxVersionAge.setMaximum(666)
		self.maxVersionAge.setProperty("value", 14)
		self.maxVersionAge.setObjectName(_fromUtf8("maxVersionAge"))
		self.horizontalLayout_6.addWidget(self.maxVersionAge)
		self.verticalLayout_5.addLayout(self.horizontalLayout_6)

		self.retranslateUi(Form)
		self.w_before_after.setCurrentIndex(2)
		self.compareWhat.setCurrentIndex(1)
		self.otherStep.setCurrentIndex(0)
		QtCore.QObject.connect(self.w_end_date_enable, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_end_date.setEnabled)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.enableFilters.setText(_translate("Form", "Search by Version Date", None))
		self.l_step.setText(_translate("Form", "Step", None))
		self.b_setThisMonth.setText(_translate("Form", "This Month", None))
		self.b_setThisWeek.setText(_translate("Form", "This Week", None))
		self.b_setToday.setText(_translate("Form", "Today", None))
		self.w_before_after.setItemText(0, _translate("Form", "On/Before", None))
		self.w_before_after.setItemText(1, _translate("Form", "On", None))
		self.w_before_after.setItemText(2, _translate("Form", "On/After", None))
		self.w_end_date_enable.setText(_translate("Form", "Until", None))
		self.widget_2.setToolTip(_translate("Form", "Searches for shots where a specified step, like animation, is newer than subsequent steps such as caching or rendering", None))
		self.widget_2.setStatusTip(_translate("Form", "Searches for shots where a specified step, like animation, is newer than subsequent steps such as caching or rendering", None))
		self.enableDateCompare.setText(_translate("Form", "Compare Step Dates", None))
		self.currentStep.setItemText(0, _translate("Form", "animatic", None))
		self.currentStep.setItemText(1, _translate("Form", "layout", None))
		self.currentStep.setItemText(2, _translate("Form", "block", None))
		self.currentStep.setItemText(3, _translate("Form", "anim", None))
		self.currentStep.setItemText(4, _translate("Form", "animcache", None))
		self.currentStep.setItemText(5, _translate("Form", "slaprender", None))
		self.currentStep.setItemText(6, _translate("Form", "render", None))
		self.currentStep.setItemText(7, _translate("Form", "comp", None))
		self.compareWhat.setItemText(0, _translate("Form", "Older than", None))
		self.compareWhat.setItemText(1, _translate("Form", "Newer than", None))
		self.otherStep.setItemText(0, _translate("Form", "animatic", None))
		self.otherStep.setItemText(1, _translate("Form", "layout", None))
		self.otherStep.setItemText(2, _translate("Form", "block", None))
		self.otherStep.setItemText(3, _translate("Form", "anim", None))
		self.otherStep.setItemText(4, _translate("Form", "animcache", None))
		self.otherStep.setItemText(5, _translate("Form", "slaprender", None))
		self.otherStep.setItemText(6, _translate("Form", "render", None))
		self.otherStep.setItemText(7, _translate("Form", "comp", None))
		self.enableMaxVersionAge.setText(_translate("Form", "Max Version Age:", None))
		self.maxVersionAge.setSuffix(_translate("Form", " days", None))

from qshot.gui.widgets.statusCombo import StepCombo

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

