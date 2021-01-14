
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
		Form.resize(411, 486)

		self.verticalLayout_4 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.verticalLayout_5 = QtGui.QVBoxLayout()
		self.verticalLayout_5.setContentsMargins(9, -1, -1, -1)
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.lightSetupLabel = QtGui.QLabel(Form)
		self.lightSetupLabel.setEnabled(True)
		self.lightSetupLabel.setMinimumSize(QtCore.QSize(60, 0))
		self.lightSetupLabel.setObjectName(_fromUtf8("lightSetupLabel"))
		self.horizontalLayout_3.addWidget(self.lightSetupLabel)

		self.w_setup = SetupCombo(Form)
		self.w_setup.setEnabled(True)
		self.w_setup.setMinimumSize(QtCore.QSize(258, 0))
		self.w_setup.setObjectName(_fromUtf8("w_setup"))
		self.horizontalLayout_3.addWidget(self.w_setup)

		self.createUnitSetupButton = QtGui.QPushButton(Form)
		self.createUnitSetupButton.setEnabled(True)
		self.createUnitSetupButton.setMaximumSize(QtCore.QSize(25, 16777215))
		self.createUnitSetupButton.setObjectName(_fromUtf8("createUnitSetupButton"))
		self.horizontalLayout_3.addWidget(self.createUnitSetupButton)

		self.openUnitSetupFolderButton = QtGui.QPushButton(Form)
		self.openUnitSetupFolderButton.setEnabled(True)
		self.openUnitSetupFolderButton.setMaximumSize(QtCore.QSize(20, 20))
		self.openUnitSetupFolderButton.setText(_fromUtf8(""))

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../icons/icons/actions/nounproject_folder_open.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.openUnitSetupFolderButton.setIcon(icon)
		self.openUnitSetupFolderButton.setObjectName(_fromUtf8("openUnitSetupFolderButton"))
		self.horizontalLayout_3.addWidget(self.openUnitSetupFolderButton)
		self.verticalLayout_5.addLayout(self.horizontalLayout_3)

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.lightSetupLabel_2 = QtGui.QLabel(Form)
		self.lightSetupLabel_2.setEnabled(True)
		self.lightSetupLabel_2.setMinimumSize(QtCore.QSize(60, 0))
		self.lightSetupLabel_2.setObjectName(_fromUtf8("lightSetupLabel_2"))
		self.horizontalLayout_4.addWidget(self.lightSetupLabel_2)

		self.w_hdri = SetupCombo(Form)
		self.w_hdri.setEnabled(True)
		self.w_hdri.setMinimumSize(QtCore.QSize(258, 0))
		self.w_hdri.setObjectName(_fromUtf8("w_hdri"))
		self.horizontalLayout_4.addWidget(self.w_hdri)

		self.createLightSetupButton = QtGui.QPushButton(Form)
		self.createLightSetupButton.setEnabled(True)
		self.createLightSetupButton.setMaximumSize(QtCore.QSize(25, 16777215))
		self.createLightSetupButton.setObjectName(_fromUtf8("createLightSetupButton"))
		self.horizontalLayout_4.addWidget(self.createLightSetupButton)

		self.openLightSetupFolderButton = QtGui.QPushButton(Form)
		self.openLightSetupFolderButton.setEnabled(True)
		self.openLightSetupFolderButton.setMaximumSize(QtCore.QSize(20, 20))
		self.openLightSetupFolderButton.setText(_fromUtf8(""))
		self.openLightSetupFolderButton.setIcon(icon)
		self.openLightSetupFolderButton.setObjectName(_fromUtf8("openLightSetupFolderButton"))
		self.horizontalLayout_4.addWidget(self.openLightSetupFolderButton)
		self.verticalLayout_5.addLayout(self.horizontalLayout_4)
		self.verticalLayout_4.addLayout(self.verticalLayout_5)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.button_shoot = FilmStripButton(Form)
		self.button_shoot.setMinimumSize(QtCore.QSize(215, 0))
		self.button_shoot.setMaximumSize(QtCore.QSize(6666, 123))
		self.button_shoot.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_shoot.setText(_fromUtf8(""))

		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8("S:/pipeline/qshot_storage2/thumbnails/kardemommeby/Version/170000/170471/q007.7_s002.0_thumbnail_512.bmp")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_shoot.setIcon(icon1)
		self.button_shoot.setIconSize(QtCore.QSize(250, 264))
		self.button_shoot.setFlat(True)
		self.button_shoot.setObjectName(_fromUtf8("button_shoot"))
		self.verticalLayout.addWidget(self.button_shoot)

		spacerItem = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem)
		self.horizontalLayout.addLayout(self.verticalLayout)

		self.verticalLayout_3 = QtGui.QVBoxLayout()
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		spacerItem1 = QtGui.QSpacerItem(20, 8, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.verticalLayout_3.addItem(spacerItem1)

		self.status1 = QtGui.QPushButton(Form)
		self.status1.setEnabled(True)
		self.status1.setMinimumSize(QtCore.QSize(114, 29))
		self.status1.setMaximumSize(QtCore.QSize(114, 16777215))
		self.status1.setFocusPolicy(QtCore.Qt.NoFocus)
		self.status1.setToolTip(_fromUtf8(""))
		self.status1.setStatusTip(_fromUtf8(""))
		self.status1.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: rgb(80,80,80);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: rgb(150,150,150);\n"
"	color: black;\n"
" }\n"
"QPushButton::checked {\n"
"    background: orange; /*rgb(150,150,150);\n"
"    border: solid 2px green;*/\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(65,65,65);\n"
"	color:  rgb(125,125,125);\n"
" }"))

		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(_fromUtf8(":/status_shotgun/ip")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.status1.setIcon(icon2)
		self.status1.setCheckable(True)
		self.status1.setChecked(False)
		self.status1.setObjectName(_fromUtf8("status1"))
		self.verticalLayout_3.addWidget(self.status1)

		self.status2 = QtGui.QPushButton(Form)
		self.status2.setEnabled(False)
		self.status2.setMinimumSize(QtCore.QSize(114, 29))
		self.status2.setMaximumSize(QtCore.QSize(114, 16777215))
		self.status2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.status2.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: rgb(80,80,80);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: rgb(150,150,150);\n"
"	color: black;\n"
" }\n"
"QPushButton::checked {\n"
"    background: orange; /*rgb(150,150,150);\n"
"    border: solid 2px green;*/\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(65,65,65);\n"
"	color:  rgb(125,125,125);\n"
" }"))

		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(_fromUtf8(":/status_qshot/paused")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.status2.setIcon(icon3)
		self.status2.setCheckable(True)
		self.status2.setObjectName(_fromUtf8("status2"))
		self.verticalLayout_3.addWidget(self.status2)

		self.status3 = QtGui.QPushButton(Form)
		self.status3.setEnabled(False)
		self.status3.setMinimumSize(QtCore.QSize(114, 29))
		self.status3.setMaximumSize(QtCore.QSize(114, 16777215))
		self.status3.setFocusPolicy(QtCore.Qt.NoFocus)
		self.status3.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: rgb(80,80,80);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: rgb(150,150,150);\n"
"	color: black;\n"
" }\n"
"QPushButton::checked {\n"
"    background: orange; /*rgb(150,150,150);\n"
"    border: solid 2px green;*/\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(65,65,65);\n"
"	color:  rgb(125,125,125);\n"
" }"))

		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(_fromUtf8(":/status_shotgun/apr")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.status3.setIcon(icon4)
		self.status3.setCheckable(True)
		self.status3.setObjectName(_fromUtf8("status3"))
		self.verticalLayout_3.addWidget(self.status3)

		spacerItem2 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_3.addItem(spacerItem2)

		self.w_status = QtGui.QLineEdit(Form)
		self.w_status.setEnabled(False)
		self.w_status.setMaximumSize(QtCore.QSize(114, 16777215))
		self.w_status.setObjectName(_fromUtf8("w_status"))
		self.verticalLayout_3.addWidget(self.w_status)
		self.horizontalLayout.addLayout(self.verticalLayout_3)
		self.verticalLayout_4.addLayout(self.horizontalLayout)

		self.warningLabel = QtGui.QLabel(Form)
		self.warningLabel.setStyleSheet(_fromUtf8("color:yellow"))
		self.warningLabel.setObjectName(_fromUtf8("warningLabel"))
		self.verticalLayout_4.addWidget(self.warningLabel)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.groupBox_4 = QtGui.QGroupBox(Form)
		self.groupBox_4.setMinimumSize(QtCore.QSize(0, 0))
		self.groupBox_4.setMaximumSize(QtCore.QSize(200, 16777215))
		self.groupBox_4.setObjectName(_fromUtf8("groupBox_4"))

		self.verticalLayout_12 = QtGui.QVBoxLayout(self.groupBox_4)
		self.verticalLayout_12.setObjectName(_fromUtf8("verticalLayout_12"))

		self.formLayout_4 = QtGui.QFormLayout()
		self.formLayout_4.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_4.setObjectName(_fromUtf8("formLayout_4"))

		self.l_animator = QtGui.QLabel(self.groupBox_4)
		self.l_animator.setEnabled(False)
		self.l_animator.setMinimumSize(QtCore.QSize(30, 0))
		self.l_animator.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_animator.setObjectName(_fromUtf8("l_animator"))
		self.formLayout_4.setWidget(0, QtGui.QFormLayout.LabelRole, self.l_animator)

		self.w_animator = QtGui.QComboBox(self.groupBox_4)
		self.w_animator.setEditable(True)
		self.w_animator.setInsertPolicy(QtGui.QComboBox.InsertAtTop)
		self.w_animator.setObjectName(_fromUtf8("w_animator"))
		self.formLayout_4.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_animator)

		self.l_lighting_camera = QtGui.QLabel(self.groupBox_4)
		self.l_lighting_camera.setMinimumSize(QtCore.QSize(30, 0))
		self.l_lighting_camera.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_lighting_camera.setObjectName(_fromUtf8("l_lighting_camera"))
		self.formLayout_4.setWidget(1, QtGui.QFormLayout.LabelRole, self.l_lighting_camera)

		self.w_lighting_camera = QtGui.QComboBox(self.groupBox_4)
		self.w_lighting_camera.setEditable(True)
		self.w_lighting_camera.setInsertPolicy(QtGui.QComboBox.InsertAtTop)
		self.w_lighting_camera.setObjectName(_fromUtf8("w_lighting_camera"))
		self.formLayout_4.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_lighting_camera)

		self.l_camera_assistant = QtGui.QLabel(self.groupBox_4)
		self.l_camera_assistant.setMinimumSize(QtCore.QSize(30, 0))
		self.l_camera_assistant.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_camera_assistant.setObjectName(_fromUtf8("l_camera_assistant"))
		self.formLayout_4.setWidget(2, QtGui.QFormLayout.LabelRole, self.l_camera_assistant)

		self.w_camera_assistant = QtGui.QComboBox(self.groupBox_4)
		self.w_camera_assistant.setEditable(True)
		self.w_camera_assistant.setInsertPolicy(QtGui.QComboBox.InsertAtTop)
		self.w_camera_assistant.setObjectName(_fromUtf8("w_camera_assistant"))
		self.formLayout_4.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_camera_assistant)
		self.verticalLayout_12.addLayout(self.formLayout_4)

		self.line = QtGui.QFrame(self.groupBox_4)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))
		self.verticalLayout_12.addWidget(self.line)

		self.formLayout_2 = QtGui.QFormLayout()
		self.formLayout_2.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_2.setObjectName(_fromUtf8("formLayout_2"))

		self.l_machine = QtGui.QLabel(self.groupBox_4)
		self.l_machine.setObjectName(_fromUtf8("l_machine"))
		self.formLayout_2.setWidget(0, QtGui.QFormLayout.LabelRole, self.l_machine)

		self.w_machine = QtGui.QComboBox(self.groupBox_4)
		self.w_machine.setEditable(True)
		self.w_machine.setObjectName(_fromUtf8("w_machine"))
		self.formLayout_2.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_machine)

		self.unitLabel = QtGui.QLabel(self.groupBox_4)
		self.unitLabel.setObjectName(_fromUtf8("unitLabel"))
		self.formLayout_2.setWidget(1, QtGui.QFormLayout.LabelRole, self.unitLabel)

		self.w_unit = QtGui.QLineEdit(self.groupBox_4)
		self.w_unit.setObjectName(_fromUtf8("w_unit"))
		self.formLayout_2.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_unit)

		self.l_location = QtGui.QLabel(self.groupBox_4)
		self.l_location.setObjectName(_fromUtf8("l_location"))
		self.formLayout_2.setWidget(2, QtGui.QFormLayout.LabelRole, self.l_location)

		self.w_location = QtGui.QComboBox(self.groupBox_4)
		self.w_location.setObjectName(_fromUtf8("w_location"))
		self.w_location.addItem(_fromUtf8(""))
		self.w_location.addItem(_fromUtf8(""))
		self.formLayout_2.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_location)
		self.verticalLayout_12.addLayout(self.formLayout_2)

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.w_local_shoot = QtGui.QCheckBox(self.groupBox_4)
		self.w_local_shoot.setEnabled(True)
		self.w_local_shoot.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_local_shoot.setObjectName(_fromUtf8("w_local_shoot"))
		self.horizontalLayout_5.addWidget(self.w_local_shoot)

		self.w_moved = QtGui.QCheckBox(self.groupBox_4)
		self.w_moved.setEnabled(False)
		self.w_moved.setMaximumSize(QtCore.QSize(70, 16777215))
		self.w_moved.setObjectName(_fromUtf8("w_moved"))
		self.horizontalLayout_5.addWidget(self.w_moved)

		spacerItem3 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_5.addItem(spacerItem3)
		self.verticalLayout_12.addLayout(self.horizontalLayout_5)

		spacerItem4 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_12.addItem(spacerItem4)
		self.horizontalLayout_2.addWidget(self.groupBox_4)

		self.groupBox_2 = QtGui.QGroupBox(Form)
		self.groupBox_2.setMinimumSize(QtCore.QSize(0, 0))
		self.groupBox_2.setMaximumSize(QtCore.QSize(200, 16777215))
		self.groupBox_2.setObjectName(_fromUtf8("groupBox_2"))

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.groupBox_2)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.formLayout_5 = QtGui.QFormLayout()
		self.formLayout_5.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_5.setObjectName(_fromUtf8("formLayout_5"))

		self.l_lens = QtGui.QLabel(self.groupBox_2)
		self.l_lens.setMinimumSize(QtCore.QSize(57, 0))
		self.l_lens.setMaximumSize(QtCore.QSize(50, 16777215))
		self.l_lens.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_lens.setObjectName(_fromUtf8("l_lens"))
		self.formLayout_5.setWidget(0, QtGui.QFormLayout.LabelRole, self.l_lens)

		self.w_lens = QtGui.QComboBox(self.groupBox_2)
		self.w_lens.setMinimumSize(QtCore.QSize(101, 0))
		self.w_lens.setEditable(True)
		self.w_lens.setObjectName(_fromUtf8("w_lens"))
		self.formLayout_5.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_lens)

		self.l_camera = QtGui.QLabel(self.groupBox_2)
		self.l_camera.setMinimumSize(QtCore.QSize(57, 0))
		self.l_camera.setMaximumSize(QtCore.QSize(50, 16777215))
		self.l_camera.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_camera.setObjectName(_fromUtf8("l_camera"))
		self.formLayout_5.setWidget(2, QtGui.QFormLayout.LabelRole, self.l_camera)

		self.w_camera = QtGui.QComboBox(self.groupBox_2)
		self.w_camera.setMinimumSize(QtCore.QSize(101, 0))
		self.w_camera.setEditable(True)
		self.w_camera.setInsertPolicy(QtGui.QComboBox.InsertAlphabetically)
		self.w_camera.setObjectName(_fromUtf8("w_camera"))
		self.formLayout_5.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_camera)

		self.l_aperture = QtGui.QLabel(self.groupBox_2)
		self.l_aperture.setEnabled(True)
		self.l_aperture.setMinimumSize(QtCore.QSize(57, 0))
		self.l_aperture.setMaximumSize(QtCore.QSize(50, 16777215))
		self.l_aperture.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_aperture.setObjectName(_fromUtf8("l_aperture"))
		self.formLayout_5.setWidget(3, QtGui.QFormLayout.LabelRole, self.l_aperture)

		self.w_aperture = QtGui.QComboBox(self.groupBox_2)
		self.w_aperture.setEnabled(True)
		self.w_aperture.setMinimumSize(QtCore.QSize(101, 0))
		self.w_aperture.setEditable(True)
		self.w_aperture.setInsertPolicy(QtGui.QComboBox.InsertAlphabetically)
		self.w_aperture.setObjectName(_fromUtf8("w_aperture"))
		self.w_aperture.addItem(_fromUtf8(""))
		self.w_aperture.setItemText(0, _fromUtf8(""))
		self.w_aperture.addItem(_fromUtf8(""))
		self.w_aperture.addItem(_fromUtf8(""))
		self.w_aperture.addItem(_fromUtf8(""))
		self.w_aperture.addItem(_fromUtf8(""))
		self.w_aperture.addItem(_fromUtf8(""))
		self.w_aperture.addItem(_fromUtf8(""))
		self.w_aperture.addItem(_fromUtf8(""))
		self.w_aperture.addItem(_fromUtf8(""))
		self.w_aperture.addItem(_fromUtf8(""))
		self.w_aperture.addItem(_fromUtf8(""))
		self.w_aperture.addItem(_fromUtf8(""))
		self.w_aperture.addItem(_fromUtf8(""))
		self.w_aperture.addItem(_fromUtf8(""))
		self.w_aperture.addItem(_fromUtf8(""))
		self.w_aperture.addItem(_fromUtf8(""))
		self.w_aperture.addItem(_fromUtf8(""))
		self.w_aperture.addItem(_fromUtf8(""))
		self.w_aperture.addItem(_fromUtf8(""))
		self.w_aperture.addItem(_fromUtf8(""))
		self.w_aperture.addItem(_fromUtf8(""))
		self.w_aperture.addItem(_fromUtf8(""))
		self.w_aperture.addItem(_fromUtf8(""))
		self.w_aperture.addItem(_fromUtf8(""))
		self.formLayout_5.setWidget(3, QtGui.QFormLayout.FieldRole, self.w_aperture)

		self.l_focus_distance = QtGui.QLabel(self.groupBox_2)
		self.l_focus_distance.setEnabled(True)
		self.l_focus_distance.setMinimumSize(QtCore.QSize(57, 0))
		self.l_focus_distance.setMaximumSize(QtCore.QSize(50, 16777215))
		self.l_focus_distance.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_focus_distance.setObjectName(_fromUtf8("l_focus_distance"))
		self.formLayout_5.setWidget(4, QtGui.QFormLayout.LabelRole, self.l_focus_distance)

		self.w_focus_dist = QtGui.QComboBox(self.groupBox_2)
		self.w_focus_dist.setEnabled(True)
		self.w_focus_dist.setEditable(True)
		self.w_focus_dist.setInsertPolicy(QtGui.QComboBox.InsertAlphabetically)
		self.w_focus_dist.setObjectName(_fromUtf8("w_focus_dist"))
		self.formLayout_5.setWidget(4, QtGui.QFormLayout.FieldRole, self.w_focus_dist)
		self.verticalLayout_2.addLayout(self.formLayout_5)

		self.verticalLayout_7 = QtGui.QVBoxLayout()
		self.verticalLayout_7.setObjectName(_fromUtf8("verticalLayout_7"))

		self.horizontalLayout_6 = QtGui.QHBoxLayout()
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		self.w_focus_pull = QtGui.QCheckBox(self.groupBox_2)
		self.w_focus_pull.setObjectName(_fromUtf8("w_focus_pull"))
		self.horizontalLayout_6.addWidget(self.w_focus_pull)
		self.verticalLayout_7.addLayout(self.horizontalLayout_6)

		self.w_moco = QtGui.QCheckBox(self.groupBox_2)
		self.w_moco.setObjectName(_fromUtf8("w_moco"))
		self.verticalLayout_7.addWidget(self.w_moco)

		self.w_rotate = QtGui.QCheckBox(self.groupBox_2)
		self.w_rotate.setObjectName(_fromUtf8("w_rotate"))
		self.verticalLayout_7.addWidget(self.w_rotate)
		self.verticalLayout_2.addLayout(self.verticalLayout_7)

		spacerItem5 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem5)
		self.horizontalLayout_2.addWidget(self.groupBox_2)
		self.verticalLayout_4.addLayout(self.horizontalLayout_2)

		self.horizontalLayout_8 = QtGui.QHBoxLayout()
		self.horizontalLayout_8.setObjectName(_fromUtf8("horizontalLayout_8"))
		self.verticalLayout_4.addLayout(self.horizontalLayout_8)

		self.retranslateUi(Form)
		QtCore.QObject.connect(self.w_local_shoot, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_moved.setEnabled)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.lightSetupLabel.setText(_translate("Form", "Unit Setup", None))
		self.createUnitSetupButton.setText(_translate("Form", "+", None))
		self.lightSetupLabel_2.setText(_translate("Form", "Light Setup", None))
		self.createLightSetupButton.setText(_translate("Form", "+", None))
		self.status1.setText(_translate("Form", "Start Slate", None))
		self.status2.setToolTip(_translate("Form", "Set the shoot task to Final, and all takes to Shoot Done", None))
		self.status2.setStatusTip(_translate("Form", "Set the shoot task to Final, and all takes to Shoot Done", None))
		self.status2.setText(_translate("Form", "Pause Slate", None))
		self.status3.setToolTip(_translate("Form", "Set the shoot task to Final, and all takes to Shoot Done", None))
		self.status3.setStatusTip(_translate("Form", "Set the shoot task to Final, and all takes to Shoot Done", None))
		self.status3.setText(_translate("Form", "Finish Slate", None))
		self.warningLabel.setText(_translate("Form", "Only use numbers in Aperture and Focus Dist fields", None))
		self.groupBox_4.setTitle(_translate("Form", "Shoot", None))
		self.l_animator.setText(_translate("Form", "Animator", None))
		self.l_lighting_camera.setText(_translate("Form", "D.o.P", None))
		self.l_camera_assistant.setText(_translate("Form", "Cam Asst", None))
		self.l_machine.setText(_translate("Form", "Machine", None))
		self.unitLabel.setText(_translate("Form", "Unit", None))
		self.l_location.setText(_translate("Form", "Location", None))
		self.w_location.setItemText(0, _translate("Form", "Kristiansand", None))
		self.w_location.setItemText(1, _translate("Form", "Oslo", None))
		self.w_local_shoot.setText(_translate("Form", "Local Shoot", None))
		self.w_moved.setText(_translate("Form", "Moved", None))
		self.groupBox_2.setTitle(_translate("Form", "Camera", None))
		self.l_lens.setToolTip(_translate("Form", "Select the lens that is used. This must be entered manually.", None))
		self.l_lens.setStatusTip(_translate("Form", "Select the lens that is used. This must be entered manually.", None))
		self.l_lens.setText(_translate("Form", "Lens", None))
		self.w_lens.setToolTip(_translate("Form", "Select the lens that is used. This must be entered manually.", None))
		self.w_lens.setStatusTip(_translate("Form", "Select the lens that is used. This must be entered manually.", None))
		self.l_camera.setStatusTip(_translate("Form", "Select the camera that is used. This must be entered manually.", None))
		self.l_camera.setWhatsThis(_translate("Form", "Select the camera that is used. This must be entered manually.", None))
		self.l_camera.setText(_translate("Form", "Camera", None))
		self.w_camera.setStatusTip(_translate("Form", "Select the camera that is used. This must be entered manually.", None))
		self.w_camera.setWhatsThis(_translate("Form", "Select the camera that is used. This must be entered manually.", None))
		self.l_aperture.setToolTip(_translate("Form", "F-Stop is extracted automatically from the Dragon take.xml file", None))
		self.l_aperture.setStatusTip(_translate("Form", "F-Stop is extracted automatically from the Dragon take.xml file", None))
		self.l_aperture.setText(_translate("Form", "Aperture", None))
		self.w_aperture.setToolTip(_translate("Form", "F-Stop must be entered here when using manual lenses. Otherwise, it is extracted automatically from the Dragon take.xml file", None))
		self.w_aperture.setStatusTip(_translate("Form", "F-Stop must be entered here when using manual lenses. Otherwise, it is extracted automatically from the Dragon take.xml file", None))
		self.w_aperture.setItemText(1, _translate("Form", "1.8", None))
		self.w_aperture.setItemText(2, _translate("Form", "2.0", None))
		self.w_aperture.setItemText(3, _translate("Form", "2.2", None))
		self.w_aperture.setItemText(4, _translate("Form", "2.5", None))
		self.w_aperture.setItemText(5, _translate("Form", "2.8", None))
		self.w_aperture.setItemText(6, _translate("Form", "3.2", None))
		self.w_aperture.setItemText(7, _translate("Form", "3.5", None))
		self.w_aperture.setItemText(8, _translate("Form", "4.0", None))
		self.w_aperture.setItemText(9, _translate("Form", "4.5", None))
		self.w_aperture.setItemText(10, _translate("Form", "5.0", None))
		self.w_aperture.setItemText(11, _translate("Form", "5.6", None))
		self.w_aperture.setItemText(12, _translate("Form", "6.3", None))
		self.w_aperture.setItemText(13, _translate("Form", "7.1", None))
		self.w_aperture.setItemText(14, _translate("Form", "8.0", None))
		self.w_aperture.setItemText(15, _translate("Form", "9.0", None))
		self.w_aperture.setItemText(16, _translate("Form", "10", None))
		self.w_aperture.setItemText(17, _translate("Form", "11", None))
		self.w_aperture.setItemText(18, _translate("Form", "13", None))
		self.w_aperture.setItemText(19, _translate("Form", "14", None))
		self.w_aperture.setItemText(20, _translate("Form", "16", None))
		self.w_aperture.setItemText(21, _translate("Form", "18", None))
		self.w_aperture.setItemText(22, _translate("Form", "20", None))
		self.w_aperture.setItemText(23, _translate("Form", "22", None))
		self.l_focus_distance.setToolTip(_translate("Form", "Shutter is extracted automatically from the Dragon take.xml file", None))
		self.l_focus_distance.setStatusTip(_translate("Form", "Shutter is extracted automatically from the Dragon take.xml file", None))
		self.l_focus_distance.setText(_translate("Form", "Focus Dist", None))
		self.w_focus_pull.setText(_translate("Form", "Focus Pull", None))
		self.w_moco.setText(_translate("Form", "MoCo", None))
		self.w_rotate.setText(_translate("Form", "Rotated", None))

from qshot.sm.qtake.slateform import SetupCombo
from qshot.thumbnail.widgets import FilmStripButton
import qshot.ui.icons.qrc

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

