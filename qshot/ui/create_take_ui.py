
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_Form(object):
	def setupUi(self, Form):
		Form.setObjectName(_fromUtf8("Form"))

		Form.resize(799, 518)
		self.verticalLayout_4 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.label_4 = QtGui.QLabel(Form)
		font = QtGui.QFont()
		font.setPointSize(14)
		font.setWeight(75)
		font.setBold(True)
		self.label_4.setFont(font)
		self.label_4.setObjectName(_fromUtf8("label_4"))

		self.horizontalLayout_4.addWidget(self.label_4)
		spacerItem = QtGui.QSpacerItem(74, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_4.addItem(spacerItem)
		self.label_3 = QtGui.QLabel(Form)
		font = QtGui.QFont()
		font.setWeight(75)
		font.setBold(True)
		self.label_3.setFont(font)
		self.label_3.setObjectName(_fromUtf8("label_3"))

		self.horizontalLayout_4.addWidget(self.label_3)
		self.radioButton = QtGui.QRadioButton(Form)
		self.radioButton.setObjectName(_fromUtf8("radioButton"))

		self.horizontalLayout_4.addWidget(self.radioButton)
		self.radioButton_3 = QtGui.QRadioButton(Form)
		self.radioButton_3.setObjectName(_fromUtf8("radioButton_3"))

		self.horizontalLayout_4.addWidget(self.radioButton_3)
		self.radioButton_2 = QtGui.QRadioButton(Form)
		self.radioButton_2.setObjectName(_fromUtf8("radioButton_2"))

		self.horizontalLayout_4.addWidget(self.radioButton_2)
		self.radioButton_4 = QtGui.QRadioButton(Form)
		self.radioButton_4.setObjectName(_fromUtf8("radioButton_4"))

		self.horizontalLayout_4.addWidget(self.radioButton_4)
		self.verticalLayout_4.addLayout(self.horizontalLayout_4)
		self.tabWidget = QtGui.QTabWidget(Form)
		self.tabWidget.setMaximumSize(QtCore.QSize(16777215, 374))
		self.tabWidget.setDocumentMode(True)
		self.tabWidget.setObjectName(_fromUtf8("tabWidget"))

		self.tab = QtGui.QWidget()
		self.tab.setObjectName(_fromUtf8("tab"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout(self.tab)
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.frame = QtGui.QFrame(self.tab)
		self.frame.setMaximumSize(QtCore.QSize(231, 16777215))
		self.frame.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame.setFrameShadow(QtGui.QFrame.Raised)
		self.frame.setObjectName(_fromUtf8("frame"))

		self.verticalLayout = QtGui.QVBoxLayout(self.frame)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.button_shoot = QtGui.QPushButton(self.frame)
		self.button_shoot.setMaximumSize(QtCore.QSize(215, 143))
		self.button_shoot.setText(_fromUtf8(""))
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("S:/pipeline/qshot_storage/thumbnails/Version/11713/q001.0_s001.0_thumbnail_320.jpg")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_shoot.setIcon(icon)
		self.button_shoot.setIconSize(QtCore.QSize(250, 264))
		self.button_shoot.setObjectName(_fromUtf8("button_shoot"))

		self.verticalLayout.addWidget(self.button_shoot)
		self.f_shot = QtGui.QLineEdit(self.frame)
		self.f_shot.setObjectName(_fromUtf8("f_shot"))

		self.verticalLayout.addWidget(self.f_shot)
		self.label_2 = QtGui.QLabel(self.frame)
		self.label_2.setObjectName(_fromUtf8("label_2"))

		self.verticalLayout.addWidget(self.label_2)
		self.formLayout_4 = QtGui.QFormLayout()
		self.formLayout_4.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_4.setObjectName(_fromUtf8("formLayout_4"))

		self.shotLabel_3 = QtGui.QLabel(self.frame)
		self.shotLabel_3.setMinimumSize(QtCore.QSize(30, 0))
		self.shotLabel_3.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.shotLabel_3.setObjectName(_fromUtf8("shotLabel_3"))

		self.formLayout_4.setWidget(0, QtGui.QFormLayout.LabelRole, self.shotLabel_3)
		self.comboBox_5 = QtGui.QComboBox(self.frame)
		self.comboBox_5.setEditable(True)
		self.comboBox_5.setInsertPolicy(QtGui.QComboBox.InsertAtTop)
		self.comboBox_5.setObjectName(_fromUtf8("comboBox_5"))

		self.comboBox_5.addItem(_fromUtf8(""))
		self.comboBox_5.setItemText(0, _fromUtf8(""))
		self.comboBox_5.addItem(_fromUtf8(""))
		self.comboBox_5.addItem(_fromUtf8(""))
		self.comboBox_5.addItem(_fromUtf8(""))
		self.comboBox_5.addItem(_fromUtf8(""))
		self.comboBox_5.addItem(_fromUtf8(""))
		self.formLayout_4.setWidget(0, QtGui.QFormLayout.FieldRole, self.comboBox_5)
		self.layerLabel_3 = QtGui.QLabel(self.frame)
		self.layerLabel_3.setMinimumSize(QtCore.QSize(30, 0))
		self.layerLabel_3.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.layerLabel_3.setObjectName(_fromUtf8("layerLabel_3"))

		self.formLayout_4.setWidget(1, QtGui.QFormLayout.LabelRole, self.layerLabel_3)
		self.f_layer_3 = QtGui.QComboBox(self.frame)
		self.f_layer_3.setEditable(True)
		self.f_layer_3.setInsertPolicy(QtGui.QComboBox.InsertAtTop)
		self.f_layer_3.setObjectName(_fromUtf8("f_layer_3"))

		self.f_layer_3.addItem(_fromUtf8(""))
		self.f_layer_3.setItemText(0, _fromUtf8(""))
		self.f_layer_3.addItem(_fromUtf8(""))
		self.f_layer_3.addItem(_fromUtf8(""))
		self.formLayout_4.setWidget(1, QtGui.QFormLayout.FieldRole, self.f_layer_3)
		self.takeLabel_3 = QtGui.QLabel(self.frame)
		self.takeLabel_3.setMinimumSize(QtCore.QSize(30, 0))
		self.takeLabel_3.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.takeLabel_3.setObjectName(_fromUtf8("takeLabel_3"))

		self.formLayout_4.setWidget(2, QtGui.QFormLayout.LabelRole, self.takeLabel_3)
		self.comboBox_6 = QtGui.QComboBox(self.frame)
		self.comboBox_6.setEditable(True)
		self.comboBox_6.setInsertPolicy(QtGui.QComboBox.InsertAtTop)
		self.comboBox_6.setObjectName(_fromUtf8("comboBox_6"))

		self.comboBox_6.addItem(_fromUtf8(""))
		self.comboBox_6.setItemText(0, _fromUtf8(""))
		self.comboBox_6.addItem(_fromUtf8(""))
		self.comboBox_6.addItem(_fromUtf8(""))
		self.formLayout_4.setWidget(2, QtGui.QFormLayout.FieldRole, self.comboBox_6)
		self.verticalLayout.addLayout(self.formLayout_4)
		spacerItem1 = QtGui.QSpacerItem(17, 1, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem1)
		self.horizontalLayout_2.addWidget(self.frame)
		self.groupBox = QtGui.QGroupBox(self.tab)
		self.groupBox.setMinimumSize(QtCore.QSize(200, 0))
		self.groupBox.setMaximumSize(QtCore.QSize(200, 16777215))
		self.groupBox.setObjectName(_fromUtf8("groupBox"))

		self.verticalLayout_6 = QtGui.QVBoxLayout(self.groupBox)
		self.verticalLayout_6.setObjectName(_fromUtf8("verticalLayout_6"))

		self.formLayout = QtGui.QFormLayout()
		self.formLayout.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout.setObjectName(_fromUtf8("formLayout"))

		self.layerLabel = QtGui.QLabel(self.groupBox)
		self.layerLabel.setMinimumSize(QtCore.QSize(51, 0))
		self.layerLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.layerLabel.setObjectName(_fromUtf8("layerLabel"))

		self.formLayout.setWidget(1, QtGui.QFormLayout.LabelRole, self.layerLabel)
		self.f_layer = QtGui.QComboBox(self.groupBox)
		self.f_layer.setObjectName(_fromUtf8("f_layer"))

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
		self.f_takenum.setMinimum(1)
		self.f_takenum.setObjectName(_fromUtf8("f_takenum"))

		self.formLayout.setWidget(2, QtGui.QFormLayout.FieldRole, self.f_takenum)
		self.lengthLabel = QtGui.QLabel(self.groupBox)
		self.lengthLabel.setEnabled(False)
		self.lengthLabel.setMinimumSize(QtCore.QSize(51, 0))
		self.lengthLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.lengthLabel.setObjectName(_fromUtf8("lengthLabel"))

		self.formLayout.setWidget(3, QtGui.QFormLayout.LabelRole, self.lengthLabel)
		self.f_length = QtGui.QSpinBox(self.groupBox)
		self.f_length.setEnabled(False)
		self.f_length.setMinimum(1)
		self.f_length.setMaximum(9999)
		self.f_length.setProperty(_fromUtf8("value"), 50)
		self.f_length.setObjectName(_fromUtf8("f_length"))

		self.formLayout.setWidget(3, QtGui.QFormLayout.FieldRole, self.f_length)
		self.f_audio = QtGui.QCheckBox(self.groupBox)
		self.f_audio.setEnabled(False)
		self.f_audio.setObjectName(_fromUtf8("f_audio"))

		self.formLayout.setWidget(4, QtGui.QFormLayout.FieldRole, self.f_audio)
		self.addAudioLabel = QtGui.QLabel(self.groupBox)
		self.addAudioLabel.setEnabled(False)
		self.addAudioLabel.setMinimumSize(QtCore.QSize(51, 0))
		self.addAudioLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.addAudioLabel.setObjectName(_fromUtf8("addAudioLabel"))

		self.formLayout.setWidget(4, QtGui.QFormLayout.LabelRole, self.addAudioLabel)
		self.verticalLayout_6.addLayout(self.formLayout)
		self.f_path = QtGui.QPlainTextEdit(self.groupBox)
		self.f_path.setMaximumSize(QtCore.QSize(16777215, 50))
		self.f_path.setObjectName(_fromUtf8("f_path"))

		self.verticalLayout_6.addWidget(self.f_path)
		self.line_2 = QtGui.QFrame(self.groupBox)
		self.line_2.setFrameShape(QtGui.QFrame.HLine)
		self.line_2.setFrameShadow(QtGui.QFrame.Sunken)
		self.line_2.setObjectName(_fromUtf8("line_2"))

		self.verticalLayout_6.addWidget(self.line_2)
		self.checkBox_3 = QtGui.QCheckBox(self.groupBox)
		self.checkBox_3.setEnabled(False)
		self.checkBox_3.setObjectName(_fromUtf8("checkBox_3"))

		self.verticalLayout_6.addWidget(self.checkBox_3)
		self.checkBox = QtGui.QCheckBox(self.groupBox)
		self.checkBox.setEnabled(False)
		self.checkBox.setObjectName(_fromUtf8("checkBox"))

		self.verticalLayout_6.addWidget(self.checkBox)
		self.checkBox_2 = QtGui.QCheckBox(self.groupBox)
		self.checkBox_2.setEnabled(False)
		self.checkBox_2.setChecked(False)
		self.checkBox_2.setObjectName(_fromUtf8("checkBox_2"))

		self.verticalLayout_6.addWidget(self.checkBox_2)
		spacerItem2 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_6.addItem(spacerItem2)
		self.horizontalLayout_2.addWidget(self.groupBox)
		self.groupBox_2 = QtGui.QGroupBox(self.tab)
		self.groupBox_2.setMinimumSize(QtCore.QSize(200, 0))
		self.groupBox_2.setMaximumSize(QtCore.QSize(200, 16777215))
		self.groupBox_2.setObjectName(_fromUtf8("groupBox_2"))

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.groupBox_2)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.formLayout_5 = QtGui.QFormLayout()
		self.formLayout_5.setObjectName(_fromUtf8("formLayout_5"))

		self.cameraLabel_2 = QtGui.QLabel(self.groupBox_2)
		self.cameraLabel_2.setMinimumSize(QtCore.QSize(71, 0))
		self.cameraLabel_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.cameraLabel_2.setObjectName(_fromUtf8("cameraLabel_2"))

		self.formLayout_5.setWidget(2, QtGui.QFormLayout.LabelRole, self.cameraLabel_2)
		self.comboBox_7 = QtGui.QComboBox(self.groupBox_2)
		self.comboBox_7.setMinimumSize(QtCore.QSize(101, 0))
		self.comboBox_7.setEditable(True)
		self.comboBox_7.setInsertPolicy(QtGui.QComboBox.InsertAtTop)
		self.comboBox_7.setObjectName(_fromUtf8("comboBox_7"))

		self.comboBox_7.addItem(_fromUtf8(""))
		self.comboBox_7.setItemText(0, _fromUtf8(""))
		self.comboBox_7.addItem(_fromUtf8(""))
		self.comboBox_7.addItem(_fromUtf8(""))
		self.comboBox_7.addItem(_fromUtf8(""))
		self.comboBox_7.addItem(_fromUtf8(""))
		self.comboBox_7.addItem(_fromUtf8(""))
		self.comboBox_7.addItem(_fromUtf8(""))
		self.comboBox_7.addItem(_fromUtf8(""))
		self.comboBox_7.addItem(_fromUtf8(""))
		self.comboBox_7.addItem(_fromUtf8(""))
		self.formLayout_5.setWidget(2, QtGui.QFormLayout.FieldRole, self.comboBox_7)
		self.fStopLabel_2 = QtGui.QLabel(self.groupBox_2)
		self.fStopLabel_2.setMinimumSize(QtCore.QSize(71, 0))
		self.fStopLabel_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.fStopLabel_2.setObjectName(_fromUtf8("fStopLabel_2"))

		self.formLayout_5.setWidget(3, QtGui.QFormLayout.LabelRole, self.fStopLabel_2)
		self.comboBox_8 = QtGui.QComboBox(self.groupBox_2)
		self.comboBox_8.setMinimumSize(QtCore.QSize(101, 0))
		self.comboBox_8.setEditable(True)
		self.comboBox_8.setInsertPolicy(QtGui.QComboBox.InsertAtTop)
		self.comboBox_8.setObjectName(_fromUtf8("comboBox_8"))

		self.comboBox_8.addItem(_fromUtf8(""))
		self.comboBox_8.setItemText(0, _fromUtf8(""))
		self.comboBox_8.addItem(_fromUtf8(""))
		self.comboBox_8.addItem(_fromUtf8(""))
		self.comboBox_8.addItem(_fromUtf8(""))
		self.comboBox_8.addItem(_fromUtf8(""))
		self.comboBox_8.addItem(_fromUtf8(""))
		self.comboBox_8.addItem(_fromUtf8(""))
		self.comboBox_8.addItem(_fromUtf8(""))
		self.comboBox_8.addItem(_fromUtf8(""))
		self.comboBox_8.addItem(_fromUtf8(""))
		self.comboBox_8.addItem(_fromUtf8(""))
		self.comboBox_8.addItem(_fromUtf8(""))
		self.comboBox_8.addItem(_fromUtf8(""))
		self.comboBox_8.addItem(_fromUtf8(""))
		self.comboBox_8.addItem(_fromUtf8(""))
		self.comboBox_8.addItem(_fromUtf8(""))
		self.comboBox_8.addItem(_fromUtf8(""))
		self.comboBox_8.addItem(_fromUtf8(""))
		self.comboBox_8.addItem(_fromUtf8(""))
		self.formLayout_5.setWidget(3, QtGui.QFormLayout.FieldRole, self.comboBox_8)
		self.iSOLabel_2 = QtGui.QLabel(self.groupBox_2)
		self.iSOLabel_2.setMinimumSize(QtCore.QSize(71, 0))
		self.iSOLabel_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.iSOLabel_2.setObjectName(_fromUtf8("iSOLabel_2"))

		self.formLayout_5.setWidget(6, QtGui.QFormLayout.LabelRole, self.iSOLabel_2)
		self.iSOSpinBox_2 = QtGui.QSpinBox(self.groupBox_2)
		self.iSOSpinBox_2.setMinimumSize(QtCore.QSize(101, 0))
		self.iSOSpinBox_2.setMaximum(120000)
		self.iSOSpinBox_2.setProperty(_fromUtf8("value"), 160)
		self.iSOSpinBox_2.setObjectName(_fromUtf8("iSOSpinBox_2"))

		self.formLayout_5.setWidget(6, QtGui.QFormLayout.FieldRole, self.iSOSpinBox_2)
		self.shutterLabel_2 = QtGui.QLabel(self.groupBox_2)
		self.shutterLabel_2.setMinimumSize(QtCore.QSize(71, 0))
		self.shutterLabel_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.shutterLabel_2.setObjectName(_fromUtf8("shutterLabel_2"))

		self.formLayout_5.setWidget(4, QtGui.QFormLayout.LabelRole, self.shutterLabel_2)
		self.shutterSpinBox_2 = QtGui.QSpinBox(self.groupBox_2)
		self.shutterSpinBox_2.setMinimumSize(QtCore.QSize(101, 0))
		self.shutterSpinBox_2.setObjectName(_fromUtf8("shutterSpinBox_2"))

		self.formLayout_5.setWidget(4, QtGui.QFormLayout.FieldRole, self.shutterSpinBox_2)
		self.lensLabel = QtGui.QLabel(self.groupBox_2)
		self.lensLabel.setMinimumSize(QtCore.QSize(71, 0))
		self.lensLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.lensLabel.setObjectName(_fromUtf8("lensLabel"))

		self.formLayout_5.setWidget(0, QtGui.QFormLayout.LabelRole, self.lensLabel)
		self.lensComboBox = QtGui.QComboBox(self.groupBox_2)
		self.lensComboBox.setMinimumSize(QtCore.QSize(101, 0))
		self.lensComboBox.setObjectName(_fromUtf8("lensComboBox"))

		self.lensComboBox.addItem(_fromUtf8(""))
		self.lensComboBox.setItemText(0, _fromUtf8(""))
		self.lensComboBox.addItem(_fromUtf8(""))
		self.lensComboBox.addItem(_fromUtf8(""))
		self.lensComboBox.addItem(_fromUtf8(""))
		self.lensComboBox.addItem(_fromUtf8(""))
		self.formLayout_5.setWidget(0, QtGui.QFormLayout.FieldRole, self.lensComboBox)
		self.focalDistanceLabel = QtGui.QLabel(self.groupBox_2)
		self.focalDistanceLabel.setMinimumSize(QtCore.QSize(71, 0))
		self.focalDistanceLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.focalDistanceLabel.setObjectName(_fromUtf8("focalDistanceLabel"))

		self.formLayout_5.setWidget(5, QtGui.QFormLayout.LabelRole, self.focalDistanceLabel)
		self.focalDistanceSpinBox = QtGui.QSpinBox(self.groupBox_2)
		self.focalDistanceSpinBox.setMinimumSize(QtCore.QSize(101, 0))
		self.focalDistanceSpinBox.setObjectName(_fromUtf8("focalDistanceSpinBox"))

		self.formLayout_5.setWidget(5, QtGui.QFormLayout.FieldRole, self.focalDistanceSpinBox)
		self.unitLabel_2 = QtGui.QLabel(self.groupBox_2)
		self.unitLabel_2.setMinimumSize(QtCore.QSize(71, 0))
		self.unitLabel_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.unitLabel_2.setObjectName(_fromUtf8("unitLabel_2"))

		self.formLayout_5.setWidget(7, QtGui.QFormLayout.LabelRole, self.unitLabel_2)
		self.unitSpinBox_2 = QtGui.QSpinBox(self.groupBox_2)
		self.unitSpinBox_2.setMinimumSize(QtCore.QSize(101, 0))
		self.unitSpinBox_2.setObjectName(_fromUtf8("unitSpinBox_2"))

		self.formLayout_5.setWidget(7, QtGui.QFormLayout.FieldRole, self.unitSpinBox_2)
		self.verticalLayout_2.addLayout(self.formLayout_5)
		self.checkBox_5 = QtGui.QCheckBox(self.groupBox_2)
		self.checkBox_5.setObjectName(_fromUtf8("checkBox_5"))

		self.verticalLayout_2.addWidget(self.checkBox_5)
		spacerItem3 = QtGui.QSpacerItem(20, 65, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem3)
		self.horizontalLayout_2.addWidget(self.groupBox_2)
		spacerItem4 = QtGui.QSpacerItem(1, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem4)
		self.verticalLayout_10 = QtGui.QVBoxLayout()
		self.verticalLayout_10.setObjectName(_fromUtf8("verticalLayout_10"))

		self.button_create_take_db = QtGui.QPushButton(self.tab)
		self.button_create_take_db.setMinimumSize(QtCore.QSize(100, 30))
		self.button_create_take_db.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.button_create_take_db.setObjectName(_fromUtf8("button_create_take_db"))

		self.verticalLayout_10.addWidget(self.button_create_take_db)
		self.button_open_dir = QtGui.QPushButton(self.tab)
		self.button_open_dir.setMinimumSize(QtCore.QSize(68, 30))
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
		self.button_create_folders = QtGui.QPushButton(self.tab)
		self.button_create_folders.setMinimumSize(QtCore.QSize(68, 30))
		self.button_create_folders.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.button_create_folders.setObjectName(_fromUtf8("button_create_folders"))

		self.verticalLayout_10.addWidget(self.button_create_folders)
		self.button_sync_qshot = QtGui.QPushButton(self.tab)
		self.button_sync_qshot.setMinimumSize(QtCore.QSize(68, 30))
		self.button_sync_qshot.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.button_sync_qshot.setObjectName(_fromUtf8("button_sync_qshot"))

		self.verticalLayout_10.addWidget(self.button_sync_qshot)
		self.button_open_sync_files = QtGui.QPushButton(self.tab)
		self.button_open_sync_files.setMinimumSize(QtCore.QSize(68, 30))
		self.button_open_sync_files.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.button_open_sync_files.setObjectName(_fromUtf8("button_open_sync_files"))

		self.verticalLayout_10.addWidget(self.button_open_sync_files)
		self.button_open_virtual_conform = QtGui.QPushButton(self.tab)
		self.button_open_virtual_conform.setMinimumSize(QtCore.QSize(68, 30))
		self.button_open_virtual_conform.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.button_open_virtual_conform.setObjectName(_fromUtf8("button_open_virtual_conform"))

		self.verticalLayout_10.addWidget(self.button_open_virtual_conform)
		self.button_open_logwindow = QtGui.QPushButton(self.tab)
		self.button_open_logwindow.setMinimumSize(QtCore.QSize(68, 30))
		self.button_open_logwindow.setStyleSheet(_fromUtf8("QPushButton {\n"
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
		self.button_open_logwindow.setObjectName(_fromUtf8("button_open_logwindow"))

		self.verticalLayout_10.addWidget(self.button_open_logwindow)
		spacerItem5 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_10.addItem(spacerItem5)
		self.shoot_frames_spinBox = QtGui.QSpinBox(self.tab)
		self.shoot_frames_spinBox.setProperty(_fromUtf8("value"), 1)
		self.shoot_frames_spinBox.setObjectName(_fromUtf8("shoot_frames_spinBox"))

		self.verticalLayout_10.addWidget(self.shoot_frames_spinBox)
		self.horizontalLayout_2.addLayout(self.verticalLayout_10)
		self.tabWidget.addTab(self.tab, _fromUtf8(""))
		self.tab_2 = QtGui.QWidget()
		self.tab_2.setObjectName(_fromUtf8("tab_2"))

		self.verticalLayout_7 = QtGui.QVBoxLayout(self.tab_2)
		self.verticalLayout_7.setObjectName(_fromUtf8("verticalLayout_7"))

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.formLayout_6 = QtGui.QFormLayout()
		self.formLayout_6.setObjectName(_fromUtf8("formLayout_6"))

		self.fpsLabel = QtGui.QLabel(self.tab_2)
		self.fpsLabel.setObjectName(_fromUtf8("fpsLabel"))

		self.formLayout_6.setWidget(0, QtGui.QFormLayout.LabelRole, self.fpsLabel)
		self.fpsComboBox = QtGui.QComboBox(self.tab_2)
		self.fpsComboBox.setObjectName(_fromUtf8("fpsComboBox"))

		self.fpsComboBox.addItem(_fromUtf8(""))
		self.fpsComboBox.addItem(_fromUtf8(""))
		self.fpsComboBox.addItem(_fromUtf8(""))
		self.formLayout_6.setWidget(0, QtGui.QFormLayout.FieldRole, self.fpsComboBox)
		self.aspectRatioLabel = QtGui.QLabel(self.tab_2)
		self.aspectRatioLabel.setObjectName(_fromUtf8("aspectRatioLabel"))

		self.formLayout_6.setWidget(1, QtGui.QFormLayout.LabelRole, self.aspectRatioLabel)
		self.aspectRatioComboBox = QtGui.QComboBox(self.tab_2)
		self.aspectRatioComboBox.setObjectName(_fromUtf8("aspectRatioComboBox"))

		self.aspectRatioComboBox.addItem(_fromUtf8(""))
		self.aspectRatioComboBox.addItem(_fromUtf8(""))
		self.aspectRatioComboBox.addItem(_fromUtf8(""))
		self.aspectRatioComboBox.addItem(_fromUtf8(""))
		self.aspectRatioComboBox.addItem(_fromUtf8(""))
		self.formLayout_6.setWidget(1, QtGui.QFormLayout.FieldRole, self.aspectRatioComboBox)
		self.pushInLabel = QtGui.QLabel(self.tab_2)
		self.pushInLabel.setObjectName(_fromUtf8("pushInLabel"))

		self.formLayout_6.setWidget(2, QtGui.QFormLayout.LabelRole, self.pushInLabel)
		self.pushInDoubleSpinBox = QtGui.QDoubleSpinBox(self.tab_2)
		self.pushInDoubleSpinBox.setProperty(_fromUtf8("value"), 2.5)
		self.pushInDoubleSpinBox.setObjectName(_fromUtf8("pushInDoubleSpinBox"))

		self.formLayout_6.setWidget(2, QtGui.QFormLayout.FieldRole, self.pushInDoubleSpinBox)
		self.horizontalLayout_5.addLayout(self.formLayout_6)
		self.groupBox_6 = QtGui.QGroupBox(self.tab_2)
		self.groupBox_6.setObjectName(_fromUtf8("groupBox_6"))

		self.verticalLayout_8 = QtGui.QVBoxLayout(self.groupBox_6)
		self.verticalLayout_8.setObjectName(_fromUtf8("verticalLayout_8"))

		self.radioButton_8 = QtGui.QRadioButton(self.groupBox_6)
		self.radioButton_8.setChecked(True)
		self.radioButton_8.setObjectName(_fromUtf8("radioButton_8"))

		self.verticalLayout_8.addWidget(self.radioButton_8)
		self.horizontalLayout_7 = QtGui.QHBoxLayout()
		self.horizontalLayout_7.setSpacing(0)
		self.horizontalLayout_7.setObjectName(_fromUtf8("horizontalLayout_7"))

		self.radioButton_9 = QtGui.QRadioButton(self.groupBox_6)
		self.radioButton_9.setObjectName(_fromUtf8("radioButton_9"))

		self.horizontalLayout_7.addWidget(self.radioButton_9)
		self.spinBox_3 = QtGui.QSpinBox(self.groupBox_6)
		self.spinBox_3.setObjectName(_fromUtf8("spinBox_3"))

		self.horizontalLayout_7.addWidget(self.spinBox_3)
		self.label_7 = QtGui.QLabel(self.groupBox_6)
		self.label_7.setObjectName(_fromUtf8("label_7"))

		self.horizontalLayout_7.addWidget(self.label_7)
		self.verticalLayout_8.addLayout(self.horizontalLayout_7)
		self.radioButton_10 = QtGui.QRadioButton(self.groupBox_6)
		self.radioButton_10.setObjectName(_fromUtf8("radioButton_10"))

		self.verticalLayout_8.addWidget(self.radioButton_10)
		self.frame_2 = QtGui.QFrame(self.groupBox_6)
		self.frame_2.setFrameShape(QtGui.QFrame.StyledPanel)
		self.frame_2.setFrameShadow(QtGui.QFrame.Raised)
		self.frame_2.setObjectName(_fromUtf8("frame_2"))

		self.widget = QtGui.QWidget(self.frame_2)
		self.widget.setGeometry(QtCore.QRect(0, -10, 181, 41))
		self.widget.setObjectName(_fromUtf8("widget"))

		self.horizontalLayout_8 = QtGui.QHBoxLayout(self.widget)
		self.horizontalLayout_8.setSpacing(0)
		self.horizontalLayout_8.setMargin(0)
		self.horizontalLayout_8.setObjectName(_fromUtf8("horizontalLayout_8"))

		self.spinBox_4 = QtGui.QSpinBox(self.widget)
		self.spinBox_4.setSuffix(_fromUtf8(""))
		self.spinBox_4.setProperty(_fromUtf8("value"), 0)
		self.spinBox_4.setObjectName(_fromUtf8("spinBox_4"))

		self.horizontalLayout_8.addWidget(self.spinBox_4)
		self.label_8 = QtGui.QLabel(self.widget)
		self.label_8.setObjectName(_fromUtf8("label_8"))

		self.horizontalLayout_8.addWidget(self.label_8)
		spacerItem6 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_8.addItem(spacerItem6)
		self.verticalLayout_8.addWidget(self.frame_2)
		self.horizontalLayout_5.addWidget(self.groupBox_6)
		spacerItem7 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_5.addItem(spacerItem7)
		self.verticalLayout_7.addLayout(self.horizontalLayout_5)
		spacerItem8 = QtGui.QSpacerItem(20, 186, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_7.addItem(spacerItem8)
		self.tabWidget.addTab(self.tab_2, _fromUtf8(""))
		self.verticalLayout_4.addWidget(self.tabWidget)
		self.groupBox_3 = QtGui.QGroupBox(Form)
		self.groupBox_3.setFlat(True)
		self.groupBox_3.setObjectName(_fromUtf8("groupBox_3"))

		self.verticalLayout_5 = QtGui.QVBoxLayout(self.groupBox_3)
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.plainTextEdit = QtGui.QPlainTextEdit(self.groupBox_3)
		self.plainTextEdit.setObjectName(_fromUtf8("plainTextEdit"))

		self.verticalLayout_5.addWidget(self.plainTextEdit)
		self.verticalLayout_4.addWidget(self.groupBox_3)

		self.retranslateUi(Form)
		self.tabWidget.setCurrentIndex(0)
		self.aspectRatioComboBox.setCurrentIndex(2)
		QtCore.QObject.connect(self.radioButton_9, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.frame_2.setEnabled)
		QtCore.QObject.connect(self.radioButton_10, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.frame_2.setDisabled)
		QtCore.QObject.connect(self.radioButton_8, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.frame_2.setEnabled)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(QtGui.QApplication.translate("Form", "FakeTake", None, QtGui.QApplication.UnicodeUTF8))
		self.label_4.setText(QtGui.QApplication.translate("Form", "QTake 1.0", None, QtGui.QApplication.UnicodeUTF8))
		self.label_3.setText(QtGui.QApplication.translate("Form", "Status:", None, QtGui.QApplication.UnicodeUTF8))
		self.radioButton.setText(QtGui.QApplication.translate("Form", "Created", None, QtGui.QApplication.UnicodeUTF8))
		self.radioButton_3.setText(QtGui.QApplication.translate("Form", "To Approval", None, QtGui.QApplication.UnicodeUTF8))
		self.radioButton_2.setText(QtGui.QApplication.translate("Form", "Shooting", None, QtGui.QApplication.UnicodeUTF8))
		self.radioButton_4.setText(QtGui.QApplication.translate("Form", "Done", None, QtGui.QApplication.UnicodeUTF8))
		self.f_shot.setText(QtGui.QApplication.translate("Form", "q349.8_s001.0", None, QtGui.QApplication.UnicodeUTF8))
		self.label_2.setText(QtGui.QApplication.translate("Form", "241 frames/5.9 sec", None, QtGui.QApplication.UnicodeUTF8))
		self.shotLabel_3.setText(QtGui.QApplication.translate("Form", "Animator", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_5.setItemText(1, QtGui.QApplication.translate("Form", "Jens", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_5.setItemText(2, QtGui.QApplication.translate("Form", "Marco", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_5.setItemText(3, QtGui.QApplication.translate("Form", "Billy", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_5.setItemText(4, QtGui.QApplication.translate("Form", "Bobby", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_5.setItemText(5, QtGui.QApplication.translate("Form", "Benny", None, QtGui.QApplication.UnicodeUTF8))
		self.layerLabel_3.setText(QtGui.QApplication.translate("Form", "Cinematography", None, QtGui.QApplication.UnicodeUTF8))
		self.f_layer_3.setItemText(1, QtGui.QApplication.translate("Form", "Janne", None, QtGui.QApplication.UnicodeUTF8))
		self.f_layer_3.setItemText(2, QtGui.QApplication.translate("Form", "Morten", None, QtGui.QApplication.UnicodeUTF8))
		self.takeLabel_3.setText(QtGui.QApplication.translate("Form", "Cam Assistant", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_6.setItemText(1, QtGui.QApplication.translate("Form", "Truls", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_6.setItemText(2, QtGui.QApplication.translate("Form", "Ove", None, QtGui.QApplication.UnicodeUTF8))
		self.groupBox.setTitle(QtGui.QApplication.translate("Form", "Take Settings", None, QtGui.QApplication.UnicodeUTF8))
		self.layerLabel.setText(QtGui.QApplication.translate("Form", "Layer", None, QtGui.QApplication.UnicodeUTF8))
		self.f_layer.setItemText(0, QtGui.QApplication.translate("Form", "anim", None, QtGui.QApplication.UnicodeUTF8))
		self.f_layer.setItemText(1, QtGui.QApplication.translate("Form", "anim2", None, QtGui.QApplication.UnicodeUTF8))
		self.f_layer.setItemText(2, QtGui.QApplication.translate("Form", "clean", None, QtGui.QApplication.UnicodeUTF8))
		self.f_layer.setItemText(3, QtGui.QApplication.translate("Form", "bg", None, QtGui.QApplication.UnicodeUTF8))
		self.f_layer.setItemText(4, QtGui.QApplication.translate("Form", "bg2", None, QtGui.QApplication.UnicodeUTF8))
		self.f_layer.setItemText(5, QtGui.QApplication.translate("Form", "fg", None, QtGui.QApplication.UnicodeUTF8))
		self.f_layer.setItemText(6, QtGui.QApplication.translate("Form", "fg2", None, QtGui.QApplication.UnicodeUTF8))
		self.f_layer.setItemText(7, QtGui.QApplication.translate("Form", "chkb", None, QtGui.QApplication.UnicodeUTF8))
		self.takeLabel.setText(QtGui.QApplication.translate("Form", "Take", None, QtGui.QApplication.UnicodeUTF8))
		self.lengthLabel.setText(QtGui.QApplication.translate("Form", "Length", None, QtGui.QApplication.UnicodeUTF8))
		self.addAudioLabel.setText(QtGui.QApplication.translate("Form", "Add Audio", None, QtGui.QApplication.UnicodeUTF8))
		self.checkBox_3.setText(QtGui.QApplication.translate("Form", "Include Audio", None, QtGui.QApplication.UnicodeUTF8))
		self.checkBox.setText(QtGui.QApplication.translate("Form", "Ignore Missing Audio", None, QtGui.QApplication.UnicodeUTF8))
		self.checkBox_2.setText(QtGui.QApplication.translate("Form", "Ignore Missing X-Sheet", None, QtGui.QApplication.UnicodeUTF8))
		self.groupBox_2.setTitle(QtGui.QApplication.translate("Form", "Camera", None, QtGui.QApplication.UnicodeUTF8))
		self.cameraLabel_2.setText(QtGui.QApplication.translate("Form", "Camera", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_7.setItemText(1, QtGui.QApplication.translate("Form", "1", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_7.setItemText(2, QtGui.QApplication.translate("Form", "2", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_7.setItemText(3, QtGui.QApplication.translate("Form", "3", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_7.setItemText(4, QtGui.QApplication.translate("Form", "4", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_7.setItemText(5, QtGui.QApplication.translate("Form", "5", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_7.setItemText(6, QtGui.QApplication.translate("Form", "6", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_7.setItemText(7, QtGui.QApplication.translate("Form", "7", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_7.setItemText(8, QtGui.QApplication.translate("Form", "8", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_7.setItemText(9, QtGui.QApplication.translate("Form", "9", None, QtGui.QApplication.UnicodeUTF8))
		self.fStopLabel_2.setText(QtGui.QApplication.translate("Form", "F-Stop", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_8.setItemText(1, QtGui.QApplication.translate("Form", "2.8", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_8.setItemText(2, QtGui.QApplication.translate("Form", "3.2", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_8.setItemText(3, QtGui.QApplication.translate("Form", "3.5", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_8.setItemText(4, QtGui.QApplication.translate("Form", "4.0", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_8.setItemText(5, QtGui.QApplication.translate("Form", "4.5", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_8.setItemText(6, QtGui.QApplication.translate("Form", "5.0", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_8.setItemText(7, QtGui.QApplication.translate("Form", "6.3", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_8.setItemText(8, QtGui.QApplication.translate("Form", "7.1", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_8.setItemText(9, QtGui.QApplication.translate("Form", "8.0", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_8.setItemText(10, QtGui.QApplication.translate("Form", "9.0", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_8.setItemText(11, QtGui.QApplication.translate("Form", "10", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_8.setItemText(12, QtGui.QApplication.translate("Form", "11", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_8.setItemText(13, QtGui.QApplication.translate("Form", "13", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_8.setItemText(14, QtGui.QApplication.translate("Form", "14", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_8.setItemText(15, QtGui.QApplication.translate("Form", "16", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_8.setItemText(16, QtGui.QApplication.translate("Form", "18", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_8.setItemText(17, QtGui.QApplication.translate("Form", "20", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_8.setItemText(18, QtGui.QApplication.translate("Form", "22", None, QtGui.QApplication.UnicodeUTF8))
		self.iSOLabel_2.setText(QtGui.QApplication.translate("Form", "ISO", None, QtGui.QApplication.UnicodeUTF8))
		self.shutterLabel_2.setText(QtGui.QApplication.translate("Form", "Shutter", None, QtGui.QApplication.UnicodeUTF8))
		self.lensLabel.setText(QtGui.QApplication.translate("Form", "Lens", None, QtGui.QApplication.UnicodeUTF8))
		self.lensComboBox.setItemText(1, QtGui.QApplication.translate("Form", "Nikon 20mm 1", None, QtGui.QApplication.UnicodeUTF8))
		self.lensComboBox.setItemText(2, QtGui.QApplication.translate("Form", "Nikon 20mm 2", None, QtGui.QApplication.UnicodeUTF8))
		self.lensComboBox.setItemText(3, QtGui.QApplication.translate("Form", "Nikon 20mm 3", None, QtGui.QApplication.UnicodeUTF8))
		self.lensComboBox.setItemText(4, QtGui.QApplication.translate("Form", "Zeiss 389 mm", None, QtGui.QApplication.UnicodeUTF8))
		self.focalDistanceLabel.setText(QtGui.QApplication.translate("Form", "Focal Distance", None, QtGui.QApplication.UnicodeUTF8))
		self.focalDistanceSpinBox.setSuffix(QtGui.QApplication.translate("Form", " cm", None, QtGui.QApplication.UnicodeUTF8))
		self.unitLabel_2.setText(QtGui.QApplication.translate("Form", "Unit", None, QtGui.QApplication.UnicodeUTF8))
		self.checkBox_5.setText(QtGui.QApplication.translate("Form", "Copy settings from previous take", None, QtGui.QApplication.UnicodeUTF8))
		self.button_create_take_db.setText(QtGui.QApplication.translate("Form", "Create Take", None, QtGui.QApplication.UnicodeUTF8))
		self.button_open_dir.setText(QtGui.QApplication.translate("Form", "Open Folder", None, QtGui.QApplication.UnicodeUTF8))
		self.button_create_folders.setText(QtGui.QApplication.translate("Form", "Create Folders", None, QtGui.QApplication.UnicodeUTF8))
		self.button_sync_qshot.setText(QtGui.QApplication.translate("Form", "Sync Qshot", None, QtGui.QApplication.UnicodeUTF8))
		self.button_open_sync_files.setText(QtGui.QApplication.translate("Form", "Sync Files", None, QtGui.QApplication.UnicodeUTF8))
		self.button_open_virtual_conform.setText(QtGui.QApplication.translate("Form", "Virtual Conform", None, QtGui.QApplication.UnicodeUTF8))
		self.button_open_logwindow.setText(QtGui.QApplication.translate("Form", "Show Log", None, QtGui.QApplication.UnicodeUTF8))
		self.tabWidget.setTabText(self.tabWidget.indexOf(self.tab), QtGui.QApplication.translate("Form", "Create Take", None, QtGui.QApplication.UnicodeUTF8))
		self.fpsLabel.setText(QtGui.QApplication.translate("Form", "Fps", None, QtGui.QApplication.UnicodeUTF8))
		self.fpsComboBox.setItemText(0, QtGui.QApplication.translate("Form", "24", None, QtGui.QApplication.UnicodeUTF8))
		self.fpsComboBox.setItemText(1, QtGui.QApplication.translate("Form", "25", None, QtGui.QApplication.UnicodeUTF8))
		self.fpsComboBox.setItemText(2, QtGui.QApplication.translate("Form", "30", None, QtGui.QApplication.UnicodeUTF8))
		self.aspectRatioLabel.setText(QtGui.QApplication.translate("Form", "Aspect Ratio", None, QtGui.QApplication.UnicodeUTF8))
		self.aspectRatioComboBox.setItemText(0, QtGui.QApplication.translate("Form", "1.33", None, QtGui.QApplication.UnicodeUTF8))
		self.aspectRatioComboBox.setItemText(1, QtGui.QApplication.translate("Form", "1.66", None, QtGui.QApplication.UnicodeUTF8))
		self.aspectRatioComboBox.setItemText(2, QtGui.QApplication.translate("Form", "1.85", None, QtGui.QApplication.UnicodeUTF8))
		self.aspectRatioComboBox.setItemText(3, QtGui.QApplication.translate("Form", "16:9", None, QtGui.QApplication.UnicodeUTF8))
		self.aspectRatioComboBox.setItemText(4, QtGui.QApplication.translate("Form", "2.33", None, QtGui.QApplication.UnicodeUTF8))
		self.pushInLabel.setText(QtGui.QApplication.translate("Form", "PushIn", None, QtGui.QApplication.UnicodeUTF8))
		self.groupBox_6.setTitle(QtGui.QApplication.translate("Form", "Sync Qshot", None, QtGui.QApplication.UnicodeUTF8))
		self.radioButton_8.setText(QtGui.QApplication.translate("Form", "Immediately", None, QtGui.QApplication.UnicodeUTF8))
		self.radioButton_9.setText(QtGui.QApplication.translate("Form", "After every ", None, QtGui.QApplication.UnicodeUTF8))
		self.label_7.setText(QtGui.QApplication.translate("Form", "frame shot", None, QtGui.QApplication.UnicodeUTF8))
		self.radioButton_10.setText(QtGui.QApplication.translate("Form", "Manual", None, QtGui.QApplication.UnicodeUTF8))
		self.label_8.setText(QtGui.QApplication.translate("Form", "seconds delay", None, QtGui.QApplication.UnicodeUTF8))
		self.tabWidget.setTabText(self.tabWidget.indexOf(self.tab_2), QtGui.QApplication.translate("Form", "Advanced", None, QtGui.QApplication.UnicodeUTF8))
		self.groupBox_3.setTitle(QtGui.QApplication.translate("Form", "Shoot Notes ", None, QtGui.QApplication.UnicodeUTF8))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

