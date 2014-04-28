
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_Form(object):
	def setupUi(self, Form):
		Form.setObjectName(_fromUtf8("Form"))

		Form.resize(998, 715)
		self.horizontalLayout_4 = QtGui.QHBoxLayout(Form)
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.frame_2 = QtGui.QFrame(Form)
		self.frame_2.setMaximumSize(QtCore.QSize(300, 16777215))
		self.frame_2.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame_2.setFrameShadow(QtGui.QFrame.Raised)
		self.frame_2.setObjectName(_fromUtf8("frame_2"))

		self.verticalLayout = QtGui.QVBoxLayout(self.frame_2)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem)
		self.title_label = QtGui.QLabel(self.frame_2)
		font = QtGui.QFont()
		font.setPointSize(12)
		font.setWeight(75)
		font.setBold(True)
		self.title_label.setFont(font)
		self.title_label.setObjectName(_fromUtf8("title_label"))

		self.horizontalLayout_2.addWidget(self.title_label)
		spacerItem1 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem1)
		self.verticalLayout.addLayout(self.horizontalLayout_2)
		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.thumbnail_placeholder = QtGui.QPushButton(self.frame_2)
		self.thumbnail_placeholder.setMaximumSize(QtCore.QSize(290, 163))
		self.thumbnail_placeholder.setText(_fromUtf8(""))
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../../../../../../../qshot_storage/placeholders/drop_image_290.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.thumbnail_placeholder.setIcon(icon)
		self.thumbnail_placeholder.setIconSize(QtCore.QSize(290, 163))
		self.thumbnail_placeholder.setFlat(True)
		self.thumbnail_placeholder.setObjectName(_fromUtf8("thumbnail_placeholder"))

		self.horizontalLayout_3.addWidget(self.thumbnail_placeholder)
		self.verticalLayout.addLayout(self.horizontalLayout_3)
		self.label = QtGui.QLabel(self.frame_2)
		self.label.setObjectName(_fromUtf8("label"))

		self.verticalLayout.addWidget(self.label)
		spacerItem2 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem2)
		self.horizontalLayout_4.addWidget(self.frame_2)
		self.tabWidget = QtGui.QTabWidget(Form)
		self.tabWidget.setObjectName(_fromUtf8("tabWidget"))

		self.tab_3 = QtGui.QWidget()
		self.tab_3.setObjectName(_fromUtf8("tab_3"))

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.tab_3)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.tabWidget.addTab(self.tab_3, _fromUtf8(""))
		self.horizontalLayout_4.addWidget(self.tabWidget)

		self.retranslateUi(Form)
		self.tabWidget.setCurrentIndex(0)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(QtGui.QApplication.translate("Form", "Form", None, QtGui.QApplication.UnicodeUTF8))
		self.title_label.setText(QtGui.QApplication.translate("Form", "projectname", None, QtGui.QApplication.UnicodeUTF8))
		self.label.setText(QtGui.QApplication.translate("Form", "<b>Client:</b>Skabb\n"
"<b>Fisk:</b>Pung\n"
"", None, QtGui.QApplication.UnicodeUTF8))
		self.tabWidget.setTabText(self.tabWidget.indexOf(self.tab_3), QtGui.QApplication.translate("Form", "Gallery", None, QtGui.QApplication.UnicodeUTF8))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

