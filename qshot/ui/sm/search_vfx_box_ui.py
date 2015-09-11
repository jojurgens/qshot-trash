
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
_translate = tr
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_Form(object):
	def setupUi(self, Form):
		Form.setObjectName(_fromUtf8("Form"))

		Form.resize(212, 218)
		self.verticalLayout = QtGui.QVBoxLayout(Form)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.f_sm_vfx = ClearableLineEdit(Form)
		self.f_sm_vfx.setObjectName(_fromUtf8("f_sm_vfx"))

		self.verticalLayout.addWidget(self.f_sm_vfx)
		self.f_sm_mattepaint = ComboBox(Form)
		self.f_sm_mattepaint.setEditable(True)
		self.f_sm_mattepaint.setObjectName(_fromUtf8("f_sm_mattepaint"))

		self.f_sm_mattepaint.addItem(_fromUtf8(""))
		self.f_sm_mattepaint.setItemText(0, _fromUtf8(""))
		self.f_sm_mattepaint.addItem(_fromUtf8(""))
		self.f_sm_mattepaint.addItem(_fromUtf8(""))
		self.f_sm_mattepaint.addItem(_fromUtf8(""))
		self.verticalLayout.addWidget(self.f_sm_mattepaint)
		self.horizontalLayout_10 = QtGui.QHBoxLayout()
		self.horizontalLayout_10.setObjectName(_fromUtf8("horizontalLayout_10"))

		self.verticalLayout_13 = QtGui.QVBoxLayout()
		self.verticalLayout_13.setObjectName(_fromUtf8("verticalLayout_13"))

		self.f_vfx_chromakey = QtGui.QCheckBox(Form)
		self.f_vfx_chromakey.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_chromakey.setObjectName(_fromUtf8("f_vfx_chromakey"))

		self.verticalLayout_13.addWidget(self.f_vfx_chromakey)
		self.f_vfx_setextension = QtGui.QCheckBox(Form)
		self.f_vfx_setextension.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_setextension.setObjectName(_fromUtf8("f_vfx_setextension"))

		self.verticalLayout_13.addWidget(self.f_vfx_setextension)
		self.f_vfx_rigremoval = QtGui.QCheckBox(Form)
		self.f_vfx_rigremoval.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_rigremoval.setObjectName(_fromUtf8("f_vfx_rigremoval"))

		self.verticalLayout_13.addWidget(self.f_vfx_rigremoval)
		self.f_vfx_cg = QtGui.QCheckBox(Form)
		self.f_vfx_cg.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_cg.setObjectName(_fromUtf8("f_vfx_cg"))

		self.verticalLayout_13.addWidget(self.f_vfx_cg)
		self.f_vfx_deflicker = QtGui.QCheckBox(Form)
		self.f_vfx_deflicker.setObjectName(_fromUtf8("f_vfx_deflicker"))

		self.verticalLayout_13.addWidget(self.f_vfx_deflicker)
		self.f_vfx_backdrop = QtGui.QCheckBox(Form)
		self.f_vfx_backdrop.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_backdrop.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_backdrop.setObjectName(_fromUtf8("f_vfx_backdrop"))

		self.verticalLayout_13.addWidget(self.f_vfx_backdrop)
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
		self.f_vfx_prep = QtGui.QCheckBox(Form)
		self.f_vfx_prep.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_prep.setObjectName(_fromUtf8("f_vfx_prep"))

		self.verticalLayout_14.addWidget(self.f_vfx_prep)
		self.f_vfx_comp = QtGui.QCheckBox(Form)
		self.f_vfx_comp.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_comp.setObjectName(_fromUtf8("f_vfx_comp"))

		self.verticalLayout_14.addWidget(self.f_vfx_comp)
		self.f_vfx_5k = QtGui.QCheckBox(Form)
		self.f_vfx_5k.setObjectName(_fromUtf8("f_vfx_5k"))

		self.verticalLayout_14.addWidget(self.f_vfx_5k)
		self.f_vfx_mattepainting = QtGui.QCheckBox(Form)
		self.f_vfx_mattepainting.setFocusPolicy(QtCore.Qt.NoFocus)
		self.f_vfx_mattepainting.setStyleSheet(_fromUtf8("font-size: 8pt"))
		self.f_vfx_mattepainting.setObjectName(_fromUtf8("f_vfx_mattepainting"))

		self.verticalLayout_14.addWidget(self.f_vfx_mattepainting)
		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_14.addItem(spacerItem1)
		self.horizontalLayout_10.addLayout(self.verticalLayout_14)
		spacerItem2 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_10.addItem(spacerItem2)
		self.verticalLayout.addLayout(self.horizontalLayout_10)
		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.label_2 = QtGui.QLabel(Form)
		self.label_2.setObjectName(_fromUtf8("label_2"))

		self.horizontalLayout_2.addWidget(self.label_2)
		self.rb_match_all = QtGui.QRadioButton(Form)
		self.rb_match_all.setChecked(True)
		self.rb_match_all.setObjectName(_fromUtf8("rb_match_all"))

		self.horizontalLayout_2.addWidget(self.rb_match_all)
		self.rb_match_any = QtGui.QRadioButton(Form)
		self.rb_match_any.setObjectName(_fromUtf8("rb_match_any"))

		self.horizontalLayout_2.addWidget(self.rb_match_any)
		self.combo_comparison = QtGui.QComboBox(Form)
		self.combo_comparison.setObjectName(_fromUtf8("combo_comparison"))

		self.combo_comparison.addItem(_fromUtf8(""))
		self.combo_comparison.addItem(_fromUtf8(""))
		self.horizontalLayout_2.addWidget(self.combo_comparison)
		spacerItem3 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem3)
		self.verticalLayout.addLayout(self.horizontalLayout_2)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(QtGui.QApplication.translate("Form", "Form", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_mattepaint.setItemText(1, QtGui.QApplication.translate("Form", "Good Painting", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_mattepaint.setItemText(2, QtGui.QApplication.translate("Form", "Bad Painting", None, QtGui.QApplication.UnicodeUTF8))
		self.f_sm_mattepaint.setItemText(3, QtGui.QApplication.translate("Form", "Ugly Painting", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_chromakey.setText(QtGui.QApplication.translate("Form", "Chroma Key", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_setextension.setText(QtGui.QApplication.translate("Form", "Set Extension", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_rigremoval.setText(QtGui.QApplication.translate("Form", "Rig Removal", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_cg.setText(QtGui.QApplication.translate("Form", "CG", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_deflicker.setText(QtGui.QApplication.translate("Form", "Deflicker", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_backdrop.setText(QtGui.QApplication.translate("Form", "Backdrop", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_roto.setText(QtGui.QApplication.translate("Form", "Roto", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_tracking.setText(QtGui.QApplication.translate("Form", "Tracking", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_prep.setText(QtGui.QApplication.translate("Form", "Prep", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_comp.setText(QtGui.QApplication.translate("Form", "Comp", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_5k.setText(QtGui.QApplication.translate("Form", "5k", None, QtGui.QApplication.UnicodeUTF8))
		self.f_vfx_mattepainting.setText(QtGui.QApplication.translate("Form", "Mattepaint", None, QtGui.QApplication.UnicodeUTF8))
		self.label_2.setText(QtGui.QApplication.translate("Form", "Match", None, QtGui.QApplication.UnicodeUTF8))
		self.rb_match_all.setToolTip(QtGui.QApplication.translate("Form", "Find shots matching ALL the selected checkboxes", None, QtGui.QApplication.UnicodeUTF8))
		self.rb_match_all.setStatusTip(QtGui.QApplication.translate("Form", "Find shots matching ALL the selected checkboxes", None, QtGui.QApplication.UnicodeUTF8))
		self.rb_match_all.setText(QtGui.QApplication.translate("Form", "All", None, QtGui.QApplication.UnicodeUTF8))
		self.rb_match_any.setToolTip(QtGui.QApplication.translate("Form", "Find shots matching ANY of the selected checkboxes", None, QtGui.QApplication.UnicodeUTF8))
		self.rb_match_any.setStatusTip(QtGui.QApplication.translate("Form", "Find shots matching ANY of the selected checkboxes", None, QtGui.QApplication.UnicodeUTF8))
		self.rb_match_any.setText(QtGui.QApplication.translate("Form", "Any", None, QtGui.QApplication.UnicodeUTF8))
		self.combo_comparison.setToolTip(QtGui.QApplication.translate("Form", "<b>is:</b> Find shots matching the selected checkboxes. <br><b>is not:</b>  Find shots NOT matching selected boxes.", None, QtGui.QApplication.UnicodeUTF8))
		self.combo_comparison.setStatusTip(QtGui.QApplication.translate("Form", "IS: Find shots matching the selected checkboxes. IS NOT: Find shots NOT matching selected boxes.", None, QtGui.QApplication.UnicodeUTF8))
		self.combo_comparison.setItemText(0, QtGui.QApplication.translate("Form", "is", None, QtGui.QApplication.UnicodeUTF8))
		self.combo_comparison.setItemText(1, QtGui.QApplication.translate("Form", "is not", None, QtGui.QApplication.UnicodeUTF8))

from qshot.qt.widgets.lineEdit import ClearableLineEdit
from qshot.gui.pages.details_widgets import ComboBox

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

