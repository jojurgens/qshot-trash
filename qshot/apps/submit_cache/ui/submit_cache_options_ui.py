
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
		Form.resize(199, 296)

		self.verticalLayout_3 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_3.setMargin(0)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.line = QtGui.QFrame(Form)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))
		self.verticalLayout_3.addWidget(self.line)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.preset_all = QtGui.QRadioButton(Form)
		self.preset_all.setChecked(True)
		self.preset_all.setObjectName(_fromUtf8("preset_all"))
		self.horizontalLayout.addWidget(self.preset_all)

		self.preset_anim = QtGui.QRadioButton(Form)
		self.preset_anim.setObjectName(_fromUtf8("preset_anim"))
		self.horizontalLayout.addWidget(self.preset_anim)

		self.preset_cfx = QtGui.QRadioButton(Form)
		self.preset_cfx.setObjectName(_fromUtf8("preset_cfx"))
		self.horizontalLayout.addWidget(self.preset_cfx)

		self.preset_none = QtGui.QRadioButton(Form)
		self.preset_none.setObjectName(_fromUtf8("preset_none"))
		self.horizontalLayout.addWidget(self.preset_none)
		self.verticalLayout_3.addLayout(self.horizontalLayout)

		self.groupBox = QtGui.QGroupBox(Form)
		self.groupBox.setObjectName(_fromUtf8("groupBox"))

		self.verticalLayout = QtGui.QVBoxLayout(self.groupBox)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.anim__cache = QtGui.QCheckBox(self.groupBox)
		self.anim__cache.setObjectName(_fromUtf8("anim__cache"))
		self.verticalLayout.addWidget(self.anim__cache)

		self.anim__cacherender = QtGui.QCheckBox(self.groupBox)
		self.anim__cacherender.setObjectName(_fromUtf8("anim__cacherender"))
		self.verticalLayout.addWidget(self.anim__cacherender)
		self.verticalLayout_3.addWidget(self.groupBox)

		self.groupBox_2 = QtGui.QGroupBox(Form)
		self.groupBox_2.setObjectName(_fromUtf8("groupBox_2"))

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.groupBox_2)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.cfx__runup = QtGui.QCheckBox(self.groupBox_2)
		self.cfx__runup.setObjectName(_fromUtf8("cfx__runup"))
		self.verticalLayout_2.addWidget(self.cfx__runup)

		self.cfx__clothsim = QtGui.QCheckBox(self.groupBox_2)
		self.cfx__clothsim.setObjectName(_fromUtf8("cfx__clothsim"))
		self.verticalLayout_2.addWidget(self.cfx__clothsim)

		self.cfx__hairsim = QtGui.QCheckBox(self.groupBox_2)
		self.cfx__hairsim.setObjectName(_fromUtf8("cfx__hairsim"))
		self.verticalLayout_2.addWidget(self.cfx__hairsim)

		self.cfx__wrap = QtGui.QCheckBox(self.groupBox_2)
		self.cfx__wrap.setObjectName(_fromUtf8("cfx__wrap"))
		self.verticalLayout_2.addWidget(self.cfx__wrap)

		self.cfx__groomexport = QtGui.QCheckBox(self.groupBox_2)
		self.cfx__groomexport.setObjectName(_fromUtf8("cfx__groomexport"))
		self.verticalLayout_2.addWidget(self.cfx__groomexport)

		self.cfx__slaprender = QtGui.QCheckBox(self.groupBox_2)
		self.cfx__slaprender.setObjectName(_fromUtf8("cfx__slaprender"))
		self.verticalLayout_2.addWidget(self.cfx__slaprender)
		self.verticalLayout_3.addWidget(self.groupBox_2)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.preset_all.setText(_translate("Form", "All", None))
		self.preset_anim.setText(_translate("Form", "Anim", None))
		self.preset_cfx.setText(_translate("Form", "Cfx", None))
		self.preset_none.setText(_translate("Form", "None", None))
		self.groupBox.setTitle(_translate("Form", "AnimCache", None))
		self.anim__cache.setText(_translate("Form", "AnimCache (USD pool/delta)", None))
		self.anim__cacherender.setText(_translate("Form", "AnimCache Render", None))
		self.groupBox_2.setTitle(_translate("Form", "Cfx", None))
		self.cfx__runup.setText(_translate("Form", "Custom Runup from Anim", None))
		self.cfx__clothsim.setText(_translate("Form", "Cloth Sim", None))
		self.cfx__hairsim.setText(_translate("Form", "Hair Sim", None))
		self.cfx__wrap.setText(_translate("Form", "Wrap", None))
		self.cfx__groomexport.setText(_translate("Form", "Groom Export", None))
		self.cfx__slaprender.setText(_translate("Form", "SlapRender", None))


if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

