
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
		Dialog.resize(563, 245)

		self.verticalLayout = QtGui.QVBoxLayout(Dialog)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.label = QtGui.QLabel(Dialog)
		self.label.setObjectName(_fromUtf8("label"))
		self.verticalLayout.addWidget(self.label)

		self.scenePath = QtGui.QPlainTextEdit(Dialog)
		self.scenePath.setReadOnly(True)
		self.scenePath.setPlainText(_fromUtf8(""))
		self.scenePath.setObjectName(_fromUtf8("scenePath"))
		self.verticalLayout.addWidget(self.scenePath)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setSpacing(15)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)

		self.submit_enable_runup = QtGui.QCheckBox(Dialog)
		self.submit_enable_runup.setObjectName(_fromUtf8("submit_enable_runup"))
		self.submit_enable_runup.setChecked(True)
		self.horizontalLayout.addWidget(self.submit_enable_runup)

		self.submit_cache = QtGui.QCheckBox(Dialog)
		self.submit_cache.setChecked(True)
		self.submit_cache.setObjectName(_fromUtf8("submit_cache"))
		self.horizontalLayout.addWidget(self.submit_cache)

		self.submit_assetsim = QtGui.QCheckBox(Dialog)
		self.submit_assetsim.setObjectName(_fromUtf8("submit_assetsim"))
		self.horizontalLayout.addWidget(self.submit_assetsim)

		self.buttonBox = QtGui.QDialogButtonBox(Dialog)
		self.buttonBox.setOrientation(QtCore.Qt.Horizontal)
		self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel|QtGui.QDialogButtonBox.Ok)
		self.buttonBox.setObjectName(_fromUtf8("buttonBox"))
		self.horizontalLayout.addWidget(self.buttonBox)
		self.verticalLayout.addLayout(self.horizontalLayout)

		self.retranslateUi(Dialog)
		QtCore.QObject.connect(self.buttonBox, QtCore.SIGNAL(_fromUtf8("accepted()")), Dialog.accept)
		QtCore.QObject.connect(self.buttonBox, QtCore.SIGNAL(_fromUtf8("rejected()")), Dialog.reject)
		QtCore.QMetaObject.connectSlotsByName(Dialog)

	def retranslateUi(self, Dialog):
		Dialog.setWindowTitle(_translate("Dialog", "Dialog", None))
		self.label.setText(_translate("Dialog", "Submit Commands", None))
		self.submit_enable_runup.setText(_translate("Dialog", "RunUp", None))
		self.submit_cache.setText(_translate("Dialog", "Cache", None))
		self.submit_assetsim.setText(_translate("Dialog", "AssetSim", None))


if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Dialog = QtGui.QDialog()

	ui = Ui_Dialog()
	ui.setupUi(Dialog)
	Dialog.show()
	sys.exit(app.exec_())

