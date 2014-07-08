# -*- coding: utf-8 -*-

# Form implementation generated from reading ui file 'threads.ui'
#
# Created: Sun Jun 30 13:19:55 2013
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

		Form.resize(1115, 781)
		self.verticalLayout_4 = QtGui.QVBoxLayout(Form)

		self.horizontalLayout_4 = QtGui.QHBoxLayout()

		self.verticalLayout = QtGui.QVBoxLayout()

		self.horizontalLayout = QtGui.QHBoxLayout()

		self.label_3 = QtGui.QLabel(Form)

		self.horizontalLayout.addWidget(self.label_3)
		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)
		self.verticalLayout.addLayout(self.horizontalLayout)
		self.listWidget_t1 = QtGui.QListWidget(Form)

		self.verticalLayout.addWidget(self.listWidget_t1)
		self.horizontalLayout_8 = QtGui.QHBoxLayout()

		spacerItem1 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_8.addItem(spacerItem1)
		self.pushButton_t1_add_1 = QtGui.QPushButton(Form)
		self.pushButton_t1_add_1.setMaximumSize(QtCore.QSize(53, 16777215))

		self.horizontalLayout_8.addWidget(self.pushButton_t1_add_1)
		self.pushButton_t1_add_10 = QtGui.QPushButton(Form)
		self.pushButton_t1_add_10.setMaximumSize(QtCore.QSize(53, 16777215))

		self.horizontalLayout_8.addWidget(self.pushButton_t1_add_10)
		self.pushButton_t1_pause = QtGui.QPushButton(Form)
		self.pushButton_t1_pause.setEnabled(False)
		self.pushButton_t1_pause.setMaximumSize(QtCore.QSize(53, 16777215))

		self.horizontalLayout_8.addWidget(self.pushButton_t1_pause)
		self.pushButton_t1_stop = QtGui.QPushButton(Form)
		self.pushButton_t1_stop.setMaximumSize(QtCore.QSize(53, 16777215))

		self.horizontalLayout_8.addWidget(self.pushButton_t1_stop)
		self.verticalLayout.addLayout(self.horizontalLayout_8)
		self.horizontalLayout_4.addLayout(self.verticalLayout)
		self.verticalLayout_2 = QtGui.QVBoxLayout()

		self.horizontalLayout_2 = QtGui.QHBoxLayout()

		self.label_4 = QtGui.QLabel(Form)

		self.horizontalLayout_2.addWidget(self.label_4)
		spacerItem2 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem2)
		self.verticalLayout_2.addLayout(self.horizontalLayout_2)
		self.listWidget_t2 = QtGui.QListWidget(Form)

		self.verticalLayout_2.addWidget(self.listWidget_t2)
		self.horizontalLayout_10 = QtGui.QHBoxLayout()

		spacerItem3 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_10.addItem(spacerItem3)
		self.pushButton_t2_add_1 = QtGui.QPushButton(Form)
		self.pushButton_t2_add_1.setMaximumSize(QtCore.QSize(53, 16777215))

		self.horizontalLayout_10.addWidget(self.pushButton_t2_add_1)
		self.pushButton_t2_add_10 = QtGui.QPushButton(Form)
		self.pushButton_t2_add_10.setMaximumSize(QtCore.QSize(53, 16777215))

		self.horizontalLayout_10.addWidget(self.pushButton_t2_add_10)
		self.pushButton_t2_pause = QtGui.QPushButton(Form)
		self.pushButton_t2_pause.setEnabled(False)
		self.pushButton_t2_pause.setMaximumSize(QtCore.QSize(53, 16777215))

		self.horizontalLayout_10.addWidget(self.pushButton_t2_pause)
		self.pushButton_t2_stop = QtGui.QPushButton(Form)
		self.pushButton_t2_stop.setMaximumSize(QtCore.QSize(53, 16777215))

		self.horizontalLayout_10.addWidget(self.pushButton_t2_stop)
		self.verticalLayout_2.addLayout(self.horizontalLayout_10)
		self.horizontalLayout_4.addLayout(self.verticalLayout_2)
		self.verticalLayout_6 = QtGui.QVBoxLayout()

		self.label_2 = QtGui.QLabel(Form)

		self.verticalLayout_6.addWidget(self.label_2)
		self.listWidget_queue_events = QtGui.QListWidget(Form)

		self.verticalLayout_6.addWidget(self.listWidget_queue_events)
		self.horizontalLayout_4.addLayout(self.verticalLayout_6)
		self.verticalLayout_3 = QtGui.QVBoxLayout()

		self.label = QtGui.QLabel(Form)

		self.verticalLayout_3.addWidget(self.label)
		self.listWidget_queued_items = QtGui.QListWidget(Form)
		self.listWidget_queued_items.setMinimumSize(QtCore.QSize(200, 0))
		self.listWidget_queued_items.setMaximumSize(QtCore.QSize(200, 16777215))

		self.verticalLayout_3.addWidget(self.listWidget_queued_items)
		self.horizontalLayout_4.addLayout(self.verticalLayout_3)
		self.verticalLayout_4.addLayout(self.horizontalLayout_4)
		self.horizontalLayout_3 = QtGui.QHBoxLayout()

		spacerItem4 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_3.addItem(spacerItem4)
		self.label_5 = QtGui.QLabel(Form)

		self.horizontalLayout_3.addWidget(self.label_5)
		self.f_sleep = QtGui.QSpinBox(Form)
		self.f_sleep.setMinimum(1)
		self.f_sleep.setProperty(utf("value"), 3)

		self.horizontalLayout_3.addWidget(self.f_sleep)
		self.buttton_clear_all = QtGui.QPushButton(Form)

		self.horizontalLayout_3.addWidget(self.buttton_clear_all)
		self.verticalLayout_4.addLayout(self.horizontalLayout_3)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(QtGui.QApplication.translate("Form", "Form", None, QtGui.QApplication.UnicodeUTF8))
		self.label_3.setText(QtGui.QApplication.translate("Form", "Thread Group 1", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_t1_add_1.setText(QtGui.QApplication.translate("Form", "Add 1", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_t1_add_10.setText(QtGui.QApplication.translate("Form", "Add 10", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_t1_pause.setText(QtGui.QApplication.translate("Form", "Pause", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_t1_stop.setText(QtGui.QApplication.translate("Form", "Stop", None, QtGui.QApplication.UnicodeUTF8))
		self.label_4.setText(QtGui.QApplication.translate("Form", "Thread Group 2", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_t2_add_1.setText(QtGui.QApplication.translate("Form", "Add 1", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_t2_add_10.setText(QtGui.QApplication.translate("Form", "Add 10", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_t2_pause.setText(QtGui.QApplication.translate("Form", "Pause", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton_t2_stop.setText(QtGui.QApplication.translate("Form", "Stop", None, QtGui.QApplication.UnicodeUTF8))
		self.label_2.setText(QtGui.QApplication.translate("Form", "Queue Events", None, QtGui.QApplication.UnicodeUTF8))
		self.label.setText(QtGui.QApplication.translate("Form", "Queued Items", None, QtGui.QApplication.UnicodeUTF8))
		self.label_5.setText(QtGui.QApplication.translate("Form", "Sleep", None, QtGui.QApplication.UnicodeUTF8))
		self.buttton_clear_all.setText(QtGui.QApplication.translate("Form", "Clear All", None, QtGui.QApplication.UnicodeUTF8))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

