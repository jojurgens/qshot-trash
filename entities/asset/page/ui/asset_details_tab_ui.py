
from qshot.qt import QtCore, QtGui, QtWebKit
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_Form(object):
	def setupUi(self, Form):
		Form.setObjectName(_fromUtf8("Form"))

		Form.resize(1331, 914)
		self.verticalLayout_8 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_8.setObjectName(_fromUtf8("verticalLayout_8"))

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.gridCombo = GridSelectCombo(Form)
		self.gridCombo.setObjectName(_fromUtf8("gridCombo"))

		self.horizontalLayout.addWidget(self.gridCombo)
		spacerItem = QtGui.QSpacerItem(200, 20, QtGui.QSizePolicy.Maximum, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)
		self.f_code = QtGui.QLabel(Form)
		self.f_code.setMinimumSize(QtCore.QSize(0, 29))
		font = QtGui.QFont()
		font.setPointSize(20)
		font.setWeight(75)
		font.setBold(True)
		self.f_code.setFont(font)
		self.f_code.setText(_fromUtf8(""))
		self.f_code.setObjectName(_fromUtf8("f_code"))

		self.horizontalLayout.addWidget(self.f_code)
		spacerItem1 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem1)
		self.verticalLayout_8.addLayout(self.horizontalLayout)
		self.scrollArea = QtGui.QScrollArea(Form)
		self.scrollArea.setEnabled(True)
		self.scrollArea.setFrameShape(QtGui.QFrame.NoFrame)
		self.scrollArea.setWidgetResizable(True)
		self.scrollArea.setObjectName(_fromUtf8("scrollArea"))

		self.scrollAreaWidgetContents = QtGui.QWidget()
		self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 1313, 855))
		self.scrollAreaWidgetContents.setObjectName(_fromUtf8("scrollAreaWidgetContents"))

		self.verticalLayout = QtGui.QVBoxLayout(self.scrollAreaWidgetContents)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.webView = QtWebKit.QWebView(self.scrollAreaWidgetContents)
		self.webView.setMinimumSize(QtCore.QSize(600, 400))
		self.webView.setMaximumSize(QtCore.QSize(600, 400))
		self.webView.setUrl(QtCore.QUrl(_fromUtf8("file:///C:/Users/joju/SkyDrive/pipeline/qscripts/qscripts_jj2/qscripts/packages/qshot/qshot_2_0/qshot/entities/asset/page/ui/index.html")))
		self.webView.setObjectName(_fromUtf8("webView"))

		self.horizontalLayout_3.addWidget(self.webView)
		self.line = QtGui.QFrame(self.scrollAreaWidgetContents)
		self.line.setFrameShape(QtGui.QFrame.VLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))

		self.horizontalLayout_3.addWidget(self.line)
		self.thumbnailContainer = QtGui.QFrame(self.scrollAreaWidgetContents)
		self.thumbnailContainer.setFrameShape(QtGui.QFrame.StyledPanel)
		self.thumbnailContainer.setFrameShadow(QtGui.QFrame.Raised)
		self.thumbnailContainer.setObjectName(_fromUtf8("thumbnailContainer"))

		self.horizontalLayout_3.addWidget(self.thumbnailContainer)
		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.typeLabel = QtGui.QLabel(self.scrollAreaWidgetContents)
		self.typeLabel.setObjectName(_fromUtf8("typeLabel"))

		self.horizontalLayout_2.addWidget(self.typeLabel)
		self.f_type = QtGui.QComboBox(self.scrollAreaWidgetContents)
		self.f_type.setObjectName(_fromUtf8("f_type"))

		self.f_type.addItem(_fromUtf8(""))
		self.f_type.setItemText(0, _fromUtf8(""))
		self.f_type.addItem(_fromUtf8(""))
		self.f_type.addItem(_fromUtf8(""))
		self.f_type.addItem(_fromUtf8(""))
		self.f_type.addItem(_fromUtf8(""))
		self.f_type.addItem(_fromUtf8(""))
		self.horizontalLayout_2.addWidget(self.f_type)
		self.verticalLayout_2.addLayout(self.horizontalLayout_2)
		self.f_description = QtGui.QPlainTextEdit(self.scrollAreaWidgetContents)
		self.f_description.setObjectName(_fromUtf8("f_description"))

		self.verticalLayout_2.addWidget(self.f_description)
		spacerItem2 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem2)
		self.line_3 = QtGui.QFrame(self.scrollAreaWidgetContents)
		self.line_3.setFrameShape(QtGui.QFrame.HLine)
		self.line_3.setFrameShadow(QtGui.QFrame.Sunken)
		self.line_3.setObjectName(_fromUtf8("line_3"))

		self.verticalLayout_2.addWidget(self.line_3)
		self.label = QtGui.QLabel(self.scrollAreaWidgetContents)
		font = QtGui.QFont()
		font.setWeight(75)
		font.setBold(True)
		self.label.setFont(font)
		self.label.setObjectName(_fromUtf8("label"))

		self.verticalLayout_2.addWidget(self.label)
		self.tasksContainer = QtGui.QFrame(self.scrollAreaWidgetContents)
		self.tasksContainer.setMinimumSize(QtCore.QSize(0, 50))
		self.tasksContainer.setFrameShape(QtGui.QFrame.Box)
		self.tasksContainer.setFrameShadow(QtGui.QFrame.Raised)
		self.tasksContainer.setObjectName(_fromUtf8("tasksContainer"))

		self.verticalLayout_2.addWidget(self.tasksContainer)
		self.horizontalLayout_3.addLayout(self.verticalLayout_2)
		spacerItem3 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_3.addItem(spacerItem3)
		self.verticalLayout.addLayout(self.horizontalLayout_3)
		spacerItem4 = QtGui.QSpacerItem(20, 409, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem4)
		self.task_widget = QtGui.QWidget(self.scrollAreaWidgetContents)
		self.task_widget.setObjectName(_fromUtf8("task_widget"))

		self.verticalLayout_3 = QtGui.QVBoxLayout(self.task_widget)
		self.verticalLayout_3.setMargin(0)
		self.verticalLayout_3.setMargin(0)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.verticalLayout.addWidget(self.task_widget)
		self.scrollArea.setWidget(self.scrollAreaWidgetContents)
		self.verticalLayout_8.addWidget(self.scrollArea)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):

		self.webView.settings().setAttribute(QtWebKit.QWebSettings.PluginsEnabled, True)
		self.webView.page().mainFrame().setScrollBarPolicy(QtCore.Qt.Vertical, QtCore.Qt.ScrollBarAlwaysOff)
		self.webView.page().mainFrame().setScrollBarPolicy(QtCore.Qt.Horizontal, QtCore.Qt.ScrollBarAlwaysOff)
		self.webView.setMinimumSize(QtCore.QSize(615, 400))


		Form.setWindowTitle(QtGui.QApplication.translate("Form", "Form", None, QtGui.QApplication.UnicodeUTF8))
		self.typeLabel.setText(QtGui.QApplication.translate("Form", "Type", None, QtGui.QApplication.UnicodeUTF8))
		self.f_type.setItemText(1, QtGui.QApplication.translate("Form", "Char", None, QtGui.QApplication.UnicodeUTF8))
		self.f_type.setItemText(2, QtGui.QApplication.translate("Form", "Prop", None, QtGui.QApplication.UnicodeUTF8))
		self.f_type.setItemText(3, QtGui.QApplication.translate("Form", "Vehicle", None, QtGui.QApplication.UnicodeUTF8))
		self.f_type.setItemText(4, QtGui.QApplication.translate("Form", "Set", None, QtGui.QApplication.UnicodeUTF8))
		self.f_type.setItemText(5, QtGui.QApplication.translate("Form", "SetProp", None, QtGui.QApplication.UnicodeUTF8))
		self.label.setText(QtGui.QApplication.translate("Form", "Tasks", None, QtGui.QApplication.UnicodeUTF8))

from qshot.qgrid.gridCombo import GridSelectCombo

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

