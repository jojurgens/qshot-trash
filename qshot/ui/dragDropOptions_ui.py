
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_Dialog(object):
	def setupUi(self, Dialog):
		Dialog.setObjectName(_fromUtf8("Dialog"))

		Dialog.resize(246, 212)
		self.verticalLayout_2 = QtGui.QVBoxLayout(Dialog)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.groupBox = QtGui.QGroupBox(Dialog)
		font = QtGui.QFont()
		font.setWeight(75)
		font.setBold(True)
		self.groupBox.setFont(font)
		self.groupBox.setObjectName(_fromUtf8("groupBox"))

		self.verticalLayout = QtGui.QVBoxLayout(self.groupBox)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.Shot_thumbnail_240 = QtGui.QRadioButton(self.groupBox)
		font = QtGui.QFont()
		font.setWeight(50)
		font.setBold(False)
		self.Shot_thumbnail_240.setFont(font)
		self.Shot_thumbnail_240.setObjectName(_fromUtf8("Shot_thumbnail_240"))

		self.verticalLayout.addWidget(self.Shot_thumbnail_240)
		self.Shot_thumbnail_320 = QtGui.QRadioButton(self.groupBox)
		font = QtGui.QFont()
		font.setWeight(50)
		font.setBold(False)
		self.Shot_thumbnail_320.setFont(font)
		self.Shot_thumbnail_320.setObjectName(_fromUtf8("Shot_thumbnail_320"))

		self.verticalLayout.addWidget(self.Shot_thumbnail_320)
		self.Shot_thumbnail_720 = QtGui.QRadioButton(self.groupBox)
		font = QtGui.QFont()
		font.setWeight(50)
		font.setBold(False)
		self.Shot_thumbnail_720.setFont(font)
		self.Shot_thumbnail_720.setObjectName(_fromUtf8("Shot_thumbnail_720"))

		self.verticalLayout.addWidget(self.Shot_thumbnail_720)
		self.Shot_nukeReadNode = QtGui.QRadioButton(self.groupBox)
		font = QtGui.QFont()
		font.setWeight(50)
		font.setBold(False)
		self.Shot_nukeReadNode.setFont(font)
		self.Shot_nukeReadNode.setObjectName(_fromUtf8("Shot_nukeReadNode"))

		self.verticalLayout.addWidget(self.Shot_nukeReadNode)
		self.Shot_imageSequence_firstFrame = QtGui.QRadioButton(self.groupBox)
		font = QtGui.QFont()
		font.setWeight(50)
		font.setBold(False)
		self.Shot_imageSequence_firstFrame.setFont(font)
		self.Shot_imageSequence_firstFrame.setObjectName(_fromUtf8("Shot_imageSequence_firstFrame"))

		self.verticalLayout.addWidget(self.Shot_imageSequence_firstFrame)
		self.Shot_imageSequence_parentFolder = QtGui.QRadioButton(self.groupBox)
		font = QtGui.QFont()
		font.setWeight(50)
		font.setBold(False)
		self.Shot_imageSequence_parentFolder.setFont(font)
		self.Shot_imageSequence_parentFolder.setObjectName(_fromUtf8("Shot_imageSequence_parentFolder"))

		self.verticalLayout.addWidget(self.Shot_imageSequence_parentFolder)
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
		Dialog.setWindowTitle(QtGui.QApplication.translate("Dialog", "Dialog", None, QtGui.QApplication.UnicodeUTF8))
		self.groupBox.setTitle(QtGui.QApplication.translate("Dialog", "Shot", None, QtGui.QApplication.UnicodeUTF8))
		self.Shot_thumbnail_240.setText(QtGui.QApplication.translate("Dialog", "Small Thumbnail", None, QtGui.QApplication.UnicodeUTF8))
		self.Shot_thumbnail_320.setText(QtGui.QApplication.translate("Dialog", "Medium Thumbnail", None, QtGui.QApplication.UnicodeUTF8))
		self.Shot_thumbnail_720.setText(QtGui.QApplication.translate("Dialog", "Large Thumbnail", None, QtGui.QApplication.UnicodeUTF8))
		self.Shot_nukeReadNode.setText(QtGui.QApplication.translate("Dialog", "ReadNode to Nuke", None, QtGui.QApplication.UnicodeUTF8))
		self.Shot_imageSequence_firstFrame.setText(QtGui.QApplication.translate("Dialog", "Image Sequence (first frame)", None, QtGui.QApplication.UnicodeUTF8))
		self.Shot_imageSequence_parentFolder.setText(QtGui.QApplication.translate("Dialog", "Image Sequence (parent folder)", None, QtGui.QApplication.UnicodeUTF8))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Dialog = QtGui.QDialog()
	ui = Ui_Dialog()
	ui.setupUi(Dialog)
	Dialog.show()
	sys.exit(app.exec_())

