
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
		Form.resize(548, 41)

		self.horizontalLayout = QtGui.QHBoxLayout(Form)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.label = QtGui.QLabel(Form)
		self.label.setObjectName(_fromUtf8("label"))
		self.horizontalLayout.addWidget(self.label)

		self.lineWidth = QtGui.QSlider(Form)
		self.lineWidth.setMinimumSize(QtCore.QSize(50, 0))
		self.lineWidth.setMaximumSize(QtCore.QSize(80, 16777215))
		self.lineWidth.setMinimum(1)
		self.lineWidth.setMaximum(10)
		self.lineWidth.setProperty("value", 3)
		self.lineWidth.setOrientation(QtCore.Qt.Horizontal)
		self.lineWidth.setObjectName(_fromUtf8("lineWidth"))
		self.horizontalLayout.addWidget(self.lineWidth)

		self.spinBox = QtGui.QSpinBox(Form)
		self.spinBox.setReadOnly(True)
		self.spinBox.setButtonSymbols(QtGui.QAbstractSpinBox.NoButtons)
		self.spinBox.setMinimum(1)
		self.spinBox.setMaximum(10)
		self.spinBox.setProperty("value", 3)
		self.spinBox.setObjectName(_fromUtf8("spinBox"))
		self.horizontalLayout.addWidget(self.spinBox)

		self.black = QtGui.QPushButton(Form)
		self.black.setMinimumSize(QtCore.QSize(20, 20))
		self.black.setMaximumSize(QtCore.QSize(20, 20))
		self.black.setStyleSheet(_fromUtf8("background-color: rgb(0, 0, 0);"))
		self.black.setText(_fromUtf8(""))
		self.black.setCheckable(True)
		self.black.setFlat(False)
		self.black.setObjectName(_fromUtf8("black"))

		self.buttonGroup = QtGui.QButtonGroup(Form)
		self.buttonGroup.setObjectName(_fromUtf8("buttonGroup"))
		self.buttonGroup.addButton(self.black)
		self.horizontalLayout.addWidget(self.black)

		self.white = QtGui.QPushButton(Form)
		self.white.setMinimumSize(QtCore.QSize(20, 20))
		self.white.setMaximumSize(QtCore.QSize(20, 20))
		self.white.setStyleSheet(_fromUtf8("background-color: rgb(255, 255, 255);"))
		self.white.setText(_fromUtf8(""))
		self.white.setCheckable(True)
		self.white.setFlat(False)
		self.white.setObjectName(_fromUtf8("white"))
		self.buttonGroup.addButton(self.white)
		self.horizontalLayout.addWidget(self.white)

		self.red = QtGui.QPushButton(Form)
		self.red.setMinimumSize(QtCore.QSize(20, 20))
		self.red.setMaximumSize(QtCore.QSize(20, 20))
		self.red.setStyleSheet(_fromUtf8("background-color: rgb(255, 0, 0);"))
		self.red.setText(_fromUtf8(""))
		self.red.setCheckable(True)
		self.red.setChecked(False)
		self.red.setFlat(False)
		self.red.setObjectName(_fromUtf8("red"))
		self.buttonGroup.addButton(self.red)
		self.horizontalLayout.addWidget(self.red)

		self.yellow = QtGui.QPushButton(Form)
		self.yellow.setMinimumSize(QtCore.QSize(20, 20))
		self.yellow.setMaximumSize(QtCore.QSize(20, 20))
		self.yellow.setStyleSheet(_fromUtf8("background-color: rgb(255, 255, 0);"))
		self.yellow.setText(_fromUtf8(""))
		self.yellow.setCheckable(True)
		self.yellow.setFlat(False)
		self.yellow.setObjectName(_fromUtf8("yellow"))
		self.buttonGroup.addButton(self.yellow)
		self.horizontalLayout.addWidget(self.yellow)

		self.green = QtGui.QPushButton(Form)
		self.green.setMinimumSize(QtCore.QSize(20, 20))
		self.green.setMaximumSize(QtCore.QSize(20, 20))
		self.green.setStyleSheet(_fromUtf8("background-color: rgb(0, 255, 0);"))
		self.green.setText(_fromUtf8(""))
		self.green.setCheckable(True)
		self.green.setFlat(False)
		self.green.setObjectName(_fromUtf8("green"))
		self.buttonGroup.addButton(self.green)
		self.horizontalLayout.addWidget(self.green)

		self.lightBlue = QtGui.QPushButton(Form)
		self.lightBlue.setMinimumSize(QtCore.QSize(20, 20))
		self.lightBlue.setMaximumSize(QtCore.QSize(20, 20))
		self.lightBlue.setStyleSheet(_fromUtf8("background-color: rgb(85, 255, 255);"))
		self.lightBlue.setText(_fromUtf8(""))
		self.lightBlue.setCheckable(True)
		self.lightBlue.setFlat(False)
		self.lightBlue.setObjectName(_fromUtf8("lightBlue"))
		self.buttonGroup.addButton(self.lightBlue)
		self.horizontalLayout.addWidget(self.lightBlue)

		self.blue = QtGui.QPushButton(Form)
		self.blue.setMinimumSize(QtCore.QSize(20, 20))
		self.blue.setMaximumSize(QtCore.QSize(20, 20))
		self.blue.setStyleSheet(_fromUtf8("background-color: rgb(0, 0, 255);"))
		self.blue.setText(_fromUtf8(""))
		self.blue.setCheckable(True)
		self.blue.setChecked(True)
		self.blue.setFlat(False)
		self.blue.setObjectName(_fromUtf8("blue"))
		self.buttonGroup.addButton(self.blue)
		self.horizontalLayout.addWidget(self.blue)

		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)

		self.revert = QtGui.QPushButton(Form)
		self.revert.setObjectName(_fromUtf8("revert"))
		self.horizontalLayout.addWidget(self.revert)

		self.save = QtGui.QPushButton(Form)
		self.save.setObjectName(_fromUtf8("save"))
		self.horizontalLayout.addWidget(self.save)

		self.retranslateUi(Form)
		QtCore.QObject.connect(self.lineWidth, QtCore.SIGNAL(_fromUtf8("sliderMoved(int)")), self.spinBox.setValue)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.label.setText(_translate("Form", "Line Width", None))
		self.revert.setText(_translate("Form", "Revert", None))
		self.save.setText(_translate("Form", "Save", None))


if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

