
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_Form(object):
	def setupUi(self, Form):
		Form.setObjectName(_fromUtf8("Form"))

		Form.resize(233, 680)
		self.verticalLayout = QtGui.QVBoxLayout(Form)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.label = QtGui.QLabel(Form)
		font = QtGui.QFont()
		font.setPointSize(12)
		font.setWeight(75)
		font.setBold(True)
		self.label.setFont(font)
		self.label.setAlignment(QtCore.Qt.AlignCenter)
		self.label.setObjectName(_fromUtf8("label"))

		self.verticalLayout.addWidget(self.label)
		self.button_shoot = QtGui.QPushButton(Form)
		self.button_shoot.setMaximumSize(QtCore.QSize(215, 16777215))
		self.button_shoot.setText(_fromUtf8(""))
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("S:/pipeline/qscripts/qScripts_beta/qscripts/packages/qshot/qshot_2_2/qshot/programs/dragon/resources/h16reflex_1.jpg")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_shoot.setIcon(icon)
		self.button_shoot.setIconSize(QtCore.QSize(250, 264))
		self.button_shoot.setObjectName(_fromUtf8("button_shoot"))

		self.verticalLayout.addWidget(self.button_shoot)
		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)
		self.shoot_frames_label1 = QtGui.QLabel(Form)
		self.shoot_frames_label1.setObjectName(_fromUtf8("shoot_frames_label1"))

		self.horizontalLayout.addWidget(self.shoot_frames_label1)
		self.shoot_frames_spinBox = QtGui.QSpinBox(Form)
		self.shoot_frames_spinBox.setProperty(_fromUtf8("value"), 1)
		self.shoot_frames_spinBox.setObjectName(_fromUtf8("shoot_frames_spinBox"))

		self.horizontalLayout.addWidget(self.shoot_frames_spinBox)
		self.shoot_frames_label2 = QtGui.QLabel(Form)
		self.shoot_frames_label2.setObjectName(_fromUtf8("shoot_frames_label2"))

		self.horizontalLayout.addWidget(self.shoot_frames_label2)
		self.verticalLayout.addLayout(self.horizontalLayout)
		self.formLayout = QtGui.QFormLayout()
		self.formLayout.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout.setObjectName(_fromUtf8("formLayout"))

		self.shotLabel = QtGui.QLabel(Form)
		self.shotLabel.setMinimumSize(QtCore.QSize(30, 0))
		self.shotLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.shotLabel.setObjectName(_fromUtf8("shotLabel"))

		self.formLayout.setWidget(0, QtGui.QFormLayout.LabelRole, self.shotLabel)
		self.f_shot = QtGui.QLineEdit(Form)
		self.f_shot.setObjectName(_fromUtf8("f_shot"))

		self.formLayout.setWidget(0, QtGui.QFormLayout.FieldRole, self.f_shot)
		self.layerLabel = QtGui.QLabel(Form)
		self.layerLabel.setMinimumSize(QtCore.QSize(30, 0))
		self.layerLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.layerLabel.setObjectName(_fromUtf8("layerLabel"))

		self.formLayout.setWidget(1, QtGui.QFormLayout.LabelRole, self.layerLabel)
		self.f_layer = QtGui.QComboBox(Form)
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
		self.takeLabel = QtGui.QLabel(Form)
		self.takeLabel.setMinimumSize(QtCore.QSize(30, 0))
		self.takeLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.takeLabel.setObjectName(_fromUtf8("takeLabel"))

		self.formLayout.setWidget(2, QtGui.QFormLayout.LabelRole, self.takeLabel)
		self.f_takenum = QtGui.QSpinBox(Form)
		self.f_takenum.setMinimum(1)
		self.f_takenum.setObjectName(_fromUtf8("f_takenum"))

		self.formLayout.setWidget(2, QtGui.QFormLayout.FieldRole, self.f_takenum)
		self.lengthLabel = QtGui.QLabel(Form)
		self.lengthLabel.setEnabled(False)
		self.lengthLabel.setObjectName(_fromUtf8("lengthLabel"))

		self.formLayout.setWidget(3, QtGui.QFormLayout.LabelRole, self.lengthLabel)
		self.f_length = QtGui.QSpinBox(Form)
		self.f_length.setEnabled(False)
		self.f_length.setMinimum(1)
		self.f_length.setMaximum(9999)
		self.f_length.setProperty(_fromUtf8("value"), 50)
		self.f_length.setObjectName(_fromUtf8("f_length"))

		self.formLayout.setWidget(3, QtGui.QFormLayout.FieldRole, self.f_length)
		self.addAudioLabel = QtGui.QLabel(Form)
		self.addAudioLabel.setEnabled(False)
		self.addAudioLabel.setObjectName(_fromUtf8("addAudioLabel"))

		self.formLayout.setWidget(4, QtGui.QFormLayout.LabelRole, self.addAudioLabel)
		self.f_audio = QtGui.QCheckBox(Form)
		self.f_audio.setEnabled(False)
		self.f_audio.setObjectName(_fromUtf8("f_audio"))

		self.formLayout.setWidget(4, QtGui.QFormLayout.FieldRole, self.f_audio)
		self.verticalLayout.addLayout(self.formLayout)
		self.f_path = QtGui.QPlainTextEdit(Form)
		self.f_path.setMaximumSize(QtCore.QSize(16777215, 50))
		self.f_path.setObjectName(_fromUtf8("f_path"))

		self.verticalLayout.addWidget(self.f_path)
		self.line_2 = QtGui.QFrame(Form)
		self.line_2.setFrameShape(QtGui.QFrame.HLine)
		self.line_2.setFrameShadow(QtGui.QFrame.Sunken)
		self.line_2.setObjectName(_fromUtf8("line_2"))

		self.verticalLayout.addWidget(self.line_2)
		self.checkBox_3 = QtGui.QCheckBox(Form)
		self.checkBox_3.setEnabled(False)
		self.checkBox_3.setObjectName(_fromUtf8("checkBox_3"))

		self.verticalLayout.addWidget(self.checkBox_3)
		self.checkBox = QtGui.QCheckBox(Form)
		self.checkBox.setEnabled(False)
		self.checkBox.setObjectName(_fromUtf8("checkBox"))

		self.verticalLayout.addWidget(self.checkBox)
		self.checkBox_2 = QtGui.QCheckBox(Form)
		self.checkBox_2.setEnabled(False)
		self.checkBox_2.setChecked(False)
		self.checkBox_2.setObjectName(_fromUtf8("checkBox_2"))

		self.verticalLayout.addWidget(self.checkBox_2)
		self.line = QtGui.QFrame(Form)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))

		self.verticalLayout.addWidget(self.line)
		self.button_create_take_db = QtGui.QPushButton(Form)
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

		self.verticalLayout.addWidget(self.button_create_take_db)
		self.button_open_dir = QtGui.QPushButton(Form)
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

		self.verticalLayout.addWidget(self.button_open_dir)
		self.button_open_logwindow = QtGui.QPushButton(Form)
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

		self.verticalLayout.addWidget(self.button_open_logwindow)

		self.retranslateUi(Form)
		QtCore.QObject.connect(self.checkBox, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.checkBox_2.setEnabled)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(QtGui.QApplication.translate("Form", "FakeTake", None, QtGui.QApplication.UnicodeUTF8))
		self.label.setText(QtGui.QApplication.translate("Form", "Create take", None, QtGui.QApplication.UnicodeUTF8))
		self.shoot_frames_label1.setText(QtGui.QApplication.translate("Form", "Shoot", None, QtGui.QApplication.UnicodeUTF8))
		self.shoot_frames_label2.setText(QtGui.QApplication.translate("Form", "frames", None, QtGui.QApplication.UnicodeUTF8))
		self.shotLabel.setText(QtGui.QApplication.translate("Form", "Shot", None, QtGui.QApplication.UnicodeUTF8))
		self.f_shot.setText(QtGui.QApplication.translate("Form", "q349.8_s001.0", None, QtGui.QApplication.UnicodeUTF8))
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
		self.button_create_take_db.setText(QtGui.QApplication.translate("Form", "Create Take", None, QtGui.QApplication.UnicodeUTF8))
		self.button_open_dir.setText(QtGui.QApplication.translate("Form", "Open Folder", None, QtGui.QApplication.UnicodeUTF8))
		self.button_open_logwindow.setText(QtGui.QApplication.translate("Form", "Open LogWindow", None, QtGui.QApplication.UnicodeUTF8))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

