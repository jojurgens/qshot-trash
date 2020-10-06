
from qshot import PACKAGE_ROOT
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text

_translate = tr

utf8 = unicode

utf = unicode

_fromUtf8 = unicode

class Ui_MainWindow(object):

	def __getitem__(self, key):
		return self.__dict__[key]

	def setupUi(self, MainWindow):
		MainWindow.setObjectName(_fromUtf8("MainWindow"))

		self.centralwidget = QtGui.QWidget(MainWindow)
		self.centralwidget.setObjectName(_fromUtf8("centralwidget"))

		self.verticalLayout_5 = QtGui.QVBoxLayout(self.centralwidget)
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.label_shotname = QtGui.QLabel(self.centralwidget)
		self.label_shotname.setMinimumSize(QtCore.QSize(168, 0))
		self.label_shotname.setMaximumSize(QtCore.QSize(152, 16777215))

		font = QtGui.QFont()
		font.setPointSize(15)
		font.setBold(True)
		font.setWeight(75)
		self.label_shotname.setFont(font)
		self.label_shotname.setFocusPolicy(QtCore.Qt.NoFocus)
		self.label_shotname.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft)
		self.label_shotname.setObjectName(_fromUtf8("label_shotname"))
		self.horizontalLayout_4.addWidget(self.label_shotname)

		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_4.addItem(spacerItem)
		self.verticalLayout_5.addLayout(self.horizontalLayout_4)

		self.horizontalLayout_6 = QtGui.QHBoxLayout()
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		self.verticalLayout_4 = QtGui.QVBoxLayout()
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.button_shoot = FilmStripButton(self.centralwidget)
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

		self.b_finish_shot_2 = QtGui.QPushButton(self.centralwidget)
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

		self.b_finish_shot = QtGui.QPushButton(self.centralwidget)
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

		self.comboBox = QtGui.QComboBox(self.centralwidget)
		self.comboBox.setObjectName(_fromUtf8("comboBox"))
		self.verticalLayout_3.addWidget(self.comboBox)
		self.horizontalLayout_3.addLayout(self.verticalLayout_3)
		self.verticalLayout_4.addLayout(self.horizontalLayout_3)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.groupBox_4 = QtGui.QGroupBox(self.centralwidget)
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

		self.unitSpinBox = QtGui.QSpinBox(self.groupBox_4)
		self.unitSpinBox.setObjectName(_fromUtf8("unitSpinBox"))
		self.formLayout_2.setWidget(0, QtGui.QFormLayout.FieldRole, self.unitSpinBox)

		self.machineLabel = QtGui.QLabel(self.groupBox_4)
		self.machineLabel.setObjectName(_fromUtf8("machineLabel"))
		self.formLayout_2.setWidget(1, QtGui.QFormLayout.LabelRole, self.machineLabel)

		self.machineComboBox = QtGui.QComboBox(self.groupBox_4)
		self.machineComboBox.setEditable(True)
		self.machineComboBox.setObjectName(_fromUtf8("machineComboBox"))
		self.formLayout_2.setWidget(1, QtGui.QFormLayout.FieldRole, self.machineComboBox)

		self.lightSetupLabel = QtGui.QLabel(self.groupBox_4)
		self.lightSetupLabel.setObjectName(_fromUtf8("lightSetupLabel"))
		self.formLayout_2.setWidget(2, QtGui.QFormLayout.LabelRole, self.lightSetupLabel)

		self.lightSetupLineEdit = QtGui.QLineEdit(self.groupBox_4)
		self.lightSetupLineEdit.setObjectName(_fromUtf8("lightSetupLineEdit"))
		self.formLayout_2.setWidget(2, QtGui.QFormLayout.FieldRole, self.lightSetupLineEdit)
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

		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_12.addItem(spacerItem1)
		self.horizontalLayout_2.addWidget(self.groupBox_4)

		self.groupBox_2 = QtGui.QGroupBox(self.centralwidget)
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

		self.shutterLabel_2 = QtGui.QLabel(self.groupBox_2)
		self.shutterLabel_2.setEnabled(True)
		self.shutterLabel_2.setMinimumSize(QtCore.QSize(57, 0))
		self.shutterLabel_2.setMaximumSize(QtCore.QSize(50, 16777215))
		self.shutterLabel_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.shutterLabel_2.setObjectName(_fromUtf8("shutterLabel_2"))
		self.formLayout_5.setWidget(4, QtGui.QFormLayout.LabelRole, self.shutterLabel_2)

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
		self.verticalLayout_2.addLayout(self.formLayout_5)

		spacerItem2 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem2)
		self.horizontalLayout_2.addWidget(self.groupBox_2)
		self.verticalLayout_4.addLayout(self.horizontalLayout_2)

		spacerItem3 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_4.addItem(spacerItem3)

		self.uglyOldShitBox = QtGui.QGroupBox(self.centralwidget)
		self.uglyOldShitBox.setMinimumSize(QtCore.QSize(204, 0))
		self.uglyOldShitBox.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.uglyOldShitBox.setObjectName(_fromUtf8("uglyOldShitBox"))

		self.horizontalLayout_7 = QtGui.QHBoxLayout(self.uglyOldShitBox)
		self.horizontalLayout_7.setObjectName(_fromUtf8("horizontalLayout_7"))

		self.verticalLayout_8 = QtGui.QVBoxLayout()
		self.verticalLayout_8.setObjectName(_fromUtf8("verticalLayout_8"))

		self.horizontalLayout_8 = QtGui.QHBoxLayout()
		self.horizontalLayout_8.setObjectName(_fromUtf8("horizontalLayout_8"))

		self.mode_create = QtGui.QRadioButton(self.uglyOldShitBox)
		self.mode_create.setFocusPolicy(QtCore.Qt.NoFocus)
		self.mode_create.setChecked(True)
		self.mode_create.setObjectName(_fromUtf8("mode_create"))
		self.horizontalLayout_8.addWidget(self.mode_create)

		self.mode_edit = QtGui.QRadioButton(self.uglyOldShitBox)
		self.mode_edit.setFocusPolicy(QtCore.Qt.NoFocus)
		self.mode_edit.setObjectName(_fromUtf8("mode_edit"))
		self.horizontalLayout_8.addWidget(self.mode_edit)

		spacerItem4 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_8.addItem(spacerItem4)
		self.verticalLayout_8.addLayout(self.horizontalLayout_8)

		self.take_combo = QtGui.QComboBox(self.uglyOldShitBox)
		self.take_combo.setEnabled(False)
		self.take_combo.setMinimumSize(QtCore.QSize(174, 0))
		self.take_combo.setFocusPolicy(QtCore.Qt.NoFocus)
		self.take_combo.setObjectName(_fromUtf8("take_combo"))
		self.verticalLayout_8.addWidget(self.take_combo)

		self.f_take_id = QtGui.QLineEdit(self.uglyOldShitBox)
		self.f_take_id.setEnabled(False)
		self.f_take_id.setMaximumSize(QtCore.QSize(40, 16777215))
		self.f_take_id.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_take_id.setObjectName(_fromUtf8("f_take_id"))
		self.verticalLayout_8.addWidget(self.f_take_id)

		self.f_shot_id = QtGui.QLineEdit(self.uglyOldShitBox)
		self.f_shot_id.setEnabled(False)
		self.f_shot_id.setMaximumSize(QtCore.QSize(40, 16777215))
		self.f_shot_id.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_shot_id.setObjectName(_fromUtf8("f_shot_id"))
		self.verticalLayout_8.addWidget(self.f_shot_id)
		self.horizontalLayout_7.addLayout(self.verticalLayout_8)

		self.formLayout_6 = QtGui.QFormLayout()
		self.formLayout_6.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_6.setObjectName(_fromUtf8("formLayout_6"))

		self.layerLabel = QtGui.QLabel(self.uglyOldShitBox)
		self.layerLabel.setMinimumSize(QtCore.QSize(51, 0))
		self.layerLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.layerLabel.setObjectName(_fromUtf8("layerLabel"))
		self.formLayout_6.setWidget(1, QtGui.QFormLayout.LabelRole, self.layerLabel)

		self.f_layer = QtGui.QComboBox(self.uglyOldShitBox)
		self.f_layer.setEditable(True)
		self.f_layer.setObjectName(_fromUtf8("f_layer"))
		self.f_layer.addItem(_fromUtf8(""))
		self.f_layer.setItemText(0, _fromUtf8(""))
		self.f_layer.addItem(_fromUtf8(""))
		self.f_layer.addItem(_fromUtf8(""))
		self.f_layer.addItem(_fromUtf8(""))
		self.f_layer.addItem(_fromUtf8(""))
		self.f_layer.addItem(_fromUtf8(""))
		self.f_layer.addItem(_fromUtf8(""))
		self.f_layer.setItemText(6, _fromUtf8(""))
		self.f_layer.addItem(_fromUtf8(""))
		self.f_layer.addItem(_fromUtf8(""))
		self.f_layer.addItem(_fromUtf8(""))
		self.f_layer.addItem(_fromUtf8(""))
		self.f_layer.addItem(_fromUtf8(""))
		self.f_layer.addItem(_fromUtf8(""))
		self.f_layer.addItem(_fromUtf8(""))
		self.f_layer.addItem(_fromUtf8(""))
		self.formLayout_6.setWidget(1, QtGui.QFormLayout.FieldRole, self.f_layer)

		self.takeLabel = QtGui.QLabel(self.uglyOldShitBox)
		self.takeLabel.setMinimumSize(QtCore.QSize(51, 0))
		self.takeLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.takeLabel.setObjectName(_fromUtf8("takeLabel"))
		self.formLayout_6.setWidget(2, QtGui.QFormLayout.LabelRole, self.takeLabel)

		self.f_takenum = QtGui.QSpinBox(self.uglyOldShitBox)
		self.f_takenum.setToolTip(_fromUtf8(""))
		self.f_takenum.setStatusTip(_fromUtf8(""))
		self.f_takenum.setMinimum(1)
		self.f_takenum.setObjectName(_fromUtf8("f_takenum"))
		self.formLayout_6.setWidget(2, QtGui.QFormLayout.FieldRole, self.f_takenum)

		self.l_local_shoot = QtGui.QLabel(self.uglyOldShitBox)
		self.l_local_shoot.setEnabled(False)
		self.l_local_shoot.setObjectName(_fromUtf8("l_local_shoot"))
		self.formLayout_6.setWidget(3, QtGui.QFormLayout.LabelRole, self.l_local_shoot)

		self.cb_local_shoot = QtGui.QCheckBox(self.uglyOldShitBox)
		self.cb_local_shoot.setEnabled(False)
		self.cb_local_shoot.setChecked(False)
		self.cb_local_shoot.setObjectName(_fromUtf8("cb_local_shoot"))
		self.formLayout_6.setWidget(3, QtGui.QFormLayout.FieldRole, self.cb_local_shoot)

		self.cb_force_launch = QtGui.QCheckBox(self.uglyOldShitBox)
		self.cb_force_launch.setEnabled(True)
		self.cb_force_launch.setObjectName(_fromUtf8("cb_force_launch"))
		self.formLayout_6.setWidget(5, QtGui.QFormLayout.FieldRole, self.cb_force_launch)

		self.cb_auto_launch = QtGui.QCheckBox(self.uglyOldShitBox)
		self.cb_auto_launch.setEnabled(True)
		self.cb_auto_launch.setChecked(True)
		self.cb_auto_launch.setObjectName(_fromUtf8("cb_auto_launch"))
		self.formLayout_6.setWidget(4, QtGui.QFormLayout.FieldRole, self.cb_auto_launch)
		self.horizontalLayout_7.addLayout(self.formLayout_6)
		self.verticalLayout_4.addWidget(self.uglyOldShitBox)
		self.horizontalLayout_6.addLayout(self.verticalLayout_4)

		self.line = QtGui.QFrame(self.centralwidget)
		self.line.setFrameShape(QtGui.QFrame.VLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))
		self.horizontalLayout_6.addWidget(self.line)

		self.groupBox = QtGui.QGroupBox(self.centralwidget)
		self.groupBox.setObjectName(_fromUtf8("groupBox"))

		self.verticalLayout = QtGui.QVBoxLayout(self.groupBox)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.treeWidget = QtGui.QTreeWidget(self.groupBox)
		self.treeWidget.setAlternatingRowColors(True)
		self.treeWidget.setObjectName(_fromUtf8("treeWidget"))

		item_0 = QtGui.QTreeWidgetItem(self.treeWidget)

		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8(":/status_shotgun/apr")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		item_0.setIcon(0, icon1)

		item_0 = QtGui.QTreeWidgetItem(self.treeWidget)

		brush = QtGui.QBrush(QtGui.QColor(136, 136, 136))
		brush.setStyle(QtCore.Qt.NoBrush)
		item_0.setBackground(1, brush)

		item_0 = QtGui.QTreeWidgetItem(self.treeWidget)

		item_0 = QtGui.QTreeWidgetItem(self.treeWidget)

		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(_fromUtf8(":/status_shotgun/rej")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		item_0.setIcon(0, icon2)

		item_0 = QtGui.QTreeWidgetItem(self.treeWidget)

		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(_fromUtf8(":/status_shotgun/ip")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		item_0.setIcon(0, icon3)

		item_0 = QtGui.QTreeWidgetItem(self.treeWidget)
		item_0.setIcon(0, icon1)

		item_0 = QtGui.QTreeWidgetItem(self.treeWidget)

		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(_fromUtf8(":/status_shotgun/ign")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		item_0.setIcon(0, icon4)
		self.treeWidget.header().setVisible(True)
		self.verticalLayout.addWidget(self.treeWidget)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.b_add = QtGui.QPushButton(self.groupBox)
		self.b_add.setMinimumSize(QtCore.QSize(100, 30))
		self.b_add.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_add.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.b_add.setObjectName(_fromUtf8("b_add"))
		self.horizontalLayout.addWidget(self.b_add)

		self.b_create = QtGui.QPushButton(self.groupBox)
		self.b_create.setMinimumSize(QtCore.QSize(100, 30))
		self.b_create.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_create.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: #4479BA;\n"
"    color:  white;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.b_create.setObjectName(_fromUtf8("b_create"))
		self.horizontalLayout.addWidget(self.b_create)
		self.verticalLayout.addLayout(self.horizontalLayout)

		self.line_2 = QtGui.QFrame(self.groupBox)
		self.line_2.setFrameShape(QtGui.QFrame.HLine)
		self.line_2.setFrameShadow(QtGui.QFrame.Sunken)
		self.line_2.setObjectName(_fromUtf8("line_2"))
		self.verticalLayout.addWidget(self.line_2)

		self.horizontalLayout_11 = QtGui.QHBoxLayout()
		self.horizontalLayout_11.setObjectName(_fromUtf8("horizontalLayout_11"))

		self.b_reject = QtGui.QPushButton(self.groupBox)
		self.b_reject.setEnabled(True)
		self.b_reject.setMinimumSize(QtCore.QSize(57, 30))
		self.b_reject.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_reject.setStyleSheet(_fromUtf8("QPushButton {\n"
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
"    background: red;\n"
"	color: white;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.b_reject.setCheckable(True)
		self.b_reject.setObjectName(_fromUtf8("b_reject"))
		self.horizontalLayout_11.addWidget(self.b_reject)

		self.b_omit = QtGui.QPushButton(self.groupBox)
		self.b_omit.setMinimumSize(QtCore.QSize(57, 30))
		self.b_omit.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_omit.setStyleSheet(_fromUtf8("QPushButton {\n"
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
"    background: red;\n"
"	color: white;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.b_omit.setCheckable(True)
		self.b_omit.setObjectName(_fromUtf8("b_omit"))
		self.horizontalLayout_11.addWidget(self.b_omit)

		self.b_approve = QtGui.QPushButton(self.groupBox)
		self.b_approve.setMinimumSize(QtCore.QSize(80, 30))
		self.b_approve.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_approve.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.b_approve.setCheckable(True)
		self.b_approve.setObjectName(_fromUtf8("b_approve"))
		self.horizontalLayout_11.addWidget(self.b_approve)
		self.verticalLayout.addLayout(self.horizontalLayout_11)

		self.line_4 = QtGui.QFrame(self.groupBox)
		self.line_4.setFrameShape(QtGui.QFrame.HLine)
		self.line_4.setFrameShadow(QtGui.QFrame.Sunken)
		self.line_4.setObjectName(_fromUtf8("line_4"))
		self.verticalLayout.addWidget(self.line_4)

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.b_open_dir = QtGui.QPushButton(self.groupBox)
		self.b_open_dir.setMinimumSize(QtCore.QSize(100, 30))
		self.b_open_dir.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_open_dir.setStyleSheet(_fromUtf8("QPushButton {\n"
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

		icon5 = QtGui.QIcon()
		icon5.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../qshot/icons/fileicons/folders/folder_open.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_open_dir.setIcon(icon5)
		self.b_open_dir.setObjectName(_fromUtf8("b_open_dir"))
		self.horizontalLayout_5.addWidget(self.b_open_dir)

		self.b_dragon_2 = QtGui.QPushButton(self.groupBox)
		self.b_dragon_2.setMinimumSize(QtCore.QSize(100, 30))
		self.b_dragon_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_dragon_2.setStyleSheet(_fromUtf8("QPushButton {\n"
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

		icon6 = QtGui.QIcon()
		icon6.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../qshot/icons/logos/dragonframe.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_dragon_2.setIcon(icon6)
		self.b_dragon_2.setObjectName(_fromUtf8("b_dragon_2"))
		self.horizontalLayout_5.addWidget(self.b_dragon_2)
		self.verticalLayout.addLayout(self.horizontalLayout_5)
		self.horizontalLayout_6.addWidget(self.groupBox)
		self.verticalLayout_5.addLayout(self.horizontalLayout_6)

		self.verticalLayout_13 = QtGui.QVBoxLayout()
		self.verticalLayout_13.setObjectName(_fromUtf8("verticalLayout_13"))

		self.horizontalLayout_14 = QtGui.QHBoxLayout()
		self.horizontalLayout_14.setObjectName(_fromUtf8("horizontalLayout_14"))

		self.label_local_shoot_2 = QtGui.QLabel(self.centralwidget)
		self.label_local_shoot_2.setMinimumSize(QtCore.QSize(75, 0))

		font = QtGui.QFont()
		font.setBold(True)
		font.setWeight(75)
		self.label_local_shoot_2.setFont(font)
		self.label_local_shoot_2.setStyleSheet(_fromUtf8("color: rgb(153, 153, 153)"))
		self.label_local_shoot_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_local_shoot_2.setObjectName(_fromUtf8("label_local_shoot_2"))
		self.horizontalLayout_14.addWidget(self.label_local_shoot_2)

		self.f_path = QtGui.QLineEdit(self.centralwidget)
		self.f_path.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_path.setStyleSheet(_fromUtf8("color: rgb(173, 173, 173);\n"
"background-color:   transparent;"))
		self.f_path.setFrame(False)
		self.f_path.setReadOnly(True)
		self.f_path.setObjectName(_fromUtf8("f_path"))
		self.horizontalLayout_14.addWidget(self.f_path)
		self.verticalLayout_13.addLayout(self.horizontalLayout_14)

		self.horizontalLayout_15 = QtGui.QHBoxLayout()
		self.horizontalLayout_15.setObjectName(_fromUtf8("horizontalLayout_15"))

		self.label_server_shoot_2 = QtGui.QLabel(self.centralwidget)
		self.label_server_shoot_2.setMinimumSize(QtCore.QSize(75, 0))

		font = QtGui.QFont()
		font.setBold(True)
		font.setWeight(75)
		self.label_server_shoot_2.setFont(font)
		self.label_server_shoot_2.setStyleSheet(_fromUtf8("color: rgb(153, 153, 153)"))
		self.label_server_shoot_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_server_shoot_2.setObjectName(_fromUtf8("label_server_shoot_2"))
		self.horizontalLayout_15.addWidget(self.label_server_shoot_2)

		self.f_path_server = QtGui.QLineEdit(self.centralwidget)
		self.f_path_server.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_path_server.setStyleSheet(_fromUtf8("color: rgb(173, 173, 173);\n"
"background-color:   transparent;"))
		self.f_path_server.setText(_fromUtf8(""))
		self.f_path_server.setFrame(False)
		self.f_path_server.setReadOnly(True)
		self.f_path_server.setObjectName(_fromUtf8("f_path_server"))
		self.horizontalLayout_15.addWidget(self.f_path_server)
		self.verticalLayout_13.addLayout(self.horizontalLayout_15)
		self.verticalLayout_5.addLayout(self.verticalLayout_13)
		MainWindow.setCentralWidget(self.centralwidget)

		self.menubar = QtGui.QMenuBar(MainWindow)
		self.menubar.setGeometry(QtCore.QRect(0, 0, 633, 21))
		self.menubar.setObjectName(_fromUtf8("menubar"))
		MainWindow.setMenuBar(self.menubar)

		self.statusbar = QtGui.QStatusBar(MainWindow)
		self.statusbar.setObjectName(_fromUtf8("statusbar"))
		MainWindow.setStatusBar(self.statusbar)

		self.retranslateUi(MainWindow)
		self.f_iso.setCurrentIndex(3)
		QtCore.QMetaObject.connectSlotsByName(MainWindow)

	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(_translate("MainWindow", "MainWindow", None))
		self.label_shotname.setText(_translate("MainWindow", "Slate 0001", None))
		self.b_finish_shot_2.setToolTip(_translate("MainWindow", "Set the shoot task to Final, and all takes to Shoot Done", None))
		self.b_finish_shot_2.setStatusTip(_translate("MainWindow", "Set the shoot task to Final, and all takes to Shoot Done", None))
		self.b_finish_shot_2.setText(_translate("MainWindow", "Start Slate", None))
		self.b_finish_shot.setToolTip(_translate("MainWindow", "Set the shoot task to Final, and all takes to Shoot Done", None))
		self.b_finish_shot.setStatusTip(_translate("MainWindow", "Set the shoot task to Final, and all takes to Shoot Done", None))
		self.b_finish_shot.setText(_translate("MainWindow", "Finish Slate", None))
		self.groupBox_4.setTitle(_translate("MainWindow", "Shoot", None))
		self.unitLabel.setText(_translate("MainWindow", "Unit", None))
		self.machineLabel.setText(_translate("MainWindow", "Machine", None))
		self.lightSetupLabel.setText(_translate("MainWindow", "Light Setup", None))
		self.lightSetupLineEdit.setText(_translate("MainWindow", "u01_townSquare_001", None))
		self.shotLabel_3.setText(_translate("MainWindow", "Animator", None))
		self.layerLabel_3.setText(_translate("MainWindow", "D.o.P", None))
		self.f_lighting_camera.setItemText(1, _translate("MainWindow", "Janne", None))
		self.f_lighting_camera.setItemText(2, _translate("MainWindow", "Morten.S", None))
		self.takeLabel_3.setText(_translate("MainWindow", "Cam Asst", None))
		self.f_camera_assistant.setItemText(1, _translate("MainWindow", "Baard", None))
		self.f_camera_assistant.setItemText(2, _translate("MainWindow", "Maren", None))
		self.groupBox_2.setTitle(_translate("MainWindow", "Camera", None))
		self.lensLabel.setToolTip(_translate("MainWindow", "Select the lens that is used. This must be entered manually.", None))
		self.lensLabel.setStatusTip(_translate("MainWindow", "Select the lens that is used. This must be entered manually.", None))
		self.lensLabel.setText(_translate("MainWindow", "Lens", None))
		self.f_lens.setToolTip(_translate("MainWindow", "Select the lens that is used. This must be entered manually.", None))
		self.f_lens.setStatusTip(_translate("MainWindow", "Select the lens that is used. This must be entered manually.", None))
		self.cameraLabel_2.setStatusTip(_translate("MainWindow", "Select the camera that is used. This must be entered manually.", None))
		self.cameraLabel_2.setWhatsThis(_translate("MainWindow", "Select the camera that is used. This must be entered manually.", None))
		self.cameraLabel_2.setText(_translate("MainWindow", "Camera", None))
		self.f_camera.setStatusTip(_translate("MainWindow", "Select the camera that is used. This must be entered manually.", None))
		self.f_camera.setWhatsThis(_translate("MainWindow", "Select the camera that is used. This must be entered manually.", None))
		self.fStopLabel_2.setToolTip(_translate("MainWindow", "F-Stop is extracted automatically from the Dragon take.xml file", None))
		self.fStopLabel_2.setStatusTip(_translate("MainWindow", "F-Stop is extracted automatically from the Dragon take.xml file", None))
		self.fStopLabel_2.setText(_translate("MainWindow", "F-Stop", None))
		self.f_aperture.setToolTip(_translate("MainWindow", "F-Stop must be entered here when using manual lenses. Otherwise, it is extracted automatically from the Dragon take.xml file", None))
		self.f_aperture.setStatusTip(_translate("MainWindow", "F-Stop must be entered here when using manual lenses. Otherwise, it is extracted automatically from the Dragon take.xml file", None))
		self.f_aperture.setItemText(1, _translate("MainWindow", "1.8", None))
		self.f_aperture.setItemText(2, _translate("MainWindow", "2.0", None))
		self.f_aperture.setItemText(3, _translate("MainWindow", "2.2", None))
		self.f_aperture.setItemText(4, _translate("MainWindow", "2.5", None))
		self.f_aperture.setItemText(5, _translate("MainWindow", "2.8", None))
		self.f_aperture.setItemText(6, _translate("MainWindow", "3.2", None))
		self.f_aperture.setItemText(7, _translate("MainWindow", "3.5", None))
		self.f_aperture.setItemText(8, _translate("MainWindow", "4.0", None))
		self.f_aperture.setItemText(9, _translate("MainWindow", "4.5", None))
		self.f_aperture.setItemText(10, _translate("MainWindow", "5.0", None))
		self.f_aperture.setItemText(11, _translate("MainWindow", "5.6", None))
		self.f_aperture.setItemText(12, _translate("MainWindow", "6.3", None))
		self.f_aperture.setItemText(13, _translate("MainWindow", "7.1", None))
		self.f_aperture.setItemText(14, _translate("MainWindow", "8.0", None))
		self.f_aperture.setItemText(15, _translate("MainWindow", "9.0", None))
		self.f_aperture.setItemText(16, _translate("MainWindow", "10", None))
		self.f_aperture.setItemText(17, _translate("MainWindow", "11", None))
		self.f_aperture.setItemText(18, _translate("MainWindow", "13", None))
		self.f_aperture.setItemText(19, _translate("MainWindow", "14", None))
		self.f_aperture.setItemText(20, _translate("MainWindow", "16", None))
		self.f_aperture.setItemText(21, _translate("MainWindow", "18", None))
		self.f_aperture.setItemText(22, _translate("MainWindow", "20", None))
		self.f_aperture.setItemText(23, _translate("MainWindow", "22", None))
		self.shutterLabel_2.setToolTip(_translate("MainWindow", "Shutter is extracted automatically from the Dragon take.xml file", None))
		self.shutterLabel_2.setStatusTip(_translate("MainWindow", "Shutter is extracted automatically from the Dragon take.xml file", None))
		self.shutterLabel_2.setText(_translate("MainWindow", "Focus Dist", None))
		self.iSOLabel_2.setToolTip(_translate("MainWindow", "ISO is extracted automatically from the Dragon take.xml file", None))
		self.iSOLabel_2.setStatusTip(_translate("MainWindow", "ISO is extracted automatically from the Dragon take.xml file", None))
		self.iSOLabel_2.setText(_translate("MainWindow", "ISO", None))
		self.f_iso.setItemText(1, _translate("MainWindow", "100", None))
		self.f_iso.setItemText(2, _translate("MainWindow", "125", None))
		self.f_iso.setItemText(3, _translate("MainWindow", "160", None))
		self.f_iso.setItemText(4, _translate("MainWindow", "200", None))
		self.f_iso.setItemText(5, _translate("MainWindow", "250", None))
		self.f_iso.setItemText(6, _translate("MainWindow", "320", None))
		self.f_iso.setItemText(7, _translate("MainWindow", "400", None))
		self.f_iso.setItemText(8, _translate("MainWindow", "800", None))
		self.f_iso.setItemText(9, _translate("MainWindow", "1600", None))
		self.rotatedLabel.setText(_translate("MainWindow", "Rotated", None))
		self.uglyOldShitBox.setTitle(_translate("MainWindow", "Select Take", None))
		self.mode_create.setText(_translate("MainWindow", "Create", None))
		self.mode_edit.setText(_translate("MainWindow", "Edit", None))
		self.take_combo.setToolTip(_translate("MainWindow", "Select an existing take to edit", None))
		self.take_combo.setStatusTip(_translate("MainWindow", "Select an existing take to edit", None))
		self.f_take_id.setPlaceholderText(_translate("MainWindow", "take id", None))
		self.f_shot_id.setPlaceholderText(_translate("MainWindow", "shot id", None))
		self.layerLabel.setText(_translate("MainWindow", "Layer", None))
		self.f_layer.setItemText(1, _translate("MainWindow", "main", None))
		self.f_layer.setItemText(2, _translate("MainWindow", "black", None))
		self.f_layer.setItemText(3, _translate("MainWindow", "ball", None))
		self.f_layer.setItemText(4, _translate("MainWindow", "chroma", None))
		self.f_layer.setItemText(5, _translate("MainWindow", "lightref", None))
		self.f_layer.setItemText(7, _translate("MainWindow", "anim1", None))
		self.f_layer.setItemText(8, _translate("MainWindow", "anim2", None))
		self.f_layer.setItemText(9, _translate("MainWindow", "clean1", None))
		self.f_layer.setItemText(10, _translate("MainWindow", "bg1", None))
		self.f_layer.setItemText(11, _translate("MainWindow", "bg2", None))
		self.f_layer.setItemText(12, _translate("MainWindow", "fg1", None))
		self.f_layer.setItemText(13, _translate("MainWindow", "fg2", None))
		self.f_layer.setItemText(14, _translate("MainWindow", "chkb", None))
		self.takeLabel.setText(_translate("MainWindow", "Take", None))
		self.l_local_shoot.setText(_translate("MainWindow", "Local Shoot", None))
		self.cb_force_launch.setToolTip(_translate("MainWindow", "Crash Dragonframe in order to force launching the new take when it has been created", None))
		self.cb_force_launch.setStatusTip(_translate("MainWindow", "Crash Dragonframe in order to force launching the new take when it has been created", None))
		self.cb_force_launch.setText(_translate("MainWindow", "Force Launch", None))
		self.cb_auto_launch.setToolTip(_translate("MainWindow", "Launch take in Dragonframe as soon as it has been created", None))
		self.cb_auto_launch.setStatusTip(_translate("MainWindow", "Launch take in Dragonframe as soon as it has been created", None))
		self.cb_auto_launch.setText(_translate("MainWindow", "Auto Launch", None))
		self.groupBox.setTitle(_translate("MainWindow", "Takes", None))
		self.treeWidget.headerItem().setText(1, _translate("MainWindow", "Name", None))
		self.treeWidget.headerItem().setText(2, _translate("MainWindow", "Version", None))
		self.treeWidget.headerItem().setText(3, _translate("MainWindow", "Exposures", None))

		__sortingEnabled = self.treeWidget.isSortingEnabled()
		self.treeWidget.setSortingEnabled(False)
		self.treeWidget.topLevelItem(0).setText(1, _translate("MainWindow", "Beauty", None))
		self.treeWidget.topLevelItem(0).setText(2, _translate("MainWindow", "1", None))
		self.treeWidget.topLevelItem(0).setText(3, _translate("MainWindow", "3", None))
		self.treeWidget.topLevelItem(1).setText(1, _translate("MainWindow", "Fg", None))
		self.treeWidget.topLevelItem(1).setText(2, _translate("MainWindow", "1", None))
		self.treeWidget.topLevelItem(1).setText(3, _translate("MainWindow", "1", None))
		self.treeWidget.topLevelItem(2).setText(1, _translate("MainWindow", "Bg", None))
		self.treeWidget.topLevelItem(2).setText(2, _translate("MainWindow", "1", None))
		self.treeWidget.topLevelItem(2).setText(3, _translate("MainWindow", "1", None))
		self.treeWidget.topLevelItem(3).setText(1, _translate("MainWindow", "BlueScreen", None))
		self.treeWidget.topLevelItem(3).setText(2, _translate("MainWindow", "1", None))
		self.treeWidget.topLevelItem(3).setText(3, _translate("MainWindow", "1", None))
		self.treeWidget.topLevelItem(4).setText(1, _translate("MainWindow", "Bluescreen", None))
		self.treeWidget.topLevelItem(4).setText(2, _translate("MainWindow", "2", None))
		self.treeWidget.topLevelItem(4).setText(3, _translate("MainWindow", "1", None))
		self.treeWidget.topLevelItem(5).setText(1, _translate("MainWindow", "HDRI", None))
		self.treeWidget.topLevelItem(5).setText(2, _translate("MainWindow", "1", None))
		self.treeWidget.topLevelItem(5).setText(3, _translate("MainWindow", "1", None))
		self.treeWidget.topLevelItem(6).setText(1, _translate("MainWindow", "Shadows", None))
		self.treeWidget.setSortingEnabled(__sortingEnabled)
		self.b_add.setToolTip(_translate("MainWindow", "Launch take in DragonFrame", None))
		self.b_add.setStatusTip(_translate("MainWindow", "Launch take in DragonFrame", None))
		self.b_add.setText(_translate("MainWindow", "Add", None))
		self.b_create.setToolTip(_translate("MainWindow", "Create the Dragon take folder, and add the take to Qshot", None))
		self.b_create.setStatusTip(_translate("MainWindow", "Create the Dragon take folder, and add the take to Qshot", None))
		self.b_create.setText(_translate("MainWindow", "Create", None))
		self.b_reject.setToolTip(_translate("MainWindow", "Set the current take to Rejected", None))
		self.b_reject.setStatusTip(_translate("MainWindow", "Set the current take to Rejected", None))
		self.b_reject.setText(_translate("MainWindow", "Reject", None))
		self.b_omit.setToolTip(_translate("MainWindow", "Set the current take to Omit", None))
		self.b_omit.setStatusTip(_translate("MainWindow", "Set the current take to Omit", None))
		self.b_omit.setText(_translate("MainWindow", "Omit", None))
		self.b_approve.setToolTip(_translate("MainWindow", "Set the shoot task to Approved", None))
		self.b_approve.setStatusTip(_translate("MainWindow", "Set the shoot task to Approved", None))
		self.b_approve.setText(_translate("MainWindow", "Approve", None))
		self.b_open_dir.setToolTip(_translate("MainWindow", "Launch take in DragonFrame", None))
		self.b_open_dir.setStatusTip(_translate("MainWindow", "Launch take in DragonFrame", None))
		self.b_open_dir.setText(_translate("MainWindow", "Open Folder", None))
		self.b_dragon_2.setToolTip(_translate("MainWindow", "Launch take in DragonFrame", None))
		self.b_dragon_2.setStatusTip(_translate("MainWindow", "Launch take in DragonFrame", None))
		self.b_dragon_2.setText(_translate("MainWindow", "Launch", None))
		self.label_local_shoot_2.setText(_translate("MainWindow", "Local Path:", None))
		self.label_server_shoot_2.setText(_translate("MainWindow", "Server Path:", None))

from qshot.thumbnail.widgets import FilmStripButton
import qshot.ui.icons.qrc

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	MainWindow = QtGui.QMainWindow()

	ui = Ui_MainWindow()
	ui.setupUi(MainWindow)
	MainWindow.show()
	sys.exit(app.exec_())

