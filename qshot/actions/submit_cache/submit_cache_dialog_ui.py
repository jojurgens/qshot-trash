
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
		Dialog.resize(736, 410)

		self.verticalLayout_3 = QtGui.QVBoxLayout(Dialog)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.messageLabel = QtGui.QLabel(Dialog)

		font = QtGui.QFont()
		font.setPointSize(9)
		self.messageLabel.setFont(font)
		self.messageLabel.setObjectName(_fromUtf8("messageLabel"))
		self.verticalLayout_3.addWidget(self.messageLabel)

		self.mainWidget = QtGui.QWidget(Dialog)
		self.mainWidget.setMinimumSize(QtCore.QSize(0, 52))
		self.mainWidget.setObjectName(_fromUtf8("mainWidget"))

		self.horizontalLayout_6 = QtGui.QHBoxLayout(self.mainWidget)
		self.horizontalLayout_6.setMargin(0)
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.widget = QtGui.QWidget(self.mainWidget)
		self.widget.setMaximumSize(QtCore.QSize(190, 16777215))
		self.widget.setObjectName(_fromUtf8("widget"))

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.widget)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setSpacing(3)
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.label_3 = QtGui.QLabel(self.widget)
		self.label_3.setToolTip(_fromUtf8(""))
		self.label_3.setObjectName(_fromUtf8("label_3"))
		self.horizontalLayout_3.addWidget(self.label_3)

		self.w_qcache_version = QtGui.QComboBox(self.widget)
		self.w_qcache_version.setToolTip(_fromUtf8(""))
		self.w_qcache_version.setObjectName(_fromUtf8("w_qcache_version"))
		self.horizontalLayout_3.addWidget(self.w_qcache_version)
		self.verticalLayout_2.addLayout(self.horizontalLayout_3)

		self.groupBox = QtGui.QGroupBox(self.widget)
		self.groupBox.setObjectName(_fromUtf8("groupBox"))

		self.verticalLayout = QtGui.QVBoxLayout(self.groupBox)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.w_cache = QtGui.QCheckBox(self.groupBox)
		self.w_cache.setChecked(True)
		self.w_cache.setObjectName(_fromUtf8("w_cache"))
		self.verticalLayout.addWidget(self.w_cache)

		self.w_assetsim = QtGui.QCheckBox(self.groupBox)
		self.w_assetsim.setObjectName(_fromUtf8("w_assetsim"))
		self.verticalLayout.addWidget(self.w_assetsim)

		self.w_groom = QtGui.QCheckBox(self.groupBox)
		self.w_groom.setObjectName(_fromUtf8("w_groom"))
		self.verticalLayout.addWidget(self.w_groom)

		self.w_runup = QtGui.QCheckBox(self.groupBox)
		self.w_runup.setObjectName(_fromUtf8("w_runup"))
		self.verticalLayout.addWidget(self.w_runup)

		self.w_stichAssetsim = QtGui.QCheckBox(self.groupBox)
		self.w_stichAssetsim.setObjectName(_fromUtf8("w_stichAssetsim"))
		self.verticalLayout.addWidget(self.w_stichAssetsim)

		self.w_stichGroom = QtGui.QCheckBox(self.groupBox)
		self.w_stichGroom.setObjectName(_fromUtf8("w_stichGroom"))
		self.verticalLayout.addWidget(self.w_stichGroom)
		self.verticalLayout_2.addWidget(self.groupBox)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.label_2 = QtGui.QLabel(self.widget)
		self.label_2.setObjectName(_fromUtf8("label_2"))
		self.horizontalLayout_2.addWidget(self.label_2)
		self.verticalLayout_2.addLayout(self.horizontalLayout_2)

		self.w_assets = AutoSizeTextEdit(self.widget)
		self.w_assets.setMinimumSize(QtCore.QSize(0, 0))
		self.w_assets.setMaximumSize(QtCore.QSize(16777215, 16777215))

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Segoe UI"))
		font.setPointSize(9)
		self.w_assets.setFont(font)
		self.w_assets.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.w_assets.setStyleSheet(_fromUtf8("border: 1px solid transparent"))
		self.w_assets.setFrameShape(QtGui.QFrame.NoFrame)
		self.w_assets.setFrameShadow(QtGui.QFrame.Plain)
		self.w_assets.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.w_assets.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.w_assets.setTabChangesFocus(True)
		self.w_assets.setObjectName(_fromUtf8("w_assets"))
		self.verticalLayout_2.addWidget(self.w_assets)

		spacerItem = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem)
		self.groupBox.raise_()
		self.w_assets.raise_()
		self.horizontalLayout_4.addWidget(self.widget)

		self.groupBox_2 = QtGui.QGroupBox(self.mainWidget)
		self.groupBox_2.setObjectName(_fromUtf8("groupBox_2"))

		self.horizontalLayout = QtGui.QHBoxLayout(self.groupBox_2)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.scenePath = QtGui.QPlainTextEdit(self.groupBox_2)
		self.scenePath.setReadOnly(True)
		self.scenePath.setObjectName(_fromUtf8("scenePath"))
		self.horizontalLayout.addWidget(self.scenePath)
		self.horizontalLayout_4.addWidget(self.groupBox_2)
		self.horizontalLayout_6.addLayout(self.horizontalLayout_4)
		self.verticalLayout_3.addWidget(self.mainWidget)

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		spacerItem1 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_5.addItem(spacerItem1)

		self.buttonBox = QtGui.QDialogButtonBox(Dialog)
		self.buttonBox.setOrientation(QtCore.Qt.Horizontal)
		self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel|QtGui.QDialogButtonBox.Ok)
		self.buttonBox.setObjectName(_fromUtf8("buttonBox"))
		self.horizontalLayout_5.addWidget(self.buttonBox)
		self.verticalLayout_3.addLayout(self.horizontalLayout_5)

		self.retranslateUi(Dialog)
		self.w_qcache_version.setCurrentIndex(-1)
		QtCore.QObject.connect(self.buttonBox, QtCore.SIGNAL(_fromUtf8("accepted()")), Dialog.accept)
		QtCore.QObject.connect(self.buttonBox, QtCore.SIGNAL(_fromUtf8("rejected()")), Dialog.reject)
		QtCore.QMetaObject.connectSlotsByName(Dialog)

	def retranslateUi(self, Dialog):
		Dialog.setWindowTitle(_translate("Dialog", "Submit Your Shit", None))
		self.messageLabel.setText(_translate("Dialog", "Message blablabla", None))
		self.label_3.setText(_translate("Dialog", "QCache:", None))
		self.groupBox.setTitle(_translate("Dialog", "Options", None))
		self.w_cache.setText(_translate("Dialog", "Cache", None))
		self.w_assetsim.setText(_translate("Dialog", "AssetSim", None))
		self.w_groom.setText(_translate("Dialog", "Groom", None))
		self.w_runup.setText(_translate("Dialog", "Manual RunUp", None))
		self.w_stichAssetsim.setToolTip(_translate("Dialog", "Submit assetsim stitch job", None))
		self.w_stichAssetsim.setText(_translate("Dialog", "Stitch AssetSim", None))
		self.w_stichGroom.setToolTip(_translate("Dialog", "Submit groom stich job", None))
		self.w_stichGroom.setText(_translate("Dialog", "Stitch Groom", None))
		self.label_2.setText(_translate("Dialog", "Assets:", None))
		self.groupBox_2.setTitle(_translate("Dialog", "Commands", None))
		self.scenePath.setPlainText(_translate("Dialog", "c:\\python27\\python.exe S:\\pipeline\\qscripts\\qcache\\qcache-1.8.5\\qcache\\submit\\submit_cache_to_qube.py  --projectname \"kardemommeby\"  --shots \"q009.0_s002.0\"  --animfile \"N:/kardemommeby/feature/footage/q009.0/anim/q009.0_s001tos008.5_anim.ma\"  --cache --bootstrap", None))

from qshot.entities.note.widgets.text import AutoSizeTextEdit

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Dialog = QtGui.QDialog()

	ui = Ui_Dialog()
	ui.setupUi(Dialog)
	Dialog.show()
	sys.exit(app.exec_())

