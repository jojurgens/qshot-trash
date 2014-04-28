
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_panel(object):
	def setupUi(self, panel):
		panel.setObjectName(_fromUtf8("panel"))

		panel.resize(853, 727)
		self.verticalLayout_2 = QtGui.QVBoxLayout(panel)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.top = QtGui.QFrame(panel)
		self.top.setMaximumSize(QtCore.QSize(16777215, 35))
		self.top.setStyleSheet(_fromUtf8("background-color: rgb(0, 170, 0);"))
		self.top.setFrameShape(QtGui.QFrame.Box)
		self.top.setObjectName(_fromUtf8("top"))

		self.verticalLayout_2.addWidget(self.top)
		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.center_vert_left = QtGui.QFrame(panel)
		self.center_vert_left.setMaximumSize(QtCore.QSize(35, 16777215))
		self.center_vert_left.setStyleSheet(_fromUtf8("background-color: rgb(0, 193, 0);"))
		self.center_vert_left.setFrameShape(QtGui.QFrame.Box)
		self.center_vert_left.setObjectName(_fromUtf8("center_vert_left"))

		self.horizontalLayout.addWidget(self.center_vert_left)
		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.center_top = QtGui.QFrame(panel)
		self.center_top.setMaximumSize(QtCore.QSize(16777215, 35))
		self.center_top.setStyleSheet(_fromUtf8("background-color: rgb(0, 225, 0);"))
		self.center_top.setFrameShape(QtGui.QFrame.Box)
		self.center_top.setObjectName(_fromUtf8("center_top"))

		self.verticalLayout.addWidget(self.center_top)
		self.center = QtGui.QFrame(panel)
		self.center.setStyleSheet(_fromUtf8("background-color: rgb(170, 255, 0);"))
		self.center.setFrameShape(QtGui.QFrame.Box)
		self.center.setObjectName(_fromUtf8("center"))

		self.verticalLayout.addWidget(self.center)
		self.center_bottom = QtGui.QFrame(panel)
		self.center_bottom.setMaximumSize(QtCore.QSize(16777215, 35))
		self.center_bottom.setStyleSheet(_fromUtf8("background-color: rgb(0, 225, 0);"))
		self.center_bottom.setFrameShape(QtGui.QFrame.Box)
		self.center_bottom.setObjectName(_fromUtf8("center_bottom"))

		self.verticalLayout.addWidget(self.center_bottom)
		self.horizontalLayout.addLayout(self.verticalLayout)
		self.center_right = QtGui.QFrame(panel)
		self.center_right.setMaximumSize(QtCore.QSize(35, 16777215))
		self.center_right.setStyleSheet(_fromUtf8("background-color: rgb(0, 193, 0);"))
		self.center_right.setFrameShape(QtGui.QFrame.Box)
		self.center_right.setObjectName(_fromUtf8("center_right"))

		self.horizontalLayout.addWidget(self.center_right)
		self.verticalLayout_2.addLayout(self.horizontalLayout)
		self.bottom = QtGui.QFrame(panel)
		self.bottom.setMaximumSize(QtCore.QSize(16777215, 35))
		self.bottom.setStyleSheet(_fromUtf8("background-color: rgb(0, 170, 0);"))
		self.bottom.setFrameShape(QtGui.QFrame.Box)
		self.bottom.setObjectName(_fromUtf8("bottom"))

		self.verticalLayout_2.addWidget(self.bottom)

		self.retranslateUi(panel)
		QtCore.QMetaObject.connectSlotsByName(panel)

	def retranslateUi(self, panel):
		panel.setWindowTitle(QtGui.QApplication.translate("panel", "Form", None, QtGui.QApplication.UnicodeUTF8))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	panel = QtGui.QWidget()
	ui = Ui_panel()
	ui.setupUi(panel)
	panel.show()
	sys.exit(app.exec_())

