
from qshot import ROOT_PACKAGE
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
		Form.resize(387, 828)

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
		self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 348, 872))
		self.scrollAreaWidgetContents.setObjectName(_fromUtf8("scrollAreaWidgetContents"))

		self.verticalLayout = QtGui.QVBoxLayout(self.scrollAreaWidgetContents)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.formLayout_2 = QtGui.QFormLayout()
		self.formLayout_2.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_2.setObjectName(_fromUtf8("formLayout_2"))

		self.xlb_3 = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.xlb_3.setMinimumSize(QtCore.QSize(69, 0))
		self.xlb_3.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_3.setObjectName(_fromUtf8("xlb_3"))
		self.formLayout_2.setWidget(0, QtGui.QFormLayout.LabelRole, self.xlb_3)

		self.w_category = LineEdit(self.scrollAreaWidgetContents)
		self.w_category.setObjectName(_fromUtf8("w_category"))
		self.formLayout_2.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_category)

		self.xlb_11 = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.xlb_11.setMinimumSize(QtCore.QSize(69, 0))
		self.xlb_11.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_11.setObjectName(_fromUtf8("xlb_11"))
		self.formLayout_2.setWidget(1, QtGui.QFormLayout.LabelRole, self.xlb_11)

		self.w_name = LineEdit(self.scrollAreaWidgetContents)
		self.w_name.setObjectName(_fromUtf8("w_name"))
		self.formLayout_2.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_name)

		self.displayNNameLabel = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.displayNNameLabel.setMinimumSize(QtCore.QSize(69, 0))
		self.displayNNameLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.displayNNameLabel.setObjectName(_fromUtf8("displayNNameLabel"))
		self.formLayout_2.setWidget(2, QtGui.QFormLayout.LabelRole, self.displayNNameLabel)

		self.w_primary_owner_name = LineEdit(self.scrollAreaWidgetContents)
		self.w_primary_owner_name.setObjectName(_fromUtf8("w_primary_owner_name"))
		self.formLayout_2.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_primary_owner_name)

		self.l_code = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.l_code.setMinimumSize(QtCore.QSize(69, 0))
		self.l_code.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_code.setObjectName(_fromUtf8("l_code"))
		self.formLayout_2.setWidget(3, QtGui.QFormLayout.LabelRole, self.l_code)

		self.w_last_login = LineEdit(self.scrollAreaWidgetContents)
		self.w_last_login.setObjectName(_fromUtf8("w_last_login"))
		self.formLayout_2.setWidget(3, QtGui.QFormLayout.FieldRole, self.w_last_login)

		self.l_shortname = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.l_shortname.setMinimumSize(QtCore.QSize(69, 0))
		self.l_shortname.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_shortname.setObjectName(_fromUtf8("l_shortname"))
		self.formLayout_2.setWidget(4, QtGui.QFormLayout.LabelRole, self.l_shortname)

		self.w_qshot = LineEdit(self.scrollAreaWidgetContents)
		self.w_qshot.setObjectName(_fromUtf8("w_qshot"))
		self.formLayout_2.setWidget(4, QtGui.QFormLayout.FieldRole, self.w_qshot)

		self.xlb_2 = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.xlb_2.setMinimumSize(QtCore.QSize(69, 0))
		self.xlb_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_2.setObjectName(_fromUtf8("xlb_2"))
		self.formLayout_2.setWidget(5, QtGui.QFormLayout.LabelRole, self.xlb_2)

		self.w_qshot_3 = LineEdit(self.scrollAreaWidgetContents)
		self.w_qshot_3.setObjectName(_fromUtf8("w_qshot_3"))
		self.formLayout_2.setWidget(5, QtGui.QFormLayout.FieldRole, self.w_qshot_3)

		self.l_email_private = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.l_email_private.setMinimumSize(QtCore.QSize(69, 0))
		self.l_email_private.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_email_private.setObjectName(_fromUtf8("l_email_private"))
		self.formLayout_2.setWidget(6, QtGui.QFormLayout.LabelRole, self.l_email_private)

		self.w_python = LineEdit(self.scrollAreaWidgetContents)
		self.w_python.setObjectName(_fromUtf8("w_python"))
		self.formLayout_2.setWidget(6, QtGui.QFormLayout.FieldRole, self.w_python)

		self.l_phone = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.l_phone.setMinimumSize(QtCore.QSize(69, 0))
		self.l_phone.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_phone.setObjectName(_fromUtf8("l_phone"))
		self.formLayout_2.setWidget(7, QtGui.QFormLayout.LabelRole, self.l_phone)

		self.w_python_deploy = LineEdit(self.scrollAreaWidgetContents)
		self.w_python_deploy.setObjectName(_fromUtf8("w_python_deploy"))
		self.formLayout_2.setWidget(7, QtGui.QFormLayout.FieldRole, self.w_python_deploy)

		self.idLabel = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.idLabel.setEnabled(False)
		self.idLabel.setMinimumSize(QtCore.QSize(69, 0))
		self.idLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.idLabel.setObjectName(_fromUtf8("idLabel"))
		self.formLayout_2.setWidget(9, QtGui.QFormLayout.LabelRole, self.idLabel)

		self.w_id = QtGui.QLineEdit(self.scrollAreaWidgetContents)
		self.w_id.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_id.setReadOnly(True)
		self.w_id.setObjectName(_fromUtf8("w_id"))
		self.formLayout_2.setWidget(9, QtGui.QFormLayout.FieldRole, self.w_id)
		self.verticalLayout.addLayout(self.formLayout_2)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.verticalLayout_6 = QtGui.QVBoxLayout()
		self.verticalLayout_6.setObjectName(_fromUtf8("verticalLayout_6"))

		self.positionLabel_8 = QtGui.QLabel(self.scrollAreaWidgetContents)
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

		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_6.addItem(spacerItem1)
		self.horizontalLayout.addLayout(self.verticalLayout_6)

		self.w_pythonpath = AutoResizingTextEdit(self.scrollAreaWidgetContents)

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

		self.positionLabel_6 = QtGui.QLabel(self.scrollAreaWidgetContents)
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

		spacerItem2 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_4.addItem(spacerItem2)
		self.horizontalLayout_6.addLayout(self.verticalLayout_4)

		self.w_env_paths = AutoResizingTextEdit(self.scrollAreaWidgetContents)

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

		self.positionLabel_7 = QtGui.QLabel(self.scrollAreaWidgetContents)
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

		spacerItem3 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_5.addItem(spacerItem3)
		self.horizontalLayout_7.addLayout(self.verticalLayout_5)

		self.w_env_paths_main = AutoResizingTextEdit(self.scrollAreaWidgetContents)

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

		spacerItem4 = QtGui.QSpacerItem(20, 34, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem4)

		spacerItem5 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem5)

		spacerItem6 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem6)
		self.scrollArea.setWidget(self.scrollAreaWidgetContents)
		self.verticalLayout_12.addWidget(self.scrollArea)
		self.verticalLayout_3.addLayout(self.verticalLayout_12)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)
		Form.setTabOrder(self.w_id, self.w_category)
		Form.setTabOrder(self.w_category, self.w_name)
		Form.setTabOrder(self.w_name, self.w_primary_owner_name)
		Form.setTabOrder(self.w_primary_owner_name, self.w_last_login)
		Form.setTabOrder(self.w_last_login, self.w_qshot)
		Form.setTabOrder(self.w_qshot, self.w_qshot_3)
		Form.setTabOrder(self.w_qshot_3, self.w_python)
		Form.setTabOrder(self.w_python, self.w_python_deploy)
		Form.setTabOrder(self.w_python_deploy, self.w_pythonpath)
		Form.setTabOrder(self.w_pythonpath, self.w_env_paths)
		Form.setTabOrder(self.w_env_paths, self.w_env_paths_main)
		Form.setTabOrder(self.w_env_paths_main, self.scrollArea)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.titleLabel.setText(_translate("Form", "Computah name", None))
		self.messageLabel.setText(_translate("Form", "Message", None))
		self.undoButton.setText(_translate("Form", "Undo", None))
		self.hideMessageButton.setText(_translate("Form", "x", None))
		self.xlb_3.setText(_translate("Form", "Category", None))
		self.xlb_11.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.xlb_11.setText(_translate("Form", "Name", None))
		self.w_name.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.displayNNameLabel.setText(_translate("Form", "Owner", None))
		self.l_code.setText(_translate("Form", "Last Login", None))
		self.l_shortname.setText(_translate("Form", "Qshot 2", None))
		self.xlb_2.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.xlb_2.setText(_translate("Form", "Qshot 3", None))
		self.w_qshot_3.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.l_email_private.setText(_translate("Form", "Python Version", None))
		self.l_phone.setText(_translate("Form", "Python Deploy", None))
		self.idLabel.setText(_translate("Form", "Database Id", None))
		self.positionLabel_8.setText(_translate("Form", "PYTHONPATH", None))
		self.positionLabel_6.setText(_translate("Form", "PATH", None))
		self.positionLabel_7.setText(_translate("Form", "PATH\n"
"main", None))

from qshot.qt.widgets.auto_resizing_text_edit import AutoResizingTextEdit
from qshot.sm.gui.shotform_widgets import LineEdit

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

