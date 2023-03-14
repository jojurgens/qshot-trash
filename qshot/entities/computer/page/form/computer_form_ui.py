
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
		Form.resize(387, 914)

		self.verticalLayout_3 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.verticalLayout_12 = QtGui.QVBoxLayout()
		self.verticalLayout_12.setObjectName(_fromUtf8("verticalLayout_12"))

		self.titleLabel = QtGui.QLabel(Form)
		self.titleLabel.setMaximumSize(QtCore.QSize(16777215, 19))

		font = QtGui.QFont()
		font.setPointSize(12)
		font.setBold(True)
		font.setWeight(75)
		self.titleLabel.setFont(font)
		self.titleLabel.setObjectName(_fromUtf8("titleLabel"))
		self.verticalLayout_12.addWidget(self.titleLabel)

		self.messageBox = QtGui.QWidget(Form)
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
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../icons/icons/actions/undo_grey_16.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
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

		self.scrollArea = QtGui.QScrollArea(Form)
		self.scrollArea.setFocusPolicy(QtCore.Qt.NoFocus)
		self.scrollArea.setWidgetResizable(True)
		self.scrollArea.setObjectName(_fromUtf8("scrollArea"))

		self.scrollAreaWidgetContents = QtGui.QWidget()
		self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 348, 1281))
		self.scrollAreaWidgetContents.setObjectName(_fromUtf8("scrollAreaWidgetContents"))

		self.verticalLayout_9 = QtGui.QVBoxLayout(self.scrollAreaWidgetContents)
		self.verticalLayout_9.setObjectName(_fromUtf8("verticalLayout_9"))

		self.groupBox = QtGui.QGroupBox(self.scrollAreaWidgetContents)
		self.groupBox.setObjectName(_fromUtf8("groupBox"))

		self.verticalLayout_8 = QtGui.QVBoxLayout(self.groupBox)
		self.verticalLayout_8.setObjectName(_fromUtf8("verticalLayout_8"))

		self.formLayout_2 = QtGui.QFormLayout()
		self.formLayout_2.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_2.setObjectName(_fromUtf8("formLayout_2"))

		self.xlb_3 = QtGui.QLabel(self.groupBox)
		self.xlb_3.setMinimumSize(QtCore.QSize(75, 0))
		self.xlb_3.setMaximumSize(QtCore.QSize(75, 16777215))
		self.xlb_3.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_3.setObjectName(_fromUtf8("xlb_3"))
		self.formLayout_2.setWidget(0, QtGui.QFormLayout.LabelRole, self.xlb_3)

		self.w_category = LineEdit(self.groupBox)
		self.w_category.setObjectName(_fromUtf8("w_category"))
		self.formLayout_2.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_category)

		self.xlb_11 = QtGui.QLabel(self.groupBox)
		self.xlb_11.setMinimumSize(QtCore.QSize(75, 0))
		self.xlb_11.setMaximumSize(QtCore.QSize(75, 16777215))
		self.xlb_11.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_11.setObjectName(_fromUtf8("xlb_11"))
		self.formLayout_2.setWidget(1, QtGui.QFormLayout.LabelRole, self.xlb_11)

		self.w_name = LineEdit(self.groupBox)
		self.w_name.setObjectName(_fromUtf8("w_name"))
		self.formLayout_2.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_name)

		self.displayNNameLabel = QtGui.QLabel(self.groupBox)
		self.displayNNameLabel.setMinimumSize(QtCore.QSize(75, 0))
		self.displayNNameLabel.setMaximumSize(QtCore.QSize(75, 16777215))
		self.displayNNameLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.displayNNameLabel.setObjectName(_fromUtf8("displayNNameLabel"))
		self.formLayout_2.setWidget(2, QtGui.QFormLayout.LabelRole, self.displayNNameLabel)

		self.w_primary_owner_name = LineEdit(self.groupBox)
		self.w_primary_owner_name.setObjectName(_fromUtf8("w_primary_owner_name"))
		self.formLayout_2.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_primary_owner_name)

		self.l_code = QtGui.QLabel(self.groupBox)
		self.l_code.setMinimumSize(QtCore.QSize(75, 0))
		self.l_code.setMaximumSize(QtCore.QSize(75, 16777215))
		self.l_code.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_code.setObjectName(_fromUtf8("l_code"))
		self.formLayout_2.setWidget(3, QtGui.QFormLayout.LabelRole, self.l_code)

		self.w_last_login = LineEdit(self.groupBox)
		self.w_last_login.setObjectName(_fromUtf8("w_last_login"))
		self.formLayout_2.setWidget(3, QtGui.QFormLayout.FieldRole, self.w_last_login)

		self.idLabel = QtGui.QLabel(self.groupBox)
		self.idLabel.setEnabled(False)
		self.idLabel.setMinimumSize(QtCore.QSize(75, 0))
		self.idLabel.setMaximumSize(QtCore.QSize(75, 16777215))
		self.idLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.idLabel.setObjectName(_fromUtf8("idLabel"))
		self.formLayout_2.setWidget(5, QtGui.QFormLayout.LabelRole, self.idLabel)

		self.w_id = QtGui.QLineEdit(self.groupBox)
		self.w_id.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_id.setReadOnly(True)
		self.w_id.setObjectName(_fromUtf8("w_id"))
		self.formLayout_2.setWidget(5, QtGui.QFormLayout.FieldRole, self.w_id)
		self.verticalLayout_8.addLayout(self.formLayout_2)
		self.verticalLayout_9.addWidget(self.groupBox)

		self.groupBox_5 = QtGui.QGroupBox(self.scrollAreaWidgetContents)
		self.groupBox_5.setObjectName(_fromUtf8("groupBox_5"))

		self.verticalLayout_10 = QtGui.QVBoxLayout(self.groupBox_5)
		self.verticalLayout_10.setObjectName(_fromUtf8("verticalLayout_10"))

		self.horizontalLayout_12 = QtGui.QHBoxLayout()
		self.horizontalLayout_12.setObjectName(_fromUtf8("horizontalLayout_12"))

		self.verticalLayout_11 = QtGui.QVBoxLayout()
		self.verticalLayout_11.setObjectName(_fromUtf8("verticalLayout_11"))

		self.l_shortname_3 = QtGui.QLabel(self.groupBox_5)
		self.l_shortname_3.setMinimumSize(QtCore.QSize(75, 0))
		self.l_shortname_3.setMaximumSize(QtCore.QSize(75, 16777215))
		self.l_shortname_3.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_shortname_3.setObjectName(_fromUtf8("l_shortname_3"))
		self.verticalLayout_11.addWidget(self.l_shortname_3)

		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_11.addItem(spacerItem1)
		self.horizontalLayout_12.addLayout(self.verticalLayout_11)

		#self.w_tagstr = SgTagsEditorWidget(self.groupBox_5)
		self.w_tagstr = TagEditor4(self.groupBox_5)
		self.w_tagstr.setMaximumSize(QtCore.QSize(16777215, 60))
		self.w_tagstr.setObjectName(_fromUtf8("w_tagstr"))
		self.horizontalLayout_12.addWidget(self.w_tagstr)
		self.verticalLayout_10.addLayout(self.horizontalLayout_12)

		self.horizontalLayout_13 = QtGui.QHBoxLayout()
		self.horizontalLayout_13.setObjectName(_fromUtf8("horizontalLayout_13"))

		self.xlb_5 = QtGui.QLabel(self.groupBox_5)
		self.xlb_5.setMinimumSize(QtCore.QSize(75, 0))
		self.xlb_5.setMaximumSize(QtCore.QSize(75, 16777215))
		self.xlb_5.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_5.setObjectName(_fromUtf8("xlb_5"))
		self.horizontalLayout_13.addWidget(self.xlb_5)

		self.w_qube_description = LineEdit(self.groupBox_5)
		self.w_qube_description.setReadOnly(True)
		self.w_qube_description.setObjectName(_fromUtf8("w_qube_description"))
		self.horizontalLayout_13.addWidget(self.w_qube_description)
		self.verticalLayout_10.addLayout(self.horizontalLayout_13)

		self.horizontalLayout_14 = QtGui.QHBoxLayout()
		self.horizontalLayout_14.setObjectName(_fromUtf8("horizontalLayout_14"))

		self.l_email_private_3 = QtGui.QLabel(self.groupBox_5)
		self.l_email_private_3.setMinimumSize(QtCore.QSize(75, 0))
		self.l_email_private_3.setMaximumSize(QtCore.QSize(75, 16777215))
		self.l_email_private_3.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_email_private_3.setObjectName(_fromUtf8("l_email_private_3"))
		self.horizontalLayout_14.addWidget(self.l_email_private_3)

		self.w_comprank = LineEdit(self.groupBox_5)
		self.w_comprank.setReadOnly(True)
		self.w_comprank.setObjectName(_fromUtf8("w_comprank"))
		self.horizontalLayout_14.addWidget(self.w_comprank)
		self.verticalLayout_10.addLayout(self.horizontalLayout_14)
		self.verticalLayout_9.addWidget(self.groupBox_5)

		self.groupBox_3 = QtGui.QGroupBox(self.scrollAreaWidgetContents)
		self.groupBox_3.setObjectName(_fromUtf8("groupBox_3"))

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.groupBox_3)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.l_shortname = QtGui.QLabel(self.groupBox_3)
		self.l_shortname.setMinimumSize(QtCore.QSize(75, 0))
		self.l_shortname.setMaximumSize(QtCore.QSize(75, 16777215))
		self.l_shortname.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_shortname.setObjectName(_fromUtf8("l_shortname"))
		self.horizontalLayout_2.addWidget(self.l_shortname)

		self.w_qshot = LineEdit(self.groupBox_3)
		self.w_qshot.setObjectName(_fromUtf8("w_qshot"))
		self.horizontalLayout_2.addWidget(self.w_qshot)
		self.verticalLayout_2.addLayout(self.horizontalLayout_2)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.xlb_2 = QtGui.QLabel(self.groupBox_3)
		self.xlb_2.setMinimumSize(QtCore.QSize(75, 0))
		self.xlb_2.setMaximumSize(QtCore.QSize(75, 16777215))
		self.xlb_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_2.setObjectName(_fromUtf8("xlb_2"))
		self.horizontalLayout_3.addWidget(self.xlb_2)

		self.w_qshot_3 = LineEdit(self.groupBox_3)
		self.w_qshot_3.setObjectName(_fromUtf8("w_qshot_3"))
		self.horizontalLayout_3.addWidget(self.w_qshot_3)
		self.verticalLayout_2.addLayout(self.horizontalLayout_3)

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.l_email_private = QtGui.QLabel(self.groupBox_3)
		self.l_email_private.setMinimumSize(QtCore.QSize(75, 0))
		self.l_email_private.setMaximumSize(QtCore.QSize(75, 16777215))
		self.l_email_private.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_email_private.setObjectName(_fromUtf8("l_email_private"))
		self.horizontalLayout_4.addWidget(self.l_email_private)

		self.w_python = LineEdit(self.groupBox_3)
		self.w_python.setObjectName(_fromUtf8("w_python"))
		self.horizontalLayout_4.addWidget(self.w_python)
		self.verticalLayout_2.addLayout(self.horizontalLayout_4)

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.l_phone = QtGui.QLabel(self.groupBox_3)
		self.l_phone.setMinimumSize(QtCore.QSize(75, 0))
		self.l_phone.setMaximumSize(QtCore.QSize(75, 16777215))
		self.l_phone.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_phone.setObjectName(_fromUtf8("l_phone"))
		self.horizontalLayout_5.addWidget(self.l_phone)

		self.w_python_deploy = LineEdit(self.groupBox_3)
		self.w_python_deploy.setObjectName(_fromUtf8("w_python_deploy"))
		self.horizontalLayout_5.addWidget(self.w_python_deploy)
		self.verticalLayout_2.addLayout(self.horizontalLayout_5)
		self.verticalLayout_9.addWidget(self.groupBox_3)

		self.groupBox_4 = QtGui.QGroupBox(self.scrollAreaWidgetContents)
		self.groupBox_4.setObjectName(_fromUtf8("groupBox_4"))

		self.verticalLayout_7 = QtGui.QVBoxLayout(self.groupBox_4)
		self.verticalLayout_7.setObjectName(_fromUtf8("verticalLayout_7"))

		self.horizontalLayout_8 = QtGui.QHBoxLayout()
		self.horizontalLayout_8.setObjectName(_fromUtf8("horizontalLayout_8"))

		self.l_shortname_2 = QtGui.QLabel(self.groupBox_4)
		self.l_shortname_2.setMinimumSize(QtCore.QSize(75, 0))
		self.l_shortname_2.setMaximumSize(QtCore.QSize(75, 16777215))
		self.l_shortname_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_shortname_2.setObjectName(_fromUtf8("l_shortname_2"))
		self.horizontalLayout_8.addWidget(self.l_shortname_2)

		self.w_maya2018 = LineEdit(self.groupBox_4)
		self.w_maya2018.setObjectName(_fromUtf8("w_maya2018"))
		self.horizontalLayout_8.addWidget(self.w_maya2018)
		self.verticalLayout_7.addLayout(self.horizontalLayout_8)

		self.horizontalLayout_9 = QtGui.QHBoxLayout()
		self.horizontalLayout_9.setObjectName(_fromUtf8("horizontalLayout_9"))

		self.xlb_4 = QtGui.QLabel(self.groupBox_4)
		self.xlb_4.setMinimumSize(QtCore.QSize(75, 0))
		self.xlb_4.setMaximumSize(QtCore.QSize(75, 16777215))
		self.xlb_4.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_4.setObjectName(_fromUtf8("xlb_4"))
		self.horizontalLayout_9.addWidget(self.xlb_4)

		self.w_maya2019 = LineEdit(self.groupBox_4)
		self.w_maya2019.setObjectName(_fromUtf8("w_maya2019"))
		self.horizontalLayout_9.addWidget(self.w_maya2019)
		self.verticalLayout_7.addLayout(self.horizontalLayout_9)

		self.horizontalLayout_10 = QtGui.QHBoxLayout()
		self.horizontalLayout_10.setObjectName(_fromUtf8("horizontalLayout_10"))

		self.l_email_private_2 = QtGui.QLabel(self.groupBox_4)
		self.l_email_private_2.setMinimumSize(QtCore.QSize(75, 0))
		self.l_email_private_2.setMaximumSize(QtCore.QSize(75, 16777215))
		self.l_email_private_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_email_private_2.setObjectName(_fromUtf8("l_email_private_2"))
		self.horizontalLayout_10.addWidget(self.l_email_private_2)

		self.w_rv = LineEdit(self.groupBox_4)
		self.w_rv.setObjectName(_fromUtf8("w_rv"))
		self.horizontalLayout_10.addWidget(self.w_rv)
		self.verticalLayout_7.addLayout(self.horizontalLayout_10)

		self.horizontalLayout_11 = QtGui.QHBoxLayout()
		self.horizontalLayout_11.setObjectName(_fromUtf8("horizontalLayout_11"))

		self.l_phone_2 = QtGui.QLabel(self.groupBox_4)
		self.l_phone_2.setMinimumSize(QtCore.QSize(75, 0))
		self.l_phone_2.setMaximumSize(QtCore.QSize(75, 16777215))
		self.l_phone_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_phone_2.setObjectName(_fromUtf8("l_phone_2"))
		self.horizontalLayout_11.addWidget(self.l_phone_2)

		self.w_python_deploy_2 = LineEdit(self.groupBox_4)
		self.w_python_deploy_2.setObjectName(_fromUtf8("w_python_deploy_2"))
		self.horizontalLayout_11.addWidget(self.w_python_deploy_2)
		self.verticalLayout_7.addLayout(self.horizontalLayout_11)
		self.verticalLayout_9.addWidget(self.groupBox_4)

		self.groupBox_2 = QtGui.QGroupBox(self.scrollAreaWidgetContents)
		self.groupBox_2.setObjectName(_fromUtf8("groupBox_2"))

		self.verticalLayout = QtGui.QVBoxLayout(self.groupBox_2)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.verticalLayout_6 = QtGui.QVBoxLayout()
		self.verticalLayout_6.setObjectName(_fromUtf8("verticalLayout_6"))

		self.positionLabel_8 = QtGui.QLabel(self.groupBox_2)
		self.positionLabel_8.setMinimumSize(QtCore.QSize(69, 0))
		self.positionLabel_8.setMaximumSize(QtCore.QSize(68, 16777215))

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.positionLabel_8.setFont(font)
		self.positionLabel_8.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.positionLabel_8.setObjectName(_fromUtf8("positionLabel_8"))
		self.verticalLayout_6.addWidget(self.positionLabel_8)

		spacerItem2 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_6.addItem(spacerItem2)
		self.horizontalLayout.addLayout(self.verticalLayout_6)

		self.w_pythonpath = AutoResizingTextEdit(self.groupBox_2)

		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.w_pythonpath.sizePolicy().hasHeightForWidth())
		self.w_pythonpath.setSizePolicy(sizePolicy)

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.w_pythonpath.setFont(font)
		self.w_pythonpath.setTabChangesFocus(True)
		self.w_pythonpath.setObjectName(_fromUtf8("w_pythonpath"))
		self.horizontalLayout.addWidget(self.w_pythonpath)
		self.verticalLayout.addLayout(self.horizontalLayout)

		self.horizontalLayout_6 = QtGui.QHBoxLayout()
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		self.verticalLayout_4 = QtGui.QVBoxLayout()
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.positionLabel_6 = QtGui.QLabel(self.groupBox_2)
		self.positionLabel_6.setMinimumSize(QtCore.QSize(69, 0))
		self.positionLabel_6.setMaximumSize(QtCore.QSize(68, 16777215))

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.positionLabel_6.setFont(font)
		self.positionLabel_6.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.positionLabel_6.setObjectName(_fromUtf8("positionLabel_6"))
		self.verticalLayout_4.addWidget(self.positionLabel_6)

		spacerItem3 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_4.addItem(spacerItem3)
		self.horizontalLayout_6.addLayout(self.verticalLayout_4)

		self.w_env_paths = AutoResizingTextEdit(self.groupBox_2)

		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.w_env_paths.sizePolicy().hasHeightForWidth())
		self.w_env_paths.setSizePolicy(sizePolicy)

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.w_env_paths.setFont(font)
		self.w_env_paths.setTabChangesFocus(True)
		self.w_env_paths.setObjectName(_fromUtf8("w_env_paths"))
		self.horizontalLayout_6.addWidget(self.w_env_paths)
		self.verticalLayout.addLayout(self.horizontalLayout_6)

		self.horizontalLayout_7 = QtGui.QHBoxLayout()
		self.horizontalLayout_7.setObjectName(_fromUtf8("horizontalLayout_7"))

		self.verticalLayout_5 = QtGui.QVBoxLayout()
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.positionLabel_7 = QtGui.QLabel(self.groupBox_2)
		self.positionLabel_7.setMinimumSize(QtCore.QSize(69, 0))
		self.positionLabel_7.setMaximumSize(QtCore.QSize(68, 16777215))

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.positionLabel_7.setFont(font)
		self.positionLabel_7.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.positionLabel_7.setObjectName(_fromUtf8("positionLabel_7"))
		self.verticalLayout_5.addWidget(self.positionLabel_7)

		spacerItem4 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_5.addItem(spacerItem4)
		self.horizontalLayout_7.addLayout(self.verticalLayout_5)

		self.w_env_paths_main = AutoResizingTextEdit(self.groupBox_2)

		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.w_env_paths_main.sizePolicy().hasHeightForWidth())
		self.w_env_paths_main.setSizePolicy(sizePolicy)

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.w_env_paths_main.setFont(font)
		self.w_env_paths_main.setTabChangesFocus(True)
		self.w_env_paths_main.setObjectName(_fromUtf8("w_env_paths_main"))
		self.horizontalLayout_7.addWidget(self.w_env_paths_main)
		self.verticalLayout.addLayout(self.horizontalLayout_7)
		self.verticalLayout_9.addWidget(self.groupBox_2)

		spacerItem5 = QtGui.QSpacerItem(20, 34, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_9.addItem(spacerItem5)

		spacerItem6 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_9.addItem(spacerItem6)

		spacerItem7 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_9.addItem(spacerItem7)
		self.scrollArea.setWidget(self.scrollAreaWidgetContents)
		self.verticalLayout_12.addWidget(self.scrollArea)
		self.verticalLayout_3.addLayout(self.verticalLayout_12)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)
		Form.setTabOrder(self.w_id, self.w_category)
		Form.setTabOrder(self.w_category, self.w_name)
		Form.setTabOrder(self.w_name, self.w_primary_owner_name)
		Form.setTabOrder(self.w_primary_owner_name, self.w_last_login)
		Form.setTabOrder(self.w_last_login, self.w_pythonpath)
		Form.setTabOrder(self.w_pythonpath, self.w_env_paths)
		Form.setTabOrder(self.w_env_paths, self.w_env_paths_main)
		Form.setTabOrder(self.w_env_paths_main, self.scrollArea)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.titleLabel.setText(_translate("Form", "Computah name", None))
		self.messageLabel.setText(_translate("Form", "Message", None))
		self.undoButton.setText(_translate("Form", "Undo", None))
		self.hideMessageButton.setText(_translate("Form", "x", None))
		self.groupBox.setTitle(_translate("Form", "Main", None))
		self.xlb_3.setText(_translate("Form", "Category", None))
		self.xlb_11.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.xlb_11.setText(_translate("Form", "Name", None))
		self.w_name.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.displayNNameLabel.setText(_translate("Form", "Owner", None))
		self.l_code.setText(_translate("Form", "Last Login", None))
		self.idLabel.setText(_translate("Form", "Database Id", None))
		self.groupBox_5.setTitle(_translate("Form", "Qube", None))
		self.l_shortname_3.setText(_translate("Form", "Groups", None))
		self.xlb_5.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.xlb_5.setText(_translate("Form", "Description", None))
		self.w_qube_description.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.l_email_private_3.setText(_translate("Form", "CompRank", None))
		self.groupBox_3.setTitle(_translate("Form", "Pipeline Schmipeline", None))
		self.l_shortname.setText(_translate("Form", "Qshot 2", None))
		self.xlb_2.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.xlb_2.setText(_translate("Form", "Qshot 3", None))
		self.w_qshot_3.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.l_email_private.setText(_translate("Form", "Python Version", None))
		self.l_phone.setText(_translate("Form", "Python Deploy", None))
		self.groupBox_4.setTitle(_translate("Form", "Software", None))
		self.l_shortname_2.setText(_translate("Form", "Maya 2018", None))
		self.xlb_4.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.xlb_4.setText(_translate("Form", "Maya 2019", None))
		self.w_maya2019.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.l_email_private_2.setText(_translate("Form", "Rv", None))
		self.l_phone_2.setText(_translate("Form", "Python Deploy", None))
		self.groupBox_2.setTitle(_translate("Form", "Env", None))
		self.positionLabel_8.setText(_translate("Form", "PYTHONPATH", None))
		self.positionLabel_6.setText(_translate("Form", "PATH", None))
		self.positionLabel_7.setText(_translate("Form", "PATH\n"
"main", None))

from qshot.qt.tank.tk_framework_qtwidgets.tags_completer import SgTagsEditorWidget
from qshot.gui.widgets.tagEditor import TagEditor4
from qshot.qt.widgets.auto_resizing_text_edit import AutoResizingTextEdit
from qshot.gui.form.form_widgets import LineEdit

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

