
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
		Form.resize(889, 321)

		self.verticalLayout_7 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_7.setObjectName(_fromUtf8("verticalLayout_7"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.groupBox_2 = QtGui.QGroupBox(Form)
		self.groupBox_2.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.groupBox_2.setTitle(_fromUtf8(""))
		self.groupBox_2.setObjectName(_fromUtf8("groupBox_2"))

		self.verticalLayout = QtGui.QVBoxLayout(self.groupBox_2)
		self.verticalLayout.setContentsMargins(-1, -1, 9, -1)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.formLayout_5 = QtGui.QFormLayout()
		self.formLayout_5.setObjectName(_fromUtf8("formLayout_5"))

		self.productLabel_2 = QtGui.QLabel(self.groupBox_2)
		self.productLabel_2.setMinimumSize(QtCore.QSize(68, 0))
		self.productLabel_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.productLabel_2.setObjectName(_fromUtf8("productLabel_2"))
		self.formLayout_5.setWidget(0, QtGui.QFormLayout.LabelRole, self.productLabel_2)

		self.agencyLabel = QtGui.QLabel(self.groupBox_2)
		self.agencyLabel.setMinimumSize(QtCore.QSize(68, 0))
		self.agencyLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.agencyLabel.setObjectName(_fromUtf8("agencyLabel"))
		self.formLayout_5.setWidget(1, QtGui.QFormLayout.LabelRole, self.agencyLabel)

		self.nameLabel = QtGui.QLabel(self.groupBox_2)
		self.nameLabel.setMinimumSize(QtCore.QSize(68, 0))
		self.nameLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.nameLabel.setObjectName(_fromUtf8("nameLabel"))
		self.formLayout_5.setWidget(2, QtGui.QFormLayout.LabelRole, self.nameLabel)

		self.codeLabel = QtGui.QLabel(self.groupBox_2)
		self.codeLabel.setMinimumSize(QtCore.QSize(68, 0))
		self.codeLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.codeLabel.setObjectName(_fromUtf8("codeLabel"))
		self.formLayout_5.setWidget(3, QtGui.QFormLayout.LabelRole, self.codeLabel)

		self.yearLabel_2 = QtGui.QLabel(self.groupBox_2)
		self.yearLabel_2.setMinimumSize(QtCore.QSize(68, 0))
		self.yearLabel_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.yearLabel_2.setObjectName(_fromUtf8("yearLabel_2"))
		self.formLayout_5.setWidget(4, QtGui.QFormLayout.LabelRole, self.yearLabel_2)

		self.f_client = QtGui.QLineEdit(self.groupBox_2)
		self.f_client.setObjectName(_fromUtf8("f_client"))
		self.formLayout_5.setWidget(0, QtGui.QFormLayout.FieldRole, self.f_client)

		self.f_agency = QtGui.QLineEdit(self.groupBox_2)
		self.f_agency.setText(_fromUtf8(""))
		self.f_agency.setObjectName(_fromUtf8("f_agency"))
		self.formLayout_5.setWidget(1, QtGui.QFormLayout.FieldRole, self.f_agency)

		self.f_name = QtGui.QLineEdit(self.groupBox_2)
		self.f_name.setObjectName(_fromUtf8("f_name"))
		self.formLayout_5.setWidget(2, QtGui.QFormLayout.FieldRole, self.f_name)

		self.f_code = QtGui.QLineEdit(self.groupBox_2)
		self.f_code.setObjectName(_fromUtf8("f_code"))
		self.formLayout_5.setWidget(3, QtGui.QFormLayout.FieldRole, self.f_code)

		self.f_year = QtGui.QComboBox(self.groupBox_2)
		self.f_year.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.f_year.setEditable(False)
		self.f_year.setMaxVisibleItems(20)
		self.f_year.setObjectName(_fromUtf8("f_year"))
		self.f_year.addItem(_fromUtf8(""))
		self.f_year.setItemText(0, _fromUtf8(""))
		self.f_year.addItem(_fromUtf8(""))
		self.f_year.addItem(_fromUtf8(""))
		self.f_year.addItem(_fromUtf8(""))
		self.f_year.addItem(_fromUtf8(""))
		self.f_year.addItem(_fromUtf8(""))
		self.f_year.addItem(_fromUtf8(""))
		self.f_year.addItem(_fromUtf8(""))
		self.f_year.addItem(_fromUtf8(""))
		self.f_year.addItem(_fromUtf8(""))
		self.f_year.addItem(_fromUtf8(""))
		self.f_year.addItem(_fromUtf8(""))
		self.f_year.addItem(_fromUtf8(""))
		self.f_year.addItem(_fromUtf8(""))
		self.f_year.addItem(_fromUtf8(""))
		self.f_year.addItem(_fromUtf8(""))
		self.f_year.addItem(_fromUtf8(""))
		self.f_year.addItem(_fromUtf8(""))
		self.f_year.addItem(_fromUtf8(""))
		self.f_year.addItem(_fromUtf8(""))
		self.f_year.addItem(_fromUtf8(""))
		self.f_year.addItem(_fromUtf8(""))
		self.f_year.addItem(_fromUtf8(""))
		self.f_year.addItem(_fromUtf8(""))
		self.formLayout_5.setWidget(4, QtGui.QFormLayout.FieldRole, self.f_year)
		self.verticalLayout.addLayout(self.formLayout_5)

		self.line_22 = QtGui.QFrame(self.groupBox_2)

		palette = QtGui.QPalette()

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(102, 102, 102))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(102, 102, 102))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(102, 102, 102))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Window, brush)
		self.line_22.setPalette(palette)
		self.line_22.setFrameShape(QtGui.QFrame.HLine)
		self.line_22.setFrameShadow(QtGui.QFrame.Sunken)
		self.line_22.setObjectName(_fromUtf8("line_22"))
		self.verticalLayout.addWidget(self.line_22)

		self.formLayout_3 = QtGui.QFormLayout()
		self.formLayout_3.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_3.setObjectName(_fromUtf8("formLayout_3"))

		self.xlb_12 = QtGui.QLabel(self.groupBox_2)
		self.xlb_12.setMinimumSize(QtCore.QSize(68, 0))
		self.xlb_12.setWhatsThis(_fromUtf8(""))
		self.xlb_12.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_12.setObjectName(_fromUtf8("xlb_12"))
		self.formLayout_3.setWidget(0, QtGui.QFormLayout.LabelRole, self.xlb_12)

		self.f_status = QtGui.QComboBox(self.groupBox_2)
		self.f_status.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.f_status.setWhatsThis(_fromUtf8(""))
		self.f_status.setObjectName(_fromUtf8("f_status"))
		self.f_status.addItem(_fromUtf8(""))
		self.f_status.setItemText(0, _fromUtf8(""))

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/qshot/project/status/pitch.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_status.addItem(icon, _fromUtf8(""))

		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/shotgun/status/icon_ip.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_status.addItem(icon1, _fromUtf8(""))

		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/shotgun/status/icon_hld.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_status.addItem(icon2, _fromUtf8(""))

		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/shotgun/status/icon_fin.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_status.addItem(icon3, _fromUtf8(""))

		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/qshot/project/status/cleanup.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_status.addItem(icon4, _fromUtf8(""))

		icon5 = QtGui.QIcon()
		icon5.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/qshot/project/status/ready_to_archive.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_status.addItem(icon5, _fromUtf8(""))

		icon6 = QtGui.QIcon()
		icon6.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/qshot/project/status/archive.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_status.addItem(icon6, _fromUtf8(""))

		icon7 = QtGui.QIcon()
		icon7.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/icons/bug.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_status.addItem(icon7, _fromUtf8(""))
		self.formLayout_3.setWidget(0, QtGui.QFormLayout.FieldRole, self.f_status)

		self.xlb_4 = QtGui.QLabel(self.groupBox_2)
		self.xlb_4.setMinimumSize(QtCore.QSize(68, 0))
		self.xlb_4.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_4.setObjectName(_fromUtf8("xlb_4"))
		self.formLayout_3.setWidget(1, QtGui.QFormLayout.LabelRole, self.xlb_4)

		self.f_project_type = QtGui.QComboBox(self.groupBox_2)
		self.f_project_type.setMinimumSize(QtCore.QSize(0, 0))
		self.f_project_type.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.f_project_type.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.f_project_type.setMaxVisibleItems(55)
		self.f_project_type.setObjectName(_fromUtf8("f_project_type"))
		self.f_project_type.addItem(_fromUtf8(""))
		self.f_project_type.setItemText(0, _fromUtf8(""))

		icon8 = QtGui.QIcon()
		icon8.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/qshot/project/project_type/commercial.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_project_type.addItem(icon8, _fromUtf8(""))

		icon9 = QtGui.QIcon()
		icon9.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/qshot/project/project_type/design.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_project_type.addItem(icon9, _fromUtf8(""))

		icon10 = QtGui.QIcon()
		icon10.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/qshot/project/project_type/feature_film.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_project_type.addItem(icon10, _fromUtf8(""))

		icon11 = QtGui.QIcon()
		icon11.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/qshot/project/project_type/illustration.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_project_type.addItem(icon11, _fromUtf8(""))

		icon12 = QtGui.QIcon()
		icon12.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/qshot/project/project_type/misc.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_project_type.addItem(icon12, _fromUtf8(""))

		icon13 = QtGui.QIcon()
		icon13.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/qshot/project/project_type/music_video.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_project_type.addItem(icon13, _fromUtf8(""))

		icon14 = QtGui.QIcon()
		icon14.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/qshot/project/project_type/short_film.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_project_type.addItem(icon14, _fromUtf8(""))

		icon15 = QtGui.QIcon()
		icon15.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/qshot/project/project_type/promotion.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_project_type.addItem(icon15, _fromUtf8(""))

		icon16 = QtGui.QIcon()
		icon16.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/qshot/project/project_type/reversioning.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_project_type.addItem(icon16, _fromUtf8(""))

		icon17 = QtGui.QIcon()
		icon17.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/qshot/project/project_type/stills.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_project_type.addItem(icon17, _fromUtf8(""))

		icon18 = QtGui.QIcon()
		icon18.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/qshot/project/project_type/tv_series.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_project_type.addItem(icon18, _fromUtf8(""))

		icon19 = QtGui.QIcon()
		icon19.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/qshot/project/project_type/web_app.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_project_type.addItem(icon19, _fromUtf8(""))
		self.f_project_type.addItem(_fromUtf8(""))
		self.f_project_type.addItem(_fromUtf8(""))
		self.formLayout_3.setWidget(1, QtGui.QFormLayout.FieldRole, self.f_project_type)

		self.xlb_5 = QtGui.QLabel(self.groupBox_2)
		self.xlb_5.setMinimumSize(QtCore.QSize(68, 0))
		self.xlb_5.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_5.setObjectName(_fromUtf8("xlb_5"))
		self.formLayout_3.setWidget(2, QtGui.QFormLayout.LabelRole, self.xlb_5)

		self.f_technique = QtGui.QComboBox(self.groupBox_2)
		self.f_technique.setMinimumSize(QtCore.QSize(0, 0))
		self.f_technique.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.f_technique.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.f_technique.setMaxVisibleItems(55)
		self.f_technique.setObjectName(_fromUtf8("f_technique"))
		self.f_technique.addItem(_fromUtf8(""))
		self.f_technique.setItemText(0, _fromUtf8(""))

		icon20 = QtGui.QIcon()
		icon20.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/qshot/project/technique/3d.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_technique.addItem(icon20, _fromUtf8(""))

		icon21 = QtGui.QIcon()
		icon21.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/qshot/project/technique/2d_digital.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_technique.addItem(icon21, _fromUtf8(""))

		icon22 = QtGui.QIcon()
		icon22.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/qshot/project/technique/2d_hand_drawn.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_technique.addItem(icon22, _fromUtf8(""))

		icon23 = QtGui.QIcon()
		icon23.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/qshot/project/technique/editorial.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_technique.addItem(icon23, _fromUtf8(""))

		icon24 = QtGui.QIcon()
		icon24.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/qshot/project/technique/misc.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_technique.addItem(icon24, _fromUtf8(""))

		icon25 = QtGui.QIcon()
		icon25.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/qshot/project/technique/stop_motion.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_technique.addItem(icon25, _fromUtf8(""))
		self.formLayout_3.setWidget(2, QtGui.QFormLayout.FieldRole, self.f_technique)
		self.verticalLayout.addLayout(self.formLayout_3)

		self.f_pitch = QtGui.QCheckBox(self.groupBox_2)
		self.f_pitch.setTristate(False)
		self.f_pitch.setObjectName(_fromUtf8("f_pitch"))
		self.verticalLayout.addWidget(self.f_pitch)
		self.horizontalLayout_2.addWidget(self.groupBox_2)

		self.verticalLayout_3 = QtGui.QVBoxLayout()
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.groupBox_4 = QtGui.QGroupBox(Form)
		self.groupBox_4.setMinimumSize(QtCore.QSize(0, 0))
		self.groupBox_4.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.groupBox_4.setObjectName(_fromUtf8("groupBox_4"))

		self.verticalLayout_6 = QtGui.QVBoxLayout(self.groupBox_4)
		self.verticalLayout_6.setObjectName(_fromUtf8("verticalLayout_6"))

		self.horizontalLayout_10 = QtGui.QHBoxLayout()
		self.horizontalLayout_10.setObjectName(_fromUtf8("horizontalLayout_10"))

		self.rootFolderLabel = QtGui.QLabel(self.groupBox_4)
		self.rootFolderLabel.setMinimumSize(QtCore.QSize(68, 0))
		self.rootFolderLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.rootFolderLabel.setObjectName(_fromUtf8("rootFolderLabel"))
		self.horizontalLayout_10.addWidget(self.rootFolderLabel)

		self.f_path_root = QtGui.QLineEdit(self.groupBox_4)
		self.f_path_root.setObjectName(_fromUtf8("f_path_root"))
		self.horizontalLayout_10.addWidget(self.f_path_root)

		self.b_open_root = QtGui.QPushButton(self.groupBox_4)
		self.b_open_root.setMaximumSize(QtCore.QSize(16, 16))
		self.b_open_root.setText(_fromUtf8(""))

		icon26 = QtGui.QIcon()
		icon26.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/actions/nounproject_folder_open.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_open_root.setIcon(icon26)
		self.b_open_root.setFlat(True)
		self.b_open_root.setObjectName(_fromUtf8("b_open_root"))
		self.horizontalLayout_10.addWidget(self.b_open_root)

		self.b_select_root = QtGui.QPushButton(self.groupBox_4)
		self.b_select_root.setMaximumSize(QtCore.QSize(16, 16))
		self.b_select_root.setText(_fromUtf8(""))

		icon27 = QtGui.QIcon()
		icon27.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/fileicons/folders/tree.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_select_root.setIcon(icon27)
		self.b_select_root.setFlat(True)
		self.b_select_root.setObjectName(_fromUtf8("b_select_root"))
		self.horizontalLayout_10.addWidget(self.b_select_root)
		self.verticalLayout_6.addLayout(self.horizontalLayout_10)

		self.horizontalLayout_15 = QtGui.QHBoxLayout()
		self.horizontalLayout_15.setObjectName(_fromUtf8("horizontalLayout_15"))

		self.movieLabel = QtGui.QLabel(self.groupBox_4)
		self.movieLabel.setMinimumSize(QtCore.QSize(68, 0))
		self.movieLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.movieLabel.setObjectName(_fromUtf8("movieLabel"))
		self.horizontalLayout_15.addWidget(self.movieLabel)

		self.f_path_movie = QtGui.QLineEdit(self.groupBox_4)
		self.f_path_movie.setObjectName(_fromUtf8("f_path_movie"))
		self.horizontalLayout_15.addWidget(self.f_path_movie)

		self.b_open_movie = QtGui.QPushButton(self.groupBox_4)
		self.b_open_movie.setMaximumSize(QtCore.QSize(16, 16))
		self.b_open_movie.setText(_fromUtf8(""))
		self.b_open_movie.setIcon(icon26)
		self.b_open_movie.setFlat(True)
		self.b_open_movie.setObjectName(_fromUtf8("b_open_movie"))
		self.horizontalLayout_15.addWidget(self.b_open_movie)

		self.b_select_movie = QtGui.QPushButton(self.groupBox_4)
		self.b_select_movie.setMaximumSize(QtCore.QSize(16, 16))
		self.b_select_movie.setText(_fromUtf8(""))
		self.b_select_movie.setIcon(icon27)
		self.b_select_movie.setFlat(True)
		self.b_select_movie.setObjectName(_fromUtf8("b_select_movie"))
		self.horizontalLayout_15.addWidget(self.b_select_movie)
		self.verticalLayout_6.addLayout(self.horizontalLayout_15)

		self.horizontalLayout_20 = QtGui.QHBoxLayout()
		self.horizontalLayout_20.setObjectName(_fromUtf8("horizontalLayout_20"))

		self.onlineLabel_4 = QtGui.QLabel(self.groupBox_4)
		self.onlineLabel_4.setMinimumSize(QtCore.QSize(68, 0))
		self.onlineLabel_4.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.onlineLabel_4.setObjectName(_fromUtf8("onlineLabel_4"))
		self.horizontalLayout_20.addWidget(self.onlineLabel_4)

		self.f_path_offline = QtGui.QLineEdit(self.groupBox_4)
		self.f_path_offline.setObjectName(_fromUtf8("f_path_offline"))
		self.horizontalLayout_20.addWidget(self.f_path_offline)

		self.b_open_offline = QtGui.QPushButton(self.groupBox_4)
		self.b_open_offline.setMaximumSize(QtCore.QSize(16, 16))
		self.b_open_offline.setText(_fromUtf8(""))
		self.b_open_offline.setIcon(icon26)
		self.b_open_offline.setFlat(True)
		self.b_open_offline.setObjectName(_fromUtf8("b_open_offline"))
		self.horizontalLayout_20.addWidget(self.b_open_offline)

		self.b_select_offline = QtGui.QPushButton(self.groupBox_4)
		self.b_select_offline.setMaximumSize(QtCore.QSize(16, 16))
		self.b_select_offline.setText(_fromUtf8(""))
		self.b_select_offline.setIcon(icon27)
		self.b_select_offline.setFlat(True)
		self.b_select_offline.setObjectName(_fromUtf8("b_select_offline"))
		self.horizontalLayout_20.addWidget(self.b_select_offline)
		self.verticalLayout_6.addLayout(self.horizontalLayout_20)

		self.horizontalLayout_14 = QtGui.QHBoxLayout()
		self.horizontalLayout_14.setObjectName(_fromUtf8("horizontalLayout_14"))

		self.onlineLabel = QtGui.QLabel(self.groupBox_4)
		self.onlineLabel.setMinimumSize(QtCore.QSize(68, 0))
		self.onlineLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.onlineLabel.setObjectName(_fromUtf8("onlineLabel"))
		self.horizontalLayout_14.addWidget(self.onlineLabel)

		self.f_path_online = QtGui.QLineEdit(self.groupBox_4)
		self.f_path_online.setObjectName(_fromUtf8("f_path_online"))
		self.horizontalLayout_14.addWidget(self.f_path_online)

		self.b_open_online = QtGui.QPushButton(self.groupBox_4)
		self.b_open_online.setMaximumSize(QtCore.QSize(16, 16))
		self.b_open_online.setText(_fromUtf8(""))
		self.b_open_online.setIcon(icon26)
		self.b_open_online.setFlat(True)
		self.b_open_online.setObjectName(_fromUtf8("b_open_online"))
		self.horizontalLayout_14.addWidget(self.b_open_online)

		self.b_select_online = QtGui.QPushButton(self.groupBox_4)
		self.b_select_online.setMaximumSize(QtCore.QSize(16, 16))
		self.b_select_online.setText(_fromUtf8(""))
		self.b_select_online.setIcon(icon27)
		self.b_select_online.setFlat(True)
		self.b_select_online.setObjectName(_fromUtf8("b_select_online"))
		self.horizontalLayout_14.addWidget(self.b_select_online)
		self.verticalLayout_6.addLayout(self.horizontalLayout_14)

		self.line_24 = QtGui.QFrame(self.groupBox_4)

		palette = QtGui.QPalette()

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(102, 102, 102))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(102, 102, 102))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(102, 102, 102))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(60, 60, 60))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Window, brush)
		self.line_24.setPalette(palette)
		self.line_24.setFrameShape(QtGui.QFrame.HLine)
		self.line_24.setFrameShadow(QtGui.QFrame.Sunken)
		self.line_24.setObjectName(_fromUtf8("line_24"))
		self.verticalLayout_6.addWidget(self.line_24)

		self.verticalLayout_15 = QtGui.QVBoxLayout()
		self.verticalLayout_15.setObjectName(_fromUtf8("verticalLayout_15"))

		self.verticalLayout_16 = QtGui.QVBoxLayout()
		self.verticalLayout_16.setSpacing(0)
		self.verticalLayout_16.setObjectName(_fromUtf8("verticalLayout_16"))

		self.horizontalLayout_17 = QtGui.QHBoxLayout()
		self.horizontalLayout_17.setObjectName(_fromUtf8("horizontalLayout_17"))

		self.label_8 = QtGui.QLabel(self.groupBox_4)
		self.label_8.setMinimumSize(QtCore.QSize(25, 0))
		self.label_8.setObjectName(_fromUtf8("label_8"))
		self.horizontalLayout_17.addWidget(self.label_8)

		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_17.addItem(spacerItem)
		self.verticalLayout_16.addLayout(self.horizontalLayout_17)

		self.f_tag_str = QtGui.QLineEdit(self.groupBox_4)
		self.f_tag_str.setObjectName(_fromUtf8("f_tag_str"))
		self.verticalLayout_16.addWidget(self.f_tag_str)
		self.verticalLayout_15.addLayout(self.verticalLayout_16)

		self.verticalLayout_17 = QtGui.QVBoxLayout()
		self.verticalLayout_17.setSpacing(0)
		self.verticalLayout_17.setObjectName(_fromUtf8("verticalLayout_17"))

		self.horizontalLayout_18 = QtGui.QHBoxLayout()
		self.horizontalLayout_18.setObjectName(_fromUtf8("horizontalLayout_18"))

		self.label_9 = QtGui.QLabel(self.groupBox_4)
		self.label_9.setMinimumSize(QtCore.QSize(25, 0))
		self.label_9.setObjectName(_fromUtf8("label_9"))
		self.horizontalLayout_18.addWidget(self.label_9)

		spacerItem1 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_18.addItem(spacerItem1)
		self.verticalLayout_17.addLayout(self.horizontalLayout_18)

		self.f_description = QtGui.QLineEdit(self.groupBox_4)
		self.f_description.setObjectName(_fromUtf8("f_description"))
		self.verticalLayout_17.addWidget(self.f_description)

		spacerItem2 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_17.addItem(spacerItem2)
		self.verticalLayout_15.addLayout(self.verticalLayout_17)
		self.verticalLayout_6.addLayout(self.verticalLayout_15)
		self.verticalLayout_3.addWidget(self.groupBox_4)
		self.horizontalLayout_2.addLayout(self.verticalLayout_3)

		self.groupBox = QtGui.QGroupBox(Form)
		self.groupBox.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.groupBox.setObjectName(_fromUtf8("groupBox"))

		self.verticalLayout_5 = QtGui.QVBoxLayout(self.groupBox)
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.formLayout = QtGui.QFormLayout()
		self.formLayout.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout.setObjectName(_fromUtf8("formLayout"))

		self.xlb_10 = QtGui.QLabel(self.groupBox)
		self.xlb_10.setMinimumSize(QtCore.QSize(68, 0))
		self.xlb_10.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_10.setObjectName(_fromUtf8("xlb_10"))
		self.formLayout.setWidget(0, QtGui.QFormLayout.LabelRole, self.xlb_10)

		self.f_crew_director = QtGui.QLineEdit(self.groupBox)
		self.f_crew_director.setObjectName(_fromUtf8("f_crew_director"))
		self.formLayout.setWidget(0, QtGui.QFormLayout.FieldRole, self.f_crew_director)

		self.xlb_8 = QtGui.QLabel(self.groupBox)
		self.xlb_8.setMinimumSize(QtCore.QSize(68, 0))
		self.xlb_8.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_8.setObjectName(_fromUtf8("xlb_8"))
		self.formLayout.setWidget(3, QtGui.QFormLayout.LabelRole, self.xlb_8)

		self.f_crew_art_director = QtGui.QLineEdit(self.groupBox)
		self.f_crew_art_director.setObjectName(_fromUtf8("f_crew_art_director"))
		self.formLayout.setWidget(3, QtGui.QFormLayout.FieldRole, self.f_crew_art_director)

		self.productionMngLabel = QtGui.QLabel(self.groupBox)
		self.productionMngLabel.setMinimumSize(QtCore.QSize(68, 0))
		self.productionMngLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.productionMngLabel.setObjectName(_fromUtf8("productionMngLabel"))
		self.formLayout.setWidget(4, QtGui.QFormLayout.LabelRole, self.productionMngLabel)

		self.f_crew_production_manager = QtGui.QLineEdit(self.groupBox)
		self.f_crew_production_manager.setObjectName(_fromUtf8("f_crew_production_manager"))
		self.formLayout.setWidget(4, QtGui.QFormLayout.FieldRole, self.f_crew_production_manager)

		self.producerLabel = QtGui.QLabel(self.groupBox)
		self.producerLabel.setMinimumSize(QtCore.QSize(68, 0))
		self.producerLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.producerLabel.setObjectName(_fromUtf8("producerLabel"))
		self.formLayout.setWidget(1, QtGui.QFormLayout.LabelRole, self.producerLabel)

		self.f_crew_producer = QtGui.QLineEdit(self.groupBox)
		self.f_crew_producer.setObjectName(_fromUtf8("f_crew_producer"))
		self.formLayout.setWidget(1, QtGui.QFormLayout.FieldRole, self.f_crew_producer)

		self.supervisorLabel = QtGui.QLabel(self.groupBox)
		self.supervisorLabel.setMinimumSize(QtCore.QSize(68, 0))
		self.supervisorLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.supervisorLabel.setObjectName(_fromUtf8("supervisorLabel"))
		self.formLayout.setWidget(2, QtGui.QFormLayout.LabelRole, self.supervisorLabel)

		self.f_crew_supervisor = QtGui.QLineEdit(self.groupBox)
		self.f_crew_supervisor.setObjectName(_fromUtf8("f_crew_supervisor"))
		self.formLayout.setWidget(2, QtGui.QFormLayout.FieldRole, self.f_crew_supervisor)
		self.verticalLayout_5.addLayout(self.formLayout)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.verticalLayout_4 = QtGui.QVBoxLayout()
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.label = QtGui.QLabel(self.groupBox)
		self.label.setMinimumSize(QtCore.QSize(68, 0))
		self.label.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label.setObjectName(_fromUtf8("label"))
		self.verticalLayout_4.addWidget(self.label)

		spacerItem3 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_4.addItem(spacerItem3)
		self.horizontalLayout_3.addLayout(self.verticalLayout_4)

		self.f_credits = QtGui.QPlainTextEdit(self.groupBox)
		self.f_credits.setMinimumSize(QtCore.QSize(0, 90))
		self.f_credits.setObjectName(_fromUtf8("f_credits"))
		self.horizontalLayout_3.addWidget(self.f_credits)
		self.verticalLayout_5.addLayout(self.horizontalLayout_3)
		self.horizontalLayout_2.addWidget(self.groupBox)
		self.verticalLayout_7.addLayout(self.horizontalLayout_2)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		spacerItem4 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem4)

		self.button_revert = QtGui.QPushButton(Form)
		self.button_revert.setEnabled(False)
		self.button_revert.setMinimumSize(QtCore.QSize(0, 0))
		self.button_revert.setMaximumSize(QtCore.QSize(64, 16777215))
		self.button_revert.setObjectName(_fromUtf8("button_revert"))
		self.horizontalLayout.addWidget(self.button_revert)

		self.button_save = QtGui.QPushButton(Form)
		self.button_save.setEnabled(False)
		self.button_save.setMinimumSize(QtCore.QSize(0, 0))
		self.button_save.setObjectName(_fromUtf8("button_save"))
		self.horizontalLayout.addWidget(self.button_save)
		self.verticalLayout_7.addLayout(self.horizontalLayout)

		spacerItem5 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_7.addItem(spacerItem5)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.productLabel_2.setText(_translate("Form", "Product", None))
		self.agencyLabel.setText(_translate("Form", "Agency", None))
		self.nameLabel.setText(_translate("Form", "Name", None))
		self.codeLabel.setText(_translate("Form", "Code", None))
		self.yearLabel_2.setText(_translate("Form", "Year", None))
		self.f_name.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.f_code.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.f_year.setItemText(1, _translate("Form", "2015", None))
		self.f_year.setItemText(2, _translate("Form", "2014", None))
		self.f_year.setItemText(3, _translate("Form", "2013", None))
		self.f_year.setItemText(4, _translate("Form", "2012", None))
		self.f_year.setItemText(5, _translate("Form", "2011", None))
		self.f_year.setItemText(6, _translate("Form", "2010", None))
		self.f_year.setItemText(7, _translate("Form", "2009", None))
		self.f_year.setItemText(8, _translate("Form", "2008", None))
		self.f_year.setItemText(9, _translate("Form", "2007", None))
		self.f_year.setItemText(10, _translate("Form", "2006", None))
		self.f_year.setItemText(11, _translate("Form", "2005", None))
		self.f_year.setItemText(12, _translate("Form", "2004", None))
		self.f_year.setItemText(13, _translate("Form", "2003", None))
		self.f_year.setItemText(14, _translate("Form", "2002", None))
		self.f_year.setItemText(15, _translate("Form", "2001", None))
		self.f_year.setItemText(16, _translate("Form", "2000", None))
		self.f_year.setItemText(17, _translate("Form", "1999", None))
		self.f_year.setItemText(18, _translate("Form", "1998", None))
		self.f_year.setItemText(19, _translate("Form", "1997", None))
		self.f_year.setItemText(20, _translate("Form", "1996", None))
		self.f_year.setItemText(21, _translate("Form", "1995", None))
		self.f_year.setItemText(22, _translate("Form", "1994", None))
		self.f_year.setItemText(23, _translate("Form", "1993", None))
		self.xlb_12.setText(_translate("Form", "Status", None))
		self.f_status.setItemText(1, _translate("Form", "Pitch", None))
		self.f_status.setItemText(2, _translate("Form", "Active", None))
		self.f_status.setItemText(3, _translate("Form", "On Hold", None))
		self.f_status.setItemText(4, _translate("Form", "Done", None))
		self.f_status.setItemText(5, _translate("Form", "Cleanup", None))
		self.f_status.setItemText(6, _translate("Form", "Ready to Archive", None))
		self.f_status.setItemText(7, _translate("Form", "Archive", None))
		self.f_status.setItemText(8, _translate("Form", "Test", None))
		self.xlb_4.setText(_translate("Form", "Project Type", None))
		self.f_project_type.setItemText(1, _translate("Form", "Commercial", None))
		self.f_project_type.setItemText(2, _translate("Form", "Design", None))
		self.f_project_type.setItemText(3, _translate("Form", "Feature Film", None))
		self.f_project_type.setItemText(4, _translate("Form", "Illustration", None))
		self.f_project_type.setItemText(5, _translate("Form", "Misc", None))
		self.f_project_type.setItemText(6, _translate("Form", "Music Video", None))
		self.f_project_type.setItemText(7, _translate("Form", "Short Film", None))
		self.f_project_type.setItemText(8, _translate("Form", "Promotion", None))
		self.f_project_type.setItemText(9, _translate("Form", "Reversioning", None))
		self.f_project_type.setItemText(10, _translate("Form", "Stills", None))
		self.f_project_type.setItemText(11, _translate("Form", "Tv Series", None))
		self.f_project_type.setItemText(12, _translate("Form", "Web/App", None))
		self.f_project_type.setItemText(13, _translate("Form", "Qvisten", None))
		self.f_project_type.setItemText(14, _translate("Form", "Qore", None))
		self.xlb_5.setText(_translate("Form", "Technique", None))
		self.f_technique.setItemText(1, _translate("Form", "3d", None))
		self.f_technique.setItemText(2, _translate("Form", "2d Digital", None))
		self.f_technique.setItemText(3, _translate("Form", "2d Hand Drawn", None))
		self.f_technique.setItemText(4, _translate("Form", "Editorial", None))
		self.f_technique.setItemText(5, _translate("Form", "Misc", None))
		self.f_technique.setItemText(6, _translate("Form", "Stop Motion", None))
		self.f_pitch.setText(_translate("Form", "Pitch", None))
		self.groupBox_4.setTitle(_translate("Form", "Paths", None))
		self.rootFolderLabel.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.rootFolderLabel.setText(_translate("Form", "Root Folder", None))
		self.f_path_root.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.b_open_root.setToolTip(_translate("Form", "Open Folder", None))
		self.b_open_root.setStatusTip(_translate("Form", "Open Folder", None))
		self.b_select_root.setToolTip(_translate("Form", "Select Folder", None))
		self.b_select_root.setStatusTip(_translate("Form", "Select Folder", None))
		self.movieLabel.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.movieLabel.setText(_translate("Form", "Movie", None))
		self.f_path_movie.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.b_open_movie.setToolTip(_translate("Form", "Open Folder", None))
		self.b_open_movie.setStatusTip(_translate("Form", "Open Folder", None))
		self.b_select_movie.setToolTip(_translate("Form", "Select Folder", None))
		self.b_select_movie.setStatusTip(_translate("Form", "Select Folder", None))
		self.onlineLabel_4.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.onlineLabel_4.setText(_translate("Form", "Offline", None))
		self.f_path_offline.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.b_open_offline.setToolTip(_translate("Form", "Open Folder", None))
		self.b_open_offline.setStatusTip(_translate("Form", "Open Folder", None))
		self.b_select_offline.setToolTip(_translate("Form", "Select Folder", None))
		self.b_select_offline.setStatusTip(_translate("Form", "Select Folder", None))
		self.onlineLabel.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.onlineLabel.setText(_translate("Form", "Online", None))
		self.f_path_online.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.b_open_online.setToolTip(_translate("Form", "Open Folder", None))
		self.b_open_online.setStatusTip(_translate("Form", "Open Folder", None))
		self.b_select_online.setToolTip(_translate("Form", "Select Folder", None))
		self.b_select_online.setStatusTip(_translate("Form", "Select Folder", None))
		self.label_8.setText(_translate("Form", "Tags:", None))
		self.label_9.setText(_translate("Form", "Description", None))
		self.groupBox.setTitle(_translate("Form", "Crew", None))
		self.xlb_10.setText(_translate("Form", "Director", None))
		self.xlb_8.setText(_translate("Form", "Art Director", None))
		self.productionMngLabel.setText(_translate("Form", "Prod Mng", None))
		self.producerLabel.setText(_translate("Form", "Producer", None))
		self.supervisorLabel.setText(_translate("Form", "Supervisor", None))
		self.label.setText(_translate("Form", "Credits", None))
		self.button_revert.setText(_translate("Form", "Revert", None))
		self.button_save.setText(_translate("Form", "Save", None))


if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

