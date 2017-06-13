
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
_translate = tr
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_Dialog(object):
	def setupUi(self, Dialog):
		Dialog.setObjectName(_fromUtf8("Dialog"))

		Dialog.resize(248, 253)
		self.verticalLayout_2 = QtGui.QVBoxLayout(Dialog)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.groupBox = QtGui.QGroupBox(Dialog)
		font = QtGui.QFont()
		font.setBold(True)
		font.setWeight(75)
		self.groupBox.setFont(font)
		self.groupBox.setObjectName(_fromUtf8("groupBox"))

		self.verticalLayout = QtGui.QVBoxLayout(self.groupBox)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.Shot_thumbnail_240 = QtGui.QRadioButton(self.groupBox)
		font = QtGui.QFont()
		font.setBold(False)
		font.setWeight(50)
		self.Shot_thumbnail_240.setFont(font)
		self.Shot_thumbnail_240.setObjectName(_fromUtf8("Shot_thumbnail_240"))

		self.verticalLayout.addWidget(self.Shot_thumbnail_240)
		self.Shot_thumbnail_320 = QtGui.QRadioButton(self.groupBox)
		font = QtGui.QFont()
		font.setBold(False)
		font.setWeight(50)
		self.Shot_thumbnail_320.setFont(font)
		self.Shot_thumbnail_320.setObjectName(_fromUtf8("Shot_thumbnail_320"))

		self.verticalLayout.addWidget(self.Shot_thumbnail_320)
		self.Shot_thumbnail_720 = QtGui.QRadioButton(self.groupBox)
		font = QtGui.QFont()
		font.setBold(False)
		font.setWeight(50)
		self.Shot_thumbnail_720.setFont(font)
		self.Shot_thumbnail_720.setObjectName(_fromUtf8("Shot_thumbnail_720"))

		self.verticalLayout.addWidget(self.Shot_thumbnail_720)
		self.line = QtGui.QFrame(self.groupBox)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))

		self.verticalLayout.addWidget(self.line)
		self.Shot_nukeReadNode = QtGui.QRadioButton(self.groupBox)
		self.Shot_nukeReadNode.setEnabled(True)
		font = QtGui.QFont()
		font.setBold(False)
		font.setWeight(50)
		self.Shot_nukeReadNode.setFont(font)
		self.Shot_nukeReadNode.setObjectName(_fromUtf8("Shot_nukeReadNode"))

		self.verticalLayout.addWidget(self.Shot_nukeReadNode)
		self.line_2 = QtGui.QFrame(self.groupBox)
		self.line_2.setFrameShape(QtGui.QFrame.HLine)
		self.line_2.setFrameShadow(QtGui.QFrame.Sunken)
		self.line_2.setObjectName(_fromUtf8("line_2"))

		self.verticalLayout.addWidget(self.line_2)
		self.Shot_imageSequence_parentFolder = QtGui.QRadioButton(self.groupBox)
		font = QtGui.QFont()
		font.setBold(False)
		font.setWeight(50)
		self.Shot_imageSequence_parentFolder.setFont(font)
		self.Shot_imageSequence_parentFolder.setObjectName(_fromUtf8("Shot_imageSequence_parentFolder"))

		self.verticalLayout.addWidget(self.Shot_imageSequence_parentFolder)
		self.Shot_imageSequence_firstFrame_fullres = QtGui.QRadioButton(self.groupBox)
		font = QtGui.QFont()
		font.setBold(False)
		font.setWeight(50)
		self.Shot_imageSequence_firstFrame_fullres.setFont(font)
		self.Shot_imageSequence_firstFrame_fullres.setObjectName(_fromUtf8("Shot_imageSequence_firstFrame_fullres"))

		self.verticalLayout.addWidget(self.Shot_imageSequence_firstFrame_fullres)
		self.Shot_imageSequence_firstFrame = QtGui.QRadioButton(self.groupBox)
		font = QtGui.QFont()
		font.setBold(False)
		font.setWeight(50)
		self.Shot_imageSequence_firstFrame.setFont(font)
		self.Shot_imageSequence_firstFrame.setObjectName(_fromUtf8("Shot_imageSequence_firstFrame"))

		self.verticalLayout.addWidget(self.Shot_imageSequence_firstFrame)
		self.verticalLayout_2.addWidget(self.groupBox)
		self.buttonBox = QtGui.QDialogButtonBox(Dialog)
		self.buttonBox.setOrientation(QtCore.Qt.Horizontal)
		self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel|QtGui.QDialogButtonBox.Ok)
		self.buttonBox.setObjectName(_fromUtf8("buttonBox"))

		self.verticalLayout_2.addWidget(self.buttonBox)

		self.retranslateUi(Dialog)
		QtCore.QObject.connect(self.buttonBox, QtCore.SIGNAL(_fromUtf8("accepted()")), Dialog.accept)
		QtCore.QObject.connect(self.buttonBox, QtCore.SIGNAL(_fromUtf8("rejected()")), Dialog.reject)
		QtCore.QMetaObject.connectSlotsByName(Dialog)

	def retranslateUi(self, Dialog):
		Dialog.setWindowTitle(_translate("Dialog", "Dialog", None))
		self.groupBox.setTitle(_translate("Dialog", "Shot", None))
		self.Shot_thumbnail_240.setText(_translate("Dialog", "Small Thumbnail", None))
		self.Shot_thumbnail_320.setText(_translate("Dialog", "Medium Thumbnail", None))
		self.Shot_thumbnail_720.setText(_translate("Dialog", "Large Thumbnail", None))
		self.Shot_nukeReadNode.setText(_translate("Dialog", "ReadNode to Nuke", None))
		self.Shot_imageSequence_parentFolder.setText(_translate("Dialog", "Current Version - Parent Folder", None))
		self.Shot_imageSequence_firstFrame_fullres.setText(_translate("Dialog", "Current Version - First Frame (exr/dpx)", None))
		self.Shot_imageSequence_firstFrame.setText(_translate("Dialog", "Current Version - First Frame (jpg/png)", None))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Dialog = QtGui.QDialog()
	ui = Ui_Dialog()
	ui.setupUi(Dialog)
	Dialog.show()
	sys.exit(app.exec_())

