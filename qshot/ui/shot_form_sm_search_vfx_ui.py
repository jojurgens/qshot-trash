
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_Form(object):
	def setupUi(self, Form):
		Form.setObjectName(_fromUtf8("Form"))

		Form.resize(187, 155)
		self.verticalLayout = QtGui.QVBoxLayout(Form)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.f_sm_vfx = ClearableLineEdit(Form)
		self.f_sm_vfx.setObjectName(_fromUtf8("f_sm_vfx"))

		self.verticalLayout.addWidget(self.f_sm_vfx)
		self.horizontalLayout_10 = QtGui.QHBoxLayout()
		self.horizontalLayout_10.setObjectName(_fromUtf8("horizontalLayout_10"))

		self.verticalLayout_13 = QtGui.QVBoxLayout()
		self.verticalLayout_13.setObjectName(_fromUtf8("verticalLayout_13"))

		self.f_vfx_chromakey = QtGui.QCheckBox(Form)
		self.f_vfx_chromakey.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_chromakey.setObjectName(_fromUtf8("f_vfx_chromakey"))

		self.verticalLayout_13.addWidget(self.f_vfx_chromakey)
		self.f_vfx_mattepainting = QtGui.QCheckBox(Form)
		self.f_vfx_mattepainting.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_mattepainting.setObjectName(_fromUtf8("f_vfx_mattepainting"))

		self.verticalLayout_13.addWidget(self.f_vfx_mattepainting)
		self.f_vfx_setextension = QtGui.QCheckBox(Form)
		self.f_vfx_setextension.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_setextension.setObjectName(_fromUtf8("f_vfx_setextension"))

		self.verticalLayout_13.addWidget(self.f_vfx_setextension)
		self.f_vfx_rigremoval = QtGui.QCheckBox(Form)
		self.f_vfx_rigremoval.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_rigremoval.setObjectName(_fromUtf8("f_vfx_rigremoval"))

		self.verticalLayout_13.addWidget(self.f_vfx_rigremoval)
		spacerItem = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_13.addItem(spacerItem)
		self.horizontalLayout_10.addLayout(self.verticalLayout_13)
		self.verticalLayout_14 = QtGui.QVBoxLayout()
		self.verticalLayout_14.setObjectName(_fromUtf8("verticalLayout_14"))

		self.f_vfx_roto = QtGui.QCheckBox(Form)
		self.f_vfx_roto.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_roto.setObjectName(_fromUtf8("f_vfx_roto"))

		self.verticalLayout_14.addWidget(self.f_vfx_roto)
		self.f_vfx_tracking = QtGui.QCheckBox(Form)
		self.f_vfx_tracking.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_tracking.setObjectName(_fromUtf8("f_vfx_tracking"))

		self.verticalLayout_14.addWidget(self.f_vfx_tracking)
		self.f_vfx_cg = QtGui.QCheckBox(Form)
		self.f_vfx_cg.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_cg.setObjectName(_fromUtf8("f_vfx_cg"))

		self.verticalLayout_14.addWidget(self.f_vfx_cg)
		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_14.addItem(spacerItem1)
		self.horizontalLayout_10.addLayout(self.verticalLayout_14)
		spacerItem2 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_10.addItem(spacerItem2)
		self.verticalLayout.addLayout(self.horizontalLayout_10)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(QtGui.QApplication.translate("Form", "Form", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_chromakey.setText(QtGui.QApplication.translate("Form", "Chroma Key", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_mattepainting.setText(QtGui.QApplication.translate("Form", "Matte Paint", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_setextension.setText(QtGui.QApplication.translate("Form", "Set Extension", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_rigremoval.setText(QtGui.QApplication.translate("Form", "Rig Removal", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_roto.setText(QtGui.QApplication.translate("Form", "Roto", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_tracking.setText(QtGui.QApplication.translate("Form", "Tracking", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_cg.setText(QtGui.QApplication.translate("Form", "CG", None, QtGui.QApplication.UnicodeUTF8))

from qshot.qt.widgets.lineEdit import ClearableLineEdit

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

