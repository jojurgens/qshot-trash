# -*- coding: utf-8 -*-

# Form implementation generated from reading ui file 'demo.ui'
#
# Created: Thu May 29 00:19:47 2014
#      by: PyQt4 UI code generator 4.8.3
#
# WARNING! All changes made in this file will be lost!

from PyQt4 import QtCore, QtGui

try:
	utf = QtCore.QString.fromUtf8
except AttributeError:
	utf = lambda s: s

class Ui_Dialog(object):
	def setupUi(self, Dialog):

		Dialog.resize(1012, 467)
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(utf("S:/pipeline/qScripts/qScripts_jj/qscripts/packages/gui/resources/fileicons/folder.gif")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		Dialog.setWindowIcon(icon)
		self.verticalLayout = QtGui.QVBoxLayout(Dialog)

		self.groupBox_2 = QtGui.QGroupBox(Dialog)
		self.groupBox_2.setMaximumSize(QtCore.QSize(16777215, 138))

		self.horizontalLayout = QtGui.QHBoxLayout(self.groupBox_2)

		self.formLayout_2 = QtGui.QFormLayout()
		self.formLayout_2.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)

		self.label_1 = QtGui.QLabel(self.groupBox_2)
		self.label_1.setMinimumSize(QtCore.QSize(77, 0))
		self.label_1.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)

		self.formLayout_2.setWidget(0, QtGui.QFormLayout.LabelRole, self.label_1)
		self.field_projectname = QtGui.QComboBox(self.groupBox_2)

		self.field_projectname.addItem(utf(""))
		self.field_projectname.addItem(utf(""))
		self.field_projectname.addItem(utf(""))
		self.field_projectname.addItem(utf(""))
		self.field_projectname.addItem(utf(""))
		self.field_projectname.addItem(utf(""))
		self.formLayout_2.setWidget(0, QtGui.QFormLayout.FieldRole, self.field_projectname)
		self.label_2 = QtGui.QLabel(self.groupBox_2)
		self.label_2.setMinimumSize(QtCore.QSize(77, 0))
		self.label_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)

		self.formLayout_2.setWidget(1, QtGui.QFormLayout.LabelRole, self.label_2)
		self.field_seqname = QtGui.QLineEdit(self.groupBox_2)
		self.field_seqname.setText(utf(""))

		self.formLayout_2.setWidget(1, QtGui.QFormLayout.FieldRole, self.field_seqname)
		self.label_4 = QtGui.QLabel(self.groupBox_2)
		self.label_4.setMinimumSize(QtCore.QSize(77, 0))
		self.label_4.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)

		self.formLayout_2.setWidget(2, QtGui.QFormLayout.LabelRole, self.label_4)
		self.field_shotname = QtGui.QLineEdit(self.groupBox_2)
		self.field_shotname.setText(utf(""))

		self.formLayout_2.setWidget(2, QtGui.QFormLayout.FieldRole, self.field_shotname)
		self.horizontalLayout.addLayout(self.formLayout_2)
		self.formLayout = QtGui.QFormLayout()
		self.formLayout.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)

		self.label_8 = QtGui.QLabel(self.groupBox_2)
		self.label_8.setEnabled(False)
		self.label_8.setMinimumSize(QtCore.QSize(77, 0))
		font = QtGui.QFont()
		font.setWeight(50)
		font.setBold(False)
		self.label_8.setFont(font)
		self.label_8.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)

		self.formLayout.setWidget(0, QtGui.QFormLayout.LabelRole, self.label_8)
		self.field_assetname = QtGui.QLineEdit(self.groupBox_2)
		self.field_assetname.setEnabled(False)
		font = QtGui.QFont()
		font.setWeight(50)
		font.setBold(False)
		self.field_assetname.setFont(font)
		self.field_assetname.setText(utf(""))

		self.formLayout.setWidget(0, QtGui.QFormLayout.FieldRole, self.field_assetname)
		self.label_7 = QtGui.QLabel(self.groupBox_2)
		self.label_7.setEnabled(False)
		self.label_7.setMinimumSize(QtCore.QSize(77, 0))
		font = QtGui.QFont()
		font.setWeight(50)
		font.setBold(False)
		self.label_7.setFont(font)
		self.label_7.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)

		self.formLayout.setWidget(1, QtGui.QFormLayout.LabelRole, self.label_7)
		self.field_asset_type = QtGui.QLineEdit(self.groupBox_2)
		self.field_asset_type.setEnabled(False)
		font = QtGui.QFont()
		font.setWeight(50)
		font.setBold(False)
		self.field_asset_type.setFont(font)
		self.field_asset_type.setText(utf(""))

		self.formLayout.setWidget(1, QtGui.QFormLayout.FieldRole, self.field_asset_type)
		self.label_6 = QtGui.QLabel(self.groupBox_2)
		self.label_6.setEnabled(False)
		self.label_6.setMinimumSize(QtCore.QSize(77, 0))
		font = QtGui.QFont()
		font.setWeight(50)
		font.setBold(False)
		self.label_6.setFont(font)
		self.label_6.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)

		self.formLayout.setWidget(2, QtGui.QFormLayout.LabelRole, self.label_6)
		self.field_asset_category = QtGui.QLineEdit(self.groupBox_2)
		self.field_asset_category.setEnabled(False)
		font = QtGui.QFont()
		font.setWeight(50)
		font.setBold(False)
		self.field_asset_category.setFont(font)
		self.field_asset_category.setText(utf(""))

		self.formLayout.setWidget(2, QtGui.QFormLayout.FieldRole, self.field_asset_category)
		self.horizontalLayout.addLayout(self.formLayout)
		self.formLayout_3 = QtGui.QFormLayout()
		self.formLayout_3.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)

		self.label_5 = QtGui.QLabel(self.groupBox_2)
		self.label_5.setEnabled(False)
		self.label_5.setMinimumSize(QtCore.QSize(77, 0))
		self.label_5.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)

		self.formLayout_3.setWidget(0, QtGui.QFormLayout.LabelRole, self.label_5)
		self.field_step = QtGui.QComboBox(self.groupBox_2)

		self.field_step.addItem(utf(""))
		self.field_step.addItem(utf(""))
		self.field_step.addItem(utf(""))
		self.field_step.addItem(utf(""))
		self.field_step.addItem(utf(""))
		self.field_step.addItem(utf(""))
		self.field_step.addItem(utf(""))
		self.formLayout_3.setWidget(0, QtGui.QFormLayout.FieldRole, self.field_step)
		self.field_size = QtGui.QLineEdit(self.groupBox_2)
		self.field_size.setEnabled(False)
		font = QtGui.QFont()
		font.setWeight(50)
		font.setBold(False)
		self.field_size.setFont(font)

		self.formLayout_3.setWidget(1, QtGui.QFormLayout.FieldRole, self.field_size)
		self.label_3 = QtGui.QLabel(self.groupBox_2)
		self.label_3.setEnabled(False)
		self.label_3.setMinimumSize(QtCore.QSize(77, 0))
		self.label_3.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)

		self.formLayout_3.setWidget(1, QtGui.QFormLayout.LabelRole, self.label_3)
		self.versionLabel = QtGui.QLabel(self.groupBox_2)
		self.versionLabel.setEnabled(False)
		self.versionLabel.setMinimumSize(QtCore.QSize(77, 0))
		self.versionLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)

		self.formLayout_3.setWidget(2, QtGui.QFormLayout.LabelRole, self.versionLabel)
		self.field_version = QtGui.QLineEdit(self.groupBox_2)
		self.field_version.setEnabled(False)

		self.formLayout_3.setWidget(2, QtGui.QFormLayout.FieldRole, self.field_version)
		self.horizontalLayout.addLayout(self.formLayout_3)
		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)
		self.verticalLayout_3 = QtGui.QVBoxLayout()

		self.applyButton = QtGui.QPushButton(self.groupBox_2)
		self.applyButton.setMinimumSize(QtCore.QSize(93, 25))
		font = QtGui.QFont()
		font.setWeight(50)
		font.setBold(False)
		self.applyButton.setFont(font)

		self.verticalLayout_3.addWidget(self.applyButton)
		self.resetButton = QtGui.QPushButton(self.groupBox_2)
		self.resetButton.setMinimumSize(QtCore.QSize(93, 25))
		font = QtGui.QFont()
		font.setWeight(50)
		font.setBold(False)
		self.resetButton.setFont(font)

		self.verticalLayout_3.addWidget(self.resetButton)
		self.clearButton = QtGui.QPushButton(self.groupBox_2)
		self.clearButton.setEnabled(False)
		self.clearButton.setMinimumSize(QtCore.QSize(93, 25))
		font = QtGui.QFont()
		font.setWeight(50)
		font.setBold(False)
		self.clearButton.setFont(font)

		self.verticalLayout_3.addWidget(self.clearButton)
		self.checkBox_unc = QtGui.QCheckBox(self.groupBox_2)

		self.verticalLayout_3.addWidget(self.checkBox_unc)
		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_3.addItem(spacerItem1)
		self.horizontalLayout.addLayout(self.verticalLayout_3)
		self.verticalLayout.addWidget(self.groupBox_2)

		self.retranslateUi(Dialog)
		QtCore.QMetaObject.connectSlotsByName(Dialog)

	def retranslateUi(self, Dialog):
		Dialog.setWindowTitle(QtGui.QApplication.translate("Dialog", "ProjectPaths Demo", None, QtGui.QApplication.UnicodeUTF8))
		self.groupBox_2.setTitle(QtGui.QApplication.translate("Dialog", "Arguments", None, QtGui.QApplication.UnicodeUTF8))
		self.label_1.setText(QtGui.QApplication.translate("Dialog", "projectname", None, QtGui.QApplication.UnicodeUTF8))
		self.field_projectname.setItemText(0, QtGui.QApplication.translate("Dialog", "knutsen", None, QtGui.QApplication.UnicodeUTF8))
		self.field_projectname.setItemText(1, QtGui.QApplication.translate("Dialog", "pelle2", None, QtGui.QApplication.UnicodeUTF8))
		self.field_projectname.setItemText(2, QtGui.QApplication.translate("Dialog", "solan", None, QtGui.QApplication.UnicodeUTF8))
		self.field_projectname.setItemText(3, QtGui.QApplication.translate("Dialog", "solan2", None, QtGui.QApplication.UnicodeUTF8))
		self.field_projectname.setItemText(4, QtGui.QApplication.translate("Dialog", "big_buck_bunny", None, QtGui.QApplication.UnicodeUTF8))
		self.field_projectname.setItemText(5, QtGui.QApplication.translate("Dialog", "sintel", None, QtGui.QApplication.UnicodeUTF8))
		self.label_2.setText(QtGui.QApplication.translate("Dialog", "seqname", None, QtGui.QApplication.UnicodeUTF8))
		self.label_4.setText(QtGui.QApplication.translate("Dialog", "shotname", None, QtGui.QApplication.UnicodeUTF8))
		self.label_8.setText(QtGui.QApplication.translate("Dialog", "layer", None, QtGui.QApplication.UnicodeUTF8))
		self.label_7.setText(QtGui.QApplication.translate("Dialog", "take", None, QtGui.QApplication.UnicodeUTF8))
		self.label_6.setText(QtGui.QApplication.translate("Dialog", "exposure", None, QtGui.QApplication.UnicodeUTF8))
		self.label_5.setText(QtGui.QApplication.translate("Dialog", "shot step", None, QtGui.QApplication.UnicodeUTF8))
		self.field_step.setItemText(0, QtGui.QApplication.translate("Dialog", "layout", None, QtGui.QApplication.UnicodeUTF8))
		self.field_step.setItemText(1, QtGui.QApplication.translate("Dialog", "block", None, QtGui.QApplication.UnicodeUTF8))
		self.field_step.setItemText(2, QtGui.QApplication.translate("Dialog", "anim", None, QtGui.QApplication.UnicodeUTF8))
		self.field_step.setItemText(3, QtGui.QApplication.translate("Dialog", "sim", None, QtGui.QApplication.UnicodeUTF8))
		self.field_step.setItemText(4, QtGui.QApplication.translate("Dialog", "light", None, QtGui.QApplication.UnicodeUTF8))
		self.field_step.setItemText(5, QtGui.QApplication.translate("Dialog", "render", None, QtGui.QApplication.UnicodeUTF8))
		self.field_step.setItemText(6, QtGui.QApplication.translate("Dialog", "comp", None, QtGui.QApplication.UnicodeUTF8))
		self.field_size.setToolTip(QtGui.QApplication.translate("Dialog", "Size of thumbnail. Default: 64. Possible values: 64, 128, 240, 320, 512, 720", None, QtGui.QApplication.UnicodeUTF8))
		self.label_3.setToolTip(QtGui.QApplication.translate("Dialog", "Size of thumbnail. Default: 64. Possible values: 64, 128, 240, 320, 512, 720", None, QtGui.QApplication.UnicodeUTF8))
		self.label_3.setText(QtGui.QApplication.translate("Dialog", "size", None, QtGui.QApplication.UnicodeUTF8))
		self.versionLabel.setText(QtGui.QApplication.translate("Dialog", "version", None, QtGui.QApplication.UnicodeUTF8))
		self.applyButton.setText(QtGui.QApplication.translate("Dialog", "Apply", None, QtGui.QApplication.UnicodeUTF8))
		self.resetButton.setText(QtGui.QApplication.translate("Dialog", "Reset", None, QtGui.QApplication.UnicodeUTF8))
		self.clearButton.setText(QtGui.QApplication.translate("Dialog", "Clear", None, QtGui.QApplication.UnicodeUTF8))
		self.checkBox_unc.setText(QtGui.QApplication.translate("Dialog", "UNC paths", None, QtGui.QApplication.UnicodeUTF8))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Dialog = QtGui.QDialog()
	ui = Ui_Dialog()
	ui.setupUi(Dialog)
	Dialog.show()
	sys.exit(app.exec_())

