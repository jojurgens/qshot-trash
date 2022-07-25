
from qshot.qt import QtCore, QtGui
from qshot.qsix import unicode
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_Form(object):
	def setupUi(self, Form):
		Form.setObjectName(_fromUtf8("Form"))

		Form.resize(1158, 1035)
		self.verticalLayout_2 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.widget_2 = QtGui.QWidget(Form)
		self.widget_2.setMaximumSize(QtCore.QSize(16777215, 43))
		self.widget_2.setObjectName(_fromUtf8("widget_2"))

		self.horizontalLayout = QtGui.QHBoxLayout(self.widget_2)
		self.horizontalLayout.setMargin(0)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.gridCombo = GridSelectCombo(self.widget_2)
		self.gridCombo.setObjectName(_fromUtf8("gridCombo"))

		self.horizontalLayout.addWidget(self.gridCombo)
		spacerItem = QtGui.QSpacerItem(150, 20, QtGui.QSizePolicy.Maximum, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)
		self.f_code = QtGui.QLabel(self.widget_2)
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
		self.label_length = QtGui.QLabel(self.widget_2)
		font = QtGui.QFont()
		font.setPointSize(12)
		self.label_length.setFont(font)
		self.label_length.setObjectName(_fromUtf8("label_length"))

		self.horizontalLayout.addWidget(self.label_length)
		self.verticalLayout_2.addWidget(self.widget_2)
		self.scrollArea = QtGui.QScrollArea(Form)
		self.scrollArea.setMinimumSize(QtCore.QSize(0, 0))
		self.scrollArea.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.scrollArea.setFocusPolicy(QtCore.Qt.NoFocus)
		self.scrollArea.setFrameShape(QtGui.QFrame.NoFrame)
		self.scrollArea.setWidgetResizable(True)
		self.scrollArea.setObjectName(_fromUtf8("scrollArea"))

		self.scrollAreaWidgetContents = QtGui.QWidget()
		self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 1140, 968))
		self.scrollAreaWidgetContents.setObjectName(_fromUtf8("scrollAreaWidgetContents"))

		self.verticalLayout_12 = QtGui.QVBoxLayout(self.scrollAreaWidgetContents)
		self.verticalLayout_12.setSpacing(6)
		self.verticalLayout_12.setMargin(0)
		self.verticalLayout_12.setObjectName(_fromUtf8("verticalLayout_12"))

		self.widget = QtGui.QWidget(self.scrollAreaWidgetContents)
		self.widget.setFocusPolicy(QtCore.Qt.ClickFocus)
		self.widget.setStyleSheet(_fromUtf8(""))
		self.widget.setObjectName(_fromUtf8("widget"))

		self.verticalLayout_3 = QtGui.QVBoxLayout(self.widget)
		self.verticalLayout_3.setMargin(0)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.mainArea_frame = QtGui.QFrame(self.widget)
		self.mainArea_frame.setFrameShape(QtGui.QFrame.NoFrame)
		self.mainArea_frame.setObjectName(_fromUtf8("mainArea_frame"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout(self.mainArea_frame)
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.webView = QtWebKit.QWebView(self.mainArea_frame)
		self.webView.setMinimumSize(QtCore.QSize(720, 500))
		self.webView.setMaximumSize(QtCore.QSize(720, 500))
		self.webView.setObjectName(_fromUtf8("webView"))

		self.horizontalLayout_2.addWidget(self.webView)
		self.thumbnailContainer = QtGui.QFrame(self.mainArea_frame)
		self.thumbnailContainer.setMinimumSize(QtCore.QSize(10, 0))
		self.thumbnailContainer.setFrameShape(QtGui.QFrame.StyledPanel)
		self.thumbnailContainer.setFrameShadow(QtGui.QFrame.Raised)
		self.thumbnailContainer.setObjectName(_fromUtf8("thumbnailContainer"))

		self.horizontalLayout_2.addWidget(self.thumbnailContainer)
		self.verticalLayout.addWidget(self.mainArea_frame)
		self.solan_demoFrame = QtGui.QFrame(self.widget)
		self.solan_demoFrame.setMaximumSize(QtCore.QSize(16777215, 312))
		self.solan_demoFrame.setFrameShape(QtGui.QFrame.NoFrame)
		self.solan_demoFrame.setFrameShadow(QtGui.QFrame.Raised)
		self.solan_demoFrame.setObjectName(_fromUtf8("solan_demoFrame"))

		self.horizontalLayout_5 = QtGui.QHBoxLayout(self.solan_demoFrame)
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.groupBox = QtGui.QGroupBox(self.solan_demoFrame)
		self.groupBox.setEnabled(False)
		self.groupBox.setMinimumSize(QtCore.QSize(431, 0))
		self.groupBox.setMaximumSize(QtCore.QSize(431, 16777215))
		self.groupBox.setObjectName(_fromUtf8("groupBox"))

		self.verticalLayout_8 = QtGui.QVBoxLayout(self.groupBox)
		self.verticalLayout_8.setObjectName(_fromUtf8("verticalLayout_8"))

		self.horizontalLayout_9 = QtGui.QHBoxLayout()
		self.horizontalLayout_9.setObjectName(_fromUtf8("horizontalLayout_9"))

		self.mainArea_infoGroupBox_3 = QtGui.QGroupBox(self.groupBox)
		self.mainArea_infoGroupBox_3.setMinimumSize(QtCore.QSize(200, 0))
		self.mainArea_infoGroupBox_3.setMaximumSize(QtCore.QSize(200, 16777215))
		self.mainArea_infoGroupBox_3.setTitle(_fromUtf8(""))
		self.mainArea_infoGroupBox_3.setObjectName(_fromUtf8("mainArea_infoGroupBox_3"))

		self.verticalLayout_18 = QtGui.QVBoxLayout(self.mainArea_infoGroupBox_3)
		self.verticalLayout_18.setContentsMargins(9, 0, 9, 9)
		self.verticalLayout_18.setObjectName(_fromUtf8("verticalLayout_18"))

		self.line_3 = QtGui.QFrame(self.mainArea_infoGroupBox_3)
		self.line_3.setFrameShape(QtGui.QFrame.VLine)
		self.line_3.setFrameShadow(QtGui.QFrame.Sunken)
		self.line_3.setObjectName(_fromUtf8("line_3"))

		self.verticalLayout_18.addWidget(self.line_3)
		self.label_8 = QtGui.QLabel(self.mainArea_infoGroupBox_3)
		font = QtGui.QFont()
		font.setWeight(75)
		font.setBold(True)
		self.label_8.setFont(font)
		self.label_8.setObjectName(_fromUtf8("label_8"))

		self.verticalLayout_18.addWidget(self.label_8)
		self.f_title_2 = QtGui.QLineEdit(self.mainArea_infoGroupBox_3)
		self.f_title_2.setObjectName(_fromUtf8("f_title_2"))

		self.verticalLayout_18.addWidget(self.f_title_2)
		self.label_3 = QtGui.QLabel(self.mainArea_infoGroupBox_3)
		font = QtGui.QFont()
		font.setWeight(75)
		font.setBold(True)
		self.label_3.setFont(font)
		self.label_3.setObjectName(_fromUtf8("label_3"))

		self.verticalLayout_18.addWidget(self.label_3)
		self.f_description_2 = QtGui.QPlainTextEdit(self.mainArea_infoGroupBox_3)
		self.f_description_2.setMaximumSize(QtCore.QSize(16777215, 60))
		self.f_description_2.setPlainText(_fromUtf8(""))
		self.f_description_2.setObjectName(_fromUtf8("f_description_2"))

		self.verticalLayout_18.addWidget(self.f_description_2)
		spacerItem2 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_18.addItem(spacerItem2)
		self.horizontalLayout_9.addWidget(self.mainArea_infoGroupBox_3)
		self.solan_whatever_groupBox_2 = QtGui.QGroupBox(self.groupBox)
		self.solan_whatever_groupBox_2.setMaximumSize(QtCore.QSize(224, 16777215))
		self.solan_whatever_groupBox_2.setTitle(_fromUtf8(""))
		self.solan_whatever_groupBox_2.setObjectName(_fromUtf8("solan_whatever_groupBox_2"))

		self.verticalLayout_19 = QtGui.QVBoxLayout(self.solan_whatever_groupBox_2)
		self.verticalLayout_19.setObjectName(_fromUtf8("verticalLayout_19"))

		self.verticalLayout_22 = QtGui.QVBoxLayout()
		self.verticalLayout_22.setObjectName(_fromUtf8("verticalLayout_22"))

		self.horizontalLayout_15 = QtGui.QHBoxLayout()
		self.horizontalLayout_15.setObjectName(_fromUtf8("horizontalLayout_15"))

		self.focalLengthLabel_5 = QtGui.QLabel(self.solan_whatever_groupBox_2)
		self.focalLengthLabel_5.setObjectName(_fromUtf8("focalLengthLabel_5"))

		self.horizontalLayout_15.addWidget(self.focalLengthLabel_5)
		self.f_time_of_day_2 = QtGui.QComboBox(self.solan_whatever_groupBox_2)
		self.f_time_of_day_2.setEditable(True)
		self.f_time_of_day_2.setObjectName(_fromUtf8("f_time_of_day_2"))

		self.f_time_of_day_2.addItem(_fromUtf8(""))
		self.f_time_of_day_2.setItemText(0, _fromUtf8(""))
		self.f_time_of_day_2.addItem(_fromUtf8(""))
		self.f_time_of_day_2.addItem(_fromUtf8(""))
		self.f_time_of_day_2.addItem(_fromUtf8(""))
		self.f_time_of_day_2.addItem(_fromUtf8(""))
		self.f_time_of_day_2.addItem(_fromUtf8(""))
		self.f_time_of_day_2.addItem(_fromUtf8(""))
		self.f_time_of_day_2.addItem(_fromUtf8(""))
		self.f_time_of_day_2.addItem(_fromUtf8(""))
		self.horizontalLayout_15.addWidget(self.f_time_of_day_2)
		self.verticalLayout_22.addLayout(self.horizontalLayout_15)
		self.horizontalLayout_16 = QtGui.QHBoxLayout()
		self.horizontalLayout_16.setObjectName(_fromUtf8("horizontalLayout_16"))

		self.rb_int_ext__int_2 = QtGui.QRadioButton(self.solan_whatever_groupBox_2)
		self.rb_int_ext__int_2.setChecked(True)
		self.rb_int_ext__int_2.setObjectName(_fromUtf8("rb_int_ext__int_2"))

		self.horizontalLayout_16.addWidget(self.rb_int_ext__int_2)
		self.rb_int_ext__ext_2 = QtGui.QRadioButton(self.solan_whatever_groupBox_2)
		self.rb_int_ext__ext_2.setObjectName(_fromUtf8("rb_int_ext__ext_2"))

		self.horizontalLayout_16.addWidget(self.rb_int_ext__ext_2)
		self.rb_int_ext__both_2 = QtGui.QRadioButton(self.solan_whatever_groupBox_2)
		self.rb_int_ext__both_2.setObjectName(_fromUtf8("rb_int_ext__both_2"))

		self.horizontalLayout_16.addWidget(self.rb_int_ext__both_2)
		spacerItem3 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_16.addItem(spacerItem3)
		self.verticalLayout_22.addLayout(self.horizontalLayout_16)
		self.verticalLayout_23 = QtGui.QVBoxLayout()
		self.verticalLayout_23.setObjectName(_fromUtf8("verticalLayout_23"))

		self.label_9 = QtGui.QLabel(self.solan_whatever_groupBox_2)
		self.label_9.setObjectName(_fromUtf8("label_9"))

		self.verticalLayout_23.addWidget(self.label_9)
		self.f_location_2 = QtGui.QComboBox(self.solan_whatever_groupBox_2)
		self.f_location_2.setEditable(True)
		self.f_location_2.setObjectName(_fromUtf8("f_location_2"))

		self.verticalLayout_23.addWidget(self.f_location_2)
		spacerItem4 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_23.addItem(spacerItem4)
		self.verticalLayout_22.addLayout(self.verticalLayout_23)
		self.verticalLayout_19.addLayout(self.verticalLayout_22)
		self.horizontalLayout_9.addWidget(self.solan_whatever_groupBox_2)
		self.verticalLayout_8.addLayout(self.horizontalLayout_9)
		self.horizontalLayout_6 = QtGui.QHBoxLayout()
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		self.databaseIdLabel_2 = QtGui.QLabel(self.groupBox)
		self.databaseIdLabel_2.setEnabled(False)
		self.databaseIdLabel_2.setMinimumSize(QtCore.QSize(15, 0))
		self.databaseIdLabel_2.setMaximumSize(QtCore.QSize(5, 16777215))
		self.databaseIdLabel_2.setObjectName(_fromUtf8("databaseIdLabel_2"))

		self.horizontalLayout_6.addWidget(self.databaseIdLabel_2)
		self.f_id_2 = QtGui.QLineEdit(self.groupBox)
		self.f_id_2.setEnabled(False)
		self.f_id_2.setMaximumSize(QtCore.QSize(40, 16777215))
		self.f_id_2.setStyleSheet(_fromUtf8("color: rgb(116, 116, 116);"))
		self.f_id_2.setFrame(False)
		self.f_id_2.setReadOnly(False)
		self.f_id_2.setObjectName(_fromUtf8("f_id_2"))

		self.horizontalLayout_6.addWidget(self.f_id_2)
		spacerItem5 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_6.addItem(spacerItem5)
		self.button_revert_2 = QtGui.QPushButton(self.groupBox)
		self.button_revert_2.setEnabled(False)
		self.button_revert_2.setMinimumSize(QtCore.QSize(0, 0))
		self.button_revert_2.setMaximumSize(QtCore.QSize(64, 16777215))
		self.button_revert_2.setObjectName(_fromUtf8("button_revert_2"))

		self.horizontalLayout_6.addWidget(self.button_revert_2)
		self.button_save_2 = QtGui.QPushButton(self.groupBox)
		self.button_save_2.setEnabled(False)
		self.button_save_2.setMinimumSize(QtCore.QSize(0, 0))
		self.button_save_2.setObjectName(_fromUtf8("button_save_2"))

		self.horizontalLayout_6.addWidget(self.button_save_2)
		self.verticalLayout_8.addLayout(self.horizontalLayout_6)
		self.horizontalLayout_5.addWidget(self.groupBox)
		self.verticalLayout_4 = QtGui.QVBoxLayout()
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.verticalLayout_5 = QtGui.QVBoxLayout()
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.tasksContainer = QtGui.QGroupBox(self.solan_demoFrame)
		self.tasksContainer.setMinimumSize(QtCore.QSize(300, 50))
		self.tasksContainer.setMaximumSize(QtCore.QSize(300, 16777215))
		self.tasksContainer.setStyleSheet(_fromUtf8("{"))
		self.tasksContainer.setObjectName(_fromUtf8("tasksContainer"))

		self.verticalLayout_5.addWidget(self.tasksContainer)
		self.verticalLayout_4.addLayout(self.verticalLayout_5)
		spacerItem6 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_4.addItem(spacerItem6)
		self.horizontalLayout_5.addLayout(self.verticalLayout_4)
		spacerItem7 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_5.addItem(spacerItem7)
		self.verticalLayout.addWidget(self.solan_demoFrame)
		spacerItem8 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem8)
		self.solan_demoFrame_2 = QtGui.QFrame(self.widget)
		self.solan_demoFrame_2.setEnabled(False)
		self.solan_demoFrame_2.setFrameShape(QtGui.QFrame.NoFrame)
		self.solan_demoFrame_2.setFrameShadow(QtGui.QFrame.Plain)
		self.solan_demoFrame_2.setObjectName(_fromUtf8("solan_demoFrame_2"))

		self.horizontalLayout_10 = QtGui.QHBoxLayout(self.solan_demoFrame_2)
		self.horizontalLayout_10.setObjectName(_fromUtf8("horizontalLayout_10"))

		self.verticalLayout.addWidget(self.solan_demoFrame_2)
		self.horizontalLayout_3.addLayout(self.verticalLayout)
		self.tabWidget = QtGui.QTabWidget(self.widget)
		self.tabWidget.setTabPosition(QtGui.QTabWidget.North)
		self.tabWidget.setDocumentMode(True)
		self.tabWidget.setObjectName(_fromUtf8("tabWidget"))

		self.tab = QtGui.QWidget()
		self.tab.setObjectName(_fromUtf8("tab"))

		self.verticalLayout_15 = QtGui.QVBoxLayout(self.tab)
		self.verticalLayout_15.setObjectName(_fromUtf8("verticalLayout_15"))

		self.f_screenplay = QtGui.QPlainTextEdit(self.tab)
		font = QtGui.QFont()
		font.setFamily(_fromUtf8("Courier New"))
		font.setPointSize(8)
		self.f_screenplay.setFont(font)
		self.f_screenplay.setLineWrapMode(QtGui.QPlainTextEdit.NoWrap)
		self.f_screenplay.setReadOnly(True)
		self.f_screenplay.setPlainText(_fromUtf8(""))
		self.f_screenplay.setObjectName(_fromUtf8("f_screenplay"))

		self.verticalLayout_15.addWidget(self.f_screenplay)
		self.tabWidget.addTab(self.tab, _fromUtf8(""))
		self.horizontalLayout_3.addWidget(self.tabWidget)
		self.verticalLayout_3.addLayout(self.horizontalLayout_3)
		self.verticalLayout_12.addWidget(self.widget)
		self.scrollArea.setWidget(self.scrollAreaWidgetContents)
		self.verticalLayout_2.addWidget(self.scrollArea)

		self.retranslateUi(Form)
		self.f_time_of_day_2.setCurrentIndex(0)
		self.f_location_2.setCurrentIndex(-1)
		self.tabWidget.setCurrentIndex(0)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(QtGui.QApplication.translate("Form", "Form", None, QtGui.QApplication.UnicodeUTF8))
		self.label_length.setText(QtGui.QApplication.translate("Form", "100 frames / 4.2 sec", None, QtGui.QApplication.UnicodeUTF8))
		self.groupBox.setTitle(QtGui.QApplication.translate("Form", "Shot Data", None, QtGui.QApplication.UnicodeUTF8))
		self.label_8.setText(QtGui.QApplication.translate("Form", "Title", None, QtGui.QApplication.UnicodeUTF8))
		self.label_3.setText(QtGui.QApplication.translate("Form", "Description", None, QtGui.QApplication.UnicodeUTF8))
		self.focalLengthLabel_5.setText(QtGui.QApplication.translate("Form", "Time of day", None, QtGui.QApplication.UnicodeUTF8))
		self.f_time_of_day_2.setItemText(1, QtGui.QApplication.translate("Form", "Sunrise", None, QtGui.QApplication.UnicodeUTF8))
		self.f_time_of_day_2.setItemText(2, QtGui.QApplication.translate("Form", "Morning", None, QtGui.QApplication.UnicodeUTF8))
		self.f_time_of_day_2.setItemText(3, QtGui.QApplication.translate("Form", "Noon", None, QtGui.QApplication.UnicodeUTF8))
		self.f_time_of_day_2.setItemText(4, QtGui.QApplication.translate("Form", "Day", None, QtGui.QApplication.UnicodeUTF8))
		self.f_time_of_day_2.setItemText(5, QtGui.QApplication.translate("Form", "Afternoon", None, QtGui.QApplication.UnicodeUTF8))
		self.f_time_of_day_2.setItemText(6, QtGui.QApplication.translate("Form", "Sunset", None, QtGui.QApplication.UnicodeUTF8))
		self.f_time_of_day_2.setItemText(7, QtGui.QApplication.translate("Form", "Evening", None, QtGui.QApplication.UnicodeUTF8))
		self.f_time_of_day_2.setItemText(8, QtGui.QApplication.translate("Form", "Night", None, QtGui.QApplication.UnicodeUTF8))
		self.rb_int_ext__int_2.setText(QtGui.QApplication.translate("Form", "Int", None, QtGui.QApplication.UnicodeUTF8))
		self.rb_int_ext__ext_2.setText(QtGui.QApplication.translate("Form", "Ext", None, QtGui.QApplication.UnicodeUTF8))
		self.rb_int_ext__both_2.setText(QtGui.QApplication.translate("Form", "Both", None, QtGui.QApplication.UnicodeUTF8))
		self.label_9.setText(QtGui.QApplication.translate("Form", "Location:", None, QtGui.QApplication.UnicodeUTF8))
		self.databaseIdLabel_2.setText(QtGui.QApplication.translate("Form", "id:", None, QtGui.QApplication.UnicodeUTF8))
		self.button_revert_2.setText(QtGui.QApplication.translate("Form", "Revert", None, QtGui.QApplication.UnicodeUTF8))
		self.button_save_2.setText(QtGui.QApplication.translate("Form", "Save", None, QtGui.QApplication.UnicodeUTF8))
		self.tasksContainer.setTitle(QtGui.QApplication.translate("Form", "Tasks", None, QtGui.QApplication.UnicodeUTF8))
		self.tabWidget.setTabText(self.tabWidget.indexOf(self.tab), QtGui.QApplication.translate("Form", "Screenplay", None, QtGui.QApplication.UnicodeUTF8))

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

