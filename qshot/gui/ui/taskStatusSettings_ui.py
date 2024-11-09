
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
		Dialog.resize(418, 302)

		self.verticalLayout_3 = QtGui.QVBoxLayout(Dialog)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.groupBox = QtGui.QGroupBox(Dialog)
		self.groupBox.setObjectName(_fromUtf8("groupBox"))

		self.verticalLayout = QtGui.QVBoxLayout(self.groupBox)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.textBrowser = QtGui.QTextBrowser(self.groupBox)
		self.textBrowser.setStyleSheet(_fromUtf8("background-color:rgb(65,65,65);\n"
"color: rgb(180,180,180);"))
		self.textBrowser.setFrameShape(QtGui.QFrame.NoFrame)
		self.textBrowser.setObjectName(_fromUtf8("textBrowser"))
		self.verticalLayout.addWidget(self.textBrowser)

		self.formLayout = QtGui.QFormLayout()
		self.formLayout.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout.setObjectName(_fromUtf8("formLayout"))

		self.noneLabel = QtGui.QLabel(self.groupBox)
		self.noneLabel.setObjectName(_fromUtf8("noneLabel"))
		self.formLayout.setWidget(0, QtGui.QFormLayout.LabelRole, self.noneLabel)

		self.w_none = QtGui.QLineEdit(self.groupBox)
		self.w_none.setEnabled(False)
		self.w_none.setObjectName(_fromUtf8("w_none"))
		self.formLayout.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_none)

		self.workLabel = QtGui.QLabel(self.groupBox)
		self.workLabel.setObjectName(_fromUtf8("workLabel"))
		self.formLayout.setWidget(1, QtGui.QFormLayout.LabelRole, self.workLabel)

		self.w_work = QtGui.QLineEdit(self.groupBox)
		self.w_work.setEnabled(False)
		self.w_work.setObjectName(_fromUtf8("w_work"))
		self.formLayout.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_work)

		self.doneLabel = QtGui.QLabel(self.groupBox)
		self.doneLabel.setObjectName(_fromUtf8("doneLabel"))
		self.formLayout.setWidget(2, QtGui.QFormLayout.LabelRole, self.doneLabel)

		self.w_done = QtGui.QLineEdit(self.groupBox)
		self.w_done.setEnabled(False)
		self.w_done.setObjectName(_fromUtf8("w_done"))
		self.formLayout.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_done)
		self.verticalLayout.addLayout(self.formLayout)

		self.w_save_summary_status_default = QtGui.QCheckBox(self.groupBox)
		self.w_save_summary_status_default.setEnabled(False)
		self.w_save_summary_status_default.setObjectName(_fromUtf8("w_save_summary_status_default"))
		self.verticalLayout.addWidget(self.w_save_summary_status_default)
		self.verticalLayout_2.addWidget(self.groupBox)

		spacerItem = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem)
		self.horizontalLayout.addLayout(self.verticalLayout_2)

		self.treeWidget = QtGui.QTreeWidget(Dialog)

		font = QtGui.QFont()
		font.setPointSize(8)
		self.treeWidget.setFont(font)
		self.treeWidget.setRootIsDecorated(True)
		self.treeWidget.setHeaderHidden(True)
		self.treeWidget.setObjectName(_fromUtf8("treeWidget"))
		self.horizontalLayout.addWidget(self.treeWidget)
		self.verticalLayout_3.addLayout(self.horizontalLayout)

		self.buttonBox = QtGui.QDialogButtonBox(Dialog)
		self.buttonBox.setEnabled(False)
		self.buttonBox.setOrientation(QtCore.Qt.Horizontal)
		self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel|QtGui.QDialogButtonBox.Ok)
		self.buttonBox.setObjectName(_fromUtf8("buttonBox"))
		self.verticalLayout_3.addWidget(self.buttonBox)

		self.retranslateUi(Dialog)
		QtCore.QObject.connect(self.buttonBox, QtCore.SIGNAL(_fromUtf8("accepted()")), Dialog.accept)
		QtCore.QObject.connect(self.buttonBox, QtCore.SIGNAL(_fromUtf8("rejected()")), Dialog.reject)
		QtCore.QMetaObject.connectSlotsByName(Dialog)

	def retranslateUi(self, Dialog):
		Dialog.setWindowTitle(_translate("Dialog", "Dialog", None))
		self.groupBox.setTitle(_translate("Dialog", "Summary Statuses", None))
		self.textBrowser.setHtml(_translate("Dialog", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:8.25pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">This decides how the summary statuses are caculated. Edit the text below to change it. </span></p>\n"
"<p style=\"-qt-paragraph-type:empty; margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px; font-size:8pt;\"><br /></p>\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">If you enable </span><span style=\" font-size:8pt; font-weight:600;\">Save as default</span><span style=\" font-size:8pt;\">, the values will be saved to the database as the default, which will affect how everyone sees the statuses. Otherwise, it only applies to this user session.</span></p></body></html>", None))
		self.noneLabel.setText(_translate("Dialog", "None", None))
		self.w_none.setText(_translate("Dialog", "wtg rdy", None))
		self.workLabel.setText(_translate("Dialog", "Work", None))
		self.w_work.setText(_translate("Dialog", "ip view rej tchk tfix hld rev", None))
		self.doneLabel.setText(_translate("Dialog", "Done", None))
		self.w_done.setText(_translate("Dialog", "apr fin wish", None))
		self.w_save_summary_status_default.setText(_translate("Dialog", "Save as default", None))
		self.treeWidget.headerItem().setText(0, _translate("Dialog", "1", None))

import qshot.gui.ui.icons.qrc

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Dialog = QtGui.QDialog()

	ui = Ui_Dialog()
	ui.setupUi(Dialog)
	Dialog.show()
	sys.exit(app.exec_())

