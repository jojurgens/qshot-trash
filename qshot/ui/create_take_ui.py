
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
		icon.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot-dev/icons/icons/film/camera.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		MainWindow.setWindowIcon(icon)
		self.centralwidget = QtGui.QWidget(MainWindow)
		self.centralwidget.setObjectName(_fromUtf8("centralwidget"))

		self.verticalLayout_3 = QtGui.QVBoxLayout(self.centralwidget)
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
		self.button_select_shot.setStyleSheet(_fromUtf8("QPushButton {\n"
"    color:  grey;\n"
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
		self.label_length.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing)
		self.label_length.setObjectName(_fromUtf8("label_length"))

		self.horizontalLayout_6.addWidget(self.label_length)
		self.verticalLayout_3.addLayout(self.horizontalLayout_6)
		self.line = QtGui.QFrame(self.centralwidget)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))

		self.verticalLayout_3.addWidget(self.line)
		self.widget = QtGui.QWidget(self.centralwidget)
		self.widget.setMinimumSize(QtCore.QSize(0, 248))
		self.widget.setMaximumSize(QtCore.QSize(16777215, 248))
		self.widget.setObjectName(_fromUtf8("widget"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout(self.widget)
		self.horizontalLayout_2.setMargin(0)
		self.horizontalLayout_2.setMargin(0)
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.frame = QtGui.QFrame(self.widget)
		self.frame.setMaximumSize(QtCore.QSize(231, 16777215))
		self.frame.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame.setFrameShadow(QtGui.QFrame.Raised)
		self.frame.setObjectName(_fromUtf8("frame"))

		self.verticalLayout = QtGui.QVBoxLayout(self.frame)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.button_shoot = FilmStripButton(self.frame)
		self.button_shoot.setMaximumSize(QtCore.QSize(215, 143))
		self.button_shoot.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_shoot.setText(_fromUtf8(""))
		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8("S:/pipeline/qshot_storage/thumbnails/Version/11713/q001.0_s001.0_thumbnail_320.jpg")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_shoot.setIcon(icon1)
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

		self.formLayout_4.setWidget(1, QtGui.QFormLayout.LabelRole, self.shotLabel_3)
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
		self.formLayout_4.setWidget(1, QtGui.QFormLayout.FieldRole, self.f_animator)
		self.layerLabel_3 = QtGui.QLabel(self.frame)
		self.layerLabel_3.setMinimumSize(QtCore.QSize(30, 0))
		self.layerLabel_3.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.layerLabel_3.setObjectName(_fromUtf8("layerLabel_3"))

		self.formLayout_4.setWidget(2, QtGui.QFormLayout.LabelRole, self.layerLabel_3)
		self.f_lighting_camera = ComboBox(self.frame)
		self.f_lighting_camera.setEditable(True)
		self.f_lighting_camera.setInsertPolicy(QtGui.QComboBox.InsertAtTop)
		self.f_lighting_camera.setObjectName(_fromUtf8("f_lighting_camera"))

		self.f_lighting_camera.addItem(_fromUtf8(""))
		self.f_lighting_camera.setItemText(0, _fromUtf8(""))
		self.f_lighting_camera.addItem(_fromUtf8(""))
		self.f_lighting_camera.addItem(_fromUtf8(""))
		self.formLayout_4.setWidget(2, QtGui.QFormLayout.FieldRole, self.f_lighting_camera)
		self.takeLabel_3 = QtGui.QLabel(self.frame)
		self.takeLabel_3.setMinimumSize(QtCore.QSize(30, 0))
		self.takeLabel_3.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.takeLabel_3.setObjectName(_fromUtf8("takeLabel_3"))

		self.formLayout_4.setWidget(3, QtGui.QFormLayout.LabelRole, self.takeLabel_3)
		self.f_camera_assistant = ComboBox(self.frame)
		self.f_camera_assistant.setEditable(True)
		self.f_camera_assistant.setInsertPolicy(QtGui.QComboBox.InsertAtTop)
		self.f_camera_assistant.setObjectName(_fromUtf8("f_camera_assistant"))

		self.f_camera_assistant.addItem(_fromUtf8(""))
		self.f_camera_assistant.setItemText(0, _fromUtf8(""))
		self.f_camera_assistant.addItem(_fromUtf8(""))
		self.f_camera_assistant.addItem(_fromUtf8(""))
		self.formLayout_4.setWidget(3, QtGui.QFormLayout.FieldRole, self.f_camera_assistant)
		self.statusLabel = QtGui.QLabel(self.frame)
		self.statusLabel.setObjectName(_fromUtf8("statusLabel"))

		self.formLayout_4.setWidget(0, QtGui.QFormLayout.LabelRole, self.statusLabel)
		self.f_status = StatusCombo(self.frame)
		self.f_status.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_status.setObjectName(_fromUtf8("f_status"))

		self.formLayout_4.setWidget(0, QtGui.QFormLayout.FieldRole, self.f_status)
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
		self.verticalLayout_6.addLayout(self.formLayout)
		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setSpacing(0)
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.lengthLabel_2 = QtGui.QLabel(self.groupBox)
		self.lengthLabel_2.setEnabled(True)
		self.lengthLabel_2.setMinimumSize(QtCore.QSize(53, 0))
		self.lengthLabel_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.lengthLabel_2.setObjectName(_fromUtf8("lengthLabel_2"))

		self.horizontalLayout_3.addWidget(self.lengthLabel_2)
		self.f_length = QtGui.QSpinBox(self.groupBox)
		self.f_length.setEnabled(True)
		self.f_length.setMinimumSize(QtCore.QSize(103, 0))
		self.f_length.setMinimum(1)
		self.f_length.setMaximum(9999)
		self.f_length.setProperty(_fromUtf8("value"), 1)
		self.f_length.setObjectName(_fromUtf8("f_length"))

		self.horizontalLayout_3.addWidget(self.f_length)
		self.button_length = FlatHoverButt(self.groupBox)
		self.button_length.setMaximumSize(QtCore.QSize(20, 16777215))
		self.button_length.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_length.setText(_fromUtf8(""))
		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot-dev/icons/icons/actions/config_wrench.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_length.setIcon(icon2)
		self.button_length.setFlat(True)
		self.button_length.setObjectName(_fromUtf8("button_length"))

		self.horizontalLayout_3.addWidget(self.button_length)
		self.verticalLayout_6.addLayout(self.horizontalLayout_3)
		self.line_2 = QtGui.QFrame(self.groupBox)
		self.line_2.setFrameShape(QtGui.QFrame.HLine)
		self.line_2.setFrameShadow(QtGui.QFrame.Sunken)
		self.line_2.setObjectName(_fromUtf8("line_2"))

		self.verticalLayout_6.addWidget(self.line_2)
		self.f_include_audio = QtGui.QCheckBox(self.groupBox)
		self.f_include_audio.setEnabled(False)
		self.f_include_audio.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_include_audio.setObjectName(_fromUtf8("f_include_audio"))

		self.verticalLayout_6.addWidget(self.f_include_audio)
		spacerItem4 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_6.addItem(spacerItem4)
		self.horizontalLayout_2.addWidget(self.groupBox)
		self.groupBox_2 = QtGui.QGroupBox(self.widget)
		self.groupBox_2.setMinimumSize(QtCore.QSize(192, 0))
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

		self.formLayout_5.setWidget(1, QtGui.QFormLayout.LabelRole, self.lensLabel)
		self.f_lens = QtGui.QComboBox(self.groupBox_2)
		self.f_lens.setMinimumSize(QtCore.QSize(101, 0))
		self.f_lens.setEditable(True)
		self.f_lens.setObjectName(_fromUtf8("f_lens"))

		self.f_lens.addItem(_fromUtf8(""))
		self.f_lens.setItemText(0, _fromUtf8(""))
		self.f_lens.addItem(_fromUtf8(""))
		self.f_lens.addItem(_fromUtf8(""))
		self.f_lens.addItem(_fromUtf8(""))
		self.f_lens.addItem(_fromUtf8(""))
		self.f_lens.addItem(_fromUtf8(""))
		self.f_lens.addItem(_fromUtf8(""))
		self.f_lens.addItem(_fromUtf8(""))
		self.f_lens.addItem(_fromUtf8(""))
		self.f_lens.addItem(_fromUtf8(""))
		self.f_lens.addItem(_fromUtf8(""))
		self.f_lens.addItem(_fromUtf8(""))
		self.f_lens.addItem(_fromUtf8(""))
		self.f_lens.addItem(_fromUtf8(""))
		self.f_lens.addItem(_fromUtf8(""))
		self.f_lens.addItem(_fromUtf8(""))
		self.f_lens.addItem(_fromUtf8(""))
		self.f_lens.addItem(_fromUtf8(""))
		self.f_lens.addItem(_fromUtf8(""))
		self.f_lens.addItem(_fromUtf8(""))
		self.formLayout_5.setWidget(1, QtGui.QFormLayout.FieldRole, self.f_lens)
		self.cameraLabel_2 = QtGui.QLabel(self.groupBox_2)
		self.cameraLabel_2.setMinimumSize(QtCore.QSize(57, 0))
		self.cameraLabel_2.setMaximumSize(QtCore.QSize(50, 16777215))
		self.cameraLabel_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.cameraLabel_2.setObjectName(_fromUtf8("cameraLabel_2"))

		self.formLayout_5.setWidget(3, QtGui.QFormLayout.LabelRole, self.cameraLabel_2)
		self.f_camera = ComboBox(self.groupBox_2)
		self.f_camera.setMinimumSize(QtCore.QSize(101, 0))
		self.f_camera.setEditable(True)
		self.f_camera.setInsertPolicy(QtGui.QComboBox.InsertAlphabetically)
		self.f_camera.setObjectName(_fromUtf8("f_camera"))

		self.f_camera.addItem(_fromUtf8(""))
		self.f_camera.setItemText(0, _fromUtf8(""))
		self.f_camera.addItem(_fromUtf8(""))
		self.f_camera.addItem(_fromUtf8(""))
		self.f_camera.addItem(_fromUtf8(""))
		self.f_camera.addItem(_fromUtf8(""))
		self.f_camera.addItem(_fromUtf8(""))
		self.f_camera.addItem(_fromUtf8(""))
		self.f_camera.addItem(_fromUtf8(""))
		self.f_camera.addItem(_fromUtf8(""))
		self.f_camera.addItem(_fromUtf8(""))
		self.f_camera.addItem(_fromUtf8(""))
		self.formLayout_5.setWidget(3, QtGui.QFormLayout.FieldRole, self.f_camera)
		self.fStopLabel_2 = QtGui.QLabel(self.groupBox_2)
		self.fStopLabel_2.setEnabled(True)
		self.fStopLabel_2.setMinimumSize(QtCore.QSize(57, 0))
		self.fStopLabel_2.setMaximumSize(QtCore.QSize(50, 16777215))
		self.fStopLabel_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.fStopLabel_2.setObjectName(_fromUtf8("fStopLabel_2"))

		self.formLayout_5.setWidget(4, QtGui.QFormLayout.LabelRole, self.fStopLabel_2)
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
		self.formLayout_5.setWidget(4, QtGui.QFormLayout.FieldRole, self.f_aperture)
		self.shutterLabel_2 = QtGui.QLabel(self.groupBox_2)
		self.shutterLabel_2.setEnabled(True)
		self.shutterLabel_2.setMinimumSize(QtCore.QSize(57, 0))
		self.shutterLabel_2.setMaximumSize(QtCore.QSize(50, 16777215))
		self.shutterLabel_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.shutterLabel_2.setObjectName(_fromUtf8("shutterLabel_2"))

		self.formLayout_5.setWidget(5, QtGui.QFormLayout.LabelRole, self.shutterLabel_2)
		self.iSOLabel_2 = QtGui.QLabel(self.groupBox_2)
		self.iSOLabel_2.setEnabled(True)
		self.iSOLabel_2.setMinimumSize(QtCore.QSize(57, 0))
		self.iSOLabel_2.setMaximumSize(QtCore.QSize(50, 16777215))
		self.iSOLabel_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.iSOLabel_2.setObjectName(_fromUtf8("iSOLabel_2"))

		self.formLayout_5.setWidget(6, QtGui.QFormLayout.LabelRole, self.iSOLabel_2)
		self.copyFromLabel = QtGui.QLabel(self.groupBox_2)
		self.copyFromLabel.setMinimumSize(QtCore.QSize(60, 0))
		self.copyFromLabel.setMaximumSize(QtCore.QSize(60, 16777215))
		self.copyFromLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.copyFromLabel.setObjectName(_fromUtf8("copyFromLabel"))

		self.formLayout_5.setWidget(0, QtGui.QFormLayout.LabelRole, self.copyFromLabel)
		self.copyFromLineEdit = QtGui.QLineEdit(self.groupBox_2)
		self.copyFromLineEdit.setObjectName(_fromUtf8("copyFromLineEdit"))

		self.formLayout_5.setWidget(0, QtGui.QFormLayout.FieldRole, self.copyFromLineEdit)
		self.f_shutter = QtGui.QComboBox(self.groupBox_2)
		self.f_shutter.setEditable(True)
		self.f_shutter.setInsertPolicy(QtGui.QComboBox.InsertAlphabetically)
		self.f_shutter.setObjectName(_fromUtf8("f_shutter"))

		self.formLayout_5.setWidget(5, QtGui.QFormLayout.FieldRole, self.f_shutter)
		self.f_iso = QtGui.QComboBox(self.groupBox_2)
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
		self.formLayout_5.setWidget(6, QtGui.QFormLayout.FieldRole, self.f_iso)
		self.verticalLayout_2.addLayout(self.formLayout_5)
		spacerItem5 = QtGui.QSpacerItem(20, 65, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem5)
		self.horizontalLayout_2.addWidget(self.groupBox_2)
		spacerItem6 = QtGui.QSpacerItem(101, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem6)
		self.verticalLayout_10 = QtGui.QVBoxLayout()
		self.verticalLayout_10.setObjectName(_fromUtf8("verticalLayout_10"))

		self.button_create_take = QtGui.QPushButton(self.widget)
		self.button_create_take.setMinimumSize(QtCore.QSize(100, 30))
		self.button_create_take.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_create_take.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.button_create_take.setObjectName(_fromUtf8("button_create_take"))

		self.verticalLayout_10.addWidget(self.button_create_take)
		self.button_finish_take = QtGui.QPushButton(self.widget)
		self.button_finish_take.setMinimumSize(QtCore.QSize(100, 30))
		self.button_finish_take.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_finish_take.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.button_finish_take.setObjectName(_fromUtf8("button_finish_take"))

		self.verticalLayout_10.addWidget(self.button_finish_take)
		self.button_open_dir = QtGui.QPushButton(self.widget)
		self.button_open_dir.setMinimumSize(QtCore.QSize(68, 30))
		self.button_open_dir.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_open_dir.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.button_open_dir.setObjectName(_fromUtf8("button_open_dir"))

		self.verticalLayout_10.addWidget(self.button_open_dir)
		self.button_open_refresh_qshot = QtGui.QPushButton(self.widget)
		self.button_open_refresh_qshot.setMinimumSize(QtCore.QSize(68, 30))
		self.button_open_refresh_qshot.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_open_refresh_qshot.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.button_open_refresh_qshot.setObjectName(_fromUtf8("button_open_refresh_qshot"))

		self.verticalLayout_10.addWidget(self.button_open_refresh_qshot)
		self.button_open_dir_2 = QtGui.QPushButton(self.widget)
		self.button_open_dir_2.setEnabled(False)
		self.button_open_dir_2.setMinimumSize(QtCore.QSize(68, 30))
		self.button_open_dir_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_open_dir_2.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: rgb(110,110,110);\n"
"    color: rgb(150,150,150);\n"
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
		self.button_open_dir_2.setObjectName(_fromUtf8("button_open_dir_2"))

		self.verticalLayout_10.addWidget(self.button_open_dir_2)
		self.button_open_virtual_conform = QtGui.QPushButton(self.widget)
		self.button_open_virtual_conform.setEnabled(False)
		self.button_open_virtual_conform.setMinimumSize(QtCore.QSize(68, 30))
		self.button_open_virtual_conform.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_open_virtual_conform.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: rgb(110,110,110);\n"
"    color: rgb(150,150,150);\n"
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
		self.button_open_virtual_conform.setObjectName(_fromUtf8("button_open_virtual_conform"))

		self.verticalLayout_10.addWidget(self.button_open_virtual_conform)
		self.button_open_dir_3 = QtGui.QPushButton(self.widget)
		self.button_open_dir_3.setEnabled(False)
		self.button_open_dir_3.setMinimumSize(QtCore.QSize(68, 30))
		self.button_open_dir_3.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_open_dir_3.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: rgb(110,110,110);\n"
"    color: rgb(150,150,150);\n"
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
		self.button_open_dir_3.setObjectName(_fromUtf8("button_open_dir_3"))

		self.verticalLayout_10.addWidget(self.button_open_dir_3)
		spacerItem7 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_10.addItem(spacerItem7)
		self.horizontalLayout_2.addLayout(self.verticalLayout_10)
		self.verticalLayout_3.addWidget(self.widget)
		self.groupBox_3 = QtGui.QGroupBox(self.centralwidget)
		self.groupBox_3.setFlat(True)
		self.groupBox_3.setObjectName(_fromUtf8("groupBox_3"))

		self.verticalLayout_5 = QtGui.QVBoxLayout(self.groupBox_3)
		self.verticalLayout_5.setContentsMargins(0, -1, 0, 0)
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.f_comments = CompletionTextEdit(self.groupBox_3)
		font = QtGui.QFont()
		font.setPointSize(9)
		self.f_comments.setFont(font)
		self.f_comments.setTabChangesFocus(True)
		self.f_comments.setObjectName(_fromUtf8("f_comments"))

		self.verticalLayout_5.addWidget(self.f_comments)
		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.label = QtGui.QLabel(self.groupBox_3)
		font = QtGui.QFont()
		font.setWeight(75)
		font.setBold(True)
		self.label.setFont(font)
		self.label.setStyleSheet(_fromUtf8("color: rgb(153, 153, 153)"))
		self.label.setObjectName(_fromUtf8("label"))

		self.horizontalLayout.addWidget(self.label)
		self.f_path = QtGui.QLineEdit(self.groupBox_3)
		self.f_path.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_path.setStyleSheet(_fromUtf8("color: rgb(173, 173, 173);\n"
"background-color:   transparent;"))
		self.f_path.setFrame(False)
		self.f_path.setReadOnly(True)
		self.f_path.setObjectName(_fromUtf8("f_path"))

		self.horizontalLayout.addWidget(self.f_path)
		self.shoot_frames_refreshCheckBox = QtGui.QCheckBox(self.groupBox_3)
		self.shoot_frames_refreshCheckBox.setChecked(True)
		self.shoot_frames_refreshCheckBox.setObjectName(_fromUtf8("shoot_frames_refreshCheckBox"))

		self.horizontalLayout.addWidget(self.shoot_frames_refreshCheckBox)
		self.shoot_frames_thumbnailCheckBox = QtGui.QCheckBox(self.groupBox_3)
		self.shoot_frames_thumbnailCheckBox.setObjectName(_fromUtf8("shoot_frames_thumbnailCheckBox"))

		self.horizontalLayout.addWidget(self.shoot_frames_thumbnailCheckBox)
		self.f_id = QtGui.QLineEdit(self.groupBox_3)
		self.f_id.setMaximumSize(QtCore.QSize(40, 16777215))
		self.f_id.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_id.setObjectName(_fromUtf8("f_id"))

		self.horizontalLayout.addWidget(self.f_id)
		self.shoot_frames_spinBox = QtGui.QSpinBox(self.groupBox_3)
		self.shoot_frames_spinBox.setFocusPolicy(QtCore.Qt.NoFocus)
		self.shoot_frames_spinBox.setProperty(_fromUtf8("value"), 1)
		self.shoot_frames_spinBox.setObjectName(_fromUtf8("shoot_frames_spinBox"))

		self.horizontalLayout.addWidget(self.shoot_frames_spinBox)
		self.verticalLayout_5.addLayout(self.horizontalLayout)
		self.verticalLayout_3.addWidget(self.groupBox_3)
		MainWindow.setCentralWidget(self.centralwidget)
		self.menubar = QtGui.QMenuBar(MainWindow)
		self.menubar.setGeometry(QtCore.QRect(0, 0, 779, 21))
		self.menubar.setObjectName(_fromUtf8("menubar"))

		self.menuDo_Shit = QtGui.QMenu(self.menubar)
		self.menuDo_Shit.setObjectName(_fromUtf8("menuDo_Shit"))

		self.menuDebug = QtGui.QMenu(self.menubar)
		self.menuDebug.setObjectName(_fromUtf8("menuDebug"))

		self.menuSync = QtGui.QMenu(self.menubar)
		self.menuSync.setObjectName(_fromUtf8("menuSync"))

		MainWindow.setMenuBar(self.menubar)
		self.statusbar = QtGui.QStatusBar(MainWindow)
		self.statusbar.setObjectName(_fromUtf8("statusbar"))

		MainWindow.setStatusBar(self.statusbar)
		self.actionExport_Audio = QtGui.QAction(MainWindow)
		self.actionExport_Audio.setObjectName(_fromUtf8("actionExport_Audio"))

		self.actionCreate_X_Sheets = QtGui.QAction(MainWindow)
		self.actionCreate_X_Sheets.setObjectName(_fromUtf8("actionCreate_X_Sheets"))

		self.actionPlay_Sequence_Animatic = QtGui.QAction(MainWindow)
		self.actionPlay_Sequence_Animatic.setObjectName(_fromUtf8("actionPlay_Sequence_Animatic"))

		self.actionShow_CutList = QtGui.QAction(MainWindow)
		self.actionShow_CutList.setObjectName(_fromUtf8("actionShow_CutList"))

		self.actionShow_LogWindow = QtGui.QAction(MainWindow)
		self.actionShow_LogWindow.setObjectName(_fromUtf8("actionShow_LogWindow"))

		self.actionSync_Files = QtGui.QAction(MainWindow)
		self.actionSync_Files.setObjectName(_fromUtf8("actionSync_Files"))

		self.actionSync_Qshot = QtGui.QAction(MainWindow)
		self.actionSync_Qshot.setObjectName(_fromUtf8("actionSync_Qshot"))

		self.menuDo_Shit.addAction(self.actionExport_Audio)
		self.menuDo_Shit.addAction(self.actionCreate_X_Sheets)
		self.menuDo_Shit.addSeparator()
		self.menuDo_Shit.addAction(self.actionPlay_Sequence_Animatic)
		self.menuDo_Shit.addAction(self.actionShow_CutList)
		self.menuDebug.addAction(self.actionShow_LogWindow)
		self.menuSync.addAction(self.actionSync_Files)
		self.menuSync.addAction(self.actionSync_Qshot)
		self.menubar.addAction(self.menuDo_Shit.menuAction())
		self.menubar.addAction(self.menuSync.menuAction())
		self.menubar.addAction(self.menuDebug.menuAction())

		self.retranslateUi(MainWindow)
		QtCore.QObject.connect(self.shoot_frames_refreshCheckBox, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.shoot_frames_thumbnailCheckBox.setEnabled)
		QtCore.QMetaObject.connectSlotsByName(MainWindow)
		MainWindow.setTabOrder(self.f_comments, self.f_animator)
		MainWindow.setTabOrder(self.f_animator, self.f_lighting_camera)
		MainWindow.setTabOrder(self.f_lighting_camera, self.f_camera_assistant)
		MainWindow.setTabOrder(self.f_camera_assistant, self.f_layer)
		MainWindow.setTabOrder(self.f_layer, self.f_takenum)
		MainWindow.setTabOrder(self.f_takenum, self.f_length)
		MainWindow.setTabOrder(self.f_length, self.f_lens)
		MainWindow.setTabOrder(self.f_lens, self.f_camera)
		MainWindow.setTabOrder(self.f_camera, self.f_aperture)
		MainWindow.setTabOrder(self.f_aperture, self.f_status)
		MainWindow.setTabOrder(self.f_status, self.copyFromLineEdit)
		MainWindow.setTabOrder(self.copyFromLineEdit, self.shoot_frames_thumbnailCheckBox)

	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(QtGui.QApplication.translate("MainWindow", "QTake beta 1", None, QtGui.QApplication.UnicodeUTF8))
		self.label_shotname.setText(QtGui.QApplication.translate("MainWindow", "q888.8_s888.8", None, QtGui.QApplication.UnicodeUTF8))
		self.button_select_shot.setText(QtGui.QApplication.translate("MainWindow", "Select Shot", None, QtGui.QApplication.UnicodeUTF8))
		self.label_layer_take.setText(QtGui.QApplication.translate("MainWindow", "anim 1 - take 1", None, QtGui.QApplication.UnicodeUTF8))
		self.f_shortname.setText(QtGui.QApplication.translate("MainWindow", "m88", None, QtGui.QApplication.UnicodeUTF8))
		self.label_length.setText(QtGui.QApplication.translate("MainWindow", "241 frames/5.9 sec", None, QtGui.QApplication.UnicodeUTF8))
		self.shotLabel_3.setText(QtGui.QApplication.translate("MainWindow", "Animator", None, QtGui.QApplication.UnicodeUTF8))
		self.f_animator.setItemText(1, QtGui.QApplication.translate("MainWindow", "Cesar", None, QtGui.QApplication.UnicodeUTF8))
		self.f_animator.setItemText(2, QtGui.QApplication.translate("MainWindow", "Fabrice", None, QtGui.QApplication.UnicodeUTF8))
		self.f_animator.setItemText(3, QtGui.QApplication.translate("MainWindow", "Jens", None, QtGui.QApplication.UnicodeUTF8))
		self.f_animator.setItemText(4, QtGui.QApplication.translate("MainWindow", "Marcos", None, QtGui.QApplication.UnicodeUTF8))
		self.f_animator.setItemText(5, QtGui.QApplication.translate("MainWindow", "Steve", None, QtGui.QApplication.UnicodeUTF8))
		self.f_animator.setItemText(6, QtGui.QApplication.translate("MainWindow", "Todor", None, QtGui.QApplication.UnicodeUTF8))
		self.layerLabel_3.setText(QtGui.QApplication.translate("MainWindow", "Cinematography", None, QtGui.QApplication.UnicodeUTF8))
		self.f_lighting_camera.setItemText(1, QtGui.QApplication.translate("MainWindow", "Janne", None, QtGui.QApplication.UnicodeUTF8))
		self.f_lighting_camera.setItemText(2, QtGui.QApplication.translate("MainWindow", "Morten.s", None, QtGui.QApplication.UnicodeUTF8))
		self.takeLabel_3.setText(QtGui.QApplication.translate("MainWindow", "Cam Assistant", None, QtGui.QApplication.UnicodeUTF8))
		self.f_camera_assistant.setItemText(1, QtGui.QApplication.translate("MainWindow", "Truls", None, QtGui.QApplication.UnicodeUTF8))
		self.f_camera_assistant.setItemText(2, QtGui.QApplication.translate("MainWindow", "Ove", None, QtGui.QApplication.UnicodeUTF8))
		self.statusLabel.setText(QtGui.QApplication.translate("MainWindow", "Status", None, QtGui.QApplication.UnicodeUTF8))
		self.groupBox.setTitle(QtGui.QApplication.translate("MainWindow", "Take Settings", None, QtGui.QApplication.UnicodeUTF8))
		self.mode_create.setText(QtGui.QApplication.translate("MainWindow", "Create", None, QtGui.QApplication.UnicodeUTF8))
		self.mode_edit.setText(QtGui.QApplication.translate("MainWindow", "Edit", None, QtGui.QApplication.UnicodeUTF8))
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
		self.lengthLabel_2.setText(QtGui.QApplication.translate("MainWindow", "Length ", None, QtGui.QApplication.UnicodeUTF8))
		self.f_length.setToolTip(QtGui.QApplication.translate("MainWindow", "For anim takes, the total length of the shot - inclusing head and tail. For other layers, the default is a single frame.", None, QtGui.QApplication.UnicodeUTF8))
		self.f_length.setStatusTip(QtGui.QApplication.translate("MainWindow", "For anim takes, the total length of the shot - inclusing head and tail. For other layers, the default is a single frame.", None, QtGui.QApplication.UnicodeUTF8))
		self.f_include_audio.setText(QtGui.QApplication.translate("MainWindow", "Include Audio", None, QtGui.QApplication.UnicodeUTF8))
		self.groupBox_2.setTitle(QtGui.QApplication.translate("MainWindow", "Camera", None, QtGui.QApplication.UnicodeUTF8))
		self.lensLabel.setToolTip(QtGui.QApplication.translate("MainWindow", "Select the lens that is used. This must be entered manually.", None, QtGui.QApplication.UnicodeUTF8))
		self.lensLabel.setStatusTip(QtGui.QApplication.translate("MainWindow", "Select the lens that is used. This must be entered manually.", None, QtGui.QApplication.UnicodeUTF8))
		self.lensLabel.setText(QtGui.QApplication.translate("MainWindow", "Lens", None, QtGui.QApplication.UnicodeUTF8))
		self.f_lens.setToolTip(QtGui.QApplication.translate("MainWindow", "Select the lens that is used. This must be entered manually.", None, QtGui.QApplication.UnicodeUTF8))
		self.f_lens.setStatusTip(QtGui.QApplication.translate("MainWindow", "Select the lens that is used. This must be entered manually.", None, QtGui.QApplication.UnicodeUTF8))
		self.f_lens.setItemText(1, QtGui.QApplication.translate("MainWindow", "14 CM", None, QtGui.QApplication.UnicodeUTF8))
		self.f_lens.setItemText(2, QtGui.QApplication.translate("MainWindow", "18 CM", None, QtGui.QApplication.UnicodeUTF8))
		self.f_lens.setItemText(3, QtGui.QApplication.translate("MainWindow", "18 LT", None, QtGui.QApplication.UnicodeUTF8))
		self.f_lens.setItemText(4, QtGui.QApplication.translate("MainWindow", "20 TM", None, QtGui.QApplication.UnicodeUTF8))
		self.f_lens.setItemText(5, QtGui.QApplication.translate("MainWindow", "24 LT", None, QtGui.QApplication.UnicodeUTF8))
		self.f_lens.setItemText(6, QtGui.QApplication.translate("MainWindow", "24 CM", None, QtGui.QApplication.UnicodeUTF8))
		self.f_lens.setItemText(7, QtGui.QApplication.translate("MainWindow", "28 CM", None, QtGui.QApplication.UnicodeUTF8))
		self.f_lens.setItemText(8, QtGui.QApplication.translate("MainWindow", "28 TM", None, QtGui.QApplication.UnicodeUTF8))
		self.f_lens.setItemText(9, QtGui.QApplication.translate("MainWindow", "35 CM", None, QtGui.QApplication.UnicodeUTF8))
		self.f_lens.setItemText(10, QtGui.QApplication.translate("MainWindow", "35 LT", None, QtGui.QApplication.UnicodeUTF8))
		self.f_lens.setItemText(11, QtGui.QApplication.translate("MainWindow", "35 TM", None, QtGui.QApplication.UnicodeUTF8))
		self.f_lens.setItemText(12, QtGui.QApplication.translate("MainWindow", "50 CM", None, QtGui.QApplication.UnicodeUTF8))
		self.f_lens.setItemText(13, QtGui.QApplication.translate("MainWindow", "50 LT", None, QtGui.QApplication.UnicodeUTF8))
		self.f_lens.setItemText(14, QtGui.QApplication.translate("MainWindow", "55 CM", None, QtGui.QApplication.UnicodeUTF8))
		self.f_lens.setItemText(15, QtGui.QApplication.translate("MainWindow", "55 LT", None, QtGui.QApplication.UnicodeUTF8))
		self.f_lens.setItemText(16, QtGui.QApplication.translate("MainWindow", "55 TM", None, QtGui.QApplication.UnicodeUTF8))
		self.f_lens.setItemText(17, QtGui.QApplication.translate("MainWindow", "85 CM", None, QtGui.QApplication.UnicodeUTF8))
		self.f_lens.setItemText(18, QtGui.QApplication.translate("MainWindow", "85 LT", None, QtGui.QApplication.UnicodeUTF8))
		self.f_lens.setItemText(19, QtGui.QApplication.translate("MainWindow", "75 TM", None, QtGui.QApplication.UnicodeUTF8))
		self.cameraLabel_2.setStatusTip(QtGui.QApplication.translate("MainWindow", "Select the camera that is used. This must be entered manually.", None, QtGui.QApplication.UnicodeUTF8))
		self.cameraLabel_2.setWhatsThis(QtGui.QApplication.translate("MainWindow", "Select the camera that is used. This must be entered manually.", None, QtGui.QApplication.UnicodeUTF8))
		self.cameraLabel_2.setText(QtGui.QApplication.translate("MainWindow", "Camera", None, QtGui.QApplication.UnicodeUTF8))
		self.f_camera.setStatusTip(QtGui.QApplication.translate("MainWindow", "Select the camera that is used. This must be entered manually.", None, QtGui.QApplication.UnicodeUTF8))
		self.f_camera.setWhatsThis(QtGui.QApplication.translate("MainWindow", "Select the camera that is used. This must be entered manually.", None, QtGui.QApplication.UnicodeUTF8))
		self.f_camera.setItemText(1, QtGui.QApplication.translate("MainWindow", "1 - Canon 7d", None, QtGui.QApplication.UnicodeUTF8))
		self.f_camera.setItemText(2, QtGui.QApplication.translate("MainWindow", "2 - Canon 7d", None, QtGui.QApplication.UnicodeUTF8))
		self.f_camera.setItemText(3, QtGui.QApplication.translate("MainWindow", "3 - Canon 7d", None, QtGui.QApplication.UnicodeUTF8))
		self.f_camera.setItemText(4, QtGui.QApplication.translate("MainWindow", "4 - Canon 7d", None, QtGui.QApplication.UnicodeUTF8))
		self.f_camera.setItemText(5, QtGui.QApplication.translate("MainWindow", "5 - Canon 7d", None, QtGui.QApplication.UnicodeUTF8))
		self.f_camera.setItemText(6, QtGui.QApplication.translate("MainWindow", "6 - Canon 7d", None, QtGui.QApplication.UnicodeUTF8))
		self.f_camera.setItemText(7, QtGui.QApplication.translate("MainWindow", "7 - Canon 7d", None, QtGui.QApplication.UnicodeUTF8))
		self.f_camera.setItemText(8, QtGui.QApplication.translate("MainWindow", "8 - Canon 7d", None, QtGui.QApplication.UnicodeUTF8))
		self.f_camera.setItemText(9, QtGui.QApplication.translate("MainWindow", "9 - Canon 7d", None, QtGui.QApplication.UnicodeUTF8))
		self.f_camera.setItemText(10, QtGui.QApplication.translate("MainWindow", "Canon 700d (jo test)", None, QtGui.QApplication.UnicodeUTF8))
		self.fStopLabel_2.setToolTip(QtGui.QApplication.translate("MainWindow", "F-Stop is extracted automatically from the Dragon take.xml file", None, QtGui.QApplication.UnicodeUTF8))
		self.fStopLabel_2.setStatusTip(QtGui.QApplication.translate("MainWindow", "F-Stop is extracted automatically from the Dragon take.xml file", None, QtGui.QApplication.UnicodeUTF8))
		self.fStopLabel_2.setText(QtGui.QApplication.translate("MainWindow", "F-Stop", None, QtGui.QApplication.UnicodeUTF8))
		self.f_aperture.setToolTip(QtGui.QApplication.translate("MainWindow", "F-Stop is extracted automatically from the Dragon take.xml file", None, QtGui.QApplication.UnicodeUTF8))
		self.f_aperture.setStatusTip(QtGui.QApplication.translate("MainWindow", "F-Stop is extracted automatically from the Dragon take.xml file", None, QtGui.QApplication.UnicodeUTF8))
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
		self.copyFromLabel.setText(QtGui.QApplication.translate("MainWindow", "Copy From", None, QtGui.QApplication.UnicodeUTF8))
		self.f_iso.setItemText(1, QtGui.QApplication.translate("MainWindow", "100", None, QtGui.QApplication.UnicodeUTF8))
		self.f_iso.setItemText(2, QtGui.QApplication.translate("MainWindow", "125", None, QtGui.QApplication.UnicodeUTF8))
		self.f_iso.setItemText(3, QtGui.QApplication.translate("MainWindow", "160", None, QtGui.QApplication.UnicodeUTF8))
		self.f_iso.setItemText(4, QtGui.QApplication.translate("MainWindow", "200", None, QtGui.QApplication.UnicodeUTF8))
		self.f_iso.setItemText(5, QtGui.QApplication.translate("MainWindow", "250", None, QtGui.QApplication.UnicodeUTF8))
		self.f_iso.setItemText(6, QtGui.QApplication.translate("MainWindow", "320", None, QtGui.QApplication.UnicodeUTF8))
		self.f_iso.setItemText(7, QtGui.QApplication.translate("MainWindow", "400", None, QtGui.QApplication.UnicodeUTF8))
		self.f_iso.setItemText(8, QtGui.QApplication.translate("MainWindow", "800", None, QtGui.QApplication.UnicodeUTF8))
		self.f_iso.setItemText(9, QtGui.QApplication.translate("MainWindow", "1600", None, QtGui.QApplication.UnicodeUTF8))
		self.button_create_take.setToolTip(QtGui.QApplication.translate("MainWindow", "Create the Dragon take folder, and add the take to Qshot", None, QtGui.QApplication.UnicodeUTF8))
		self.button_create_take.setStatusTip(QtGui.QApplication.translate("MainWindow", "Create the Dragon take folder, and add the take to Qshot", None, QtGui.QApplication.UnicodeUTF8))
		self.button_create_take.setText(QtGui.QApplication.translate("MainWindow", "Create Take", None, QtGui.QApplication.UnicodeUTF8))
		self.button_finish_take.setToolTip(QtGui.QApplication.translate("MainWindow", "Conform and copy to server", None, QtGui.QApplication.UnicodeUTF8))
		self.button_finish_take.setStatusTip(QtGui.QApplication.translate("MainWindow", "Conform and copy to server", None, QtGui.QApplication.UnicodeUTF8))
		self.button_finish_take.setText(QtGui.QApplication.translate("MainWindow", "Finish Take", None, QtGui.QApplication.UnicodeUTF8))
		self.button_open_dir.setToolTip(QtGui.QApplication.translate("MainWindow", "Open the main scene folder", None, QtGui.QApplication.UnicodeUTF8))
		self.button_open_dir.setStatusTip(QtGui.QApplication.translate("MainWindow", "Open the main scene folder", None, QtGui.QApplication.UnicodeUTF8))
		self.button_open_dir.setText(QtGui.QApplication.translate("MainWindow", "Open Folder", None, QtGui.QApplication.UnicodeUTF8))
		self.button_open_refresh_qshot.setToolTip(QtGui.QApplication.translate("MainWindow", "Extract frame and take info, and regenerate thumbnails", None, QtGui.QApplication.UnicodeUTF8))
		self.button_open_refresh_qshot.setStatusTip(QtGui.QApplication.translate("MainWindow", "Extract frame and take info, and regenerate thumbnails", None, QtGui.QApplication.UnicodeUTF8))
		self.button_open_refresh_qshot.setText(QtGui.QApplication.translate("MainWindow", "Refresh Qshot", None, QtGui.QApplication.UnicodeUTF8))
		self.button_open_dir_2.setToolTip(QtGui.QApplication.translate("MainWindow", "Not implemented", None, QtGui.QApplication.UnicodeUTF8))
		self.button_open_dir_2.setStatusTip(QtGui.QApplication.translate("MainWindow", "Not implemented", None, QtGui.QApplication.UnicodeUTF8))
		self.button_open_dir_2.setText(QtGui.QApplication.translate("MainWindow", "Open in Qshot", None, QtGui.QApplication.UnicodeUTF8))
		self.button_open_virtual_conform.setToolTip(QtGui.QApplication.translate("MainWindow", "Not implemented", None, QtGui.QApplication.UnicodeUTF8))
		self.button_open_virtual_conform.setStatusTip(QtGui.QApplication.translate("MainWindow", "Not implemented", None, QtGui.QApplication.UnicodeUTF8))
		self.button_open_virtual_conform.setText(QtGui.QApplication.translate("MainWindow", "Play", None, QtGui.QApplication.UnicodeUTF8))
		self.button_open_dir_3.setToolTip(QtGui.QApplication.translate("MainWindow", "Not implemented", None, QtGui.QApplication.UnicodeUTF8))
		self.button_open_dir_3.setStatusTip(QtGui.QApplication.translate("MainWindow", "Not implemented", None, QtGui.QApplication.UnicodeUTF8))
		self.button_open_dir_3.setText(QtGui.QApplication.translate("MainWindow", "Settings", None, QtGui.QApplication.UnicodeUTF8))
		self.groupBox_3.setTitle(QtGui.QApplication.translate("MainWindow", "Shoot Notes ", None, QtGui.QApplication.UnicodeUTF8))
		self.label.setText(QtGui.QApplication.translate("MainWindow", "Take Folder:", None, QtGui.QApplication.UnicodeUTF8))
		self.shoot_frames_refreshCheckBox.setText(QtGui.QApplication.translate("MainWindow", "rfr", None, QtGui.QApplication.UnicodeUTF8))
		self.shoot_frames_thumbnailCheckBox.setText(QtGui.QApplication.translate("MainWindow", "thm", None, QtGui.QApplication.UnicodeUTF8))
		self.menuDo_Shit.setTitle(QtGui.QApplication.translate("MainWindow", "Sequence", None, QtGui.QApplication.UnicodeUTF8))
		self.menuDebug.setTitle(QtGui.QApplication.translate("MainWindow", "Debug", None, QtGui.QApplication.UnicodeUTF8))
		self.menuSync.setTitle(QtGui.QApplication.translate("MainWindow", "Sync", None, QtGui.QApplication.UnicodeUTF8))
		self.actionExport_Audio.setText(QtGui.QApplication.translate("MainWindow", "Export Audio", None, QtGui.QApplication.UnicodeUTF8))
		self.actionCreate_X_Sheets.setText(QtGui.QApplication.translate("MainWindow", "Create X-Sheets", None, QtGui.QApplication.UnicodeUTF8))
		self.actionPlay_Sequence_Animatic.setText(QtGui.QApplication.translate("MainWindow", "Play Sequence", None, QtGui.QApplication.UnicodeUTF8))
		self.actionShow_CutList.setText(QtGui.QApplication.translate("MainWindow", "Show CutList", None, QtGui.QApplication.UnicodeUTF8))
		self.actionShow_LogWindow.setText(QtGui.QApplication.translate("MainWindow", "Show LogWindow", None, QtGui.QApplication.UnicodeUTF8))
		self.actionSync_Files.setText(QtGui.QApplication.translate("MainWindow", "Sync Files", None, QtGui.QApplication.UnicodeUTF8))
		self.actionSync_Qshot.setText(QtGui.QApplication.translate("MainWindow", "Sync Qshot", None, QtGui.QApplication.UnicodeUTF8))

from qshot.gui.widgets import FlatHoverButt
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

