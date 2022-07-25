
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
		self.scrollArea.setWidgetResizable(True)
		self.scrollArea.setObjectName(_fromUtf8("scrollArea"))

		self.scrollAreaWidgetContents = QtGui.QWidget()
		self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 365, 749))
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

		self.w_firstname = LineEdit(self.scrollAreaWidgetContents)
		self.w_firstname.setObjectName(_fromUtf8("w_firstname"))
		self.formLayout_2.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_firstname)

		self.xlb_11 = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.xlb_11.setMinimumSize(QtCore.QSize(69, 0))
		self.xlb_11.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_11.setObjectName(_fromUtf8("xlb_11"))
		self.formLayout_2.setWidget(1, QtGui.QFormLayout.LabelRole, self.xlb_11)

		self.w_lastname = LineEdit(self.scrollAreaWidgetContents)
		self.w_lastname.setObjectName(_fromUtf8("w_lastname"))
		self.formLayout_2.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_lastname)

		self.xlb_2 = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.xlb_2.setMinimumSize(QtCore.QSize(69, 0))
		self.xlb_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_2.setObjectName(_fromUtf8("xlb_2"))
		self.formLayout_2.setWidget(5, QtGui.QFormLayout.LabelRole, self.xlb_2)

		self.w_email = LineEdit(self.scrollAreaWidgetContents)
		self.w_email.setObjectName(_fromUtf8("w_email"))
		self.formLayout_2.setWidget(5, QtGui.QFormLayout.FieldRole, self.w_email)

		self.l_email_private = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.l_email_private.setMinimumSize(QtCore.QSize(69, 0))
		self.l_email_private.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_email_private.setObjectName(_fromUtf8("l_email_private"))
		self.formLayout_2.setWidget(6, QtGui.QFormLayout.LabelRole, self.l_email_private)

		self.w_email_private = LineEdit(self.scrollAreaWidgetContents)
		self.w_email_private.setObjectName(_fromUtf8("w_email_private"))
		self.formLayout_2.setWidget(6, QtGui.QFormLayout.FieldRole, self.w_email_private)

		self.l_phone = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.l_phone.setMinimumSize(QtCore.QSize(69, 0))
		self.l_phone.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_phone.setObjectName(_fromUtf8("l_phone"))
		self.formLayout_2.setWidget(7, QtGui.QFormLayout.LabelRole, self.l_phone)

		self.w_phone = LineEdit(self.scrollAreaWidgetContents)
		self.w_phone.setObjectName(_fromUtf8("w_phone"))
		self.formLayout_2.setWidget(7, QtGui.QFormLayout.FieldRole, self.w_phone)

		self.xlb_13 = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.xlb_13.setMinimumSize(QtCore.QSize(69, 0))
		self.xlb_13.setWhatsThis(_fromUtf8(""))
		self.xlb_13.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_13.setObjectName(_fromUtf8("xlb_13"))
		self.formLayout_2.setWidget(8, QtGui.QFormLayout.LabelRole, self.xlb_13)

		self.w_location = QtGui.QComboBox(self.scrollAreaWidgetContents)
		self.w_location.setObjectName(_fromUtf8("w_location"))
		self.formLayout_2.setWidget(8, QtGui.QFormLayout.FieldRole, self.w_location)

		self.l_active = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.l_active.setMinimumSize(QtCore.QSize(69, 0))
		self.l_active.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_active.setObjectName(_fromUtf8("l_active"))
		self.formLayout_2.setWidget(10, QtGui.QFormLayout.LabelRole, self.l_active)

		self.w_active = QtGui.QCheckBox(self.scrollAreaWidgetContents)
		self.w_active.setObjectName(_fromUtf8("w_active"))
		self.formLayout_2.setWidget(10, QtGui.QFormLayout.FieldRole, self.w_active)

		self.l_long_gone = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.l_long_gone.setMinimumSize(QtCore.QSize(69, 0))
		self.l_long_gone.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_long_gone.setObjectName(_fromUtf8("l_long_gone"))
		self.formLayout_2.setWidget(11, QtGui.QFormLayout.LabelRole, self.l_long_gone)

		self.w_long_gone = QtGui.QCheckBox(self.scrollAreaWidgetContents)
		self.w_long_gone.setText(_fromUtf8(""))
		self.w_long_gone.setObjectName(_fromUtf8("w_long_gone"))
		self.formLayout_2.setWidget(11, QtGui.QFormLayout.FieldRole, self.w_long_gone)

		self.l_assign_tasks = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.l_assign_tasks.setMinimumSize(QtCore.QSize(69, 0))
		self.l_assign_tasks.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_assign_tasks.setObjectName(_fromUtf8("l_assign_tasks"))
		self.formLayout_2.setWidget(12, QtGui.QFormLayout.LabelRole, self.l_assign_tasks)

		self.w_assign_tasks = QtGui.QCheckBox(self.scrollAreaWidgetContents)
		self.w_assign_tasks.setObjectName(_fromUtf8("w_assign_tasks"))
		self.formLayout_2.setWidget(12, QtGui.QFormLayout.FieldRole, self.w_assign_tasks)

		self.idLabel = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.idLabel.setEnabled(False)
		self.idLabel.setMinimumSize(QtCore.QSize(69, 0))
		self.idLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.idLabel.setObjectName(_fromUtf8("idLabel"))
		self.formLayout_2.setWidget(16, QtGui.QFormLayout.LabelRole, self.idLabel)

		self.w_id = QtGui.QLineEdit(self.scrollAreaWidgetContents)
		self.w_id.setReadOnly(True)
		self.w_id.setObjectName(_fromUtf8("w_id"))
		self.formLayout_2.setWidget(16, QtGui.QFormLayout.FieldRole, self.w_id)

		self.l_shortname = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.l_shortname.setMinimumSize(QtCore.QSize(69, 0))
		self.l_shortname.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_shortname.setObjectName(_fromUtf8("l_shortname"))
		self.formLayout_2.setWidget(4, QtGui.QFormLayout.LabelRole, self.l_shortname)

		self.w_shortname = LineEdit(self.scrollAreaWidgetContents)
		self.w_shortname.setObjectName(_fromUtf8("w_shortname"))
		self.formLayout_2.setWidget(4, QtGui.QFormLayout.FieldRole, self.w_shortname)

		self.l_employee_id = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.l_employee_id.setMinimumSize(QtCore.QSize(69, 0))
		self.l_employee_id.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_employee_id.setObjectName(_fromUtf8("l_employee_id"))
		self.formLayout_2.setWidget(13, QtGui.QFormLayout.LabelRole, self.l_employee_id)

		self.l_login = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.l_login.setMinimumSize(QtCore.QSize(69, 0))
		self.l_login.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_login.setObjectName(_fromUtf8("l_login"))
		self.formLayout_2.setWidget(14, QtGui.QFormLayout.LabelRole, self.l_login)

		self.w_login = LineEdit(self.scrollAreaWidgetContents)
		self.w_login.setObjectName(_fromUtf8("w_login"))
		self.formLayout_2.setWidget(14, QtGui.QFormLayout.FieldRole, self.w_login)

		self.l_name_os = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.l_name_os.setMinimumSize(QtCore.QSize(69, 0))
		self.l_name_os.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_name_os.setObjectName(_fromUtf8("l_name_os"))
		self.formLayout_2.setWidget(15, QtGui.QFormLayout.LabelRole, self.l_name_os)

		self.w_name_os = LineEdit(self.scrollAreaWidgetContents)
		self.w_name_os.setObjectName(_fromUtf8("w_name_os"))
		self.formLayout_2.setWidget(15, QtGui.QFormLayout.FieldRole, self.w_name_os)

		self.w_employee_id = QtGui.QSpinBox(self.scrollAreaWidgetContents)
		self.w_employee_id.setMaximum(9999999)
		self.w_employee_id.setObjectName(_fromUtf8("w_employee_id"))
		self.formLayout_2.setWidget(13, QtGui.QFormLayout.FieldRole, self.w_employee_id)

		self.displayNNameLabel = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.displayNNameLabel.setMinimumSize(QtCore.QSize(69, 0))
		self.displayNNameLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.displayNNameLabel.setObjectName(_fromUtf8("displayNNameLabel"))
		self.formLayout_2.setWidget(2, QtGui.QFormLayout.LabelRole, self.displayNNameLabel)

		self.w_name = LineEdit(self.scrollAreaWidgetContents)
		self.w_name.setObjectName(_fromUtf8("w_name"))
		self.formLayout_2.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_name)

		self.l_code = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.l_code.setMinimumSize(QtCore.QSize(69, 0))
		self.l_code.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_code.setObjectName(_fromUtf8("l_code"))
		self.formLayout_2.setWidget(3, QtGui.QFormLayout.LabelRole, self.l_code)

		self.w_code = LineEdit(self.scrollAreaWidgetContents)
		self.w_code.setObjectName(_fromUtf8("w_code"))
		self.formLayout_2.setWidget(3, QtGui.QFormLayout.FieldRole, self.w_code)
		self.verticalLayout.addLayout(self.formLayout_2)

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

		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_4.addItem(spacerItem1)
		self.horizontalLayout_6.addLayout(self.verticalLayout_4)

		self.w_info = AutoResizingTextEdit(self.scrollAreaWidgetContents)

		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.w_info.sizePolicy().hasHeightForWidth())
		self.w_info.setSizePolicy(sizePolicy)

		font = QtGui.QFont()
		font.setPointSize(8)
		font.setBold(False)
		font.setWeight(50)
		self.w_info.setFont(font)
		self.w_info.setTabChangesFocus(True)
		self.w_info.setObjectName(_fromUtf8("w_info"))
		self.horizontalLayout_6.addWidget(self.w_info)
		self.verticalLayout.addLayout(self.horizontalLayout_6)

		spacerItem2 = QtGui.QSpacerItem(20, 34, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem2)

		spacerItem3 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem3)

		spacerItem4 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem4)
		self.scrollArea.setWidget(self.scrollAreaWidgetContents)
		self.verticalLayout_12.addWidget(self.scrollArea)
		self.verticalLayout_3.addLayout(self.verticalLayout_12)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.titleLabel.setText(_translate("Form", "Larry the Animator", None))
		self.messageLabel.setText(_translate("Form", "Message", None))
		self.undoButton.setText(_translate("Form", "Undo", None))
		self.hideMessageButton.setText(_translate("Form", "x", None))
		self.xlb_3.setText(_translate("Form", "First Name", None))
		self.xlb_11.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.xlb_11.setText(_translate("Form", "Last Name", None))
		self.w_lastname.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.xlb_2.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.xlb_2.setText(_translate("Form", "Email", None))
		self.w_email.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.l_email_private.setText(_translate("Form", "Email Private", None))
		self.l_phone.setText(_translate("Form", "Phone", None))
		self.xlb_13.setText(_translate("Form", "Location", None))
		self.l_active.setText(_translate("Form", "Active", None))
		self.l_long_gone.setText(_translate("Form", "Long Gone", None))
		self.l_assign_tasks.setText(_translate("Form", "Assign Tasks", None))
		self.idLabel.setText(_translate("Form", "Database Id", None))
		self.l_shortname.setText(_translate("Form", "Shortname", None))
		self.l_employee_id.setText(_translate("Form", "Employee Id", None))
		self.l_login.setText(_translate("Form", "Computer\n"
"Login", None))
		self.l_name_os.setText(_translate("Form", "Computer\n"
"Username", None))
		self.displayNNameLabel.setText(_translate("Form", "Display Name", None))
		self.l_code.setText(_translate("Form", "Code", None))
		self.positionLabel_6.setText(_translate("Form", "Info", None))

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

