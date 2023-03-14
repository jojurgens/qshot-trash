from __future__ import absolute_import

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
		Form.resize(587, 685)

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
		self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 565, 606))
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

		self.nameLabel = QtGui.QLabel(self.groupBox)
		self.nameLabel.setMinimumSize(QtCore.QSize(75, 0))
		self.nameLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.nameLabel.setObjectName(_fromUtf8("nameLabel"))
		self.formLayout_2.setWidget(0, QtGui.QFormLayout.LabelRole, self.nameLabel)

		self.w_project_name = QtGui.QLineEdit(self.groupBox)
		self.w_project_name.setObjectName(_fromUtf8("w_project_name"))
		self.formLayout_2.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_project_name)

		self.xlb_11 = QtGui.QLabel(self.groupBox)
		self.xlb_11.setMinimumSize(QtCore.QSize(75, 0))
		self.xlb_11.setMaximumSize(QtCore.QSize(75, 16777215))
		self.xlb_11.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_11.setObjectName(_fromUtf8("xlb_11"))
		self.formLayout_2.setWidget(1, QtGui.QFormLayout.LabelRole, self.xlb_11)

		self.w_username = LineEdit(self.groupBox)
		self.w_username.setObjectName(_fromUtf8("w_username"))
		self.formLayout_2.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_username)

		self.displayNNameLabel = QtGui.QLabel(self.groupBox)
		self.displayNNameLabel.setMinimumSize(QtCore.QSize(75, 0))
		self.displayNNameLabel.setMaximumSize(QtCore.QSize(75, 16777215))
		self.displayNNameLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.displayNNameLabel.setObjectName(_fromUtf8("displayNNameLabel"))
		self.formLayout_2.setWidget(2, QtGui.QFormLayout.LabelRole, self.displayNNameLabel)

		self.w_activity_label = LineEdit(self.groupBox)
		self.w_activity_label.setObjectName(_fromUtf8("w_activity_label"))
		self.formLayout_2.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_activity_label)

		self.l_code = QtGui.QLabel(self.groupBox)
		self.l_code.setMinimumSize(QtCore.QSize(75, 0))
		self.l_code.setMaximumSize(QtCore.QSize(75, 16777215))
		self.l_code.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_code.setObjectName(_fromUtf8("l_code"))
		self.formLayout_2.setWidget(3, QtGui.QFormLayout.LabelRole, self.l_code)

		self.w_category_label = LineEdit(self.groupBox)
		self.w_category_label.setObjectName(_fromUtf8("w_category_label"))
		self.formLayout_2.setWidget(3, QtGui.QFormLayout.FieldRole, self.w_category_label)
		self.verticalLayout_8.addLayout(self.formLayout_2)

		self.groupBox_2 = QtGui.QGroupBox(self.groupBox)
		self.groupBox_2.setMinimumSize(QtCore.QSize(0, 67))
		self.groupBox_2.setObjectName(_fromUtf8("groupBox_2"))

		self.daysLayout = QtGui.QVBoxLayout(self.groupBox_2)
		self.daysLayout.setObjectName(_fromUtf8("daysLayout"))
		self.verticalLayout_8.addWidget(self.groupBox_2)
		self.verticalLayout_9.addWidget(self.groupBox)
		self.scrollArea.setWidget(self.scrollAreaWidgetContents)
		self.verticalLayout_12.addWidget(self.scrollArea)
		self.verticalLayout_3.addLayout(self.verticalLayout_12)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)
		Form.setTabOrder(self.w_username, self.w_activity_label)
		Form.setTabOrder(self.w_activity_label, self.w_category_label)
		Form.setTabOrder(self.w_category_label, self.scrollArea)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.titleLabel.setText(_translate("Form", "Qa Hours", None))
		self.messageLabel.setText(_translate("Form", "Message", None))
		self.undoButton.setText(_translate("Form", "Undo", None))
		self.hideMessageButton.setText(_translate("Form", "x", None))
		self.groupBox.setTitle(_translate("Form", "Main", None))
		self.nameLabel.setText(_translate("Form", "Project", None))
		self.xlb_11.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.xlb_11.setText(_translate("Form", "User", None))
		self.w_username.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.displayNNameLabel.setText(_translate("Form", "Activity", None))
		self.l_code.setText(_translate("Form", "Category", None))
		self.groupBox_2.setTitle(_translate("Form", "Days", None))

from qshot.gui.form.form_widgets import LineEdit

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

