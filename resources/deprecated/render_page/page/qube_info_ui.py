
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

		Form.resize(305, 791)
		self.verticalLayout_4 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_4.setMargin(0)
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.mainLayout = QtGui.QVBoxLayout()
		self.mainLayout.setObjectName(_fromUtf8("mainLayout"))

		self.groupBox = QtGui.QGroupBox(Form)
		self.groupBox.setMinimumSize(QtCore.QSize(0, 180))
		self.groupBox.setMaximumSize(QtCore.QSize(16777215, 173))
		self.groupBox.setTitle(_fromUtf8(""))
		self.groupBox.setObjectName(_fromUtf8("groupBox"))

		self.verticalLayout_3 = QtGui.QVBoxLayout(self.groupBox)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.label = QtGui.QLabel(self.groupBox)
		self.label.setObjectName(_fromUtf8("label"))

		self.verticalLayout_3.addWidget(self.label)
		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.w_source = QtGui.QPlainTextEdit(self.groupBox)
		self.w_source.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.w_source.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.w_source.setReadOnly(True)
		self.w_source.setObjectName(_fromUtf8("w_source"))

		self.horizontalLayout.addWidget(self.w_source)
		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		spacerItem = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem)
		self.b_open_source = QtGui.QPushButton(self.groupBox)
		self.b_open_source.setText(_fromUtf8(""))
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("../../icons/fileicons/folders/folder_grey.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.b_open_source.setIcon(icon)
		self.b_open_source.setFlat(True)
		self.b_open_source.setObjectName(_fromUtf8("b_open_source"))

		self.verticalLayout.addWidget(self.b_open_source)
		self.horizontalLayout.addLayout(self.verticalLayout)
		self.verticalLayout_3.addLayout(self.horizontalLayout)
		self.label_2 = QtGui.QLabel(self.groupBox)
		self.label_2.setObjectName(_fromUtf8("label_2"))

		self.verticalLayout_3.addWidget(self.label_2)
		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.w_dest = QtGui.QPlainTextEdit(self.groupBox)
		self.w_dest.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.w_dest.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.w_dest.setReadOnly(True)
		self.w_dest.setObjectName(_fromUtf8("w_dest"))

		self.horizontalLayout_2.addWidget(self.w_dest)
		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem1)
		self.b_open_dest = QtGui.QPushButton(self.groupBox)
		self.b_open_dest.setText(_fromUtf8(""))
		self.b_open_dest.setIcon(icon)
		self.b_open_dest.setFlat(True)
		self.b_open_dest.setObjectName(_fromUtf8("b_open_dest"))

		self.verticalLayout_2.addWidget(self.b_open_dest)
		self.horizontalLayout_2.addLayout(self.verticalLayout_2)
		self.verticalLayout_3.addLayout(self.horizontalLayout_2)
		self.mainLayout.addWidget(self.groupBox)
		self.verticalLayout_4.addLayout(self.mainLayout)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.label.setText(_translate("Form", "Source:", None))
		self.w_source.setPlainText(_translate("Form", "\\\\qfile01.qvisten.no\\feature\\kutoppen\\output\\render\\q059.0\\shots\\q059.0_s010.0\\main-v002\\q059.0_s010.0-main-v002-AOVS.3202.exr", None))
		self.label_2.setText(_translate("Form", "Output:", None))
		self.w_dest.setPlainText(_translate("Form", "\\\\qfile01.qvisten.no\\feature\\kutoppen\\output\\render\\q059.0\\shots\\q059.0_s010.0\\main-v002\\q059.0_s010.0-main-v002-AOVS.3202.exr", None))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

