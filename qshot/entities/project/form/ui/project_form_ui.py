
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
		Form.resize(752, 856)

		self.verticalLayout_3 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_3.setMargin(0)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.scrollArea_2 = QtGui.QScrollArea(Form)
		self.scrollArea_2.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.scrollArea_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.scrollArea_2.setFrameShape(QtGui.QFrame.NoFrame)
		self.scrollArea_2.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.scrollArea_2.setWidgetResizable(True)
		self.scrollArea_2.setObjectName(_fromUtf8("scrollArea_2"))

		self.scrollAreaWidgetContents_2 = QtGui.QWidget()
		self.scrollAreaWidgetContents_2.setGeometry(QtCore.QRect(0, 0, 752, 841))
		self.scrollAreaWidgetContents_2.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.scrollAreaWidgetContents_2.setObjectName(_fromUtf8("scrollAreaWidgetContents_2"))

		self.verticalLayout_8 = QtGui.QVBoxLayout(self.scrollAreaWidgetContents_2)
		self.verticalLayout_8.setContentsMargins(0, -1, -1, -1)
		self.verticalLayout_8.setObjectName(_fromUtf8("verticalLayout_8"))

		self.scrollArea_3 = QtGui.QScrollArea(self.scrollAreaWidgetContents_2)
		self.scrollArea_3.setFocusPolicy(QtCore.Qt.NoFocus)
		self.scrollArea_3.setWidgetResizable(True)
		self.scrollArea_3.setObjectName(_fromUtf8("scrollArea_3"))

		self.scrollAreaWidgetContents_3 = QtGui.QWidget()
		self.scrollAreaWidgetContents_3.setGeometry(QtCore.QRect(0, 0, 741, 821))
		self.scrollAreaWidgetContents_3.setObjectName(_fromUtf8("scrollAreaWidgetContents_3"))

		self.verticalLayout_5 = QtGui.QVBoxLayout(self.scrollAreaWidgetContents_3)
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.box_notes = QtGui.QFrame(self.scrollAreaWidgetContents_3)
		self.box_notes.setMinimumSize(QtCore.QSize(300, 0))
		self.box_notes.setMaximumSize(QtCore.QSize(16777215, 206))
		self.box_notes.setStyleSheet(_fromUtf8(""))
		self.box_notes.setFrameShape(QtGui.QFrame.StyledPanel)
		self.box_notes.setFrameShadow(QtGui.QFrame.Plain)
		self.box_notes.setObjectName(_fromUtf8("box_notes"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout(self.box_notes)
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.verticalLayout_4 = QtGui.QVBoxLayout()
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.thumbnailButton = ThumbnailButton(self.box_notes)
		self.thumbnailButton.setMaximumSize(QtCore.QSize(290, 163))
		self.thumbnailButton.setText(_fromUtf8(""))

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap("S:/pipeline/qshot_storage2/placeholders/IndianHeadTestPattern16x9.png"))
		self.thumbnailButton.setIcon(icon)
		self.thumbnailButton.setIconSize(QtCore.QSize(290, 163))
		self.thumbnailButton.setFlat(False)
		self.thumbnailButton.setObjectName(_fromUtf8("thumbnailButton"))
		self.verticalLayout_4.addWidget(self.thumbnailButton)

		spacerItem = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_4.addItem(spacerItem)
		self.horizontalLayout_2.addLayout(self.verticalLayout_4)

		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.formLayout_5 = QtGui.QFormLayout()
		self.formLayout_5.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_5.setObjectName(_fromUtf8("formLayout_5"))

		self.productLabel_2 = QtGui.QLabel(self.box_notes)
		self.productLabel_2.setMinimumSize(QtCore.QSize(68, 0))
		self.productLabel_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.productLabel_2.setObjectName(_fromUtf8("productLabel_2"))
		self.formLayout_5.setWidget(0, QtGui.QFormLayout.LabelRole, self.productLabel_2)

		self.w_client = FormLineEdit(self.box_notes)
		self.w_client.setObjectName(_fromUtf8("w_client"))
		self.formLayout_5.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_client)

		self.agencyLabel = QtGui.QLabel(self.box_notes)
		self.agencyLabel.setMinimumSize(QtCore.QSize(68, 0))
		self.agencyLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.agencyLabel.setObjectName(_fromUtf8("agencyLabel"))
		self.formLayout_5.setWidget(1, QtGui.QFormLayout.LabelRole, self.agencyLabel)

		self.w_agency = FormLineEdit(self.box_notes)
		self.w_agency.setText(_fromUtf8(""))
		self.w_agency.setObjectName(_fromUtf8("w_agency"))
		self.formLayout_5.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_agency)

		self.nameLabel = QtGui.QLabel(self.box_notes)
		self.nameLabel.setMinimumSize(QtCore.QSize(68, 0))
		self.nameLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.nameLabel.setObjectName(_fromUtf8("nameLabel"))
		self.formLayout_5.setWidget(2, QtGui.QFormLayout.LabelRole, self.nameLabel)

		self.w_name = FormLineEdit(self.box_notes)
		self.w_name.setObjectName(_fromUtf8("w_name"))
		self.formLayout_5.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_name)

		self.codeLabel = QtGui.QLabel(self.box_notes)
		self.codeLabel.setMinimumSize(QtCore.QSize(68, 0))
		self.codeLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.codeLabel.setObjectName(_fromUtf8("codeLabel"))
		self.formLayout_5.setWidget(3, QtGui.QFormLayout.LabelRole, self.codeLabel)

		self.w_code = FormLineEdit(self.box_notes)
		self.w_code.setObjectName(_fromUtf8("w_code"))
		self.formLayout_5.setWidget(3, QtGui.QFormLayout.FieldRole, self.w_code)

		self.yearLabel_2 = QtGui.QLabel(self.box_notes)
		self.yearLabel_2.setMinimumSize(QtCore.QSize(68, 0))
		self.yearLabel_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.yearLabel_2.setObjectName(_fromUtf8("yearLabel_2"))
		self.formLayout_5.setWidget(4, QtGui.QFormLayout.LabelRole, self.yearLabel_2)

		self.f_year = FormComboBox(self.box_notes)
		self.f_year.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.f_year.setEditable(False)
		self.f_year.setMaxVisibleItems(30)
		self.f_year.setObjectName(_fromUtf8("f_year"))
		self.formLayout_5.setWidget(4, QtGui.QFormLayout.FieldRole, self.f_year)
		self.verticalLayout_2.addLayout(self.formLayout_5)

		self.formLayout_3 = QtGui.QFormLayout()
		self.formLayout_3.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_3.setObjectName(_fromUtf8("formLayout_3"))

		self.xlb_12 = QtGui.QLabel(self.box_notes)
		self.xlb_12.setMinimumSize(QtCore.QSize(68, 0))
		self.xlb_12.setWhatsThis(_fromUtf8(""))
		self.xlb_12.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_12.setObjectName(_fromUtf8("xlb_12"))
		self.formLayout_3.setWidget(0, QtGui.QFormLayout.LabelRole, self.xlb_12)

		self.w_status = FormComboBox(self.box_notes)
		self.w_status.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.w_status.setWhatsThis(_fromUtf8(""))
		self.w_status.setObjectName(_fromUtf8("w_status"))
		self.w_status.addItem(_fromUtf8(""))
		self.w_status.setItemText(0, _fromUtf8(""))

		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/status/pitch.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon1, _fromUtf8(""))

		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/QSHOT_DEPLOY-DEV/qshot/icons/shotgun/status/icon_ip.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon2, _fromUtf8(""))

		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/QSHOT_DEPLOY-DEV/qshot/icons/shotgun/status/icon_hld.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon3, _fromUtf8(""))

		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/QSHOT_DEPLOY-DEV/qshot/icons/shotgun/status/icon_fin.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon4, _fromUtf8(""))

		icon5 = QtGui.QIcon()
		icon5.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/status/cleanup.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon5, _fromUtf8(""))

		icon6 = QtGui.QIcon()
		icon6.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/status/ready_to_archive.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon6, _fromUtf8(""))

		icon7 = QtGui.QIcon()
		icon7.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/status/archive.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon7, _fromUtf8(""))

		icon8 = QtGui.QIcon()
		icon8.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/QSHOT_DEPLOY-DEV/qshot/icons/icons/firebug_16.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon8, _fromUtf8(""))
		self.formLayout_3.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_status)

		self.xlb_4 = QtGui.QLabel(self.box_notes)
		self.xlb_4.setMinimumSize(QtCore.QSize(68, 0))
		self.xlb_4.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_4.setObjectName(_fromUtf8("xlb_4"))
		self.formLayout_3.setWidget(1, QtGui.QFormLayout.LabelRole, self.xlb_4)

		self.w_project_type = FormComboBox(self.box_notes)
		self.w_project_type.setMinimumSize(QtCore.QSize(0, 0))
		self.w_project_type.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_project_type.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.w_project_type.setMaxVisibleItems(55)
		self.w_project_type.setObjectName(_fromUtf8("w_project_type"))
		self.w_project_type.addItem(_fromUtf8(""))
		self.w_project_type.setItemText(0, _fromUtf8(""))

		icon9 = QtGui.QIcon()
		icon9.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/project_type/commercial.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon9, _fromUtf8(""))

		icon10 = QtGui.QIcon()
		icon10.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/project_type/design.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon10, _fromUtf8(""))

		icon11 = QtGui.QIcon()
		icon11.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/project_type/feature.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon11, _fromUtf8(""))

		icon12 = QtGui.QIcon()
		icon12.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/project_type/illustration.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon12, _fromUtf8(""))

		icon13 = QtGui.QIcon()
		icon13.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/project_type/misc.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon13, _fromUtf8(""))

		icon14 = QtGui.QIcon()
		icon14.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/project_type/music_video.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon14, _fromUtf8(""))

		icon15 = QtGui.QIcon()
		icon15.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/project_type/short_film.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon15, _fromUtf8(""))

		icon16 = QtGui.QIcon()
		icon16.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/project_type/promotion.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon16, _fromUtf8(""))

		icon17 = QtGui.QIcon()
		icon17.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/project_type/reversioning.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon17, _fromUtf8(""))

		icon18 = QtGui.QIcon()
		icon18.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/project_type/stills.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon18, _fromUtf8(""))

		icon19 = QtGui.QIcon()
		icon19.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/project_type/tv_series.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon19, _fromUtf8(""))

		icon20 = QtGui.QIcon()
		icon20.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/project_type/web_app.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon20, _fromUtf8(""))
		self.formLayout_3.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_project_type)
		self.verticalLayout_2.addLayout(self.formLayout_3)
		self.horizontalLayout_2.addLayout(self.verticalLayout_2)
		self.verticalLayout_5.addWidget(self.box_notes)

		self.tabWidget = QtGui.QTabWidget(self.scrollAreaWidgetContents_3)
		self.tabWidget.setFocusPolicy(QtCore.Qt.NoFocus)
		self.tabWidget.setDocumentMode(True)
		self.tabWidget.setObjectName(_fromUtf8("tabWidget"))

		self.tab_2 = QtGui.QWidget()
		self.tab_2.setObjectName(_fromUtf8("tab_2"))

		self.verticalLayout_20 = QtGui.QVBoxLayout(self.tab_2)
		self.verticalLayout_20.setObjectName(_fromUtf8("verticalLayout_20"))

		self.groupBox_2 = QtGui.QGroupBox(self.tab_2)
		self.groupBox_2.setObjectName(_fromUtf8("groupBox_2"))

		self.verticalLayout_18 = QtGui.QVBoxLayout(self.groupBox_2)
		self.verticalLayout_18.setObjectName(_fromUtf8("verticalLayout_18"))

		self.horizontalLayout_31 = QtGui.QHBoxLayout()
		self.horizontalLayout_31.setObjectName(_fromUtf8("horizontalLayout_31"))

		self.rootFolderLabel_5 = QtGui.QLabel(self.groupBox_2)
		self.rootFolderLabel_5.setMinimumSize(QtCore.QSize(68, 0))
		self.rootFolderLabel_5.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.rootFolderLabel_5.setObjectName(_fromUtf8("rootFolderLabel_5"))
		self.horizontalLayout_31.addWidget(self.rootFolderLabel_5)

		self.w_path_root_2 = FormLineEdit(self.groupBox_2)
		self.w_path_root_2.setObjectName(_fromUtf8("w_path_root_2"))
		self.horizontalLayout_31.addWidget(self.w_path_root_2)

		self.b_open_root_4 = QtGui.QPushButton(self.groupBox_2)
		self.b_open_root_4.setMaximumSize(QtCore.QSize(16, 16))
		self.b_open_root_4.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_open_root_4.setText(_fromUtf8(""))

		icon21 = QtGui.QIcon()
		icon21.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/QSHOT_DEPLOY-DEV/qshot/icons/icons/actions/nounproject_folder_open.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_open_root_4.setIcon(icon21)
		self.b_open_root_4.setFlat(True)
		self.b_open_root_4.setObjectName(_fromUtf8("b_open_root_4"))
		self.horizontalLayout_31.addWidget(self.b_open_root_4)

		self.b_select_root_4 = QtGui.QPushButton(self.groupBox_2)
		self.b_select_root_4.setMaximumSize(QtCore.QSize(16, 16))
		self.b_select_root_4.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_select_root_4.setText(_fromUtf8(""))

		icon22 = QtGui.QIcon()
		icon22.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/QSHOT_DEPLOY-DEV/qshot/icons/fileicons/folders/tree.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_select_root_4.setIcon(icon22)
		self.b_select_root_4.setFlat(True)
		self.b_select_root_4.setObjectName(_fromUtf8("b_select_root_4"))
		self.horizontalLayout_31.addWidget(self.b_select_root_4)
		self.verticalLayout_18.addLayout(self.horizontalLayout_31)

		self.horizontalLayout_32 = QtGui.QHBoxLayout()
		self.horizontalLayout_32.setObjectName(_fromUtf8("horizontalLayout_32"))

		self.rootFolderLabel_6 = QtGui.QLabel(self.groupBox_2)
		self.rootFolderLabel_6.setMinimumSize(QtCore.QSize(68, 0))
		self.rootFolderLabel_6.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.rootFolderLabel_6.setObjectName(_fromUtf8("rootFolderLabel_6"))
		self.horizontalLayout_32.addWidget(self.rootFolderLabel_6)

		self._path_unc_2 = FormLineEdit(self.groupBox_2)
		self._path_unc_2.setObjectName(_fromUtf8("_path_unc_2"))
		self.horizontalLayout_32.addWidget(self._path_unc_2)

		self.b_open_root_5 = QtGui.QPushButton(self.groupBox_2)
		self.b_open_root_5.setMaximumSize(QtCore.QSize(16, 16))
		self.b_open_root_5.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_open_root_5.setText(_fromUtf8(""))
		self.b_open_root_5.setIcon(icon21)
		self.b_open_root_5.setFlat(True)
		self.b_open_root_5.setObjectName(_fromUtf8("b_open_root_5"))
		self.horizontalLayout_32.addWidget(self.b_open_root_5)

		self.b_select_root_5 = QtGui.QPushButton(self.groupBox_2)
		self.b_select_root_5.setMaximumSize(QtCore.QSize(16, 16))
		self.b_select_root_5.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_select_root_5.setText(_fromUtf8(""))
		self.b_select_root_5.setIcon(icon22)
		self.b_select_root_5.setFlat(True)
		self.b_select_root_5.setObjectName(_fromUtf8("b_select_root_5"))
		self.horizontalLayout_32.addWidget(self.b_select_root_5)
		self.verticalLayout_18.addLayout(self.horizontalLayout_32)
		self.verticalLayout_20.addWidget(self.groupBox_2)

		self.horizontalLayout_28 = QtGui.QHBoxLayout()
		self.horizontalLayout_28.setObjectName(_fromUtf8("horizontalLayout_28"))

		self.groupBox_3 = QtGui.QGroupBox(self.tab_2)
		self.groupBox_3.setObjectName(_fromUtf8("groupBox_3"))

		self.verticalLayout_17 = QtGui.QVBoxLayout(self.groupBox_3)
		self.verticalLayout_17.setObjectName(_fromUtf8("verticalLayout_17"))

		self.horizontalLayout_19 = QtGui.QHBoxLayout()
		self.horizontalLayout_19.setObjectName(_fromUtf8("horizontalLayout_19"))

		self.xlb_5 = QtGui.QLabel(self.groupBox_3)
		self.xlb_5.setMinimumSize(QtCore.QSize(68, 0))
		self.xlb_5.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_5.setObjectName(_fromUtf8("xlb_5"))
		self.horizontalLayout_19.addWidget(self.xlb_5)

		self.w_technique = FormComboBox(self.groupBox_3)
		self.w_technique.setMinimumSize(QtCore.QSize(0, 0))
		self.w_technique.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_technique.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.w_technique.setMaxVisibleItems(55)
		self.w_technique.setObjectName(_fromUtf8("w_technique"))
		self.w_technique.addItem(_fromUtf8(""))
		self.w_technique.setItemText(0, _fromUtf8(""))

		icon23 = QtGui.QIcon()
		icon23.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/technique/3d.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_technique.addItem(icon23, _fromUtf8(""))

		icon24 = QtGui.QIcon()
		icon24.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/technique/2d_digital.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_technique.addItem(icon24, _fromUtf8(""))

		icon25 = QtGui.QIcon()
		icon25.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/technique/2d_hand_drawn.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_technique.addItem(icon25, _fromUtf8(""))

		icon26 = QtGui.QIcon()
		icon26.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/technique/editorial.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_technique.addItem(icon26, _fromUtf8(""))

		icon27 = QtGui.QIcon()
		icon27.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/technique/misc.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_technique.addItem(icon27, _fromUtf8(""))

		icon28 = QtGui.QIcon()
		icon28.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/technique/stop_motion2.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_technique.addItem(icon28, _fromUtf8(""))
		self.horizontalLayout_19.addWidget(self.w_technique)
		self.verticalLayout_17.addLayout(self.horizontalLayout_19)

		self.horizontalLayout_21 = QtGui.QHBoxLayout()
		self.horizontalLayout_21.setObjectName(_fromUtf8("horizontalLayout_21"))

		self.xlb_6 = QtGui.QLabel(self.groupBox_3)
		self.xlb_6.setMinimumSize(QtCore.QSize(68, 0))
		self.xlb_6.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_6.setObjectName(_fromUtf8("xlb_6"))
		self.horizontalLayout_21.addWidget(self.xlb_6)

		self.w_technique_2 = FormComboBox(self.groupBox_3)
		self.w_technique_2.setMinimumSize(QtCore.QSize(0, 0))
		self.w_technique_2.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_technique_2.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.w_technique_2.setMaxVisibleItems(55)
		self.w_technique_2.setObjectName(_fromUtf8("w_technique_2"))
		self.w_technique_2.addItem(_fromUtf8(""))
		self.w_technique_2.setItemText(0, _fromUtf8(""))
		self.w_technique_2.addItem(icon23, _fromUtf8(""))
		self.w_technique_2.addItem(icon24, _fromUtf8(""))
		self.w_technique_2.addItem(icon25, _fromUtf8(""))
		self.w_technique_2.addItem(icon26, _fromUtf8(""))
		self.w_technique_2.addItem(icon27, _fromUtf8(""))
		self.w_technique_2.addItem(icon28, _fromUtf8(""))
		self.horizontalLayout_21.addWidget(self.w_technique_2)
		self.verticalLayout_17.addLayout(self.horizontalLayout_21)

		self.horizontalLayout_13 = QtGui.QHBoxLayout()
		self.horizontalLayout_13.setObjectName(_fromUtf8("horizontalLayout_13"))

		self.fPSLabel = QtGui.QLabel(self.groupBox_3)
		self.fPSLabel.setMinimumSize(QtCore.QSize(40, 0))
		self.fPSLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.fPSLabel.setObjectName(_fromUtf8("fPSLabel"))
		self.horizontalLayout_13.addWidget(self.fPSLabel)

		self.w_fps = FormComboBox(self.groupBox_3)
		self.w_fps.setMinimumSize(QtCore.QSize(50, 0))
		self.w_fps.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.w_fps.setObjectName(_fromUtf8("w_fps"))
		self.w_fps.addItem(_fromUtf8(""))
		self.w_fps.addItem(_fromUtf8(""))
		self.w_fps.addItem(_fromUtf8(""))
		self.horizontalLayout_13.addWidget(self.w_fps)
		self.verticalLayout_17.addLayout(self.horizontalLayout_13)
		self.horizontalLayout_28.addWidget(self.groupBox_3)

		self.groupBox = QtGui.QGroupBox(self.tab_2)
		self.groupBox.setObjectName(_fromUtf8("groupBox"))

		self.verticalLayout = QtGui.QVBoxLayout(self.groupBox)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.horizontalLayout_27 = QtGui.QHBoxLayout()
		self.horizontalLayout_27.setObjectName(_fromUtf8("horizontalLayout_27"))

		self.resolutionLabel_5 = QtGui.QLabel(self.groupBox)
		self.resolutionLabel_5.setMinimumSize(QtCore.QSize(53, 0))
		self.resolutionLabel_5.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.resolutionLabel_5.setObjectName(_fromUtf8("resolutionLabel_5"))
		self.horizontalLayout_27.addWidget(self.resolutionLabel_5)

		self.w_resolution_5 = FormComboBox(self.groupBox)
		self.w_resolution_5.setMinimumSize(QtCore.QSize(70, 0))
		self.w_resolution_5.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.w_resolution_5.setEditable(True)
		self.w_resolution_5.setObjectName(_fromUtf8("w_resolution_5"))
		self.w_resolution_5.addItem(_fromUtf8(""))
		self.w_resolution_5.setItemText(0, _fromUtf8(""))
		self.w_resolution_5.addItem(_fromUtf8(""))
		self.w_resolution_5.addItem(_fromUtf8(""))
		self.w_resolution_5.addItem(_fromUtf8(""))
		self.w_resolution_5.addItem(_fromUtf8(""))
		self.w_resolution_5.addItem(_fromUtf8(""))
		self.w_resolution_5.addItem(_fromUtf8(""))
		self.horizontalLayout_27.addWidget(self.w_resolution_5)
		self.verticalLayout.addLayout(self.horizontalLayout_27)

		self.horizontalLayout_15 = QtGui.QHBoxLayout()
		self.horizontalLayout_15.setObjectName(_fromUtf8("horizontalLayout_15"))

		self.resolutionLabel = QtGui.QLabel(self.groupBox)
		self.resolutionLabel.setMinimumSize(QtCore.QSize(53, 0))
		self.resolutionLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.resolutionLabel.setObjectName(_fromUtf8("resolutionLabel"))
		self.horizontalLayout_15.addWidget(self.resolutionLabel)

		self.w_resolution = FormComboBox(self.groupBox)
		self.w_resolution.setMinimumSize(QtCore.QSize(70, 0))
		self.w_resolution.setFocusPolicy(QtCore.Qt.ClickFocus)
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
		self.horizontalLayout_15.addWidget(self.w_resolution)
		self.verticalLayout.addLayout(self.horizontalLayout_15)

		self.horizontalLayout_18 = QtGui.QHBoxLayout()
		self.horizontalLayout_18.setObjectName(_fromUtf8("horizontalLayout_18"))

		self.resolutionLabel_2 = QtGui.QLabel(self.groupBox)
		self.resolutionLabel_2.setMinimumSize(QtCore.QSize(53, 0))
		self.resolutionLabel_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.resolutionLabel_2.setObjectName(_fromUtf8("resolutionLabel_2"))
		self.horizontalLayout_18.addWidget(self.resolutionLabel_2)

		self.w_resolution_2 = FormComboBox(self.groupBox)
		self.w_resolution_2.setMinimumSize(QtCore.QSize(70, 0))
		self.w_resolution_2.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.w_resolution_2.setEditable(True)
		self.w_resolution_2.setObjectName(_fromUtf8("w_resolution_2"))
		self.w_resolution_2.addItem(_fromUtf8(""))
		self.w_resolution_2.setItemText(0, _fromUtf8(""))
		self.w_resolution_2.addItem(_fromUtf8(""))
		self.w_resolution_2.addItem(_fromUtf8(""))
		self.w_resolution_2.addItem(_fromUtf8(""))
		self.w_resolution_2.addItem(_fromUtf8(""))
		self.w_resolution_2.addItem(_fromUtf8(""))
		self.w_resolution_2.addItem(_fromUtf8(""))
		self.horizontalLayout_18.addWidget(self.w_resolution_2)
		self.verticalLayout.addLayout(self.horizontalLayout_18)

		self.horizontalLayout_22 = QtGui.QHBoxLayout()
		self.horizontalLayout_22.setObjectName(_fromUtf8("horizontalLayout_22"))

		self.resolutionLabel_3 = QtGui.QLabel(self.groupBox)
		self.resolutionLabel_3.setMinimumSize(QtCore.QSize(53, 0))
		self.resolutionLabel_3.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.resolutionLabel_3.setObjectName(_fromUtf8("resolutionLabel_3"))
		self.horizontalLayout_22.addWidget(self.resolutionLabel_3)

		self.w_resolution_3 = FormComboBox(self.groupBox)
		self.w_resolution_3.setMinimumSize(QtCore.QSize(70, 0))
		self.w_resolution_3.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.w_resolution_3.setEditable(True)
		self.w_resolution_3.setObjectName(_fromUtf8("w_resolution_3"))
		self.w_resolution_3.addItem(_fromUtf8(""))
		self.w_resolution_3.setItemText(0, _fromUtf8(""))
		self.w_resolution_3.addItem(_fromUtf8(""))
		self.w_resolution_3.addItem(_fromUtf8(""))
		self.w_resolution_3.addItem(_fromUtf8(""))
		self.w_resolution_3.addItem(_fromUtf8(""))
		self.w_resolution_3.addItem(_fromUtf8(""))
		self.w_resolution_3.addItem(_fromUtf8(""))
		self.horizontalLayout_22.addWidget(self.w_resolution_3)
		self.verticalLayout.addLayout(self.horizontalLayout_22)

		self.horizontalLayout_24 = QtGui.QHBoxLayout()
		self.horizontalLayout_24.setObjectName(_fromUtf8("horizontalLayout_24"))

		self.resolutionLabel_4 = QtGui.QLabel(self.groupBox)
		self.resolutionLabel_4.setMinimumSize(QtCore.QSize(53, 0))
		self.resolutionLabel_4.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.resolutionLabel_4.setObjectName(_fromUtf8("resolutionLabel_4"))
		self.horizontalLayout_24.addWidget(self.resolutionLabel_4)

		self.w_resolution_4 = FormComboBox(self.groupBox)
		self.w_resolution_4.setMinimumSize(QtCore.QSize(70, 0))
		self.w_resolution_4.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.w_resolution_4.setEditable(True)
		self.w_resolution_4.setObjectName(_fromUtf8("w_resolution_4"))
		self.w_resolution_4.addItem(_fromUtf8(""))
		self.w_resolution_4.setItemText(0, _fromUtf8(""))
		self.w_resolution_4.addItem(_fromUtf8(""))
		self.w_resolution_4.addItem(_fromUtf8(""))
		self.w_resolution_4.addItem(_fromUtf8(""))
		self.w_resolution_4.addItem(_fromUtf8(""))
		self.w_resolution_4.addItem(_fromUtf8(""))
		self.w_resolution_4.addItem(_fromUtf8(""))
		self.horizontalLayout_24.addWidget(self.w_resolution_4)
		self.verticalLayout.addLayout(self.horizontalLayout_24)
		self.horizontalLayout_28.addWidget(self.groupBox)
		self.verticalLayout_20.addLayout(self.horizontalLayout_28)

		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_20.addItem(spacerItem1)

		icon29 = QtGui.QIcon()
		icon29.addPixmap(QtGui.QPixmap(_fromUtf8(":/misc/very_happy")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.tabWidget.addTab(self.tab_2, icon29, _fromUtf8(""))

		self.tab = QtGui.QWidget()
		self.tab.setObjectName(_fromUtf8("tab"))

		self.verticalLayout_9 = QtGui.QVBoxLayout(self.tab)
		self.verticalLayout_9.setObjectName(_fromUtf8("verticalLayout_9"))

		self.verticalLayout_6 = QtGui.QVBoxLayout()
		self.verticalLayout_6.setObjectName(_fromUtf8("verticalLayout_6"))

		self.label_4 = QtGui.QLabel(self.tab)

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(True)
		font.setWeight(75)
		self.label_4.setFont(font)
		self.label_4.setObjectName(_fromUtf8("label_4"))
		self.verticalLayout_6.addWidget(self.label_4)

		self.w_description_2 = CompletionTextEdit(self.tab)

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("MS Shell Dlg 2"))
		font.setPointSize(9)
		self.w_description_2.setFont(font)
		self.w_description_2.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.w_description_2.setToolTip(_fromUtf8(""))
		self.w_description_2.setStyleSheet(_fromUtf8(""))
		self.w_description_2.setTabChangesFocus(True)
		self.w_description_2.setAcceptRichText(False)
		self.w_description_2.setObjectName(_fromUtf8("w_description_2"))
		self.verticalLayout_6.addWidget(self.w_description_2)
		self.verticalLayout_9.addLayout(self.verticalLayout_6)

		self.verticalLayout_7 = QtGui.QVBoxLayout()
		self.verticalLayout_7.setObjectName(_fromUtf8("verticalLayout_7"))

		self.label_5 = QtGui.QLabel(self.tab)

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(True)
		font.setWeight(75)
		self.label_5.setFont(font)
		self.label_5.setObjectName(_fromUtf8("label_5"))
		self.verticalLayout_7.addWidget(self.label_5)

		self.w_tagstr = ShotformTagEditor(self.tab)
		self.w_tagstr.setMinimumSize(QtCore.QSize(0, 59))
		self.w_tagstr.setMaximumSize(QtCore.QSize(16777215, 87))

		font = QtGui.QFont()
		font.setPointSize(8)
		self.w_tagstr.setFont(font)
		self.w_tagstr.setFocusPolicy(QtCore.Qt.StrongFocus)
		self.w_tagstr.setStyleSheet(_fromUtf8(""))
		self.w_tagstr.setObjectName(_fromUtf8("w_tagstr"))
		self.verticalLayout_7.addWidget(self.w_tagstr)
		self.verticalLayout_9.addLayout(self.verticalLayout_7)

		icon30 = QtGui.QIcon()
		icon30.addPixmap(QtGui.QPixmap(_fromUtf8(":/note/info")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.tabWidget.addTab(self.tab, icon30, _fromUtf8(""))

		self.TaskSteps = QtGui.QWidget()
		self.TaskSteps.setObjectName(_fromUtf8("TaskSteps"))

		self.verticalLayout_11 = QtGui.QVBoxLayout(self.TaskSteps)
		self.verticalLayout_11.setObjectName(_fromUtf8("verticalLayout_11"))

		self.treeWidget = QtGui.QTreeWidget(self.TaskSteps)
		self.treeWidget.setObjectName(_fromUtf8("treeWidget"))

		item_0 = QtGui.QTreeWidgetItem(self.treeWidget)

		item_1 = QtGui.QTreeWidgetItem(item_0)

		icon31 = QtGui.QIcon()
		icon31.addPixmap(QtGui.QPixmap(_fromUtf8(":/step/design")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		item_1.setIcon(0, icon31)

		item_1 = QtGui.QTreeWidgetItem(item_0)

		icon32 = QtGui.QIcon()
		icon32.addPixmap(QtGui.QPixmap(_fromUtf8(":/step/model")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		item_1.setIcon(0, icon32)

		item_0 = QtGui.QTreeWidgetItem(self.treeWidget)

		item_1 = QtGui.QTreeWidgetItem(item_0)

		item_1 = QtGui.QTreeWidgetItem(item_0)

		item_1 = QtGui.QTreeWidgetItem(item_0)

		item_1 = QtGui.QTreeWidgetItem(item_0)

		item_1 = QtGui.QTreeWidgetItem(item_0)

		item_1 = QtGui.QTreeWidgetItem(item_0)

		item_1 = QtGui.QTreeWidgetItem(item_0)

		item_1 = QtGui.QTreeWidgetItem(item_0)

		item_1 = QtGui.QTreeWidgetItem(item_0)

		item_1 = QtGui.QTreeWidgetItem(item_0)
		self.verticalLayout_11.addWidget(self.treeWidget)
		self.tabWidget.addTab(self.TaskSteps, _fromUtf8(""))
		self.verticalLayout_5.addWidget(self.tabWidget)
		self.scrollArea_3.setWidget(self.scrollAreaWidgetContents_3)
		self.verticalLayout_8.addWidget(self.scrollArea_3)
		self.scrollArea_2.setWidget(self.scrollAreaWidgetContents_2)
		self.verticalLayout_3.addWidget(self.scrollArea_2)

		self.frame = QtGui.QFrame(Form)
		self.frame.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.frame.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame.setFrameShadow(QtGui.QFrame.Raised)
		self.frame.setObjectName(_fromUtf8("frame"))

		self.horizontalLayout = QtGui.QHBoxLayout(self.frame)
		self.horizontalLayout.setContentsMargins(0, 0, 0, -1)
		self.horizontalLayout.setSpacing(5)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))
		self.verticalLayout_3.addWidget(self.frame)

		self.retranslateUi(Form)
		self.tabWidget.setCurrentIndex(0)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.productLabel_2.setText(_translate("Form", "Product", None))
		self.agencyLabel.setText(_translate("Form", "Agency", None))
		self.nameLabel.setText(_translate("Form", "Name", None))
		self.w_name.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.codeLabel.setText(_translate("Form", "Code", None))
		self.w_code.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.yearLabel_2.setText(_translate("Form", "Year", None))
		self.xlb_12.setText(_translate("Form", "Status", None))
		self.w_status.setItemText(1, _translate("Form", "Pitch", None))
		self.w_status.setItemText(2, _translate("Form", "Active", None))
		self.w_status.setItemText(3, _translate("Form", "On Hold", None))
		self.w_status.setItemText(4, _translate("Form", "Done", None))
		self.w_status.setItemText(5, _translate("Form", "Cleanup", None))
		self.w_status.setItemText(6, _translate("Form", "Ready to Archive", None))
		self.w_status.setItemText(7, _translate("Form", "Archive", None))
		self.w_status.setItemText(8, _translate("Form", "Test", None))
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
		self.groupBox_2.setTitle(_translate("Form", "Paths", None))
		self.rootFolderLabel_5.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.rootFolderLabel_5.setText(_translate("Form", "ProjectDir", None))
		self.w_path_root_2.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.b_open_root_4.setToolTip(_translate("Form", "Open Folder", None))
		self.b_open_root_4.setStatusTip(_translate("Form", "Open Folder", None))
		self.b_select_root_4.setToolTip(_translate("Form", "Select Folder", None))
		self.b_select_root_4.setStatusTip(_translate("Form", "Select Folder", None))
		self.rootFolderLabel_6.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.rootFolderLabel_6.setText(_translate("Form", "ProjectUNC", None))
		self._path_unc_2.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.b_open_root_5.setToolTip(_translate("Form", "Open Folder", None))
		self.b_open_root_5.setStatusTip(_translate("Form", "Open Folder", None))
		self.b_select_root_5.setToolTip(_translate("Form", "Select Folder", None))
		self.b_select_root_5.setStatusTip(_translate("Form", "Select Folder", None))
		self.groupBox_3.setTitle(_translate("Form", "Production", None))
		self.xlb_5.setText(_translate("Form", "Technique", None))
		self.w_technique.setItemText(1, _translate("Form", "3d", None))
		self.w_technique.setItemText(2, _translate("Form", "2d Digital", None))
		self.w_technique.setItemText(3, _translate("Form", "2d Hand Drawn", None))
		self.w_technique.setItemText(4, _translate("Form", "Editorial", None))
		self.w_technique.setItemText(5, _translate("Form", "Misc", None))
		self.w_technique.setItemText(6, _translate("Form", "Stop Motion", None))
		self.xlb_6.setText(_translate("Form", "Color Space", None))
		self.w_technique_2.setItemText(1, _translate("Form", "3d", None))
		self.w_technique_2.setItemText(2, _translate("Form", "2d Digital", None))
		self.w_technique_2.setItemText(3, _translate("Form", "2d Hand Drawn", None))
		self.w_technique_2.setItemText(4, _translate("Form", "Editorial", None))
		self.w_technique_2.setItemText(5, _translate("Form", "Misc", None))
		self.w_technique_2.setItemText(6, _translate("Form", "Stop Motion", None))
		self.fPSLabel.setText(_translate("Form", "FPS", None))
		self.w_fps.setItemText(0, _translate("Form", "24", None))
		self.w_fps.setItemText(1, _translate("Form", "25", None))
		self.w_fps.setItemText(2, _translate("Form", "30", None))
		self.groupBox.setTitle(_translate("Form", "Resolution", None))
		self.resolutionLabel_5.setText(_translate("Form", "Mov", None))
		self.w_resolution_5.setItemText(1, _translate("Form", "1280x720", None))
		self.w_resolution_5.setItemText(2, _translate("Form", "1440x778", None))
		self.w_resolution_5.setItemText(3, _translate("Form", "1440x811", None))
		self.w_resolution_5.setItemText(4, _translate("Form", "1920x1080", None))
		self.w_resolution_5.setItemText(5, _translate("Form", "1998x1080", None))
		self.w_resolution_5.setItemText(6, _translate("Form", "2048x1152", None))
		self.resolutionLabel.setText(_translate("Form", "Anim", None))
		self.w_resolution.setItemText(1, _translate("Form", "1280x720", None))
		self.w_resolution.setItemText(2, _translate("Form", "1440x778", None))
		self.w_resolution.setItemText(3, _translate("Form", "1440x811", None))
		self.w_resolution.setItemText(4, _translate("Form", "1920x1080", None))
		self.w_resolution.setItemText(5, _translate("Form", "1998x1080", None))
		self.w_resolution.setItemText(6, _translate("Form", "2048x1152", None))
		self.resolutionLabel_2.setText(_translate("Form", "Render", None))
		self.w_resolution_2.setItemText(1, _translate("Form", "1280x720", None))
		self.w_resolution_2.setItemText(2, _translate("Form", "1440x778", None))
		self.w_resolution_2.setItemText(3, _translate("Form", "1440x811", None))
		self.w_resolution_2.setItemText(4, _translate("Form", "1920x1080", None))
		self.w_resolution_2.setItemText(5, _translate("Form", "1998x1080", None))
		self.w_resolution_2.setItemText(6, _translate("Form", "2048x1152", None))
		self.resolutionLabel_3.setText(_translate("Form", "Comp", None))
		self.w_resolution_3.setItemText(1, _translate("Form", "1280x720", None))
		self.w_resolution_3.setItemText(2, _translate("Form", "1440x778", None))
		self.w_resolution_3.setItemText(3, _translate("Form", "1440x811", None))
		self.w_resolution_3.setItemText(4, _translate("Form", "1920x1080", None))
		self.w_resolution_3.setItemText(5, _translate("Form", "1998x1080", None))
		self.w_resolution_3.setItemText(6, _translate("Form", "2048x1152", None))
		self.resolutionLabel_4.setText(_translate("Form", "Final", None))
		self.w_resolution_4.setItemText(1, _translate("Form", "1280x720", None))
		self.w_resolution_4.setItemText(2, _translate("Form", "1440x778", None))
		self.w_resolution_4.setItemText(3, _translate("Form", "1440x811", None))
		self.w_resolution_4.setItemText(4, _translate("Form", "1920x1080", None))
		self.w_resolution_4.setItemText(5, _translate("Form", "1998x1080", None))
		self.w_resolution_4.setItemText(6, _translate("Form", "2048x1152", None))
		self.tabWidget.setTabText(self.tabWidget.indexOf(self.tab_2), _translate("Form", "  Tech  ", None))
		self.label_4.setText(_translate("Form", "Description", None))
		self.w_description_2.setStatusTip(_translate("Form", "Alt+N - This will be converted into Notes - equivalent to ActionPoints in FilmTracker", None))
		self.w_description_2.setHtml(_translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\"><br /></span></p></body></html>", None))
		self.label_5.setText(_translate("Form", "Tags", None))
		self.tabWidget.setTabText(self.tabWidget.indexOf(self.tab), _translate("Form", "  Info  ", None))
		self.treeWidget.headerItem().setText(0, _translate("Form", "A", None))

		__sortingEnabled = self.treeWidget.isSortingEnabled()
		self.treeWidget.setSortingEnabled(False)
		self.treeWidget.topLevelItem(0).setText(0, _translate("Form", "Assets", None))
		self.treeWidget.topLevelItem(0).child(0).setText(0, _translate("Form", "Design", None))
		self.treeWidget.topLevelItem(0).child(1).setText(0, _translate("Form", "Model", None))
		self.treeWidget.topLevelItem(1).setText(0, _translate("Form", "Shots", None))
		self.treeWidget.topLevelItem(1).child(0).setText(0, _translate("Form", "Animatic", None))
		self.treeWidget.topLevelItem(1).child(1).setText(0, _translate("Form", "Previz", None))
		self.treeWidget.topLevelItem(1).child(2).setText(0, _translate("Form", "Layout", None))
		self.treeWidget.topLevelItem(1).child(3).setText(0, _translate("Form", "Block", None))
		self.treeWidget.topLevelItem(1).child(4).setText(0, _translate("Form", "Anim", None))
		self.treeWidget.topLevelItem(1).child(5).setText(0, _translate("Form", "Cache Anim", None))
		self.treeWidget.topLevelItem(1).child(6).setText(0, _translate("Form", "AssetSim", None))
		self.treeWidget.topLevelItem(1).child(7).setText(0, _translate("Form", "Light", None))
		self.treeWidget.topLevelItem(1).child(8).setText(0, _translate("Form", "Render", None))
		self.treeWidget.topLevelItem(1).child(9).setText(0, _translate("Form", "Comp", None))
		self.treeWidget.setSortingEnabled(__sortingEnabled)
		self.tabWidget.setTabText(self.tabWidget.indexOf(self.TaskSteps), _translate("Form", "Task Steps", None))

from qshot.entities.shot.form.shotform_widgets import CompletionTextEdit
from qshot.gui.form.form_widgets import FormComboBox, FormLineEdit, ThumbnailButton
from qshot.gui.widgets.tagEditor import ShotformTagEditor
import qshot.ui.icons.qrc

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

