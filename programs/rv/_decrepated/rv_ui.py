# -*- coding: utf-8 -*-

# Form implementation generated from reading ui file 'S:/pipeline/qscripts/qscripts_jj/qscripts/apps/rv/ui/rv.ui'
#
# Created: Mon Mar 12 13:40:09 2012
#      by: qt UI code generator 4.8.3
#
# WARNING! All changes made in this file will be lost!

from qshot.qt import QtCore, QtGui

try:
	utf = QtCore.QString.fromUtf8
except AttributeError:
	utf = lambda s: s

class Ui_Form(object):
	def setupUi(self, Form):

		Form.resize(229, 714)
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(utf("../../../packages/gui/resources/logos/rv.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		Form.setWindowIcon(icon)
		self.verticalLayout_7 = QtGui.QVBoxLayout(Form)

		self.groupBox = QtGui.QGroupBox(Form)

		self.verticalLayout_4 = QtGui.QVBoxLayout(self.groupBox)

		self.button_play_all = QtGui.QPushButton(self.groupBox)
		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(utf("../../../packages/gui/resources/icons/film/Play-grey.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_play_all.setIcon(icon1)

		self.verticalLayout_4.addWidget(self.button_play_all)
		self.button_play_selected = QtGui.QPushButton(self.groupBox)
		self.button_play_selected.setEnabled(False)

		self.verticalLayout_4.addWidget(self.button_play_selected)
		self.button_add_selected = QtGui.QPushButton(self.groupBox)
		self.button_add_selected.setEnabled(False)

		self.verticalLayout_4.addWidget(self.button_add_selected)
		self.line_2 = QtGui.QFrame(self.groupBox)
		self.line_2.setFrameShape(QtGui.QFrame.HLine)
		self.line_2.setFrameShadow(QtGui.QFrame.Sunken)

		self.verticalLayout_4.addWidget(self.line_2)
		self.verticalLayout_3 = QtGui.QVBoxLayout()

		self.label_2 = QtGui.QLabel(self.groupBox)
		self.label_2.setEnabled(False)

		self.verticalLayout_3.addWidget(self.label_2)
		self.radioButton = QtGui.QRadioButton(self.groupBox)
		self.radioButton.setEnabled(False)

		self.verticalLayout_3.addWidget(self.radioButton)
		self.radioButton_2 = QtGui.QRadioButton(self.groupBox)
		self.radioButton_2.setEnabled(False)

		self.verticalLayout_3.addWidget(self.radioButton_2)
		self.verticalLayout_4.addLayout(self.verticalLayout_3)
		self.verticalLayout_7.addWidget(self.groupBox)
		self.line = QtGui.QFrame(Form)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)

		self.verticalLayout_7.addWidget(self.line)
		self.groupBox_3 = QtGui.QGroupBox(Form)

		self.verticalLayout_5 = QtGui.QVBoxLayout(self.groupBox_3)

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setSpacing(0)

		self.option__play_offsets = QtGui.QCheckBox(self.groupBox_3)
		self.option__play_offsets.setEnabled(True)
		self.option__play_offsets.setText(utf(""))

		self.horizontalLayout_4.addWidget(self.option__play_offsets)
		self.label_7 = QtGui.QLabel(self.groupBox_3)
		self.label_7.setEnabled(True)

		self.horizontalLayout_4.addWidget(self.label_7)
		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_4.addItem(spacerItem)
		self.verticalLayout_5.addLayout(self.horizontalLayout_4)
		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setSpacing(0)

		self.option__gaps_apply = QtGui.QCheckBox(self.groupBox_3)
		self.option__gaps_apply.setEnabled(True)
		self.option__gaps_apply.setText(utf(""))

		self.horizontalLayout_3.addWidget(self.option__gaps_apply)
		self.label_5 = QtGui.QLabel(self.groupBox_3)
		self.label_5.setEnabled(True)

		self.horizontalLayout_3.addWidget(self.label_5)
		self.option__gap = QtGui.QSpinBox(self.groupBox_3)
		self.option__gap.setEnabled(False)
		self.option__gap.setProperty(utf("value"), 15)

		self.horizontalLayout_3.addWidget(self.option__gap)
		self.label_6 = QtGui.QLabel(self.groupBox_3)
		self.label_6.setEnabled(False)

		self.horizontalLayout_3.addWidget(self.label_6)
		spacerItem1 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_3.addItem(spacerItem1)
		self.verticalLayout_5.addLayout(self.horizontalLayout_3)
		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setSpacing(0)

		self.checkBox_2 = QtGui.QCheckBox(self.groupBox_3)
		self.checkBox_2.setText(utf(""))

		self.horizontalLayout_2.addWidget(self.checkBox_2)
		self.label_4 = QtGui.QLabel(self.groupBox_3)
		self.label_4.setEnabled(False)
		self.label_4.setMinimumSize(QtCore.QSize(61, 0))

		self.horizontalLayout_2.addWidget(self.label_4)
		self.limitRange_spinBox = QtGui.QSpinBox(self.groupBox_3)
		self.limitRange_spinBox.setEnabled(False)
		self.limitRange_spinBox.setProperty(utf("value"), 5)

		self.horizontalLayout_2.addWidget(self.limitRange_spinBox)
		self.label_3 = QtGui.QLabel(self.groupBox_3)
		self.label_3.setEnabled(False)

		self.horizontalLayout_2.addWidget(self.label_3)
		spacerItem2 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem2)
		self.verticalLayout_5.addLayout(self.horizontalLayout_2)
		self.verticalLayout_7.addWidget(self.groupBox_3)
		self.groupBox_2 = QtGui.QGroupBox(Form)

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.groupBox_2)

		self.verticalLayout = QtGui.QVBoxLayout()

		self.options_individual_all = QtGui.QRadioButton(self.groupBox_2)
		self.options_individual_all.setChecked(True)

		self.verticalLayout.addWidget(self.options_individual_all)
		self.options_singleshots_selected = QtGui.QRadioButton(self.groupBox_2)
		self.options_singleshots_selected.setEnabled(False)

		self.verticalLayout.addWidget(self.options_singleshots_selected)
		self.options_combined_all = QtGui.QRadioButton(self.groupBox_2)
		self.options_combined_all.setEnabled(False)

		self.verticalLayout.addWidget(self.options_combined_all)
		self.options_combined_selected = QtGui.QRadioButton(self.groupBox_2)
		self.options_combined_selected.setEnabled(False)

		self.verticalLayout.addWidget(self.options_combined_selected)
		self.line_3 = QtGui.QFrame(self.groupBox_2)
		self.line_3.setFrameShape(QtGui.QFrame.HLine)
		self.line_3.setFrameShadow(QtGui.QFrame.Sunken)

		self.verticalLayout.addWidget(self.line_3)
		self.checkBox = QtGui.QCheckBox(self.groupBox_2)
		self.checkBox.setEnabled(False)
		self.checkBox.setChecked(True)

		self.verticalLayout.addWidget(self.checkBox)
		self.horizontalLayout = QtGui.QHBoxLayout()

		self.label = QtGui.QLabel(self.groupBox_2)
		self.label.setEnabled(False)

		self.horizontalLayout.addWidget(self.label)
		self.lineEdit = QtGui.QLineEdit(self.groupBox_2)
		self.lineEdit.setEnabled(False)

		self.horizontalLayout.addWidget(self.lineEdit)
		self.verticalLayout.addLayout(self.horizontalLayout)
		self.verticalLayout_2.addLayout(self.verticalLayout)
		self.line_4 = QtGui.QFrame(self.groupBox_2)
		self.line_4.setFrameShape(QtGui.QFrame.HLine)
		self.line_4.setFrameShadow(QtGui.QFrame.Sunken)

		self.verticalLayout_2.addWidget(self.line_4)
		self.button_export_movie = QtGui.QPushButton(self.groupBox_2)
		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(utf("S:/pipeline/qScripts/qScripts_jj/qscripts/packages/gui/resources/fileicons/quicktime_app_16.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.button_export_movie.setIcon(icon2)

		self.verticalLayout_2.addWidget(self.button_export_movie)
		self.verticalLayout_7.addWidget(self.groupBox_2)
		self.groupBox_4 = QtGui.QGroupBox(Form)

		self.verticalLayout_6 = QtGui.QVBoxLayout(self.groupBox_4)

		self.button_kill_rvs = QtGui.QPushButton(self.groupBox_4)

		self.verticalLayout_6.addWidget(self.button_kill_rvs)
		self.verticalLayout_7.addWidget(self.groupBox_4)
		spacerItem3 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_7.addItem(spacerItem3)
		self.label_7.setBuddy(self.option__play_offsets)
		self.label_5.setBuddy(self.option__gaps_apply)
		self.label_4.setBuddy(self.checkBox_2)

		self.retranslateUi(Form)
		QtCore.QObject.connect(self.checkBox_2, QtCore.SIGNAL(utf("clicked(bool)")), self.label_4.setEnabled)
		QtCore.QObject.connect(self.checkBox_2, QtCore.SIGNAL(utf("clicked(bool)")), self.limitRange_spinBox.setEnabled)
		QtCore.QObject.connect(self.checkBox_2, QtCore.SIGNAL(utf("clicked(bool)")), self.label_3.setEnabled)
		QtCore.QObject.connect(self.option__gaps_apply, QtCore.SIGNAL(utf("clicked(bool)")), self.option__gap.setEnabled)
		QtCore.QObject.connect(self.option__gaps_apply, QtCore.SIGNAL(utf("clicked(bool)")), self.label_6.setEnabled)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(QtGui.QApplication.translate("Form", "Rv Control", None, QtGui.QApplication.UnicodeUTF8))
		self.groupBox.setTitle(QtGui.QApplication.translate("Form", "Play", None, QtGui.QApplication.UnicodeUTF8))
		self.button_play_all.setText(QtGui.QApplication.translate("Form", "Play All", None, QtGui.QApplication.UnicodeUTF8))
		self.button_play_selected.setText(QtGui.QApplication.translate("Form", "Play Selected", None, QtGui.QApplication.UnicodeUTF8))
		self.button_add_selected.setText(QtGui.QApplication.translate("Form", "Add Selected to Player", None, QtGui.QApplication.UnicodeUTF8))
		self.label_2.setText(QtGui.QApplication.translate("Form", "Double click shots action:", None, QtGui.QApplication.UnicodeUTF8))
		self.radioButton.setText(QtGui.QApplication.translate("Form", "Add to current player", None, QtGui.QApplication.UnicodeUTF8))
		self.radioButton_2.setText(QtGui.QApplication.translate("Form", "Launch in new player", None, QtGui.QApplication.UnicodeUTF8))
		self.groupBox_3.setTitle(QtGui.QApplication.translate("Form", "Playback Options", None, QtGui.QApplication.UnicodeUTF8))
		self.label_7.setText(QtGui.QApplication.translate("Form", "  Play Pre/Post Offset", None, QtGui.QApplication.UnicodeUTF8))
		self.label_5.setText(QtGui.QApplication.translate("Form", "  Insert gaps:", None, QtGui.QApplication.UnicodeUTF8))
		self.label_6.setText(QtGui.QApplication.translate("Form", " frames", None, QtGui.QApplication.UnicodeUTF8))
		self.label_4.setText(QtGui.QApplication.translate("Form", "  Only first ", None, QtGui.QApplication.UnicodeUTF8))
		self.label_3.setText(QtGui.QApplication.translate("Form", " frames", None, QtGui.QApplication.UnicodeUTF8))
		self.groupBox_2.setTitle(QtGui.QApplication.translate("Form", "Export Quicktime", None, QtGui.QApplication.UnicodeUTF8))
		self.options_individual_all.setText(QtGui.QApplication.translate("Form", "All shots individually", None, QtGui.QApplication.UnicodeUTF8))
		self.options_singleshots_selected.setText(QtGui.QApplication.translate("Form", "Selected shots individually", None, QtGui.QApplication.UnicodeUTF8))
		self.options_combined_all.setText(QtGui.QApplication.translate("Form", "All shots to one movie", None, QtGui.QApplication.UnicodeUTF8))
		self.options_combined_selected.setText(QtGui.QApplication.translate("Form", "Selected shots to one movie", None, QtGui.QApplication.UnicodeUTF8))
		self.checkBox.setText(QtGui.QApplication.translate("Form", "Use default paths/names", None, QtGui.QApplication.UnicodeUTF8))
		self.label.setText(QtGui.QApplication.translate("Form", "Name:", None, QtGui.QApplication.UnicodeUTF8))
		self.button_export_movie.setText(QtGui.QApplication.translate("Form", "Export Movie", None, QtGui.QApplication.UnicodeUTF8))
		self.groupBox_4.setTitle(QtGui.QApplication.translate("Form", "Misc", None, QtGui.QApplication.UnicodeUTF8))
		self.button_kill_rvs.setText(QtGui.QApplication.translate("Form", "Kill Running RVs", None, QtGui.QApplication.UnicodeUTF8))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

