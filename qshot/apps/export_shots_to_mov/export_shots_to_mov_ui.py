
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_Form(object):
	def setupUi(self, Form):
		Form.setObjectName(_fromUtf8("Form"))

		Form.resize(227, 290)
		self.verticalLayout_4 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.label = QtGui.QLabel(Form)
		self.label.setObjectName(_fromUtf8("label"))

		self.horizontalLayout_2.addWidget(self.label)
		self.project_knutsen = QtGui.QRadioButton(Form)
		self.project_knutsen.setChecked(True)
		self.project_knutsen.setObjectName(_fromUtf8("project_knutsen"))

		self.horizontalLayout_2.addWidget(self.project_knutsen)
		self.project_solan2 = QtGui.QRadioButton(Form)
		self.project_solan2.setObjectName(_fromUtf8("project_solan2"))

		self.horizontalLayout_2.addWidget(self.project_solan2)
		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem)
		self.verticalLayout_4.addLayout(self.horizontalLayout_2)
		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.groupBox = QtGui.QGroupBox(Form)
		self.groupBox.setObjectName(_fromUtf8("groupBox"))

		self.verticalLayout = QtGui.QVBoxLayout(self.groupBox)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.knutsen_step_layout = QtGui.QCheckBox(self.groupBox)
		self.knutsen_step_layout.setObjectName(_fromUtf8("knutsen_step_layout"))

		self.verticalLayout.addWidget(self.knutsen_step_layout)
		self.knutsen_step_block = QtGui.QCheckBox(self.groupBox)
		self.knutsen_step_block.setChecked(True)
		self.knutsen_step_block.setObjectName(_fromUtf8("knutsen_step_block"))

		self.verticalLayout.addWidget(self.knutsen_step_block)
		self.knutsen_step_anim = QtGui.QCheckBox(self.groupBox)
		self.knutsen_step_anim.setChecked(True)
		self.knutsen_step_anim.setObjectName(_fromUtf8("knutsen_step_anim"))

		self.verticalLayout.addWidget(self.knutsen_step_anim)
		self.knutsen_step_render = QtGui.QCheckBox(self.groupBox)
		self.knutsen_step_render.setChecked(True)
		self.knutsen_step_render.setObjectName(_fromUtf8("knutsen_step_render"))

		self.verticalLayout.addWidget(self.knutsen_step_render)
		self.knutsen_step_comp = QtGui.QCheckBox(self.groupBox)
		self.knutsen_step_comp.setChecked(True)
		self.knutsen_step_comp.setObjectName(_fromUtf8("knutsen_step_comp"))

		self.verticalLayout.addWidget(self.knutsen_step_comp)
		self.horizontalLayout.addWidget(self.groupBox)
		self.groupBox_2 = QtGui.QGroupBox(Form)
		self.groupBox_2.setEnabled(False)
		self.groupBox_2.setObjectName(_fromUtf8("groupBox_2"))

		self.verticalLayout_3 = QtGui.QVBoxLayout(self.groupBox_2)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.solan_step_comp = QtGui.QCheckBox(self.groupBox_2)
		self.solan_step_comp.setChecked(True)
		self.solan_step_comp.setObjectName(_fromUtf8("solan_step_comp"))

		self.verticalLayout_3.addWidget(self.solan_step_comp)
		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_3.addItem(spacerItem1)
		self.horizontalLayout.addWidget(self.groupBox_2)
		self.verticalLayout_4.addLayout(self.horizontalLayout)
		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.do_new = QtGui.QCheckBox(Form)
		self.do_new.setEnabled(False)
		self.do_new.setChecked(True)
		self.do_new.setObjectName(_fromUtf8("do_new"))

		self.verticalLayout_2.addWidget(self.do_new)
		self.do_update = QtGui.QCheckBox(Form)
		self.do_update.setEnabled(False)
		self.do_update.setChecked(True)
		self.do_update.setObjectName(_fromUtf8("do_update"))

		self.verticalLayout_2.addWidget(self.do_update)
		self.do_all = QtGui.QCheckBox(Form)
		self.do_all.setEnabled(False)
		self.do_all.setObjectName(_fromUtf8("do_all"))

		self.verticalLayout_2.addWidget(self.do_all)
		self.verticalLayout_4.addLayout(self.verticalLayout_2)
		self.buttonBox = QtGui.QDialogButtonBox(Form)
		self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel|QtGui.QDialogButtonBox.Ok)
		self.buttonBox.setObjectName(_fromUtf8("buttonBox"))

		self.verticalLayout_4.addWidget(self.buttonBox)

		self.retranslateUi(Form)
		QtCore.QObject.connect(self.project_knutsen, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.groupBox.setEnabled)
		QtCore.QObject.connect(self.project_solan2, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.groupBox_2.setEnabled)
		QtCore.QObject.connect(self.project_solan2, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.groupBox.setDisabled)
		QtCore.QObject.connect(self.project_knutsen, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.groupBox_2.setDisabled)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(QtGui.QApplication.translate("Form", "Export Quicktime", None, QtGui.QApplication.UnicodeUTF8))
		self.label.setText(QtGui.QApplication.translate("Form", "Project:", None, QtGui.QApplication.UnicodeUTF8))
		self.project_knutsen.setText(QtGui.QApplication.translate("Form", "Knutsen", None, QtGui.QApplication.UnicodeUTF8))
		self.project_solan2.setText(QtGui.QApplication.translate("Form", "Solan 2", None, QtGui.QApplication.UnicodeUTF8))
		self.groupBox.setTitle(QtGui.QApplication.translate("Form", "Knutsen Steps", None, QtGui.QApplication.UnicodeUTF8))
		self.knutsen_step_layout.setText(QtGui.QApplication.translate("Form", "Layout", None, QtGui.QApplication.UnicodeUTF8))
		self.knutsen_step_block.setText(QtGui.QApplication.translate("Form", "Block", None, QtGui.QApplication.UnicodeUTF8))
		self.knutsen_step_anim.setText(QtGui.QApplication.translate("Form", "Anim", None, QtGui.QApplication.UnicodeUTF8))
		self.knutsen_step_render.setText(QtGui.QApplication.translate("Form", "Render", None, QtGui.QApplication.UnicodeUTF8))
		self.knutsen_step_comp.setText(QtGui.QApplication.translate("Form", "Comp", None, QtGui.QApplication.UnicodeUTF8))
		self.groupBox_2.setTitle(QtGui.QApplication.translate("Form", "Solan Steps", None, QtGui.QApplication.UnicodeUTF8))
		self.solan_step_comp.setText(QtGui.QApplication.translate("Form", "Comp", None, QtGui.QApplication.UnicodeUTF8))
		self.do_new.setText(QtGui.QApplication.translate("Form", "Create New", None, QtGui.QApplication.UnicodeUTF8))
		self.do_update.setText(QtGui.QApplication.translate("Form", "Update Existing", None, QtGui.QApplication.UnicodeUTF8))
		self.do_all.setText(QtGui.QApplication.translate("Form", "Update ALL", None, QtGui.QApplication.UnicodeUTF8))


if __name__ == "__main__":
	import sys
	qapp = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(qapp.exec_())

