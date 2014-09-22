
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_MainWindow(object):
	def setupUi(self, MainWindow):
		MainWindow.setObjectName(_fromUtf8("MainWindow"))

		MainWindow.setMinimumSize(QtCore.QSize(779, 0))
		MainWindow.setMaximumSize(QtCore.QSize(779, 16777215))
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/film/camera_red_circle.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		MainWindow.setWindowIcon(icon)
		self.centralwidget = QtGui.QWidget(MainWindow)
		self.centralwidget.setObjectName(_fromUtf8("centralwidget"))

		self.verticalLayout_7 = QtGui.QVBoxLayout(self.centralwidget)
		self.verticalLayout_7.setObjectName(_fromUtf8("verticalLayout_7"))

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.verticalLayout_3 = QtGui.QVBoxLayout()
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setSpacing(9)
		self.horizontalLayout_4.setContentsMargins(0, -1, -1, -1)
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.label_shotname = QtGui.QLabel(self.centralwidget)
		self.label_shotname.setMinimumSize(QtCore.QSize(152, 0))
		self.label_shotname.setMaximumSize(QtCore.QSize(152, 16777215))
		font = QtGui.QFont()
		font.setPointSize(15)
		font.setWeight(75)
		font.setBold(True)
		self.label_shotname.setFont(font)
		self.label_shotname.setFocusPolicy(QtCore.Qt.NoFocus)
		self.label_shotname.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft)
		self.label_shotname.setObjectName(_fromUtf8("label_shotname"))

		self.horizontalLayout_4.addWidget(self.label_shotname)
		spacerItem = QtGui.QSpacerItem(46, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_4.addItem(spacerItem)
		self.button_select_shot = QtGui.QPushButton(self.centralwidget)
		self.button_select_shot.setMaximumSize(QtCore.QSize(65, 16777215))
		self.button_select_shot.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_select_shot.setStyleSheet(_fromUtf8("QPushButton {\n"
"    color:  lightBlue;\n"
"	text-align:right;\n"
" }\n"
"QPushButton::hover {\n"
"    color:  orange;\n"
"    text-decoration: underline; \n"
" }"))
		self.button_select_shot.setFlat(True)
		self.button_select_shot.setObjectName(_fromUtf8("button_select_shot"))

		self.horizontalLayout_4.addWidget(self.button_select_shot)
		self.verticalLayout_3.addLayout(self.horizontalLayout_4)
		self.horizontalLayout_6 = QtGui.QHBoxLayout()
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		self.label_layer_take = QtGui.QLabel(self.centralwidget)
		self.label_layer_take.setMinimumSize(QtCore.QSize(115, 0))
		self.label_layer_take.setMaximumSize(QtCore.QSize(115, 16777215))
		font = QtGui.QFont()
		font.setPointSize(11)
		self.label_layer_take.setFont(font)
		self.label_layer_take.setText(_fromUtf8(""))
		self.label_layer_take.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft)
		self.label_layer_take.setObjectName(_fromUtf8("label_layer_take"))

		self.horizontalLayout_6.addWidget(self.label_layer_take)
		self.f_shortname = QtGui.QLabel(self.centralwidget)
		self.f_shortname.setMinimumSize(QtCore.QSize(0, 0))
		self.f_shortname.setMaximumSize(QtCore.QSize(33, 16))
		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Trebuchet MS"))
		font.setPointSize(11)
		font.setWeight(50)
		font.setBold(False)
		self.f_shortname.setFont(font)
		self.f_shortname.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_shortname.setStyleSheet(_fromUtf8("color: orange;"))
		self.f_shortname.setText(_fromUtf8(""))
		self.f_shortname.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTop|QtCore.Qt.AlignTrailing)
		self.f_shortname.setObjectName(_fromUtf8("f_shortname"))

		self.horizontalLayout_6.addWidget(self.f_shortname)
		spacerItem1 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_6.addItem(spacerItem1)
		self.label_length = QtGui.QLabel(self.centralwidget)
		self.label_length.setMinimumSize(QtCore.QSize(0, 0))
		font = QtGui.QFont()
		font.setPointSize(12)
		self.label_length.setFont(font)
		self.label_length.setText(_fromUtf8(""))
		self.label_length.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing)
		self.label_length.setObjectName(_fromUtf8("label_length"))

		self.horizontalLayout_6.addWidget(self.label_length)
		self.verticalLayout_3.addLayout(self.horizontalLayout_6)
		self.horizontalLayout_3.addLayout(self.verticalLayout_3)
		self.b_dragon = QtGui.QPushButton(self.centralwidget)
		self.b_dragon.setMinimumSize(QtCore.QSize(40, 45))
		self.b_dragon.setMaximumSize(QtCore.QSize(40, 40))
		self.b_dragon.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_dragon.setToolTip(_fromUtf8(""))
		self.b_dragon.setStatusTip(_fromUtf8(""))
		self.b_dragon.setLayoutDirection(QtCore.Qt.LeftToRight)
		self.b_dragon.setStyleSheet(_fromUtf8(""))
		self.b_dragon.setText(_fromUtf8(""))
		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/logos/dragonframe.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_dragon.setIcon(icon1)
		self.b_dragon.setIconSize(QtCore.QSize(50, 45))
		self.b_dragon.setFlat(True)
		self.b_dragon.setObjectName(_fromUtf8("b_dragon"))

		self.horizontalLayout_3.addWidget(self.b_dragon)
		self.verticalLayout_7.addLayout(self.horizontalLayout_3)
		self.line = QtGui.QFrame(self.centralwidget)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))

		self.verticalLayout_7.addWidget(self.line)
		self.widget = QtGui.QWidget(self.centralwidget)
		self.widget.setMinimumSize(QtCore.QSize(0, 236))
		self.widget.setMaximumSize(QtCore.QSize(16777215, 248))
		self.widget.setObjectName(_fromUtf8("widget"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout(self.widget)
		self.horizontalLayout_2.setContentsMargins(0, 0, 0, 9)
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.frame = QtGui.QFrame(self.widget)
		self.frame.setMaximumSize(QtCore.QSize(231, 16777215))
		self.frame.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame.setFrameShadow(QtGui.QFrame.Raised)
		self.frame.setObjectName(_fromUtf8("frame"))

		self.verticalLayout = QtGui.QVBoxLayout(self.frame)
		self.verticalLayout.setMargin(0)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.button_shoot = FilmStripButton(self.frame)
		self.button_shoot.setMaximumSize(QtCore.QSize(215, 143))
		self.button_shoot.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_shoot.setText(_fromUtf8(""))
		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(_fromUtf8("S:/pipeline/qshot_storage/thumbnails/Version/11713/q001.0_s001.0_thumbnail_320.jpg")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_shoot.setIcon(icon2)
		self.button_shoot.setIconSize(QtCore.QSize(250, 264))
		self.button_shoot.setObjectName(_fromUtf8("button_shoot"))

		self.verticalLayout.addWidget(self.button_shoot)
		self.formLayout_4 = QtGui.QFormLayout()
		self.formLayout_4.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_4.setObjectName(_fromUtf8("formLayout_4"))

		self.shotLabel_3 = QtGui.QLabel(self.frame)
		self.shotLabel_3.setMinimumSize(QtCore.QSize(30, 0))
		self.shotLabel_3.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.shotLabel_3.setObjectName(_fromUtf8("shotLabel_3"))

		self.formLayout_4.setWidget(0, QtGui.QFormLayout.LabelRole, self.shotLabel_3)
		self.f_animator = ComboBox(self.frame)
		self.f_animator.setEditable(True)
		self.f_animator.setInsertPolicy(QtGui.QComboBox.InsertAtTop)
		self.f_animator.setObjectName(_fromUtf8("f_animator"))

		self.f_animator.addItem(_fromUtf8(""))
		self.f_animator.setItemText(0, _fromUtf8(""))
		self.f_animator.addItem(_fromUtf8(""))
		self.f_animator.addItem(_fromUtf8(""))
		self.f_animator.addItem(_fromUtf8(""))
		self.f_animator.addItem(_fromUtf8(""))
		self.f_animator.addItem(_fromUtf8(""))
		self.f_animator.addItem(_fromUtf8(""))
		self.formLayout_4.setWidget(0, QtGui.QFormLayout.FieldRole, self.f_animator)
		self.layerLabel_3 = QtGui.QLabel(self.frame)
		self.layerLabel_3.setMinimumSize(QtCore.QSize(30, 0))
		self.layerLabel_3.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.layerLabel_3.setObjectName(_fromUtf8("layerLabel_3"))

		self.formLayout_4.setWidget(1, QtGui.QFormLayout.LabelRole, self.layerLabel_3)
		self.f_lighting_camera = ComboBox(self.frame)
		self.f_lighting_camera.setEditable(True)
		self.f_lighting_camera.setInsertPolicy(QtGui.QComboBox.InsertAtTop)
		self.f_lighting_camera.setObjectName(_fromUtf8("f_lighting_camera"))

		self.f_lighting_camera.addItem(_fromUtf8(""))
		self.f_lighting_camera.setItemText(0, _fromUtf8(""))
		self.f_lighting_camera.addItem(_fromUtf8(""))
		self.f_lighting_camera.addItem(_fromUtf8(""))
		self.formLayout_4.setWidget(1, QtGui.QFormLayout.FieldRole, self.f_lighting_camera)
		self.takeLabel_3 = QtGui.QLabel(self.frame)
		self.takeLabel_3.setMinimumSize(QtCore.QSize(30, 0))
		self.takeLabel_3.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.takeLabel_3.setObjectName(_fromUtf8("takeLabel_3"))

		self.formLayout_4.setWidget(2, QtGui.QFormLayout.LabelRole, self.takeLabel_3)
		self.f_camera_assistant = ComboBox(self.frame)
		self.f_camera_assistant.setEditable(True)
		self.f_camera_assistant.setInsertPolicy(QtGui.QComboBox.InsertAtTop)
		self.f_camera_assistant.setObjectName(_fromUtf8("f_camera_assistant"))

		self.f_camera_assistant.addItem(_fromUtf8(""))
		self.f_camera_assistant.setItemText(0, _fromUtf8(""))
		self.f_camera_assistant.addItem(_fromUtf8(""))
		self.f_camera_assistant.addItem(_fromUtf8(""))
		self.formLayout_4.setWidget(2, QtGui.QFormLayout.FieldRole, self.f_camera_assistant)
		self.verticalLayout.addLayout(self.formLayout_4)
		spacerItem2 = QtGui.QSpacerItem(17, 1, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem2)
		self.horizontalLayout_2.addWidget(self.frame)
		self.groupBox = QtGui.QGroupBox(self.widget)
		self.groupBox.setMinimumSize(QtCore.QSize(204, 0))
		self.groupBox.setMaximumSize(QtCore.QSize(200, 16777215))
		self.groupBox.setObjectName(_fromUtf8("groupBox"))

		self.verticalLayout_6 = QtGui.QVBoxLayout(self.groupBox)
		self.verticalLayout_6.setObjectName(_fromUtf8("verticalLayout_6"))

		self.verticalLayout_4 = QtGui.QVBoxLayout()
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.mode_create = QtGui.QRadioButton(self.groupBox)
		self.mode_create.setFocusPolicy(QtCore.Qt.NoFocus)
		self.mode_create.setChecked(True)
		self.mode_create.setObjectName(_fromUtf8("mode_create"))

		self.horizontalLayout_5.addWidget(self.mode_create)
		self.mode_edit = QtGui.QRadioButton(self.groupBox)
		self.mode_edit.setFocusPolicy(QtCore.Qt.NoFocus)
		self.mode_edit.setObjectName(_fromUtf8("mode_edit"))

		self.horizontalLayout_5.addWidget(self.mode_edit)
		spacerItem3 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_5.addItem(spacerItem3)
		self.verticalLayout_4.addLayout(self.horizontalLayout_5)
		self.take_combo = QtGui.QComboBox(self.groupBox)
		self.take_combo.setEnabled(False)
		self.take_combo.setMinimumSize(QtCore.QSize(174, 0))
		self.take_combo.setFocusPolicy(QtCore.Qt.NoFocus)
		self.take_combo.setObjectName(_fromUtf8("take_combo"))

		self.verticalLayout_4.addWidget(self.take_combo)
		self.verticalLayout_6.addLayout(self.verticalLayout_4)
		self.formLayout = QtGui.QFormLayout()
		self.formLayout.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout.setObjectName(_fromUtf8("formLayout"))

		self.layerLabel = QtGui.QLabel(self.groupBox)
		self.layerLabel.setMinimumSize(QtCore.QSize(51, 0))
		self.layerLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.layerLabel.setObjectName(_fromUtf8("layerLabel"))

		self.formLayout.setWidget(1, QtGui.QFormLayout.LabelRole, self.layerLabel)
		self.f_layer = QtGui.QComboBox(self.groupBox)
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
		self.f_layer.addItem(_fromUtf8(""))
		self.f_layer.addItem(_fromUtf8(""))
		self.formLayout.setWidget(1, QtGui.QFormLayout.FieldRole, self.f_layer)
		self.takeLabel = QtGui.QLabel(self.groupBox)
		self.takeLabel.setMinimumSize(QtCore.QSize(51, 0))
		self.takeLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.takeLabel.setObjectName(_fromUtf8("takeLabel"))

		self.formLayout.setWidget(2, QtGui.QFormLayout.LabelRole, self.takeLabel)
		self.f_takenum = QtGui.QSpinBox(self.groupBox)
		self.f_takenum.setToolTip(_fromUtf8(""))
		self.f_takenum.setStatusTip(_fromUtf8(""))
		self.f_takenum.setMinimum(1)
		self.f_takenum.setObjectName(_fromUtf8("f_takenum"))

		self.formLayout.setWidget(2, QtGui.QFormLayout.FieldRole, self.f_takenum)
		self.l_local_shoot = QtGui.QLabel(self.groupBox)
		self.l_local_shoot.setEnabled(True)
		self.l_local_shoot.setObjectName(_fromUtf8("l_local_shoot"))

		self.formLayout.setWidget(4, QtGui.QFormLayout.LabelRole, self.l_local_shoot)
		self.cb_local_shoot = QtGui.QCheckBox(self.groupBox)
		self.cb_local_shoot.setEnabled(True)
		self.cb_local_shoot.setChecked(False)
		self.cb_local_shoot.setObjectName(_fromUtf8("cb_local_shoot"))

		self.formLayout.setWidget(4, QtGui.QFormLayout.FieldRole, self.cb_local_shoot)
		self.l_main_layer = QtGui.QLabel(self.groupBox)
		self.l_main_layer.setEnabled(True)
		self.l_main_layer.setObjectName(_fromUtf8("l_main_layer"))

		self.formLayout.setWidget(3, QtGui.QFormLayout.LabelRole, self.l_main_layer)
		self.f_main_layer = QtGui.QCheckBox(self.groupBox)
		self.f_main_layer.setEnabled(True)
		self.f_main_layer.setObjectName(_fromUtf8("f_main_layer"))

		self.formLayout.setWidget(3, QtGui.QFormLayout.FieldRole, self.f_main_layer)
		self.verticalLayout_6.addLayout(self.formLayout)
		spacerItem4 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_6.addItem(spacerItem4)
		self.horizontalLayout_7 = QtGui.QHBoxLayout()
		self.horizontalLayout_7.setObjectName(_fromUtf8("horizontalLayout_7"))

		self.verticalLayout_6.addLayout(self.horizontalLayout_7)
		self.horizontalLayout_2.addWidget(self.groupBox)
		self.groupBox_2 = QtGui.QGroupBox(self.widget)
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
		self.f_camera = ComboBox(self.groupBox_2)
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
		self.f_aperture = ComboBox(self.groupBox_2)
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
		self.verticalLayout_2.addLayout(self.formLayout_5)
		spacerItem5 = QtGui.QSpacerItem(20, 65, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem5)
		self.horizontalLayout_2.addWidget(self.groupBox_2)
		spacerItem6 = QtGui.QSpacerItem(101, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem6)
		self.verticalLayout_10 = QtGui.QVBoxLayout()
		self.verticalLayout_10.setObjectName(_fromUtf8("verticalLayout_10"))

		self.b_create = QtGui.QPushButton(self.widget)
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
" }"))
		self.b_create.setObjectName(_fromUtf8("b_create"))

		self.verticalLayout_10.addWidget(self.b_create)
		self.horizontalLayout_11 = QtGui.QHBoxLayout()
		self.horizontalLayout_11.setObjectName(_fromUtf8("horizontalLayout_11"))

		self.b_reject = QtGui.QPushButton(self.widget)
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
"    background: #4479BA;\n"
"	color: white;\n"
" }"))
		self.b_reject.setObjectName(_fromUtf8("b_reject"))

		self.horizontalLayout_11.addWidget(self.b_reject)
		self.b_omit = QtGui.QPushButton(self.widget)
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
"    background: #4479BA;\n"
"	color: white;\n"
" }"))
		self.b_omit.setObjectName(_fromUtf8("b_omit"))

		self.horizontalLayout_11.addWidget(self.b_omit)
		self.verticalLayout_10.addLayout(self.horizontalLayout_11)
		self.b_approve = QtGui.QPushButton(self.widget)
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
"    background: #4479BA;\n"
"	color: white;\n"
" }"))
		self.b_approve.setObjectName(_fromUtf8("b_approve"))

		self.verticalLayout_10.addWidget(self.b_approve)
		self.b_finish_shot = QtGui.QPushButton(self.widget)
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
"    background: #4479BA;\n"
"	color: white;\n"
" }"))
		self.b_finish_shot.setObjectName(_fromUtf8("b_finish_shot"))

		self.verticalLayout_10.addWidget(self.b_finish_shot)
		spacerItem7 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_10.addItem(spacerItem7)
		self.horizontalLayout_2.addLayout(self.verticalLayout_10)
		self.verticalLayout_7.addWidget(self.widget)
		self.groupBox_3 = QtGui.QGroupBox(self.centralwidget)
		self.groupBox_3.setFlat(True)
		self.groupBox_3.setObjectName(_fromUtf8("groupBox_3"))

		self.verticalLayout_9 = QtGui.QVBoxLayout(self.groupBox_3)
		self.verticalLayout_9.setContentsMargins(0, -1, 0, -1)
		self.verticalLayout_9.setObjectName(_fromUtf8("verticalLayout_9"))

		self.f_comment = CompletionTextEdit(self.groupBox_3)
		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_comment.setFont(font)
		self.f_comment.setTabChangesFocus(True)
		self.f_comment.setObjectName(_fromUtf8("f_comment"))

		self.verticalLayout_9.addWidget(self.f_comment)
		self.horizontalLayout_10 = QtGui.QHBoxLayout()
		self.horizontalLayout_10.setObjectName(_fromUtf8("horizontalLayout_10"))

		self.verticalLayout_5 = QtGui.QVBoxLayout()
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.label_local_shoot = QtGui.QLabel(self.groupBox_3)
		self.label_local_shoot.setMinimumSize(QtCore.QSize(75, 0))
		font = QtGui.QFont()
		font.setWeight(75)
		font.setBold(True)
		self.label_local_shoot.setFont(font)
		self.label_local_shoot.setStyleSheet(_fromUtf8("color: rgb(153, 153, 153)"))
		self.label_local_shoot.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_local_shoot.setObjectName(_fromUtf8("label_local_shoot"))

		self.horizontalLayout.addWidget(self.label_local_shoot)
		self.f_path = QtGui.QLineEdit(self.groupBox_3)
		self.f_path.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_path.setStyleSheet(_fromUtf8("color: rgb(173, 173, 173);\n"
"background-color:   transparent;"))
		self.f_path.setFrame(False)
		self.f_path.setReadOnly(True)
		self.f_path.setObjectName(_fromUtf8("f_path"))

		self.horizontalLayout.addWidget(self.f_path)
		self.verticalLayout_5.addLayout(self.horizontalLayout)
		self.horizontalLayout_8 = QtGui.QHBoxLayout()
		self.horizontalLayout_8.setObjectName(_fromUtf8("horizontalLayout_8"))

		self.label_server_shoot = QtGui.QLabel(self.groupBox_3)
		self.label_server_shoot.setMinimumSize(QtCore.QSize(75, 0))
		font = QtGui.QFont()
		font.setWeight(75)
		font.setBold(True)
		self.label_server_shoot.setFont(font)
		self.label_server_shoot.setStyleSheet(_fromUtf8("color: rgb(153, 153, 153)"))
		self.label_server_shoot.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_server_shoot.setObjectName(_fromUtf8("label_server_shoot"))

		self.horizontalLayout_8.addWidget(self.label_server_shoot)
		self.f_path_server = QtGui.QLineEdit(self.groupBox_3)
		self.f_path_server.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_path_server.setStyleSheet(_fromUtf8("color: rgb(173, 173, 173);\n"
"background-color:   transparent;"))
		self.f_path_server.setText(_fromUtf8(""))
		self.f_path_server.setFrame(False)
		self.f_path_server.setReadOnly(True)
		self.f_path_server.setObjectName(_fromUtf8("f_path_server"))

		self.horizontalLayout_8.addWidget(self.f_path_server)
		self.verticalLayout_5.addLayout(self.horizontalLayout_8)
		self.horizontalLayout_10.addLayout(self.verticalLayout_5)
		self.shotStatusLabel = QtGui.QLabel(self.groupBox_3)
		self.shotStatusLabel.setEnabled(True)
		self.shotStatusLabel.setObjectName(_fromUtf8("shotStatusLabel"))

		self.horizontalLayout_10.addWidget(self.shotStatusLabel)
		self.b_sync_server = QtGui.QPushButton(self.groupBox_3)
		self.b_sync_server.setMinimumSize(QtCore.QSize(0, 0))
		self.b_sync_server.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_sync_server.setStyleSheet(_fromUtf8("QPushButton {\n"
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
"    background: #4479BA;\n"
"	color: white;\n"
" }"))
		self.b_sync_server.setObjectName(_fromUtf8("b_sync_server"))

		self.horizontalLayout_10.addWidget(self.b_sync_server)
		self.b_open_dir = QtGui.QPushButton(self.groupBox_3)
		self.b_open_dir.setMinimumSize(QtCore.QSize(0, 0))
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
"    background: #4479BA;\n"
"	color: white;\n"
" }"))
		self.b_open_dir.setObjectName(_fromUtf8("b_open_dir"))

		self.horizontalLayout_10.addWidget(self.b_open_dir)
		self.b_refresh_qshot = QtGui.QPushButton(self.groupBox_3)
		self.b_refresh_qshot.setMinimumSize(QtCore.QSize(0, 0))
		self.b_refresh_qshot.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_refresh_qshot.setStyleSheet(_fromUtf8("QPushButton {\n"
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
"    background: #4479BA;\n"
"	color: white;\n"
" }"))
		self.b_refresh_qshot.setObjectName(_fromUtf8("b_refresh_qshot"))

		self.horizontalLayout_10.addWidget(self.b_refresh_qshot)
		self.f_status = StatusCombo(self.groupBox_3)
		self.f_status.setEnabled(True)
		self.f_status.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_status.setObjectName(_fromUtf8("f_status"))

		self.horizontalLayout_10.addWidget(self.f_status)
		self.shoot_frames_refreshCheckBox = QtGui.QCheckBox(self.groupBox_3)
		self.shoot_frames_refreshCheckBox.setFocusPolicy(QtCore.Qt.NoFocus)
		self.shoot_frames_refreshCheckBox.setChecked(False)
		self.shoot_frames_refreshCheckBox.setObjectName(_fromUtf8("shoot_frames_refreshCheckBox"))

		self.horizontalLayout_10.addWidget(self.shoot_frames_refreshCheckBox)
		self.shoot_frames_thumbnailCheckBox = QtGui.QCheckBox(self.groupBox_3)
		self.shoot_frames_thumbnailCheckBox.setEnabled(False)
		self.shoot_frames_thumbnailCheckBox.setObjectName(_fromUtf8("shoot_frames_thumbnailCheckBox"))

		self.horizontalLayout_10.addWidget(self.shoot_frames_thumbnailCheckBox)
		self.f_take_id = QtGui.QLineEdit(self.groupBox_3)
		self.f_take_id.setEnabled(False)
		self.f_take_id.setMaximumSize(QtCore.QSize(40, 16777215))
		self.f_take_id.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_take_id.setObjectName(_fromUtf8("f_take_id"))

		self.horizontalLayout_10.addWidget(self.f_take_id)
		self.f_shot_id = QtGui.QLineEdit(self.groupBox_3)
		self.f_shot_id.setEnabled(False)
		self.f_shot_id.setMaximumSize(QtCore.QSize(40, 16777215))
		self.f_shot_id.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_shot_id.setObjectName(_fromUtf8("f_shot_id"))

		self.horizontalLayout_10.addWidget(self.f_shot_id)
		self.shoot_frames_spinBox = QtGui.QSpinBox(self.groupBox_3)
		self.shoot_frames_spinBox.setFocusPolicy(QtCore.Qt.NoFocus)
		self.shoot_frames_spinBox.setProperty(_fromUtf8("value"), 1)
		self.shoot_frames_spinBox.setObjectName(_fromUtf8("shoot_frames_spinBox"))

		self.horizontalLayout_10.addWidget(self.shoot_frames_spinBox)
		self.verticalLayout_8 = QtGui.QVBoxLayout()
		self.verticalLayout_8.setObjectName(_fromUtf8("verticalLayout_8"))

		spacerItem8 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_8.addItem(spacerItem8)
		self.horizontalLayout_9 = QtGui.QHBoxLayout()
		self.horizontalLayout_9.setObjectName(_fromUtf8("horizontalLayout_9"))

		self.b_copy_path = QtGui.QPushButton(self.groupBox_3)
		self.b_copy_path.setMinimumSize(QtCore.QSize(0, 0))
		self.b_copy_path.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_copy_path.setStyleSheet(_fromUtf8("QPushButton {\n"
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
"    background: #4479BA;\n"
"	color: white;\n"
" }"))
		self.b_copy_path.setObjectName(_fromUtf8("b_copy_path"))

		self.horizontalLayout_9.addWidget(self.b_copy_path)
		self.verticalLayout_8.addLayout(self.horizontalLayout_9)
		self.horizontalLayout_10.addLayout(self.verticalLayout_8)
		self.verticalLayout_9.addLayout(self.horizontalLayout_10)
		self.verticalLayout_7.addWidget(self.groupBox_3)
		MainWindow.setCentralWidget(self.centralwidget)
		self.statusbar = QtGui.QStatusBar(MainWindow)
		self.statusbar.setObjectName(_fromUtf8("statusbar"))

		MainWindow.setStatusBar(self.statusbar)
		self.actionExport_Audio = QtGui.QAction(MainWindow)
		self.actionExport_Audio.setEnabled(False)
		self.actionExport_Audio.setObjectName(_fromUtf8("actionExport_Audio"))

		self.actionCreate_X_Sheets = QtGui.QAction(MainWindow)
		self.actionCreate_X_Sheets.setEnabled(False)
		self.actionCreate_X_Sheets.setObjectName(_fromUtf8("actionCreate_X_Sheets"))

		self.actionPlay_Sequence_Animatic = QtGui.QAction(MainWindow)
		self.actionPlay_Sequence_Animatic.setEnabled(False)
		self.actionPlay_Sequence_Animatic.setObjectName(_fromUtf8("actionPlay_Sequence_Animatic"))

		self.actionShow_CutList = QtGui.QAction(MainWindow)
		self.actionShow_CutList.setObjectName(_fromUtf8("actionShow_CutList"))

		self.actionShow_LogWindow = QtGui.QAction(MainWindow)
		self.actionShow_LogWindow.setObjectName(_fromUtf8("actionShow_LogWindow"))

		self.actionSync_Files = QtGui.QAction(MainWindow)
		self.actionSync_Files.setEnabled(False)
		self.actionSync_Files.setObjectName(_fromUtf8("actionSync_Files"))

		self.actionSync_Qshot = QtGui.QAction(MainWindow)
		self.actionSync_Qshot.setObjectName(_fromUtf8("actionSync_Qshot"))

		self.actionClear_Form = QtGui.QAction(MainWindow)
		self.actionClear_Form.setObjectName(_fromUtf8("actionClear_Form"))

		self.actionCopy_Data = QtGui.QAction(MainWindow)
		self.actionCopy_Data.setObjectName(_fromUtf8("actionCopy_Data"))

		self.actionPaste_Data = QtGui.QAction(MainWindow)
		self.actionPaste_Data.setObjectName(_fromUtf8("actionPaste_Data"))


		self.retranslateUi(MainWindow)
		self.f_iso.setCurrentIndex(3)
		QtCore.QObject.connect(self.shoot_frames_refreshCheckBox, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.shoot_frames_thumbnailCheckBox.setEnabled)
		QtCore.QMetaObject.connectSlotsByName(MainWindow)
		MainWindow.setTabOrder(self.f_comment, self.f_animator)
		MainWindow.setTabOrder(self.f_animator, self.f_lighting_camera)
		MainWindow.setTabOrder(self.f_lighting_camera, self.f_camera_assistant)
		MainWindow.setTabOrder(self.f_camera_assistant, self.f_layer)
		MainWindow.setTabOrder(self.f_layer, self.f_takenum)
		MainWindow.setTabOrder(self.f_takenum, self.f_lens)
		MainWindow.setTabOrder(self.f_lens, self.f_camera)
		MainWindow.setTabOrder(self.f_camera, self.f_aperture)
		MainWindow.setTabOrder(self.f_aperture, self.shoot_frames_thumbnailCheckBox)

	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(QtGui.QApplication.translate("MainWindow", "QTake beta 1", None, QtGui.QApplication.UnicodeUTF8))
		self.label_shotname.setText(QtGui.QApplication.translate("MainWindow", "q888.8_s888.8", None, QtGui.QApplication.UnicodeUTF8))
		self.button_select_shot.setText(QtGui.QApplication.translate("MainWindow", "Select Shot", None, QtGui.QApplication.UnicodeUTF8))
		self.shotLabel_3.setText(QtGui.QApplication.translate("MainWindow", "Animator", None, QtGui.QApplication.UnicodeUTF8))
		self.f_animator.setItemText(1, QtGui.QApplication.translate("MainWindow", "Danail", None, QtGui.QApplication.UnicodeUTF8))
		self.f_animator.setItemText(2, QtGui.QApplication.translate("MainWindow", "Elodie", None, QtGui.QApplication.UnicodeUTF8))
		self.f_animator.setItemText(3, QtGui.QApplication.translate("MainWindow", "Fabrice", None, QtGui.QApplication.UnicodeUTF8))
		self.f_animator.setItemText(4, QtGui.QApplication.translate("MainWindow", "Kristian", None, QtGui.QApplication.UnicodeUTF8))
		self.f_animator.setItemText(5, QtGui.QApplication.translate("MainWindow", "Michael", None, QtGui.QApplication.UnicodeUTF8))
		self.f_animator.setItemText(6, QtGui.QApplication.translate("MainWindow", "Todor", None, QtGui.QApplication.UnicodeUTF8))
		self.layerLabel_3.setText(QtGui.QApplication.translate("MainWindow", "Cinematography", None, QtGui.QApplication.UnicodeUTF8))
		self.f_lighting_camera.setItemText(1, QtGui.QApplication.translate("MainWindow", "Janne", None, QtGui.QApplication.UnicodeUTF8))
		self.f_lighting_camera.setItemText(2, QtGui.QApplication.translate("MainWindow", "Morten.S", None, QtGui.QApplication.UnicodeUTF8))
		self.takeLabel_3.setText(QtGui.QApplication.translate("MainWindow", "Cam Assistant", None, QtGui.QApplication.UnicodeUTF8))
		self.f_camera_assistant.setItemText(1, QtGui.QApplication.translate("MainWindow", "Baard", None, QtGui.QApplication.UnicodeUTF8))
		self.f_camera_assistant.setItemText(2, QtGui.QApplication.translate("MainWindow", "Knut", None, QtGui.QApplication.UnicodeUTF8))
		self.groupBox.setTitle(QtGui.QApplication.translate("MainWindow", "Take Settings", None, QtGui.QApplication.UnicodeUTF8))
		self.mode_create.setText(QtGui.QApplication.translate("MainWindow", "Create", None, QtGui.QApplication.UnicodeUTF8))
		self.mode_edit.setText(QtGui.QApplication.translate("MainWindow", "Edit", None, QtGui.QApplication.UnicodeUTF8))
		self.take_combo.setToolTip(QtGui.QApplication.translate("MainWindow", "Select an existing take to edit", None, QtGui.QApplication.UnicodeUTF8))
		self.take_combo.setStatusTip(QtGui.QApplication.translate("MainWindow", "Select an existing take to edit", None, QtGui.QApplication.UnicodeUTF8))
		self.layerLabel.setText(QtGui.QApplication.translate("MainWindow", "Layer", None, QtGui.QApplication.UnicodeUTF8))
		self.f_layer.setItemText(1, QtGui.QApplication.translate("MainWindow", "anim1", None, QtGui.QApplication.UnicodeUTF8))
		self.f_layer.setItemText(2, QtGui.QApplication.translate("MainWindow", "anim2", None, QtGui.QApplication.UnicodeUTF8))
		self.f_layer.setItemText(3, QtGui.QApplication.translate("MainWindow", "clean1", None, QtGui.QApplication.UnicodeUTF8))
		self.f_layer.setItemText(4, QtGui.QApplication.translate("MainWindow", "bg1", None, QtGui.QApplication.UnicodeUTF8))
		self.f_layer.setItemText(5, QtGui.QApplication.translate("MainWindow", "bg2", None, QtGui.QApplication.UnicodeUTF8))
		self.f_layer.setItemText(6, QtGui.QApplication.translate("MainWindow", "fg1", None, QtGui.QApplication.UnicodeUTF8))
		self.f_layer.setItemText(7, QtGui.QApplication.translate("MainWindow", "fg2", None, QtGui.QApplication.UnicodeUTF8))
		self.f_layer.setItemText(8, QtGui.QApplication.translate("MainWindow", "chkb", None, QtGui.QApplication.UnicodeUTF8))
		self.takeLabel.setText(QtGui.QApplication.translate("MainWindow", "Take", None, QtGui.QApplication.UnicodeUTF8))
		self.l_local_shoot.setText(QtGui.QApplication.translate("MainWindow", "Local Shoot", None, QtGui.QApplication.UnicodeUTF8))
		self.l_main_layer.setStatusTip(QtGui.QApplication.translate("MainWindow", "When shooting multiple animation takes, use this to specify which is the main one for use in Rv playback and editorial", None, QtGui.QApplication.UnicodeUTF8))
		self.l_main_layer.setWhatsThis(QtGui.QApplication.translate("MainWindow", "When shooting multiple animation takes, use this to specify which is the main one for use in Rv playback and editorial", None, QtGui.QApplication.UnicodeUTF8))
		self.l_main_layer.setText(QtGui.QApplication.translate("MainWindow", "Main Layer", None, QtGui.QApplication.UnicodeUTF8))
		self.f_main_layer.setStatusTip(QtGui.QApplication.translate("MainWindow", "When shooting multiple animation takes, use this to specify which is the main one for use in Rv playback and editorial", None, QtGui.QApplication.UnicodeUTF8))
		self.f_main_layer.setWhatsThis(QtGui.QApplication.translate("MainWindow", "When shooting multiple animation takes, use this to specify which is the main one for use in Rv playback and editorial", None, QtGui.QApplication.UnicodeUTF8))
		self.groupBox_2.setTitle(QtGui.QApplication.translate("MainWindow", "Camera", None, QtGui.QApplication.UnicodeUTF8))
		self.lensLabel.setToolTip(QtGui.QApplication.translate("MainWindow", "Select the lens that is used. This must be entered manually.", None, QtGui.QApplication.UnicodeUTF8))
		self.lensLabel.setStatusTip(QtGui.QApplication.translate("MainWindow", "Select the lens that is used. This must be entered manually.", None, QtGui.QApplication.UnicodeUTF8))
		self.lensLabel.setText(QtGui.QApplication.translate("MainWindow", "Lens", None, QtGui.QApplication.UnicodeUTF8))
		self.f_lens.setToolTip(QtGui.QApplication.translate("MainWindow", "Select the lens that is used. This must be entered manually.", None, QtGui.QApplication.UnicodeUTF8))
		self.f_lens.setStatusTip(QtGui.QApplication.translate("MainWindow", "Select the lens that is used. This must be entered manually.", None, QtGui.QApplication.UnicodeUTF8))
		self.cameraLabel_2.setStatusTip(QtGui.QApplication.translate("MainWindow", "Select the camera that is used. This must be entered manually.", None, QtGui.QApplication.UnicodeUTF8))
		self.cameraLabel_2.setWhatsThis(QtGui.QApplication.translate("MainWindow", "Select the camera that is used. This must be entered manually.", None, QtGui.QApplication.UnicodeUTF8))
		self.cameraLabel_2.setText(QtGui.QApplication.translate("MainWindow", "Camera", None, QtGui.QApplication.UnicodeUTF8))
		self.f_camera.setStatusTip(QtGui.QApplication.translate("MainWindow", "Select the camera that is used. This must be entered manually.", None, QtGui.QApplication.UnicodeUTF8))
		self.f_camera.setWhatsThis(QtGui.QApplication.translate("MainWindow", "Select the camera that is used. This must be entered manually.", None, QtGui.QApplication.UnicodeUTF8))
		self.fStopLabel_2.setToolTip(QtGui.QApplication.translate("MainWindow", "F-Stop is extracted automatically from the Dragon take.xml file", None, QtGui.QApplication.UnicodeUTF8))
		self.fStopLabel_2.setStatusTip(QtGui.QApplication.translate("MainWindow", "F-Stop is extracted automatically from the Dragon take.xml file", None, QtGui.QApplication.UnicodeUTF8))
		self.fStopLabel_2.setText(QtGui.QApplication.translate("MainWindow", "F-Stop", None, QtGui.QApplication.UnicodeUTF8))
		self.f_aperture.setToolTip(QtGui.QApplication.translate("MainWindow", "F-Stop must be entered here when using manual lenses. Otherwise, it is extracted automatically from the Dragon take.xml file", None, QtGui.QApplication.UnicodeUTF8))
		self.f_aperture.setStatusTip(QtGui.QApplication.translate("MainWindow", "F-Stop must be entered here when using manual lenses. Otherwise, it is extracted automatically from the Dragon take.xml file", None, QtGui.QApplication.UnicodeUTF8))
		self.f_aperture.setItemText(1, QtGui.QApplication.translate("MainWindow", "1.8", None, QtGui.QApplication.UnicodeUTF8))
		self.f_aperture.setItemText(2, QtGui.QApplication.translate("MainWindow", "2.0", None, QtGui.QApplication.UnicodeUTF8))
		self.f_aperture.setItemText(3, QtGui.QApplication.translate("MainWindow", "2.2", None, QtGui.QApplication.UnicodeUTF8))
		self.f_aperture.setItemText(4, QtGui.QApplication.translate("MainWindow", "2.5", None, QtGui.QApplication.UnicodeUTF8))
		self.f_aperture.setItemText(5, QtGui.QApplication.translate("MainWindow", "2.8", None, QtGui.QApplication.UnicodeUTF8))
		self.f_aperture.setItemText(6, QtGui.QApplication.translate("MainWindow", "3.2", None, QtGui.QApplication.UnicodeUTF8))
		self.f_aperture.setItemText(7, QtGui.QApplication.translate("MainWindow", "3.5", None, QtGui.QApplication.UnicodeUTF8))
		self.f_aperture.setItemText(8, QtGui.QApplication.translate("MainWindow", "4.0", None, QtGui.QApplication.UnicodeUTF8))
		self.f_aperture.setItemText(9, QtGui.QApplication.translate("MainWindow", "4.5", None, QtGui.QApplication.UnicodeUTF8))
		self.f_aperture.setItemText(10, QtGui.QApplication.translate("MainWindow", "5.0", None, QtGui.QApplication.UnicodeUTF8))
		self.f_aperture.setItemText(11, QtGui.QApplication.translate("MainWindow", "5.6", None, QtGui.QApplication.UnicodeUTF8))
		self.f_aperture.setItemText(12, QtGui.QApplication.translate("MainWindow", "6.3", None, QtGui.QApplication.UnicodeUTF8))
		self.f_aperture.setItemText(13, QtGui.QApplication.translate("MainWindow", "7.1", None, QtGui.QApplication.UnicodeUTF8))
		self.f_aperture.setItemText(14, QtGui.QApplication.translate("MainWindow", "8.0", None, QtGui.QApplication.UnicodeUTF8))
		self.f_aperture.setItemText(15, QtGui.QApplication.translate("MainWindow", "9.0", None, QtGui.QApplication.UnicodeUTF8))
		self.f_aperture.setItemText(16, QtGui.QApplication.translate("MainWindow", "10", None, QtGui.QApplication.UnicodeUTF8))
		self.f_aperture.setItemText(17, QtGui.QApplication.translate("MainWindow", "11", None, QtGui.QApplication.UnicodeUTF8))
		self.f_aperture.setItemText(18, QtGui.QApplication.translate("MainWindow", "13", None, QtGui.QApplication.UnicodeUTF8))
		self.f_aperture.setItemText(19, QtGui.QApplication.translate("MainWindow", "14", None, QtGui.QApplication.UnicodeUTF8))
		self.f_aperture.setItemText(20, QtGui.QApplication.translate("MainWindow", "16", None, QtGui.QApplication.UnicodeUTF8))
		self.f_aperture.setItemText(21, QtGui.QApplication.translate("MainWindow", "18", None, QtGui.QApplication.UnicodeUTF8))
		self.f_aperture.setItemText(22, QtGui.QApplication.translate("MainWindow", "20", None, QtGui.QApplication.UnicodeUTF8))
		self.f_aperture.setItemText(23, QtGui.QApplication.translate("MainWindow", "22", None, QtGui.QApplication.UnicodeUTF8))
		self.shutterLabel_2.setToolTip(QtGui.QApplication.translate("MainWindow", "Shutter is extracted automatically from the Dragon take.xml file", None, QtGui.QApplication.UnicodeUTF8))
		self.shutterLabel_2.setStatusTip(QtGui.QApplication.translate("MainWindow", "Shutter is extracted automatically from the Dragon take.xml file", None, QtGui.QApplication.UnicodeUTF8))
		self.shutterLabel_2.setText(QtGui.QApplication.translate("MainWindow", "Shutter", None, QtGui.QApplication.UnicodeUTF8))
		self.iSOLabel_2.setToolTip(QtGui.QApplication.translate("MainWindow", "ISO is extracted automatically from the Dragon take.xml file", None, QtGui.QApplication.UnicodeUTF8))
		self.iSOLabel_2.setStatusTip(QtGui.QApplication.translate("MainWindow", "ISO is extracted automatically from the Dragon take.xml file", None, QtGui.QApplication.UnicodeUTF8))
		self.iSOLabel_2.setText(QtGui.QApplication.translate("MainWindow", "ISO", None, QtGui.QApplication.UnicodeUTF8))
		self.f_iso.setItemText(1, QtGui.QApplication.translate("MainWindow", "100", None, QtGui.QApplication.UnicodeUTF8))
		self.f_iso.setItemText(2, QtGui.QApplication.translate("MainWindow", "125", None, QtGui.QApplication.UnicodeUTF8))
		self.f_iso.setItemText(3, QtGui.QApplication.translate("MainWindow", "160", None, QtGui.QApplication.UnicodeUTF8))
		self.f_iso.setItemText(4, QtGui.QApplication.translate("MainWindow", "200", None, QtGui.QApplication.UnicodeUTF8))
		self.f_iso.setItemText(5, QtGui.QApplication.translate("MainWindow", "250", None, QtGui.QApplication.UnicodeUTF8))
		self.f_iso.setItemText(6, QtGui.QApplication.translate("MainWindow", "320", None, QtGui.QApplication.UnicodeUTF8))
		self.f_iso.setItemText(7, QtGui.QApplication.translate("MainWindow", "400", None, QtGui.QApplication.UnicodeUTF8))
		self.f_iso.setItemText(8, QtGui.QApplication.translate("MainWindow", "800", None, QtGui.QApplication.UnicodeUTF8))
		self.f_iso.setItemText(9, QtGui.QApplication.translate("MainWindow", "1600", None, QtGui.QApplication.UnicodeUTF8))
		self.b_create.setToolTip(QtGui.QApplication.translate("MainWindow", "Create the Dragon take folder, and add the take to Qshot", None, QtGui.QApplication.UnicodeUTF8))
		self.b_create.setStatusTip(QtGui.QApplication.translate("MainWindow", "Create the Dragon take folder, and add the take to Qshot", None, QtGui.QApplication.UnicodeUTF8))
		self.b_create.setText(QtGui.QApplication.translate("MainWindow", "Create", None, QtGui.QApplication.UnicodeUTF8))
		self.b_reject.setText(QtGui.QApplication.translate("MainWindow", "Reject", None, QtGui.QApplication.UnicodeUTF8))
		self.b_omit.setText(QtGui.QApplication.translate("MainWindow", "Omit", None, QtGui.QApplication.UnicodeUTF8))
		self.b_approve.setText(QtGui.QApplication.translate("MainWindow", "Approve", None, QtGui.QApplication.UnicodeUTF8))
		self.b_finish_shot.setText(QtGui.QApplication.translate("MainWindow", "Finish Shoot", None, QtGui.QApplication.UnicodeUTF8))
		self.groupBox_3.setTitle(QtGui.QApplication.translate("MainWindow", "Shoot Notes ", None, QtGui.QApplication.UnicodeUTF8))
		self.label_local_shoot.setText(QtGui.QApplication.translate("MainWindow", "Local Path:", None, QtGui.QApplication.UnicodeUTF8))
		self.label_server_shoot.setText(QtGui.QApplication.translate("MainWindow", "Server Path:", None, QtGui.QApplication.UnicodeUTF8))
		self.shotStatusLabel.setText(QtGui.QApplication.translate("MainWindow", "Take Status", None, QtGui.QApplication.UnicodeUTF8))
		self.b_sync_server.setText(QtGui.QApplication.translate("MainWindow", "Sync to Server", None, QtGui.QApplication.UnicodeUTF8))
		self.b_open_dir.setToolTip(QtGui.QApplication.translate("MainWindow", "Open the main scene folder", None, QtGui.QApplication.UnicodeUTF8))
		self.b_open_dir.setStatusTip(QtGui.QApplication.translate("MainWindow", "Open the main scene folder", None, QtGui.QApplication.UnicodeUTF8))
		self.b_open_dir.setText(QtGui.QApplication.translate("MainWindow", "Open Folder", None, QtGui.QApplication.UnicodeUTF8))
		self.b_refresh_qshot.setToolTip(QtGui.QApplication.translate("MainWindow", "Extract frame and take info, and regenerate thumbnails", None, QtGui.QApplication.UnicodeUTF8))
		self.b_refresh_qshot.setStatusTip(QtGui.QApplication.translate("MainWindow", "Extract frame and take info, and regenerate thumbnails", None, QtGui.QApplication.UnicodeUTF8))
		self.b_refresh_qshot.setText(QtGui.QApplication.translate("MainWindow", "Refresh Qshot", None, QtGui.QApplication.UnicodeUTF8))
		self.shoot_frames_refreshCheckBox.setText(QtGui.QApplication.translate("MainWindow", "rfr", None, QtGui.QApplication.UnicodeUTF8))
		self.shoot_frames_thumbnailCheckBox.setText(QtGui.QApplication.translate("MainWindow", "thm", None, QtGui.QApplication.UnicodeUTF8))
		self.f_take_id.setPlaceholderText(QtGui.QApplication.translate("MainWindow", "take id", None, QtGui.QApplication.UnicodeUTF8))
		self.f_shot_id.setPlaceholderText(QtGui.QApplication.translate("MainWindow", "shot id", None, QtGui.QApplication.UnicodeUTF8))
		self.b_copy_path.setToolTip(QtGui.QApplication.translate("MainWindow", "Copy take folder path", None, QtGui.QApplication.UnicodeUTF8))
		self.b_copy_path.setStatusTip(QtGui.QApplication.translate("MainWindow", "Copy take folder path", None, QtGui.QApplication.UnicodeUTF8))
		self.b_copy_path.setText(QtGui.QApplication.translate("MainWindow", "Copy Path", None, QtGui.QApplication.UnicodeUTF8))
		self.actionExport_Audio.setText(QtGui.QApplication.translate("MainWindow", "Export Audio", None, QtGui.QApplication.UnicodeUTF8))
		self.actionCreate_X_Sheets.setText(QtGui.QApplication.translate("MainWindow", "Create X-Sheets", None, QtGui.QApplication.UnicodeUTF8))
		self.actionPlay_Sequence_Animatic.setText(QtGui.QApplication.translate("MainWindow", "Play Sequence", None, QtGui.QApplication.UnicodeUTF8))
		self.actionShow_CutList.setText(QtGui.QApplication.translate("MainWindow", "Show CutList", None, QtGui.QApplication.UnicodeUTF8))
		self.actionShow_LogWindow.setText(QtGui.QApplication.translate("MainWindow", "Show LogWindow", None, QtGui.QApplication.UnicodeUTF8))
		self.actionSync_Files.setText(QtGui.QApplication.translate("MainWindow", "Sync Files", None, QtGui.QApplication.UnicodeUTF8))
		self.actionSync_Qshot.setText(QtGui.QApplication.translate("MainWindow", "Sync Qshot", None, QtGui.QApplication.UnicodeUTF8))
		self.actionClear_Form.setText(QtGui.QApplication.translate("MainWindow", "Clear Form", None, QtGui.QApplication.UnicodeUTF8))
		self.actionCopy_Data.setText(QtGui.QApplication.translate("MainWindow", "Copy Data", None, QtGui.QApplication.UnicodeUTF8))
		self.actionPaste_Data.setText(QtGui.QApplication.translate("MainWindow", "Paste Data", None, QtGui.QApplication.UnicodeUTF8))

from qshot.qt.widgets.filmstrip import FilmStripButton
from qshot.gui.pages.details_widgets import ComboBox, CompletionTextEdit
from qshot.gui.widgetss.statusWidgets import StatusCombo
import qshot.ui.icons.qrc

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	MainWindow = QtGui.QMainWindow()
	ui = Ui_MainWindow()
	ui.setupUi(MainWindow)
	MainWindow.show()
	sys.exit(app.exec_())

