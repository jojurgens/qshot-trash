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
		Form.resize(801, 864)

		self.horizontalLayout_9 = QtGui.QHBoxLayout(Form)
		self.horizontalLayout_9.setObjectName(_fromUtf8("horizontalLayout_9"))

		self.scrollArea_2 = QtGui.QScrollArea(Form)
		self.scrollArea_2.setWidgetResizable(True)
		self.scrollArea_2.setObjectName(_fromUtf8("scrollArea_2"))

		self.scrollAreaWidgetContents = QtGui.QWidget()
		self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 781, 844))
		self.scrollAreaWidgetContents.setObjectName(_fromUtf8("scrollAreaWidgetContents"))

		self.verticalLayout_7 = QtGui.QVBoxLayout(self.scrollAreaWidgetContents)
		self.verticalLayout_7.setSpacing(15)
		self.verticalLayout_7.setObjectName(_fromUtf8("verticalLayout_7"))

		self.headerWidget = QtGui.QWidget(self.scrollAreaWidgetContents)
		self.headerWidget.setMinimumSize(QtCore.QSize(0, 34))
		self.headerWidget.setMaximumSize(QtCore.QSize(16777215, 19))
		self.headerWidget.setObjectName(_fromUtf8("headerWidget"))

		self.horizontalLayout_8 = QtGui.QHBoxLayout(self.headerWidget)
		self.horizontalLayout_8.setMargin(0)
		self.horizontalLayout_8.setObjectName(_fromUtf8("horizontalLayout_8"))

		self.scrollArea = QtGui.QScrollArea(self.headerWidget)
		self.scrollArea.setMinimumSize(QtCore.QSize(0, 0))
		self.scrollArea.setFrameShape(QtGui.QFrame.NoFrame)
		self.scrollArea.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.scrollArea.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.scrollArea.setWidgetResizable(True)
		self.scrollArea.setObjectName(_fromUtf8("scrollArea"))

		self.scrollAreaWidgetContents_4 = QtGui.QWidget()
		self.scrollAreaWidgetContents_4.setGeometry(QtCore.QRect(0, 0, 601, 37))
		self.scrollAreaWidgetContents_4.setObjectName(_fromUtf8("scrollAreaWidgetContents_4"))

		self.horizontalLayout = QtGui.QHBoxLayout(self.scrollAreaWidgetContents_4)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.titleLabel = QtGui.QLabel(self.scrollAreaWidgetContents_4)
		self.titleLabel.setMaximumSize(QtCore.QSize(16777215, 19))

		font = QtGui.QFont()
		font.setPointSize(12)
		font.setBold(True)
		font.setWeight(75)
		self.titleLabel.setFont(font)
		self.titleLabel.setObjectName(_fromUtf8("titleLabel"))
		self.horizontalLayout.addWidget(self.titleLabel)
		self.scrollArea.setWidget(self.scrollAreaWidgetContents_4)
		self.horizontalLayout_8.addWidget(self.scrollArea)

		self.pushButton = QtGui.QPushButton(self.headerWidget)
		self.pushButton.setEnabled(False)
		self.pushButton.setObjectName(_fromUtf8("pushButton"))
		self.horizontalLayout_8.addWidget(self.pushButton)

		self.pushButton_2 = QtGui.QPushButton(self.headerWidget)
		self.pushButton_2.setEnabled(False)
		self.pushButton_2.setObjectName(_fromUtf8("pushButton_2"))
		self.horizontalLayout_8.addWidget(self.pushButton_2)
		self.pushButton_2.raise_()
		self.scrollArea.raise_()
		self.pushButton.raise_()
		self.verticalLayout_7.addWidget(self.headerWidget)

		self.tabWidget = QtGui.QTabWidget(self.scrollAreaWidgetContents)
		self.tabWidget.setObjectName(_fromUtf8("tabWidget"))

		self.tab = QtGui.QWidget()
		self.tab.setObjectName(_fromUtf8("tab"))

		self.verticalLayout_8 = QtGui.QVBoxLayout(self.tab)
		self.verticalLayout_8.setObjectName(_fromUtf8("verticalLayout_8"))

		self.box1 = QtGui.QFrame(self.tab)
		self.box1.setMinimumSize(QtCore.QSize(0, 260))
		self.box1.setMaximumSize(QtCore.QSize(16777215, 16777215))

		font = QtGui.QFont()
		font.setPointSize(9)
		self.box1.setFont(font)
		self.box1.setStyleSheet(_fromUtf8(""))
		self.box1.setFrameShape(QtGui.QFrame.NoFrame)
		self.box1.setFrameShadow(QtGui.QFrame.Plain)
		self.box1.setObjectName(_fromUtf8("box1"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout(self.box1)
		self.horizontalLayout_2.setContentsMargins(0, 10, 0, -1)
		self.horizontalLayout_2.setSpacing(20)
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.formLayout_5 = QtGui.QFormLayout()
		self.formLayout_5.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_5.setObjectName(_fromUtf8("formLayout_5"))

		self.l_product = QtGui.QLabel(self.box1)
		self.l_product.setMinimumSize(QtCore.QSize(68, 0))
		self.l_product.setFocusPolicy(QtCore.Qt.WheelFocus)
		self.l_product.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_product.setObjectName(_fromUtf8("l_product"))
		self.formLayout_5.setWidget(0, QtGui.QFormLayout.LabelRole, self.l_product)

		self.l_agency = QtGui.QLabel(self.box1)
		self.l_agency.setMinimumSize(QtCore.QSize(68, 0))
		self.l_agency.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_agency.setObjectName(_fromUtf8("l_agency"))
		self.formLayout_5.setWidget(1, QtGui.QFormLayout.LabelRole, self.l_agency)

		self.w_agency = FormLineEdit(self.box1)
		self.w_agency.setMinimumSize(QtCore.QSize(0, 25))

		font = QtGui.QFont()
		font.setPointSize(9)
		self.w_agency.setFont(font)
		self.w_agency.setText(_fromUtf8(""))
		self.w_agency.setObjectName(_fromUtf8("w_agency"))
		self.formLayout_5.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_agency)

		self.l_name = QtGui.QLabel(self.box1)
		self.l_name.setMinimumSize(QtCore.QSize(68, 0))
		self.l_name.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_name.setObjectName(_fromUtf8("l_name"))
		self.formLayout_5.setWidget(2, QtGui.QFormLayout.LabelRole, self.l_name)

		self.w_name = FormLineEdit(self.box1)
		self.w_name.setMinimumSize(QtCore.QSize(0, 25))

		font = QtGui.QFont()
		font.setPointSize(9)
		self.w_name.setFont(font)
		self.w_name.setObjectName(_fromUtf8("w_name"))
		self.formLayout_5.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_name)

		self.l_code = QtGui.QLabel(self.box1)
		self.l_code.setMinimumSize(QtCore.QSize(68, 0))
		self.l_code.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_code.setObjectName(_fromUtf8("l_code"))
		self.formLayout_5.setWidget(3, QtGui.QFormLayout.LabelRole, self.l_code)

		self.w_code = FormLineEdit(self.box1)
		self.w_code.setMinimumSize(QtCore.QSize(0, 25))

		font = QtGui.QFont()
		font.setPointSize(9)
		self.w_code.setFont(font)
		self.w_code.setObjectName(_fromUtf8("w_code"))
		self.formLayout_5.setWidget(3, QtGui.QFormLayout.FieldRole, self.w_code)

		self.l_year = QtGui.QLabel(self.box1)
		self.l_year.setMinimumSize(QtCore.QSize(68, 0))
		self.l_year.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_year.setObjectName(_fromUtf8("l_year"))
		self.formLayout_5.setWidget(4, QtGui.QFormLayout.LabelRole, self.l_year)

		self.w_year = FormComboBox(self.box1)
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
		self.formLayout_5.setWidget(4, QtGui.QFormLayout.FieldRole, self.w_year)

		self.w_client = FormLineEdit(self.box1)
		self.w_client.setMinimumSize(QtCore.QSize(0, 25))

		font = QtGui.QFont()
		font.setPointSize(9)
		self.w_client.setFont(font)
		self.w_client.setObjectName(_fromUtf8("w_client"))
		self.formLayout_5.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_client)
		self.verticalLayout_2.addLayout(self.formLayout_5)

		self.formLayout_3 = QtGui.QFormLayout()
		self.formLayout_3.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_3.setObjectName(_fromUtf8("formLayout_3"))

		self.xlb_12 = QtGui.QLabel(self.box1)
		self.xlb_12.setMinimumSize(QtCore.QSize(68, 0))
		self.xlb_12.setWhatsThis(_fromUtf8(""))
		self.xlb_12.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_12.setObjectName(_fromUtf8("xlb_12"))
		self.formLayout_3.setWidget(0, QtGui.QFormLayout.LabelRole, self.xlb_12)

		self.xlb_4 = QtGui.QLabel(self.box1)
		self.xlb_4.setMinimumSize(QtCore.QSize(68, 0))
		self.xlb_4.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_4.setObjectName(_fromUtf8("xlb_4"))
		self.formLayout_3.setWidget(1, QtGui.QFormLayout.LabelRole, self.xlb_4)

		self.w_project_type = FormComboBox(self.box1)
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

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../../Users/jo/.designer/project_type/commercial.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon, _fromUtf8(""))

		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../../Users/jo/.designer/project_type/design.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon1, _fromUtf8(""))

		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../../Users/jo/.designer/project_type/feature.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon2, _fromUtf8(""))

		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../../Users/jo/.designer/project_type/illustration.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon3, _fromUtf8(""))

		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../../Users/jo/.designer/project_type/misc.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon4, _fromUtf8(""))

		icon5 = QtGui.QIcon()
		icon5.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../../Users/jo/.designer/project_type/music_video.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon5, _fromUtf8(""))

		icon6 = QtGui.QIcon()
		icon6.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../../Users/jo/.designer/project_type/short_film.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon6, _fromUtf8(""))

		icon7 = QtGui.QIcon()
		icon7.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../../Users/jo/.designer/project_type/promotion.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon7, _fromUtf8(""))

		icon8 = QtGui.QIcon()
		icon8.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../../Users/jo/.designer/project_type/reversioning.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon8, _fromUtf8(""))

		icon9 = QtGui.QIcon()
		icon9.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../../Users/jo/.designer/project_type/stills.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon9, _fromUtf8(""))

		icon10 = QtGui.QIcon()
		icon10.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../../Users/jo/.designer/project_type/tv_series.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon10, _fromUtf8(""))

		icon11 = QtGui.QIcon()
		icon11.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../../Users/jo/.designer/project_type/web_app.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon11, _fromUtf8(""))
		self.formLayout_3.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_project_type)

		self.l_techniqueLabel = QtGui.QLabel(self.box1)
		self.l_techniqueLabel.setMinimumSize(QtCore.QSize(68, 0))
		self.l_techniqueLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_techniqueLabel.setObjectName(_fromUtf8("l_techniqueLabel"))
		self.formLayout_3.setWidget(2, QtGui.QFormLayout.LabelRole, self.l_techniqueLabel)

		self.w_technique = FormComboBox(self.box1)
		self.w_technique.setObjectName(_fromUtf8("w_technique"))
		self.formLayout_3.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_technique)

		self.w_status = FormComboBox(self.box1)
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

		icon12 = QtGui.QIcon()
		icon12.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../../Users/jo/.designer/status/pitch.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon12, _fromUtf8(""))

		icon13 = QtGui.QIcon()
		icon13.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/QSHOT_DEPLOY-DEV/qshot/icons/shotgun/status/icon_ip.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon13, _fromUtf8(""))

		icon14 = QtGui.QIcon()
		icon14.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/QSHOT_DEPLOY-DEV/qshot/icons/shotgun/status/icon_hld.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon14, _fromUtf8(""))

		icon15 = QtGui.QIcon()
		icon15.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/QSHOT_DEPLOY-DEV/qshot/icons/shotgun/status/icon_fin.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon15, _fromUtf8(""))

		icon16 = QtGui.QIcon()
		icon16.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../../Users/jo/.designer/status/cleanup.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon16, _fromUtf8(""))

		icon17 = QtGui.QIcon()
		icon17.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../../Users/jo/.designer/status/ready_to_archive.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon17, _fromUtf8(""))

		icon18 = QtGui.QIcon()
		icon18.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../../Users/jo/.designer/status/archive.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon18, _fromUtf8(""))

		icon19 = QtGui.QIcon()
		icon19.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/QSHOT_DEPLOY-DEV/qshot/icons/icons/firebug_16.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon19, _fromUtf8(""))
		self.formLayout_3.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_status)
		self.verticalLayout_2.addLayout(self.formLayout_3)
		self.horizontalLayout_2.addLayout(self.verticalLayout_2)

		self.verticalLayout_4 = QtGui.QVBoxLayout()
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.thumbnailButton = ThumbnailButton(self.box1)
		self.thumbnailButton.setMaximumSize(QtCore.QSize(290, 163))
		self.thumbnailButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.thumbnailButton.setText(_fromUtf8(""))

		icon20 = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap("S:/pipeline/qshot_storage2/placeholders/IndianHeadTestPattern16x9.png"))
		self.thumbnailButton.setIcon(icon20)
		self.thumbnailButton.setIconSize(QtCore.QSize(290, 163))
		self.thumbnailButton.setFlat(False)
		self.thumbnailButton.setObjectName(_fromUtf8("thumbnailButton"))
		self.verticalLayout_4.addWidget(self.thumbnailButton)

		spacerItem = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_4.addItem(spacerItem)
		self.horizontalLayout_2.addLayout(self.verticalLayout_4)
		self.verticalLayout_8.addWidget(self.box1)

		self.groupBox_5 = QtGui.QGroupBox(self.tab)

		font = QtGui.QFont()
		font.setPointSize(9)
		self.groupBox_5.setFont(font)
		self.groupBox_5.setObjectName(_fromUtf8("groupBox_5"))

		self.verticalLayout_19 = QtGui.QVBoxLayout(self.groupBox_5)
		self.verticalLayout_19.setObjectName(_fromUtf8("verticalLayout_19"))

		self.horizontalLayout_33 = QtGui.QHBoxLayout()
		self.horizontalLayout_33.setObjectName(_fromUtf8("horizontalLayout_33"))

		self.rootFolderLabel_7 = QtGui.QLabel(self.groupBox_5)
		self.rootFolderLabel_7.setMinimumSize(QtCore.QSize(68, 0))
		self.rootFolderLabel_7.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.rootFolderLabel_7.setObjectName(_fromUtf8("rootFolderLabel_7"))
		self.horizontalLayout_33.addWidget(self.rootFolderLabel_7)

		self.w_path_root = FormLineEdit(self.groupBox_5)
		self.w_path_root.setMinimumSize(QtCore.QSize(0, 25))

		font = QtGui.QFont()
		font.setPointSize(9)
		self.w_path_root.setFont(font)
		self.w_path_root.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.w_path_root.setObjectName(_fromUtf8("w_path_root"))
		self.horizontalLayout_33.addWidget(self.w_path_root)

		self.b_path_rrot1_2 = QtGui.QPushButton(self.groupBox_5)
		self.b_path_rrot1_2.setMaximumSize(QtCore.QSize(16, 16))
		self.b_path_rrot1_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_path_rrot1_2.setText(_fromUtf8(""))

		icon21 = QtGui.QIcon()
		icon21.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/QSHOT_DEPLOY-DEV/qshot/icons/icons/actions/nounproject_folder_open.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_path_rrot1_2.setIcon(icon21)
		self.b_path_rrot1_2.setFlat(True)
		self.b_path_rrot1_2.setObjectName(_fromUtf8("b_path_rrot1_2"))
		self.horizontalLayout_33.addWidget(self.b_path_rrot1_2)

		self.b_path_rrot2_2 = QtGui.QPushButton(self.groupBox_5)
		self.b_path_rrot2_2.setMaximumSize(QtCore.QSize(16, 16))
		self.b_path_rrot2_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_path_rrot2_2.setText(_fromUtf8(""))

		icon22 = QtGui.QIcon()
		icon22.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/QSHOT_DEPLOY-DEV/qshot/icons/fileicons/folders/tree.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_path_rrot2_2.setIcon(icon22)
		self.b_path_rrot2_2.setFlat(True)
		self.b_path_rrot2_2.setObjectName(_fromUtf8("b_path_rrot2_2"))
		self.horizontalLayout_33.addWidget(self.b_path_rrot2_2)
		self.verticalLayout_19.addLayout(self.horizontalLayout_33)

		self.horizontalLayout_34 = QtGui.QHBoxLayout()
		self.horizontalLayout_34.setObjectName(_fromUtf8("horizontalLayout_34"))

		self.rootFolderLabel_8 = QtGui.QLabel(self.groupBox_5)
		self.rootFolderLabel_8.setMinimumSize(QtCore.QSize(68, 0))
		self.rootFolderLabel_8.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.rootFolderLabel_8.setObjectName(_fromUtf8("rootFolderLabel_8"))
		self.horizontalLayout_34.addWidget(self.rootFolderLabel_8)

		self.w_path_unc = FormLineEdit(self.groupBox_5)
		self.w_path_unc.setMinimumSize(QtCore.QSize(0, 25))

		font = QtGui.QFont()
		font.setPointSize(9)
		self.w_path_unc.setFont(font)
		self.w_path_unc.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.w_path_unc.setObjectName(_fromUtf8("w_path_unc"))
		self.horizontalLayout_34.addWidget(self.w_path_unc)

		self.b_open_root_6 = QtGui.QPushButton(self.groupBox_5)
		self.b_open_root_6.setMaximumSize(QtCore.QSize(16, 16))
		self.b_open_root_6.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_open_root_6.setText(_fromUtf8(""))
		self.b_open_root_6.setIcon(icon21)
		self.b_open_root_6.setFlat(True)
		self.b_open_root_6.setObjectName(_fromUtf8("b_open_root_6"))
		self.horizontalLayout_34.addWidget(self.b_open_root_6)

		self.b_select_root_6 = QtGui.QPushButton(self.groupBox_5)
		self.b_select_root_6.setMaximumSize(QtCore.QSize(16, 16))
		self.b_select_root_6.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_select_root_6.setText(_fromUtf8(""))
		self.b_select_root_6.setIcon(icon22)
		self.b_select_root_6.setFlat(True)
		self.b_select_root_6.setObjectName(_fromUtf8("b_select_root_6"))
		self.horizontalLayout_34.addWidget(self.b_select_root_6)
		self.verticalLayout_19.addLayout(self.horizontalLayout_34)
		self.verticalLayout_8.addWidget(self.groupBox_5)

		self.horizontalLayout_6 = QtGui.QHBoxLayout()
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		self.verticalLayout_3 = QtGui.QVBoxLayout()
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.groupBox = QtGui.QGroupBox(self.tab)
		self.groupBox.setObjectName(_fromUtf8("groupBox"))

		self.verticalLayout = QtGui.QVBoxLayout(self.groupBox)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.l_start_date = QtGui.QLabel(self.groupBox)
		self.l_start_date.setEnabled(False)
		self.l_start_date.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_start_date.setObjectName(_fromUtf8("l_start_date"))
		self.horizontalLayout_3.addWidget(self.l_start_date)

		self.w_start_dateX = QtGui.QDateEdit(self.groupBox)
		self.w_start_dateX.setEnabled(False)
		self.w_start_dateX.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.w_start_dateX.setDate(QtCore.QDate(1940, 4, 9))
		self.w_start_dateX.setObjectName(_fromUtf8("w_start_dateX"))
		self.horizontalLayout_3.addWidget(self.w_start_dateX)

		self.checkBox = QtGui.QCheckBox(self.groupBox)
		self.checkBox.setMaximumSize(QtCore.QSize(14, 16777215))
		self.checkBox.setText(_fromUtf8(""))
		self.checkBox.setObjectName(_fromUtf8("checkBox"))
		self.horizontalLayout_3.addWidget(self.checkBox)
		self.verticalLayout.addLayout(self.horizontalLayout_3)

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.l_due_date = QtGui.QLabel(self.groupBox)
		self.l_due_date.setEnabled(False)
		self.l_due_date.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_due_date.setObjectName(_fromUtf8("l_due_date"))
		self.horizontalLayout_4.addWidget(self.l_due_date)

		self.w_due_dateX = QtGui.QDateEdit(self.groupBox)
		self.w_due_dateX.setEnabled(False)
		self.w_due_dateX.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.w_due_dateX.setDate(QtCore.QDate(1945, 5, 10))
		self.w_due_dateX.setObjectName(_fromUtf8("w_due_dateX"))
		self.horizontalLayout_4.addWidget(self.w_due_dateX)

		self.checkBox_2 = QtGui.QCheckBox(self.groupBox)
		self.checkBox_2.setMaximumSize(QtCore.QSize(14, 16777215))
		self.checkBox_2.setText(_fromUtf8(""))
		self.checkBox_2.setObjectName(_fromUtf8("checkBox_2"))
		self.horizontalLayout_4.addWidget(self.checkBox_2)
		self.verticalLayout.addLayout(self.horizontalLayout_4)
		self.verticalLayout_3.addWidget(self.groupBox)

		self.groupBox_3 = QtGui.QGroupBox(self.tab)

		font = QtGui.QFont()
		font.setPointSize(9)
		self.groupBox_3.setFont(font)
		self.groupBox_3.setObjectName(_fromUtf8("groupBox_3"))

		self.verticalLayout_5 = QtGui.QVBoxLayout(self.groupBox_3)
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.horizontalLayout_13 = QtGui.QHBoxLayout()
		self.horizontalLayout_13.setObjectName(_fromUtf8("horizontalLayout_13"))

		self.l_fps = QtGui.QLabel(self.groupBox_3)
		self.l_fps.setMinimumSize(QtCore.QSize(40, 0))
		self.l_fps.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_fps.setObjectName(_fromUtf8("l_fps"))
		self.horizontalLayout_13.addWidget(self.l_fps)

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
		self.horizontalLayout_13.addWidget(self.w_fps)
		self.verticalLayout_5.addLayout(self.horizontalLayout_13)

		self.horizontalLayout_24 = QtGui.QHBoxLayout()
		self.horizontalLayout_24.setObjectName(_fromUtf8("horizontalLayout_24"))

		self.l_resolution = QtGui.QLabel(self.groupBox_3)
		self.l_resolution.setMinimumSize(QtCore.QSize(53, 0))
		self.l_resolution.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_resolution.setObjectName(_fromUtf8("l_resolution"))
		self.horizontalLayout_24.addWidget(self.l_resolution)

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
		self.horizontalLayout_24.addWidget(self.w_resolution)
		self.verticalLayout_5.addLayout(self.horizontalLayout_24)
		self.verticalLayout_3.addWidget(self.groupBox_3)

		self.groupBox_6 = QtGui.QGroupBox(self.tab)
		self.groupBox_6.setObjectName(_fromUtf8("groupBox_6"))

		self.horizontalLayout_7 = QtGui.QHBoxLayout(self.groupBox_6)
		self.horizontalLayout_7.setObjectName(_fromUtf8("horizontalLayout_7"))

		self.formLayout_4 = QtGui.QFormLayout()
		self.formLayout_4.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_4.setObjectName(_fromUtf8("formLayout_4"))

		self.l_id = QtGui.QLabel(self.groupBox_6)
		self.l_id.setObjectName(_fromUtf8("l_id"))
		self.formLayout_4.setWidget(0, QtGui.QFormLayout.LabelRole, self.l_id)

		self.w_id = FormLineEdit(self.groupBox_6)
		self.w_id.setReadOnly(True)
		self.w_id.setObjectName(_fromUtf8("w_id"))
		self.formLayout_4.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_id)

		self.l_fm = QtGui.QLabel(self.groupBox_6)
		self.l_fm.setObjectName(_fromUtf8("l_fm"))
		self.formLayout_4.setWidget(1, QtGui.QFormLayout.LabelRole, self.l_fm)

		self.w_fm = FormLineEdit(self.groupBox_6)
		self.w_fm.setObjectName(_fromUtf8("w_fm"))
		self.formLayout_4.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_fm)
		self.horizontalLayout_7.addLayout(self.formLayout_4)
		self.verticalLayout_3.addWidget(self.groupBox_6)
		self.horizontalLayout_6.addLayout(self.verticalLayout_3)

		self.groupBox_4 = QtGui.QGroupBox(self.tab)
		self.groupBox_4.setEnabled(False)
		self.groupBox_4.setObjectName(_fromUtf8("groupBox_4"))

		self.horizontalLayout_5 = QtGui.QHBoxLayout(self.groupBox_4)
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.formLayout_2 = QtGui.QFormLayout()
		self.formLayout_2.setObjectName(_fromUtf8("formLayout_2"))

		self.producerLabel = QtGui.QLabel(self.groupBox_4)
		self.producerLabel.setMinimumSize(QtCore.QSize(94, 0))
		self.producerLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.producerLabel.setObjectName(_fromUtf8("producerLabel"))
		self.formLayout_2.setWidget(0, QtGui.QFormLayout.LabelRole, self.producerLabel)

		self.producerComboBox = QtGui.QComboBox(self.groupBox_4)
		self.producerComboBox.setObjectName(_fromUtf8("producerComboBox"))
		self.formLayout_2.setWidget(0, QtGui.QFormLayout.FieldRole, self.producerComboBox)

		self.directorLabel = QtGui.QLabel(self.groupBox_4)
		self.directorLabel.setMinimumSize(QtCore.QSize(94, 0))
		self.directorLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.directorLabel.setObjectName(_fromUtf8("directorLabel"))
		self.formLayout_2.setWidget(1, QtGui.QFormLayout.LabelRole, self.directorLabel)

		self.directorComboBox = QtGui.QComboBox(self.groupBox_4)
		self.directorComboBox.setObjectName(_fromUtf8("directorComboBox"))
		self.formLayout_2.setWidget(1, QtGui.QFormLayout.FieldRole, self.directorComboBox)

		self.lineProducerLabel = QtGui.QLabel(self.groupBox_4)
		self.lineProducerLabel.setMinimumSize(QtCore.QSize(94, 0))
		self.lineProducerLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.lineProducerLabel.setObjectName(_fromUtf8("lineProducerLabel"))
		self.formLayout_2.setWidget(2, QtGui.QFormLayout.LabelRole, self.lineProducerLabel)

		self.lineProducerComboBox = QtGui.QComboBox(self.groupBox_4)
		self.lineProducerComboBox.setObjectName(_fromUtf8("lineProducerComboBox"))
		self.formLayout_2.setWidget(2, QtGui.QFormLayout.FieldRole, self.lineProducerComboBox)

		self.prodManagementLabel = QtGui.QLabel(self.groupBox_4)
		self.prodManagementLabel.setMinimumSize(QtCore.QSize(94, 0))
		self.prodManagementLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.prodManagementLabel.setObjectName(_fromUtf8("prodManagementLabel"))
		self.formLayout_2.setWidget(3, QtGui.QFormLayout.LabelRole, self.prodManagementLabel)

		self.prodManagementComboBox = QtGui.QComboBox(self.groupBox_4)
		self.prodManagementComboBox.setObjectName(_fromUtf8("prodManagementComboBox"))
		self.formLayout_2.setWidget(3, QtGui.QFormLayout.FieldRole, self.prodManagementComboBox)

		self.cGSupeLabel = QtGui.QLabel(self.groupBox_4)
		self.cGSupeLabel.setMinimumSize(QtCore.QSize(94, 0))
		self.cGSupeLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.cGSupeLabel.setObjectName(_fromUtf8("cGSupeLabel"))
		self.formLayout_2.setWidget(4, QtGui.QFormLayout.LabelRole, self.cGSupeLabel)

		self.cGSupeComboBox = QtGui.QComboBox(self.groupBox_4)
		self.cGSupeComboBox.setObjectName(_fromUtf8("cGSupeComboBox"))
		self.formLayout_2.setWidget(4, QtGui.QFormLayout.FieldRole, self.cGSupeComboBox)

		self.assetSupeLabel = QtGui.QLabel(self.groupBox_4)
		self.assetSupeLabel.setMinimumSize(QtCore.QSize(94, 0))
		self.assetSupeLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.assetSupeLabel.setObjectName(_fromUtf8("assetSupeLabel"))
		self.formLayout_2.setWidget(5, QtGui.QFormLayout.LabelRole, self.assetSupeLabel)

		self.assetSupeComboBox = QtGui.QComboBox(self.groupBox_4)
		self.assetSupeComboBox.setObjectName(_fromUtf8("assetSupeComboBox"))
		self.formLayout_2.setWidget(5, QtGui.QFormLayout.FieldRole, self.assetSupeComboBox)

		self.animSupeLabel = QtGui.QLabel(self.groupBox_4)
		self.animSupeLabel.setMinimumSize(QtCore.QSize(94, 0))
		self.animSupeLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.animSupeLabel.setObjectName(_fromUtf8("animSupeLabel"))
		self.formLayout_2.setWidget(6, QtGui.QFormLayout.LabelRole, self.animSupeLabel)

		self.animSupeComboBox = QtGui.QComboBox(self.groupBox_4)
		self.animSupeComboBox.setObjectName(_fromUtf8("animSupeComboBox"))
		self.formLayout_2.setWidget(6, QtGui.QFormLayout.FieldRole, self.animSupeComboBox)

		self.vfxSupeLabel = QtGui.QLabel(self.groupBox_4)
		self.vfxSupeLabel.setMinimumSize(QtCore.QSize(94, 0))
		self.vfxSupeLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.vfxSupeLabel.setObjectName(_fromUtf8("vfxSupeLabel"))
		self.formLayout_2.setWidget(7, QtGui.QFormLayout.LabelRole, self.vfxSupeLabel)

		self.vfxSupeComboBox = QtGui.QComboBox(self.groupBox_4)
		self.vfxSupeComboBox.setObjectName(_fromUtf8("vfxSupeComboBox"))
		self.formLayout_2.setWidget(7, QtGui.QFormLayout.FieldRole, self.vfxSupeComboBox)

		self.lightSupeLabel = QtGui.QLabel(self.groupBox_4)
		self.lightSupeLabel.setMinimumSize(QtCore.QSize(94, 0))
		self.lightSupeLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.lightSupeLabel.setObjectName(_fromUtf8("lightSupeLabel"))
		self.formLayout_2.setWidget(8, QtGui.QFormLayout.LabelRole, self.lightSupeLabel)

		self.lightSupeComboBox = QtGui.QComboBox(self.groupBox_4)
		self.lightSupeComboBox.setObjectName(_fromUtf8("lightSupeComboBox"))
		self.formLayout_2.setWidget(8, QtGui.QFormLayout.FieldRole, self.lightSupeComboBox)

		self.compSupeLabel = QtGui.QLabel(self.groupBox_4)
		self.compSupeLabel.setMinimumSize(QtCore.QSize(94, 0))
		self.compSupeLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.compSupeLabel.setObjectName(_fromUtf8("compSupeLabel"))
		self.formLayout_2.setWidget(9, QtGui.QFormLayout.LabelRole, self.compSupeLabel)

		self.compSupeComboBox = QtGui.QComboBox(self.groupBox_4)
		self.compSupeComboBox.setObjectName(_fromUtf8("compSupeComboBox"))
		self.formLayout_2.setWidget(9, QtGui.QFormLayout.FieldRole, self.compSupeComboBox)
		self.horizontalLayout_5.addLayout(self.formLayout_2)
		self.horizontalLayout_6.addWidget(self.groupBox_4)
		self.verticalLayout_8.addLayout(self.horizontalLayout_6)

		icon23 = QtGui.QIcon()
		icon23.addPixmap(QtGui.QPixmap(_fromUtf8(":/step/xsheet")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.tabWidget.addTab(self.tab, icon23, _fromUtf8(""))
		self.verticalLayout_7.addWidget(self.tabWidget)

		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_7.addItem(spacerItem1)
		self.scrollArea_2.setWidget(self.scrollAreaWidgetContents)
		self.horizontalLayout_9.addWidget(self.scrollArea_2)

		self.retranslateUi(Form)
		self.tabWidget.setCurrentIndex(0)
		QtCore.QObject.connect(self.checkBox, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_start_dateX.setEnabled)
		QtCore.QObject.connect(self.checkBox_2, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_due_dateX.setEnabled)
		QtCore.QObject.connect(self.checkBox_2, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.l_due_date.setEnabled)
		QtCore.QObject.connect(self.checkBox, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.l_start_date.setEnabled)
		QtCore.QMetaObject.connectSlotsByName(Form)
		Form.setTabOrder(self.w_client, self.w_agency)
		Form.setTabOrder(self.w_agency, self.w_name)
		Form.setTabOrder(self.w_name, self.w_code)
		Form.setTabOrder(self.w_code, self.w_year)
		Form.setTabOrder(self.w_year, self.w_status)
		Form.setTabOrder(self.w_status, self.w_project_type)
		Form.setTabOrder(self.w_project_type, self.w_fps)
		Form.setTabOrder(self.w_fps, self.w_resolution)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.titleLabel.setText(_translate("Form", "Mega giga movie, the sequel!!", None))
		self.pushButton.setText(_translate("Form", "Play Movie", None))
		self.pushButton_2.setText(_translate("Form", "Open Folder", None))
		self.l_product.setText(_translate("Form", "Brand", None))
		self.l_agency.setText(_translate("Form", "Agency", None))
		self.l_name.setText(_translate("Form", "Name", None))
		self.w_name.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.l_code.setText(_translate("Form", "Code", None))
		self.w_code.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.l_year.setText(_translate("Form", "Year", None))
		self.w_year.setItemText(1, _translate("Form", "2023", None))
		self.w_year.setItemText(2, _translate("Form", "2022", None))
		self.w_year.setItemText(3, _translate("Form", "2021", None))
		self.w_year.setItemText(4, _translate("Form", "2020", None))
		self.xlb_12.setText(_translate("Form", "Status", None))
		self.xlb_4.setText(_translate("Form", "Project Type", None))
		self.w_project_type.setItemText(1, _translate("Form", "Commercial", None))
		self.w_project_type.setItemText(2, _translate("Form", "Design", None))
		self.w_project_type.setItemText(3, _translate("Form", "Feature Film", None))
		self.w_project_type.setItemText(4, _translate("Form", "Illustration", None))
		self.w_project_type.setItemText(5, _translate("Form", "Misc", None))
		self.w_project_type.setItemText(6, _translate("Form", "Music Video", None))
		self.w_project_type.setItemText(7, _translate("Form", "Short Film", None))
		self.w_project_type.setItemText(8, _translate("Form", "Promotion", None))
		self.w_project_type.setItemText(9, _translate("Form", "Reversioning", None))
		self.w_project_type.setItemText(10, _translate("Form", "Stills", None))
		self.w_project_type.setItemText(11, _translate("Form", "Tv Series", None))
		self.w_project_type.setItemText(12, _translate("Form", "Web/App", None))
		self.l_techniqueLabel.setText(_translate("Form", "Technique", None))
		self.w_status.setItemText(1, _translate("Form", "Pitch", None))
		self.w_status.setItemText(2, _translate("Form", "Active", None))
		self.w_status.setItemText(3, _translate("Form", "On Hold", None))
		self.w_status.setItemText(4, _translate("Form", "Done", None))
		self.w_status.setItemText(5, _translate("Form", "Cleanup", None))
		self.w_status.setItemText(6, _translate("Form", "Ready to Archive", None))
		self.w_status.setItemText(7, _translate("Form", "Archive", None))
		self.w_status.setItemText(8, _translate("Form", "Test", None))
		self.thumbnailButton.setWhatsThis(_translate("Form", "responsiveLayout=True", None))
		self.groupBox_5.setTitle(_translate("Form", "Paths", None))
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
		self.groupBox.setTitle(_translate("Form", "Production Dates", None))
		self.l_start_date.setText(_translate("Form", "Start date", None))
		self.w_start_dateX.setDisplayFormat(_translate("Form", "d MMMM, yyyy", None))
		self.l_due_date.setText(_translate("Form", "End Date", None))
		self.w_due_dateX.setDisplayFormat(_translate("Form", "d MMMM, yyyy", None))
		self.groupBox_3.setTitle(_translate("Form", "Tech", None))
		self.l_fps.setText(_translate("Form", "FPS", None))
		self.w_fps.setItemText(0, _translate("Form", "24", None))
		self.w_fps.setItemText(1, _translate("Form", "25", None))
		self.w_fps.setItemText(2, _translate("Form", "30", None))
		self.l_resolution.setText(_translate("Form", "Resolution", None))
		self.w_resolution.setItemText(1, _translate("Form", "1280x720", None))
		self.w_resolution.setItemText(2, _translate("Form", "1440x778", None))
		self.w_resolution.setItemText(3, _translate("Form", "1440x811", None))
		self.w_resolution.setItemText(4, _translate("Form", "1920x1080", None))
		self.w_resolution.setItemText(5, _translate("Form", "1998x1080", None))
		self.w_resolution.setItemText(6, _translate("Form", "2048x1152", None))
		self.groupBox_6.setTitle(_translate("Form", "Database", None))
		self.l_id.setText(_translate("Form", "Qshot Id", None))
		self.l_fm.setText(_translate("Form", "Qore Id", None))
		self.groupBox_4.setTitle(_translate("Form", "Crew", None))
		self.producerLabel.setText(_translate("Form", "Producer", None))
		self.directorLabel.setText(_translate("Form", "Director", None))
		self.lineProducerLabel.setText(_translate("Form", "Line Producer", None))
		self.prodManagementLabel.setText(_translate("Form", "Prod Management", None))
		self.cGSupeLabel.setText(_translate("Form", "CG Supe", None))
		self.assetSupeLabel.setText(_translate("Form", "Asset Supe", None))
		self.animSupeLabel.setText(_translate("Form", "Anim Supe", None))
		self.vfxSupeLabel.setText(_translate("Form", "Vfx Supe", None))
		self.lightSupeLabel.setText(_translate("Form", "Light Supe", None))
		self.compSupeLabel.setText(_translate("Form", "Comp Supe", None))
		self.tabWidget.setTabText(self.tabWidget.indexOf(self.tab), _translate("Form", " Details ", None))

from qshot.gui.form.form_widgets import FormComboBox, FormLineEdit, ThumbnailButton
import qshot.ui.icons.qrc

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

