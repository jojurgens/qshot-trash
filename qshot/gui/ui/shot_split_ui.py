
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
		Dialog.resize(439, 153)

		self.verticalLayout = QtGui.QVBoxLayout(Dialog)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.l_source_shot = QtGui.QLabel(Dialog)

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(True)
		font.setWeight(75)
		self.l_source_shot.setFont(font)
		self.l_source_shot.setObjectName(_fromUtf8("l_source_shot"))
		self.verticalLayout.addWidget(self.l_source_shot)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.l_shotname = QtGui.QLabel(Dialog)
		self.l_shotname.setMinimumSize(QtCore.QSize(80, 0))
		self.l_shotname.setMaximumSize(QtCore.QSize(80, 16777215))
		self.l_shotname.setObjectName(_fromUtf8("l_shotname"))
		self.horizontalLayout.addWidget(self.l_shotname)

		self.w_shotname = QtGui.QLineEdit(Dialog)
		self.w_shotname.setMinimumSize(QtCore.QSize(90, 0))
		self.w_shotname.setMaximumSize(QtCore.QSize(90, 16777215))
		self.w_shotname.setText(_fromUtf8(""))
		self.w_shotname.setObjectName(_fromUtf8("w_shotname"))
		self.horizontalLayout.addWidget(self.w_shotname)

		self.label = QtGui.QLabel(Dialog)
		self.label.setStyleSheet(_fromUtf8("color:grey"))
		self.label.setObjectName(_fromUtf8("label"))
		self.horizontalLayout.addWidget(self.label)
		self.verticalLayout.addLayout(self.horizontalLayout)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.l_startframe = QtGui.QLabel(Dialog)
		self.l_startframe.setMinimumSize(QtCore.QSize(80, 0))
		self.l_startframe.setMaximumSize(QtCore.QSize(80, 16777215))
		self.l_startframe.setObjectName(_fromUtf8("l_startframe"))
		self.horizontalLayout_2.addWidget(self.l_startframe)

		self.w_startframe = QtGui.QSpinBox(Dialog)
		self.w_startframe.setMinimumSize(QtCore.QSize(90, 0))
		self.w_startframe.setMaximumSize(QtCore.QSize(90, 16777215))
		self.w_startframe.setMinimum(-1)
		self.w_startframe.setMaximum(999999)
		self.w_startframe.setProperty("value", -1)
		self.w_startframe.setObjectName(_fromUtf8("w_startframe"))
		self.horizontalLayout_2.addWidget(self.w_startframe)

		self.label_2 = QtGui.QLabel(Dialog)
		self.label_2.setStyleSheet(_fromUtf8("color:grey"))
		self.label_2.setObjectName(_fromUtf8("label_2"))
		self.horizontalLayout_2.addWidget(self.label_2)
		self.verticalLayout.addLayout(self.horizontalLayout_2)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.l_version_id = QtGui.QLabel(Dialog)
		self.l_version_id.setMinimumSize(QtCore.QSize(80, 0))
		self.l_version_id.setMaximumSize(QtCore.QSize(80, 16777215))
		self.l_version_id.setObjectName(_fromUtf8("l_version_id"))
		self.horizontalLayout_3.addWidget(self.l_version_id)

		self.w_version_id = QtGui.QSpinBox(Dialog)
		self.w_version_id.setMinimumSize(QtCore.QSize(90, 0))
		self.w_version_id.setMaximumSize(QtCore.QSize(90, 16777215))
		self.w_version_id.setMaximum(9999999)
		self.w_version_id.setObjectName(_fromUtf8("w_version_id"))
		self.horizontalLayout_3.addWidget(self.w_version_id)

		self.label_3 = QtGui.QLabel(Dialog)
		self.label_3.setStyleSheet(_fromUtf8("color:grey"))
		self.label_3.setObjectName(_fromUtf8("label_3"))
		self.horizontalLayout_3.addWidget(self.label_3)
		self.verticalLayout.addLayout(self.horizontalLayout_3)

		self.buttonBox = QtGui.QDialogButtonBox(Dialog)
		self.buttonBox.setOrientation(QtCore.Qt.Horizontal)
		self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel|QtGui.QDialogButtonBox.Ok)
		self.buttonBox.setObjectName(_fromUtf8("buttonBox"))
		self.verticalLayout.addWidget(self.buttonBox)

		self.retranslateUi(Dialog)
		QtCore.QObject.connect(self.buttonBox, QtCore.SIGNAL(_fromUtf8("accepted()")), Dialog.accept)
		QtCore.QObject.connect(self.buttonBox, QtCore.SIGNAL(_fromUtf8("rejected()")), Dialog.reject)
		QtCore.QMetaObject.connectSlotsByName(Dialog)

	def retranslateUi(self, Dialog):
		Dialog.setWindowTitle(_translate("Dialog", "Dialog", None))
		self.l_source_shot.setText(_translate("Dialog", "Split shot", None))
		self.l_shotname.setText(_translate("Dialog", "New shot name", None))
		self.w_shotname.setToolTip(_translate("Dialog", "Enter the name of  the second, new shot", None))
		self.label.setText(_translate("Dialog", "Enter the name of the second, new shot", None))
		self.l_startframe.setText(_translate("Dialog", "Start frame", None))
		self.label_2.setText(_translate("Dialog", "The frame the new shot starts on. The last frame\n"
"of the original shot will be adjusted accordingly", None))
		self.l_version_id.setText(_translate("Dialog", "Version id", None))
		self.label_3.setText(_translate("Dialog", "Duplicate a version and assign it to the new shot", None))


if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Dialog = QtGui.QDialog()

	ui = Ui_Dialog()
	ui.setupUi(Dialog)
	Dialog.show()
	sys.exit(app.exec_())

