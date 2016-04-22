
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
_translate = tr
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_MainWindow(object):
	def setupUi(self, MainWindow):
		MainWindow.setObjectName(_fromUtf8("MainWindow"))

		MainWindow.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.centralwidget = QtGui.QWidget(MainWindow)
		self.centralwidget.setObjectName(_fromUtf8("centralwidget"))

		self.horizontalLayout_8 = QtGui.QHBoxLayout(self.centralwidget)
		self.horizontalLayout_8.setObjectName(_fromUtf8("horizontalLayout_8"))

		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.horizontalLayout_8.addLayout(self.verticalLayout)
		self.widget = QtGui.QWidget(self.centralwidget)
		self.widget.setObjectName(_fromUtf8("widget"))

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.widget)
		self.verticalLayout_2.setMargin(0)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.label_2 = QtGui.QLabel(self.widget)
		font = QtGui.QFont()
		font.setPointSize(14)
		font.setBold(True)
		font.setWeight(75)
		self.label_2.setFont(font)
		self.label_2.setStyleSheet(_fromUtf8("font-size:18p"))
		self.label_2.setObjectName(_fromUtf8("label_2"))

		self.verticalLayout_2.addWidget(self.label_2)
		spacerItem = QtGui.QSpacerItem(20, 10, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Fixed)
		self.verticalLayout_2.addItem(spacerItem)
		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.verticalLayout_3 = QtGui.QVBoxLayout()
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.label = QtGui.QLabel(self.widget)
		self.label.setMinimumSize(QtCore.QSize(60, 0))
		self.label.setMaximumSize(QtCore.QSize(60, 16777215))
		self.label.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label.setObjectName(_fromUtf8("label"))

		self.verticalLayout_3.addWidget(self.label)
		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_3.addItem(spacerItem1)
		self.horizontalLayout.addLayout(self.verticalLayout_3)
		self.f_code = QtGui.QPlainTextEdit(self.widget)
		self.f_code.setMaximumSize(QtCore.QSize(16777215, 45))
		self.f_code.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.f_code.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.f_code.setTabChangesFocus(True)
		self.f_code.setPlainText(_fromUtf8(""))
		self.f_code.setObjectName(_fromUtf8("f_code"))

		self.horizontalLayout.addWidget(self.f_code)
		self.verticalLayout_2.addLayout(self.horizontalLayout)
		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.label_3 = QtGui.QLabel(self.widget)
		self.label_3.setMinimumSize(QtCore.QSize(60, 0))
		self.label_3.setMaximumSize(QtCore.QSize(60, 16777215))
		self.label_3.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_3.setObjectName(_fromUtf8("label_3"))

		self.horizontalLayout_2.addWidget(self.label_3)
		self.f_artist = QtGui.QComboBox(self.widget)
		self.f_artist.setMinimumSize(QtCore.QSize(0, 0))
		self.f_artist.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.f_artist.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.f_artist.setEditable(False)
		self.f_artist.setObjectName(_fromUtf8("f_artist"))

		self.f_artist.addItem(_fromUtf8(""))
		self.f_artist.setItemText(0, _fromUtf8(""))
		self.f_artist.addItem(_fromUtf8(""))
		self.f_artist.addItem(_fromUtf8(""))
		self.f_artist.addItem(_fromUtf8(""))
		self.f_artist.addItem(_fromUtf8(""))
		self.f_artist.addItem(_fromUtf8(""))
		self.f_artist.addItem(_fromUtf8(""))
		self.f_artist.addItem(_fromUtf8(""))
		self.f_artist.addItem(_fromUtf8(""))
		self.f_artist.addItem(_fromUtf8(""))
		self.f_artist.addItem(_fromUtf8(""))
		self.f_artist.addItem(_fromUtf8(""))
		self.f_artist.addItem(_fromUtf8(""))
		self.f_artist.addItem(_fromUtf8(""))
		self.f_artist.addItem(_fromUtf8(""))
		self.f_artist.addItem(_fromUtf8(""))
		self.f_artist.addItem(_fromUtf8(""))
		self.f_artist.addItem(_fromUtf8(""))
		self.f_artist.addItem(_fromUtf8(""))
		self.f_artist.addItem(_fromUtf8(""))
		self.horizontalLayout_2.addWidget(self.f_artist)
		self.verticalLayout_2.addLayout(self.horizontalLayout_2)
		self.horizontalLayout_6 = QtGui.QHBoxLayout()
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		self.label_7 = QtGui.QLabel(self.widget)
		self.label_7.setMinimumSize(QtCore.QSize(60, 0))
		self.label_7.setMaximumSize(QtCore.QSize(60, 16777215))
		self.label_7.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_7.setObjectName(_fromUtf8("label_7"))

		self.horizontalLayout_6.addWidget(self.label_7)
		self.f_project = QtGui.QComboBox(self.widget)
		self.f_project.setMinimumSize(QtCore.QSize(0, 0))
		self.f_project.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.f_project.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.f_project.setEditable(False)
		self.f_project.setObjectName(_fromUtf8("f_project"))

		self.f_project.addItem(_fromUtf8(""))
		self.f_project.addItem(_fromUtf8(""))
		self.f_project.addItem(_fromUtf8(""))
		self.horizontalLayout_6.addWidget(self.f_project)
		self.verticalLayout_2.addLayout(self.horizontalLayout_6)
		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.label_4 = QtGui.QLabel(self.widget)
		self.label_4.setMinimumSize(QtCore.QSize(60, 0))
		self.label_4.setMaximumSize(QtCore.QSize(60, 16777215))
		self.label_4.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_4.setObjectName(_fromUtf8("label_4"))

		self.horizontalLayout_3.addWidget(self.label_4)
		self.f_due_date = QtGui.QDateEdit(self.widget)
		self.f_due_date.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.f_due_date.setDate(QtCore.QDate(2016, 1, 1))
		self.f_due_date.setCalendarPopup(True)
		self.f_due_date.setObjectName(_fromUtf8("f_due_date"))

		self.horizontalLayout_3.addWidget(self.f_due_date)
		self.verticalLayout_2.addLayout(self.horizontalLayout_3)
		self.line = QtGui.QFrame(self.widget)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))

		self.verticalLayout_2.addWidget(self.line)
		self.label_5 = QtGui.QLabel(self.widget)
		self.label_5.setObjectName(_fromUtf8("label_5"))

		self.verticalLayout_2.addWidget(self.label_5)
		self.f_note = QtGui.QPlainTextEdit(self.widget)
		self.f_note.setTabChangesFocus(True)
		self.f_note.setObjectName(_fromUtf8("f_note"))

		self.verticalLayout_2.addWidget(self.f_note)
		spacerItem2 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem2)
		self.label_6 = QtGui.QLabel(self.widget)
		self.label_6.setStyleSheet(_fromUtf8("color:grey"))
		self.label_6.setObjectName(_fromUtf8("label_6"))

		self.verticalLayout_2.addWidget(self.label_6)
		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		spacerItem3 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_5.addItem(spacerItem3)
		self.testButton = QtGui.QPushButton(self.widget)
		self.testButton.setMaximumSize(QtCore.QSize(30, 16777215))
		self.testButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.testButton.setObjectName(_fromUtf8("testButton"))

		self.horizontalLayout_5.addWidget(self.testButton)
		self.clearButton = QtGui.QPushButton(self.widget)
		self.clearButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.clearButton.setObjectName(_fromUtf8("clearButton"))

		self.horizontalLayout_5.addWidget(self.clearButton)
		self.saveButton = QtGui.QPushButton(self.widget)
		self.saveButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.saveButton.setObjectName(_fromUtf8("saveButton"))

		self.horizontalLayout_5.addWidget(self.saveButton)
		self.verticalLayout_2.addLayout(self.horizontalLayout_5)
		self.horizontalLayout_8.addWidget(self.widget)
		MainWindow.setCentralWidget(self.centralwidget)
		self.menubar = QtGui.QMenuBar(MainWindow)
		self.menubar.setGeometry(QtCore.QRect(0, 0, 267, 21))
		self.menubar.setObjectName(_fromUtf8("menubar"))

		MainWindow.setMenuBar(self.menubar)
		self.statusbar = QtGui.QStatusBar(MainWindow)
		self.statusbar.setObjectName(_fromUtf8("statusbar"))

		MainWindow.setStatusBar(self.statusbar)

		self.retranslateUi(MainWindow)
		QtCore.QMetaObject.connectSlotsByName(MainWindow)
		MainWindow.setTabOrder(self.f_code, self.f_artist)
		MainWindow.setTabOrder(self.f_artist, self.f_project)
		MainWindow.setTabOrder(self.f_project, self.f_due_date)
		MainWindow.setTabOrder(self.f_due_date, self.f_note)
		MainWindow.setTabOrder(self.f_note, self.saveButton)
		MainWindow.setTabOrder(self.saveButton, self.clearButton)
		MainWindow.setTabOrder(self.clearButton, self.testButton)

	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(_translate("MainWindow", "Create Task", None))
		self.label_2.setText(_translate("MainWindow", "Create Task", None))
		self.label.setToolTip(_translate("MainWindow", "Add multiple names, separated by comma, to add several assets at once", None))
		self.label.setStatusTip(_translate("MainWindow", "Add multiple names, separated by comma, to add several assets at once", None))
		self.label.setText(_translate("MainWindow", "Task", None))
		self.label_3.setText(_translate("MainWindow", "User", None))
		self.f_artist.setItemText(1, _translate("MainWindow", "Alvaro", None))
		self.f_artist.setItemText(2, _translate("MainWindow", "Angel", None))
		self.f_artist.setItemText(3, _translate("MainWindow", "Carl", None))
		self.f_artist.setItemText(4, _translate("MainWindow", "Frode", None))
		self.f_artist.setItemText(5, _translate("MainWindow", "Georg", None))
		self.f_artist.setItemText(6, _translate("MainWindow", "Hugo", None))
		self.f_artist.setItemText(7, _translate("MainWindow", "Izabella", None))
		self.f_artist.setItemText(8, _translate("MainWindow", "Jo", None))
		self.f_artist.setItemText(9, _translate("MainWindow", "Jonas", None))
		self.f_artist.setItemText(10, _translate("MainWindow", "Mikolaj", None))
		self.f_artist.setItemText(11, _translate("MainWindow", "Morten Overlie", None))
		self.f_artist.setItemText(12, _translate("MainWindow", "Morten Skallerud", None))
		self.f_artist.setItemText(13, _translate("MainWindow", "Olve", None))
		self.f_artist.setItemText(14, _translate("MainWindow", "Randi", None))
		self.f_artist.setItemText(15, _translate("MainWindow", "Raymond", None))
		self.f_artist.setItemText(16, _translate("MainWindow", "Sandra", None))
		self.f_artist.setItemText(17, _translate("MainWindow", "Torbjorn", None))
		self.f_artist.setItemText(18, _translate("MainWindow", "Will", None))
		self.f_artist.setItemText(19, _translate("MainWindow", "Yaprak", None))
		self.label_7.setText(_translate("MainWindow", "Project", None))
		self.f_project.setItemText(0, _translate("MainWindow", "Elias", None))
		self.f_project.setItemText(1, _translate("MainWindow", "Odd", None))
		self.f_project.setItemText(2, _translate("MainWindow", "Hakkebakke", None))
		self.label_4.setText(_translate("MainWindow", "Deadline", None))
		self.f_due_date.setDisplayFormat(_translate("MainWindow", "MMMM d, yyyy", None))
		self.label_5.setText(_translate("MainWindow", "Note:", None))
		self.label_6.setText(_translate("MainWindow", "Use this window for creating arbitrary tasks\n"
"that are NOT linked to a specific pipeline step\n"
"on a shot or asset. To create the default tasks\n"
"for each entity/step, use the task columns on \n"
"the Asset and Shot pages.", None))
		self.testButton.setText(_translate("MainWindow", "Test", None))
		self.clearButton.setText(_translate("MainWindow", "Clear", None))
		self.saveButton.setText(_translate("MainWindow", "Save", None))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	MainWindow = QtGui.QMainWindow()
	ui = Ui_MainWindow()
	ui.setupUi(MainWindow)
	MainWindow.show()
	sys.exit(app.exec_())

