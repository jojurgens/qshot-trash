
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
		Form.resize(211, 312)

		self.verticalLayout_2 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.checkBox_4 = QtGui.QCheckBox(Form)
		self.checkBox_4.setObjectName(_fromUtf8("checkBox_4"))
		self.verticalLayout_2.addWidget(self.checkBox_4)

		self.frame = QtGui.QFrame(Form)
		self.frame.setEnabled(False)
		self.frame.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame.setFrameShadow(QtGui.QFrame.Raised)
		self.frame.setObjectName(_fromUtf8("frame"))

		self.verticalLayout = QtGui.QVBoxLayout(self.frame)
		self.verticalLayout.setMargin(0)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.line_14 = QtGui.QFrame(self.frame)

		palette = QtGui.QPalette()

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(102, 102, 102))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(102, 102, 102))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(102, 102, 102))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Window, brush)
		self.line_14.setPalette(palette)
		self.line_14.setFrameShape(QtGui.QFrame.HLine)
		self.line_14.setFrameShadow(QtGui.QFrame.Sunken)
		self.line_14.setObjectName(_fromUtf8("line_14"))
		self.verticalLayout.addWidget(self.line_14)

		self.checkBox_5 = QtGui.QCheckBox(self.frame)
		self.checkBox_5.setChecked(True)
		self.checkBox_5.setObjectName(_fromUtf8("checkBox_5"))
		self.verticalLayout.addWidget(self.checkBox_5)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.label = QtGui.QLabel(self.frame)
		self.label.setMaximumSize(QtCore.QSize(35, 16777215))
		self.label.setObjectName(_fromUtf8("label"))
		self.horizontalLayout.addWidget(self.label)

		self.comboBox = QtGui.QComboBox(self.frame)
		self.comboBox.setObjectName(_fromUtf8("comboBox"))
		self.horizontalLayout.addWidget(self.comboBox)
		self.verticalLayout.addLayout(self.horizontalLayout)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.label_3 = QtGui.QLabel(self.frame)
		self.label_3.setMaximumSize(QtCore.QSize(35, 16777215))
		self.label_3.setObjectName(_fromUtf8("label_3"))
		self.horizontalLayout_2.addWidget(self.label_3)

		self.comboBox_2 = QtGui.QComboBox(self.frame)
		self.comboBox_2.setObjectName(_fromUtf8("comboBox_2"))
		self.horizontalLayout_2.addWidget(self.comboBox_2)
		self.verticalLayout.addLayout(self.horizontalLayout_2)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.label_2 = QtGui.QLabel(self.frame)
		self.label_2.setMinimumSize(QtCore.QSize(35, 0))
		self.label_2.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.label_2.setObjectName(_fromUtf8("label_2"))
		self.horizontalLayout_3.addWidget(self.label_2)

		self.comboBox_3 = QtGui.QComboBox(self.frame)
		self.comboBox_3.setMaximumSize(QtCore.QSize(57, 16777215))
		self.comboBox_3.setObjectName(_fromUtf8("comboBox_3"))
		self.comboBox_3.addItem(_fromUtf8(""))
		self.comboBox_3.addItem(_fromUtf8(""))
		self.comboBox_3.addItem(_fromUtf8(""))
		self.horizontalLayout_3.addWidget(self.comboBox_3)

		self.dateEdit = QtGui.QDateEdit(self.frame)
		self.dateEdit.setDate(QtCore.QDate(2013, 10, 13))
		self.dateEdit.setCurrentSection(QtGui.QDateTimeEdit.YearSection)
		self.dateEdit.setCalendarPopup(True)
		self.dateEdit.setObjectName(_fromUtf8("dateEdit"))
		self.horizontalLayout_3.addWidget(self.dateEdit)
		self.verticalLayout.addLayout(self.horizontalLayout_3)

		self.label_4 = QtGui.QLabel(self.frame)
		self.label_4.setObjectName(_fromUtf8("label_4"))
		self.verticalLayout.addWidget(self.label_4)

		self.plainTextEdit = QtGui.QPlainTextEdit(self.frame)
		self.plainTextEdit.setMaximumSize(QtCore.QSize(16777215, 200))
		self.plainTextEdit.setObjectName(_fromUtf8("plainTextEdit"))
		self.verticalLayout.addWidget(self.plainTextEdit)
		self.verticalLayout_2.addWidget(self.frame)

		self.retranslateUi(Form)
		QtCore.QObject.connect(self.checkBox_4, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.frame.setEnabled)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.checkBox_4.setText(_translate("Form", "Search Notes", None))
		self.checkBox_5.setText(_translate("Form", "Open Notes Only", None))
		self.label.setText(_translate("Form", "Author", None))
		self.label_3.setText(_translate("Form", "Status", None))
		self.label_2.setText(_translate("Form", "Date", None))
		self.comboBox_3.setItemText(0, _translate("Form", "before", None))
		self.comboBox_3.setItemText(1, _translate("Form", "on", None))
		self.comboBox_3.setItemText(2, _translate("Form", "after", None))
		self.label_4.setText(_translate("Form", "Note text", None))


if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

