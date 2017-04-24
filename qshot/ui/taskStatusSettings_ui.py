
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
		self.w_none.setObjectName(_fromUtf8("w_none"))

		self.formLayout.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_none)
		self.workLabel = QtGui.QLabel(self.groupBox)
		self.workLabel.setObjectName(_fromUtf8("workLabel"))

		self.formLayout.setWidget(1, QtGui.QFormLayout.LabelRole, self.workLabel)
		self.w_work = QtGui.QLineEdit(self.groupBox)
		self.w_work.setObjectName(_fromUtf8("w_work"))

		self.formLayout.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_work)
		self.doneLabel = QtGui.QLabel(self.groupBox)
		self.doneLabel.setObjectName(_fromUtf8("doneLabel"))

		self.formLayout.setWidget(2, QtGui.QFormLayout.LabelRole, self.doneLabel)
		self.w_done = QtGui.QLineEdit(self.groupBox)
		self.w_done.setObjectName(_fromUtf8("w_done"))

		self.formLayout.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_done)
		self.verticalLayout.addLayout(self.formLayout)
		self.w_save_summary_status_default = QtGui.QCheckBox(self.groupBox)
		self.w_save_summary_status_default.setObjectName(_fromUtf8("w_save_summary_status_default"))

		self.verticalLayout.addWidget(self.w_save_summary_status_default)
		self.verticalLayout_2.addWidget(self.groupBox)
		spacerItem = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem)
		self.horizontalLayout.addLayout(self.verticalLayout_2)
		self.listWidget = QtGui.QListWidget(Dialog)
		self.listWidget.setEnabled(True)
		self.listWidget.setMaximumSize(QtCore.QSize(100, 16777215))
		self.listWidget.setSelectionMode(QtGui.QAbstractItemView.NoSelection)
		self.listWidget.setObjectName(_fromUtf8("listWidget"))

		item = QtGui.QListWidgetItem()
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8(":/status/wtg")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		item.setIcon(icon)
		self.listWidget.addItem(item)
		item = QtGui.QListWidgetItem()
		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8(":/status/rdy")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		item.setIcon(icon1)
		self.listWidget.addItem(item)
		item = QtGui.QListWidgetItem()
		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/applications/qube_grey.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		item.setIcon(icon2)
		self.listWidget.addItem(item)
		item = QtGui.QListWidgetItem()
		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/applications/qube.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		item.setIcon(icon3)
		self.listWidget.addItem(item)
		item = QtGui.QListWidgetItem()
		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(_fromUtf8(":/status/ip")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		item.setIcon(icon4)
		self.listWidget.addItem(item)
		item = QtGui.QListWidgetItem()
		icon5 = QtGui.QIcon()
		icon5.addPixmap(QtGui.QPixmap(_fromUtf8(":/status/view")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		item.setIcon(icon5)
		self.listWidget.addItem(item)
		item = QtGui.QListWidgetItem()
		icon6 = QtGui.QIcon()
		icon6.addPixmap(QtGui.QPixmap(_fromUtf8(":/status/rej")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		item.setIcon(icon6)
		self.listWidget.addItem(item)
		item = QtGui.QListWidgetItem()
		icon7 = QtGui.QIcon()
		icon7.addPixmap(QtGui.QPixmap(_fromUtf8(":/status/tchk")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		item.setIcon(icon7)
		self.listWidget.addItem(item)
		item = QtGui.QListWidgetItem()
		icon8 = QtGui.QIcon()
		icon8.addPixmap(QtGui.QPixmap(_fromUtf8(":/status/tfix")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		item.setIcon(icon8)
		self.listWidget.addItem(item)
		item = QtGui.QListWidgetItem()
		icon9 = QtGui.QIcon()
		icon9.addPixmap(QtGui.QPixmap(_fromUtf8(":/status/stop")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		item.setIcon(icon9)
		self.listWidget.addItem(item)
		item = QtGui.QListWidgetItem()
		icon10 = QtGui.QIcon()
		icon10.addPixmap(QtGui.QPixmap(_fromUtf8(":/status/rev")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		item.setIcon(icon10)
		self.listWidget.addItem(item)
		item = QtGui.QListWidgetItem()
		icon11 = QtGui.QIcon()
		icon11.addPixmap(QtGui.QPixmap(_fromUtf8(":/status/apr")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		item.setIcon(icon11)
		self.listWidget.addItem(item)
		item = QtGui.QListWidgetItem()
		icon12 = QtGui.QIcon()
		icon12.addPixmap(QtGui.QPixmap(_fromUtf8(":/status/wish")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		item.setIcon(icon12)
		self.listWidget.addItem(item)
		item = QtGui.QListWidgetItem()
		icon13 = QtGui.QIcon()
		icon13.addPixmap(QtGui.QPixmap(_fromUtf8(":/status/fin")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		item.setIcon(icon13)
		self.listWidget.addItem(item)
		self.horizontalLayout.addWidget(self.listWidget)
		self.verticalLayout_3.addLayout(self.horizontalLayout)
		self.buttonBox = QtGui.QDialogButtonBox(Dialog)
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
		__sortingEnabled = self.listWidget.isSortingEnabled()
		self.listWidget.setSortingEnabled(False)
		item = self.listWidget.item(0)
		item.setText(_translate("Dialog", "wtg", None))
		item = self.listWidget.item(1)
		item.setText(_translate("Dialog", "rdy", None))
		item = self.listWidget.item(2)
		item.setText(_translate("Dialog", "pend", None))
		item = self.listWidget.item(3)
		item.setText(_translate("Dialog", "run", None))
		item = self.listWidget.item(4)
		item.setText(_translate("Dialog", "ip", None))
		item = self.listWidget.item(5)
		item.setText(_translate("Dialog", "view", None))
		item = self.listWidget.item(6)
		item.setText(_translate("Dialog", "rej", None))
		item = self.listWidget.item(7)
		item.setText(_translate("Dialog", "tchk", None))
		item = self.listWidget.item(8)
		item.setText(_translate("Dialog", "tfix", None))
		item = self.listWidget.item(9)
		item.setText(_translate("Dialog", "hld", None))
		item = self.listWidget.item(10)
		item.setText(_translate("Dialog", "rev", None))
		item = self.listWidget.item(11)
		item.setText(_translate("Dialog", "apr", None))
		item = self.listWidget.item(12)
		item.setText(_translate("Dialog", "wish", None))
		item = self.listWidget.item(13)
		item.setText(_translate("Dialog", "fin", None))
		self.listWidget.setSortingEnabled(__sortingEnabled)

import qshot.ui.icons.qrc

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Dialog = QtGui.QDialog()
	ui = Ui_Dialog()
	ui.setupUi(Dialog)
	Dialog.show()
	sys.exit(app.exec_())

