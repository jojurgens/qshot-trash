
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_Form(object):
	def setupUi(self, Form):
		Form.setObjectName(_fromUtf8("Form"))

		Form.resize(1040, 906)
		Form.setStyleSheet(_fromUtf8("font-size:250%"))
		self.verticalLayout_7 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_7.setObjectName(_fromUtf8("verticalLayout_7"))

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.gridCombo = GridSelectCombo(Form)
		self.gridCombo.setObjectName(_fromUtf8("gridCombo"))

		self.horizontalLayout.addWidget(self.gridCombo)
		spacerItem = QtGui.QSpacerItem(150, 20, QtGui.QSizePolicy.Maximum, QtGui.QSizePolicy.Minimum)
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
		self.label_length = QtGui.QLabel(Form)
		font = QtGui.QFont()
		font.setPointSize(12)
		self.label_length.setFont(font)
		self.label_length.setObjectName(_fromUtf8("label_length"))

		self.horizontalLayout.addWidget(self.label_length)
		self.verticalLayout_7.addLayout(self.horizontalLayout)
		self.scrollArea_3 = QtGui.QScrollArea(Form)
		self.scrollArea_3.setWidgetResizable(True)
		self.scrollArea_3.setObjectName(_fromUtf8("scrollArea_3"))

		self.scrollAreaWidgetContents_3 = QtGui.QWidget()
		self.scrollAreaWidgetContents_3.setGeometry(QtCore.QRect(0, 0, 1020, 845))
		self.scrollAreaWidgetContents_3.setObjectName(_fromUtf8("scrollAreaWidgetContents_3"))

		self.horizontalLayout_7 = QtGui.QHBoxLayout(self.scrollAreaWidgetContents_3)
		self.horizontalLayout_7.setObjectName(_fromUtf8("horizontalLayout_7"))

		self.scrollArea = QtGui.QScrollArea(self.scrollAreaWidgetContents_3)
		self.scrollArea.setMinimumSize(QtCore.QSize(765, 0))
		self.scrollArea.setMaximumSize(QtCore.QSize(838, 16777215))
		self.scrollArea.setFocusPolicy(QtCore.Qt.NoFocus)
		self.scrollArea.setFrameShape(QtGui.QFrame.NoFrame)
		self.scrollArea.setWidgetResizable(True)
		self.scrollArea.setObjectName(_fromUtf8("scrollArea"))

		self.scrollAreaWidgetContents = QtGui.QWidget()
		self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 765, 827))
		self.scrollAreaWidgetContents.setObjectName(_fromUtf8("scrollAreaWidgetContents"))

		self.verticalLayout_12 = QtGui.QVBoxLayout(self.scrollAreaWidgetContents)
		self.verticalLayout_12.setSpacing(0)
		self.verticalLayout_12.setMargin(0)
		self.verticalLayout_12.setObjectName(_fromUtf8("verticalLayout_12"))

		self.widget = QtGui.QWidget(self.scrollAreaWidgetContents)
		self.widget.setObjectName(_fromUtf8("widget"))

		self.verticalLayout_3 = QtGui.QVBoxLayout(self.widget)
		self.verticalLayout_3.setMargin(0)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.mainArea_frame = QtGui.QFrame(self.widget)
		self.mainArea_frame.setObjectName(_fromUtf8("mainArea_frame"))

		self.horizontalLayout_6 = QtGui.QHBoxLayout(self.mainArea_frame)
		self.horizontalLayout_6.setMargin(0)
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		self.webView = QtWebKit.QWebView(self.mainArea_frame)
		self.webView.setMinimumSize(QtCore.QSize(720, 510))
		self.webView.setMaximumSize(QtCore.QSize(720, 500))
		self.webView.setObjectName(_fromUtf8("webView"))

		self.horizontalLayout_6.addWidget(self.webView)
		self.thumbnailContainer = QtGui.QFrame(self.mainArea_frame)
		self.thumbnailContainer.setMinimumSize(QtCore.QSize(10, 0))
		self.thumbnailContainer.setFrameShape(QtGui.QFrame.StyledPanel)
		self.thumbnailContainer.setFrameShadow(QtGui.QFrame.Raised)
		self.thumbnailContainer.setObjectName(_fromUtf8("thumbnailContainer"))

		self.horizontalLayout_6.addWidget(self.thumbnailContainer)
		self.verticalLayout_3.addWidget(self.mainArea_frame)
		self.solan_demoFrame = QtGui.QFrame(self.widget)
		self.solan_demoFrame.setFrameShape(QtGui.QFrame.NoFrame)
		self.solan_demoFrame.setFrameShadow(QtGui.QFrame.Raised)
		self.solan_demoFrame.setObjectName(_fromUtf8("solan_demoFrame"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout(self.solan_demoFrame)
		self.horizontalLayout_2.setMargin(0)
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.label = QtGui.QLabel(self.solan_demoFrame)
		font = QtGui.QFont()
		font.setWeight(75)
		font.setBold(True)
		self.label.setFont(font)
		self.label.setObjectName(_fromUtf8("label"))

		self.verticalLayout.addWidget(self.label)
		self.tasksContainer = QtGui.QFrame(self.solan_demoFrame)
		self.tasksContainer.setMinimumSize(QtCore.QSize(200, 200))
		self.tasksContainer.setFrameShape(QtGui.QFrame.Box)
		self.tasksContainer.setFrameShadow(QtGui.QFrame.Raised)
		self.tasksContainer.setObjectName(_fromUtf8("tasksContainer"))

		self.verticalLayout.addWidget(self.tasksContainer)
		self.verticalLayout_2.addLayout(self.verticalLayout)
		spacerItem2 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem2)
		self.horizontalLayout_2.addLayout(self.verticalLayout_2)
		spacerItem3 = QtGui.QSpacerItem(534, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem3)
		self.verticalLayout_3.addWidget(self.solan_demoFrame)
		spacerItem4 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_3.addItem(spacerItem4)
		self.verticalLayout_12.addWidget(self.widget)
		self.scrollArea.setWidget(self.scrollAreaWidgetContents)
		self.horizontalLayout_7.addWidget(self.scrollArea)
		spacerItem5 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_7.addItem(spacerItem5)
		self.scrollArea_3.setWidget(self.scrollAreaWidgetContents_3)
		self.verticalLayout_7.addWidget(self.scrollArea_3)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(QtGui.QApplication.translate("Form", "Form", None, QtGui.QApplication.UnicodeUTF8))
		self.label_length.setText(QtGui.QApplication.translate("Form", "100 frames / 4.2 sec", None, QtGui.QApplication.UnicodeUTF8))
		self.label.setText(QtGui.QApplication.translate("Form", "Tasks", None, QtGui.QApplication.UnicodeUTF8))

from PyQt4 import QtWebKit
from qshot.qgrid.gridCombo import GridSelectCombo

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

