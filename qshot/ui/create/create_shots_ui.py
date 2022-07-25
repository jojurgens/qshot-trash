
from qshot.qt import QtCore, QtGui
from qshot.qsix import unicode
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_MainWindow(object):
	def setupUi(self, MainWindow):
		MainWindow.setObjectName(_fromUtf8("MainWindow"))

		self.centralwidget = QtGui.QWidget(MainWindow)
		self.centralwidget.setObjectName(_fromUtf8("centralwidget"))

		self.verticalLayout = QtGui.QVBoxLayout(self.centralwidget)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.label = QtGui.QLabel(self.centralwidget)
		self.label.setMinimumSize(QtCore.QSize(30, 0))
		self.label.setMaximumSize(QtCore.QSize(35, 16777215))
		self.label.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.label.setObjectName(_fromUtf8("label"))

		self.horizontalLayout.addWidget(self.label)
		self.f_add_num_shots = QtGui.QSpinBox(self.centralwidget)
		self.f_add_num_shots.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.f_add_num_shots.setObjectName(_fromUtf8("f_add_num_shots"))

		self.horizontalLayout.addWidget(self.f_add_num_shots)
		self.label_2 = QtGui.QLabel(self.centralwidget)
		self.label_2.setObjectName(_fromUtf8("label_2"))

		self.horizontalLayout.addWidget(self.label_2)
		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)
		self.verticalLayout.addLayout(self.horizontalLayout)
		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.l_insert_after = QtGui.QLabel(self.centralwidget)
		self.l_insert_after.setMinimumSize(QtCore.QSize(60, 0))
		self.l_insert_after.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_insert_after.setObjectName(_fromUtf8("l_insert_after"))

		self.horizontalLayout_2.addWidget(self.l_insert_after)
		self.f_insert_after = QtGui.QComboBox(self.centralwidget)
		self.f_insert_after.setObjectName(_fromUtf8("f_insert_after"))

		self.horizontalLayout_2.addWidget(self.f_insert_after)
		spacerItem1 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem1)
		self.verticalLayout.addLayout(self.horizontalLayout_2)
		self.label_5 = QtGui.QLabel(self.centralwidget)
		self.label_5.setObjectName(_fromUtf8("label_5"))

		self.verticalLayout.addWidget(self.label_5)
		self.f_preview = QtGui.QPlainTextEdit(self.centralwidget)
		font = QtGui.QFont()
		font.setPointSize(10)
		self.f_preview.setFont(font)
		self.f_preview.setObjectName(_fromUtf8("f_preview"))

		self.verticalLayout.addWidget(self.f_preview)
		self.l_info = QtGui.QLabel(self.centralwidget)
		self.l_info.setStyleSheet(_fromUtf8("color:grey"))
		self.l_info.setObjectName(_fromUtf8("l_info"))

		self.verticalLayout.addWidget(self.l_info)
		self.l_info_2 = QtGui.QLabel(self.centralwidget)
		self.l_info_2.setStyleSheet(_fromUtf8("color:grey"))
		self.l_info_2.setObjectName(_fromUtf8("l_info_2"))

		self.verticalLayout.addWidget(self.l_info_2)
		self.l_info_3 = QtGui.QLabel(self.centralwidget)
		self.l_info_3.setStyleSheet(_fromUtf8("color:grey"))
		self.l_info_3.setObjectName(_fromUtf8("l_info_3"))

		self.verticalLayout.addWidget(self.l_info_3)
		self.l_warning = QtGui.QLabel(self.centralwidget)
		self.l_warning.setStyleSheet(_fromUtf8("color:orange"))
		self.l_warning.setObjectName(_fromUtf8("l_warning"))

		self.verticalLayout.addWidget(self.l_warning)
		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		spacerItem2 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_3.addItem(spacerItem2)
		self.saveButton = QtGui.QPushButton(self.centralwidget)
		self.saveButton.setMinimumSize(QtCore.QSize(80, 27))
		self.saveButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.saveButton.setToolTip(_fromUtf8(""))
		self.saveButton.setStatusTip(_fromUtf8(""))
		self.saveButton.setStyleSheet(_fromUtf8("QPushButton {\n"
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
" }"))
		self.saveButton.setObjectName(_fromUtf8("saveButton"))

		self.horizontalLayout_3.addWidget(self.saveButton)
		self.verticalLayout.addLayout(self.horizontalLayout_3)
		MainWindow.setCentralWidget(self.centralwidget)
		self.menubar = QtGui.QMenuBar(MainWindow)
		self.menubar.setGeometry(QtCore.QRect(0, 0, 247, 21))
		self.menubar.setObjectName(_fromUtf8("menubar"))

		MainWindow.setMenuBar(self.menubar)
		self.statusbar = QtGui.QStatusBar(MainWindow)
		self.statusbar.setObjectName(_fromUtf8("statusbar"))

		MainWindow.setStatusBar(self.statusbar)

		self.retranslateUi(MainWindow)
		QtCore.QMetaObject.connectSlotsByName(MainWindow)

	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(QtGui.QApplication.translate("MainWindow", "MainWindow", None, QtGui.QApplication.UnicodeUTF8))
		self.label.setText(QtGui.QApplication.translate("MainWindow", "Create", None, QtGui.QApplication.UnicodeUTF8))
		self.label_2.setText(QtGui.QApplication.translate("MainWindow", "shots", None, QtGui.QApplication.UnicodeUTF8))
		self.l_insert_after.setText(QtGui.QApplication.translate("MainWindow", "Insert after", None, QtGui.QApplication.UnicodeUTF8))
		self.label_5.setText(QtGui.QApplication.translate("MainWindow", "Preview:", None, QtGui.QApplication.UnicodeUTF8))
		self.l_info.setText(QtGui.QApplication.translate("MainWindow", "You can edit the names above before creating.", None, QtGui.QApplication.UnicodeUTF8))
		self.l_info_2.setText(QtGui.QApplication.translate("MainWindow", "If you\'re inserting shots between existing ones,", None, QtGui.QApplication.UnicodeUTF8))
		self.l_info_3.setText(QtGui.QApplication.translate("MainWindow", " you must enter the names manually", None, QtGui.QApplication.UnicodeUTF8))
		self.l_warning.setText(QtGui.QApplication.translate("MainWindow", "Edit the shot names manually before creating", None, QtGui.QApplication.UnicodeUTF8))
		self.saveButton.setText(QtGui.QApplication.translate("MainWindow", "Create", None, QtGui.QApplication.UnicodeUTF8))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	MainWindow = QtGui.QMainWindow()
	ui = Ui_MainWindow()
	ui.setupUi(MainWindow)
	MainWindow.show()
	sys.exit(app.exec_())

