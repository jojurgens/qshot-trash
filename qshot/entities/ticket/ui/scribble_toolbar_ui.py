# -*- coding: utf-8 -*-

# Form implementation generated from reading ui file 'scribble_toolbar.ui'
#
# Created: Wed Oct 30 16:20:17 2013
#      by: qshot.qt UI code generator 4.8.3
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
		Form.resize(548, 41)

		self.horizontalLayout = QtGui.QHBoxLayout(Form)

		self.label = QtGui.QLabel(Form)
		self.horizontalLayout.addWidget(self.label)

		self.lineWidth = QtGui.QSlider(Form)
		self.lineWidth.setMinimumSize(QtCore.QSize(50, 0))
		self.lineWidth.setMaximumSize(QtCore.QSize(80, 16777215))
		self.lineWidth.setMinimum(1)
		self.lineWidth.setMaximum(10)
		self.lineWidth.setProperty(utf("value"), 3)
		self.lineWidth.setOrientation(QtCore.Qt.Horizontal)
		self.horizontalLayout.addWidget(self.lineWidth)

		self.spinBox = QtGui.QSpinBox(Form)
		self.spinBox.setReadOnly(True)
		self.spinBox.setButtonSymbols(QtGui.QAbstractSpinBox.NoButtons)
		self.spinBox.setMinimum(1)
		self.spinBox.setMaximum(10)
		self.spinBox.setProperty(utf("value"), 3)
		self.horizontalLayout.addWidget(self.spinBox)

		self.black = QtGui.QPushButton(Form)
		self.black.setMinimumSize(QtCore.QSize(20, 20))
		self.black.setMaximumSize(QtCore.QSize(20, 20))
		self.black.setStyleSheet(utf("background-color: rgb(0, 0, 0);"))
		self.black.setText(utf(""))
		self.black.setCheckable(True)
		self.black.setFlat(False)

		self.buttonGroup = QtGui.QButtonGroup(Form)
		self.buttonGroup.addButton(self.black)
		self.horizontalLayout.addWidget(self.black)

		self.white = QtGui.QPushButton(Form)
		self.white.setMinimumSize(QtCore.QSize(20, 20))
		self.white.setMaximumSize(QtCore.QSize(20, 20))
		self.white.setStyleSheet(utf("background-color: rgb(255, 255, 255);"))
		self.white.setText(utf(""))
		self.white.setCheckable(True)
		self.white.setFlat(False)
		self.buttonGroup.addButton(self.white)
		self.horizontalLayout.addWidget(self.white)

		self.red = QtGui.QPushButton(Form)
		self.red.setMinimumSize(QtCore.QSize(20, 20))
		self.red.setMaximumSize(QtCore.QSize(20, 20))
		self.red.setStyleSheet(utf("background-color: rgb(255, 0, 0);"))
		self.red.setText(utf(""))
		self.red.setCheckable(True)
		self.red.setChecked(False)
		self.red.setFlat(False)
		self.buttonGroup.addButton(self.red)
		self.horizontalLayout.addWidget(self.red)

		self.yellow = QtGui.QPushButton(Form)
		self.yellow.setMinimumSize(QtCore.QSize(20, 20))
		self.yellow.setMaximumSize(QtCore.QSize(20, 20))
		self.yellow.setStyleSheet(utf("background-color: rgb(255, 255, 0);"))
		self.yellow.setText(utf(""))
		self.yellow.setCheckable(True)
		self.yellow.setFlat(False)
		self.buttonGroup.addButton(self.yellow)
		self.horizontalLayout.addWidget(self.yellow)

		self.green = QtGui.QPushButton(Form)
		self.green.setMinimumSize(QtCore.QSize(20, 20))
		self.green.setMaximumSize(QtCore.QSize(20, 20))
		self.green.setStyleSheet(utf("background-color: rgb(0, 255, 0);"))
		self.green.setText(utf(""))
		self.green.setCheckable(True)
		self.green.setFlat(False)
		self.buttonGroup.addButton(self.green)
		self.horizontalLayout.addWidget(self.green)

		self.lightBlue = QtGui.QPushButton(Form)
		self.lightBlue.setMinimumSize(QtCore.QSize(20, 20))
		self.lightBlue.setMaximumSize(QtCore.QSize(20, 20))
		self.lightBlue.setStyleSheet(utf("background-color: rgb(85, 255, 255);"))
		self.lightBlue.setText(utf(""))
		self.lightBlue.setCheckable(True)
		self.lightBlue.setFlat(False)
		self.buttonGroup.addButton(self.lightBlue)
		self.horizontalLayout.addWidget(self.lightBlue)

		self.blue = QtGui.QPushButton(Form)
		self.blue.setMinimumSize(QtCore.QSize(20, 20))
		self.blue.setMaximumSize(QtCore.QSize(20, 20))
		self.blue.setStyleSheet(utf("background-color: rgb(0, 0, 255);"))
		self.blue.setText(utf(""))
		self.blue.setCheckable(True)
		self.blue.setChecked(True)
		self.blue.setFlat(False)
		self.buttonGroup.addButton(self.blue)
		self.horizontalLayout.addWidget(self.blue)

		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)

		self.revert = QtGui.QPushButton(Form)
		self.horizontalLayout.addWidget(self.revert)

		self.save = QtGui.QPushButton(Form)
		self.horizontalLayout.addWidget(self.save)

		self.retranslateUi(Form)
		QtCore.QObject.connect(self.lineWidth, QtCore.SIGNAL(utf("sliderMoved(int)")), self.spinBox.setValue)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(tr("Form", "Form", None, utf8))
		self.label.setText(tr("Form", "Line Width", None, utf8))
		self.revert.setText(tr("Form", "Revert", None, utf8))
		self.save.setText(tr("Form", "Save", None, utf8))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	app.setStyle("Plastique")
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

