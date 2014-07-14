
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_Form(object):
	def setupUi(self, Form):
		Form.setObjectName(_fromUtf8("Form"))

		Form.resize(1196, 672)
		self.verticalLayout_3 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_3.setContentsMargins(0, 0, 0, -1)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.webView = QtWebKit.QWebView(Form)
		self.webView.setMaximumSize(QtCore.QSize(16777215, 222))
		self.webView.setUrl(QtCore.QUrl(_fromUtf8("file:///C:/Users/joju/SkyDrive/pipeline/qscripts/qscripts_jj2/qscripts/packages/qshot/qshot_2_0/qshot/entities/project/page/ui/jQuery-Ez-Background-Resize/index.html")))
		self.webView.setObjectName(_fromUtf8("webView"))

		self.verticalLayout_3.addWidget(self.webView)
		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem)
		self.button_change_picture = QtGui.QPushButton(Form)
		self.button_change_picture.setStyleSheet(_fromUtf8("color: rgb(141, 141, 141);"))
		self.button_change_picture.setFlat(True)
		self.button_change_picture.setObjectName(_fromUtf8("button_change_picture"))

		self.horizontalLayout_2.addWidget(self.button_change_picture)
		self.pushButton = QtGui.QPushButton(Form)
		self.pushButton.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"	font-weight: bold;\n"
"    background: #4479BA;\n"
"	color: white;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: orange;\n"
"	color: black;\n"
" }"))
		self.pushButton.setObjectName(_fromUtf8("pushButton"))

		self.horizontalLayout_2.addWidget(self.pushButton)
		spacerItem1 = QtGui.QSpacerItem(10, 20, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem1)
		self.verticalLayout_3.addLayout(self.horizontalLayout_2)
		spacerItem2 = QtGui.QSpacerItem(20, 20, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.verticalLayout_3.addItem(spacerItem2)
		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.frame_2 = QtGui.QFrame(Form)
		self.frame_2.setMaximumSize(QtCore.QSize(300, 16777215))
		self.frame_2.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame_2.setFrameShadow(QtGui.QFrame.Raised)
		self.frame_2.setObjectName(_fromUtf8("frame_2"))

		self.verticalLayout = QtGui.QVBoxLayout(self.frame_2)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.verticalLayout_4 = QtGui.QVBoxLayout()
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		spacerItem3 = QtGui.QSpacerItem(20, 1, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.verticalLayout_4.addItem(spacerItem3)
		self.label = QtGui.QLabel(self.frame_2)
		font = QtGui.QFont()
		font.setPointSize(10)
		self.label.setFont(font)
		self.label.setObjectName(_fromUtf8("label"))

		self.verticalLayout_4.addWidget(self.label)
		self.verticalLayout.addLayout(self.verticalLayout_4)
		spacerItem4 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem4)
		self.horizontalLayout.addWidget(self.frame_2)
		self.tabWidget = QtGui.QTabWidget(Form)
		self.tabWidget.setObjectName(_fromUtf8("tabWidget"))

		self.tab_3 = QtGui.QWidget()
		self.tab_3.setObjectName(_fromUtf8("tab_3"))

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.tab_3)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.tabWidget.addTab(self.tab_3, _fromUtf8(""))
		self.horizontalLayout.addWidget(self.tabWidget)
		self.verticalLayout_3.addLayout(self.horizontalLayout)

		self.retranslateUi(Form)
		self.tabWidget.setCurrentIndex(0)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(QtGui.QApplication.translate("Form", "Form", None, QtGui.QApplication.UnicodeUTF8))
		self.button_change_picture.setText(QtGui.QApplication.translate("Form", "Change Picture", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton.setText(QtGui.QApplication.translate("Form", "Open Project Folder", None, QtGui.QApplication.UnicodeUTF8))
		self.label.setText(QtGui.QApplication.translate("Form", "<b>Client:</b>Skabb\n"
"<b>Fisk:</b>Pung\n"
"", None, QtGui.QApplication.UnicodeUTF8))
		self.tabWidget.setTabText(self.tabWidget.indexOf(self.tab_3), QtGui.QApplication.translate("Form", "Project Gallery", None, QtGui.QApplication.UnicodeUTF8))

from qshot.qt import QtWebKit

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

