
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
		Form.resize(919, 1000)

		font = QtGui.QFont()
		font.setPointSize(9)
		Form.setFont(font)

		self.verticalLayout_2 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.titleLabel = EllideLabel(Form)
		self.titleLabel.setMaximumSize(QtCore.QSize(16777215, 19))

		font = QtGui.QFont()
		font.setPointSize(11)
		font.setBold(True)
		font.setWeight(75)
		self.titleLabel.setFont(font)
		self.titleLabel.setObjectName(_fromUtf8("titleLabel"))
		self.verticalLayout_2.addWidget(self.titleLabel)

		self.scrollArea = QtGui.QScrollArea(Form)
		self.scrollArea.setWidgetResizable(True)
		self.scrollArea.setObjectName(_fromUtf8("scrollArea"))

		self.scrollAreaWidgetContents = QtGui.QWidget()
		self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 899, 956))
		self.scrollAreaWidgetContents.setObjectName(_fromUtf8("scrollAreaWidgetContents"))

		self.verticalLayout_4 = QtGui.QVBoxLayout(self.scrollAreaWidgetContents)
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.groupBox_4 = QtGui.QGroupBox(self.scrollAreaWidgetContents)
		self.groupBox_4.setObjectName(_fromUtf8("groupBox_4"))

		self.verticalLayout_3 = QtGui.QVBoxLayout(self.groupBox_4)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.formLayout = QtGui.QFormLayout()
		self.formLayout.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout.setObjectName(_fromUtf8("formLayout"))

		self.codeLabel = QtGui.QLabel(self.groupBox_4)
		self.codeLabel.setMinimumSize(QtCore.QSize(100, 0))
		self.codeLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.codeLabel.setObjectName(_fromUtf8("codeLabel"))
		self.formLayout.setWidget(0, QtGui.QFormLayout.LabelRole, self.codeLabel)

		self.w_category = QtGui.QLineEdit(self.groupBox_4)
		self.w_category.setObjectName(_fromUtf8("w_category"))
		self.formLayout.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_category)

		self._nfi_name = QtGui.QLabel(self.groupBox_4)
		self._nfi_name.setMinimumSize(QtCore.QSize(100, 0))
		self._nfi_name.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self._nfi_name.setObjectName(_fromUtf8("_nfi_name"))
		self.formLayout.setWidget(1, QtGui.QFormLayout.LabelRole, self._nfi_name)

		self.w_label = QtGui.QLineEdit(self.groupBox_4)
		self.w_label.setObjectName(_fromUtf8("w_label"))
		self.formLayout.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_label)

		self._departmentnameLabel = QtGui.QLabel(self.groupBox_4)
		self._departmentnameLabel.setMinimumSize(QtCore.QSize(100, 0))
		self._departmentnameLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self._departmentnameLabel.setObjectName(_fromUtf8("_departmentnameLabel"))
		self.formLayout.setWidget(2, QtGui.QFormLayout.LabelRole, self._departmentnameLabel)

		self.w_qshot_type = QtGui.QLineEdit(self.groupBox_4)
		self.w_qshot_type.setObjectName(_fromUtf8("w_qshot_type"))
		self.formLayout.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_qshot_type)

		self._usernameLabel = QtGui.QLabel(self.groupBox_4)
		self._usernameLabel.setMinimumSize(QtCore.QSize(100, 0))
		self._usernameLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self._usernameLabel.setObjectName(_fromUtf8("_usernameLabel"))
		self.formLayout.setWidget(3, QtGui.QFormLayout.LabelRole, self._usernameLabel)

		self.w_asset_type = QtGui.QLineEdit(self.groupBox_4)
		self.w_asset_type.setObjectName(_fromUtf8("w_asset_type"))
		self.formLayout.setWidget(3, QtGui.QFormLayout.FieldRole, self.w_asset_type)

		self.taskStepLabel = QtGui.QLabel(self.groupBox_4)
		self.taskStepLabel.setMinimumSize(QtCore.QSize(105, 0))
		self.taskStepLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.taskStepLabel.setObjectName(_fromUtf8("taskStepLabel"))
		self.formLayout.setWidget(4, QtGui.QFormLayout.LabelRole, self.taskStepLabel)

		self.w_step = QtGui.QLineEdit(self.groupBox_4)
		self.w_step.setObjectName(_fromUtf8("w_step"))
		self.formLayout.setWidget(4, QtGui.QFormLayout.FieldRole, self.w_step)

		self.verticalLayout_7 = QtGui.QVBoxLayout()
		self.verticalLayout_7.setSpacing(0)
		self.verticalLayout_7.setObjectName(_fromUtf8("verticalLayout_7"))

		self.codeLabel_3 = QtGui.QLabel(self.groupBox_4)
		self.codeLabel_3.setMinimumSize(QtCore.QSize(100, 0))
		self.codeLabel_3.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.codeLabel_3.setObjectName(_fromUtf8("codeLabel_3"))
		self.verticalLayout_7.addWidget(self.codeLabel_3)

		spacerItem = QtGui.QSpacerItem(20, 1, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Minimum)
		self.verticalLayout_7.addItem(spacerItem)
		self.formLayout.setLayout(5, QtGui.QFormLayout.LabelRole, self.verticalLayout_7)

		self.w_description = AutoResizingTextEdit(self.groupBox_4)
		self.w_description.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_description.setObjectName(_fromUtf8("w_description"))
		self.formLayout.setWidget(5, QtGui.QFormLayout.FieldRole, self.w_description)
		self.verticalLayout_3.addLayout(self.formLayout)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setSpacing(10)
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))
		self.verticalLayout_3.addLayout(self.horizontalLayout_3)
		self.verticalLayout_4.addWidget(self.groupBox_4)

		self.groupBox_3 = QtGui.QGroupBox(self.scrollAreaWidgetContents)
		self.groupBox_3.setObjectName(_fromUtf8("groupBox_3"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout(self.groupBox_3)
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.verticalLayout_5 = QtGui.QVBoxLayout()
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.start_dateLabel = QtGui.QLabel(self.groupBox_3)
		self.start_dateLabel.setMinimumSize(QtCore.QSize(100, 0))
		self.start_dateLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.start_dateLabel.setObjectName(_fromUtf8("start_dateLabel"))
		self.verticalLayout_5.addWidget(self.start_dateLabel)

		self.endedLabel = QtGui.QLabel(self.groupBox_3)
		self.endedLabel.setMinimumSize(QtCore.QSize(100, 0))
		self.endedLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.endedLabel.setObjectName(_fromUtf8("endedLabel"))
		self.verticalLayout_5.addWidget(self.endedLabel)
		self.horizontalLayout_2.addLayout(self.verticalLayout_5)

		self.verticalLayout_6 = QtGui.QVBoxLayout()
		self.verticalLayout_6.setObjectName(_fromUtf8("verticalLayout_6"))

		self.w_start_date = QtGui.QDateEdit(self.groupBox_3)
		self.w_start_date.setDateTime(QtCore.QDateTime(QtCore.QDate(1940, 4, 9), QtCore.QTime(8, 0, 0)))
		self.w_start_date.setDate(QtCore.QDate(1940, 4, 9))
		self.w_start_date.setMaximumDateTime(QtCore.QDateTime(QtCore.QDate(2025, 1, 1), QtCore.QTime(23, 59, 59)))
		self.w_start_date.setMinimumDateTime(QtCore.QDateTime(QtCore.QDate(1900, 1, 1), QtCore.QTime(0, 0, 0)))
		self.w_start_date.setCalendarPopup(True)
		self.w_start_date.setObjectName(_fromUtf8("w_start_date"))
		self.verticalLayout_6.addWidget(self.w_start_date)

		self.w_ended = QtGui.QCheckBox(self.groupBox_3)
		self.w_ended.setObjectName(_fromUtf8("w_ended"))
		self.verticalLayout_6.addWidget(self.w_ended)
		self.horizontalLayout_2.addLayout(self.verticalLayout_6)

		spacerItem1 = QtGui.QSpacerItem(5, 20, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem1)

		self.verticalLayout_8 = QtGui.QVBoxLayout()
		self.verticalLayout_8.setObjectName(_fromUtf8("verticalLayout_8"))

		self.end_dateLabel = QtGui.QLabel(self.groupBox_3)
		self.end_dateLabel.setMinimumSize(QtCore.QSize(0, 0))
		self.end_dateLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.end_dateLabel.setObjectName(_fromUtf8("end_dateLabel"))
		self.verticalLayout_8.addWidget(self.end_dateLabel)

		self.billableLabel = QtGui.QLabel(self.groupBox_3)
		self.billableLabel.setMinimumSize(QtCore.QSize(0, 0))

		font = QtGui.QFont()
		font.setPointSize(9)
		self.billableLabel.setFont(font)
		self.billableLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.billableLabel.setObjectName(_fromUtf8("billableLabel"))
		self.verticalLayout_8.addWidget(self.billableLabel)
		self.horizontalLayout_2.addLayout(self.verticalLayout_8)

		self.verticalLayout_9 = QtGui.QVBoxLayout()
		self.verticalLayout_9.setObjectName(_fromUtf8("verticalLayout_9"))

		self.w_end_date = QtGui.QDateEdit(self.groupBox_3)
		self.w_end_date.setDateTime(QtCore.QDateTime(QtCore.QDate(1945, 5, 10), QtCore.QTime(0, 0, 0)))
		self.w_end_date.setDate(QtCore.QDate(1945, 5, 10))
		self.w_end_date.setMaximumDateTime(QtCore.QDateTime(QtCore.QDate(2025, 1, 1), QtCore.QTime(0, 0, 0)))
		self.w_end_date.setMinimumDateTime(QtCore.QDateTime(QtCore.QDate(1900, 1, 1), QtCore.QTime(0, 0, 0)))
		self.w_end_date.setCalendarPopup(True)
		self.w_end_date.setObjectName(_fromUtf8("w_end_date"))
		self.verticalLayout_9.addWidget(self.w_end_date)

		self.w_billable = QtGui.QCheckBox(self.groupBox_3)
		self.w_billable.setObjectName(_fromUtf8("w_billable"))
		self.verticalLayout_9.addWidget(self.w_billable)
		self.horizontalLayout_2.addLayout(self.verticalLayout_9)

		spacerItem2 = QtGui.QSpacerItem(427, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem2)
		self.verticalLayout_4.addWidget(self.groupBox_3)

		self.groupBox = QtGui.QGroupBox(self.scrollAreaWidgetContents)
		self.groupBox.setStyleSheet(_fromUtf8("color: rgb(130,130,130)"))
		self.groupBox.setObjectName(_fromUtf8("groupBox"))

		self.verticalLayout = QtGui.QVBoxLayout(self.groupBox)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.label = EllideLabel(self.groupBox)
		self.label.setStyleSheet(_fromUtf8("color:grey"))
		self.label.setObjectName(_fromUtf8("label"))
		self.verticalLayout.addWidget(self.label)

		self.formLayout_5 = QtGui.QFormLayout()
		self.formLayout_5.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_5.setObjectName(_fromUtf8("formLayout_5"))

		self.numberLabel = QtGui.QLabel(self.groupBox)
		self.numberLabel.setMinimumSize(QtCore.QSize(100, 0))
		self.numberLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.numberLabel.setObjectName(_fromUtf8("numberLabel"))
		self.formLayout_5.setWidget(0, QtGui.QFormLayout.LabelRole, self.numberLabel)

		self.w_number = QtGui.QLineEdit(self.groupBox)
		self.w_number.setReadOnly(True)
		self.w_number.setObjectName(_fromUtf8("w_number"))
		self.formLayout_5.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_number)

		self.categoryLabel = QtGui.QLabel(self.groupBox)
		self.categoryLabel.setMinimumSize(QtCore.QSize(100, 0))
		self.categoryLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.categoryLabel.setObjectName(_fromUtf8("categoryLabel"))
		self.formLayout_5.setWidget(1, QtGui.QFormLayout.LabelRole, self.categoryLabel)

		self.w_tgdef__category = QtGui.QLineEdit(self.groupBox)
		self.w_tgdef__category.setReadOnly(True)
		self.w_tgdef__category.setObjectName(_fromUtf8("w_tgdef__category"))
		self.formLayout_5.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_tgdef__category)

		self.categoryLabelLabel = QtGui.QLabel(self.groupBox)
		self.categoryLabelLabel.setMinimumSize(QtCore.QSize(100, 0))
		self.categoryLabelLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.categoryLabelLabel.setObjectName(_fromUtf8("categoryLabelLabel"))
		self.formLayout_5.setWidget(2, QtGui.QFormLayout.LabelRole, self.categoryLabelLabel)

		self.w_tgdef__category_label = QtGui.QLineEdit(self.groupBox)
		self.w_tgdef__category_label.setReadOnly(True)
		self.w_tgdef__category_label.setObjectName(_fromUtf8("w_tgdef__category_label"))
		self.formLayout_5.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_tgdef__category_label)

		self.nameLabel = QtGui.QLabel(self.groupBox)
		self.nameLabel.setMinimumSize(QtCore.QSize(100, 0))
		self.nameLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.nameLabel.setObjectName(_fromUtf8("nameLabel"))
		self.formLayout_5.setWidget(3, QtGui.QFormLayout.LabelRole, self.nameLabel)

		self.w_tgdef__code = QtGui.QLineEdit(self.groupBox)
		self.w_tgdef__code.setReadOnly(True)
		self.w_tgdef__code.setObjectName(_fromUtf8("w_tgdef__code"))
		self.formLayout_5.setWidget(3, QtGui.QFormLayout.FieldRole, self.w_tgdef__code)

		self.labelLabel = QtGui.QLabel(self.groupBox)
		self.labelLabel.setMinimumSize(QtCore.QSize(100, 0))
		self.labelLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.labelLabel.setObjectName(_fromUtf8("labelLabel"))
		self.formLayout_5.setWidget(4, QtGui.QFormLayout.LabelRole, self.labelLabel)

		self.w_tgdef__label = QtGui.QLineEdit(self.groupBox)
		self.w_tgdef__label.setReadOnly(True)
		self.w_tgdef__label.setObjectName(_fromUtf8("w_tgdef__label"))
		self.formLayout_5.setWidget(4, QtGui.QFormLayout.FieldRole, self.w_tgdef__label)

		self.versionLabel = QtGui.QLabel(self.groupBox)
		self.versionLabel.setMinimumSize(QtCore.QSize(100, 0))
		self.versionLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.versionLabel.setObjectName(_fromUtf8("versionLabel"))
		self.formLayout_5.setWidget(5, QtGui.QFormLayout.LabelRole, self.versionLabel)

		self.w_tgdef__version = QtGui.QSpinBox(self.groupBox)
		self.w_tgdef__version.setObjectName(_fromUtf8("w_tgdef__version"))
		self.formLayout_5.setWidget(5, QtGui.QFormLayout.FieldRole, self.w_tgdef__version)

		self.qshotTypeLabel = QtGui.QLabel(self.groupBox)
		self.qshotTypeLabel.setMinimumSize(QtCore.QSize(100, 0))
		self.qshotTypeLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.qshotTypeLabel.setObjectName(_fromUtf8("qshotTypeLabel"))
		self.formLayout_5.setWidget(6, QtGui.QFormLayout.LabelRole, self.qshotTypeLabel)

		self.w_tgdef__qshot_type = QtGui.QLineEdit(self.groupBox)
		self.w_tgdef__qshot_type.setReadOnly(True)
		self.w_tgdef__qshot_type.setObjectName(_fromUtf8("w_tgdef__qshot_type"))
		self.formLayout_5.setWidget(6, QtGui.QFormLayout.FieldRole, self.w_tgdef__qshot_type)

		self.assetTypeLabel = QtGui.QLabel(self.groupBox)
		self.assetTypeLabel.setMinimumSize(QtCore.QSize(100, 0))
		self.assetTypeLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.assetTypeLabel.setObjectName(_fromUtf8("assetTypeLabel"))
		self.formLayout_5.setWidget(7, QtGui.QFormLayout.LabelRole, self.assetTypeLabel)

		self.w_tgdef__asset_type = QtGui.QLineEdit(self.groupBox)
		self.w_tgdef__asset_type.setReadOnly(True)
		self.w_tgdef__asset_type.setObjectName(_fromUtf8("w_tgdef__asset_type"))
		self.formLayout_5.setWidget(7, QtGui.QFormLayout.FieldRole, self.w_tgdef__asset_type)

		self.stepLabel = QtGui.QLabel(self.groupBox)
		self.stepLabel.setMinimumSize(QtCore.QSize(100, 0))
		self.stepLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.stepLabel.setObjectName(_fromUtf8("stepLabel"))
		self.formLayout_5.setWidget(8, QtGui.QFormLayout.LabelRole, self.stepLabel)

		self.w_tgdef__step = QtGui.QLineEdit(self.groupBox)
		self.w_tgdef__step.setReadOnly(True)
		self.w_tgdef__step.setObjectName(_fromUtf8("w_tgdef__step"))
		self.formLayout_5.setWidget(8, QtGui.QFormLayout.FieldRole, self.w_tgdef__step)

		self.idLabel = QtGui.QLabel(self.groupBox)
		self.idLabel.setMinimumSize(QtCore.QSize(105, 0))
		self.idLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.idLabel.setObjectName(_fromUtf8("idLabel"))
		self.formLayout_5.setWidget(9, QtGui.QFormLayout.LabelRole, self.idLabel)

		self.w_tgdef__id = QtGui.QLineEdit(self.groupBox)
		self.w_tgdef__id.setReadOnly(True)
		self.w_tgdef__id.setObjectName(_fromUtf8("w_tgdef__id"))
		self.formLayout_5.setWidget(9, QtGui.QFormLayout.FieldRole, self.w_tgdef__id)
		self.verticalLayout.addLayout(self.formLayout_5)
		self.verticalLayout_4.addWidget(self.groupBox)

		self.groupBox_2 = QtGui.QGroupBox(self.scrollAreaWidgetContents)
		self.groupBox_2.setStyleSheet(_fromUtf8("color: rgb(130,130,130)"))
		self.groupBox_2.setObjectName(_fromUtf8("groupBox_2"))

		self.horizontalLayout = QtGui.QHBoxLayout(self.groupBox_2)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.formLayout_4 = QtGui.QFormLayout()
		self.formLayout_4.setObjectName(_fromUtf8("formLayout_4"))

		self.createdOnLabel = QtGui.QLabel(self.groupBox_2)
		self.createdOnLabel.setMinimumSize(QtCore.QSize(105, 0))
		self.createdOnLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.createdOnLabel.setObjectName(_fromUtf8("createdOnLabel"))
		self.formLayout_4.setWidget(0, QtGui.QFormLayout.LabelRole, self.createdOnLabel)

		self.w_created_at = QtGui.QDateTimeEdit(self.groupBox_2)
		self.w_created_at.setObjectName(_fromUtf8("w_created_at"))
		self.formLayout_4.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_created_at)

		self.createdByLabel = QtGui.QLabel(self.groupBox_2)
		self.createdByLabel.setMinimumSize(QtCore.QSize(105, 0))
		self.createdByLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.createdByLabel.setObjectName(_fromUtf8("createdByLabel"))
		self.formLayout_4.setWidget(1, QtGui.QFormLayout.LabelRole, self.createdByLabel)

		self.w_created_by_str = QtGui.QLineEdit(self.groupBox_2)
		self.w_created_by_str.setReadOnly(True)
		self.w_created_by_str.setObjectName(_fromUtf8("w_created_by_str"))
		self.formLayout_4.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_created_by_str)

		self.updatedOnLabel = QtGui.QLabel(self.groupBox_2)
		self.updatedOnLabel.setMinimumSize(QtCore.QSize(105, 0))
		self.updatedOnLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.updatedOnLabel.setObjectName(_fromUtf8("updatedOnLabel"))
		self.formLayout_4.setWidget(2, QtGui.QFormLayout.LabelRole, self.updatedOnLabel)

		self.w_updated_at = QtGui.QDateTimeEdit(self.groupBox_2)
		self.w_updated_at.setObjectName(_fromUtf8("w_updated_at"))
		self.formLayout_4.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_updated_at)

		self.updatedByLabel = QtGui.QLabel(self.groupBox_2)
		self.updatedByLabel.setMinimumSize(QtCore.QSize(105, 0))
		self.updatedByLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.updatedByLabel.setObjectName(_fromUtf8("updatedByLabel"))
		self.formLayout_4.setWidget(3, QtGui.QFormLayout.LabelRole, self.updatedByLabel)

		self.w_updated_by_str = QtGui.QLineEdit(self.groupBox_2)
		self.w_updated_by_str.setReadOnly(True)
		self.w_updated_by_str.setObjectName(_fromUtf8("w_updated_by_str"))
		self.formLayout_4.setWidget(3, QtGui.QFormLayout.FieldRole, self.w_updated_by_str)

		self.idLabel_2 = QtGui.QLabel(self.groupBox_2)
		self.idLabel_2.setMinimumSize(QtCore.QSize(105, 0))
		self.idLabel_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.idLabel_2.setObjectName(_fromUtf8("idLabel_2"))
		self.formLayout_4.setWidget(5, QtGui.QFormLayout.LabelRole, self.idLabel_2)

		self.w_id = QtGui.QLineEdit(self.groupBox_2)
		self.w_id.setReadOnly(True)
		self.w_id.setObjectName(_fromUtf8("w_id"))
		self.formLayout_4.setWidget(5, QtGui.QFormLayout.FieldRole, self.w_id)

		self.codeLabel_2 = QtGui.QLabel(self.groupBox_2)
		self.codeLabel_2.setMinimumSize(QtCore.QSize(100, 0))
		self.codeLabel_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.codeLabel_2.setObjectName(_fromUtf8("codeLabel_2"))
		self.formLayout_4.setWidget(4, QtGui.QFormLayout.LabelRole, self.codeLabel_2)

		self.w_code = QtGui.QLineEdit(self.groupBox_2)
		self.w_code.setObjectName(_fromUtf8("w_code"))
		self.formLayout_4.setWidget(4, QtGui.QFormLayout.FieldRole, self.w_code)
		self.horizontalLayout.addLayout(self.formLayout_4)
		self.verticalLayout_4.addWidget(self.groupBox_2)

		spacerItem3 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Maximum)
		self.verticalLayout_4.addItem(spacerItem3)
		self.groupBox_4.raise_()
		self.groupBox_3.raise_()
		self.groupBox.raise_()
		self.groupBox_2.raise_()
		self.scrollArea.setWidget(self.scrollAreaWidgetContents)
		self.verticalLayout_2.addWidget(self.scrollArea)
		self.codeLabel.setBuddy(self.w_category)
		self._nfi_name.setBuddy(self.w_label)
		self._departmentnameLabel.setBuddy(self.w_qshot_type)
		self._usernameLabel.setBuddy(self.w_asset_type)
		self.taskStepLabel.setBuddy(self.w_step)
		self.codeLabel_3.setBuddy(self.w_category)
		self.start_dateLabel.setBuddy(self.w_start_date)
		self.endedLabel.setBuddy(self.w_ended)
		self.end_dateLabel.setBuddy(self.w_end_date)
		self.billableLabel.setBuddy(self.w_billable)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.titleLabel.setText(_translate("Form", "TaskGroup", None))
		self.groupBox_4.setTitle(_translate("Form", "Main", None))
		self.codeLabel.setText(_translate("Form", "&Category", None))
		self._nfi_name.setText(_translate("Form", "&Name", None))
		self._departmentnameLabel.setText(_translate("Form", "&Qshot Type", None))
		self._usernameLabel.setText(_translate("Form", "&Asset Type", None))
		self.taskStepLabel.setText(_translate("Form", "&Task Step", None))
		self.codeLabel_3.setText(_translate("Form", "Description", None))
		self.groupBox_3.setTitle(_translate("Form", "Status", None))
		self.start_dateLabel.setText(_translate("Form", "&Start Date", None))
		self.endedLabel.setText(_translate("Form", "En&ded", None))
		self.end_dateLabel.setText(_translate("Form", "&End Date", None))
		self.billableLabel.setText(_translate("Form", "&Billable", None))
		self.groupBox.setTitle(_translate("Form", "NFI", None))
		self.label.setText(_translate("Form", "Original values from the list of NFI Accounts", None))
		self.numberLabel.setText(_translate("Form", "Number", None))
		self.categoryLabel.setText(_translate("Form", "Category", None))
		self.categoryLabelLabel.setText(_translate("Form", "Category Label", None))
		self.nameLabel.setText(_translate("Form", "Name", None))
		self.labelLabel.setText(_translate("Form", "Label", None))
		self.versionLabel.setText(_translate("Form", "Version", None))
		self.qshotTypeLabel.setText(_translate("Form", "Qshot Type", None))
		self.assetTypeLabel.setText(_translate("Form", "Asset Type", None))
		self.stepLabel.setText(_translate("Form", "Step", None))
		self.idLabel.setText(_translate("Form", "Database id", None))
		self.groupBox_2.setTitle(_translate("Form", "Auditing", None))
		self.createdOnLabel.setText(_translate("Form", "Created on", None))
		self.createdByLabel.setText(_translate("Form", "Created By", None))
		self.updatedOnLabel.setText(_translate("Form", "Updated on", None))
		self.updatedByLabel.setText(_translate("Form", "Updated By", None))
		self.idLabel_2.setText(_translate("Form", "Database id", None))
		self.codeLabel_2.setText(_translate("Form", "Code", None))

from qshot.qt.qtwidgets import EllideLabel
from qshot.qt.widgets.auto_resizing_text_edit import AutoResizingTextEdit

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

