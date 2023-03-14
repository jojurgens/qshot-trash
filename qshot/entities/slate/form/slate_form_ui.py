
from qshot import PACKAGE_ROOT
from qshot.qt import QtCore, QtGui
from qshot.qsix import unicode
def tr(x, text, *xxx):
	return text

_translate = tr

utf8 = unicode

utf = unicode

_fromUtf8 = unicode

class Ui_Frame(object):

	def __getitem__(self, key):
		return self.__dict__[key]

	def setupUi(self, Frame):
		Frame.setObjectName(_fromUtf8("Frame"))
		Frame.resize(516, 954)
		Frame.setFrameShape(QtGui.QFrame.NoFrame)
		Frame.setFrameShadow(QtGui.QFrame.Raised)

		self.verticalLayout_12 = QtGui.QVBoxLayout(Frame)
		self.verticalLayout_12.setObjectName(_fromUtf8("verticalLayout_12"))

		self.horizontalLayout_10 = QtGui.QHBoxLayout()
		self.horizontalLayout_10.setObjectName(_fromUtf8("horizontalLayout_10"))

		self.titleLabel = QtGui.QLabel(Frame)
		self.titleLabel.setMaximumSize(QtCore.QSize(16777215, 19))

		font = QtGui.QFont()
		font.setPointSize(12)
		font.setBold(True)
		font.setWeight(75)
		self.titleLabel.setFont(font)
		self.titleLabel.setObjectName(_fromUtf8("titleLabel"))
		self.horizontalLayout_10.addWidget(self.titleLabel)
		self.verticalLayout_12.addLayout(self.horizontalLayout_10)

		self.messageBox = QtGui.QWidget(Frame)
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
		self.verticalLayout_12.addWidget(self.messageBox)

		self.thumbnailButton = ThumbnailButton(Frame)
		self.thumbnailButton.setMaximumSize(QtCore.QSize(290, 163))
		self.thumbnailButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.thumbnailButton.setText(_fromUtf8(""))

		icon1 = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap("S:/pipeline/qshot_storage/placeholders/IndianHeadTestPattern16x9.png"))
		self.thumbnailButton.setIcon(icon1)
		self.thumbnailButton.setIconSize(QtCore.QSize(290, 163))
		self.thumbnailButton.setFlat(True)
		self.thumbnailButton.setObjectName(_fromUtf8("thumbnailButton"))
		self.verticalLayout_12.addWidget(self.thumbnailButton)

		self.scrollArea = QtGui.QScrollArea(Frame)
		self.scrollArea.setFrameShape(QtGui.QFrame.NoFrame)
		self.scrollArea.setWidgetResizable(True)
		self.scrollArea.setObjectName(_fromUtf8("scrollArea"))

		self.scrollAreaWidgetContents = QtGui.QWidget()
		self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 498, 677))
		self.scrollAreaWidgetContents.setObjectName(_fromUtf8("scrollAreaWidgetContents"))

		self.verticalLayout_6 = QtGui.QVBoxLayout(self.scrollAreaWidgetContents)
		self.verticalLayout_6.setContentsMargins(0, 0, 9, 0)
		self.verticalLayout_6.setObjectName(_fromUtf8("verticalLayout_6"))

		self.groupBox = QtGui.QGroupBox(self.scrollAreaWidgetContents)
		self.groupBox.setMaximumSize(QtCore.QSize(16777215, 16777215))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(True)
		font.setWeight(75)
		self.groupBox.setFont(font)
		self.groupBox.setObjectName(_fromUtf8("groupBox"))

		self.verticalLayout_8 = QtGui.QVBoxLayout(self.groupBox)
		self.verticalLayout_8.setObjectName(_fromUtf8("verticalLayout_8"))

		self.horizontalLayout_23 = QtGui.QHBoxLayout()
		self.horizontalLayout_23.setObjectName(_fromUtf8("horizontalLayout_23"))

		self.l_name_11 = QtGui.QLabel(self.groupBox)
		self.l_name_11.setMinimumSize(QtCore.QSize(68, 0))
		self.l_name_11.setMaximumSize(QtCore.QSize(68, 16777215))

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.l_name_11.setFont(font)
		self.l_name_11.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_name_11.setObjectName(_fromUtf8("l_name_11"))
		self.horizontalLayout_23.addWidget(self.l_name_11)

		self.w_code = FormLineEdit(self.groupBox)
		self.w_code.setObjectName(_fromUtf8("w_code"))
		self.horizontalLayout_23.addWidget(self.w_code)
		self.verticalLayout_8.addLayout(self.horizontalLayout_23)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.l_name = QtGui.QLabel(self.groupBox)
		self.l_name.setMinimumSize(QtCore.QSize(68, 0))
		self.l_name.setMaximumSize(QtCore.QSize(68, 16777215))

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.l_name.setFont(font)
		self.l_name.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_name.setObjectName(_fromUtf8("l_name"))
		self.horizontalLayout_2.addWidget(self.l_name)

		self.w_assetnames = FormLineEdit(self.groupBox)

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.w_assetnames.setFont(font)
		self.w_assetnames.setReadOnly(True)
		self.w_assetnames.setObjectName(_fromUtf8("w_assetnames"))
		self.horizontalLayout_2.addWidget(self.w_assetnames)
		self.verticalLayout_8.addLayout(self.horizontalLayout_2)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.l_email = QtGui.QLabel(self.groupBox)
		self.l_email.setMinimumSize(QtCore.QSize(68, 0))
		self.l_email.setMaximumSize(QtCore.QSize(68, 16777215))

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.l_email.setFont(font)
		self.l_email.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_email.setObjectName(_fromUtf8("l_email"))
		self.horizontalLayout_3.addWidget(self.l_email)

		self.w_shotnames = FormLineEdit(self.groupBox)

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.w_shotnames.setFont(font)
		self.w_shotnames.setReadOnly(True)
		self.w_shotnames.setObjectName(_fromUtf8("w_shotnames"))
		self.horizontalLayout_3.addWidget(self.w_shotnames)
		self.verticalLayout_8.addLayout(self.horizontalLayout_3)

		self.horizontalLayout_18 = QtGui.QHBoxLayout()
		self.horizontalLayout_18.setObjectName(_fromUtf8("horizontalLayout_18"))

		self.verticalLayout_11 = QtGui.QVBoxLayout()
		self.verticalLayout_11.setObjectName(_fromUtf8("verticalLayout_11"))

		self.positionLabel_8 = QtGui.QLabel(self.groupBox)
		self.positionLabel_8.setEnabled(True)
		self.positionLabel_8.setMinimumSize(QtCore.QSize(68, 0))
		self.positionLabel_8.setMaximumSize(QtCore.QSize(68, 16777215))

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.positionLabel_8.setFont(font)
		self.positionLabel_8.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.positionLabel_8.setObjectName(_fromUtf8("positionLabel_8"))
		self.verticalLayout_11.addWidget(self.positionLabel_8)

		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_11.addItem(spacerItem1)
		self.horizontalLayout_18.addLayout(self.verticalLayout_11)

		self.w_tagstr = TagEditor4(self.groupBox)
		self.w_tagstr.setEnabled(True)
		self.w_tagstr.setMinimumSize(QtCore.QSize(0, 40))
		self.w_tagstr.setMaximumSize(QtCore.QSize(16777215, 50))

		font = QtGui.QFont()
		font.setPointSize(8)
		self.w_tagstr.setFont(font)
		self.w_tagstr.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.w_tagstr.setProperty("tabKeyNavigation", True)
		self.w_tagstr.setObjectName(_fromUtf8("w_tagstr"))
		self.horizontalLayout_18.addWidget(self.w_tagstr)
		self.verticalLayout_8.addLayout(self.horizontalLayout_18)
		self.verticalLayout_6.addWidget(self.groupBox)

		self.groupBox_3 = QtGui.QGroupBox(self.scrollAreaWidgetContents)
		self.groupBox_3.setMinimumSize(QtCore.QSize(0, 0))
		self.groupBox_3.setMaximumSize(QtCore.QSize(16777215, 16777215))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(True)
		font.setWeight(75)
		self.groupBox_3.setFont(font)
		self.groupBox_3.setObjectName(_fromUtf8("groupBox_3"))

		self.verticalLayout = QtGui.QVBoxLayout(self.groupBox_3)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.horizontalLayout_24 = QtGui.QHBoxLayout()
		self.horizontalLayout_24.setObjectName(_fromUtf8("horizontalLayout_24"))

		self.l_name_12 = QtGui.QLabel(self.groupBox_3)
		self.l_name_12.setMinimumSize(QtCore.QSize(68, 0))
		self.l_name_12.setMaximumSize(QtCore.QSize(68, 16777215))

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.l_name_12.setFont(font)
		self.l_name_12.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_name_12.setObjectName(_fromUtf8("l_name_12"))
		self.horizontalLayout_24.addWidget(self.l_name_12)

		self.w_lighting_camera = FormComboBox(self.groupBox_3)

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.w_lighting_camera.setFont(font)
		self.w_lighting_camera.setEditable(True)
		self.w_lighting_camera.setObjectName(_fromUtf8("w_lighting_camera"))
		self.horizontalLayout_24.addWidget(self.w_lighting_camera)
		self.verticalLayout.addLayout(self.horizontalLayout_24)

		self.horizontalLayout_8 = QtGui.QHBoxLayout()
		self.horizontalLayout_8.setObjectName(_fromUtf8("horizontalLayout_8"))

		self.CamAss = QtGui.QLabel(self.groupBox_3)
		self.CamAss.setMinimumSize(QtCore.QSize(68, 0))
		self.CamAss.setMaximumSize(QtCore.QSize(68, 16777215))

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.CamAss.setFont(font)
		self.CamAss.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.CamAss.setObjectName(_fromUtf8("CamAss"))
		self.horizontalLayout_8.addWidget(self.CamAss)

		self.w_camera_assistant = FormComboBox(self.groupBox_3)

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.w_camera_assistant.setFont(font)
		self.w_camera_assistant.setEditable(True)
		self.w_camera_assistant.setObjectName(_fromUtf8("w_camera_assistant"))
		self.horizontalLayout_8.addWidget(self.w_camera_assistant)
		self.verticalLayout.addLayout(self.horizontalLayout_8)

		self.horizontalLayout_15 = QtGui.QHBoxLayout()
		self.horizontalLayout_15.setObjectName(_fromUtf8("horizontalLayout_15"))

		self.l_phone = QtGui.QLabel(self.groupBox_3)
		self.l_phone.setMinimumSize(QtCore.QSize(68, 0))
		self.l_phone.setMaximumSize(QtCore.QSize(68, 16777215))

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.l_phone.setFont(font)
		self.l_phone.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_phone.setObjectName(_fromUtf8("l_phone"))
		self.horizontalLayout_15.addWidget(self.l_phone)

		self.w_hdri = QtGui.QLineEdit(self.groupBox_3)
		self.w_hdri.setReadOnly(True)
		self.w_hdri.setObjectName(_fromUtf8("w_hdri"))
		self.horizontalLayout_15.addWidget(self.w_hdri)
		self.verticalLayout.addLayout(self.horizontalLayout_15)

		self.horizontalLayout_7 = QtGui.QHBoxLayout()
		self.horizontalLayout_7.setObjectName(_fromUtf8("horizontalLayout_7"))

		self.label = QtGui.QLabel(self.groupBox_3)
		self.label.setMinimumSize(QtCore.QSize(68, 0))

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.label.setFont(font)
		self.label.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label.setObjectName(_fromUtf8("label"))
		self.horizontalLayout_7.addWidget(self.label)

		self.w_shoot_start = QtGui.QDateTimeEdit(self.groupBox_3)

		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Fixed)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.w_shoot_start.sizePolicy().hasHeightForWidth())
		self.w_shoot_start.setSizePolicy(sizePolicy)

		font = QtGui.QFont()
		font.setBold(False)
		font.setWeight(50)
		self.w_shoot_start.setFont(font)
		self.w_shoot_start.setReadOnly(True)
		self.w_shoot_start.setCalendarPopup(True)
		self.w_shoot_start.setObjectName(_fromUtf8("w_shoot_start"))
		self.horizontalLayout_7.addWidget(self.w_shoot_start)
		self.verticalLayout.addLayout(self.horizontalLayout_7)

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.label_2 = QtGui.QLabel(self.groupBox_3)
		self.label_2.setMinimumSize(QtCore.QSize(68, 0))

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.label_2.setFont(font)
		self.label_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_2.setObjectName(_fromUtf8("label_2"))
		self.horizontalLayout_4.addWidget(self.label_2)

		self.w_shoot_end = QtGui.QDateTimeEdit(self.groupBox_3)

		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Fixed)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.w_shoot_end.sizePolicy().hasHeightForWidth())
		self.w_shoot_end.setSizePolicy(sizePolicy)

		font = QtGui.QFont()
		font.setBold(False)
		font.setWeight(50)
		self.w_shoot_end.setFont(font)
		self.w_shoot_end.setReadOnly(True)
		self.w_shoot_end.setCalendarPopup(True)
		self.w_shoot_end.setObjectName(_fromUtf8("w_shoot_end"))
		self.horizontalLayout_4.addWidget(self.w_shoot_end)
		self.verticalLayout.addLayout(self.horizontalLayout_4)

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.l_name_16 = QtGui.QLabel(self.groupBox_3)
		self.l_name_16.setMinimumSize(QtCore.QSize(68, 0))
		self.l_name_16.setMaximumSize(QtCore.QSize(68, 16777215))

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.l_name_16.setFont(font)
		self.l_name_16.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_name_16.setObjectName(_fromUtf8("l_name_16"))
		self.horizontalLayout_5.addWidget(self.l_name_16)

		self.w_unit = FormComboBox(self.groupBox_3)

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.w_unit.setFont(font)
		self.w_unit.setEditable(True)
		self.w_unit.setObjectName(_fromUtf8("w_unit"))
		self.horizontalLayout_5.addWidget(self.w_unit)
		self.verticalLayout.addLayout(self.horizontalLayout_5)

		self.horizontalLayout_9 = QtGui.QHBoxLayout()
		self.horizontalLayout_9.setObjectName(_fromUtf8("horizontalLayout_9"))

		self.l_name_15 = QtGui.QLabel(self.groupBox_3)
		self.l_name_15.setMinimumSize(QtCore.QSize(68, 0))
		self.l_name_15.setMaximumSize(QtCore.QSize(68, 16777215))

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.l_name_15.setFont(font)
		self.l_name_15.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_name_15.setObjectName(_fromUtf8("l_name_15"))
		self.horizontalLayout_9.addWidget(self.l_name_15)

		self.w_machine = FormComboBox(self.groupBox_3)

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.w_machine.setFont(font)
		self.w_machine.setEditable(True)
		self.w_machine.setObjectName(_fromUtf8("w_machine"))
		self.horizontalLayout_9.addWidget(self.w_machine)
		self.verticalLayout.addLayout(self.horizontalLayout_9)

		self.horizontalLayout_16 = QtGui.QHBoxLayout()
		self.horizontalLayout_16.setObjectName(_fromUtf8("horizontalLayout_16"))

		self.l_name_6 = QtGui.QLabel(self.groupBox_3)
		self.l_name_6.setMinimumSize(QtCore.QSize(68, 0))
		self.l_name_6.setMaximumSize(QtCore.QSize(38, 16777215))

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.l_name_6.setFont(font)
		self.l_name_6.setText(_fromUtf8(""))
		self.l_name_6.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_name_6.setObjectName(_fromUtf8("l_name_6"))
		self.horizontalLayout_16.addWidget(self.l_name_6)

		self.w_moco = QtGui.QCheckBox(self.groupBox_3)
		self.w_moco.setEnabled(True)

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.w_moco.setFont(font)
		self.w_moco.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_moco.setObjectName(_fromUtf8("w_moco"))
		self.horizontalLayout_16.addWidget(self.w_moco)

		self.w_rotate = QtGui.QCheckBox(self.groupBox_3)

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.w_rotate.setFont(font)
		self.w_rotate.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_rotate.setObjectName(_fromUtf8("w_rotate"))
		self.horizontalLayout_16.addWidget(self.w_rotate)

		spacerItem2 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_16.addItem(spacerItem2)
		self.verticalLayout.addLayout(self.horizontalLayout_16)
		self.verticalLayout_6.addWidget(self.groupBox_3)

		self.groupBox_5 = QtGui.QGroupBox(self.scrollAreaWidgetContents)
		self.groupBox_5.setMaximumSize(QtCore.QSize(16777215, 16777215))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(True)
		font.setWeight(75)
		self.groupBox_5.setFont(font)
		self.groupBox_5.setObjectName(_fromUtf8("groupBox_5"))

		self.horizontalLayout_6 = QtGui.QHBoxLayout(self.groupBox_5)
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.horizontalLayout_26 = QtGui.QHBoxLayout()
		self.horizontalLayout_26.setObjectName(_fromUtf8("horizontalLayout_26"))

		self.l_name_13 = QtGui.QLabel(self.groupBox_5)
		self.l_name_13.setMinimumSize(QtCore.QSize(68, 0))
		self.l_name_13.setMaximumSize(QtCore.QSize(68, 16777215))

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.l_name_13.setFont(font)
		self.l_name_13.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_name_13.setObjectName(_fromUtf8("l_name_13"))
		self.horizontalLayout_26.addWidget(self.l_name_13)

		self.w_camera = FormComboBox(self.groupBox_5)

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.w_camera.setFont(font)
		self.w_camera.setEditable(True)
		self.w_camera.setObjectName(_fromUtf8("w_camera"))
		self.horizontalLayout_26.addWidget(self.w_camera)
		self.verticalLayout_2.addLayout(self.horizontalLayout_26)

		self.horizontalLayout_17 = QtGui.QHBoxLayout()
		self.horizontalLayout_17.setObjectName(_fromUtf8("horizontalLayout_17"))

		self.l_email_3 = QtGui.QLabel(self.groupBox_5)
		self.l_email_3.setMinimumSize(QtCore.QSize(68, 0))
		self.l_email_3.setMaximumSize(QtCore.QSize(68, 16777215))

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.l_email_3.setFont(font)
		self.l_email_3.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_email_3.setObjectName(_fromUtf8("l_email_3"))
		self.horizontalLayout_17.addWidget(self.l_email_3)

		self.doubleSpinBox = QtGui.QDoubleSpinBox(self.groupBox_5)

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.doubleSpinBox.setFont(font)
		self.doubleSpinBox.setObjectName(_fromUtf8("doubleSpinBox"))
		self.horizontalLayout_17.addWidget(self.doubleSpinBox)
		self.verticalLayout_2.addLayout(self.horizontalLayout_17)
		self.horizontalLayout_6.addLayout(self.verticalLayout_2)

		self.verticalLayout_3 = QtGui.QVBoxLayout()
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.horizontalLayout_27 = QtGui.QHBoxLayout()
		self.horizontalLayout_27.setObjectName(_fromUtf8("horizontalLayout_27"))

		self.l_name_14 = QtGui.QLabel(self.groupBox_5)
		self.l_name_14.setMinimumSize(QtCore.QSize(68, 0))
		self.l_name_14.setMaximumSize(QtCore.QSize(68, 16777215))

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.l_name_14.setFont(font)
		self.l_name_14.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_name_14.setObjectName(_fromUtf8("l_name_14"))
		self.horizontalLayout_27.addWidget(self.l_name_14)

		self.w_lens = FormComboBox(self.groupBox_5)

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.w_lens.setFont(font)
		self.w_lens.setEditable(True)
		self.w_lens.setObjectName(_fromUtf8("w_lens"))
		self.horizontalLayout_27.addWidget(self.w_lens)
		self.verticalLayout_3.addLayout(self.horizontalLayout_27)

		self.horizontalLayout_28 = QtGui.QHBoxLayout()
		self.horizontalLayout_28.setObjectName(_fromUtf8("horizontalLayout_28"))

		self.l_phone_4 = QtGui.QLabel(self.groupBox_5)
		self.l_phone_4.setMinimumSize(QtCore.QSize(68, 0))
		self.l_phone_4.setMaximumSize(QtCore.QSize(68, 16777215))

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.l_phone_4.setFont(font)
		self.l_phone_4.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_phone_4.setObjectName(_fromUtf8("l_phone_4"))
		self.horizontalLayout_28.addWidget(self.l_phone_4)

		self.w_aperture = FormComboBox(self.groupBox_5)

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.w_aperture.setFont(font)
		self.w_aperture.setEditable(True)
		self.w_aperture.setObjectName(_fromUtf8("w_aperture"))
		self.horizontalLayout_28.addWidget(self.w_aperture)
		self.verticalLayout_3.addLayout(self.horizontalLayout_28)
		self.horizontalLayout_6.addLayout(self.verticalLayout_3)
		self.verticalLayout_6.addWidget(self.groupBox_5)

		self.w_id = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.w_id.setEnabled(False)
		self.w_id.setObjectName(_fromUtf8("w_id"))
		self.verticalLayout_6.addWidget(self.w_id)

		spacerItem3 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_6.addItem(spacerItem3)
		self.scrollArea.setWidget(self.scrollAreaWidgetContents)
		self.verticalLayout_12.addWidget(self.scrollArea)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		spacerItem4 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem4)

		self.checkBox = QtGui.QCheckBox(Frame)
		self.checkBox.setFocusPolicy(QtCore.Qt.NoFocus)
		self.checkBox.setChecked(True)
		self.checkBox.setObjectName(_fromUtf8("checkBox"))
		self.horizontalLayout.addWidget(self.checkBox)

		self.buttonBox = QtGui.QDialogButtonBox(Frame)

		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.buttonBox.sizePolicy().hasHeightForWidth())
		self.buttonBox.setSizePolicy(sizePolicy)
		self.buttonBox.setFocusPolicy(QtCore.Qt.NoFocus)
		self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Reset|QtGui.QDialogButtonBox.Save)
		self.buttonBox.setObjectName(_fromUtf8("buttonBox"))
		self.horizontalLayout.addWidget(self.buttonBox)
		self.verticalLayout_12.addLayout(self.horizontalLayout)

		self.retranslateUi(Frame)
		QtCore.QObject.connect(self.checkBox, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.buttonBox.setVisible)
		QtCore.QMetaObject.connectSlotsByName(Frame)

	def retranslateUi(self, Frame):
		Frame.setWindowTitle(_translate("Frame", "Frame", None))
		self.titleLabel.setText(_translate("Frame", "Slate", None))
		self.messageLabel.setText(_translate("Frame", "Message", None))
		self.undoButton.setText(_translate("Frame", "Undo", None))
		self.hideMessageButton.setText(_translate("Frame", "x", None))
		self.groupBox.setTitle(_translate("Frame", "Main Info", None))
		self.l_name_11.setText(_translate("Frame", "Code", None))
		self.l_name.setText(_translate("Frame", "Sets", None))
		self.l_email.setText(_translate("Frame", "Shots", None))
		self.positionLabel_8.setText(_translate("Frame", "Tags", None))
		self.groupBox_3.setTitle(_translate("Frame", "Shoot", None))
		self.l_name_12.setText(_translate("Frame", "D.O.P.", None))
		self.CamAss.setText(_translate("Frame", "Cam Ass", None))
		self.l_phone.setText(_translate("Frame", "Light Setup", None))
		self.label.setText(_translate("Frame", "Start:", None))
		self.label_2.setText(_translate("Frame", "End", None))
		self.l_name_16.setText(_translate("Frame", "Unit", None))
		self.l_name_15.setText(_translate("Frame", "Machine", None))
		self.w_moco.setText(_translate("Frame", "Moco", None))
		self.w_rotate.setText(_translate("Frame", "Rotate", None))
		self.groupBox_5.setTitle(_translate("Frame", "Camera", None))
		self.l_name_13.setText(_translate("Frame", "Camera", None))
		self.l_email_3.setText(_translate("Frame", "Focus Dist", None))
		self.doubleSpinBox.setSuffix(_translate("Frame", " mm", None))
		self.l_name_14.setText(_translate("Frame", "Lens", None))
		self.l_phone_4.setText(_translate("Frame", "Aperture", None))
		self.w_id.setText(_translate("Frame", "123", None))
		self.checkBox.setText(_translate("Frame", "Auto Save", None))

from qshot.gui.form.form_widgets import FormComboBox, FormLineEdit, ThumbnailButton
from qshot.gui.widgets.tagEditor import TagEditor4

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Frame = QtGui.QFrame()

	ui = Ui_Frame()
	ui.setupUi(Frame)
	Frame.show()
	sys.exit(app.exec_())

