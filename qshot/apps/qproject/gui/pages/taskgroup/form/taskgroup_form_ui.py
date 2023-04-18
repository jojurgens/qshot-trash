
from qshot.qsix import unicode
from qshot import PACKAGE_ROOT
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text

_translate = tr

utf8 = unicode

utf = unicode

_fromUtf8 = unicode

class Ui_Form(object):

	def __getitem__(self, key):
		return self.__dict__[key]

	def setupUi(self, Form):
		Form.setObjectName(_fromUtf8("Form"))
		Form.resize(471, 713)

		font = QtGui.QFont()
		font.setPointSize(9)
		Form.setFont(font)

		self.verticalLayout = QtGui.QVBoxLayout(Form)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.titleLabel = QtGui.QLabel(Form)
		self.titleLabel.setMaximumSize(QtCore.QSize(16777215, 19))

		font = QtGui.QFont()
		font.setPointSize(11)
		font.setBold(True)
		font.setWeight(75)
		self.titleLabel.setFont(font)
		self.titleLabel.setObjectName(_fromUtf8("titleLabel"))
		self.verticalLayout.addWidget(self.titleLabel)

		self.formLayout = QtGui.QFormLayout()
		self.formLayout.setObjectName(_fromUtf8("formLayout"))

		self.codeLabel = QtGui.QLabel(Form)
		self.codeLabel.setMinimumSize(QtCore.QSize(100, 0))
		self.codeLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.codeLabel.setObjectName(_fromUtf8("codeLabel"))
		self.formLayout.setWidget(0, QtGui.QFormLayout.LabelRole, self.codeLabel)

		self._nfi_category = QtGui.QLineEdit(Form)
		self._nfi_category.setObjectName(_fromUtf8("_nfi_category"))
		self.formLayout.setWidget(0, QtGui.QFormLayout.FieldRole, self._nfi_category)

		self._nfi_name = QtGui.QLabel(Form)
		self._nfi_name.setMinimumSize(QtCore.QSize(100, 0))
		self._nfi_name.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self._nfi_name.setObjectName(_fromUtf8("_nfi_name"))
		self.formLayout.setWidget(1, QtGui.QFormLayout.LabelRole, self._nfi_name)

		self.w__nfi_name = QtGui.QLineEdit(Form)
		self.w__nfi_name.setObjectName(_fromUtf8("w__nfi_name"))
		self.formLayout.setWidget(1, QtGui.QFormLayout.FieldRole, self.w__nfi_name)

		self._projectnameLabel = QtGui.QLabel(Form)
		self._projectnameLabel.setMinimumSize(QtCore.QSize(100, 0))
		self._projectnameLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self._projectnameLabel.setObjectName(_fromUtf8("_projectnameLabel"))
		self.formLayout.setWidget(2, QtGui.QFormLayout.LabelRole, self._projectnameLabel)

		self.w__nfi_number = QtGui.QLineEdit(Form)
		self.w__nfi_number.setReadOnly(True)
		self.w__nfi_number.setObjectName(_fromUtf8("w__nfi_number"))
		self.formLayout.setWidget(2, QtGui.QFormLayout.FieldRole, self.w__nfi_number)

		self._departmentnameLabel = QtGui.QLabel(Form)
		self._departmentnameLabel.setMinimumSize(QtCore.QSize(100, 0))
		self._departmentnameLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self._departmentnameLabel.setObjectName(_fromUtf8("_departmentnameLabel"))
		self.formLayout.setWidget(3, QtGui.QFormLayout.LabelRole, self._departmentnameLabel)

		self.w_qshot_type = QtGui.QLineEdit(Form)
		self.w_qshot_type.setObjectName(_fromUtf8("w_qshot_type"))
		self.formLayout.setWidget(3, QtGui.QFormLayout.FieldRole, self.w_qshot_type)

		self._usernameLabel = QtGui.QLabel(Form)
		self._usernameLabel.setMinimumSize(QtCore.QSize(100, 0))
		self._usernameLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self._usernameLabel.setObjectName(_fromUtf8("_usernameLabel"))
		self.formLayout.setWidget(4, QtGui.QFormLayout.LabelRole, self._usernameLabel)

		self.w_asset_type = QtGui.QLineEdit(Form)
		self.w_asset_type.setObjectName(_fromUtf8("w_asset_type"))
		self.formLayout.setWidget(4, QtGui.QFormLayout.FieldRole, self.w_asset_type)

		self.taskStepLabel = QtGui.QLabel(Form)
		self.taskStepLabel.setMinimumSize(QtCore.QSize(105, 0))
		self.taskStepLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.taskStepLabel.setObjectName(_fromUtf8("taskStepLabel"))
		self.formLayout.setWidget(5, QtGui.QFormLayout.LabelRole, self.taskStepLabel)

		self.w_step = QtGui.QLineEdit(Form)
		self.w_step.setObjectName(_fromUtf8("w_step"))
		self.formLayout.setWidget(5, QtGui.QFormLayout.FieldRole, self.w_step)
		self.verticalLayout.addLayout(self.formLayout)

		self.formLayout_2 = QtGui.QFormLayout()
		self.formLayout_2.setObjectName(_fromUtf8("formLayout_2"))

		self.start_dateLabel = QtGui.QLabel(Form)
		self.start_dateLabel.setMinimumSize(QtCore.QSize(100, 0))
		self.start_dateLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.start_dateLabel.setObjectName(_fromUtf8("start_dateLabel"))
		self.formLayout_2.setWidget(0, QtGui.QFormLayout.LabelRole, self.start_dateLabel)

		self.end_dateLabel = QtGui.QLabel(Form)
		self.end_dateLabel.setMinimumSize(QtCore.QSize(100, 0))
		self.end_dateLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.end_dateLabel.setObjectName(_fromUtf8("end_dateLabel"))
		self.formLayout_2.setWidget(1, QtGui.QFormLayout.LabelRole, self.end_dateLabel)

		self.w_end_date = QtGui.QDateEdit(Form)
		self.w_end_date.setObjectName(_fromUtf8("w_end_date"))
		self.formLayout_2.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_end_date)

		self.w_start_date = QtGui.QDateEdit(Form)
		self.w_start_date.setObjectName(_fromUtf8("w_start_date"))
		self.formLayout_2.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_start_date)
		self.verticalLayout.addLayout(self.formLayout_2)

		self.formLayout_3 = QtGui.QFormLayout()
		self.formLayout_3.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_3.setObjectName(_fromUtf8("formLayout_3"))

		self.billableLabel = QtGui.QLabel(Form)
		self.billableLabel.setMinimumSize(QtCore.QSize(105, 0))
		self.billableLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.billableLabel.setObjectName(_fromUtf8("billableLabel"))
		self.formLayout_3.setWidget(0, QtGui.QFormLayout.LabelRole, self.billableLabel)

		self.w_billable = QtGui.QCheckBox(Form)
		self.w_billable.setObjectName(_fromUtf8("w_billable"))
		self.formLayout_3.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_billable)

		self.tidsbankenIdLabel = QtGui.QLabel(Form)
		self.tidsbankenIdLabel.setMinimumSize(QtCore.QSize(105, 0))
		self.tidsbankenIdLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.tidsbankenIdLabel.setObjectName(_fromUtf8("tidsbankenIdLabel"))
		self.formLayout_3.setWidget(1, QtGui.QFormLayout.LabelRole, self.tidsbankenIdLabel)

		self.w_tb = QtGui.QLineEdit(Form)
		self.w_tb.setObjectName(_fromUtf8("w_tb"))
		self.formLayout_3.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_tb)

		self.databaseIdLabel = QtGui.QLabel(Form)
		self.databaseIdLabel.setMinimumSize(QtCore.QSize(105, 0))
		self.databaseIdLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.databaseIdLabel.setObjectName(_fromUtf8("databaseIdLabel"))
		self.formLayout_3.setWidget(2, QtGui.QFormLayout.LabelRole, self.databaseIdLabel)

		self.w_id = QtGui.QLineEdit(Form)
		self.w_id.setObjectName(_fromUtf8("w_id"))
		self.formLayout_3.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_id)
		self.verticalLayout.addLayout(self.formLayout_3)

		self.formLayout_4 = QtGui.QFormLayout()
		self.formLayout_4.setObjectName(_fromUtf8("formLayout_4"))

		self.createdOnLabel = QtGui.QLabel(Form)
		self.createdOnLabel.setMinimumSize(QtCore.QSize(105, 0))
		self.createdOnLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.createdOnLabel.setObjectName(_fromUtf8("createdOnLabel"))
		self.formLayout_4.setWidget(0, QtGui.QFormLayout.LabelRole, self.createdOnLabel)

		self.w_created_at = QtGui.QDateTimeEdit(Form)
		self.w_created_at.setObjectName(_fromUtf8("w_created_at"))
		self.formLayout_4.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_created_at)

		self.createdByLabel = QtGui.QLabel(Form)
		self.createdByLabel.setMinimumSize(QtCore.QSize(105, 0))
		self.createdByLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.createdByLabel.setObjectName(_fromUtf8("createdByLabel"))
		self.formLayout_4.setWidget(1, QtGui.QFormLayout.LabelRole, self.createdByLabel)

		self.w_created_by_str = QtGui.QLineEdit(Form)
		self.w_created_by_str.setObjectName(_fromUtf8("w_created_by_str"))
		self.formLayout_4.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_created_by_str)

		self.updatedOnLabel = QtGui.QLabel(Form)
		self.updatedOnLabel.setMinimumSize(QtCore.QSize(105, 0))
		self.updatedOnLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.updatedOnLabel.setObjectName(_fromUtf8("updatedOnLabel"))
		self.formLayout_4.setWidget(2, QtGui.QFormLayout.LabelRole, self.updatedOnLabel)

		self.w_updated_at = QtGui.QDateTimeEdit(Form)
		self.w_updated_at.setObjectName(_fromUtf8("w_updated_at"))
		self.formLayout_4.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_updated_at)

		self.updatedByLabel = QtGui.QLabel(Form)
		self.updatedByLabel.setMinimumSize(QtCore.QSize(105, 0))
		self.updatedByLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.updatedByLabel.setObjectName(_fromUtf8("updatedByLabel"))
		self.formLayout_4.setWidget(3, QtGui.QFormLayout.LabelRole, self.updatedByLabel)

		self.w_updated_by_str = QtGui.QLineEdit(Form)
		self.w_updated_by_str.setObjectName(_fromUtf8("w_updated_by_str"))
		self.formLayout_4.setWidget(3, QtGui.QFormLayout.FieldRole, self.w_updated_by_str)
		self.verticalLayout.addLayout(self.formLayout_4)

		spacerItem = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.titleLabel.setText(_translate("Form", "TaskGroup", None))
		self.codeLabel.setText(_translate("Form", "Category", None))
		self._nfi_name.setText(_translate("Form", "Name", None))
		self._projectnameLabel.setText(_translate("Form", "NFI number", None))
		self._departmentnameLabel.setText(_translate("Form", "Qshot Type", None))
		self._usernameLabel.setText(_translate("Form", "Asset Type", None))
		self.taskStepLabel.setText(_translate("Form", "Task Step", None))
		self.start_dateLabel.setText(_translate("Form", "Start Date", None))
		self.end_dateLabel.setText(_translate("Form", "End Date", None))
		self.billableLabel.setText(_translate("Form", "Billable", None))
		self.tidsbankenIdLabel.setText(_translate("Form", "Tidsbanken id", None))
		self.databaseIdLabel.setText(_translate("Form", "Database id", None))
		self.createdOnLabel.setText(_translate("Form", "Created on", None))
		self.createdByLabel.setText(_translate("Form", "Created By", None))
		self.updatedOnLabel.setText(_translate("Form", "Updated on", None))
		self.updatedByLabel.setText(_translate("Form", "Updated By", None))


if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

