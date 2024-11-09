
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
		Form.resize(958, 689)

		self.verticalLayout_3 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.tabWidget = QtGui.QTabWidget(Form)
		self.tabWidget.setObjectName(_fromUtf8("tabWidget"))

		self.tab_5 = QtGui.QWidget()
		self.tab_5.setObjectName(_fromUtf8("tab_5"))

		self.horizontalLayout = QtGui.QHBoxLayout(self.tab_5)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.scrollAreaTop = QtGui.QScrollArea(self.tab_5)
		self.scrollAreaTop.setFocusPolicy(QtCore.Qt.NoFocus)
		self.scrollAreaTop.setFrameShape(QtGui.QFrame.NoFrame)
		self.scrollAreaTop.setWidgetResizable(True)
		self.scrollAreaTop.setObjectName(_fromUtf8("scrollAreaTop"))

		self.scrollAreaWidgetContents_3 = QtGui.QWidget()
		self.scrollAreaWidgetContents_3.setGeometry(QtCore.QRect(0, 0, 908, 624))

		font = QtGui.QFont()
		font.setPointSize(9)
		self.scrollAreaWidgetContents_3.setFont(font)
		self.scrollAreaWidgetContents_3.setObjectName(_fromUtf8("scrollAreaWidgetContents_3"))

		self.verticalLayout_4 = QtGui.QVBoxLayout(self.scrollAreaWidgetContents_3)
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.verticalLayout_7 = QtGui.QVBoxLayout()
		self.verticalLayout_7.setObjectName(_fromUtf8("verticalLayout_7"))

		self.thumbnailButton = ThumbnailButton(self.scrollAreaWidgetContents_3)
		self.thumbnailButton.setMaximumSize(QtCore.QSize(290, 163))
		self.thumbnailButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.thumbnailButton.setText(_fromUtf8(""))

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap("S:/pipeline/qshot_storage2/placeholders/IndianHeadTestPattern16x9.png"))
		self.thumbnailButton.setIcon(icon)
		self.thumbnailButton.setIconSize(QtCore.QSize(290, 163))
		self.thumbnailButton.setFlat(False)
		self.thumbnailButton.setObjectName(_fromUtf8("thumbnailButton"))
		self.verticalLayout_7.addWidget(self.thumbnailButton)

		self.label_3 = QtGui.QLabel(self.scrollAreaWidgetContents_3)

		font = QtGui.QFont()
		font.setPointSize(9)
		self.label_3.setFont(font)
		self.label_3.setObjectName(_fromUtf8("label_3"))
		self.verticalLayout_7.addWidget(self.label_3)

		self.w_description = FormCompletionTextEdit(self.scrollAreaWidgetContents_3)

		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Preferred, QtGui.QSizePolicy.Preferred)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.w_description.sizePolicy().hasHeightForWidth())
		self.w_description.setSizePolicy(sizePolicy)
		self.w_description.setMaximumSize(QtCore.QSize(16777215, 162))
		self.w_description.setTabChangesFocus(True)
		self.w_description.setObjectName(_fromUtf8("w_description"))
		self.verticalLayout_7.addWidget(self.w_description)
		self.horizontalLayout_2.addLayout(self.verticalLayout_7)

		self.mainBox = QtGui.QGroupBox(self.scrollAreaWidgetContents_3)
		self.mainBox.setTitle(_fromUtf8(""))
		self.mainBox.setObjectName(_fromUtf8("mainBox"))

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.mainBox)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.formLayout_5 = QtGui.QFormLayout()
		self.formLayout_5.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_5.setObjectName(_fromUtf8("formLayout_5"))

		self.l_name = QtGui.QLabel(self.mainBox)
		self.l_name.setMinimumSize(QtCore.QSize(68, 0))
		self.l_name.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing)
		self.l_name.setObjectName(_fromUtf8("l_name"))
		self.formLayout_5.setWidget(0, QtGui.QFormLayout.LabelRole, self.l_name)

		self.w_name = FormLineEdit(self.mainBox)
		self.w_name.setMinimumSize(QtCore.QSize(0, 25))

		font = QtGui.QFont()
		font.setPointSize(9)
		self.w_name.setFont(font)
		self.w_name.setObjectName(_fromUtf8("w_name"))
		self.formLayout_5.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_name)

		self.l_code = QtGui.QLabel(self.mainBox)
		self.l_code.setMinimumSize(QtCore.QSize(68, 0))
		self.l_code.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing)
		self.l_code.setObjectName(_fromUtf8("l_code"))
		self.formLayout_5.setWidget(1, QtGui.QFormLayout.LabelRole, self.l_code)

		self.w_code = FormLineEdit(self.mainBox)
		self.w_code.setMinimumSize(QtCore.QSize(0, 25))

		font = QtGui.QFont()
		font.setPointSize(9)
		self.w_code.setFont(font)
		self.w_code.setObjectName(_fromUtf8("w_code"))
		self.formLayout_5.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_code)

		self.l_product = QtGui.QLabel(self.mainBox)
		self.l_product.setMinimumSize(QtCore.QSize(68, 0))
		self.l_product.setFocusPolicy(QtCore.Qt.NoFocus)
		self.l_product.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing)
		self.l_product.setObjectName(_fromUtf8("l_product"))
		self.formLayout_5.setWidget(2, QtGui.QFormLayout.LabelRole, self.l_product)

		self.w_brand = FormLineEdit(self.mainBox)
		self.w_brand.setMinimumSize(QtCore.QSize(0, 25))

		font = QtGui.QFont()
		font.setPointSize(9)
		self.w_brand.setFont(font)
		self.w_brand.setObjectName(_fromUtf8("w_brand"))
		self.formLayout_5.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_brand)

		self.l_campaign = QtGui.QLabel(self.mainBox)
		self.l_campaign.setMinimumSize(QtCore.QSize(68, 0))
		self.l_campaign.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing)
		self.l_campaign.setObjectName(_fromUtf8("l_campaign"))
		self.formLayout_5.setWidget(3, QtGui.QFormLayout.LabelRole, self.l_campaign)

		self.w_campaign = FormLineEdit(self.mainBox)
		self.w_campaign.setMinimumSize(QtCore.QSize(0, 25))

		font = QtGui.QFont()
		font.setPointSize(9)
		self.w_campaign.setFont(font)
		self.w_campaign.setText(_fromUtf8(""))
		self.w_campaign.setObjectName(_fromUtf8("w_campaign"))
		self.formLayout_5.setWidget(3, QtGui.QFormLayout.FieldRole, self.w_campaign)

		self.l_year = QtGui.QLabel(self.mainBox)
		self.l_year.setMinimumSize(QtCore.QSize(68, 0))
		self.l_year.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing)
		self.l_year.setObjectName(_fromUtf8("l_year"))
		self.formLayout_5.setWidget(5, QtGui.QFormLayout.LabelRole, self.l_year)

		self.w_year = FormComboBox(self.mainBox)
		self.w_year.setMinimumSize(QtCore.QSize(0, 25))

		font = QtGui.QFont()
		font.setPointSize(9)
		self.w_year.setFont(font)
		self.w_year.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.w_year.setEditable(True)
		self.w_year.setMaxVisibleItems(30)
		self.w_year.setObjectName(_fromUtf8("w_year"))
		self.w_year.addItem(_fromUtf8(""))
		self.w_year.setItemText(0, _fromUtf8(""))
		self.w_year.addItem(_fromUtf8(""))
		self.w_year.addItem(_fromUtf8(""))
		self.w_year.addItem(_fromUtf8(""))
		self.w_year.addItem(_fromUtf8(""))
		self.formLayout_5.setWidget(5, QtGui.QFormLayout.FieldRole, self.w_year)

		self.w_department = DepartmentCombo(self.mainBox)
		self.w_department.setMinimumSize(QtCore.QSize(0, 25))
		self.w_department.setEditable(False)
		self.w_department.setObjectName(_fromUtf8("w_department"))
		self.formLayout_5.setWidget(4, QtGui.QFormLayout.FieldRole, self.w_department)

		self.l_department = QtGui.QLabel(self.mainBox)
		self.l_department.setMinimumSize(QtCore.QSize(68, 24))
		self.l_department.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing)
		self.l_department.setObjectName(_fromUtf8("l_department"))
		self.formLayout_5.setWidget(4, QtGui.QFormLayout.LabelRole, self.l_department)
		self.verticalLayout_2.addLayout(self.formLayout_5)

		self.formLayout_3 = QtGui.QFormLayout()
		self.formLayout_3.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_3.setObjectName(_fromUtf8("formLayout_3"))

		self.l_status = QtGui.QLabel(self.mainBox)
		self.l_status.setMinimumSize(QtCore.QSize(68, 0))
		self.l_status.setWhatsThis(_fromUtf8(""))
		self.l_status.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing)
		self.l_status.setObjectName(_fromUtf8("l_status"))
		self.formLayout_3.setWidget(0, QtGui.QFormLayout.LabelRole, self.l_status)

		self.w_status = FormComboBox(self.mainBox)
		self.w_status.setMinimumSize(QtCore.QSize(0, 25))

		font = QtGui.QFont()
		font.setPointSize(9)
		self.w_status.setFont(font)
		self.w_status.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.w_status.setWhatsThis(_fromUtf8(""))
		self.w_status.setEditable(False)
		self.w_status.setObjectName(_fromUtf8("w_status"))
		self.w_status.addItem(_fromUtf8(""))
		self.w_status.setItemText(0, _fromUtf8(""))

		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../../Users/jo/.designer/status/pitch.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon1, _fromUtf8(""))

		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/shotgun/status/icon_ip.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon2, _fromUtf8(""))

		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/shotgun/status/icon_hld.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon3, _fromUtf8(""))

		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/shotgun/status/icon_fin.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon4, _fromUtf8(""))

		icon5 = QtGui.QIcon()
		icon5.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../../Users/jo/.designer/status/cleanup.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon5, _fromUtf8(""))

		icon6 = QtGui.QIcon()
		icon6.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../../Users/jo/.designer/status/ready_to_archive.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon6, _fromUtf8(""))

		icon7 = QtGui.QIcon()
		icon7.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../../Users/jo/.designer/status/archive.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon7, _fromUtf8(""))

		icon8 = QtGui.QIcon()
		icon8.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/firebug_16.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon8, _fromUtf8(""))
		self.formLayout_3.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_status)

		self.l_project_type = QtGui.QLabel(self.mainBox)
		self.l_project_type.setMinimumSize(QtCore.QSize(68, 0))
		self.l_project_type.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing)
		self.l_project_type.setObjectName(_fromUtf8("l_project_type"))
		self.formLayout_3.setWidget(1, QtGui.QFormLayout.LabelRole, self.l_project_type)

		self.w_project_type = FormComboBox(self.mainBox)
		self.w_project_type.setMinimumSize(QtCore.QSize(0, 25))
		self.w_project_type.setMaximumSize(QtCore.QSize(16777215, 16777215))

		font = QtGui.QFont()
		font.setPointSize(9)
		self.w_project_type.setFont(font)
		self.w_project_type.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.w_project_type.setEditable(False)
		self.w_project_type.setMaxVisibleItems(55)
		self.w_project_type.setObjectName(_fromUtf8("w_project_type"))
		self.w_project_type.addItem(_fromUtf8(""))
		self.w_project_type.setItemText(0, _fromUtf8(""))
		self.formLayout_3.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_project_type)

		self.l_techniqueLabel = QtGui.QLabel(self.mainBox)
		self.l_techniqueLabel.setMinimumSize(QtCore.QSize(68, 0))
		self.l_techniqueLabel.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing)
		self.l_techniqueLabel.setObjectName(_fromUtf8("l_techniqueLabel"))
		self.formLayout_3.setWidget(2, QtGui.QFormLayout.LabelRole, self.l_techniqueLabel)

		self.w_technique = FormComboBox(self.mainBox)
		self.w_technique.setObjectName(_fromUtf8("w_technique"))
		self.formLayout_3.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_technique)

		self.ikCostLabel = QtGui.QLabel(self.mainBox)
		self.ikCostLabel.setMinimumSize(QtCore.QSize(68, 0))
		self.ikCostLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.ikCostLabel.setObjectName(_fromUtf8("ikCostLabel"))
		self.formLayout_3.setWidget(3, QtGui.QFormLayout.LabelRole, self.ikCostLabel)

		self.w_ik_cost = QtGui.QSpinBox(self.mainBox)
		self.w_ik_cost.setMaximum(666)
		self.w_ik_cost.setObjectName(_fromUtf8("w_ik_cost"))
		self.formLayout_3.setWidget(3, QtGui.QFormLayout.FieldRole, self.w_ik_cost)
		self.verticalLayout_2.addLayout(self.formLayout_3)
		self.horizontalLayout_2.addWidget(self.mainBox)

		self.verticalLayout_5 = QtGui.QVBoxLayout()
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.groupBox_3 = QtGui.QGroupBox(self.scrollAreaWidgetContents_3)

		font = QtGui.QFont()
		font.setPointSize(9)
		self.groupBox_3.setFont(font)
		self.groupBox_3.setObjectName(_fromUtf8("groupBox_3"))

		self.verticalLayout_8 = QtGui.QVBoxLayout(self.groupBox_3)
		self.verticalLayout_8.setObjectName(_fromUtf8("verticalLayout_8"))

		self.horizontalLayout_14 = QtGui.QHBoxLayout()
		self.horizontalLayout_14.setObjectName(_fromUtf8("horizontalLayout_14"))

		self.l_fps_2 = QtGui.QLabel(self.groupBox_3)
		self.l_fps_2.setMinimumSize(QtCore.QSize(40, 0))
		self.l_fps_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_fps_2.setObjectName(_fromUtf8("l_fps_2"))
		self.horizontalLayout_14.addWidget(self.l_fps_2)

		self.w_fps = FormComboBox(self.groupBox_3)
		self.w_fps.setMinimumSize(QtCore.QSize(50, 25))

		font = QtGui.QFont()
		font.setPointSize(9)
		self.w_fps.setFont(font)
		self.w_fps.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.w_fps.setEditable(True)
		self.w_fps.setObjectName(_fromUtf8("w_fps"))
		self.w_fps.addItem(_fromUtf8(""))
		self.w_fps.addItem(_fromUtf8(""))
		self.w_fps.addItem(_fromUtf8(""))
		self.horizontalLayout_14.addWidget(self.w_fps)
		self.verticalLayout_8.addLayout(self.horizontalLayout_14)

		self.horizontalLayout_25 = QtGui.QHBoxLayout()
		self.horizontalLayout_25.setObjectName(_fromUtf8("horizontalLayout_25"))

		self.l_resolution_2 = QtGui.QLabel(self.groupBox_3)
		self.l_resolution_2.setMinimumSize(QtCore.QSize(53, 0))
		self.l_resolution_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_resolution_2.setObjectName(_fromUtf8("l_resolution_2"))
		self.horizontalLayout_25.addWidget(self.l_resolution_2)

		self.w_resolution = FormComboBox(self.groupBox_3)
		self.w_resolution.setMinimumSize(QtCore.QSize(70, 25))

		font = QtGui.QFont()
		font.setPointSize(9)
		self.w_resolution.setFont(font)
		self.w_resolution.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.w_resolution.setEditable(True)
		self.w_resolution.setObjectName(_fromUtf8("w_resolution"))
		self.w_resolution.addItem(_fromUtf8(""))
		self.w_resolution.setItemText(0, _fromUtf8(""))
		self.w_resolution.addItem(_fromUtf8(""))
		self.w_resolution.addItem(_fromUtf8(""))
		self.w_resolution.addItem(_fromUtf8(""))
		self.w_resolution.addItem(_fromUtf8(""))
		self.w_resolution.addItem(_fromUtf8(""))
		self.w_resolution.addItem(_fromUtf8(""))
		self.horizontalLayout_25.addWidget(self.w_resolution)
		self.verticalLayout_8.addLayout(self.horizontalLayout_25)

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.lengthLabel = QtGui.QLabel(self.groupBox_3)
		self.lengthLabel.setMinimumSize(QtCore.QSize(68, 0))
		self.lengthLabel.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing)
		self.lengthLabel.setObjectName(_fromUtf8("lengthLabel"))
		self.horizontalLayout_5.addWidget(self.lengthLabel)

		self.w_length = QtGui.QDoubleSpinBox(self.groupBox_3)
		self.w_length.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.w_length.setObjectName(_fromUtf8("w_length"))
		self.horizontalLayout_5.addWidget(self.w_length)
		self.verticalLayout_8.addLayout(self.horizontalLayout_5)
		self.verticalLayout_5.addWidget(self.groupBox_3)

		self.dateBox = QtGui.QGroupBox(self.scrollAreaWidgetContents_3)
		self.dateBox.setObjectName(_fromUtf8("dateBox"))

		self.verticalLayout = QtGui.QVBoxLayout(self.dateBox)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.l_start_date = QtGui.QLabel(self.dateBox)
		self.l_start_date.setEnabled(False)
		self.l_start_date.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_start_date.setObjectName(_fromUtf8("l_start_date"))
		self.horizontalLayout_3.addWidget(self.l_start_date)

		self.w_start_dateX = QtGui.QDateEdit(self.dateBox)
		self.w_start_dateX.setEnabled(False)
		self.w_start_dateX.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.w_start_dateX.setDate(QtCore.QDate(1940, 4, 9))
		self.w_start_dateX.setObjectName(_fromUtf8("w_start_dateX"))
		self.horizontalLayout_3.addWidget(self.w_start_dateX)

		self.checkBox = QtGui.QCheckBox(self.dateBox)
		self.checkBox.setMaximumSize(QtCore.QSize(14, 16777215))
		self.checkBox.setFocusPolicy(QtCore.Qt.NoFocus)
		self.checkBox.setText(_fromUtf8(""))
		self.checkBox.setObjectName(_fromUtf8("checkBox"))
		self.horizontalLayout_3.addWidget(self.checkBox)
		self.verticalLayout.addLayout(self.horizontalLayout_3)

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.l_due_date = QtGui.QLabel(self.dateBox)
		self.l_due_date.setEnabled(False)
		self.l_due_date.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_due_date.setObjectName(_fromUtf8("l_due_date"))
		self.horizontalLayout_4.addWidget(self.l_due_date)

		self.w_due_dateX = QtGui.QDateEdit(self.dateBox)
		self.w_due_dateX.setEnabled(False)
		self.w_due_dateX.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.w_due_dateX.setDate(QtCore.QDate(1945, 5, 10))
		self.w_due_dateX.setObjectName(_fromUtf8("w_due_dateX"))
		self.horizontalLayout_4.addWidget(self.w_due_dateX)

		self.checkBox_2 = QtGui.QCheckBox(self.dateBox)
		self.checkBox_2.setMaximumSize(QtCore.QSize(14, 16777215))
		self.checkBox_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.checkBox_2.setText(_fromUtf8(""))
		self.checkBox_2.setObjectName(_fromUtf8("checkBox_2"))
		self.horizontalLayout_4.addWidget(self.checkBox_2)
		self.verticalLayout.addLayout(self.horizontalLayout_4)

		self.horizontalLayout_10 = QtGui.QHBoxLayout()
		self.horizontalLayout_10.setObjectName(_fromUtf8("horizontalLayout_10"))

		self.l_due_date_2 = QtGui.QLabel(self.dateBox)
		self.l_due_date_2.setEnabled(False)
		self.l_due_date_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_due_date_2.setObjectName(_fromUtf8("l_due_date_2"))
		self.horizontalLayout_10.addWidget(self.l_due_date_2)

		self.w_render_deadline = QtGui.QDateEdit(self.dateBox)
		self.w_render_deadline.setEnabled(False)
		self.w_render_deadline.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.w_render_deadline.setDateTime(QtCore.QDateTime(QtCore.QDate(1900, 1, 1), QtCore.QTime(0, 0, 0)))
		self.w_render_deadline.setDate(QtCore.QDate(1900, 1, 1))
		self.w_render_deadline.setCalendarPopup(True)
		self.w_render_deadline.setObjectName(_fromUtf8("w_render_deadline"))
		self.horizontalLayout_10.addWidget(self.w_render_deadline)

		self.cb_render_deadline = QtGui.QCheckBox(self.dateBox)
		self.cb_render_deadline.setMaximumSize(QtCore.QSize(14, 16777215))
		self.cb_render_deadline.setFocusPolicy(QtCore.Qt.NoFocus)
		self.cb_render_deadline.setText(_fromUtf8(""))
		self.cb_render_deadline.setObjectName(_fromUtf8("cb_render_deadline"))
		self.horizontalLayout_10.addWidget(self.cb_render_deadline)
		self.verticalLayout.addLayout(self.horizontalLayout_10)
		self.verticalLayout_5.addWidget(self.dateBox)

		self.dbBox = QtGui.QGroupBox(self.scrollAreaWidgetContents_3)
		self.dbBox.setObjectName(_fromUtf8("dbBox"))

		self.horizontalLayout_7 = QtGui.QHBoxLayout(self.dbBox)
		self.horizontalLayout_7.setObjectName(_fromUtf8("horizontalLayout_7"))

		self.formLayout_6 = QtGui.QFormLayout()
		self.formLayout_6.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_6.setObjectName(_fromUtf8("formLayout_6"))

		self.l_id_2 = QtGui.QLabel(self.dbBox)
		self.l_id_2.setMinimumSize(QtCore.QSize(68, 0))
		self.l_id_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_id_2.setObjectName(_fromUtf8("l_id_2"))
		self.formLayout_6.setWidget(0, QtGui.QFormLayout.LabelRole, self.l_id_2)

		self.w_id = FormLineEdit(self.dbBox)
		self.w_id.setReadOnly(True)
		self.w_id.setObjectName(_fromUtf8("w_id"))
		self.formLayout_6.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_id)

		self.l_fm_2 = QtGui.QLabel(self.dbBox)
		self.l_fm_2.setMinimumSize(QtCore.QSize(68, 0))
		self.l_fm_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_fm_2.setObjectName(_fromUtf8("l_fm_2"))
		self.formLayout_6.setWidget(1, QtGui.QFormLayout.LabelRole, self.l_fm_2)

		self.l_tb = QtGui.QLabel(self.dbBox)
		self.l_tb.setMinimumSize(QtCore.QSize(68, 0))
		self.l_tb.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_tb.setObjectName(_fromUtf8("l_tb"))
		self.formLayout_6.setWidget(2, QtGui.QFormLayout.LabelRole, self.l_tb)

		self.w_fm = QtGui.QSpinBox(self.dbBox)
		self.w_fm.setObjectName(_fromUtf8("w_fm"))
		self.formLayout_6.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_fm)

		self.w_tb = QtGui.QSpinBox(self.dbBox)
		self.w_tb.setMaximum(999999999)
		self.w_tb.setObjectName(_fromUtf8("w_tb"))
		self.formLayout_6.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_tb)
		self.horizontalLayout_7.addLayout(self.formLayout_6)
		self.verticalLayout_5.addWidget(self.dbBox)
		self.horizontalLayout_2.addLayout(self.verticalLayout_5)
		self.verticalLayout_4.addLayout(self.horizontalLayout_2)

		self.groupBox_2 = QtGui.QGroupBox(self.scrollAreaWidgetContents_3)

		font = QtGui.QFont()
		font.setPointSize(9)
		self.groupBox_2.setFont(font)
		self.groupBox_2.setObjectName(_fromUtf8("groupBox_2"))

		self.verticalLayout_18 = QtGui.QVBoxLayout(self.groupBox_2)
		self.verticalLayout_18.setObjectName(_fromUtf8("verticalLayout_18"))

		self.horizontalLayout_33 = QtGui.QHBoxLayout()
		self.horizontalLayout_33.setObjectName(_fromUtf8("horizontalLayout_33"))

		self.rootFolderLabel_7 = QtGui.QLabel(self.groupBox_2)
		self.rootFolderLabel_7.setMinimumSize(QtCore.QSize(68, 0))
		self.rootFolderLabel_7.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.rootFolderLabel_7.setObjectName(_fromUtf8("rootFolderLabel_7"))
		self.horizontalLayout_33.addWidget(self.rootFolderLabel_7)

		self.w_path_root = FormLineEdit(self.groupBox_2)
		self.w_path_root.setMinimumSize(QtCore.QSize(0, 25))

		font = QtGui.QFont()
		font.setPointSize(9)
		self.w_path_root.setFont(font)
		self.w_path_root.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.w_path_root.setObjectName(_fromUtf8("w_path_root"))
		self.horizontalLayout_33.addWidget(self.w_path_root)

		self.b_path_rrot1_2 = QtGui.QPushButton(self.groupBox_2)
		self.b_path_rrot1_2.setMaximumSize(QtCore.QSize(16, 16))
		self.b_path_rrot1_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_path_rrot1_2.setText(_fromUtf8(""))

		icon9 = QtGui.QIcon()
		icon9.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/actions/nounproject_folder_open.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_path_rrot1_2.setIcon(icon9)
		self.b_path_rrot1_2.setFlat(True)
		self.b_path_rrot1_2.setObjectName(_fromUtf8("b_path_rrot1_2"))
		self.horizontalLayout_33.addWidget(self.b_path_rrot1_2)

		self.b_path_rrot2_2 = QtGui.QPushButton(self.groupBox_2)
		self.b_path_rrot2_2.setMaximumSize(QtCore.QSize(16, 16))
		self.b_path_rrot2_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_path_rrot2_2.setText(_fromUtf8(""))

		icon10 = QtGui.QIcon()
		icon10.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/fileicons/folders/tree.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_path_rrot2_2.setIcon(icon10)
		self.b_path_rrot2_2.setFlat(True)
		self.b_path_rrot2_2.setObjectName(_fromUtf8("b_path_rrot2_2"))
		self.horizontalLayout_33.addWidget(self.b_path_rrot2_2)
		self.verticalLayout_18.addLayout(self.horizontalLayout_33)

		self.horizontalLayout_34 = QtGui.QHBoxLayout()
		self.horizontalLayout_34.setObjectName(_fromUtf8("horizontalLayout_34"))

		self.rootFolderLabel_8 = QtGui.QLabel(self.groupBox_2)
		self.rootFolderLabel_8.setMinimumSize(QtCore.QSize(68, 0))
		self.rootFolderLabel_8.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.rootFolderLabel_8.setObjectName(_fromUtf8("rootFolderLabel_8"))
		self.horizontalLayout_34.addWidget(self.rootFolderLabel_8)

		self.w_path_unc = FormLineEdit(self.groupBox_2)
		self.w_path_unc.setMinimumSize(QtCore.QSize(0, 25))

		font = QtGui.QFont()
		font.setPointSize(9)
		self.w_path_unc.setFont(font)
		self.w_path_unc.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.w_path_unc.setObjectName(_fromUtf8("w_path_unc"))
		self.horizontalLayout_34.addWidget(self.w_path_unc)

		self.b_open_root_6 = QtGui.QPushButton(self.groupBox_2)
		self.b_open_root_6.setMaximumSize(QtCore.QSize(16, 16))
		self.b_open_root_6.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_open_root_6.setText(_fromUtf8(""))
		self.b_open_root_6.setIcon(icon9)
		self.b_open_root_6.setFlat(True)
		self.b_open_root_6.setObjectName(_fromUtf8("b_open_root_6"))
		self.horizontalLayout_34.addWidget(self.b_open_root_6)

		self.b_select_root_6 = QtGui.QPushButton(self.groupBox_2)
		self.b_select_root_6.setMaximumSize(QtCore.QSize(16, 16))
		self.b_select_root_6.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_select_root_6.setText(_fromUtf8(""))
		self.b_select_root_6.setIcon(icon10)
		self.b_select_root_6.setFlat(True)
		self.b_select_root_6.setObjectName(_fromUtf8("b_select_root_6"))
		self.horizontalLayout_34.addWidget(self.b_select_root_6)
		self.verticalLayout_18.addLayout(self.horizontalLayout_34)
		self.verticalLayout_4.addWidget(self.groupBox_2)

		spacerItem = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_4.addItem(spacerItem)
		self.scrollAreaTop.setWidget(self.scrollAreaWidgetContents_3)
		self.horizontalLayout.addWidget(self.scrollAreaTop)

		self.verticalLayout_6 = QtGui.QVBoxLayout()
		self.verticalLayout_6.setObjectName(_fromUtf8("verticalLayout_6"))
		self.horizontalLayout.addLayout(self.verticalLayout_6)

		icon11 = QtGui.QIcon()
		icon11.addPixmap(QtGui.QPixmap(_fromUtf8(":/step/xsheet")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.tabWidget.addTab(self.tab_5, icon11, _fromUtf8(""))
		self.verticalLayout_3.addWidget(self.tabWidget)

		self.retranslateUi(Form)
		self.tabWidget.setCurrentIndex(0)
		QtCore.QObject.connect(self.checkBox, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_start_dateX.setEnabled)
		QtCore.QObject.connect(self.checkBox_2, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_due_dateX.setEnabled)
		QtCore.QObject.connect(self.checkBox, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.l_start_date.setEnabled)
		QtCore.QObject.connect(self.checkBox_2, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.l_due_date.setEnabled)
		QtCore.QObject.connect(self.cb_render_deadline, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_render_deadline.setEnabled)
		QtCore.QObject.connect(self.cb_render_deadline, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.l_due_date_2.setEnabled)
		QtCore.QMetaObject.connectSlotsByName(Form)
		Form.setTabOrder(self.w_description, self.w_name)
		Form.setTabOrder(self.w_name, self.w_code)
		Form.setTabOrder(self.w_code, self.w_brand)
		Form.setTabOrder(self.w_brand, self.w_campaign)
		Form.setTabOrder(self.w_campaign, self.w_department)
		Form.setTabOrder(self.w_department, self.w_year)
		Form.setTabOrder(self.w_year, self.w_status)
		Form.setTabOrder(self.w_status, self.w_project_type)
		Form.setTabOrder(self.w_project_type, self.w_technique)
		Form.setTabOrder(self.w_technique, self.w_ik_cost)
		Form.setTabOrder(self.w_ik_cost, self.w_fps)
		Form.setTabOrder(self.w_fps, self.w_resolution)
		Form.setTabOrder(self.w_resolution, self.w_length)
		Form.setTabOrder(self.w_length, self.w_start_dateX)
		Form.setTabOrder(self.w_start_dateX, self.w_due_dateX)
		Form.setTabOrder(self.w_due_dateX, self.w_render_deadline)
		Form.setTabOrder(self.w_render_deadline, self.w_id)
		Form.setTabOrder(self.w_id, self.w_fm)
		Form.setTabOrder(self.w_fm, self.w_tb)
		Form.setTabOrder(self.w_tb, self.w_path_root)
		Form.setTabOrder(self.w_path_root, self.w_path_unc)
		Form.setTabOrder(self.w_path_unc, self.tabWidget)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.thumbnailButton.setWhatsThis(_translate("Form", "responsiveLayout=True", None))
		self.label_3.setText(_translate("Form", "Description", None))
		self.l_name.setText(_translate("Form", "Name", None))
		self.w_name.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.l_code.setText(_translate("Form", "Code", None))
		self.w_code.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.l_product.setText(_translate("Form", "Brand", None))
		self.w_brand.setText(_translate("Form", "aewrqf", None))
		self.l_campaign.setText(_translate("Form", "Campaign", None))
		self.l_year.setText(_translate("Form", "Year", None))
		self.w_year.setItemText(1, _translate("Form", "2023", None))
		self.w_year.setItemText(2, _translate("Form", "2022", None))
		self.w_year.setItemText(3, _translate("Form", "2021", None))
		self.w_year.setItemText(4, _translate("Form", "2020", None))
		self.l_department.setText(_translate("Form", "Department", None))
		self.l_status.setText(_translate("Form", "Status", None))
		self.w_status.setItemText(1, _translate("Form", "Pitch", None))
		self.w_status.setItemText(2, _translate("Form", "Active", None))
		self.w_status.setItemText(3, _translate("Form", "On Hold", None))
		self.w_status.setItemText(4, _translate("Form", "Done", None))
		self.w_status.setItemText(5, _translate("Form", "Cleanup", None))
		self.w_status.setItemText(6, _translate("Form", "Ready to Archive", None))
		self.w_status.setItemText(7, _translate("Form", "Archive", None))
		self.w_status.setItemText(8, _translate("Form", "Test", None))
		self.l_project_type.setText(_translate("Form", "Project Type", None))
		self.l_techniqueLabel.setText(_translate("Form", "Technique", None))
		self.ikCostLabel.setText(_translate("Form", "Ik Cost", None))
		self.groupBox_3.setTitle(_translate("Form", "Editorial", None))
		self.l_fps_2.setText(_translate("Form", "FPS", None))
		self.w_fps.setItemText(0, _translate("Form", "24", None))
		self.w_fps.setItemText(1, _translate("Form", "25", None))
		self.w_fps.setItemText(2, _translate("Form", "30", None))
		self.l_resolution_2.setText(_translate("Form", "Resolution", None))
		self.w_resolution.setItemText(1, _translate("Form", "1280x720", None))
		self.w_resolution.setItemText(2, _translate("Form", "1440x778", None))
		self.w_resolution.setItemText(3, _translate("Form", "1440x811", None))
		self.w_resolution.setItemText(4, _translate("Form", "1920x1080", None))
		self.w_resolution.setItemText(5, _translate("Form", "1998x1080", None))
		self.w_resolution.setItemText(6, _translate("Form", "2048x1152", None))
		self.lengthLabel.setText(_translate("Form", "Length", None))
		self.w_length.setSuffix(_translate("Form", " minutes", None))
		self.dateBox.setTitle(_translate("Form", "Production Dates", None))
		self.l_start_date.setText(_translate("Form", "Start date", None))
		self.w_start_dateX.setDisplayFormat(_translate("Form", "d MMMM, yyyy", None))
		self.l_due_date.setText(_translate("Form", "End Date", None))
		self.w_due_dateX.setDisplayFormat(_translate("Form", "d MMMM, yyyy", None))
		self.l_due_date_2.setText(_translate("Form", "Render Deadline", None))
		self.w_render_deadline.setDisplayFormat(_translate("Form", "d MMMM, yyyy", None))
		self.dbBox.setTitle(_translate("Form", "Database", None))
		self.l_id_2.setText(_translate("Form", "Qshot Id", None))
		self.l_fm_2.setText(_translate("Form", "Qore Id", None))
		self.l_tb.setText(_translate("Form", "24/7 id", None))
		self.groupBox_2.setTitle(_translate("Form", "Paths", None))
		self.rootFolderLabel_7.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.rootFolderLabel_7.setText(_translate("Form", "ProjectDir", None))
		self.w_path_root.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.b_path_rrot1_2.setToolTip(_translate("Form", "Open Folder", None))
		self.b_path_rrot1_2.setStatusTip(_translate("Form", "Open Folder", None))
		self.b_path_rrot2_2.setToolTip(_translate("Form", "Select Folder", None))
		self.b_path_rrot2_2.setStatusTip(_translate("Form", "Select Folder", None))
		self.rootFolderLabel_8.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.rootFolderLabel_8.setText(_translate("Form", "ProjectUNC", None))
		self.w_path_unc.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.b_open_root_6.setToolTip(_translate("Form", "Open Folder", None))
		self.b_open_root_6.setStatusTip(_translate("Form", "Open Folder", None))
		self.b_select_root_6.setToolTip(_translate("Form", "Select Folder", None))
		self.b_select_root_6.setStatusTip(_translate("Form", "Select Folder", None))
		self.tabWidget.setTabText(self.tabWidget.indexOf(self.tab_5), _translate("Form", " Details ", None))

from qshot.entities.project.form.project_form_widgets import DepartmentCombo
from qshot.gui.form.form_widgets import FormComboBox, FormCompletionTextEdit, FormLineEdit, ThumbnailButton
import qshot.gui.ui.icons.qrc

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

