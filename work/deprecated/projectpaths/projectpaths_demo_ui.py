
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
		Dialog.resize(1126, 775)

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/fileicons/folder.gif")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		Dialog.setWindowIcon(icon)

		self.verticalLayout = QtGui.QVBoxLayout(Dialog)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.groupBox_2 = QtGui.QGroupBox(Dialog)
		self.groupBox_2.setMaximumSize(QtCore.QSize(16777215, 138))
		self.groupBox_2.setObjectName(_fromUtf8("groupBox_2"))

		self.horizontalLayout = QtGui.QHBoxLayout(self.groupBox_2)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.formLayout_2 = QtGui.QFormLayout()
		self.formLayout_2.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_2.setObjectName(_fromUtf8("formLayout_2"))

		self.label_1 = QtGui.QLabel(self.groupBox_2)
		self.label_1.setMinimumSize(QtCore.QSize(77, 0))
		self.label_1.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_1.setObjectName(_fromUtf8("label_1"))
		self.formLayout_2.setWidget(0, QtGui.QFormLayout.LabelRole, self.label_1)

		self.field_projectname = QtGui.QComboBox(self.groupBox_2)
		self.field_projectname.setObjectName(_fromUtf8("field_projectname"))
		self.field_projectname.addItem(_fromUtf8(""))
		self.field_projectname.addItem(_fromUtf8(""))
		self.field_projectname.addItem(_fromUtf8(""))
		self.field_projectname.addItem(_fromUtf8(""))
		self.field_projectname.addItem(_fromUtf8(""))
		self.field_projectname.addItem(_fromUtf8(""))
		self.field_projectname.addItem(_fromUtf8(""))
		self.formLayout_2.setWidget(0, QtGui.QFormLayout.FieldRole, self.field_projectname)

		self.label_2 = QtGui.QLabel(self.groupBox_2)
		self.label_2.setMinimumSize(QtCore.QSize(77, 0))
		self.label_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_2.setObjectName(_fromUtf8("label_2"))
		self.formLayout_2.setWidget(1, QtGui.QFormLayout.LabelRole, self.label_2)

		self.field_seqname = QtGui.QLineEdit(self.groupBox_2)
		self.field_seqname.setText(_fromUtf8(""))
		self.field_seqname.setObjectName(_fromUtf8("field_seqname"))
		self.formLayout_2.setWidget(1, QtGui.QFormLayout.FieldRole, self.field_seqname)

		self.label_4 = QtGui.QLabel(self.groupBox_2)
		self.label_4.setMinimumSize(QtCore.QSize(77, 0))
		self.label_4.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_4.setObjectName(_fromUtf8("label_4"))
		self.formLayout_2.setWidget(2, QtGui.QFormLayout.LabelRole, self.label_4)

		self.field_shotname = QtGui.QLineEdit(self.groupBox_2)
		self.field_shotname.setText(_fromUtf8(""))
		self.field_shotname.setObjectName(_fromUtf8("field_shotname"))
		self.formLayout_2.setWidget(2, QtGui.QFormLayout.FieldRole, self.field_shotname)
		self.horizontalLayout.addLayout(self.formLayout_2)

		self.formLayout_4 = QtGui.QFormLayout()
		self.formLayout_4.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_4.setObjectName(_fromUtf8("formLayout_4"))

		self.layerLabel = QtGui.QLabel(self.groupBox_2)
		self.layerLabel.setObjectName(_fromUtf8("layerLabel"))
		self.formLayout_4.setWidget(0, QtGui.QFormLayout.LabelRole, self.layerLabel)

		self.rpassLabel = QtGui.QLabel(self.groupBox_2)
		self.rpassLabel.setObjectName(_fromUtf8("rpassLabel"))
		self.formLayout_4.setWidget(1, QtGui.QFormLayout.LabelRole, self.rpassLabel)

		self.field_rpass = QtGui.QLineEdit(self.groupBox_2)
		self.field_rpass.setObjectName(_fromUtf8("field_rpass"))
		self.formLayout_4.setWidget(1, QtGui.QFormLayout.FieldRole, self.field_rpass)

		self.qualityLabel = QtGui.QLabel(self.groupBox_2)
		self.qualityLabel.setObjectName(_fromUtf8("qualityLabel"))
		self.formLayout_4.setWidget(2, QtGui.QFormLayout.LabelRole, self.qualityLabel)

		self.field_quality = QtGui.QComboBox(self.groupBox_2)
		self.field_quality.setObjectName(_fromUtf8("field_quality"))
		self.field_quality.addItem(_fromUtf8(""))
		self.field_quality.setItemText(0, _fromUtf8(""))
		self.field_quality.addItem(_fromUtf8(""))
		self.field_quality.addItem(_fromUtf8(""))
		self.field_quality.addItem(_fromUtf8(""))
		self.field_quality.addItem(_fromUtf8(""))
		self.field_quality.addItem(_fromUtf8(""))
		self.formLayout_4.setWidget(2, QtGui.QFormLayout.FieldRole, self.field_quality)

		self.field_layer = QtGui.QComboBox(self.groupBox_2)
		self.field_layer.setEditable(True)
		self.field_layer.setObjectName(_fromUtf8("field_layer"))
		self.field_layer.addItem(_fromUtf8(""))
		self.field_layer.setItemText(0, _fromUtf8(""))
		self.field_layer.addItem(_fromUtf8(""))
		self.field_layer.addItem(_fromUtf8(""))
		self.field_layer.addItem(_fromUtf8(""))
		self.field_layer.addItem(_fromUtf8(""))
		self.field_layer.addItem(_fromUtf8(""))
		self.field_layer.addItem(_fromUtf8(""))
		self.field_layer.addItem(_fromUtf8(""))
		self.formLayout_4.setWidget(0, QtGui.QFormLayout.FieldRole, self.field_layer)
		self.horizontalLayout.addLayout(self.formLayout_4)

		self.formLayout_3 = QtGui.QFormLayout()
		self.formLayout_3.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_3.setObjectName(_fromUtf8("formLayout_3"))

		self.versionLabel = QtGui.QLabel(self.groupBox_2)
		self.versionLabel.setEnabled(True)
		self.versionLabel.setMinimumSize(QtCore.QSize(0, 0))
		self.versionLabel.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.versionLabel.setObjectName(_fromUtf8("versionLabel"))
		self.formLayout_3.setWidget(0, QtGui.QFormLayout.LabelRole, self.versionLabel)

		self.field_version = QtGui.QSpinBox(self.groupBox_2)
		self.field_version.setMinimum(1)
		self.field_version.setObjectName(_fromUtf8("field_version"))
		self.formLayout_3.setWidget(0, QtGui.QFormLayout.FieldRole, self.field_version)

		self.field_frame = QtGui.QSpinBox(self.groupBox_2)
		self.field_frame.setMaximum(99999)
		self.field_frame.setProperty("value", 1001)
		self.field_frame.setObjectName(_fromUtf8("field_frame"))
		self.formLayout_3.setWidget(1, QtGui.QFormLayout.FieldRole, self.field_frame)

		self.frameLabel = QtGui.QLabel(self.groupBox_2)
		self.frameLabel.setObjectName(_fromUtf8("frameLabel"))
		self.formLayout_3.setWidget(1, QtGui.QFormLayout.LabelRole, self.frameLabel)

		self.extLabel = QtGui.QLabel(self.groupBox_2)
		self.extLabel.setObjectName(_fromUtf8("extLabel"))
		self.formLayout_3.setWidget(2, QtGui.QFormLayout.LabelRole, self.extLabel)

		self.field_ext = QtGui.QComboBox(self.groupBox_2)
		self.field_ext.setObjectName(_fromUtf8("field_ext"))
		self.field_ext.addItem(_fromUtf8(""))
		self.field_ext.addItem(_fromUtf8(""))
		self.field_ext.addItem(_fromUtf8(""))
		self.field_ext.addItem(_fromUtf8(""))
		self.field_ext.addItem(_fromUtf8(""))
		self.field_ext.addItem(_fromUtf8(""))
		self.formLayout_3.setWidget(2, QtGui.QFormLayout.FieldRole, self.field_ext)
		self.horizontalLayout.addLayout(self.formLayout_3)

		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)

		self.verticalLayout_3 = QtGui.QVBoxLayout()
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.applyButton = QtGui.QPushButton(self.groupBox_2)
		self.applyButton.setMinimumSize(QtCore.QSize(93, 25))

		font = QtGui.QFont()
		font.setBold(False)
		font.setWeight(50)
		self.applyButton.setFont(font)
		self.applyButton.setObjectName(_fromUtf8("applyButton"))
		self.verticalLayout_3.addWidget(self.applyButton)

		self.resetButton = QtGui.QPushButton(self.groupBox_2)
		self.resetButton.setMinimumSize(QtCore.QSize(93, 25))

		font = QtGui.QFont()
		font.setBold(False)
		font.setWeight(50)
		self.resetButton.setFont(font)
		self.resetButton.setObjectName(_fromUtf8("resetButton"))
		self.verticalLayout_3.addWidget(self.resetButton)

		self.clearButton = QtGui.QPushButton(self.groupBox_2)
		self.clearButton.setEnabled(False)
		self.clearButton.setMinimumSize(QtCore.QSize(93, 25))

		font = QtGui.QFont()
		font.setBold(False)
		font.setWeight(50)
		self.clearButton.setFont(font)
		self.clearButton.setObjectName(_fromUtf8("clearButton"))
		self.verticalLayout_3.addWidget(self.clearButton)

		self.checkBox_unc = QtGui.QCheckBox(self.groupBox_2)
		self.checkBox_unc.setObjectName(_fromUtf8("checkBox_unc"))
		self.verticalLayout_3.addWidget(self.checkBox_unc)

		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_3.addItem(spacerItem1)
		self.horizontalLayout.addLayout(self.verticalLayout_3)
		self.verticalLayout.addWidget(self.groupBox_2)

		self.retranslateUi(Dialog)
		self.field_quality.setCurrentIndex(5)
		self.field_layer.setCurrentIndex(4)
		self.field_ext.setCurrentIndex(4)
		QtCore.QMetaObject.connectSlotsByName(Dialog)

	def retranslateUi(self, Dialog):
		Dialog.setWindowTitle(_translate("Dialog", "ProjectPaths Demo", None))
		self.groupBox_2.setTitle(_translate("Dialog", "Arguments", None))
		self.label_1.setText(_translate("Dialog", "projectname", None))
		self.field_projectname.setItemText(0, _translate("Dialog", "kutoppen", None))
		self.field_projectname.setItemText(1, _translate("Dialog", "sabeltann", None))
		self.field_projectname.setItemText(2, _translate("Dialog", "elias", None))
		self.field_projectname.setItemText(3, _translate("Dialog", "pelle2", None))
		self.field_projectname.setItemText(4, _translate("Dialog", "solan", None))
		self.field_projectname.setItemText(5, _translate("Dialog", "big_buck_bunny", None))
		self.field_projectname.setItemText(6, _translate("Dialog", "sintel", None))
		self.label_2.setText(_translate("Dialog", "seqname", None))
		self.label_4.setText(_translate("Dialog", "shotname", None))
		self.layerLabel.setText(_translate("Dialog", "layer", None))
		self.rpassLabel.setText(_translate("Dialog", "rpass", None))
		self.field_rpass.setText(_translate("Dialog", "beauty", None))
		self.qualityLabel.setText(_translate("Dialog", "quality", None))
		self.field_quality.setItemText(1, _translate("Dialog", "slap", None))
		self.field_quality.setItemText(2, _translate("Dialog", "preview", None))
		self.field_quality.setItemText(3, _translate("Dialog", "preview_still", None))
		self.field_quality.setItemText(4, _translate("Dialog", "still", None))
		self.field_quality.setItemText(5, _translate("Dialog", "full", None))
		self.field_layer.setItemText(1, _translate("Dialog", "main", None))
		self.field_layer.setItemText(2, _translate("Dialog", "bg", None))
		self.field_layer.setItemText(3, _translate("Dialog", "fg", None))
		self.field_layer.setItemText(4, _translate("Dialog", "blood_everywhere", None))
		self.field_layer.setItemText(5, _translate("Dialog", "fix", None))
		self.field_layer.setItemText(6, _translate("Dialog", "fog", None))
		self.field_layer.setItemText(7, _translate("Dialog", "fuck", None))
		self.versionLabel.setText(_translate("Dialog", "version", None))
		self.frameLabel.setText(_translate("Dialog", "frame", None))
		self.extLabel.setText(_translate("Dialog", "ext", None))
		self.field_ext.setItemText(0, _translate("Dialog", "%s", None))
		self.field_ext.setItemText(1, _translate("Dialog", "jpg", None))
		self.field_ext.setItemText(2, _translate("Dialog", "jpeg", None))
		self.field_ext.setItemText(3, _translate("Dialog", "png", None))
		self.field_ext.setItemText(4, _translate("Dialog", "exr", None))
		self.field_ext.setItemText(5, _translate("Dialog", "dxr", None))
		self.applyButton.setText(_translate("Dialog", "Apply", None))
		self.resetButton.setText(_translate("Dialog", "Reset", None))
		self.clearButton.setText(_translate("Dialog", "Clear", None))
		self.checkBox_unc.setText(_translate("Dialog", "UNC paths", None))


if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Dialog = QtGui.QDialog()

	ui = Ui_Dialog()
	ui.setupUi(Dialog)
	Dialog.show()
	sys.exit(app.exec_())

