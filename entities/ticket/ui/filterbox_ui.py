# -*- coding: utf-8 -*-

# Form implementation generated from reading ui file 'filterbox.ui'
#
# Created: Wed Oct 30 16:20:16 2013
#      by: PyQt4 UI code generator 4.8.3
#
# WARNING! All changes made in this file will be lost!

from qshot.qt import QtCore, QtGui

try:
	utf = QtCore.QString.fromUtf8
except AttributeError:
	utf = lambda s: s

tr = QtGui.QApplication.translate
utf8 = QtGui.QApplication.UnicodeUTF8


class Ui_Form(object):
	def setupUi(self, Form):
		Form.resize(211, 312)

		self.verticalLayout_2 = QtGui.QVBoxLayout(Form)

		self.checkBox_4 = QtGui.QCheckBox(Form)
		self.verticalLayout_2.addWidget(self.checkBox_4)

		self.frame = QtGui.QFrame(Form)
		self.frame.setEnabled(False)
		self.frame.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame.setFrameShadow(QtGui.QFrame.Raised)

		self.verticalLayout = QtGui.QVBoxLayout(self.frame)
		self.verticalLayout.setMargin(0)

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
		self.verticalLayout.addWidget(self.line_14)

		self.checkBox_5 = QtGui.QCheckBox(self.frame)
		self.checkBox_5.setChecked(True)
		self.verticalLayout.addWidget(self.checkBox_5)

		self.horizontalLayout = QtGui.QHBoxLayout()

		self.label = QtGui.QLabel(self.frame)
		self.label.setMaximumSize(QtCore.QSize(35, 16777215))
		self.horizontalLayout.addWidget(self.label)

		self.comboBox = QtGui.QComboBox(self.frame)
		self.horizontalLayout.addWidget(self.comboBox)
		self.verticalLayout.addLayout(self.horizontalLayout)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()

		self.label_3 = QtGui.QLabel(self.frame)
		self.label_3.setMaximumSize(QtCore.QSize(35, 16777215))
		self.horizontalLayout_2.addWidget(self.label_3)

		self.comboBox_2 = QtGui.QComboBox(self.frame)
		self.horizontalLayout_2.addWidget(self.comboBox_2)
		self.verticalLayout.addLayout(self.horizontalLayout_2)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()

		self.label_2 = QtGui.QLabel(self.frame)
		self.label_2.setMinimumSize(QtCore.QSize(35, 0))
		self.label_2.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.horizontalLayout_3.addWidget(self.label_2)

		self.comboBox_3 = QtGui.QComboBox(self.frame)
		self.comboBox_3.setMaximumSize(QtCore.QSize(57, 16777215))
		self.comboBox_3.addItem(utf(""))
		self.comboBox_3.addItem(utf(""))
		self.comboBox_3.addItem(utf(""))
		self.horizontalLayout_3.addWidget(self.comboBox_3)

		self.dateEdit = QtGui.QDateEdit(self.frame)
		self.dateEdit.setDate(QtCore.QDate(2013, 10, 13))
		self.dateEdit.setCurrentSection(QtGui.QDateTimeEdit.YearSection)
		self.dateEdit.setCalendarPopup(True)
		self.horizontalLayout_3.addWidget(self.dateEdit)
		self.verticalLayout.addLayout(self.horizontalLayout_3)

		self.label_4 = QtGui.QLabel(self.frame)
		self.verticalLayout.addWidget(self.label_4)

		self.plainTextEdit = QtGui.QPlainTextEdit(self.frame)
		self.plainTextEdit.setMaximumSize(QtCore.QSize(16777215, 200))
		self.verticalLayout.addWidget(self.plainTextEdit)
		self.verticalLayout_2.addWidget(self.frame)

		self.retranslateUi(Form)
		QtCore.QObject.connect(self.checkBox_4, QtCore.SIGNAL(utf("clicked(bool)")), self.frame.setEnabled)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(tr("Form", "Form", None, utf8))
		self.checkBox_4.setText(tr("Form", "Search Notes", None, utf8))
		self.checkBox_5.setText(tr("Form", "Open Notes Only", None, utf8))
		self.label.setText(tr("Form", "Author", None, utf8))
		self.label_3.setText(tr("Form", "Status", None, utf8))
		self.label_2.setText(tr("Form", "Date", None, utf8))
		self.comboBox_3.setItemText(0, tr("Form", "before", None, utf8))
		self.comboBox_3.setItemText(1, tr("Form", "on", None, utf8))
		self.comboBox_3.setItemText(2, tr("Form", "after", None, utf8))
		self.label_4.setText(tr("Form", "Note text", None, utf8))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	app.setStyle("Plastique")
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

