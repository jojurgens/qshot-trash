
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

class Ui_Dialog(object):

	def __getitem__(self, key):
		return self.__dict__[key]

	def setupUi(self, Dialog):
		Dialog.setObjectName(_fromUtf8("Dialog"))
		Dialog.resize(292, 314)

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("C:/qvisten_pipeline/qshot/icons/shotgun/status/icon_rej.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		Dialog.setWindowIcon(icon)

		self.verticalLayout = QtGui.QVBoxLayout(Dialog)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.title = QtGui.QLabel(Dialog)

		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Segoe UI"))
		font.setPointSize(11)
		font.setBold(True)
		font.setWeight(75)
		self.title.setFont(font)
		self.title.setAlignment(QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft)
		self.title.setObjectName(_fromUtf8("title"))
		self.verticalLayout.addWidget(self.title)

		self.label_entity_code = QtGui.QLabel(Dialog)

		font = QtGui.QFont()
		font.setPointSize(10)
		self.label_entity_code.setFont(font)
		self.label_entity_code.setObjectName(_fromUtf8("label_entity_code"))
		self.verticalLayout.addWidget(self.label_entity_code)

		self.label = QtGui.QLabel(Dialog)
		self.label.setStyleSheet(_fromUtf8("color:grey"))
		self.label.setObjectName(_fromUtf8("label"))
		self.verticalLayout.addWidget(self.label)

		self.f_subject = QtGui.QLineEdit(Dialog)
		self.f_subject.setObjectName(_fromUtf8("f_subject"))
		self.verticalLayout.addWidget(self.f_subject)

		self.f_content = QtGui.QPlainTextEdit(Dialog)
		self.f_content.setObjectName(_fromUtf8("f_content"))
		self.verticalLayout.addWidget(self.f_content)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.type_todo = QtGui.QRadioButton(Dialog)
		self.type_todo.setMinimumSize(QtCore.QSize(0, 0))
		self.type_todo.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.type_todo.setFocusPolicy(QtCore.Qt.NoFocus)

		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8(":/note/todo")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.type_todo.setIcon(icon1)
		self.type_todo.setChecked(False)
		self.type_todo.setObjectName(_fromUtf8("type_todo"))
		self.horizontalLayout.addWidget(self.type_todo)

		self.type_sticky = QtGui.QRadioButton(Dialog)
		self.type_sticky.setMinimumSize(QtCore.QSize(0, 0))
		self.type_sticky.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.type_sticky.setFocusPolicy(QtCore.Qt.NoFocus)

		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(_fromUtf8(":/note/sticky")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.type_sticky.setIcon(icon2)
		self.type_sticky.setObjectName(_fromUtf8("type_sticky"))
		self.horizontalLayout.addWidget(self.type_sticky)

		self.type_info = QtGui.QRadioButton(Dialog)
		self.type_info.setMinimumSize(QtCore.QSize(0, 0))
		self.type_info.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.type_info.setFocusPolicy(QtCore.Qt.NoFocus)

		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(_fromUtf8(":/note/info")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.type_info.setIcon(icon3)
		self.type_info.setChecked(True)
		self.type_info.setObjectName(_fromUtf8("type_info"))
		self.horizontalLayout.addWidget(self.type_info)
		self.verticalLayout.addLayout(self.horizontalLayout)

		self.buttonBox = QtGui.QDialogButtonBox(Dialog)
		self.buttonBox.setOrientation(QtCore.Qt.Horizontal)
		self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel|QtGui.QDialogButtonBox.Ok)
		self.buttonBox.setObjectName(_fromUtf8("buttonBox"))
		self.verticalLayout.addWidget(self.buttonBox)

		self.retranslateUi(Dialog)
		QtCore.QObject.connect(self.buttonBox, QtCore.SIGNAL(_fromUtf8("accepted()")), Dialog.accept)
		QtCore.QObject.connect(self.buttonBox, QtCore.SIGNAL(_fromUtf8("rejected()")), Dialog.reject)
		QtCore.QMetaObject.connectSlotsByName(Dialog)

	def retranslateUi(self, Dialog):
		Dialog.setWindowTitle(_translate("Dialog", "Dialog", None))
		self.title.setText(_translate("Dialog", "Create Task Status Note", None))
		self.label_entity_code.setText(_translate("Dialog", "q001.0_s001.0 render", None))
		self.label.setText(_translate("Dialog", "Please write a quick explanation of why this task \n"
									  "was set to TechCheck, Rejected or Stopped.", None))
		self.f_subject.setText(_translate("Dialog", "Rejected", None))
		self.f_subject.setPlaceholderText(_translate("Dialog", "Subject", None))
		self.type_todo.setText(_translate("Dialog", "To Do", None))
		self.type_sticky.setText(_translate("Dialog", "Sticky", None))
		self.type_info.setText(_translate("Dialog", "Comment", None))

import qshot.ui.icons.qrc

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Dialog = QtGui.QDialog()

	ui = Ui_Dialog()
	ui.setupUi(Dialog)
	Dialog.show()
	sys.exit(app.exec_())

