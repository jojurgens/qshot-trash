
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
		self.formLayout.setObjectName(_fromUtf8("formLayout"))

		self.codeLabel = QtGui.QLabel(Form)
		self.codeLabel.setMinimumSize(QtCore.QSize(100, 0))
		self.codeLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.codeLabel.setObjectName(_fromUtf8("codeLabel"))
		self.formLayout.setWidget(0, QtGui.QFormLayout.LabelRole, self.codeLabel)

		self.w_code = QtGui.QLineEdit(Form)
		self.w_code.setObjectName(_fromUtf8("w_code"))
		self.formLayout.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_code)

		self._rolename = QtGui.QLabel(Form)
		self._rolename.setMinimumSize(QtCore.QSize(100, 0))
		self._rolename.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self._rolename.setObjectName(_fromUtf8("_rolename"))
		self.formLayout.setWidget(1, QtGui.QFormLayout.LabelRole, self._rolename)

		self.w_rolename = QtGui.QLineEdit(Form)
		self.w_rolename.setObjectName(_fromUtf8("w_rolename"))
		self.formLayout.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_rolename)

		self._projectnameLabel = QtGui.QLabel(Form)
		self._projectnameLabel.setMinimumSize(QtCore.QSize(100, 0))
		self._projectnameLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self._projectnameLabel.setObjectName(_fromUtf8("_projectnameLabel"))
		self.formLayout.setWidget(2, QtGui.QFormLayout.LabelRole, self._projectnameLabel)

		self.w_projectname = QtGui.QLineEdit(Form)
		self.w_projectname.setObjectName(_fromUtf8("w_projectname"))
		self.formLayout.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_projectname)

		self._departmentnameLabel = QtGui.QLabel(Form)
		self._departmentnameLabel.setMinimumSize(QtCore.QSize(100, 0))
		self._departmentnameLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self._departmentnameLabel.setObjectName(_fromUtf8("_departmentnameLabel"))
		self.formLayout.setWidget(3, QtGui.QFormLayout.LabelRole, self._departmentnameLabel)

		self.w_departmentname = QtGui.QLineEdit(Form)
		self.w_departmentname.setObjectName(_fromUtf8("w_departmentname"))
		self.formLayout.setWidget(3, QtGui.QFormLayout.FieldRole, self.w_departmentname)

		self._usernameLabel = QtGui.QLabel(Form)
		self._usernameLabel.setMinimumSize(QtCore.QSize(100, 0))
		self._usernameLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self._usernameLabel.setObjectName(_fromUtf8("_usernameLabel"))
		self.formLayout.setWidget(4, QtGui.QFormLayout.LabelRole, self._usernameLabel)

		self.w_username = QtGui.QLineEdit(Form)
		self.w_username.setObjectName(_fromUtf8("w_username"))
		self.formLayout.setWidget(4, QtGui.QFormLayout.FieldRole, self.w_username)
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
		self.formLayout_3.setObjectName(_fromUtf8("formLayout_3"))

		self.statusLabel = QtGui.QLabel(Form)
		self.statusLabel.setMinimumSize(QtCore.QSize(100, 0))
		self.statusLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.statusLabel.setObjectName(_fromUtf8("statusLabel"))
		self.formLayout_3.setWidget(0, QtGui.QFormLayout.LabelRole, self.statusLabel)

		self.w_status = QtGui.QComboBox(Form)
		self.w_status.setObjectName(_fromUtf8("w_status"))
		self.formLayout_3.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_status)

		self.locationLabel = QtGui.QLabel(Form)
		self.locationLabel.setMinimumSize(QtCore.QSize(100, 0))
		self.locationLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.locationLabel.setObjectName(_fromUtf8("locationLabel"))
		self.formLayout_3.setWidget(1, QtGui.QFormLayout.LabelRole, self.locationLabel)

		self.w_location_override = QtGui.QComboBox(Form)
		self.w_location_override.setObjectName(_fromUtf8("w_location_override"))
		self.formLayout_3.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_location_override)

		self.workloadLabel = QtGui.QLabel(Form)
		self.workloadLabel.setMinimumSize(QtCore.QSize(100, 0))
		self.workloadLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.workloadLabel.setObjectName(_fromUtf8("workloadLabel"))
		self.formLayout_3.setWidget(2, QtGui.QFormLayout.LabelRole, self.workloadLabel)

		self.w_workload = QtGui.QSpinBox(Form)
		self.w_workload.setObjectName(_fromUtf8("w_workload"))
		self.formLayout_3.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_workload)
		self.verticalLayout.addLayout(self.formLayout_3)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.l_primary_position = QtGui.QLabel(Form)
		self.l_primary_position.setMinimumSize(QtCore.QSize(100, 0))
		self.l_primary_position.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_primary_position.setObjectName(_fromUtf8("l_primary_position"))
		self.horizontalLayout.addWidget(self.l_primary_position)

		self.w_primary_position = QtGui.QCheckBox(Form)
		self.w_primary_position.setObjectName(_fromUtf8("w_primary_position"))
		self.horizontalLayout.addWidget(self.w_primary_position)

		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)
		self.verticalLayout.addLayout(self.horizontalLayout)

		self.formLayout_4 = QtGui.QFormLayout()
		self.formLayout_4.setObjectName(_fromUtf8("formLayout_4"))

		self.sync_statusLabel = QtGui.QLabel(Form)
		self.sync_statusLabel.setMinimumSize(QtCore.QSize(100, 0))
		self.sync_statusLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.sync_statusLabel.setObjectName(_fromUtf8("sync_statusLabel"))
		self.formLayout_4.setWidget(0, QtGui.QFormLayout.LabelRole, self.sync_statusLabel)

		self.w_sync_status = QtGui.QLineEdit(Form)
		self.w_sync_status.setObjectName(_fromUtf8("w_sync_status"))
		self.formLayout_4.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_sync_status)

		self.sync_dateLabel = QtGui.QLabel(Form)
		self.sync_dateLabel.setMinimumSize(QtCore.QSize(100, 0))
		self.sync_dateLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.sync_dateLabel.setObjectName(_fromUtf8("sync_dateLabel"))
		self.formLayout_4.setWidget(1, QtGui.QFormLayout.LabelRole, self.sync_dateLabel)

		self.w_sync_date = QtGui.QDateEdit(Form)
		self.w_sync_date.setObjectName(_fromUtf8("w_sync_date"))
		self.formLayout_4.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_sync_date)
		self.verticalLayout.addLayout(self.formLayout_4)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.label_2 = QtGui.QLabel(Form)
		self.label_2.setMinimumSize(QtCore.QSize(100, 0))
		self.label_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_2.setObjectName(_fromUtf8("label_2"))
		self.verticalLayout_2.addWidget(self.label_2)

		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem1)
		self.horizontalLayout_3.addLayout(self.verticalLayout_2)

		self.w_responsibility_override = FormCompletionTextEdit(Form)
		self.w_responsibility_override.setObjectName(_fromUtf8("w_responsibility_override"))
		self.horizontalLayout_3.addWidget(self.w_responsibility_override)
		self.verticalLayout.addLayout(self.horizontalLayout_3)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.titleLabel.setText(_translate("Form", "Larry the Animator", None))
		self.codeLabel.setText(_translate("Form", "Code", None))
		self._rolename.setText(_translate("Form", "Role", None))
		self._projectnameLabel.setText(_translate("Form", "Project", None))
		self._departmentnameLabel.setText(_translate("Form", "Department", None))
		self._usernameLabel.setText(_translate("Form", "_username", None))
		self.start_dateLabel.setText(_translate("Form", "Start Date", None))
		self.end_dateLabel.setText(_translate("Form", "End Date", None))
		self.statusLabel.setText(_translate("Form", "Status", None))
		self.locationLabel.setText(_translate("Form", "Location", None))
		self.workloadLabel.setText(_translate("Form", "Workload", None))
		self.l_primary_position.setText(_translate("Form", "Primary\n"
"Position", None))
		self.sync_statusLabel.setText(_translate("Form", "Stnc Status", None))
		self.sync_dateLabel.setText(_translate("Form", "Sync Date", None))
		self.label_2.setText(_translate("Form", "Responsibility", None))

from qshot.gui.form.form_widgets import FormCompletionTextEdit

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

