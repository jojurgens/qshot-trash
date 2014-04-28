# -*- coding: utf-8 -*-

# Form implementation generated from reading ui file 'filter_versions.ui'
#
# Created: Fri Jun 07 13:19:03 2013
#      by: PyQt4 UI code generator 4.8.3
#
# WARNING! All changes made in this file will be lost!

from PyQt4 import QtCore, QtGui

try:
	utf = QtCore.QString.fromUtf8
except AttributeError:
	utf = lambda s: s

class Ui_Frame(object):
	def setupUi(self, Frame):

		Frame.resize(202, 209)
		Frame.setFrameShape(QtGui.QFrame.NoFrame)
		Frame.setFrameShadow(QtGui.QFrame.Raised)
		self.verticalLayout_2 = QtGui.QVBoxLayout(Frame)
		self.verticalLayout_2.setMargin(0)

		self.checkBox_14 = QtGui.QCheckBox(Frame)
		self.checkBox_14.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.checkBox_14.setChecked(True)

		self.verticalLayout_2.addWidget(self.checkBox_14)
		self.horizontalLayout_5 = QtGui.QHBoxLayout()

		self.radioButton = QtGui.QRadioButton(Frame)

		self.buttonGroup = QtGui.QButtonGroup(Frame)

		self.buttonGroup.addButton(self.radioButton)
		self.horizontalLayout_5.addWidget(self.radioButton)
		self.radioButton_2 = QtGui.QRadioButton(Frame)
		self.radioButton_2.setChecked(True)

		self.buttonGroup.addButton(self.radioButton_2)
		self.horizontalLayout_5.addWidget(self.radioButton_2)
		self.verticalLayout_2.addLayout(self.horizontalLayout_5)
		self.horizontalLayout_2 = QtGui.QHBoxLayout()

		self.radioButton_8 = QtGui.QRadioButton(Frame)

		self.buttonGroup.addButton(self.radioButton_8)
		self.horizontalLayout_2.addWidget(self.radioButton_8)
		self.radioButton_7 = QtGui.QRadioButton(Frame)

		self.buttonGroup.addButton(self.radioButton_7)
		self.horizontalLayout_2.addWidget(self.radioButton_7)
		self.verticalLayout_2.addLayout(self.horizontalLayout_2)
		self.line_2 = QtGui.QFrame(Frame)
		self.line_2.setFrameShape(QtGui.QFrame.HLine)
		self.line_2.setFrameShadow(QtGui.QFrame.Sunken)

		self.verticalLayout_2.addWidget(self.line_2)
		self.horizontalLayout_6 = QtGui.QHBoxLayout()

		self.label = QtGui.QLabel(Frame)

		self.horizontalLayout_6.addWidget(self.label)
		self.comboBox = QtGui.QComboBox(Frame)

		self.comboBox.addItem(utf(""))
		self.comboBox.addItem(utf(""))
		self.comboBox.addItem(utf(""))
		self.comboBox.addItem(utf(""))
		self.comboBox.addItem(utf(""))
		self.comboBox.addItem(utf(""))
		self.horizontalLayout_6.addWidget(self.comboBox)
		self.verticalLayout_2.addLayout(self.horizontalLayout_6)
		self.line = QtGui.QFrame(Frame)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)

		self.verticalLayout_2.addWidget(self.line)
		self.checkBox_13 = QtGui.QCheckBox(Frame)
		self.checkBox_13.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.checkBox_13.setChecked(True)

		self.verticalLayout_2.addWidget(self.checkBox_13)
		self.frame = QtGui.QFrame(Frame)
		self.frame.setEnabled(False)
		self.frame.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame.setFrameShadow(QtGui.QFrame.Raised)

		self.verticalLayout = QtGui.QVBoxLayout(self.frame)
		self.verticalLayout.setMargin(0)

		self.horizontalLayout = QtGui.QHBoxLayout()

		self.radioButton_5 = QtGui.QRadioButton(self.frame)

		self.horizontalLayout.addWidget(self.radioButton_5)
		self.radioButton_4 = QtGui.QRadioButton(self.frame)

		self.horizontalLayout.addWidget(self.radioButton_4)
		self.radioButton_6 = QtGui.QRadioButton(self.frame)
		self.radioButton_6.setChecked(True)

		self.horizontalLayout.addWidget(self.radioButton_6)
		self.verticalLayout.addLayout(self.horizontalLayout)
		self.horizontalLayout_7 = QtGui.QHBoxLayout()

		self.comboBox_22 = QtGui.QComboBox(self.frame)
		self.comboBox_22.setEnabled(False)
		self.comboBox_22.setMaximumSize(QtCore.QSize(91, 16777215))

		self.comboBox_22.addItem(utf(""))
		self.comboBox_22.addItem(utf(""))
		self.comboBox_22.addItem(utf(""))
		self.comboBox_22.addItem(utf(""))
		self.comboBox_22.addItem(utf(""))
		self.comboBox_22.addItem(utf(""))
		self.comboBox_22.addItem(utf(""))
		self.horizontalLayout_7.addWidget(self.comboBox_22)
		self.dateEdit_7 = QtGui.QDateEdit(self.frame)
		self.dateEdit_7.setEnabled(False)
		self.dateEdit_7.setCalendarPopup(True)

		self.horizontalLayout_7.addWidget(self.dateEdit_7)
		self.verticalLayout.addLayout(self.horizontalLayout_7)
		self.verticalLayout_2.addWidget(self.frame)

		self.retranslateUi(Frame)
		QtCore.QObject.connect(self.checkBox_14, QtCore.SIGNAL(utf("clicked(bool)")), self.radioButton.setEnabled)
		QtCore.QObject.connect(self.checkBox_14, QtCore.SIGNAL(utf("clicked(bool)")), self.radioButton_2.setEnabled)
		QtCore.QObject.connect(self.checkBox_14, QtCore.SIGNAL(utf("clicked(bool)")), self.radioButton_8.setEnabled)
		QtCore.QObject.connect(self.checkBox_14, QtCore.SIGNAL(utf("clicked(bool)")), self.radioButton_7.setEnabled)
		QtCore.QObject.connect(self.checkBox_13, QtCore.SIGNAL(utf("clicked(bool)")), self.frame.setEnabled)
		QtCore.QMetaObject.connectSlotsByName(Frame)

	def retranslateUi(self, Frame):
		Frame.setWindowTitle(QtGui.QApplication.translate("Frame", "Frame", None, QtGui.QApplication.UnicodeUTF8))
		self.checkBox_14.setText(QtGui.QApplication.translate("Frame", "Status", None, QtGui.QApplication.UnicodeUTF8))
		self.radioButton.setText(QtGui.QApplication.translate("Frame", "Exists", None, QtGui.QApplication.UnicodeUTF8))
		self.radioButton_2.setText(QtGui.QApplication.translate("Frame", "Missing", None, QtGui.QApplication.UnicodeUTF8))
		self.radioButton_8.setText(QtGui.QApplication.translate("Frame", "In Progress", None, QtGui.QApplication.UnicodeUTF8))
		self.radioButton_7.setText(QtGui.QApplication.translate("Frame", "Incomplete", None, QtGui.QApplication.UnicodeUTF8))
		self.label.setText(QtGui.QApplication.translate("Frame", "Errors:", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox.setItemText(0, QtGui.QApplication.translate("Frame", "Multiple Imseqs in Folder", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox.setItemText(1, QtGui.QApplication.translate("Frame", "Proxy/Fullres Mismatch", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox.setItemText(2, QtGui.QApplication.translate("Frame", "None", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox.setItemText(3, QtGui.QApplication.translate("Frame", "Any", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox.setItemText(4, QtGui.QApplication.translate("Frame", "Missing Frames", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox.setItemText(5, QtGui.QApplication.translate("Frame", "Other", None, QtGui.QApplication.UnicodeUTF8))
		self.checkBox_13.setText(QtGui.QApplication.translate("Frame", "Rendered", None, QtGui.QApplication.UnicodeUTF8))
		self.radioButton_5.setText(QtGui.QApplication.translate("Frame", "During", None, QtGui.QApplication.UnicodeUTF8))
		self.radioButton_4.setText(QtGui.QApplication.translate("Frame", "Before", None, QtGui.QApplication.UnicodeUTF8))
		self.radioButton_6.setText(QtGui.QApplication.translate("Frame", "After", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_22.setItemText(0, QtGui.QApplication.translate("Frame", "yesterday", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_22.setItemText(1, QtGui.QApplication.translate("Frame", "today", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_22.setItemText(2, QtGui.QApplication.translate("Frame", "tomorrow", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_22.setItemText(3, QtGui.QApplication.translate("Frame", "previous week", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_22.setItemText(4, QtGui.QApplication.translate("Frame", "next week", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_22.setItemText(5, QtGui.QApplication.translate("Frame", "this week", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_22.setItemText(6, QtGui.QApplication.translate("Frame", "this month", None, QtGui.QApplication.UnicodeUTF8))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Frame = QtGui.QFrame()
	ui = Ui_Frame()
	ui.setupUi(Frame)
	Frame.show()
	sys.exit(app.exec_())

