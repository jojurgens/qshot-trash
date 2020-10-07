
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
		Form.resize(363, 357)

		self.verticalLayout = QtGui.QVBoxLayout(Form)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.button_shoot = FilmStripButton(Form)
		self.button_shoot.setMinimumSize(QtCore.QSize(215, 0))
		self.button_shoot.setMaximumSize(QtCore.QSize(6666, 123))
		self.button_shoot.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_shoot.setText(_fromUtf8(""))

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("S:/pipeline/qshot_storage2/thumbnails/kardemommeby/Version/170000/170471/q007.7_s002.0_thumbnail_512.bmp")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_shoot.setIcon(icon)
		self.button_shoot.setIconSize(QtCore.QSize(250, 264))
		self.button_shoot.setFlat(True)
		self.button_shoot.setObjectName(_fromUtf8("button_shoot"))
		self.horizontalLayout_3.addWidget(self.button_shoot)

		self.verticalLayout_3 = QtGui.QVBoxLayout()
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.b_finish_shot_2 = QtGui.QPushButton(Form)
		self.b_finish_shot_2.setEnabled(True)
		self.b_finish_shot_2.setMinimumSize(QtCore.QSize(80, 30))
		self.b_finish_shot_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_finish_shot_2.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: rgb(100,100,100);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::checked {\n"
"    background: green;\n"
"	color: white;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.b_finish_shot_2.setCheckable(True)
		self.b_finish_shot_2.setObjectName(_fromUtf8("b_finish_shot_2"))
		self.verticalLayout_3.addWidget(self.b_finish_shot_2)

		self.b_finish_shot = QtGui.QPushButton(Form)
		self.b_finish_shot.setEnabled(True)
		self.b_finish_shot.setMinimumSize(QtCore.QSize(80, 30))
		self.b_finish_shot.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_finish_shot.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: rgb(100,100,100);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::checked {\n"
"    background: green;\n"
"	color: white;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.b_finish_shot.setCheckable(True)
		self.b_finish_shot.setObjectName(_fromUtf8("b_finish_shot"))
		self.verticalLayout_3.addWidget(self.b_finish_shot)

		self.comboBox = QtGui.QComboBox(Form)
		self.comboBox.setObjectName(_fromUtf8("comboBox"))
		self.verticalLayout_3.addWidget(self.comboBox)
		self.horizontalLayout_3.addLayout(self.verticalLayout_3)
		self.verticalLayout.addLayout(self.horizontalLayout_3)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.groupBox_4 = QtGui.QGroupBox(Form)
		self.groupBox_4.setMinimumSize(QtCore.QSize(0, 0))
		self.groupBox_4.setMaximumSize(QtCore.QSize(200, 16777215))
		self.groupBox_4.setObjectName(_fromUtf8("groupBox_4"))

		self.verticalLayout_12 = QtGui.QVBoxLayout(self.groupBox_4)
		self.verticalLayout_12.setObjectName(_fromUtf8("verticalLayout_12"))

		self.formLayout_2 = QtGui.QFormLayout()
		self.formLayout_2.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_2.setObjectName(_fromUtf8("formLayout_2"))

		self.unitLabel = QtGui.QLabel(self.groupBox_4)
		self.unitLabel.setObjectName(_fromUtf8("unitLabel"))
		self.formLayout_2.setWidget(0, QtGui.QFormLayout.LabelRole, self.unitLabel)

		self.f_unit = QtGui.QSpinBox(self.groupBox_4)
		self.f_unit.setObjectName(_fromUtf8("f_unit"))
		self.formLayout_2.setWidget(0, QtGui.QFormLayout.FieldRole, self.f_unit)

		self.machineLabel = QtGui.QLabel(self.groupBox_4)
		self.machineLabel.setObjectName(_fromUtf8("machineLabel"))
		self.formLayout_2.setWidget(1, QtGui.QFormLayout.LabelRole, self.machineLabel)

		self.f_machine = QtGui.QComboBox(self.groupBox_4)
		self.f_machine.setEditable(True)
		self.f_machine.setObjectName(_fromUtf8("f_machine"))
		self.formLayout_2.setWidget(1, QtGui.QFormLayout.FieldRole, self.f_machine)

		self.lightSetupLabel = QtGui.QLabel(self.groupBox_4)
		self.lightSetupLabel.setObjectName(_fromUtf8("lightSetupLabel"))
		self.formLayout_2.setWidget(2, QtGui.QFormLayout.LabelRole, self.lightSetupLabel)

		self.f_light_setup = QtGui.QLineEdit(self.groupBox_4)
		self.f_light_setup.setObjectName(_fromUtf8("f_light_setup"))
		self.formLayout_2.setWidget(2, QtGui.QFormLayout.FieldRole, self.f_light_setup)
		self.verticalLayout_12.addLayout(self.formLayout_2)

		self.formLayout_4 = QtGui.QFormLayout()
		self.formLayout_4.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_4.setObjectName(_fromUtf8("formLayout_4"))

		self.shotLabel_3 = QtGui.QLabel(self.groupBox_4)
		self.shotLabel_3.setEnabled(False)
		self.shotLabel_3.setMinimumSize(QtCore.QSize(30, 0))
		self.shotLabel_3.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.shotLabel_3.setObjectName(_fromUtf8("shotLabel_3"))
		self.formLayout_4.setWidget(0, QtGui.QFormLayout.LabelRole, self.shotLabel_3)

		self.f_animator = QtGui.QComboBox(self.groupBox_4)
		self.f_animator.setEditable(True)
		self.f_animator.setInsertPolicy(QtGui.QComboBox.InsertAtTop)
		self.f_animator.setObjectName(_fromUtf8("f_animator"))
		self.formLayout_4.setWidget(0, QtGui.QFormLayout.FieldRole, self.f_animator)

		self.layerLabel_3 = QtGui.QLabel(self.groupBox_4)
		self.layerLabel_3.setMinimumSize(QtCore.QSize(30, 0))
		self.layerLabel_3.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.layerLabel_3.setObjectName(_fromUtf8("layerLabel_3"))
		self.formLayout_4.setWidget(1, QtGui.QFormLayout.LabelRole, self.layerLabel_3)

		self.f_lighting_camera = QtGui.QComboBox(self.groupBox_4)
		self.f_lighting_camera.setEditable(True)
		self.f_lighting_camera.setInsertPolicy(QtGui.QComboBox.InsertAtTop)
		self.f_lighting_camera.setObjectName(_fromUtf8("f_lighting_camera"))
		self.f_lighting_camera.addItem(_fromUtf8(""))
		self.f_lighting_camera.setItemText(0, _fromUtf8(""))
		self.f_lighting_camera.addItem(_fromUtf8(""))
		self.f_lighting_camera.addItem(_fromUtf8(""))
		self.formLayout_4.setWidget(1, QtGui.QFormLayout.FieldRole, self.f_lighting_camera)

		self.takeLabel_3 = QtGui.QLabel(self.groupBox_4)
		self.takeLabel_3.setMinimumSize(QtCore.QSize(30, 0))
		self.takeLabel_3.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.takeLabel_3.setObjectName(_fromUtf8("takeLabel_3"))
		self.formLayout_4.setWidget(2, QtGui.QFormLayout.LabelRole, self.takeLabel_3)

		self.f_camera_assistant = QtGui.QComboBox(self.groupBox_4)
		self.f_camera_assistant.setEditable(True)
		self.f_camera_assistant.setInsertPolicy(QtGui.QComboBox.InsertAtTop)
		self.f_camera_assistant.setObjectName(_fromUtf8("f_camera_assistant"))
		self.f_camera_assistant.addItem(_fromUtf8(""))
		self.f_camera_assistant.setItemText(0, _fromUtf8(""))
		self.f_camera_assistant.addItem(_fromUtf8(""))
		self.f_camera_assistant.addItem(_fromUtf8(""))
		self.formLayout_4.setWidget(2, QtGui.QFormLayout.FieldRole, self.f_camera_assistant)
		self.verticalLayout_12.addLayout(self.formLayout_4)

		spacerItem = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_12.addItem(spacerItem)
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

		self.lensLabel = QtGui.QLabel(self.groupBox_2)
		self.lensLabel.setMinimumSize(QtCore.QSize(57, 0))
		self.lensLabel.setMaximumSize(QtCore.QSize(50, 16777215))
		self.lensLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.lensLabel.setObjectName(_fromUtf8("lensLabel"))
		self.formLayout_5.setWidget(0, QtGui.QFormLayout.LabelRole, self.lensLabel)

		self.f_lens = QtGui.QComboBox(self.groupBox_2)
		self.f_lens.setMinimumSize(QtCore.QSize(101, 0))
		self.f_lens.setEditable(True)
		self.f_lens.setObjectName(_fromUtf8("f_lens"))
		self.formLayout_5.setWidget(0, QtGui.QFormLayout.FieldRole, self.f_lens)

		self.cameraLabel_2 = QtGui.QLabel(self.groupBox_2)
		self.cameraLabel_2.setMinimumSize(QtCore.QSize(57, 0))
		self.cameraLabel_2.setMaximumSize(QtCore.QSize(50, 16777215))
		self.cameraLabel_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.cameraLabel_2.setObjectName(_fromUtf8("cameraLabel_2"))
		self.formLayout_5.setWidget(2, QtGui.QFormLayout.LabelRole, self.cameraLabel_2)

		self.f_camera = QtGui.QComboBox(self.groupBox_2)
		self.f_camera.setMinimumSize(QtCore.QSize(101, 0))
		self.f_camera.setEditable(True)
		self.f_camera.setInsertPolicy(QtGui.QComboBox.InsertAlphabetically)
		self.f_camera.setObjectName(_fromUtf8("f_camera"))
		self.formLayout_5.setWidget(2, QtGui.QFormLayout.FieldRole, self.f_camera)

		self.fStopLabel_2 = QtGui.QLabel(self.groupBox_2)
		self.fStopLabel_2.setEnabled(True)
		self.fStopLabel_2.setMinimumSize(QtCore.QSize(57, 0))
		self.fStopLabel_2.setMaximumSize(QtCore.QSize(50, 16777215))
		self.fStopLabel_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.fStopLabel_2.setObjectName(_fromUtf8("fStopLabel_2"))
		self.formLayout_5.setWidget(3, QtGui.QFormLayout.LabelRole, self.fStopLabel_2)

		self.f_aperture = QtGui.QComboBox(self.groupBox_2)
		self.f_aperture.setEnabled(True)
		self.f_aperture.setMinimumSize(QtCore.QSize(101, 0))
		self.f_aperture.setEditable(True)
		self.f_aperture.setInsertPolicy(QtGui.QComboBox.InsertAlphabetically)
		self.f_aperture.setObjectName(_fromUtf8("f_aperture"))
		self.f_aperture.addItem(_fromUtf8(""))
		self.f_aperture.setItemText(0, _fromUtf8(""))
		self.f_aperture.addItem(_fromUtf8(""))
		self.f_aperture.addItem(_fromUtf8(""))
		self.f_aperture.addItem(_fromUtf8(""))
		self.f_aperture.addItem(_fromUtf8(""))
		self.f_aperture.addItem(_fromUtf8(""))
		self.f_aperture.addItem(_fromUtf8(""))
		self.f_aperture.addItem(_fromUtf8(""))
		self.f_aperture.addItem(_fromUtf8(""))
		self.f_aperture.addItem(_fromUtf8(""))
		self.f_aperture.addItem(_fromUtf8(""))
		self.f_aperture.addItem(_fromUtf8(""))
		self.f_aperture.addItem(_fromUtf8(""))
		self.f_aperture.addItem(_fromUtf8(""))
		self.f_aperture.addItem(_fromUtf8(""))
		self.f_aperture.addItem(_fromUtf8(""))
		self.f_aperture.addItem(_fromUtf8(""))
		self.f_aperture.addItem(_fromUtf8(""))
		self.f_aperture.addItem(_fromUtf8(""))
		self.f_aperture.addItem(_fromUtf8(""))
		self.f_aperture.addItem(_fromUtf8(""))
		self.f_aperture.addItem(_fromUtf8(""))
		self.f_aperture.addItem(_fromUtf8(""))
		self.f_aperture.addItem(_fromUtf8(""))
		self.formLayout_5.setWidget(3, QtGui.QFormLayout.FieldRole, self.f_aperture)

		self.f_shutter = QtGui.QComboBox(self.groupBox_2)
		self.f_shutter.setEnabled(True)
		self.f_shutter.setEditable(True)
		self.f_shutter.setInsertPolicy(QtGui.QComboBox.InsertAlphabetically)
		self.f_shutter.setObjectName(_fromUtf8("f_shutter"))
		self.formLayout_5.setWidget(4, QtGui.QFormLayout.FieldRole, self.f_shutter)

		self.iSOLabel_2 = QtGui.QLabel(self.groupBox_2)
		self.iSOLabel_2.setEnabled(True)
		self.iSOLabel_2.setMinimumSize(QtCore.QSize(57, 0))
		self.iSOLabel_2.setMaximumSize(QtCore.QSize(50, 16777215))
		self.iSOLabel_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.iSOLabel_2.setObjectName(_fromUtf8("iSOLabel_2"))
		self.formLayout_5.setWidget(5, QtGui.QFormLayout.LabelRole, self.iSOLabel_2)

		self.f_iso = QtGui.QComboBox(self.groupBox_2)
		self.f_iso.setEnabled(True)
		self.f_iso.setEditable(True)
		self.f_iso.setInsertPolicy(QtGui.QComboBox.InsertAlphabetically)
		self.f_iso.setObjectName(_fromUtf8("f_iso"))
		self.f_iso.addItem(_fromUtf8(""))
		self.f_iso.setItemText(0, _fromUtf8(""))
		self.f_iso.addItem(_fromUtf8(""))
		self.f_iso.addItem(_fromUtf8(""))
		self.f_iso.addItem(_fromUtf8(""))
		self.f_iso.addItem(_fromUtf8(""))
		self.f_iso.addItem(_fromUtf8(""))
		self.f_iso.addItem(_fromUtf8(""))
		self.f_iso.addItem(_fromUtf8(""))
		self.f_iso.addItem(_fromUtf8(""))
		self.f_iso.addItem(_fromUtf8(""))
		self.formLayout_5.setWidget(5, QtGui.QFormLayout.FieldRole, self.f_iso)

		self.rotatedLabel = QtGui.QLabel(self.groupBox_2)
		self.rotatedLabel.setEnabled(True)
		self.rotatedLabel.setMinimumSize(QtCore.QSize(57, 0))
		self.rotatedLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.rotatedLabel.setObjectName(_fromUtf8("rotatedLabel"))
		self.formLayout_5.setWidget(6, QtGui.QFormLayout.LabelRole, self.rotatedLabel)

		self.rotatedCheckBox = QtGui.QCheckBox(self.groupBox_2)
		self.rotatedCheckBox.setEnabled(True)
		self.rotatedCheckBox.setObjectName(_fromUtf8("rotatedCheckBox"))
		self.formLayout_5.setWidget(6, QtGui.QFormLayout.FieldRole, self.rotatedCheckBox)

		self.shutterLabel_2 = QtGui.QLabel(self.groupBox_2)
		self.shutterLabel_2.setEnabled(True)
		self.shutterLabel_2.setMinimumSize(QtCore.QSize(57, 0))
		self.shutterLabel_2.setMaximumSize(QtCore.QSize(50, 16777215))
		self.shutterLabel_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.shutterLabel_2.setObjectName(_fromUtf8("shutterLabel_2"))
		self.formLayout_5.setWidget(4, QtGui.QFormLayout.LabelRole, self.shutterLabel_2)
		self.verticalLayout_2.addLayout(self.formLayout_5)

		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem1)
		self.horizontalLayout_2.addWidget(self.groupBox_2)
		self.verticalLayout.addLayout(self.horizontalLayout_2)

		self.retranslateUi(Form)
		self.f_iso.setCurrentIndex(3)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.b_finish_shot_2.setToolTip(_translate("Form", "Set the shoot task to Final, and all takes to Shoot Done", None))
		self.b_finish_shot_2.setStatusTip(_translate("Form", "Set the shoot task to Final, and all takes to Shoot Done", None))
		self.b_finish_shot_2.setText(_translate("Form", "Start Slate", None))
		self.b_finish_shot.setToolTip(_translate("Form", "Set the shoot task to Final, and all takes to Shoot Done", None))
		self.b_finish_shot.setStatusTip(_translate("Form", "Set the shoot task to Final, and all takes to Shoot Done", None))
		self.b_finish_shot.setText(_translate("Form", "Finish Slate", None))
		self.groupBox_4.setTitle(_translate("Form", "Shoot", None))
		self.unitLabel.setText(_translate("Form", "Unit", None))
		self.machineLabel.setText(_translate("Form", "Machine", None))
		self.lightSetupLabel.setText(_translate("Form", "Light Setup", None))
		self.f_light_setup.setText(_translate("Form", "u01_townSquare_001", None))
		self.shotLabel_3.setText(_translate("Form", "Animator", None))
		self.layerLabel_3.setText(_translate("Form", "D.o.P", None))
		self.f_lighting_camera.setItemText(1, _translate("Form", "Janne", None))
		self.f_lighting_camera.setItemText(2, _translate("Form", "Morten.S", None))
		self.takeLabel_3.setText(_translate("Form", "Cam Asst", None))
		self.f_camera_assistant.setItemText(1, _translate("Form", "Baard", None))
		self.f_camera_assistant.setItemText(2, _translate("Form", "Maren", None))
		self.groupBox_2.setTitle(_translate("Form", "Camera", None))
		self.lensLabel.setToolTip(_translate("Form", "Select the lens that is used. This must be entered manually.", None))
		self.lensLabel.setStatusTip(_translate("Form", "Select the lens that is used. This must be entered manually.", None))
		self.lensLabel.setText(_translate("Form", "Lens", None))
		self.f_lens.setToolTip(_translate("Form", "Select the lens that is used. This must be entered manually.", None))
		self.f_lens.setStatusTip(_translate("Form", "Select the lens that is used. This must be entered manually.", None))
		self.cameraLabel_2.setStatusTip(_translate("Form", "Select the camera that is used. This must be entered manually.", None))
		self.cameraLabel_2.setWhatsThis(_translate("Form", "Select the camera that is used. This must be entered manually.", None))
		self.cameraLabel_2.setText(_translate("Form", "Camera", None))
		self.f_camera.setStatusTip(_translate("Form", "Select the camera that is used. This must be entered manually.", None))
		self.f_camera.setWhatsThis(_translate("Form", "Select the camera that is used. This must be entered manually.", None))
		self.fStopLabel_2.setToolTip(_translate("Form", "F-Stop is extracted automatically from the Dragon take.xml file", None))
		self.fStopLabel_2.setStatusTip(_translate("Form", "F-Stop is extracted automatically from the Dragon take.xml file", None))
		self.fStopLabel_2.setText(_translate("Form", "F-Stop", None))
		self.f_aperture.setToolTip(_translate("Form", "F-Stop must be entered here when using manual lenses. Otherwise, it is extracted automatically from the Dragon take.xml file", None))
		self.f_aperture.setStatusTip(_translate("Form", "F-Stop must be entered here when using manual lenses. Otherwise, it is extracted automatically from the Dragon take.xml file", None))
		self.f_aperture.setItemText(1, _translate("Form", "1.8", None))
		self.f_aperture.setItemText(2, _translate("Form", "2.0", None))
		self.f_aperture.setItemText(3, _translate("Form", "2.2", None))
		self.f_aperture.setItemText(4, _translate("Form", "2.5", None))
		self.f_aperture.setItemText(5, _translate("Form", "2.8", None))
		self.f_aperture.setItemText(6, _translate("Form", "3.2", None))
		self.f_aperture.setItemText(7, _translate("Form", "3.5", None))
		self.f_aperture.setItemText(8, _translate("Form", "4.0", None))
		self.f_aperture.setItemText(9, _translate("Form", "4.5", None))
		self.f_aperture.setItemText(10, _translate("Form", "5.0", None))
		self.f_aperture.setItemText(11, _translate("Form", "5.6", None))
		self.f_aperture.setItemText(12, _translate("Form", "6.3", None))
		self.f_aperture.setItemText(13, _translate("Form", "7.1", None))
		self.f_aperture.setItemText(14, _translate("Form", "8.0", None))
		self.f_aperture.setItemText(15, _translate("Form", "9.0", None))
		self.f_aperture.setItemText(16, _translate("Form", "10", None))
		self.f_aperture.setItemText(17, _translate("Form", "11", None))
		self.f_aperture.setItemText(18, _translate("Form", "13", None))
		self.f_aperture.setItemText(19, _translate("Form", "14", None))
		self.f_aperture.setItemText(20, _translate("Form", "16", None))
		self.f_aperture.setItemText(21, _translate("Form", "18", None))
		self.f_aperture.setItemText(22, _translate("Form", "20", None))
		self.f_aperture.setItemText(23, _translate("Form", "22", None))
		self.iSOLabel_2.setToolTip(_translate("Form", "ISO is extracted automatically from the Dragon take.xml file", None))
		self.iSOLabel_2.setStatusTip(_translate("Form", "ISO is extracted automatically from the Dragon take.xml file", None))
		self.iSOLabel_2.setText(_translate("Form", "ISO", None))
		self.f_iso.setItemText(1, _translate("Form", "100", None))
		self.f_iso.setItemText(2, _translate("Form", "125", None))
		self.f_iso.setItemText(3, _translate("Form", "160", None))
		self.f_iso.setItemText(4, _translate("Form", "200", None))
		self.f_iso.setItemText(5, _translate("Form", "250", None))
		self.f_iso.setItemText(6, _translate("Form", "320", None))
		self.f_iso.setItemText(7, _translate("Form", "400", None))
		self.f_iso.setItemText(8, _translate("Form", "800", None))
		self.f_iso.setItemText(9, _translate("Form", "1600", None))
		self.rotatedLabel.setText(_translate("Form", "Rotated", None))
		self.shutterLabel_2.setToolTip(_translate("Form", "Shutter is extracted automatically from the Dragon take.xml file", None))
		self.shutterLabel_2.setStatusTip(_translate("Form", "Shutter is extracted automatically from the Dragon take.xml file", None))
		self.shutterLabel_2.setText(_translate("Form", "Focus Dist", None))

from qshot.thumbnail.widgets import FilmStripButton

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

