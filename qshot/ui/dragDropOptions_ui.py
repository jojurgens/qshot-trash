
from qshot.qsix import unicode
from qshot import PACKAGE_ROOT
from qshot.qt import QtCore, QtGui
from qshot.qsix import unicode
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
		Dialog.resize(248, 272)

		self.verticalLayout_2 = QtGui.QVBoxLayout(Dialog)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.groupBox = QtGui.QGroupBox(Dialog)

		font = QtGui.QFont()
		font.setBold(True)
		font.setWeight(75)
		self.groupBox.setFont(font)
		self.groupBox.setTitle(_fromUtf8(""))
		self.groupBox.setObjectName(_fromUtf8("groupBox"))

		self.verticalLayout = QtGui.QVBoxLayout(self.groupBox)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.movie = QtGui.QRadioButton(self.groupBox)

		font = QtGui.QFont()
		font.setBold(False)
		font.setWeight(50)
		self.movie.setFont(font)
		self.movie.setObjectName(_fromUtf8("movie"))
		self.verticalLayout.addWidget(self.movie)

		self.line_3 = QtGui.QFrame(self.groupBox)
		self.line_3.setFrameShape(QtGui.QFrame.HLine)
		self.line_3.setFrameShadow(QtGui.QFrame.Sunken)
		self.line_3.setObjectName(_fromUtf8("line_3"))
		self.verticalLayout.addWidget(self.line_3)

		self.thumbnail_240 = QtGui.QRadioButton(self.groupBox)

		font = QtGui.QFont()
		font.setBold(False)
		font.setWeight(50)
		self.thumbnail_240.setFont(font)
		self.thumbnail_240.setObjectName(_fromUtf8("thumbnail_240"))
		self.verticalLayout.addWidget(self.thumbnail_240)

		self.thumbnail_320 = QtGui.QRadioButton(self.groupBox)

		font = QtGui.QFont()
		font.setBold(False)
		font.setWeight(50)
		self.thumbnail_320.setFont(font)
		self.thumbnail_320.setObjectName(_fromUtf8("thumbnail_320"))
		self.verticalLayout.addWidget(self.thumbnail_320)

		self.thumbnail_720 = QtGui.QRadioButton(self.groupBox)

		font = QtGui.QFont()
		font.setBold(False)
		font.setWeight(50)
		self.thumbnail_720.setFont(font)
		self.thumbnail_720.setObjectName(_fromUtf8("thumbnail_720"))
		self.verticalLayout.addWidget(self.thumbnail_720)

		self.line = QtGui.QFrame(self.groupBox)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))
		self.verticalLayout.addWidget(self.line)

		self.nukeReadNode = QtGui.QRadioButton(self.groupBox)
		self.nukeReadNode.setEnabled(True)

		font = QtGui.QFont()
		font.setBold(False)
		font.setWeight(50)
		self.nukeReadNode.setFont(font)
		self.nukeReadNode.setObjectName(_fromUtf8("nukeReadNode"))
		self.verticalLayout.addWidget(self.nukeReadNode)

		self.line_2 = QtGui.QFrame(self.groupBox)
		self.line_2.setFrameShape(QtGui.QFrame.HLine)
		self.line_2.setFrameShadow(QtGui.QFrame.Sunken)
		self.line_2.setObjectName(_fromUtf8("line_2"))
		self.verticalLayout.addWidget(self.line_2)

		self.imageSequence_parentFolder = QtGui.QRadioButton(self.groupBox)

		font = QtGui.QFont()
		font.setBold(False)
		font.setWeight(50)
		self.imageSequence_parentFolder.setFont(font)
		self.imageSequence_parentFolder.setObjectName(_fromUtf8("imageSequence_parentFolder"))
		self.verticalLayout.addWidget(self.imageSequence_parentFolder)

		self.imageSequence_firstFrame_fullres = QtGui.QRadioButton(self.groupBox)

		font = QtGui.QFont()
		font.setBold(False)
		font.setWeight(50)
		self.imageSequence_firstFrame_fullres.setFont(font)
		self.imageSequence_firstFrame_fullres.setObjectName(_fromUtf8("imageSequence_firstFrame_fullres"))
		self.verticalLayout.addWidget(self.imageSequence_firstFrame_fullres)

		self.imageSequence_firstFrame = QtGui.QRadioButton(self.groupBox)

		font = QtGui.QFont()
		font.setBold(False)
		font.setWeight(50)
		self.imageSequence_firstFrame.setFont(font)
		self.imageSequence_firstFrame.setObjectName(_fromUtf8("imageSequence_firstFrame"))
		self.verticalLayout.addWidget(self.imageSequence_firstFrame)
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
		self.movie.setText(_translate("Dialog", "Movie", None))
		self.thumbnail_240.setText(_translate("Dialog", "Small Thumbnail", None))
		self.thumbnail_320.setText(_translate("Dialog", "Medium Thumbnail", None))
		self.thumbnail_720.setText(_translate("Dialog", "Large Thumbnail", None))
		self.nukeReadNode.setText(_translate("Dialog", "ReadNode to Nuke", None))
		self.imageSequence_parentFolder.setText(_translate("Dialog", "Current Version - Parent Folder", None))
		self.imageSequence_firstFrame_fullres.setText(_translate("Dialog", "Current Version - First Frame (exr/dpx)", None))
		self.imageSequence_firstFrame.setText(_translate("Dialog", "Current Version - First Frame (jpg/png)", None))


if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Dialog = QtGui.QDialog()

	ui = Ui_Dialog()
	ui.setupUi(Dialog)
	Dialog.show()
	sys.exit(app.exec_())

