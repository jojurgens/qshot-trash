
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
		Dialog.resize(555, 204)

		self.verticalLayout_2 = QtGui.QVBoxLayout(Dialog)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.w_operation_strip = QtGui.QRadioButton(Dialog)
		self.w_operation_strip.setMinimumSize(QtCore.QSize(120, 0))
		self.w_operation_strip.setChecked(True)
		self.w_operation_strip.setObjectName(_fromUtf8("w_operation_strip"))
		self.horizontalLayout_5.addWidget(self.w_operation_strip)

		self.w_strip = QtGui.QLineEdit(Dialog)
		self.w_strip.setObjectName(_fromUtf8("w_strip"))
		self.horizontalLayout_5.addWidget(self.w_strip)
		self.verticalLayout_2.addLayout(self.horizontalLayout_5)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.w_operation_remove = QtGui.QRadioButton(Dialog)
		self.w_operation_remove.setMinimumSize(QtCore.QSize(120, 0))
		self.w_operation_remove.setChecked(False)
		self.w_operation_remove.setObjectName(_fromUtf8("w_operation_remove"))
		self.horizontalLayout.addWidget(self.w_operation_remove)

		self.w_remove = QtGui.QLineEdit(Dialog)
		self.w_remove.setEnabled(False)
		self.w_remove.setObjectName(_fromUtf8("w_remove"))
		self.horizontalLayout.addWidget(self.w_remove)
		self.verticalLayout_2.addLayout(self.horizontalLayout)

		self.w_operation_search_replace = QtGui.QRadioButton(Dialog)
		self.w_operation_search_replace.setEnabled(False)
		self.w_operation_search_replace.setObjectName(_fromUtf8("w_operation_search_replace"))
		self.verticalLayout_2.addWidget(self.w_operation_search_replace)

		self.widget = QtGui.QWidget(Dialog)
		self.widget.setEnabled(False)
		self.widget.setObjectName(_fromUtf8("widget"))

		self.verticalLayout = QtGui.QVBoxLayout(self.widget)
		self.verticalLayout.setMargin(0)
		self.verticalLayout.setSpacing(6)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.label_2 = QtGui.QLabel(self.widget)
		self.label_2.setMinimumSize(QtCore.QSize(120, 0))
		self.label_2.setObjectName(_fromUtf8("label_2"))
		self.horizontalLayout_2.addWidget(self.label_2)

		self.w_search = QtGui.QLineEdit(self.widget)
		self.w_search.setObjectName(_fromUtf8("w_search"))
		self.horizontalLayout_2.addWidget(self.w_search)
		self.verticalLayout.addLayout(self.horizontalLayout_2)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.label = QtGui.QLabel(self.widget)
		self.label.setMinimumSize(QtCore.QSize(120, 0))
		self.label.setObjectName(_fromUtf8("label"))
		self.horizontalLayout_3.addWidget(self.label)

		self.w_replace = QtGui.QLineEdit(self.widget)
		self.w_replace.setObjectName(_fromUtf8("w_replace"))
		self.horizontalLayout_3.addWidget(self.w_replace)
		self.verticalLayout.addLayout(self.horizontalLayout_3)
		self.verticalLayout_2.addWidget(self.widget)

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_4.addItem(spacerItem)

		self.w_only_if_exists = QtGui.QCheckBox(Dialog)
		self.w_only_if_exists.setEnabled(False)
		self.w_only_if_exists.setObjectName(_fromUtf8("w_only_if_exists"))
		self.horizontalLayout_4.addWidget(self.w_only_if_exists)
		self.verticalLayout_2.addLayout(self.horizontalLayout_4)

		self.buttonBox = QtGui.QDialogButtonBox(Dialog)
		self.buttonBox.setOrientation(QtCore.Qt.Horizontal)
		self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel|QtGui.QDialogButtonBox.Ok)
		self.buttonBox.setObjectName(_fromUtf8("buttonBox"))
		self.verticalLayout_2.addWidget(self.buttonBox)

		self.retranslateUi(Dialog)
		QtCore.QObject.connect(self.buttonBox, QtCore.SIGNAL(_fromUtf8("accepted()")), Dialog.accept)
		QtCore.QObject.connect(self.buttonBox, QtCore.SIGNAL(_fromUtf8("rejected()")), Dialog.reject)
		QtCore.QObject.connect(self.w_operation_remove, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.widget.setDisabled)
		QtCore.QObject.connect(self.w_operation_search_replace, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.widget.setEnabled)
		QtCore.QObject.connect(self.w_operation_search_replace, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_remove.setDisabled)
		QtCore.QObject.connect(self.w_operation_remove, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_remove.setEnabled)
		QtCore.QObject.connect(self.w_operation_strip, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_remove.setDisabled)
		QtCore.QObject.connect(self.w_operation_strip, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.widget.setDisabled)
		QtCore.QObject.connect(self.w_operation_remove, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_strip.setDisabled)
		QtCore.QObject.connect(self.w_operation_strip, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_strip.setEnabled)
		QtCore.QMetaObject.connectSlotsByName(Dialog)

	def retranslateUi(self, Dialog):
		Dialog.setWindowTitle(_translate("Dialog", "Dialog", None))
		self.w_operation_strip.setText(_translate("Dialog", "Strip before", None))
		self.w_operation_remove.setText(_translate("Dialog", "Remove from path:", None))
		self.w_operation_search_replace.setText(_translate("Dialog", "Search/Replace", None))
		self.label_2.setText(_translate("Dialog", "Search for", None))
		self.label.setText(_translate("Dialog", "Replace with", None))
		self.w_only_if_exists.setText(_translate("Dialog", "Only change path if file/folder exists", None))


if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Dialog = QtGui.QDialog()

	ui = Ui_Dialog()
	ui.setupUi(Dialog)
	Dialog.show()
	sys.exit(app.exec_())

