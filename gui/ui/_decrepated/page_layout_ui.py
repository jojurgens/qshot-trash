
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_Form(object):
	def setupUi(self, Form):
		Form.setObjectName(_fromUtf8("Form"))

		Form.resize(1080, 979)
		self.verticalLayout = QtGui.QVBoxLayout(Form)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.splitter_horizontal = QtGui.QSplitter(Form)
		self.splitter_horizontal.setOrientation(QtCore.Qt.Vertical)
		self.splitter_horizontal.setObjectName(_fromUtf8("splitter_horizontal"))

		self.top = QtGui.QFrame(self.splitter_horizontal)
		self.top.setFrameShape(QtGui.QFrame.Panel)
		self.top.setFrameShadow(QtGui.QFrame.Plain)
		self.top.setObjectName(_fromUtf8("top"))

		self.widget = QtGui.QWidget(self.splitter_horizontal)
		self.widget.setObjectName(_fromUtf8("widget"))

		self.horizontalLayout = QtGui.QHBoxLayout(self.widget)
		self.horizontalLayout.setMargin(0)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.left_no_split = QtGui.QFrame(self.widget)
		self.left_no_split.setFrameShape(QtGui.QFrame.Panel)
		self.left_no_split.setFrameShadow(QtGui.QFrame.Plain)
		self.left_no_split.setObjectName(_fromUtf8("left_no_split"))

		self.horizontalLayout.addWidget(self.left_no_split)
		self.splitter_vertical = QtGui.QSplitter(self.widget)
		self.splitter_vertical.setOrientation(QtCore.Qt.Horizontal)
		self.splitter_vertical.setObjectName(_fromUtf8("splitter_vertical"))

		self.left = QtGui.QFrame(self.splitter_vertical)
		self.left.setFrameShape(QtGui.QFrame.Panel)
		self.left.setFrameShadow(QtGui.QFrame.Plain)
		self.left.setObjectName(_fromUtf8("left"))

		self.center = QtGui.QFrame(self.splitter_vertical)
		self.center.setFrameShape(QtGui.QFrame.Panel)
		self.center.setFrameShadow(QtGui.QFrame.Plain)
		self.center.setObjectName(_fromUtf8("center"))

		self.right = QtGui.QFrame(self.splitter_vertical)
		self.right.setFrameShape(QtGui.QFrame.Panel)
		self.right.setFrameShadow(QtGui.QFrame.Plain)
		self.right.setObjectName(_fromUtf8("right"))

		self.horizontalLayout.addWidget(self.splitter_vertical)
		self.bottom = QtGui.QFrame(self.splitter_horizontal)
		self.bottom.setFrameShape(QtGui.QFrame.Panel)
		self.bottom.setFrameShadow(QtGui.QFrame.Plain)
		self.bottom.setObjectName(_fromUtf8("bottom"))

		self.verticalLayout.addWidget(self.splitter_horizontal)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(QtGui.QApplication.translate("Form", "Form", None, QtGui.QApplication.UnicodeUTF8))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

