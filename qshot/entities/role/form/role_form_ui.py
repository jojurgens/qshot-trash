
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
		Form.resize(791, 713)

		font = QtGui.QFont()
		font.setPointSize(9)
		Form.setFont(font)

		self.verticalLayout = QtGui.QVBoxLayout(Form)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.titleLabel = QtGui.QLabel(Form)
		self.titleLabel.setMaximumSize(QtCore.QSize(16777215, 19))

		font = QtGui.QFont()
		font.setPointSize(12)
		font.setBold(True)
		font.setWeight(75)
		self.titleLabel.setFont(font)
		self.titleLabel.setObjectName(_fromUtf8("titleLabel"))
		self.verticalLayout.addWidget(self.titleLabel)

		self.formLayout = QtGui.QFormLayout()
		self.formLayout.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout.setObjectName(_fromUtf8("formLayout"))

		self.l_code = QtGui.QLabel(Form)
		self.l_code.setMinimumSize(QtCore.QSize(79, 0))
		self.l_code.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_code.setObjectName(_fromUtf8("l_code"))
		self.formLayout.setWidget(0, QtGui.QFormLayout.LabelRole, self.l_code)

		self.w_code = FormLineEdit(Form)
		self.w_code.setObjectName(_fromUtf8("w_code"))
		self.formLayout.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_code)

		self.l_name = QtGui.QLabel(Form)
		self.l_name.setMinimumSize(QtCore.QSize(79, 0))
		self.l_name.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_name.setObjectName(_fromUtf8("l_name"))
		self.formLayout.setWidget(1, QtGui.QFormLayout.LabelRole, self.l_name)

		self.w_name = FormLineEdit(Form)
		self.w_name.setObjectName(_fromUtf8("w_name"))
		self.formLayout.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_name)

		self.l_depament = QtGui.QLabel(Form)
		self.l_depament.setMinimumSize(QtCore.QSize(79, 0))
		self.l_depament.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_depament.setObjectName(_fromUtf8("l_depament"))
		self.formLayout.setWidget(2, QtGui.QFormLayout.LabelRole, self.l_depament)

		self.w_department = FormLineEdit(Form)
		self.w_department.setObjectName(_fromUtf8("w_department"))
		self.formLayout.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_department)

		self.l_username = QtGui.QLabel(Form)
		self.l_username.setMinimumSize(QtCore.QSize(79, 0))
		self.l_username.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_username.setObjectName(_fromUtf8("l_username"))
		self.formLayout.setWidget(3, QtGui.QFormLayout.LabelRole, self.l_username)

		self.w_username = FormComboBox(Form)
		self.w_username.setObjectName(_fromUtf8("w_username"))
		self.w_username.addItem(_fromUtf8(""))
		self.w_username.setItemText(0, _fromUtf8(""))
		self.w_username.addItem(_fromUtf8(""))
		self.w_username.addItem(_fromUtf8(""))
		self.w_username.addItem(_fromUtf8(""))
		self.w_username.addItem(_fromUtf8(""))
		self.w_username.addItem(_fromUtf8(""))
		self.formLayout.setWidget(3, QtGui.QFormLayout.FieldRole, self.w_username)

		self.l_start_date = QtGui.QLabel(Form)
		self.l_start_date.setMinimumSize(QtCore.QSize(79, 0))
		self.l_start_date.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_start_date.setObjectName(_fromUtf8("l_start_date"))
		self.formLayout.setWidget(4, QtGui.QFormLayout.LabelRole, self.l_start_date)

		self.w_start_date = QtGui.QDateEdit(Form)
		self.w_start_date.setObjectName(_fromUtf8("w_start_date"))
		self.formLayout.setWidget(4, QtGui.QFormLayout.FieldRole, self.w_start_date)

		self.l_end_date = QtGui.QLabel(Form)
		self.l_end_date.setMinimumSize(QtCore.QSize(79, 0))
		self.l_end_date.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_end_date.setObjectName(_fromUtf8("l_end_date"))
		self.formLayout.setWidget(5, QtGui.QFormLayout.LabelRole, self.l_end_date)

		self.w_end_date = QtGui.QDateEdit(Form)
		self.w_end_date.setObjectName(_fromUtf8("w_end_date"))
		self.formLayout.setWidget(5, QtGui.QFormLayout.FieldRole, self.w_end_date)

		self.l_status = QtGui.QLabel(Form)
		self.l_status.setMinimumSize(QtCore.QSize(79, 0))
		self.l_status.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_status.setObjectName(_fromUtf8("l_status"))
		self.formLayout.setWidget(6, QtGui.QFormLayout.LabelRole, self.l_status)

		self.w_status = FormComboBox(Form)
		self.w_status.setObjectName(_fromUtf8("w_status"))
		self.formLayout.setWidget(6, QtGui.QFormLayout.FieldRole, self.w_status)

		self.l_location = QtGui.QLabel(Form)
		self.l_location.setMinimumSize(QtCore.QSize(79, 0))
		self.l_location.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_location.setObjectName(_fromUtf8("l_location"))
		self.formLayout.setWidget(7, QtGui.QFormLayout.LabelRole, self.l_location)

		self.w_location = FormComboBox(Form)
		self.w_location.setObjectName(_fromUtf8("w_location"))
		self.formLayout.setWidget(7, QtGui.QFormLayout.FieldRole, self.w_location)

		self.l_workload = QtGui.QLabel(Form)
		self.l_workload.setMinimumSize(QtCore.QSize(79, 0))
		self.l_workload.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_workload.setObjectName(_fromUtf8("l_workload"))
		self.formLayout.setWidget(8, QtGui.QFormLayout.LabelRole, self.l_workload)

		self.w_workload = QtGui.QSpinBox(Form)
		self.w_workload.setObjectName(_fromUtf8("w_workload"))
		self.formLayout.setWidget(8, QtGui.QFormLayout.FieldRole, self.w_workload)

		self.l_employment_type = QtGui.QLabel(Form)
		self.l_employment_type.setMinimumSize(QtCore.QSize(79, 0))
		self.l_employment_type.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_employment_type.setObjectName(_fromUtf8("l_employment_type"))
		self.formLayout.setWidget(10, QtGui.QFormLayout.LabelRole, self.l_employment_type)

		self.w_employment_type = FormComboBox(Form)
		self.w_employment_type.setObjectName(_fromUtf8("w_employment_type"))
		self.formLayout.setWidget(10, QtGui.QFormLayout.FieldRole, self.w_employment_type)
		self.verticalLayout.addLayout(self.formLayout)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.l_primary_position = QtGui.QLabel(Form)
		self.l_primary_position.setMinimumSize(QtCore.QSize(79, 0))
		self.l_primary_position.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_primary_position.setObjectName(_fromUtf8("l_primary_position"))
		self.horizontalLayout.addWidget(self.l_primary_position)

		self.w_primary_position = QtGui.QCheckBox(Form)
		self.w_primary_position.setObjectName(_fromUtf8("w_primary_position"))
		self.horizontalLayout.addWidget(self.w_primary_position)

		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)
		self.verticalLayout.addLayout(self.horizontalLayout)

		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem1)

		spacerItem2 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem2)

		spacerItem3 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem3)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.titleLabel.setText(_translate("Form", "Larry the Animator", None))
		self.l_code.setText(_translate("Form", "Code", None))
		self.l_name.setText(_translate("Form", "Name", None))
		self.l_depament.setText(_translate("Form", "Department", None))
		self.l_username.setText(_translate("Form", "User", None))
		self.w_username.setItemText(1, _translate("Form", "Billy", None))
		self.w_username.setItemText(2, _translate("Form", "Bobby", None))
		self.w_username.setItemText(3, _translate("Form", "Benny", None))
		self.w_username.setItemText(4, _translate("Form", "BooBoo", None))
		self.w_username.setItemText(5, _translate("Form", "Larry", None))
		self.l_start_date.setText(_translate("Form", "Start Date", None))
		self.l_end_date.setText(_translate("Form", "End Date", None))
		self.l_status.setText(_translate("Form", "Status", None))
		self.l_location.setText(_translate("Form", "Location", None))
		self.l_workload.setText(_translate("Form", "WorkLoad", None))
		self.l_employment_type.setText(_translate("Form", "Empl Type", None))
		self.l_primary_position.setText(_translate("Form", "Primary\n"
"Position", None))

from qshot.gui.form.form_widgets import FormComboBox, FormLineEdit

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

