
from qshot import PACKAGE_ROOT
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text

_translate = tr

utf8 = unicode

utf = unicode

_fromUtf8 = unicode

class Ui_Dialog(object):

	def __getitem__(self, key):
		return self.__dict__[key]

	def setupUi(self, Dialog):
		Dialog.setObjectName(_fromUtf8("Dialog"))
		Dialog.resize(592, 572)

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("../../icons/icons/stupid/clown.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		Dialog.setWindowIcon(icon)

		self.horizontalLayout_4 = QtGui.QHBoxLayout(Dialog)
		self.horizontalLayout_4.setMargin(0)
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.frame = DroppableFrame(Dialog)
		self.frame.setStyleSheet(_fromUtf8("b"))
		self.frame.setFrameShape(QtGui.QFrame.StyledPanel)
		self.frame.setFrameShadow(QtGui.QFrame.Raised)
		self.frame.setObjectName(_fromUtf8("frame"))

		self.verticalLayout_3 = QtGui.QVBoxLayout(self.frame)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.b_720 = QtGui.QPushButton(self.frame)
		self.b_720.setMinimumSize(QtCore.QSize(512, 277))
		self.b_720.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_720.setText(_fromUtf8(""))
		self.b_720.setIconSize(QtCore.QSize(521, 277))
		self.b_720.setFlat(True)
		self.b_720.setObjectName(_fromUtf8("b_720"))
		self.verticalLayout_3.addWidget(self.b_720)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setContentsMargins(-1, 0, -1, -1)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.b_320 = QtGui.QPushButton(self.frame)
		self.b_320.setMinimumSize(QtCore.QSize(320, 173))
		self.b_320.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_320.setText(_fromUtf8(""))
		self.b_320.setIconSize(QtCore.QSize(320, 173))
		self.b_320.setAutoDefault(False)
		self.b_320.setFlat(True)
		self.b_320.setObjectName(_fromUtf8("b_320"))
		self.verticalLayout.addWidget(self.b_320)

		spacerItem = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem)
		self.horizontalLayout_2.addLayout(self.verticalLayout)

		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.b_240 = QtGui.QPushButton(self.frame)
		self.b_240.setMinimumSize(QtCore.QSize(240, 130))
		self.b_240.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_240.setText(_fromUtf8(""))
		self.b_240.setIconSize(QtCore.QSize(320, 173))
		self.b_240.setAutoDefault(False)
		self.b_240.setFlat(True)
		self.b_240.setObjectName(_fromUtf8("b_240"))
		self.verticalLayout_2.addWidget(self.b_240)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.b_128 = QtGui.QPushButton(self.frame)
		self.b_128.setMinimumSize(QtCore.QSize(128, 69))
		self.b_128.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_128.setText(_fromUtf8(""))
		self.b_128.setIconSize(QtCore.QSize(128, 69))
		self.b_128.setAutoDefault(False)
		self.b_128.setFlat(True)
		self.b_128.setObjectName(_fromUtf8("b_128"))
		self.horizontalLayout.addWidget(self.b_128)

		spacerItem1 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem1)
		self.verticalLayout_2.addLayout(self.horizontalLayout)

		spacerItem2 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem2)
		self.horizontalLayout_2.addLayout(self.verticalLayout_2)
		self.verticalLayout_3.addLayout(self.horizontalLayout_2)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.pushButton = QtGui.QPushButton(self.frame)
		self.pushButton.setFlat(False)
		self.pushButton.setObjectName(_fromUtf8("pushButton"))
		self.horizontalLayout_3.addWidget(self.pushButton)

		self.label = QtGui.QLabel(self.frame)
		self.label.setObjectName(_fromUtf8("label"))
		self.horizontalLayout_3.addWidget(self.label)

		self.sharpenSlider = QtGui.QSlider(self.frame)
		self.sharpenSlider.setMaximum(250)
		self.sharpenSlider.setProperty("value", 50)
		self.sharpenSlider.setOrientation(QtCore.Qt.Horizontal)
		self.sharpenSlider.setObjectName(_fromUtf8("sharpenSlider"))
		self.horizontalLayout_3.addWidget(self.sharpenSlider)

		self.doubleSpinBox = QtGui.QDoubleSpinBox(self.frame)
		self.doubleSpinBox.setMinimumSize(QtCore.QSize(50, 0))
		self.doubleSpinBox.setDecimals(1)
		self.doubleSpinBox.setMaximum(2.5)
		self.doubleSpinBox.setSingleStep(0.1)
		self.doubleSpinBox.setProperty("value", 0.5)
		self.doubleSpinBox.setObjectName(_fromUtf8("doubleSpinBox"))
		self.horizontalLayout_3.addWidget(self.doubleSpinBox)
		self.verticalLayout_3.addLayout(self.horizontalLayout_3)

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.label_2 = QtGui.QLabel(self.frame)
		self.label_2.setStyleSheet(_fromUtf8("color:grey"))
		self.label_2.setObjectName(_fromUtf8("label_2"))
		self.horizontalLayout_5.addWidget(self.label_2)
		self.verticalLayout_3.addLayout(self.horizontalLayout_5)
		self.horizontalLayout_4.addWidget(self.frame)

		self.retranslateUi(Dialog)
		QtCore.QMetaObject.connectSlotsByName(Dialog)

	def retranslateUi(self, Dialog):
		Dialog.setWindowTitle(_translate("Dialog", "Sharpen Test", None))
		self.pushButton.setText(_translate("Dialog", "Process All", None))
		self.label.setText(_translate("Dialog", "Sharpen", None))
		self.label_2.setText(_translate("Dialog", "Tip: Drag and drop images into this window. Use Cache All to process all versions at once.", None))

from qshot.entities.note.widgets.attachments import DroppableFrame

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Dialog = QtGui.QDialog()

	ui = Ui_Dialog()
	ui.setupUi(Dialog)
	Dialog.show()
	sys.exit(app.exec_())

