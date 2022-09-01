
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
		Form.resize(944, 751)

		self.verticalLayout_11 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_11.setContentsMargins(-1, 0, -1, -1)
		self.verticalLayout_11.setObjectName(_fromUtf8("verticalLayout_11"))

		self.horizontalLayout_9 = QtGui.QHBoxLayout()
		self.horizontalLayout_9.setSpacing(0)
		self.horizontalLayout_9.setObjectName(_fromUtf8("horizontalLayout_9"))

		spacerItem = QtGui.QSpacerItem(0, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.horizontalLayout_9.addItem(spacerItem)

		self.grid_details_splitter = StatefulSplitter(Form)
		self.grid_details_splitter.setOrientation(QtCore.Qt.Horizontal)
		self.grid_details_splitter.setOpaqueResize(False)
		self.grid_details_splitter.setHandleWidth(5)
		self.grid_details_splitter.setObjectName(_fromUtf8("grid_details_splitter"))

		self.layoutWidget = QtGui.QWidget(self.grid_details_splitter)
		self.layoutWidget.setObjectName(_fromUtf8("layoutWidget"))

		self.horizontalLayout_4 = QtGui.QHBoxLayout(self.layoutWidget)
		self.horizontalLayout_4.setContentsMargins(-1, -1, 9, -1)
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self._splitter_center_geo = StatefulSplitter(self.layoutWidget)
		self._splitter_center_geo.setOrientation(QtCore.Qt.Vertical)
		self._splitter_center_geo.setOpaqueResize(False)
		self._splitter_center_geo.setObjectName(_fromUtf8("_splitter_center_geo"))

		self.view_parentX = QtGui.QFrame(self._splitter_center_geo)
		self.view_parentX.setMinimumSize(QtCore.QSize(0, 222))
		self.view_parentX.setFrameShape(QtGui.QFrame.NoFrame)
		self.view_parentX.setFrameShadow(QtGui.QFrame.Raised)
		self.view_parentX.setObjectName(_fromUtf8("view_parentX"))

		self.verticalLayout_4 = QtGui.QVBoxLayout(self.view_parentX)
		self.verticalLayout_4.setMargin(0)
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.line_19 = QtGui.QFrame(self.view_parentX)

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
		self.line_19.setPalette(palette)
		self.line_19.setFrameShape(QtGui.QFrame.HLine)
		self.line_19.setFrameShadow(QtGui.QFrame.Sunken)
		self.line_19.setObjectName(_fromUtf8("line_19"))
		self.verticalLayout_4.addWidget(self.line_19)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		spacerItem1 = QtGui.QSpacerItem(1, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.horizontalLayout.addItem(spacerItem1)

		self.view_parent = QtGui.QFrame(self.view_parentX)
		self.view_parent.setFrameShape(QtGui.QFrame.StyledPanel)
		self.view_parent.setObjectName(_fromUtf8("view_parent"))
		self.horizontalLayout.addWidget(self.view_parent)
		self.verticalLayout_4.addLayout(self.horizontalLayout)
		self.horizontalLayout_4.addWidget(self._splitter_center_geo)

		self.tabWidget_2 = QtGui.QTabWidget(self.grid_details_splitter)
		self.tabWidget_2.setMinimumSize(QtCore.QSize(100, 0))
		self.tabWidget_2.setMaximumSize(QtCore.QSize(360, 16777215))
		self.tabWidget_2.setTabPosition(QtGui.QTabWidget.East)
		self.tabWidget_2.setObjectName(_fromUtf8("tabWidget_2"))

		self.tab_5 = QtGui.QWidget()
		self.tab_5.setObjectName(_fromUtf8("tab_5"))

		self.verticalLayout_13 = QtGui.QVBoxLayout(self.tab_5)
		self.verticalLayout_13.setObjectName(_fromUtf8("verticalLayout_13"))

		self.scrollArea_2 = QtGui.QScrollArea(self.tab_5)
		self.scrollArea_2.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.scrollArea_2.setFrameShape(QtGui.QFrame.NoFrame)
		self.scrollArea_2.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.scrollArea_2.setWidgetResizable(True)
		self.scrollArea_2.setObjectName(_fromUtf8("scrollArea_2"))

		self.scrollAreaWidgetContents_2 = QtGui.QWidget()
		self.scrollAreaWidgetContents_2.setGeometry(QtCore.QRect(0, 0, 300, 705))
		self.scrollAreaWidgetContents_2.setMaximumSize(QtCore.QSize(300, 16777215))
		self.scrollAreaWidgetContents_2.setObjectName(_fromUtf8("scrollAreaWidgetContents_2"))

		self.verticalLayout_8 = QtGui.QVBoxLayout(self.scrollAreaWidgetContents_2)
		self.verticalLayout_8.setContentsMargins(0, -1, -1, -1)
		self.verticalLayout_8.setObjectName(_fromUtf8("verticalLayout_8"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		spacerItem2 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem2)

		self.title_label = QtGui.QLabel(self.scrollAreaWidgetContents_2)

		font = QtGui.QFont()
		font.setPointSize(12)
		font.setBold(True)
		font.setWeight(75)
		self.title_label.setFont(font)
		self.title_label.setText(_fromUtf8(""))
		self.title_label.setObjectName(_fromUtf8("title_label"))
		self.horizontalLayout_2.addWidget(self.title_label)

		spacerItem3 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem3)
		self.verticalLayout_8.addLayout(self.horizontalLayout_2)

		self.thumbnail_placeholder = QtGui.QPushButton(self.scrollAreaWidgetContents_2)
		self.thumbnail_placeholder.setText(_fromUtf8(""))

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../../../../../../../Downloads/ALL THE CRAPSHIT/Annex - Grahame, Gloria_06.jpg")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.thumbnail_placeholder.setIcon(icon)
		self.thumbnail_placeholder.setIconSize(QtCore.QSize(320, 233))
		self.thumbnail_placeholder.setFlat(True)
		self.thumbnail_placeholder.setObjectName(_fromUtf8("thumbnail_placeholder"))
		self.verticalLayout_8.addWidget(self.thumbnail_placeholder)

		self.groupBox_2 = QtGui.QGroupBox(self.scrollAreaWidgetContents_2)
		self.groupBox_2.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.groupBox_2.setTitle(_fromUtf8(""))
		self.groupBox_2.setObjectName(_fromUtf8("groupBox_2"))

		self.verticalLayout = QtGui.QVBoxLayout(self.groupBox_2)
		self.verticalLayout.setContentsMargins(-1, -1, 9, -1)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.formLayout_2 = QtGui.QFormLayout()
		self.formLayout_2.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_2.setObjectName(_fromUtf8("formLayout_2"))

		self.xlb_3 = QtGui.QLabel(self.groupBox_2)
		self.xlb_3.setObjectName(_fromUtf8("xlb_3"))
		self.formLayout_2.setWidget(0, QtGui.QFormLayout.LabelRole, self.xlb_3)

		self.f_firstname = QtGui.QLineEdit(self.groupBox_2)
		self.f_firstname.setObjectName(_fromUtf8("f_firstname"))
		self.formLayout_2.setWidget(0, QtGui.QFormLayout.FieldRole, self.f_firstname)

		self.xlb_11 = QtGui.QLabel(self.groupBox_2)
		self.xlb_11.setObjectName(_fromUtf8("xlb_11"))
		self.formLayout_2.setWidget(1, QtGui.QFormLayout.LabelRole, self.xlb_11)

		self.f_lastname = QtGui.QLineEdit(self.groupBox_2)
		self.f_lastname.setObjectName(_fromUtf8("f_lastname"))
		self.formLayout_2.setWidget(1, QtGui.QFormLayout.FieldRole, self.f_lastname)

		self.xlb_2 = QtGui.QLabel(self.groupBox_2)
		self.xlb_2.setObjectName(_fromUtf8("xlb_2"))
		self.formLayout_2.setWidget(2, QtGui.QFormLayout.LabelRole, self.xlb_2)

		self.f_email = QtGui.QLineEdit(self.groupBox_2)
		self.f_email.setObjectName(_fromUtf8("f_email"))
		self.formLayout_2.setWidget(2, QtGui.QFormLayout.FieldRole, self.f_email)

		self.emailPrivateLabel = QtGui.QLabel(self.groupBox_2)
		self.emailPrivateLabel.setObjectName(_fromUtf8("emailPrivateLabel"))
		self.formLayout_2.setWidget(3, QtGui.QFormLayout.LabelRole, self.emailPrivateLabel)

		self.f_email_private = QtGui.QLineEdit(self.groupBox_2)
		self.f_email_private.setObjectName(_fromUtf8("f_email_private"))
		self.formLayout_2.setWidget(3, QtGui.QFormLayout.FieldRole, self.f_email_private)

		self.phoneLabel = QtGui.QLabel(self.groupBox_2)
		self.phoneLabel.setObjectName(_fromUtf8("phoneLabel"))
		self.formLayout_2.setWidget(4, QtGui.QFormLayout.LabelRole, self.phoneLabel)

		self.f_phone = QtGui.QLineEdit(self.groupBox_2)
		self.f_phone.setObjectName(_fromUtf8("f_phone"))
		self.formLayout_2.setWidget(4, QtGui.QFormLayout.FieldRole, self.f_phone)

		self.infoLabel = QtGui.QLabel(self.groupBox_2)
		self.infoLabel.setObjectName(_fromUtf8("infoLabel"))
		self.formLayout_2.setWidget(5, QtGui.QFormLayout.LabelRole, self.infoLabel)

		self.f_info = QtGui.QLineEdit(self.groupBox_2)
		self.f_info.setObjectName(_fromUtf8("f_info"))
		self.formLayout_2.setWidget(5, QtGui.QFormLayout.FieldRole, self.f_info)

		self.xlb_12 = QtGui.QLabel(self.groupBox_2)
		self.xlb_12.setWhatsThis(_fromUtf8(""))
		self.xlb_12.setObjectName(_fromUtf8("xlb_12"))
		self.formLayout_2.setWidget(6, QtGui.QFormLayout.LabelRole, self.xlb_12)

		self.f_status = QtGui.QComboBox(self.groupBox_2)
		self.f_status.setWhatsThis(_fromUtf8(""))
		self.f_status.setObjectName(_fromUtf8("f_status"))
		self.f_status.addItem(_fromUtf8(""))
		self.f_status.setItemText(0, _fromUtf8(""))

		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/qshot/icons/icons/monkey128.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_status.addItem(icon1, _fromUtf8(""))

		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/qshot/icons/shotgun/status/icon_ip.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_status.addItem(icon2, _fromUtf8(""))

		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/qshot/icons/shotgun/status/icon_hld.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_status.addItem(icon3, _fromUtf8(""))

		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/qshot/icons/shotgun/status/icon_fin.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_status.addItem(icon4, _fromUtf8(""))

		icon5 = QtGui.QIcon()
		icon5.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/qshot/icons/icons/tasks/cleanup.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_status.addItem(icon5, _fromUtf8(""))

		icon6 = QtGui.QIcon()
		icon6.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/qshot/icons/icons/actions/archive.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_status.addItem(icon6, _fromUtf8(""))

		icon7 = QtGui.QIcon()
		icon7.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/qshot/icons/icons/firebug_16.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.f_status.addItem(icon7, _fromUtf8(""))
		self.formLayout_2.setWidget(6, QtGui.QFormLayout.FieldRole, self.f_status)

		self.activeLabel = QtGui.QLabel(self.groupBox_2)
		self.activeLabel.setObjectName(_fromUtf8("activeLabel"))
		self.formLayout_2.setWidget(9, QtGui.QFormLayout.LabelRole, self.activeLabel)

		self.f_active = QtGui.QCheckBox(self.groupBox_2)
		self.f_active.setObjectName(_fromUtf8("f_active"))
		self.formLayout_2.setWidget(9, QtGui.QFormLayout.FieldRole, self.f_active)

		self.longGoneLabel = QtGui.QLabel(self.groupBox_2)
		self.longGoneLabel.setObjectName(_fromUtf8("longGoneLabel"))
		self.formLayout_2.setWidget(10, QtGui.QFormLayout.LabelRole, self.longGoneLabel)

		self.f_long_gone = QtGui.QCheckBox(self.groupBox_2)
		self.f_long_gone.setText(_fromUtf8(""))
		self.f_long_gone.setObjectName(_fromUtf8("f_long_gone"))
		self.formLayout_2.setWidget(10, QtGui.QFormLayout.FieldRole, self.f_long_gone)

		self.idLabel = QtGui.QLabel(self.groupBox_2)
		self.idLabel.setEnabled(False)
		self.idLabel.setObjectName(_fromUtf8("idLabel"))
		self.formLayout_2.setWidget(11, QtGui.QFormLayout.LabelRole, self.idLabel)

		self.f_id = QtGui.QLineEdit(self.groupBox_2)
		self.f_id.setReadOnly(True)
		self.f_id.setObjectName(_fromUtf8("f_id"))
		self.formLayout_2.setWidget(11, QtGui.QFormLayout.FieldRole, self.f_id)

		self.shotgunIdLabel = QtGui.QLabel(self.groupBox_2)
		self.shotgunIdLabel.setEnabled(False)
		self.shotgunIdLabel.setObjectName(_fromUtf8("shotgunIdLabel"))
		self.formLayout_2.setWidget(12, QtGui.QFormLayout.LabelRole, self.shotgunIdLabel)

		self.f_sg = QtGui.QLineEdit(self.groupBox_2)
		self.f_sg.setReadOnly(True)
		self.f_sg.setObjectName(_fromUtf8("f_sg"))
		self.formLayout_2.setWidget(12, QtGui.QFormLayout.FieldRole, self.f_sg)

		self.harvestIdLabel = QtGui.QLabel(self.groupBox_2)
		self.harvestIdLabel.setEnabled(False)
		self.harvestIdLabel.setObjectName(_fromUtf8("harvestIdLabel"))
		self.formLayout_2.setWidget(13, QtGui.QFormLayout.LabelRole, self.harvestIdLabel)

		self.f_timetracker_id = QtGui.QLineEdit(self.groupBox_2)
		self.f_timetracker_id.setReadOnly(True)
		self.f_timetracker_id.setObjectName(_fromUtf8("f_timetracker_id"))
		self.formLayout_2.setWidget(13, QtGui.QFormLayout.FieldRole, self.f_timetracker_id)
		self.verticalLayout.addLayout(self.formLayout_2)
		self.verticalLayout_8.addWidget(self.groupBox_2)

		self.f_path_thumbnail = QtGui.QLineEdit(self.scrollAreaWidgetContents_2)
		self.f_path_thumbnail.setStyleSheet(_fromUtf8("color: rgb(138, 138, 138);"))
		self.f_path_thumbnail.setReadOnly(True)
		self.f_path_thumbnail.setObjectName(_fromUtf8("f_path_thumbnail"))
		self.verticalLayout_8.addWidget(self.f_path_thumbnail)

		self.f_path_thumbnail_source = QtGui.QLineEdit(self.scrollAreaWidgetContents_2)
		self.f_path_thumbnail_source.setStyleSheet(_fromUtf8("color: rgb(138, 138, 138);"))
		self.f_path_thumbnail_source.setReadOnly(True)
		self.f_path_thumbnail_source.setObjectName(_fromUtf8("f_path_thumbnail_source"))
		self.verticalLayout_8.addWidget(self.f_path_thumbnail_source)

		spacerItem4 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.verticalLayout_8.addItem(spacerItem4)

		spacerItem5 = QtGui.QSpacerItem(20, 9, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_8.addItem(spacerItem5)
		self.scrollArea_2.setWidget(self.scrollAreaWidgetContents_2)
		self.verticalLayout_13.addWidget(self.scrollArea_2)

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		spacerItem6 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_5.addItem(spacerItem6)

		self.button_duplicate = QtGui.QPushButton(self.tab_5)
		self.button_duplicate.setMinimumSize(QtCore.QSize(0, 0))
		self.button_duplicate.setMaximumSize(QtCore.QSize(66, 16777215))
		self.button_duplicate.setObjectName(_fromUtf8("button_duplicate"))
		self.horizontalLayout_5.addWidget(self.button_duplicate)

		self.button_new = QtGui.QPushButton(self.tab_5)
		self.button_new.setMinimumSize(QtCore.QSize(0, 0))
		self.button_new.setMaximumSize(QtCore.QSize(66, 16777215))
		self.button_new.setObjectName(_fromUtf8("button_new"))
		self.horizontalLayout_5.addWidget(self.button_new)

		self.button_revert = QtGui.QPushButton(self.tab_5)
		self.button_revert.setEnabled(False)
		self.button_revert.setMinimumSize(QtCore.QSize(0, 0))
		self.button_revert.setMaximumSize(QtCore.QSize(66, 16777215))
		self.button_revert.setObjectName(_fromUtf8("button_revert"))
		self.horizontalLayout_5.addWidget(self.button_revert)

		self.button_save = QtGui.QPushButton(self.tab_5)
		self.button_save.setEnabled(False)
		self.button_save.setMinimumSize(QtCore.QSize(93, 0))
		self.button_save.setObjectName(_fromUtf8("button_save"))
		self.horizontalLayout_5.addWidget(self.button_save)
		self.verticalLayout_13.addLayout(self.horizontalLayout_5)
		self.tabWidget_2.addTab(self.tab_5, _fromUtf8(""))
		self.horizontalLayout_9.addWidget(self.grid_details_splitter)
		self.verticalLayout_11.addLayout(self.horizontalLayout_9)

		self.retranslateUi(Form)
		self.tabWidget_2.setCurrentIndex(0)
		QtCore.QMetaObject.connectSlotsByName(Form)
		Form.setTabOrder(self.f_firstname, self.f_lastname)
		Form.setTabOrder(self.f_lastname, self.f_email)
		Form.setTabOrder(self.f_email, self.f_status)
		Form.setTabOrder(self.f_status, self.thumbnail_placeholder)
		Form.setTabOrder(self.thumbnail_placeholder, self.scrollArea_2)
		Form.setTabOrder(self.scrollArea_2, self.button_revert)
		Form.setTabOrder(self.button_revert, self.button_save)
		Form.setTabOrder(self.button_save, self.button_new)
		Form.setTabOrder(self.button_new, self.tabWidget_2)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.xlb_3.setText(_translate("Form", "First Name", None))
		self.xlb_11.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.xlb_11.setText(_translate("Form", "Last Name", None))
		self.f_lastname.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.xlb_2.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.xlb_2.setText(_translate("Form", "Email", None))
		self.f_email.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.emailPrivateLabel.setText(_translate("Form", "Email Private", None))
		self.phoneLabel.setText(_translate("Form", "Phone", None))
		self.infoLabel.setText(_translate("Form", "Info", None))
		self.xlb_12.setText(_translate("Form", "Status", None))
		self.f_status.setItemText(1, _translate("Form", "Pitch", None))
		self.f_status.setItemText(2, _translate("Form", "Active", None))
		self.f_status.setItemText(3, _translate("Form", "On Hold", None))
		self.f_status.setItemText(4, _translate("Form", "Done", None))
		self.f_status.setItemText(5, _translate("Form", "Cleanup", None))
		self.f_status.setItemText(6, _translate("Form", "Archive", None))
		self.f_status.setItemText(7, _translate("Form", "Test", None))
		self.activeLabel.setText(_translate("Form", "Active", None))
		self.longGoneLabel.setText(_translate("Form", "Long Gone", None))
		self.idLabel.setText(_translate("Form", "Database Id", None))
		self.shotgunIdLabel.setText(_translate("Form", "Shotgun Id", None))
		self.harvestIdLabel.setText(_translate("Form", "Harvest Id", None))
		self.button_duplicate.setText(_translate("Form", "Duplicate", None))
		self.button_new.setText(_translate("Form", "New", None))
		self.button_revert.setText(_translate("Form", "Revert", None))
		self.button_save.setText(_translate("Form", "Save", None))
		self.tabWidget_2.setTabText(self.tabWidget_2.indexOf(self.tab_5), _translate("Form", "Details", None))

from qshot.gui.settings import StatefulSplitter

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

