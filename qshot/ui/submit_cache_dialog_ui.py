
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
		Dialog.resize(576, 245)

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

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.label_2 = QtGui.QLabel(Dialog)
		self.label_2.setObjectName(_fromUtf8("label_2"))
		self.horizontalLayout_2.addWidget(self.label_2)

		self.w_assets = QtGui.QLineEdit(Dialog)
		self.w_assets.setObjectName(_fromUtf8("w_assets"))
		self.horizontalLayout_2.addWidget(self.w_assets)
		self.verticalLayout.addLayout(self.horizontalLayout_2)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setSpacing(15)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.w_beta = QtGui.QCheckBox(Dialog)
		self.w_beta.setStyleSheet(_fromUtf8("color:grey"))
		self.w_beta.setObjectName(_fromUtf8("w_beta"))
		self.horizontalLayout.addWidget(self.w_beta)

		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)

		self.w_runup = QtGui.QCheckBox(Dialog)
		self.w_runup.setObjectName(_fromUtf8("w_runup"))
		self.horizontalLayout.addWidget(self.w_runup)

		self.w_groom = QtGui.QCheckBox(Dialog)
		self.w_groom.setObjectName(_fromUtf8("w_groom"))
		self.horizontalLayout.addWidget(self.w_groom)

		self.w_cache = QtGui.QCheckBox(Dialog)
		self.w_cache.setChecked(True)
		self.w_cache.setObjectName(_fromUtf8("w_cache"))
		self.horizontalLayout.addWidget(self.w_cache)

		self.w_assetsim = QtGui.QCheckBox(Dialog)
		self.w_assetsim.setObjectName(_fromUtf8("w_assetsim"))
		self.horizontalLayout.addWidget(self.w_assetsim)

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
		self.label_2.setText(_translate("Dialog", "Assets", None))
		self.w_assets.setToolTip(_translate("Dialog", "Comma separated list of assets", None))
		self.w_assets.setStatusTip(_translate("Dialog", "Comma separated list of assets", None))
		self.w_beta.setText(_translate("Dialog", "Beta", None))
		self.w_runup.setText(_translate("Dialog", "Manual RunUp", None))
		self.w_groom.setText(_translate("Dialog", "Groom", None))
		self.w_cache.setText(_translate("Dialog", "Cache", None))
		self.w_assetsim.setText(_translate("Dialog", "AssetSim", None))


if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Dialog = QtGui.QDialog()

	ui = Ui_Dialog()
	ui.setupUi(Dialog)
	Dialog.show()
	sys.exit(app.exec_())

