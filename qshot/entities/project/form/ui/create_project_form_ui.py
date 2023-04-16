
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
		Form.resize(628, 752)

		self.verticalLayout_3 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setSpacing(6)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.groupBox_2 = QtGui.QGroupBox(Form)
		self.groupBox_2.setMinimumSize(QtCore.QSize(0, 10))
		self.groupBox_2.setObjectName(_fromUtf8("groupBox_2"))

		self.verticalLayout_6 = QtGui.QVBoxLayout(self.groupBox_2)
		self.verticalLayout_6.setObjectName(_fromUtf8("verticalLayout_6"))

		self.formLayout_6 = QtGui.QFormLayout()
		self.formLayout_6.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_6.setObjectName(_fromUtf8("formLayout_6"))

		self.l_campaign_2 = QtGui.QLabel(self.groupBox_2)
		self.l_campaign_2.setMinimumSize(QtCore.QSize(75, 0))

		font = QtGui.QFont()
		font.setPointSize(10)
		self.l_campaign_2.setFont(font)
		self.l_campaign_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.l_campaign_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_campaign_2.setObjectName(_fromUtf8("l_campaign_2"))
		self.formLayout_6.setWidget(3, QtGui.QFormLayout.LabelRole, self.l_campaign_2)

		self.w_campaign = SmartLineEdit(self.groupBox_2)
		self.w_campaign.setMinimumSize(QtCore.QSize(0, 25))

		font = QtGui.QFont()
		font.setPointSize(10)
		self.w_campaign.setFont(font)
		self.w_campaign.setText(_fromUtf8(""))
		self.w_campaign.setProperty("entity_type", _fromUtf8("Project"))
		self.w_campaign.setProperty("column", _fromUtf8("campaign"))
		self.w_campaign.setProperty("populateDefaults", False)
		self.w_campaign.setProperty("populateCallable", _fromUtf8(""))
		self.w_campaign.setProperty("showCompleter", True)
		self.w_campaign.setProperty("displayKey", _fromUtf8(""))
		self.w_campaign.setProperty("valueKey", _fromUtf8(""))
		self.w_campaign.setObjectName(_fromUtf8("w_campaign"))
		self.formLayout_6.setWidget(3, QtGui.QFormLayout.FieldRole, self.w_campaign)

		self.l_year_2 = QtGui.QLabel(self.groupBox_2)
		self.l_year_2.setMinimumSize(QtCore.QSize(75, 0))

		font = QtGui.QFont()
		font.setPointSize(10)
		self.l_year_2.setFont(font)
		self.l_year_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.l_year_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_year_2.setObjectName(_fromUtf8("l_year_2"))
		self.formLayout_6.setWidget(6, QtGui.QFormLayout.LabelRole, self.l_year_2)

		self.w_year = FunkyComboBox(self.groupBox_2)
		self.w_year.setMinimumSize(QtCore.QSize(0, 25))

		font = QtGui.QFont()
		font.setPointSize(9)
		self.w_year.setFont(font)
		self.w_year.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.w_year.setEditable(False)
		self.w_year.setMaxVisibleItems(30)
		self.w_year.setProperty("entity_type", _fromUtf8("Project"))
		self.w_year.setProperty("column", _fromUtf8("year"))
		self.w_year.setProperty("populateDefaults", False)
		self.w_year.setProperty("displayKey", _fromUtf8(""))
		self.w_year.setProperty("valueKey", _fromUtf8(""))
		self.w_year.setObjectName(_fromUtf8("w_year"))
		self.formLayout_6.setWidget(6, QtGui.QFormLayout.FieldRole, self.w_year)

		self.l_brand_2 = QtGui.QLabel(self.groupBox_2)
		self.l_brand_2.setMinimumSize(QtCore.QSize(75, 0))

		font = QtGui.QFont()
		font.setPointSize(10)
		self.l_brand_2.setFont(font)
		self.l_brand_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.l_brand_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_brand_2.setObjectName(_fromUtf8("l_brand_2"))
		self.formLayout_6.setWidget(2, QtGui.QFormLayout.LabelRole, self.l_brand_2)

		self.w_brand = SmartLineEdit(self.groupBox_2)
		self.w_brand.setMinimumSize(QtCore.QSize(0, 25))

		font = QtGui.QFont()
		font.setPointSize(10)
		self.w_brand.setFont(font)
		self.w_brand.setProperty("entity_type", _fromUtf8("Project"))
		self.w_brand.setProperty("column", _fromUtf8("brand"))
		self.w_brand.setProperty("populateDefaults", False)
		self.w_brand.setProperty("populateCallable", _fromUtf8(""))
		self.w_brand.setProperty("showCompleter", True)
		self.w_brand.setProperty("displayKey", _fromUtf8(""))
		self.w_brand.setProperty("valueKey", _fromUtf8(""))
		self.w_brand.setObjectName(_fromUtf8("w_brand"))
		self.formLayout_6.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_brand)

		self.l_name_2 = QtGui.QLabel(self.groupBox_2)
		self.l_name_2.setMinimumSize(QtCore.QSize(75, 0))

		font = QtGui.QFont()
		font.setPointSize(10)
		self.l_name_2.setFont(font)
		self.l_name_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.l_name_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_name_2.setObjectName(_fromUtf8("l_name_2"))
		self.formLayout_6.setWidget(0, QtGui.QFormLayout.LabelRole, self.l_name_2)

		self.w_name = SmartLineEdit(self.groupBox_2)
		self.w_name.setMinimumSize(QtCore.QSize(0, 25))

		font = QtGui.QFont()
		font.setPointSize(10)
		self.w_name.setFont(font)
		self.w_name.setProperty("entity_type", _fromUtf8("Project"))
		self.w_name.setProperty("column", _fromUtf8("name"))
		self.w_name.setProperty("populateDefaults", False)
		self.w_name.setProperty("populateCallable", _fromUtf8(""))
		self.w_name.setProperty("showCompleter", False)
		self.w_name.setProperty("displayKey", _fromUtf8(""))
		self.w_name.setProperty("valueKey", _fromUtf8(""))
		self.w_name.setObjectName(_fromUtf8("w_name"))
		self.formLayout_6.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_name)

		self.l_code_2 = QtGui.QLabel(self.groupBox_2)
		self.l_code_2.setMinimumSize(QtCore.QSize(75, 0))

		font = QtGui.QFont()
		font.setPointSize(10)
		self.l_code_2.setFont(font)
		self.l_code_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.l_code_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_code_2.setObjectName(_fromUtf8("l_code_2"))
		self.formLayout_6.setWidget(1, QtGui.QFormLayout.LabelRole, self.l_code_2)

		self.w_code2 = SmartLineEdit(self.groupBox_2)
		self.w_code2.setMinimumSize(QtCore.QSize(0, 25))

		font = QtGui.QFont()
		font.setPointSize(10)
		self.w_code2.setFont(font)
		self.w_code2.setProperty("entity_type", _fromUtf8("Project"))
		self.w_code2.setProperty("column", _fromUtf8("code"))
		self.w_code2.setProperty("populateDefaults", False)
		self.w_code2.setProperty("populateCallable", _fromUtf8(""))
		self.w_code2.setProperty("showCompleter", False)
		self.w_code2.setProperty("displayKey", _fromUtf8(""))
		self.w_code2.setProperty("valueKey", _fromUtf8(""))
		self.w_code2.setObjectName(_fromUtf8("w_code2"))
		self.formLayout_6.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_code2)
		self.verticalLayout_6.addLayout(self.formLayout_6)

		self.formLayout_4 = QtGui.QFormLayout()
		self.formLayout_4.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_4.setObjectName(_fromUtf8("formLayout_4"))

		self.l_status_2 = QtGui.QLabel(self.groupBox_2)
		self.l_status_2.setMinimumSize(QtCore.QSize(75, 0))

		font = QtGui.QFont()
		font.setPointSize(10)
		self.l_status_2.setFont(font)
		self.l_status_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.l_status_2.setWhatsThis(_fromUtf8(""))
		self.l_status_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_status_2.setObjectName(_fromUtf8("l_status_2"))
		self.formLayout_4.setWidget(1, QtGui.QFormLayout.LabelRole, self.l_status_2)

		self.w_status = FunkyComboBox(self.groupBox_2)
		self.w_status.setMinimumSize(QtCore.QSize(0, 25))

		font = QtGui.QFont()
		font.setPointSize(10)
		self.w_status.setFont(font)
		self.w_status.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.w_status.setWhatsThis(_fromUtf8(""))
		self.w_status.setEditable(False)
		self.w_status.setProperty("entity_type", _fromUtf8("Project"))
		self.w_status.setProperty("column", _fromUtf8("status"))
		self.w_status.setProperty("populateDefaults", True)
		self.w_status.setProperty("displayKey", _fromUtf8(""))
		self.w_status.setProperty("valueKey", _fromUtf8(""))
		self.w_status.setObjectName(_fromUtf8("w_status"))
		self.w_status.addItem(_fromUtf8(""))
		self.w_status.setItemText(0, _fromUtf8(""))

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../../Users/jo/.designer/status/pitch.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon, _fromUtf8(""))

		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/shotgun/status/icon_ip.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon1, _fromUtf8(""))

		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/shotgun/status/icon_hld.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon2, _fromUtf8(""))

		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/shotgun/status/icon_fin.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon3, _fromUtf8(""))

		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../../Users/jo/.designer/status/cleanup.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon4, _fromUtf8(""))

		icon5 = QtGui.QIcon()
		icon5.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../../Users/jo/.designer/status/ready_to_archive.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon5, _fromUtf8(""))

		icon6 = QtGui.QIcon()
		icon6.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../../Users/jo/.designer/status/archive.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon6, _fromUtf8(""))

		icon7 = QtGui.QIcon()
		icon7.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/firebug_16.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon7, _fromUtf8(""))
		self.formLayout_4.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_status)

		self.l_technique_3 = QtGui.QLabel(self.groupBox_2)
		self.l_technique_3.setMinimumSize(QtCore.QSize(75, 0))

		font = QtGui.QFont()
		font.setPointSize(10)
		self.l_technique_3.setFont(font)
		self.l_technique_3.setFocusPolicy(QtCore.Qt.NoFocus)
		self.l_technique_3.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_technique_3.setObjectName(_fromUtf8("l_technique_3"))
		self.formLayout_4.setWidget(2, QtGui.QFormLayout.LabelRole, self.l_technique_3)

		self.w_technique = FunkyComboBox(self.groupBox_2)

		font = QtGui.QFont()
		font.setPointSize(10)
		self.w_technique.setFont(font)
		self.w_technique.setProperty("entity_type", _fromUtf8("Project"))
		self.w_technique.setProperty("column", _fromUtf8("technique"))
		self.w_technique.setProperty("populateDefaults", False)
		self.w_technique.setProperty("displayKey", _fromUtf8(""))
		self.w_technique.setProperty("valueKey", _fromUtf8(""))
		self.w_technique.setObjectName(_fromUtf8("w_technique"))
		self.formLayout_4.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_technique)

		self.l_project_type_2 = QtGui.QLabel(self.groupBox_2)
		self.l_project_type_2.setMinimumSize(QtCore.QSize(75, 0))
		self.l_project_type_2.setMaximumSize(QtCore.QSize(68, 16777215))
		self.l_project_type_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.l_project_type_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_project_type_2.setObjectName(_fromUtf8("l_project_type_2"))
		self.formLayout_4.setWidget(0, QtGui.QFormLayout.LabelRole, self.l_project_type_2)

		self.w_project_type = FunkyComboBox(self.groupBox_2)
		self.w_project_type.setMinimumSize(QtCore.QSize(0, 25))
		self.w_project_type.setMaximumSize(QtCore.QSize(16777215, 16777215))

		font = QtGui.QFont()
		font.setPointSize(9)
		self.w_project_type.setFont(font)
		self.w_project_type.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.w_project_type.setEditable(False)
		self.w_project_type.setMaxVisibleItems(55)
		self.w_project_type.setProperty("entity_type", _fromUtf8("Project"))
		self.w_project_type.setProperty("column", _fromUtf8("project_type"))
		self.w_project_type.setProperty("populateDefaults", False)
		self.w_project_type.setProperty("displayKey", _fromUtf8(""))
		self.w_project_type.setProperty("valueKey", _fromUtf8(""))
		self.w_project_type.setObjectName(_fromUtf8("w_project_type"))
		self.w_project_type.addItem(_fromUtf8(""))
		self.w_project_type.setItemText(0, _fromUtf8(""))
		self.formLayout_4.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_project_type)

		self.w_department = FunkyComboBox(self.groupBox_2)

		font = QtGui.QFont()
		font.setPointSize(10)
		self.w_department.setFont(font)
		self.w_department.setProperty("entity_type", _fromUtf8("Project"))
		self.w_department.setProperty("column", _fromUtf8("department"))
		self.w_department.setProperty("populateDefaults", False)
		self.w_department.setObjectName(_fromUtf8("w_department"))
		self.formLayout_4.setWidget(3, QtGui.QFormLayout.FieldRole, self.w_department)

		self.l_technique_4 = QtGui.QLabel(self.groupBox_2)
		self.l_technique_4.setMinimumSize(QtCore.QSize(75, 0))

		font = QtGui.QFont()
		font.setPointSize(10)
		self.l_technique_4.setFont(font)
		self.l_technique_4.setFocusPolicy(QtCore.Qt.NoFocus)
		self.l_technique_4.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_technique_4.setObjectName(_fromUtf8("l_technique_4"))
		self.formLayout_4.setWidget(3, QtGui.QFormLayout.LabelRole, self.l_technique_4)
		self.verticalLayout_6.addLayout(self.formLayout_4)
		self.horizontalLayout.addWidget(self.groupBox_2)

		self.verticalLayout_4 = QtGui.QVBoxLayout()
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		spacerItem = QtGui.QSpacerItem(1, 10, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.verticalLayout_4.addItem(spacerItem)

		self.thumbnailButton = ThumbnailButton(Form)
		self.thumbnailButton.setMaximumSize(QtCore.QSize(290, 163))
		self.thumbnailButton.setFocusPolicy(QtCore.Qt.NoFocus)

		icon8 = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap("S:/pipeline/qshot_storage2/placeholders/IndianHeadTestPattern16x9.png"))
		self.thumbnailButton.setIcon(icon8)
		self.thumbnailButton.setIconSize(QtCore.QSize(290, 163))
		self.thumbnailButton.setFlat(False)
		self.thumbnailButton.setProperty("entity_type", _fromUtf8("Project"))
		self.thumbnailButton.setProperty("column", _fromUtf8(""))
		self.thumbnailButton.setProperty("populateDefaults", True)
		self.thumbnailButton.setObjectName(_fromUtf8("thumbnailButton"))
		self.verticalLayout_4.addWidget(self.thumbnailButton)

		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_4.addItem(spacerItem1)

		self.groupBox = QtGui.QGroupBox(Form)
		self.groupBox.setMinimumSize(QtCore.QSize(0, 10))
		self.groupBox.setObjectName(_fromUtf8("groupBox"))

		self.verticalLayout_5 = QtGui.QVBoxLayout(self.groupBox)
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.formLayout = QtGui.QFormLayout()
		self.formLayout.setObjectName(_fromUtf8("formLayout"))

		self.resolutionLabel = QtGui.QLabel(self.groupBox)
		self.resolutionLabel.setMinimumSize(QtCore.QSize(52, 0))
		self.resolutionLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.resolutionLabel.setObjectName(_fromUtf8("resolutionLabel"))
		self.formLayout.setWidget(0, QtGui.QFormLayout.LabelRole, self.resolutionLabel)

		self.fPSLabel = QtGui.QLabel(self.groupBox)
		self.fPSLabel.setMinimumSize(QtCore.QSize(52, 0))
		self.fPSLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.fPSLabel.setObjectName(_fromUtf8("fPSLabel"))
		self.formLayout.setWidget(1, QtGui.QFormLayout.LabelRole, self.fPSLabel)

		self.w_fps = QtGui.QComboBox(self.groupBox)
		self.w_fps.setProperty("displayKey", _fromUtf8(""))
		self.w_fps.setProperty("valueKey", _fromUtf8(""))
		self.w_fps.setObjectName(_fromUtf8("w_fps"))
		self.w_fps.addItem(_fromUtf8(""))
		self.w_fps.addItem(_fromUtf8(""))
		self.w_fps.addItem(_fromUtf8(""))
		self.formLayout.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_fps)

		self.w_year_2 = FunkyComboBox(self.groupBox)
		self.w_year_2.setMinimumSize(QtCore.QSize(0, 25))

		font = QtGui.QFont()
		font.setPointSize(9)
		self.w_year_2.setFont(font)
		self.w_year_2.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.w_year_2.setEditable(False)
		self.w_year_2.setMaxVisibleItems(30)
		self.w_year_2.setProperty("entity_type", _fromUtf8("Project"))
		self.w_year_2.setProperty("column", _fromUtf8("resolution"))
		self.w_year_2.setProperty("populateDefaults", False)
		self.w_year_2.setProperty("displayKey", _fromUtf8(""))
		self.w_year_2.setProperty("valueKey", _fromUtf8(""))
		self.w_year_2.setObjectName(_fromUtf8("w_year_2"))
		self.formLayout.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_year_2)
		self.verticalLayout_5.addLayout(self.formLayout)
		self.verticalLayout_4.addWidget(self.groupBox)
		self.horizontalLayout.addLayout(self.verticalLayout_4)
		self.verticalLayout_2.addLayout(self.horizontalLayout)

		self.groupBox_5 = QtGui.QGroupBox(Form)

		font = QtGui.QFont()
		font.setPointSize(9)
		self.groupBox_5.setFont(font)
		self.groupBox_5.setObjectName(_fromUtf8("groupBox_5"))

		self.verticalLayout_19 = QtGui.QVBoxLayout(self.groupBox_5)
		self.verticalLayout_19.setObjectName(_fromUtf8("verticalLayout_19"))

		self.horizontalLayout_33 = QtGui.QHBoxLayout()
		self.horizontalLayout_33.setObjectName(_fromUtf8("horizontalLayout_33"))

		self.l_path_root = QtGui.QLabel(self.groupBox_5)
		self.l_path_root.setMinimumSize(QtCore.QSize(68, 0))

		font = QtGui.QFont()
		font.setPointSize(10)
		self.l_path_root.setFont(font)
		self.l_path_root.setFocusPolicy(QtCore.Qt.NoFocus)
		self.l_path_root.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_path_root.setObjectName(_fromUtf8("l_path_root"))
		self.horizontalLayout_33.addWidget(self.l_path_root)

		self.w_path_root = SmartLineEdit(self.groupBox_5)
		self.w_path_root.setMinimumSize(QtCore.QSize(0, 25))

		font = QtGui.QFont()
		font.setPointSize(10)
		self.w_path_root.setFont(font)
		self.w_path_root.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.w_path_root.setReadOnly(True)
		self.w_path_root.setProperty("entity_type", _fromUtf8("Project"))
		self.w_path_root.setProperty("column", _fromUtf8("path_root"))
		self.w_path_root.setProperty("populateDefaults", True)
		self.w_path_root.setProperty("populateCallable", _fromUtf8(""))
		self.w_path_root.setProperty("showCompleter", False)
		self.w_path_root.setProperty("displayKey", _fromUtf8(""))
		self.w_path_root.setProperty("valueKey", _fromUtf8(""))
		self.w_path_root.setObjectName(_fromUtf8("w_path_root"))
		self.horizontalLayout_33.addWidget(self.w_path_root)
		self.verticalLayout_19.addLayout(self.horizontalLayout_33)

		self.horizontalLayout_34 = QtGui.QHBoxLayout()
		self.horizontalLayout_34.setObjectName(_fromUtf8("horizontalLayout_34"))

		self.l_projectunc = QtGui.QLabel(self.groupBox_5)
		self.l_projectunc.setMinimumSize(QtCore.QSize(68, 0))

		font = QtGui.QFont()
		font.setPointSize(10)
		self.l_projectunc.setFont(font)
		self.l_projectunc.setFocusPolicy(QtCore.Qt.NoFocus)
		self.l_projectunc.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_projectunc.setObjectName(_fromUtf8("l_projectunc"))
		self.horizontalLayout_34.addWidget(self.l_projectunc)

		self.w_path_unc = SmartLineEdit(self.groupBox_5)
		self.w_path_unc.setMinimumSize(QtCore.QSize(0, 25))

		font = QtGui.QFont()
		font.setPointSize(10)
		self.w_path_unc.setFont(font)
		self.w_path_unc.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.w_path_unc.setReadOnly(True)
		self.w_path_unc.setProperty("entity_type", _fromUtf8("Project"))
		self.w_path_unc.setProperty("column", _fromUtf8("path_unc"))
		self.w_path_unc.setProperty("populateDefaults", True)
		self.w_path_unc.setProperty("populateCallable", _fromUtf8(""))
		self.w_path_unc.setProperty("showCompleter", False)
		self.w_path_unc.setProperty("displayKey", _fromUtf8(""))
		self.w_path_unc.setProperty("valueKey", _fromUtf8(""))
		self.w_path_unc.setObjectName(_fromUtf8("w_path_unc"))
		self.horizontalLayout_34.addWidget(self.w_path_unc)
		self.verticalLayout_19.addLayout(self.horizontalLayout_34)
		self.verticalLayout_2.addWidget(self.groupBox_5)
		self.verticalLayout_3.addLayout(self.verticalLayout_2)

		self.label = QtGui.QLabel(Form)

		font = QtGui.QFont()
		font.setPointSize(9)
		font.setBold(True)
		font.setWeight(75)
		self.label.setFont(font)
		self.label.setObjectName(_fromUtf8("label"))
		self.verticalLayout_3.addWidget(self.label)

		self.plainTextEdit = QtGui.QPlainTextEdit(Form)

		font = QtGui.QFont()
		font.setPointSize(10)
		self.plainTextEdit.setFont(font)
		self.plainTextEdit.setFocusPolicy(QtCore.Qt.NoFocus)
		self.plainTextEdit.setObjectName(_fromUtf8("plainTextEdit"))
		self.verticalLayout_3.addWidget(self.plainTextEdit)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		spacerItem2 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem2)

		self.buttonBox = QtGui.QDialogButtonBox(Form)
		self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel|QtGui.QDialogButtonBox.Ok)
		self.buttonBox.setObjectName(_fromUtf8("buttonBox"))
		self.horizontalLayout_2.addWidget(self.buttonBox)
		self.verticalLayout_3.addLayout(self.horizontalLayout_2)
		self.label.raise_()
		self.plainTextEdit.raise_()
		self.l_campaign_2.setBuddy(self.w_campaign)
		self.l_year_2.setBuddy(self.w_year)
		self.l_brand_2.setBuddy(self.w_brand)
		self.l_name_2.setBuddy(self.w_name)
		self.l_code_2.setBuddy(self.w_code2)
		self.l_status_2.setBuddy(self.w_status)
		self.l_technique_3.setBuddy(self.w_technique)
		self.l_project_type_2.setBuddy(self.w_project_type)
		self.l_technique_4.setBuddy(self.w_technique)
		self.l_path_root.setBuddy(self.w_path_root)
		self.l_projectunc.setBuddy(self.w_path_unc)

		self.retranslateUi(Form)
		self.w_year.setCurrentIndex(-1)
		self.w_fps.setCurrentIndex(1)
		self.w_year_2.setCurrentIndex(-1)
		QtCore.QMetaObject.connectSlotsByName(Form)
		Form.setTabOrder(self.w_path_root, self.w_path_unc)
		Form.setTabOrder(self.w_path_unc, self.plainTextEdit)
		Form.setTabOrder(self.plainTextEdit, self.buttonBox)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Create Project", None))
		self.groupBox_2.setTitle(_translate("Form", "Main", None))
		self.l_campaign_2.setText(_translate("Form", "Campaign", None))
		self.l_year_2.setText(_translate("Form", "Year", None))
		self.w_year.setProperty("populateCallable", _translate("Form", "years", None))
		self.l_brand_2.setText(_translate("Form", "Brand", None))
		self.l_name_2.setText(_translate("Form", "Name *", None))
		self.w_name.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.l_code_2.setText(_translate("Form", "Code *", None))
		self.w_code2.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.l_status_2.setText(_translate("Form", "Status", None))
		self.w_status.setProperty("populateCallable", _translate("Form", "qshot.config.projects.project_statuses", None))
		self.w_status.setItemText(1, _translate("Form", "Pitch", None))
		self.w_status.setItemText(2, _translate("Form", "Active", None))
		self.w_status.setItemText(3, _translate("Form", "On Hold", None))
		self.w_status.setItemText(4, _translate("Form", "Done", None))
		self.w_status.setItemText(5, _translate("Form", "Cleanup", None))
		self.w_status.setItemText(6, _translate("Form", "Ready to Archive", None))
		self.w_status.setItemText(7, _translate("Form", "Archive", None))
		self.w_status.setItemText(8, _translate("Form", "Test", None))
		self.l_technique_3.setText(_translate("Form", "Technique", None))
		self.w_technique.setProperty("populateCallable", _translate("Form", "qshot.config.projects.techniques", None))
		self.l_project_type_2.setText(_translate("Form", "Project Type * ", None))
		self.w_project_type.setProperty("populateCallable", _translate("Form", "qshot.config.projects.project_types", None))
		self.w_department.setProperty("populateCallable", _translate("Form", "qshot.config.projects.project_departments", None))
		self.w_department.setProperty("displayKey", _translate("Form", "label", None))
		self.w_department.setProperty("valueKey", _translate("Form", "value", None))
		self.l_technique_4.setText(_translate("Form", "Department", None))
		self.thumbnailButton.setWhatsThis(_translate("Form", "responsiveLayout=True", None))
		self.thumbnailButton.setText(_translate("Form", "drop thumbnail here", None))
		self.groupBox.setTitle(_translate("Form", "Tech", None))
		self.resolutionLabel.setText(_translate("Form", "Resolution", None))
		self.fPSLabel.setText(_translate("Form", "FPS", None))
		self.w_fps.setItemText(0, _translate("Form", "24", None))
		self.w_fps.setItemText(1, _translate("Form", "25", None))
		self.w_fps.setItemText(2, _translate("Form", "30", None))
		self.w_year_2.setProperty("populateCallable", _translate("Form", "qshot.config.projects.resolutions", None))
		self.groupBox_5.setTitle(_translate("Form", "Paths", None))
		self.l_path_root.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.l_path_root.setText(_translate("Form", "ProjectDir", None))
		self.w_path_root.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.l_projectunc.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.l_projectunc.setText(_translate("Form", "ProjectUNC", None))
		self.w_path_unc.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.label.setText(_translate("Form", "Warnings:", None))

from qshot.gui.form.form_widgets import ThumbnailButton
from qshot.gui.widgets.combo2 import FunkyComboBox
from qshot.gui.widgets.value_widgets2 import SmartLineEdit
import qshot.ui.icons.qrc

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

