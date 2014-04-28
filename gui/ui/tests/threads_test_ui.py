# -*- coding: utf-8 -*-

# Form implementation generated from reading ui file 'threads_test.ui'
#
# Created: Tue Aug 06 16:34:15 2013
#      by: PyQt4 UI code generator 4.8.3
#
# WARNING! All changes made in this file will be lost!

from PyQt4 import QtCore, QtGui

try:
	utf = QtCore.QString.fromUtf8
except AttributeError:
	utf = lambda s: s

class Ui_Form(object):
	def setupUi(self, Form):

		Form.resize(498, 674)
		self.verticalLayout_5 = QtGui.QVBoxLayout(Form)

		self.horizontalLayout_5 = QtGui.QHBoxLayout()

		self.verticalLayout = QtGui.QVBoxLayout()

		self.horizontalLayout = QtGui.QHBoxLayout()

		self.checkBox_1 = QtGui.QCheckBox(Form)
		self.checkBox_1.setChecked(True)

		self.horizontalLayout.addWidget(self.checkBox_1)
		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)
		self.verticalLayout.addLayout(self.horizontalLayout)
		self.listWidget_1 = QtGui.QListWidget(Form)

		self.verticalLayout.addWidget(self.listWidget_1)
		self.horizontalLayout_8 = QtGui.QHBoxLayout()

		self.pushButton_1sec_1 = QtGui.QPushButton(Form)
		self.pushButton_1sec_1.setMaximumSize(QtCore.QSize(53, 16777215))

		self.horizontalLayout_8.addWidget(self.pushButton_1sec_1)
		self.pushButton_3sec_1 = QtGui.QPushButton(Form)
		self.pushButton_3sec_1.setMaximumSize(QtCore.QSize(53, 16777215))

		self.horizontalLayout_8.addWidget(self.pushButton_3sec_1)
		self.pushButton_5sec_1 = QtGui.QPushButton(Form)
		self.pushButton_5sec_1.setMaximumSize(QtCore.QSize(53, 16777215))

		self.horizontalLayout_8.addWidget(self.pushButton_5sec_1)
		self.pushButton_10sec_1 = QtGui.QPushButton(Form)
		self.pushButton_10sec_1.setMaximumSize(QtCore.QSize(53, 16777215))

		self.horizontalLayout_8.addWidget(self.pushButton_10sec_1)
		self.verticalLayout.addLayout(self.horizontalLayout_8)
		self.horizontalLayout_5.addLayout(self.verticalLayout)
		self.verticalLayout_2 = QtGui.QVBoxLayout()

		self.horizontalLayout_2 = QtGui.QHBoxLayout()

		self.checkBox_2 = QtGui.QCheckBox(Form)
		self.checkBox_2.setChecked(True)

		self.horizontalLayout_2.addWidget(self.checkBox_2)
		spacerItem1 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem1)
		self.verticalLayout_2.addLayout(self.horizontalLayout_2)
		self.listWidget_2 = QtGui.QListWidget(Form)

		self.verticalLayout_2.addWidget(self.listWidget_2)
		self.horizontalLayout_9 = QtGui.QHBoxLayout()

		self.pushButton_1sec_2 = QtGui.QPushButton(Form)
		self.pushButton_1sec_2.setMaximumSize(QtCore.QSize(53, 16777215))

		self.horizontalLayout_9.addWidget(self.pushButton_1sec_2)
		self.pushButton_3sec_2 = QtGui.QPushButton(Form)
		self.pushButton_3sec_2.setMaximumSize(QtCore.QSize(53, 16777215))

		self.horizontalLayout_9.addWidget(self.pushButton_3sec_2)
		self.pushButton_5sec_2 = QtGui.QPushButton(Form)
		self.pushButton_5sec_2.setMaximumSize(QtCore.QSize(53, 16777215))

		self.horizontalLayout_9.addWidget(self.pushButton_5sec_2)
		self.pushButton_10sec_2 = QtGui.QPushButton(Form)
		self.pushButton_10sec_2.setMaximumSize(QtCore.QSize(53, 16777215))

		self.horizontalLayout_9.addWidget(self.pushButton_10sec_2)
		self.verticalLayout_2.addLayout(self.horizontalLayout_9)
		self.horizontalLayout_5.addLayout(self.verticalLayout_2)
		self.verticalLayout_5.addLayout(self.horizontalLayout_5)
		self.horizontalLayout_6 = QtGui.QHBoxLayout()

		self.verticalLayout_3 = QtGui.QVBoxLayout()

		self.horizontalLayout_3 = QtGui.QHBoxLayout()

		self.checkBox_3 = QtGui.QCheckBox(Form)
		self.checkBox_3.setChecked(True)

		self.horizontalLayout_3.addWidget(self.checkBox_3)
		spacerItem2 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_3.addItem(spacerItem2)
		self.verticalLayout_3.addLayout(self.horizontalLayout_3)
		self.listWidget_3 = QtGui.QListWidget(Form)

		self.verticalLayout_3.addWidget(self.listWidget_3)
		self.horizontalLayout_10 = QtGui.QHBoxLayout()

		self.pushButton_1sec_3 = QtGui.QPushButton(Form)
		self.pushButton_1sec_3.setMaximumSize(QtCore.QSize(53, 16777215))

		self.horizontalLayout_10.addWidget(self.pushButton_1sec_3)
		self.pushButton_3sec_3 = QtGui.QPushButton(Form)
		self.pushButton_3sec_3.setMaximumSize(QtCore.QSize(53, 16777215))

		self.horizontalLayout_10.addWidget(self.pushButton_3sec_3)
		self.pushButton_5sec_3 = QtGui.QPushButton(Form)
		self.pushButton_5sec_3.setMaximumSize(QtCore.QSize(53, 16777215))

		self.horizontalLayout_10.addWidget(self.pushButton_5sec_3)
		self.pushButton_10sec_3 = QtGui.QPushButton(Form)
		self.pushButton_10sec_3.setMaximumSize(QtCore.QSize(53, 16777215))

		self.horizontalLayout_10.addWidget(self.pushButton_10sec_3)
		self.verticalLayout_3.addLayout(self.horizontalLayout_10)
		self.horizontalLayout_6.addLayout(self.verticalLayout_3)
		self.verticalLayout_4 = QtGui.QVBoxLayout()

		self.horizontalLayout_4 = QtGui.QHBoxLayout()

		self.checkBox_4 = QtGui.QCheckBox(Form)
		self.checkBox_4.setChecked(True)

		self.horizontalLayout_4.addWidget(self.checkBox_4)
		spacerItem3 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_4.addItem(spacerItem3)
		self.verticalLayout_4.addLayout(self.horizontalLayout_4)
		self.listWidget_4 = QtGui.QListWidget(Form)

		self.verticalLayout_4.addWidget(self.listWidget_4)
		self.horizontalLayout_11 = QtGui.QHBoxLayout()

		self.pushButton_1sec_4 = QtGui.QPushButton(Form)
		self.pushButton_1sec_4.setMaximumSize(QtCore.QSize(53, 16777215))

		self.horizontalLayout_11.addWidget(self.pushButton_1sec_4)
		self.pushButton_3sec_4 = QtGui.QPushButton(Form)
		self.pushButton_3sec_4.setMaximumSize(QtCore.QSize(53, 16777215))

		self.horizontalLayout_11.addWidget(self.pushButton_3sec_4)
		self.pushButton_5sec_4 = QtGui.QPushButton(Form)
		self.pushButton_5sec_4.setMaximumSize(QtCore.QSize(53, 16777215))

		self.horizontalLayout_11.addWidget(self.pushButton_5sec_4)
		self.pushButton_10sec_4 = QtGui.QPushButton(Form)
		self.pushButton_10sec_4.setMaximumSize(QtCore.QSize(53, 16777215))

		self.horizontalLayout_11.addWidget(self.pushButton_10sec_4)
		self.verticalLayout_4.addLayout(self.horizontalLayout_11)
		self.horizontalLayout_6.addLayout(self.verticalLayout_4)
		self.verticalLayout_5.addLayout(self.horizontalLayout_6)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(QtGui.QApplication.translate("Form", "Form", None, QtGui.QApplication.UnicodeUTF8))
		self.checkBox_1.setText(QtGui.QApplication.translate("Form", "Thread 1", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_1sec_1.setText(QtGui.QApplication.translate("Form", "1 sec", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_3sec_1.setText(QtGui.QApplication.translate("Form", "3 sec", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_5sec_1.setText(QtGui.QApplication.translate("Form", "5 sec", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_10sec_1.setText(QtGui.QApplication.translate("Form", "10 sec", None, QtGui.QApplication.UnicodeUTF8))
		self.checkBox_2.setText(QtGui.QApplication.translate("Form", "Thread 2", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_1sec_2.setText(QtGui.QApplication.translate("Form", "1 sec", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_3sec_2.setText(QtGui.QApplication.translate("Form", "3 sec", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_5sec_2.setText(QtGui.QApplication.translate("Form", "5 sec", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_10sec_2.setText(QtGui.QApplication.translate("Form", "10 sec", None, QtGui.QApplication.UnicodeUTF8))
		self.checkBox_3.setText(QtGui.QApplication.translate("Form", "Thread 3", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_1sec_3.setText(QtGui.QApplication.translate("Form", "1 sec", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_3sec_3.setText(QtGui.QApplication.translate("Form", "3 sec", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_5sec_3.setText(QtGui.QApplication.translate("Form", "5 sec", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_10sec_3.setText(QtGui.QApplication.translate("Form", "10 sec", None, QtGui.QApplication.UnicodeUTF8))
		self.checkBox_4.setText(QtGui.QApplication.translate("Form", "Thread 4", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_1sec_4.setText(QtGui.QApplication.translate("Form", "1 sec", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_3sec_4.setText(QtGui.QApplication.translate("Form", "3 sec", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_5sec_4.setText(QtGui.QApplication.translate("Form", "5 sec", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_10sec_4.setText(QtGui.QApplication.translate("Form", "10 sec", None, QtGui.QApplication.UnicodeUTF8))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

