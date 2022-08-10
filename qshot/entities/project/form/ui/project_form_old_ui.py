
from qshot import PACKAGE_ROOT
from qshot.qt import QtCore, QtGui
from qshot.qsix import unicode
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
		Form.resize(333, 908)

		self.verticalLayout_3 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.scrollArea_2 = QtGui.QScrollArea(Form)
		self.scrollArea_2.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.scrollArea_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.scrollArea_2.setFrameShape(QtGui.QFrame.NoFrame)
		self.scrollArea_2.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.scrollArea_2.setWidgetResizable(True)
		self.scrollArea_2.setObjectName(_fromUtf8("scrollArea_2"))

		self.scrollAreaWidgetContents_2 = QtGui.QWidget()
		self.scrollAreaWidgetContents_2.setGeometry(QtCore.QRect(0, 0, 315, 852))
		self.scrollAreaWidgetContents_2.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.scrollAreaWidgetContents_2.setObjectName(_fromUtf8("scrollAreaWidgetContents_2"))

		self.verticalLayout_8 = QtGui.QVBoxLayout(self.scrollAreaWidgetContents_2)
		self.verticalLayout_8.setContentsMargins(0, -1, -1, -1)
		self.verticalLayout_8.setObjectName(_fromUtf8("verticalLayout_8"))

		self.titleLabel = QtGui.QLabel(self.scrollAreaWidgetContents_2)
		self.titleLabel.setMaximumSize(QtCore.QSize(16777215, 19))

		font = QtGui.QFont()
		font.setPointSize(12)
		font.setBold(True)
		font.setWeight(75)
		self.titleLabel.setFont(font)
		self.titleLabel.setObjectName(_fromUtf8("titleLabel"))
		self.verticalLayout_8.addWidget(self.titleLabel)

		self.messageBox = QtGui.QWidget(self.scrollAreaWidgetContents_2)
		self.messageBox.setMinimumSize(QtCore.QSize(0, 26))
		self.messageBox.setMaximumSize(QtCore.QSize(16777215, 26))
		self.messageBox.setStyleSheet(_fromUtf8("background-color: rgb(255, 255, 127);"))
		self.messageBox.setObjectName(_fromUtf8("messageBox"))

		self.horizontalLayout_20 = QtGui.QHBoxLayout(self.messageBox)
		self.horizontalLayout_20.setContentsMargins(-1, 0, -1, 0)
		self.horizontalLayout_20.setObjectName(_fromUtf8("horizontalLayout_20"))

		self.messageLabel = QtGui.QLabel(self.messageBox)
		self.messageLabel.setStyleSheet(_fromUtf8("color:black"))
		self.messageLabel.setObjectName(_fromUtf8("messageLabel"))
		self.horizontalLayout_20.addWidget(self.messageLabel)

		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_20.addItem(spacerItem)

		self.undoButton = QtGui.QPushButton(self.messageBox)
		self.undoButton.setMaximumSize(QtCore.QSize(44, 25))
		self.undoButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.undoButton.setStyleSheet(_fromUtf8("color:black"))

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8(PACKAGE_ROOT+"/icons/icons/actions/undo_grey_16.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.undoButton.setIcon(icon)
		self.undoButton.setIconSize(QtCore.QSize(12, 12))
		self.undoButton.setFlat(True)
		self.undoButton.setObjectName(_fromUtf8("undoButton"))
		self.horizontalLayout_20.addWidget(self.undoButton)

		self.hideMessageButton = QtGui.QPushButton(self.messageBox)
		self.hideMessageButton.setMaximumSize(QtCore.QSize(19, 25))
		self.hideMessageButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.hideMessageButton.setStyleSheet(_fromUtf8("color:black"))
		self.hideMessageButton.setFlat(True)
		self.hideMessageButton.setObjectName(_fromUtf8("hideMessageButton"))
		self.horizontalLayout_20.addWidget(self.hideMessageButton)
		self.verticalLayout_8.addWidget(self.messageBox)

		self.scrollArea = QtGui.QScrollArea(self.scrollAreaWidgetContents_2)
		self.scrollArea.setMaximumSize(QtCore.QSize(300, 22))
		self.scrollArea.setFocusPolicy(QtCore.Qt.NoFocus)
		self.scrollArea.setFrameShape(QtGui.QFrame.NoFrame)
		self.scrollArea.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.scrollArea.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.scrollArea.setWidgetResizable(True)
		self.scrollArea.setObjectName(_fromUtf8("scrollArea"))

		self.scrollAreaWidgetContents = QtGui.QWidget()
		self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 300, 22))
		self.scrollAreaWidgetContents.setObjectName(_fromUtf8("scrollAreaWidgetContents"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout(self.scrollAreaWidgetContents)
		self.horizontalLayout_2.setMargin(0)
		self.horizontalLayout_2.setSpacing(0)
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		spacerItem1 = QtGui.QSpacerItem(110, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem1)

		self.title_label = QtGui.QLabel(self.scrollAreaWidgetContents)

		font = QtGui.QFont()
		font.setPointSize(12)
		font.setBold(True)
		font.setWeight(75)
		self.title_label.setFont(font)
		self.title_label.setText(_fromUtf8(""))
		self.title_label.setObjectName(_fromUtf8("title_label"))
		self.horizontalLayout_2.addWidget(self.title_label)

		spacerItem2 = QtGui.QSpacerItem(110, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem2)
		self.title_label.raise_()
		self.scrollArea.setWidget(self.scrollAreaWidgetContents)
		self.verticalLayout_8.addWidget(self.scrollArea)

		self.thumbnailButton = ThumbnailButton(self.scrollAreaWidgetContents_2)
		self.thumbnailButton.setMaximumSize(QtCore.QSize(290, 163))
		self.thumbnailButton.setText(_fromUtf8(""))

		icon1 = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap("S:/pipeline/qshot_storage2/placeholders/IndianHeadTestPattern16x9.png"))
		self.thumbnailButton.setIcon(icon1)
		self.thumbnailButton.setIconSize(QtCore.QSize(290, 163))
		self.thumbnailButton.setFlat(True)
		self.thumbnailButton.setObjectName(_fromUtf8("thumbnailButton"))
		self.verticalLayout_8.addWidget(self.thumbnailButton)

		spacerItem3 = QtGui.QSpacerItem(40, 5, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.verticalLayout_8.addItem(spacerItem3)

		self.groupBox_2 = QtGui.QGroupBox(self.scrollAreaWidgetContents_2)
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

		self.w_client = FormLineEdit(self.groupBox_2)
		self.w_client.setObjectName(_fromUtf8("w_client"))
		self.formLayout_5.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_client)

		self.w_agency = FormLineEdit(self.groupBox_2)
		self.w_agency.setText(_fromUtf8(""))
		self.w_agency.setObjectName(_fromUtf8("w_agency"))
		self.formLayout_5.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_agency)

		self.w_name = FormLineEdit(self.groupBox_2)
		self.w_name.setObjectName(_fromUtf8("w_name"))
		self.formLayout_5.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_name)

		self.w_code = FormLineEdit(self.groupBox_2)
		self.w_code.setObjectName(_fromUtf8("w_code"))
		self.formLayout_5.setWidget(3, QtGui.QFormLayout.FieldRole, self.w_code)

		self.f_year = FormComboBox(self.groupBox_2)
		self.f_year.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.f_year.setEditable(False)
		self.f_year.setMaxVisibleItems(30)
		self.f_year.setObjectName(_fromUtf8("f_year"))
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

		self.w_status = FormComboBox(self.groupBox_2)
		self.w_status.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.w_status.setWhatsThis(_fromUtf8(""))
		self.w_status.setObjectName(_fromUtf8("w_status"))
		self.w_status.addItem(_fromUtf8(""))
		self.w_status.setItemText(0, _fromUtf8(""))

		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/status/pitch.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon2, _fromUtf8(""))

		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/QSHOT_DEPLOY-DEV/qshot/icons/shotgun/status/icon_ip.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon3, _fromUtf8(""))

		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/QSHOT_DEPLOY-DEV/qshot/icons/shotgun/status/icon_hld.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon4, _fromUtf8(""))

		icon5 = QtGui.QIcon()
		icon5.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/QSHOT_DEPLOY-DEV/qshot/icons/shotgun/status/icon_fin.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon5, _fromUtf8(""))

		icon6 = QtGui.QIcon()
		icon6.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/status/cleanup.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon6, _fromUtf8(""))

		icon7 = QtGui.QIcon()
		icon7.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/status/ready_to_archive.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon7, _fromUtf8(""))

		icon8 = QtGui.QIcon()
		icon8.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/status/archive.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon8, _fromUtf8(""))

		icon9 = QtGui.QIcon()
		icon9.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/QSHOT_DEPLOY-DEV/qshot/icons/icons/firebug_16.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_status.addItem(icon9, _fromUtf8(""))
		self.formLayout_3.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_status)

		self.xlb_4 = QtGui.QLabel(self.groupBox_2)
		self.xlb_4.setMinimumSize(QtCore.QSize(68, 0))
		self.xlb_4.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_4.setObjectName(_fromUtf8("xlb_4"))
		self.formLayout_3.setWidget(1, QtGui.QFormLayout.LabelRole, self.xlb_4)

		self.w_project_type = FormComboBox(self.groupBox_2)
		self.w_project_type.setMinimumSize(QtCore.QSize(0, 0))
		self.w_project_type.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_project_type.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.w_project_type.setMaxVisibleItems(55)
		self.w_project_type.setObjectName(_fromUtf8("w_project_type"))
		self.w_project_type.addItem(_fromUtf8(""))
		self.w_project_type.setItemText(0, _fromUtf8(""))

		icon10 = QtGui.QIcon()
		icon10.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/project_type/commercial.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon10, _fromUtf8(""))

		icon11 = QtGui.QIcon()
		icon11.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/project_type/design.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon11, _fromUtf8(""))

		icon12 = QtGui.QIcon()
		icon12.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/project_type/feature.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon12, _fromUtf8(""))

		icon13 = QtGui.QIcon()
		icon13.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/project_type/illustration.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon13, _fromUtf8(""))

		icon14 = QtGui.QIcon()
		icon14.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/project_type/misc.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon14, _fromUtf8(""))

		icon15 = QtGui.QIcon()
		icon15.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/project_type/music_video.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon15, _fromUtf8(""))

		icon16 = QtGui.QIcon()
		icon16.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/project_type/short_film.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon16, _fromUtf8(""))

		icon17 = QtGui.QIcon()
		icon17.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/project_type/promotion.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon17, _fromUtf8(""))

		icon18 = QtGui.QIcon()
		icon18.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/project_type/reversioning.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon18, _fromUtf8(""))

		icon19 = QtGui.QIcon()
		icon19.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/project_type/stills.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon19, _fromUtf8(""))

		icon20 = QtGui.QIcon()
		icon20.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/project_type/tv_series.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon20, _fromUtf8(""))

		icon21 = QtGui.QIcon()
		icon21.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/project_type/web_app.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_project_type.addItem(icon21, _fromUtf8(""))
		self.formLayout_3.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_project_type)

		self.xlb_5 = QtGui.QLabel(self.groupBox_2)
		self.xlb_5.setMinimumSize(QtCore.QSize(68, 0))
		self.xlb_5.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_5.setObjectName(_fromUtf8("xlb_5"))
		self.formLayout_3.setWidget(2, QtGui.QFormLayout.LabelRole, self.xlb_5)

		self.w_technique = FormComboBox(self.groupBox_2)
		self.w_technique.setMinimumSize(QtCore.QSize(0, 0))
		self.w_technique.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_technique.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.w_technique.setMaxVisibleItems(55)
		self.w_technique.setObjectName(_fromUtf8("w_technique"))
		self.w_technique.addItem(_fromUtf8(""))
		self.w_technique.setItemText(0, _fromUtf8(""))

		icon22 = QtGui.QIcon()
		icon22.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/technique/3d.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_technique.addItem(icon22, _fromUtf8(""))

		icon23 = QtGui.QIcon()
		icon23.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/technique/2d_digital.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_technique.addItem(icon23, _fromUtf8(""))

		icon24 = QtGui.QIcon()
		icon24.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/technique/2d_hand_drawn.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_technique.addItem(icon24, _fromUtf8(""))

		icon25 = QtGui.QIcon()
		icon25.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/technique/editorial.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_technique.addItem(icon25, _fromUtf8(""))

		icon26 = QtGui.QIcon()
		icon26.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/technique/misc.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_technique.addItem(icon26, _fromUtf8(""))

		icon27 = QtGui.QIcon()
		icon27.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../Users/jo/.designer/technique/stop_motion2.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.w_technique.addItem(icon27, _fromUtf8(""))
		self.formLayout_3.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_technique)
		self.verticalLayout.addLayout(self.formLayout_3)

		self.verticalLayout_7 = QtGui.QVBoxLayout()
		self.verticalLayout_7.setObjectName(_fromUtf8("verticalLayout_7"))

		self.line_25 = QtGui.QFrame(self.groupBox_2)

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
		self.line_25.setPalette(palette)
		self.line_25.setFrameShape(QtGui.QFrame.HLine)
		self.line_25.setFrameShadow(QtGui.QFrame.Sunken)
		self.line_25.setObjectName(_fromUtf8("line_25"))
		self.verticalLayout_7.addWidget(self.line_25)

		self.horizontalLayout_11 = QtGui.QHBoxLayout()
		self.horizontalLayout_11.setObjectName(_fromUtf8("horizontalLayout_11"))

		self.rootFolderLabel_3 = QtGui.QLabel(self.groupBox_2)
		self.rootFolderLabel_3.setMinimumSize(QtCore.QSize(68, 0))
		self.rootFolderLabel_3.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.rootFolderLabel_3.setObjectName(_fromUtf8("rootFolderLabel_3"))
		self.horizontalLayout_11.addWidget(self.rootFolderLabel_3)

		self.w_path_root = FormLineEdit(self.groupBox_2)
		self.w_path_root.setObjectName(_fromUtf8("w_path_root"))
		self.horizontalLayout_11.addWidget(self.w_path_root)

		self.b_open_root_2 = QtGui.QPushButton(self.groupBox_2)
		self.b_open_root_2.setMaximumSize(QtCore.QSize(16, 16))
		self.b_open_root_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_open_root_2.setText(_fromUtf8(""))

		icon28 = QtGui.QIcon()
		icon28.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/QSHOT_DEPLOY-DEV/qshot/icons/icons/actions/nounproject_folder_open.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_open_root_2.setIcon(icon28)
		self.b_open_root_2.setFlat(True)
		self.b_open_root_2.setObjectName(_fromUtf8("b_open_root_2"))
		self.horizontalLayout_11.addWidget(self.b_open_root_2)

		self.b_select_root_2 = QtGui.QPushButton(self.groupBox_2)
		self.b_select_root_2.setMaximumSize(QtCore.QSize(16, 16))
		self.b_select_root_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_select_root_2.setText(_fromUtf8(""))

		icon29 = QtGui.QIcon()
		icon29.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/QSHOT_DEPLOY-DEV/qshot/icons/fileicons/folders/tree.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_select_root_2.setIcon(icon29)
		self.b_select_root_2.setFlat(True)
		self.b_select_root_2.setObjectName(_fromUtf8("b_select_root_2"))
		self.horizontalLayout_11.addWidget(self.b_select_root_2)
		self.verticalLayout_7.addLayout(self.horizontalLayout_11)

		self.horizontalLayout_7 = QtGui.QHBoxLayout()
		self.horizontalLayout_7.setObjectName(_fromUtf8("horizontalLayout_7"))

		self.rootFolderLabel_4 = QtGui.QLabel(self.groupBox_2)
		self.rootFolderLabel_4.setMinimumSize(QtCore.QSize(68, 0))
		self.rootFolderLabel_4.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.rootFolderLabel_4.setObjectName(_fromUtf8("rootFolderLabel_4"))
		self.horizontalLayout_7.addWidget(self.rootFolderLabel_4)

		self._path_unc = FormLineEdit(self.groupBox_2)
		self._path_unc.setObjectName(_fromUtf8("_path_unc"))
		self.horizontalLayout_7.addWidget(self._path_unc)

		self.b_open_root_3 = QtGui.QPushButton(self.groupBox_2)
		self.b_open_root_3.setMaximumSize(QtCore.QSize(16, 16))
		self.b_open_root_3.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_open_root_3.setText(_fromUtf8(""))
		self.b_open_root_3.setIcon(icon28)
		self.b_open_root_3.setFlat(True)
		self.b_open_root_3.setObjectName(_fromUtf8("b_open_root_3"))
		self.horizontalLayout_7.addWidget(self.b_open_root_3)

		self.b_select_root_3 = QtGui.QPushButton(self.groupBox_2)
		self.b_select_root_3.setMaximumSize(QtCore.QSize(16, 16))
		self.b_select_root_3.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_select_root_3.setText(_fromUtf8(""))
		self.b_select_root_3.setIcon(icon29)
		self.b_select_root_3.setFlat(True)
		self.b_select_root_3.setObjectName(_fromUtf8("b_select_root_3"))
		self.horizontalLayout_7.addWidget(self.b_select_root_3)
		self.verticalLayout_7.addLayout(self.horizontalLayout_7)
		self.verticalLayout.addLayout(self.verticalLayout_7)

		self.line_24 = QtGui.QFrame(self.groupBox_2)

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
		self.verticalLayout.addWidget(self.line_24)

		self.groupBox_dates_2 = QtGui.QGroupBox(self.groupBox_2)
		self.groupBox_dates_2.setEnabled(True)
		self.groupBox_dates_2.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.groupBox_dates_2.setObjectName(_fromUtf8("groupBox_dates_2"))

		self.verticalLayout_4 = QtGui.QVBoxLayout(self.groupBox_dates_2)
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.fPSLabel = QtGui.QLabel(self.groupBox_dates_2)
		self.fPSLabel.setMinimumSize(QtCore.QSize(40, 0))
		self.fPSLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.fPSLabel.setObjectName(_fromUtf8("fPSLabel"))
		self.horizontalLayout_3.addWidget(self.fPSLabel)

		self.w_fps = FormComboBox(self.groupBox_dates_2)
		self.w_fps.setMinimumSize(QtCore.QSize(50, 0))
		self.w_fps.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.w_fps.setObjectName(_fromUtf8("w_fps"))
		self.w_fps.addItem(_fromUtf8(""))
		self.w_fps.addItem(_fromUtf8(""))
		self.w_fps.addItem(_fromUtf8(""))
		self.horizontalLayout_3.addWidget(self.w_fps)

		spacerItem4 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_3.addItem(spacerItem4)

		self.resolutionLabel = QtGui.QLabel(self.groupBox_dates_2)
		self.resolutionLabel.setMinimumSize(QtCore.QSize(53, 0))
		self.resolutionLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.resolutionLabel.setObjectName(_fromUtf8("resolutionLabel"))
		self.horizontalLayout_3.addWidget(self.resolutionLabel)

		self.w_resolution = FormComboBox(self.groupBox_dates_2)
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
		self.horizontalLayout_3.addWidget(self.w_resolution)
		self.verticalLayout_4.addLayout(self.horizontalLayout_3)
		self.verticalLayout.addWidget(self.groupBox_dates_2)

		self.verticalLayout_15 = QtGui.QVBoxLayout()
		self.verticalLayout_15.setObjectName(_fromUtf8("verticalLayout_15"))

		self.verticalLayout_16 = QtGui.QVBoxLayout()
		self.verticalLayout_16.setSpacing(0)
		self.verticalLayout_16.setObjectName(_fromUtf8("verticalLayout_16"))

		self.horizontalLayout_17 = QtGui.QHBoxLayout()
		self.horizontalLayout_17.setObjectName(_fromUtf8("horizontalLayout_17"))

		self.label_8 = QtGui.QLabel(self.groupBox_2)
		self.label_8.setMinimumSize(QtCore.QSize(25, 0))
		self.label_8.setObjectName(_fromUtf8("label_8"))
		self.horizontalLayout_17.addWidget(self.label_8)

		spacerItem5 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_17.addItem(spacerItem5)
		self.verticalLayout_16.addLayout(self.horizontalLayout_17)

		self.w_tag_str = FormLineEdit(self.groupBox_2)
		self.w_tag_str.setObjectName(_fromUtf8("w_tag_str"))
		self.verticalLayout_16.addWidget(self.w_tag_str)
		self.verticalLayout_15.addLayout(self.verticalLayout_16)

		self.verticalLayout_17 = QtGui.QVBoxLayout()
		self.verticalLayout_17.setSpacing(0)
		self.verticalLayout_17.setObjectName(_fromUtf8("verticalLayout_17"))

		self.horizontalLayout_18 = QtGui.QHBoxLayout()
		self.horizontalLayout_18.setObjectName(_fromUtf8("horizontalLayout_18"))

		self.label_9 = QtGui.QLabel(self.groupBox_2)
		self.label_9.setMinimumSize(QtCore.QSize(25, 0))
		self.label_9.setObjectName(_fromUtf8("label_9"))
		self.horizontalLayout_18.addWidget(self.label_9)

		spacerItem6 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_18.addItem(spacerItem6)
		self.verticalLayout_17.addLayout(self.horizontalLayout_18)

		self.w_description = FormLineEdit(self.groupBox_2)
		self.w_description.setObjectName(_fromUtf8("w_description"))
		self.verticalLayout_17.addWidget(self.w_description)
		self.verticalLayout_15.addLayout(self.verticalLayout_17)
		self.verticalLayout.addLayout(self.verticalLayout_15)
		self.verticalLayout_8.addWidget(self.groupBox_2)

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.projectIdLabel = QtGui.QLabel(self.scrollAreaWidgetContents_2)
		self.projectIdLabel.setMinimumSize(QtCore.QSize(68, 0))
		self.projectIdLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.projectIdLabel.setObjectName(_fromUtf8("projectIdLabel"))
		self.horizontalLayout_4.addWidget(self.projectIdLabel)

		self.w_fm = QtGui.QSpinBox(self.scrollAreaWidgetContents_2)
		self.w_fm.setMinimumSize(QtCore.QSize(0, 0))
		self.w_fm.setMinimum(-1)
		self.w_fm.setMaximum(999999999)
		self.w_fm.setObjectName(_fromUtf8("w_fm"))
		self.horizontalLayout_4.addWidget(self.w_fm)

		self.databaseIdLabel = QtGui.QLabel(self.scrollAreaWidgetContents_2)
		self.databaseIdLabel.setEnabled(False)
		self.databaseIdLabel.setMinimumSize(QtCore.QSize(68, 0))
		self.databaseIdLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.databaseIdLabel.setObjectName(_fromUtf8("databaseIdLabel"))
		self.horizontalLayout_4.addWidget(self.databaseIdLabel)

		self.f_id = FormLineEdit(self.scrollAreaWidgetContents_2)
		self.f_id.setEnabled(False)
		self.f_id.setStyleSheet(_fromUtf8("color: rgb(116, 116, 116);"))
		self.f_id.setFrame(False)
		self.f_id.setReadOnly(False)
		self.f_id.setObjectName(_fromUtf8("f_id"))
		self.horizontalLayout_4.addWidget(self.f_id)
		self.verticalLayout_8.addLayout(self.horizontalLayout_4)

		spacerItem7 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.verticalLayout_8.addItem(spacerItem7)

		spacerItem8 = QtGui.QSpacerItem(20, 9, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_8.addItem(spacerItem8)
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

		self.button_duplicate = QtGui.QPushButton(self.frame)
		self.button_duplicate.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.button_duplicate.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_duplicate.setObjectName(_fromUtf8("button_duplicate"))
		self.horizontalLayout.addWidget(self.button_duplicate)

		self.button_new = QtGui.QPushButton(self.frame)
		self.button_new.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.button_new.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_new.setObjectName(_fromUtf8("button_new"))
		self.horizontalLayout.addWidget(self.button_new)

		self.button_revert = QtGui.QPushButton(self.frame)
		self.button_revert.setEnabled(False)
		self.button_revert.setMinimumSize(QtCore.QSize(0, 0))
		self.button_revert.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.button_revert.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_revert.setObjectName(_fromUtf8("button_revert"))
		self.horizontalLayout.addWidget(self.button_revert)

		self.button_save = QtGui.QPushButton(self.frame)
		self.button_save.setEnabled(False)
		self.button_save.setMinimumSize(QtCore.QSize(0, 0))
		self.button_save.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.button_save.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_save.setObjectName(_fromUtf8("button_save"))
		self.horizontalLayout.addWidget(self.button_save)
		self.verticalLayout_3.addWidget(self.frame)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)
		Form.setTabOrder(self.w_client, self.w_agency)
		Form.setTabOrder(self.w_agency, self.w_name)
		Form.setTabOrder(self.w_name, self.w_code)
		Form.setTabOrder(self.w_code, self.w_path_root)
		Form.setTabOrder(self.w_path_root, self._path_unc)
		Form.setTabOrder(self._path_unc, self.w_tag_str)
		Form.setTabOrder(self.w_tag_str, self.w_description)
		Form.setTabOrder(self.w_description, self.w_fm)
		Form.setTabOrder(self.w_fm, self.button_save)
		Form.setTabOrder(self.button_save, self.scrollArea_2)
		Form.setTabOrder(self.scrollArea_2, self.button_duplicate)
		Form.setTabOrder(self.button_duplicate, self.scrollArea)
		Form.setTabOrder(self.scrollArea, self.button_revert)
		Form.setTabOrder(self.button_revert, self.button_new)
		Form.setTabOrder(self.button_new, self.f_id)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.titleLabel.setText(_translate("Form", "Project", None))
		self.messageLabel.setText(_translate("Form", "Message", None))
		self.undoButton.setText(_translate("Form", "Undo", None))
		self.hideMessageButton.setText(_translate("Form", "x", None))
		self.productLabel_2.setText(_translate("Form", "Product", None))
		self.agencyLabel.setText(_translate("Form", "Agency", None))
		self.nameLabel.setText(_translate("Form", "Name", None))
		self.codeLabel.setText(_translate("Form", "Code", None))
		self.yearLabel_2.setText(_translate("Form", "Year", None))
		self.w_name.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.w_code.setWhatsThis(_translate("Form", "single_entity_save", None))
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
		self.xlb_5.setText(_translate("Form", "Technique", None))
		self.w_technique.setItemText(1, _translate("Form", "3d", None))
		self.w_technique.setItemText(2, _translate("Form", "2d Digital", None))
		self.w_technique.setItemText(3, _translate("Form", "2d Hand Drawn", None))
		self.w_technique.setItemText(4, _translate("Form", "Editorial", None))
		self.w_technique.setItemText(5, _translate("Form", "Misc", None))
		self.w_technique.setItemText(6, _translate("Form", "Stop Motion", None))
		self.rootFolderLabel_3.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.rootFolderLabel_3.setText(_translate("Form", "ProjectDir", None))
		self.w_path_root.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.b_open_root_2.setToolTip(_translate("Form", "Open Folder", None))
		self.b_open_root_2.setStatusTip(_translate("Form", "Open Folder", None))
		self.b_select_root_2.setToolTip(_translate("Form", "Select Folder", None))
		self.b_select_root_2.setStatusTip(_translate("Form", "Select Folder", None))
		self.rootFolderLabel_4.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.rootFolderLabel_4.setText(_translate("Form", "ProjectUNC", None))
		self._path_unc.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.b_open_root_3.setToolTip(_translate("Form", "Open Folder", None))
		self.b_open_root_3.setStatusTip(_translate("Form", "Open Folder", None))
		self.b_select_root_3.setToolTip(_translate("Form", "Select Folder", None))
		self.b_select_root_3.setStatusTip(_translate("Form", "Select Folder", None))
		self.groupBox_dates_2.setTitle(_translate("Form", "Technical", None))
		self.fPSLabel.setText(_translate("Form", "FPS", None))
		self.w_fps.setItemText(0, _translate("Form", "24", None))
		self.w_fps.setItemText(1, _translate("Form", "25", None))
		self.w_fps.setItemText(2, _translate("Form", "30", None))
		self.resolutionLabel.setText(_translate("Form", "Resolution", None))
		self.w_resolution.setItemText(1, _translate("Form", "1280x720", None))
		self.w_resolution.setItemText(2, _translate("Form", "1440x778", None))
		self.w_resolution.setItemText(3, _translate("Form", "1440x811", None))
		self.w_resolution.setItemText(4, _translate("Form", "1920x1080", None))
		self.w_resolution.setItemText(5, _translate("Form", "1998x1080", None))
		self.w_resolution.setItemText(6, _translate("Form", "2048x1152", None))
		self.label_8.setText(_translate("Form", "Tags:", None))
		self.label_9.setText(_translate("Form", "Description", None))
		self.projectIdLabel.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.projectIdLabel.setText(_translate("Form", "Filemaker Id", None))
		self.w_fm.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.databaseIdLabel.setText(_translate("Form", "Database Id", None))
		self.button_duplicate.setText(_translate("Form", "Duplicate", None))
		self.button_new.setText(_translate("Form", "New", None))
		self.button_revert.setText(_translate("Form", "Revert", None))
		self.button_save.setText(_translate("Form", "Save", None))

from qshot.gui.form.form_widgets import FormComboBox, FormLineEdit, ThumbnailButton

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

