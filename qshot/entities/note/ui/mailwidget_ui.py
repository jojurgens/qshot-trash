
from qshot.qsix import unicode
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
		Form.resize(253, 145)

		self.verticalLayout = QtGui.QVBoxLayout(Form)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.label_email_to = QtGui.QLabel(Form)
		self.label_email_to.setMinimumSize(QtCore.QSize(55, 0))
		self.label_email_to.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.label_email_to.setObjectName(_fromUtf8("label_email_to"))
		self.verticalLayout.addWidget(self.label_email_to)

		self.email_recipients = SgTag_UserWidget(Form)
		self.email_recipients.setMinimumSize(QtCore.QSize(0, 47))
		self.email_recipients.setMaximumSize(QtCore.QSize(16777215, 47))
		self.email_recipients.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.email_recipients.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.email_recipients.setObjectName(_fromUtf8("email_recipients"))
		self.verticalLayout.addWidget(self.email_recipients)

		self.email_comment = QtGui.QLineEdit(Form)
		self.email_comment.setMaxLength(80)
		self.email_comment.setObjectName(_fromUtf8("email_comment"))
		self.verticalLayout.addWidget(self.email_comment)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		spacerItem = QtGui.QSpacerItem(266, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)

		self.spinnerWidget = Busy_Indicator_Widget(Form)
		self.spinnerWidget.setMinimumSize(QtCore.QSize(20, 20))
		self.spinnerWidget.setMaximumSize(QtCore.QSize(20, 20))
		self.spinnerWidget.setObjectName(_fromUtf8("spinnerWidget"))
		self.horizontalLayout.addWidget(self.spinnerWidget)

		self.button_cancel_mail = QtGui.QPushButton(Form)
		self.button_cancel_mail.setMinimumSize(QtCore.QSize(69, 0))
		self.button_cancel_mail.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: gray;\n"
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
		self.button_cancel_mail.setObjectName(_fromUtf8("button_cancel_mail"))
		self.horizontalLayout.addWidget(self.button_cancel_mail)

		self.button_send_mail = QtGui.QPushButton(Form)
		self.button_send_mail.setMinimumSize(QtCore.QSize(69, 27))
		self.button_send_mail.setMaximumSize(QtCore.QSize(16777215, 27))
		self.button_send_mail.setStyleSheet(_fromUtf8("QPushButton {\n"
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

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8(":/misc/mail")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_send_mail.setIcon(icon)
		self.button_send_mail.setObjectName(_fromUtf8("button_send_mail"))
		self.horizontalLayout.addWidget(self.button_send_mail)
		self.verticalLayout.addLayout(self.horizontalLayout)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.label_email_to.setText(_translate("Form", "To:", None))
		self.email_comment.setPlaceholderText(_translate("Form", "Short Comment", None))
		self.button_cancel_mail.setText(_translate("Form", "Cancel", None))
		self.button_send_mail.setText(_translate("Form", "Send", None))

from qshot.gui.widgets.userWidgets import SgTag_UserWidget
from qshot.qt.widgets.busySpinner import Busy_Indicator_Widget
import qshot.ui.icons.qrc

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

