
from qshot.qsix import unicode
from qshot import PACKAGE_ROOT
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
		Form.resize(999, 955)

		palette = QtGui.QPalette()

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(66, 66, 66))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(99, 99, 99))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(82, 82, 82))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Midlight, brush)

		brush = QtGui.QBrush(QtGui.QColor(33, 33, 33))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(44, 44, 44))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Mid, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.BrightText, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(66, 66, 66))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Shadow, brush)

		brush = QtGui.QBrush(QtGui.QColor(33, 33, 33))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.AlternateBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ToolTipBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ToolTipText, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(66, 66, 66))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(99, 99, 99))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(82, 82, 82))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Midlight, brush)

		brush = QtGui.QBrush(QtGui.QColor(33, 33, 33))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(44, 44, 44))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Mid, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.BrightText, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(66, 66, 66))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Shadow, brush)

		brush = QtGui.QBrush(QtGui.QColor(33, 33, 33))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.AlternateBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ToolTipBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ToolTipText, brush)

		brush = QtGui.QBrush(QtGui.QColor(33, 33, 33))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.WindowText, brush)

		brush = QtGui.QBrush(QtGui.QColor(66, 66, 66))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Button, brush)

		brush = QtGui.QBrush(QtGui.QColor(99, 99, 99))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Light, brush)

		brush = QtGui.QBrush(QtGui.QColor(82, 82, 82))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Midlight, brush)

		brush = QtGui.QBrush(QtGui.QColor(33, 33, 33))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Dark, brush)

		brush = QtGui.QBrush(QtGui.QColor(44, 44, 44))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Mid, brush)

		brush = QtGui.QBrush(QtGui.QColor(33, 33, 33))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Text, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.BrightText, brush)

		brush = QtGui.QBrush(QtGui.QColor(33, 33, 33))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ButtonText, brush)

		brush = QtGui.QBrush(QtGui.QColor(66, 66, 66))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(66, 66, 66))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Window, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Shadow, brush)

		brush = QtGui.QBrush(QtGui.QColor(66, 66, 66))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.AlternateBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ToolTipBase, brush)

		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ToolTipText, brush)
		Form.setPalette(palette)

		self.verticalLayout = QtGui.QVBoxLayout(Form)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.headerWidget = QtGui.QWidget(Form)

		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Preferred, QtGui.QSizePolicy.Preferred)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.headerWidget.sizePolicy().hasHeightForWidth())
		self.headerWidget.setSizePolicy(sizePolicy)
		self.headerWidget.setMaximumSize(QtCore.QSize(16777215, 120))
		self.headerWidget.setStyleSheet(_fromUtf8(""))
		self.headerWidget.setObjectName(_fromUtf8("headerWidget"))

		self.horizontalLayout = QtGui.QHBoxLayout(self.headerWidget)
		self.horizontalLayout.setContentsMargins(-1, 0, -1, 0)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.scrollArea = QtGui.QScrollArea(self.headerWidget)
		self.scrollArea.setFrameShape(QtGui.QFrame.NoFrame)
		self.scrollArea.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.scrollArea.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.scrollArea.setWidgetResizable(True)
		self.scrollArea.setObjectName(_fromUtf8("scrollArea"))

		self.scrollAreaWidgetContents_2 = QtGui.QWidget()
		self.scrollAreaWidgetContents_2.setGeometry(QtCore.QRect(0, 0, 855, 129))
		self.scrollAreaWidgetContents_2.setObjectName(_fromUtf8("scrollAreaWidgetContents_2"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout(self.scrollAreaWidgetContents_2)
		self.horizontalLayout_2.setMargin(0)
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.verticalLayout_5 = QtGui.QVBoxLayout()
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.pushButton_2 = QtGui.QPushButton(self.scrollAreaWidgetContents_2)
		self.pushButton_2.setMinimumSize(QtCore.QSize(83, 92))
		self.pushButton_2.setText(_fromUtf8(""))

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("S:/pipeline/qshot_storage2/misc/stuff/tom.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.pushButton_2.setIcon(icon)
		self.pushButton_2.setIconSize(QtCore.QSize(75, 98))
		self.pushButton_2.setFlat(True)
		self.pushButton_2.setObjectName(_fromUtf8("pushButton_2"))
		self.verticalLayout_5.addWidget(self.pushButton_2)

		self.userBUtton = SelectUserButton(self.scrollAreaWidgetContents_2)
		self.userBUtton.setMinimumSize(QtCore.QSize(60, 0))
		self.userBUtton.setText(_fromUtf8(""))
		self.userBUtton.setObjectName(_fromUtf8("userBUtton"))
		self.verticalLayout_5.addWidget(self.userBUtton)

		spacerItem = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_5.addItem(spacerItem)
		self.horizontalLayout_2.addLayout(self.verticalLayout_5)

		self.taskStatsLayout = QtGui.QHBoxLayout()
		self.taskStatsLayout.setObjectName(_fromUtf8("taskStatsLayout"))
		self.horizontalLayout_2.addLayout(self.taskStatsLayout)

		self.noteStatsLayout = QtGui.QVBoxLayout()
		self.noteStatsLayout.setObjectName(_fromUtf8("noteStatsLayout"))
		self.horizontalLayout_2.addLayout(self.noteStatsLayout)

		spacerItem1 = QtGui.QSpacerItem(429, 17, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem1)
		self.scrollArea.setWidget(self.scrollAreaWidgetContents_2)
		self.horizontalLayout.addWidget(self.scrollArea)

		self.verticalLayout_3 = QtGui.QVBoxLayout()
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.pushButton = QtGui.QPushButton(self.headerWidget)
		self.pushButton.setMaximumSize(QtCore.QSize(100, 100))
		self.pushButton.setText(_fromUtf8(""))

		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(_fromUtf8("S:/pipeline/qshot_storage2/misc/animal/cute-cat-images-download-7.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.pushButton.setIcon(icon1)
		self.pushButton.setIconSize(QtCore.QSize(100, 100))
		self.pushButton.setFlat(True)
		self.pushButton.setObjectName(_fromUtf8("pushButton"))
		self.verticalLayout_3.addWidget(self.pushButton)

		self.label = QtGui.QLabel(self.headerWidget)
		self.label.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label.setObjectName(_fromUtf8("label"))
		self.verticalLayout_3.addWidget(self.label)
		self.horizontalLayout.addLayout(self.verticalLayout_3)
		self.verticalLayout.addWidget(self.headerWidget)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.splitter = QtGui.QSplitter(Form)
		self.splitter.setStyleSheet(_fromUtf8(""))
		self.splitter.setOrientation(QtCore.Qt.Horizontal)
		self.splitter.setObjectName(_fromUtf8("splitter"))

		self.taskBox = QtGui.QGroupBox(self.splitter)
		self.taskBox.setTitle(_fromUtf8(""))
		self.taskBox.setObjectName(_fromUtf8("taskBox"))

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.taskBox)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.taskBoxLayout = QtGui.QVBoxLayout()
		self.taskBoxLayout.setObjectName(_fromUtf8("taskBoxLayout"))
		self.verticalLayout_2.addLayout(self.taskBoxLayout)

		self.noteBox = QtGui.QGroupBox(self.splitter)
		self.noteBox.setTitle(_fromUtf8(""))
		self.noteBox.setObjectName(_fromUtf8("noteBox"))

		self.verticalLayout_4 = QtGui.QVBoxLayout(self.noteBox)
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.noteBoxLayout = QtGui.QVBoxLayout()
		self.noteBoxLayout.setObjectName(_fromUtf8("noteBoxLayout"))
		self.verticalLayout_4.addLayout(self.noteBoxLayout)
		self.horizontalLayout_3.addWidget(self.splitter)
		self.verticalLayout.addLayout(self.horizontalLayout_3)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.pushButton.setToolTip(_translate("Form", "Cats sometimes stare at absolutely nothing for minutes, as if they\'ve\n"
"spotted an interdimensional creature.\n"
"\n"
"They\'ll ignore expensive toys and curl up in a random cardboard box\n"
"because apparently, it\'s the ultimate luxury.\n"
"\n"
"Cats seem to believe that your keyboard is the best possible place to sit,\n"
"especially when you\'re working.\n"
"\n"
"Cats\' collarbones (clavicles) don\'t attach to other bones, giving them\n"
"their flexibility - but they don\'t help with running. They\'re just dangling\n"
"there, useless.\n"
"\n"
"Cats purr for a variety of reasons: happiness, anxiety,\n"
"pain, or just because they\'re bored. It\'s basically a mystery why they\n"
"purr at all.\n"
"\n"
"Cats can survive falls from insane heights (up to 32 stories) by spreading\n"
"their bodies out mid-fall, using air resistance like a parachute. They\n"
"treat the laws of gravity as optional.", None))
		self.label.setText(_translate("Form", "Animal of the Day:", None))

from qshot.gui.widgets.loginWidget import SelectUserButton

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

