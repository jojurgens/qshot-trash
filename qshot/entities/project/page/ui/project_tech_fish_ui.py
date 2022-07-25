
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

		Form.resize(273, 879)
		self.verticalLayout = QtGui.QVBoxLayout(Form)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.groupBox_3 = QtGui.QGroupBox(Form)
		self.groupBox_3.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.groupBox_3.setObjectName(_fromUtf8("groupBox_3"))

		self.horizontalLayout = QtGui.QHBoxLayout(self.groupBox_3)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.groupBox_5 = QtGui.QGroupBox(self.groupBox_3)
		self.groupBox_5.setObjectName(_fromUtf8("groupBox_5"))

		self.verticalLayout_3 = QtGui.QVBoxLayout(self.groupBox_5)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.formLayout_5 = QtGui.QFormLayout()
		self.formLayout_5.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_5.setObjectName(_fromUtf8("formLayout_5"))

		self.assetsLabel = QtGui.QLabel(self.groupBox_5)
		self.assetsLabel.setObjectName(_fromUtf8("assetsLabel"))

		self.formLayout_5.setWidget(0, QtGui.QFormLayout.LabelRole, self.assetsLabel)
		self.assetsCheckBox = QtGui.QCheckBox(self.groupBox_5)
		self.assetsCheckBox.setObjectName(_fromUtf8("assetsCheckBox"))

		self.formLayout_5.setWidget(0, QtGui.QFormLayout.FieldRole, self.assetsCheckBox)
		self.sequencesLabel = QtGui.QLabel(self.groupBox_5)
		self.sequencesLabel.setObjectName(_fromUtf8("sequencesLabel"))

		self.formLayout_5.setWidget(1, QtGui.QFormLayout.LabelRole, self.sequencesLabel)
		self.sequencesCheckBox = QtGui.QCheckBox(self.groupBox_5)
		self.sequencesCheckBox.setObjectName(_fromUtf8("sequencesCheckBox"))

		self.formLayout_5.setWidget(1, QtGui.QFormLayout.FieldRole, self.sequencesCheckBox)
		self.shotsLabel = QtGui.QLabel(self.groupBox_5)
		self.shotsLabel.setObjectName(_fromUtf8("shotsLabel"))

		self.formLayout_5.setWidget(2, QtGui.QFormLayout.LabelRole, self.shotsLabel)
		self.shotsCheckBox = QtGui.QCheckBox(self.groupBox_5)
		self.shotsCheckBox.setObjectName(_fromUtf8("shotsCheckBox"))

		self.formLayout_5.setWidget(2, QtGui.QFormLayout.FieldRole, self.shotsCheckBox)
		self.versionsLabel_2 = QtGui.QLabel(self.groupBox_5)
		self.versionsLabel_2.setObjectName(_fromUtf8("versionsLabel_2"))

		self.formLayout_5.setWidget(3, QtGui.QFormLayout.LabelRole, self.versionsLabel_2)
		self.versionsCheckBox_2 = QtGui.QCheckBox(self.groupBox_5)
		self.versionsCheckBox_2.setObjectName(_fromUtf8("versionsCheckBox_2"))

		self.formLayout_5.setWidget(3, QtGui.QFormLayout.FieldRole, self.versionsCheckBox_2)
		self.hasTasksLabel = QtGui.QLabel(self.groupBox_5)
		self.hasTasksLabel.setObjectName(_fromUtf8("hasTasksLabel"))

		self.formLayout_5.setWidget(4, QtGui.QFormLayout.LabelRole, self.hasTasksLabel)
		self.hasTasksCheckBox = QtGui.QCheckBox(self.groupBox_5)
		self.hasTasksCheckBox.setObjectName(_fromUtf8("hasTasksCheckBox"))

		self.formLayout_5.setWidget(4, QtGui.QFormLayout.FieldRole, self.hasTasksCheckBox)
		self.versionsLabel = QtGui.QLabel(self.groupBox_5)
		self.versionsLabel.setObjectName(_fromUtf8("versionsLabel"))

		self.formLayout_5.setWidget(5, QtGui.QFormLayout.LabelRole, self.versionsLabel)
		self.versionsCheckBox = QtGui.QCheckBox(self.groupBox_5)
		self.versionsCheckBox.setObjectName(_fromUtf8("versionsCheckBox"))

		self.formLayout_5.setWidget(5, QtGui.QFormLayout.FieldRole, self.versionsCheckBox)
		self.galleryLabel = QtGui.QLabel(self.groupBox_5)
		self.galleryLabel.setObjectName(_fromUtf8("galleryLabel"))

		self.formLayout_5.setWidget(6, QtGui.QFormLayout.LabelRole, self.galleryLabel)
		self.galleryCheckBox = QtGui.QCheckBox(self.groupBox_5)
		self.galleryCheckBox.setObjectName(_fromUtf8("galleryCheckBox"))

		self.formLayout_5.setWidget(6, QtGui.QFormLayout.FieldRole, self.galleryCheckBox)
		self.overviewLabel = QtGui.QLabel(self.groupBox_5)
		self.overviewLabel.setObjectName(_fromUtf8("overviewLabel"))

		self.formLayout_5.setWidget(7, QtGui.QFormLayout.LabelRole, self.overviewLabel)
		self.overviewCheckBox = QtGui.QCheckBox(self.groupBox_5)
		self.overviewCheckBox.setObjectName(_fromUtf8("overviewCheckBox"))

		self.formLayout_5.setWidget(7, QtGui.QFormLayout.FieldRole, self.overviewCheckBox)
		self.takesLabel = QtGui.QLabel(self.groupBox_5)
		self.takesLabel.setObjectName(_fromUtf8("takesLabel"))

		self.formLayout_5.setWidget(8, QtGui.QFormLayout.LabelRole, self.takesLabel)
		self.takesCheckBox = QtGui.QCheckBox(self.groupBox_5)
		self.takesCheckBox.setObjectName(_fromUtf8("takesCheckBox"))

		self.formLayout_5.setWidget(8, QtGui.QFormLayout.FieldRole, self.takesCheckBox)
		self.verticalLayout_3.addLayout(self.formLayout_5)
		self.horizontalLayout.addWidget(self.groupBox_5)
		self.groupBox_4 = QtGui.QGroupBox(self.groupBox_3)
		self.groupBox_4.setObjectName(_fromUtf8("groupBox_4"))

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.groupBox_4)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.formLayout_4 = QtGui.QFormLayout()
		self.formLayout_4.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_4.setObjectName(_fromUtf8("formLayout_4"))

		self.assetsLabel_2 = QtGui.QLabel(self.groupBox_4)
		self.assetsLabel_2.setObjectName(_fromUtf8("assetsLabel_2"))

		self.formLayout_4.setWidget(0, QtGui.QFormLayout.LabelRole, self.assetsLabel_2)
		self.assetsCheckBox_2 = QtGui.QCheckBox(self.groupBox_4)
		self.assetsCheckBox_2.setObjectName(_fromUtf8("assetsCheckBox_2"))

		self.formLayout_4.setWidget(0, QtGui.QFormLayout.FieldRole, self.assetsCheckBox_2)
		self.hasTasksLabel_2 = QtGui.QLabel(self.groupBox_4)
		self.hasTasksLabel_2.setObjectName(_fromUtf8("hasTasksLabel_2"))

		self.formLayout_4.setWidget(4, QtGui.QFormLayout.LabelRole, self.hasTasksLabel_2)
		self.hasTasksCheckBox_2 = QtGui.QCheckBox(self.groupBox_4)
		self.hasTasksCheckBox_2.setObjectName(_fromUtf8("hasTasksCheckBox_2"))

		self.formLayout_4.setWidget(4, QtGui.QFormLayout.FieldRole, self.hasTasksCheckBox_2)
		self.versionsLabel_3 = QtGui.QLabel(self.groupBox_4)
		self.versionsLabel_3.setObjectName(_fromUtf8("versionsLabel_3"))

		self.formLayout_4.setWidget(5, QtGui.QFormLayout.LabelRole, self.versionsLabel_3)
		self.versionsCheckBox_3 = QtGui.QCheckBox(self.groupBox_4)
		self.versionsCheckBox_3.setObjectName(_fromUtf8("versionsCheckBox_3"))

		self.formLayout_4.setWidget(5, QtGui.QFormLayout.FieldRole, self.versionsCheckBox_3)
		self.fileBrowserLabel_2 = QtGui.QLabel(self.groupBox_4)
		self.fileBrowserLabel_2.setObjectName(_fromUtf8("fileBrowserLabel_2"))

		self.formLayout_4.setWidget(6, QtGui.QFormLayout.LabelRole, self.fileBrowserLabel_2)
		self.fileBrowserCheckBox_2 = QtGui.QCheckBox(self.groupBox_4)
		self.fileBrowserCheckBox_2.setObjectName(_fromUtf8("fileBrowserCheckBox_2"))

		self.formLayout_4.setWidget(6, QtGui.QFormLayout.FieldRole, self.fileBrowserCheckBox_2)
		self.galleryLabel_2 = QtGui.QLabel(self.groupBox_4)
		self.galleryLabel_2.setObjectName(_fromUtf8("galleryLabel_2"))

		self.formLayout_4.setWidget(7, QtGui.QFormLayout.LabelRole, self.galleryLabel_2)
		self.galleryCheckBox_2 = QtGui.QCheckBox(self.groupBox_4)
		self.galleryCheckBox_2.setObjectName(_fromUtf8("galleryCheckBox_2"))

		self.formLayout_4.setWidget(7, QtGui.QFormLayout.FieldRole, self.galleryCheckBox_2)
		self.overviewLabel_2 = QtGui.QLabel(self.groupBox_4)
		self.overviewLabel_2.setObjectName(_fromUtf8("overviewLabel_2"))

		self.formLayout_4.setWidget(8, QtGui.QFormLayout.LabelRole, self.overviewLabel_2)
		self.overviewCheckBox_2 = QtGui.QCheckBox(self.groupBox_4)
		self.overviewCheckBox_2.setObjectName(_fromUtf8("overviewCheckBox_2"))

		self.formLayout_4.setWidget(8, QtGui.QFormLayout.FieldRole, self.overviewCheckBox_2)
		self.sequencesLabel_2 = QtGui.QLabel(self.groupBox_4)
		self.sequencesLabel_2.setObjectName(_fromUtf8("sequencesLabel_2"))

		self.formLayout_4.setWidget(1, QtGui.QFormLayout.LabelRole, self.sequencesLabel_2)
		self.sequencesCheckBox_2 = QtGui.QCheckBox(self.groupBox_4)
		self.sequencesCheckBox_2.setObjectName(_fromUtf8("sequencesCheckBox_2"))

		self.formLayout_4.setWidget(1, QtGui.QFormLayout.FieldRole, self.sequencesCheckBox_2)
		self.shotsLabel_2 = QtGui.QLabel(self.groupBox_4)
		self.shotsLabel_2.setObjectName(_fromUtf8("shotsLabel_2"))

		self.formLayout_4.setWidget(2, QtGui.QFormLayout.LabelRole, self.shotsLabel_2)
		self.shotsCheckBox_2 = QtGui.QCheckBox(self.groupBox_4)
		self.shotsCheckBox_2.setObjectName(_fromUtf8("shotsCheckBox_2"))

		self.formLayout_4.setWidget(2, QtGui.QFormLayout.FieldRole, self.shotsCheckBox_2)
		self.versionsLabel_4 = QtGui.QLabel(self.groupBox_4)
		self.versionsLabel_4.setObjectName(_fromUtf8("versionsLabel_4"))

		self.formLayout_4.setWidget(3, QtGui.QFormLayout.LabelRole, self.versionsLabel_4)
		self.versionsCheckBox_4 = QtGui.QCheckBox(self.groupBox_4)
		self.versionsCheckBox_4.setObjectName(_fromUtf8("versionsCheckBox_4"))

		self.formLayout_4.setWidget(3, QtGui.QFormLayout.FieldRole, self.versionsCheckBox_4)
		self.verticalLayout_2.addLayout(self.formLayout_4)
		self.horizontalLayout.addWidget(self.groupBox_4)
		self.verticalLayout.addWidget(self.groupBox_3)
		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.label_4 = QtGui.QLabel(Form)
		self.label_4.setObjectName(_fromUtf8("label_4"))

		self.horizontalLayout_5.addWidget(self.label_4)
		self.checkBox_3 = QtGui.QCheckBox(Form)
		self.checkBox_3.setObjectName(_fromUtf8("checkBox_3"))

		self.horizontalLayout_5.addWidget(self.checkBox_3)
		self.checkBox_4 = QtGui.QCheckBox(Form)
		self.checkBox_4.setObjectName(_fromUtf8("checkBox_4"))

		self.horizontalLayout_5.addWidget(self.checkBox_4)
		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_5.addItem(spacerItem)
		self.verticalLayout.addLayout(self.horizontalLayout_5)
		self.groupBox = QtGui.QGroupBox(Form)
		self.groupBox.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.groupBox.setObjectName(_fromUtf8("groupBox"))

		self.verticalLayout_5 = QtGui.QVBoxLayout(self.groupBox)
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.formLayout = QtGui.QFormLayout()
		self.formLayout.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout.setObjectName(_fromUtf8("formLayout"))

		self.xlb_10 = QtGui.QLabel(self.groupBox)
		self.xlb_10.setMinimumSize(QtCore.QSize(74, 0))
		self.xlb_10.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_10.setObjectName(_fromUtf8("xlb_10"))

		self.formLayout.setWidget(0, QtGui.QFormLayout.LabelRole, self.xlb_10)
		self.comboBox_9 = QtGui.QComboBox(self.groupBox)
		self.comboBox_9.setEditable(True)
		self.comboBox_9.setObjectName(_fromUtf8("comboBox_9"))

		self.comboBox_9.addItem(_fromUtf8(""))
		self.comboBox_9.setItemText(0, _fromUtf8(""))
		self.comboBox_9.addItem(_fromUtf8(""))
		self.comboBox_9.addItem(_fromUtf8(""))
		self.comboBox_9.addItem(_fromUtf8(""))
		self.comboBox_9.addItem(_fromUtf8(""))
		self.formLayout.setWidget(0, QtGui.QFormLayout.FieldRole, self.comboBox_9)
		self.xlb_11 = QtGui.QLabel(self.groupBox)
		self.xlb_11.setMinimumSize(QtCore.QSize(74, 0))
		self.xlb_11.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_11.setObjectName(_fromUtf8("xlb_11"))

		self.formLayout.setWidget(1, QtGui.QFormLayout.LabelRole, self.xlb_11)
		self.comboBox_4 = QtGui.QComboBox(self.groupBox)
		self.comboBox_4.setEditable(True)
		self.comboBox_4.setObjectName(_fromUtf8("comboBox_4"))

		self.comboBox_4.addItem(_fromUtf8(""))
		self.comboBox_4.setItemText(0, _fromUtf8(""))
		self.comboBox_4.addItem(_fromUtf8(""))
		self.comboBox_4.addItem(_fromUtf8(""))
		self.comboBox_4.addItem(_fromUtf8(""))
		self.formLayout.setWidget(1, QtGui.QFormLayout.FieldRole, self.comboBox_4)
		self.subversionLabel = QtGui.QLabel(self.groupBox)
		self.subversionLabel.setMinimumSize(QtCore.QSize(74, 0))
		self.subversionLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.subversionLabel.setObjectName(_fromUtf8("subversionLabel"))

		self.formLayout.setWidget(2, QtGui.QFormLayout.LabelRole, self.subversionLabel)
		self.subversionCheckBox = QtGui.QCheckBox(self.groupBox)
		self.subversionCheckBox.setObjectName(_fromUtf8("subversionCheckBox"))

		self.formLayout.setWidget(2, QtGui.QFormLayout.FieldRole, self.subversionCheckBox)
		self.verticalLayout_5.addLayout(self.formLayout)
		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.verticalLayout_4 = QtGui.QVBoxLayout()
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.label = QtGui.QLabel(self.groupBox)
		self.label.setMinimumSize(QtCore.QSize(68, 0))
		self.label.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label.setObjectName(_fromUtf8("label"))

		self.verticalLayout_4.addWidget(self.label)
		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_4.addItem(spacerItem1)
		self.horizontalLayout_3.addLayout(self.verticalLayout_4)
		self.f_credits = QtGui.QPlainTextEdit(self.groupBox)
		self.f_credits.setMinimumSize(QtCore.QSize(0, 90))
		self.f_credits.setObjectName(_fromUtf8("f_credits"))

		self.horizontalLayout_3.addWidget(self.f_credits)
		self.verticalLayout_5.addLayout(self.horizontalLayout_3)
		self.verticalLayout.addWidget(self.groupBox)
		self.groupBox_2 = QtGui.QGroupBox(Form)
		self.groupBox_2.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.groupBox_2.setObjectName(_fromUtf8("groupBox_2"))

		self.verticalLayout_6 = QtGui.QVBoxLayout(self.groupBox_2)
		self.verticalLayout_6.setObjectName(_fromUtf8("verticalLayout_6"))

		self.formLayout_2 = QtGui.QFormLayout()
		self.formLayout_2.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_2.setObjectName(_fromUtf8("formLayout_2"))

		self.xlb_12 = QtGui.QLabel(self.groupBox_2)
		self.xlb_12.setMinimumSize(QtCore.QSize(68, 0))
		self.xlb_12.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_12.setObjectName(_fromUtf8("xlb_12"))

		self.formLayout_2.setWidget(0, QtGui.QFormLayout.LabelRole, self.xlb_12)
		self.f_crew_director_2 = QtGui.QLineEdit(self.groupBox_2)
		self.f_crew_director_2.setObjectName(_fromUtf8("f_crew_director_2"))

		self.formLayout_2.setWidget(0, QtGui.QFormLayout.FieldRole, self.f_crew_director_2)
		self.producerLabel_2 = QtGui.QLabel(self.groupBox_2)
		self.producerLabel_2.setMinimumSize(QtCore.QSize(68, 0))
		self.producerLabel_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.producerLabel_2.setObjectName(_fromUtf8("producerLabel_2"))

		self.formLayout_2.setWidget(2, QtGui.QFormLayout.LabelRole, self.producerLabel_2)
		self.comboBox_5 = QtGui.QComboBox(self.groupBox_2)
		self.comboBox_5.setEditable(True)
		self.comboBox_5.setObjectName(_fromUtf8("comboBox_5"))

		self.comboBox_5.addItem(_fromUtf8(""))
		self.comboBox_5.setItemText(0, _fromUtf8(""))
		self.comboBox_5.addItem(_fromUtf8(""))
		self.comboBox_5.addItem(_fromUtf8(""))
		self.comboBox_5.addItem(_fromUtf8(""))
		self.comboBox_5.addItem(_fromUtf8(""))
		self.comboBox_5.addItem(_fromUtf8(""))
		self.formLayout_2.setWidget(2, QtGui.QFormLayout.FieldRole, self.comboBox_5)
		self.supervisorLabel_2 = QtGui.QLabel(self.groupBox_2)
		self.supervisorLabel_2.setMinimumSize(QtCore.QSize(68, 0))
		self.supervisorLabel_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.supervisorLabel_2.setObjectName(_fromUtf8("supervisorLabel_2"))

		self.formLayout_2.setWidget(3, QtGui.QFormLayout.LabelRole, self.supervisorLabel_2)
		self.comboBox_6 = QtGui.QComboBox(self.groupBox_2)
		self.comboBox_6.setEditable(True)
		self.comboBox_6.setObjectName(_fromUtf8("comboBox_6"))

		self.comboBox_6.addItem(_fromUtf8(""))
		self.comboBox_6.setItemText(0, _fromUtf8(""))
		self.comboBox_6.addItem(_fromUtf8(""))
		self.comboBox_6.addItem(_fromUtf8(""))
		self.comboBox_6.addItem(_fromUtf8(""))
		self.formLayout_2.setWidget(3, QtGui.QFormLayout.FieldRole, self.comboBox_6)
		self.xlb_9 = QtGui.QLabel(self.groupBox_2)
		self.xlb_9.setMinimumSize(QtCore.QSize(68, 0))
		self.xlb_9.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_9.setObjectName(_fromUtf8("xlb_9"))

		self.formLayout_2.setWidget(4, QtGui.QFormLayout.LabelRole, self.xlb_9)
		self.comboBox_7 = QtGui.QComboBox(self.groupBox_2)
		self.comboBox_7.setEditable(True)
		self.comboBox_7.setObjectName(_fromUtf8("comboBox_7"))

		self.comboBox_7.addItem(_fromUtf8(""))
		self.comboBox_7.addItem(_fromUtf8(""))
		self.comboBox_7.addItem(_fromUtf8(""))
		self.formLayout_2.setWidget(4, QtGui.QFormLayout.FieldRole, self.comboBox_7)
		self.productionMngLabel_2 = QtGui.QLabel(self.groupBox_2)
		self.productionMngLabel_2.setMinimumSize(QtCore.QSize(68, 0))
		self.productionMngLabel_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.productionMngLabel_2.setObjectName(_fromUtf8("productionMngLabel_2"))

		self.formLayout_2.setWidget(5, QtGui.QFormLayout.LabelRole, self.productionMngLabel_2)
		self.f_crew_production_manager_2 = QtGui.QLineEdit(self.groupBox_2)
		self.f_crew_production_manager_2.setObjectName(_fromUtf8("f_crew_production_manager_2"))

		self.formLayout_2.setWidget(5, QtGui.QFormLayout.FieldRole, self.f_crew_production_manager_2)
		self.xlb_13 = QtGui.QLabel(self.groupBox_2)
		self.xlb_13.setMinimumSize(QtCore.QSize(68, 0))
		self.xlb_13.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_13.setObjectName(_fromUtf8("xlb_13"))

		self.formLayout_2.setWidget(1, QtGui.QFormLayout.LabelRole, self.xlb_13)
		self.comboBox_8 = QtGui.QComboBox(self.groupBox_2)
		self.comboBox_8.setEditable(True)
		self.comboBox_8.setObjectName(_fromUtf8("comboBox_8"))

		self.comboBox_8.addItem(_fromUtf8(""))
		self.comboBox_8.setItemText(0, _fromUtf8(""))
		self.comboBox_8.addItem(_fromUtf8(""))
		self.formLayout_2.setWidget(1, QtGui.QFormLayout.FieldRole, self.comboBox_8)
		self.verticalLayout_6.addLayout(self.formLayout_2)
		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.verticalLayout_7 = QtGui.QVBoxLayout()
		self.verticalLayout_7.setObjectName(_fromUtf8("verticalLayout_7"))

		self.label_2 = QtGui.QLabel(self.groupBox_2)
		self.label_2.setMinimumSize(QtCore.QSize(68, 0))
		self.label_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_2.setObjectName(_fromUtf8("label_2"))

		self.verticalLayout_7.addWidget(self.label_2)
		spacerItem2 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_7.addItem(spacerItem2)
		self.horizontalLayout_4.addLayout(self.verticalLayout_7)
		self.f_credits_2 = QtGui.QPlainTextEdit(self.groupBox_2)
		self.f_credits_2.setMinimumSize(QtCore.QSize(0, 90))
		self.f_credits_2.setObjectName(_fromUtf8("f_credits_2"))

		self.horizontalLayout_4.addWidget(self.f_credits_2)
		self.verticalLayout_6.addLayout(self.horizontalLayout_4)
		self.verticalLayout.addWidget(self.groupBox_2)

		self.retranslateUi(Form)
		self.comboBox_9.setCurrentIndex(0)
		self.comboBox_4.setCurrentIndex(0)
		self.comboBox_5.setCurrentIndex(3)
		self.comboBox_6.setCurrentIndex(1)
		self.comboBox_7.setCurrentIndex(2)
		self.comboBox_8.setCurrentIndex(1)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(QtGui.QApplication.translate("Form", "Form", None, QtGui.QApplication.UnicodeUTF8))
		self.groupBox_3.setTitle(QtGui.QApplication.translate("Form", "qShot gui", None, QtGui.QApplication.UnicodeUTF8))
		self.groupBox_5.setTitle(QtGui.QApplication.translate("Form", "Main Pages", None, QtGui.QApplication.UnicodeUTF8))
		self.assetsLabel.setText(QtGui.QApplication.translate("Form", "Assets", None, QtGui.QApplication.UnicodeUTF8))
		self.sequencesLabel.setText(QtGui.QApplication.translate("Form", "Sequences", None, QtGui.QApplication.UnicodeUTF8))
		self.shotsLabel.setText(QtGui.QApplication.translate("Form", "Shots", None, QtGui.QApplication.UnicodeUTF8))
		self.versionsLabel_2.setText(QtGui.QApplication.translate("Form", "Versions", None, QtGui.QApplication.UnicodeUTF8))
		self.hasTasksLabel.setText(QtGui.QApplication.translate("Form", "Tasks", None, QtGui.QApplication.UnicodeUTF8))
		self.versionsLabel.setText(QtGui.QApplication.translate("Form", "Versions", None, QtGui.QApplication.UnicodeUTF8))
		self.galleryLabel.setText(QtGui.QApplication.translate("Form", "Gallery", None, QtGui.QApplication.UnicodeUTF8))
		self.overviewLabel.setText(QtGui.QApplication.translate("Form", "Overview", None, QtGui.QApplication.UnicodeUTF8))
		self.takesLabel.setText(QtGui.QApplication.translate("Form", "Takes", None, QtGui.QApplication.UnicodeUTF8))
		self.groupBox_4.setTitle(QtGui.QApplication.translate("Form", "SubTabs", None, QtGui.QApplication.UnicodeUTF8))
		self.assetsLabel_2.setText(QtGui.QApplication.translate("Form", "Assets", None, QtGui.QApplication.UnicodeUTF8))
		self.hasTasksLabel_2.setText(QtGui.QApplication.translate("Form", "Tasks", None, QtGui.QApplication.UnicodeUTF8))
		self.versionsLabel_3.setText(QtGui.QApplication.translate("Form", "Versions", None, QtGui.QApplication.UnicodeUTF8))
		self.fileBrowserLabel_2.setText(QtGui.QApplication.translate("Form", "FileBrowser", None, QtGui.QApplication.UnicodeUTF8))
		self.galleryLabel_2.setText(QtGui.QApplication.translate("Form", "Gallery", None, QtGui.QApplication.UnicodeUTF8))
		self.overviewLabel_2.setText(QtGui.QApplication.translate("Form", "Takes", None, QtGui.QApplication.UnicodeUTF8))
		self.sequencesLabel_2.setText(QtGui.QApplication.translate("Form", "Sequences", None, QtGui.QApplication.UnicodeUTF8))
		self.shotsLabel_2.setText(QtGui.QApplication.translate("Form", "Shots", None, QtGui.QApplication.UnicodeUTF8))
		self.versionsLabel_4.setText(QtGui.QApplication.translate("Form", "Versions", None, QtGui.QApplication.UnicodeUTF8))
		self.label_4.setText(QtGui.QApplication.translate("Form", "Task Summary Window", None, QtGui.QApplication.UnicodeUTF8))
		self.checkBox_3.setText(QtGui.QApplication.translate("Form", "Assets", None, QtGui.QApplication.UnicodeUTF8))
		self.checkBox_4.setText(QtGui.QApplication.translate("Form", "Shots", None, QtGui.QApplication.UnicodeUTF8))
		self.groupBox.setTitle(QtGui.QApplication.translate("Form", "Pipeline", None, QtGui.QApplication.UnicodeUTF8))
		self.xlb_10.setText(QtGui.QApplication.translate("Form", "Shot/Sequence", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_9.setItemText(1, QtGui.QApplication.translate("Form", "Sequence/Shot", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_9.setItemText(2, QtGui.QApplication.translate("Form", "Shot", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_9.setItemText(3, QtGui.QApplication.translate("Form", "Episode/Shot", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_9.setItemText(4, QtGui.QApplication.translate("Form", "Episode/Sequence/Shot", None, QtGui.QApplication.UnicodeUTF8))
		self.xlb_11.setText(QtGui.QApplication.translate("Form", "Fps", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_4.setItemText(1, QtGui.QApplication.translate("Form", "24", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_4.setItemText(2, QtGui.QApplication.translate("Form", "25", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_4.setItemText(3, QtGui.QApplication.translate("Form", "30", None, QtGui.QApplication.UnicodeUTF8))
		self.subversionLabel.setText(QtGui.QApplication.translate("Form", "Subversion", None, QtGui.QApplication.UnicodeUTF8))
		self.label.setText(QtGui.QApplication.translate("Form", "Other", None, QtGui.QApplication.UnicodeUTF8))
		self.groupBox_2.setTitle(QtGui.QApplication.translate("Form", "Program Versions", None, QtGui.QApplication.UnicodeUTF8))
		self.xlb_12.setText(QtGui.QApplication.translate("Form", "Arnold", None, QtGui.QApplication.UnicodeUTF8))
		self.producerLabel_2.setText(QtGui.QApplication.translate("Form", "Maya", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_5.setItemText(1, QtGui.QApplication.translate("Form", "Maya 8.5", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_5.setItemText(2, QtGui.QApplication.translate("Form", "Maya 2011", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_5.setItemText(3, QtGui.QApplication.translate("Form", "Maya 2014", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_5.setItemText(4, QtGui.QApplication.translate("Form", "Maya 2015", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_5.setItemText(5, QtGui.QApplication.translate("Form", "Maya 2016", None, QtGui.QApplication.UnicodeUTF8))
		self.supervisorLabel_2.setText(QtGui.QApplication.translate("Form", "qShot", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_6.setItemText(1, QtGui.QApplication.translate("Form", "qShot 1.6.5", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_6.setItemText(2, QtGui.QApplication.translate("Form", "qShot 2.0", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_6.setItemText(3, QtGui.QApplication.translate("Form", "qShot 2.2", None, QtGui.QApplication.UnicodeUTF8))
		self.xlb_9.setText(QtGui.QApplication.translate("Form", "Nuke", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_7.setItemText(0, QtGui.QApplication.translate("Form", "Nuke 6x", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_7.setItemText(1, QtGui.QApplication.translate("Form", "Nuke 7v04", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_7.setItemText(2, QtGui.QApplication.translate("Form", "Nuke 7v08", None, QtGui.QApplication.UnicodeUTF8))
		self.productionMngLabel_2.setText(QtGui.QApplication.translate("Form", "RealFlow", None, QtGui.QApplication.UnicodeUTF8))
		self.xlb_13.setText(QtGui.QApplication.translate("Form", "Mtoa", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_8.setItemText(1, QtGui.QApplication.translate("Form", "mtoa_0.14.5_2012_24_01", None, QtGui.QApplication.UnicodeUTF8))
		self.label_2.setText(QtGui.QApplication.translate("Form", "Other", None, QtGui.QApplication.UnicodeUTF8))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

