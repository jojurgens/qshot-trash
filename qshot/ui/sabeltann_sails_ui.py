
from qshot.qsix import unicode
from qshot import PACKAGE_ROOT
from qshot.qt import QtCore, QtGui
from qshot.qsix import unicode
def tr(x, text, *xxx):
	return text

_translate = tr

utf8 = unicode

utf = unicode

_fromUtf8 = unicode

class Ui_Dialog(object):

	def __getitem__(self, key):
		return self.__dict__[key]

	def setupUi(self, Dialog):
		Dialog.setObjectName(_fromUtf8("Dialog"))
		Dialog.resize(700, 479)

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("../../icons/icons/sailboat.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		Dialog.setWindowIcon(icon)

		self.label = QtGui.QLabel(Dialog)
		self.label.setGeometry(QtCore.QRect(0, 0, 701, 481))
		self.label.setText(_fromUtf8(""))
		self.label.setPixmap(QtGui.QPixmap(_fromUtf8("sabeltann_sails.png")))
		self.label.setObjectName(_fromUtf8("label"))

		self.w_c = QtGui.QPushButton(Dialog)
		self.w_c.setEnabled(True)
		self.w_c.setGeometry(QtCore.QRect(180, 290, 41, 41))
		self.w_c.setMaximumSize(QtCore.QSize(41, 41))
		self.w_c.setStyleSheet(_fromUtf8("QPushButton {\n"
"  padding: 7px;\n"
"  font-weight: bold;\n"
"  font-size:15px;\n"
"  background: red;\n"
"  color: #FFF;\n"
"  border-radius: 4px;\n"
" }\n"
"QPushButton::checked {\n"
"  background: orange;\n"
"  color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"  background: darkgrey;\n"
"  color: grey;\n"
" }"))
		self.w_c.setCheckable(True)
		self.w_c.setChecked(True)
		self.w_c.setObjectName(_fromUtf8("w_c"))

		self.w_b = QtGui.QPushButton(Dialog)
		self.w_b.setEnabled(True)
		self.w_b.setGeometry(QtCore.QRect(90, 290, 41, 41))
		self.w_b.setMaximumSize(QtCore.QSize(41, 41))
		self.w_b.setStyleSheet(_fromUtf8("QPushButton {\n"
"  padding: 7px;\n"
"  font-weight: bold;\n"
"  font-size:15px;\n"
"  background: red;\n"
"  color: #FFF;\n"
"  border-radius: 4px;\n"
" }\n"
"QPushButton::checked {\n"
"  background: orange;\n"
"  color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"  background: darkgrey;\n"
"  color: grey;\n"
" }"))
		self.w_b.setCheckable(True)
		self.w_b.setChecked(True)
		self.w_b.setObjectName(_fromUtf8("w_b"))

		self.w_e = QtGui.QPushButton(Dialog)
		self.w_e.setEnabled(True)
		self.w_e.setGeometry(QtCore.QRect(290, 230, 41, 41))
		self.w_e.setMaximumSize(QtCore.QSize(41, 41))
		self.w_e.setStyleSheet(_fromUtf8("QPushButton {\n"
"  padding: 7px;\n"
"  font-weight: bold;\n"
"  font-size:15px;\n"
"  background: red;\n"
"  color: #FFF;\n"
"  border-radius: 4px;\n"
" }\n"
"QPushButton::checked {\n"
"  background: orange;\n"
"  color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"  background: darkgrey;\n"
"  color: grey;\n"
" }"))
		self.w_e.setCheckable(True)
		self.w_e.setChecked(True)
		self.w_e.setObjectName(_fromUtf8("w_e"))

		self.w_k = QtGui.QPushButton(Dialog)
		self.w_k.setEnabled(True)
		self.w_k.setGeometry(QtCore.QRect(570, 140, 41, 41))
		self.w_k.setMaximumSize(QtCore.QSize(41, 41))
		self.w_k.setStyleSheet(_fromUtf8("QPushButton {\n"
"  padding: 7px;\n"
"  font-weight: bold;\n"
"  font-size:15px;\n"
"  background: red;\n"
"  color: #FFF;\n"
"  border-radius: 4px;\n"
" }\n"
"QPushButton::checked {\n"
"  background: orange;\n"
"  color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"  background: darkgrey;\n"
"  color: grey;\n"
" }"))
		self.w_k.setCheckable(True)
		self.w_k.setChecked(True)
		self.w_k.setObjectName(_fromUtf8("w_k"))

		self.w_h = QtGui.QPushButton(Dialog)
		self.w_h.setEnabled(True)
		self.w_h.setGeometry(QtCore.QRect(430, 150, 41, 41))
		self.w_h.setMaximumSize(QtCore.QSize(41, 41))
		self.w_h.setStyleSheet(_fromUtf8("QPushButton {\n"
"  padding: 7px;\n"
"  font-weight: bold;\n"
"  font-size:15px;\n"
"  background: red;\n"
"  color: #FFF;\n"
"  border-radius: 4px;\n"
" }\n"
"QPushButton::checked {\n"
"  background: orange;\n"
"  color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"  background: darkgrey;\n"
"  color: grey;\n"
" }"))
		self.w_h.setCheckable(True)
		self.w_h.setChecked(True)
		self.w_h.setObjectName(_fromUtf8("w_h"))

		self.w_f = QtGui.QPushButton(Dialog)
		self.w_f.setEnabled(True)
		self.w_f.setGeometry(QtCore.QRect(290, 110, 41, 41))
		self.w_f.setMaximumSize(QtCore.QSize(41, 41))
		self.w_f.setStyleSheet(_fromUtf8("QPushButton {\n"
"  padding: 7px;\n"
"  font-weight: bold;\n"
"  font-size:15px;\n"
"  background: red;\n"
"  color: #FFF;\n"
"  border-radius: 4px;\n"
" }\n"
"QPushButton::checked {\n"
"  background: orange;\n"
"  color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"  background: darkgrey;\n"
"  color: grey;\n"
" }"))
		self.w_f.setCheckable(True)
		self.w_f.setChecked(True)
		self.w_f.setObjectName(_fromUtf8("w_f"))

		self.w_i = QtGui.QPushButton(Dialog)
		self.w_i.setEnabled(True)
		self.w_i.setGeometry(QtCore.QRect(430, 30, 41, 41))
		self.w_i.setMaximumSize(QtCore.QSize(41, 41))
		self.w_i.setStyleSheet(_fromUtf8("QPushButton {\n"
"  padding: 7px;\n"
"  font-weight: bold;\n"
"  font-size:15px;\n"
"  background: red;\n"
"  color: #FFF;\n"
"  border-radius: 4px;\n"
" }\n"
"QPushButton::checked {\n"
"  background: orange;\n"
"  color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"  background: darkgrey;\n"
"  color: grey;\n"
" }"))
		self.w_i.setCheckable(True)
		self.w_i.setChecked(True)
		self.w_i.setObjectName(_fromUtf8("w_i"))

		self.w_g = QtGui.QPushButton(Dialog)
		self.w_g.setEnabled(True)
		self.w_g.setGeometry(QtCore.QRect(430, 280, 41, 41))
		self.w_g.setMaximumSize(QtCore.QSize(41, 41))
		self.w_g.setStyleSheet(_fromUtf8("QPushButton {\n"
"  padding: 7px;\n"
"  font-weight: bold;\n"
"  font-size:15px;\n"
"  background: red;\n"
"  color: #FFF;\n"
"  border-radius: 4px;\n"
" }\n"
"QPushButton::checked {\n"
"  background: orange;\n"
"  color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"  background: darkgrey;\n"
"  color: grey;\n"
" }"))
		self.w_g.setCheckable(True)
		self.w_g.setChecked(True)
		self.w_g.setObjectName(_fromUtf8("w_g"))

		self.w_j = QtGui.QPushButton(Dialog)
		self.w_j.setEnabled(True)
		self.w_j.setGeometry(QtCore.QRect(570, 270, 41, 41))
		self.w_j.setMaximumSize(QtCore.QSize(41, 41))
		self.w_j.setStyleSheet(_fromUtf8("QPushButton {\n"
"  padding: 7px;\n"
"  font-weight: bold;\n"
"  font-size:15px;\n"
"  background: red;\n"
"  color: #FFF;\n"
"  border-radius: 4px;\n"
" }\n"
"QPushButton::checked {\n"
"  background: orange;\n"
"  color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"  background: darkgrey;\n"
"  color: grey;\n"
" }"))
		self.w_j.setCheckable(True)
		self.w_j.setChecked(True)
		self.w_j.setObjectName(_fromUtf8("w_j"))

		self.w_d = QtGui.QPushButton(Dialog)
		self.w_d.setEnabled(True)
		self.w_d.setGeometry(QtCore.QRect(290, 340, 41, 41))
		self.w_d.setMaximumSize(QtCore.QSize(41, 41))
		self.w_d.setStyleSheet(_fromUtf8("QPushButton {\n"
"  padding: 7px;\n"
"  font-weight: bold;\n"
"  font-size:15px;\n"
"  background: red;\n"
"  color: #FFF;\n"
"  border-radius: 4px;\n"
" }\n"
"QPushButton::checked {\n"
"  background: orange;\n"
"  color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"  background: darkgrey;\n"
"  color: grey;\n"
" }"))
		self.w_d.setCheckable(True)
		self.w_d.setChecked(True)
		self.w_d.setObjectName(_fromUtf8("w_d"))

		self.w_a = QtGui.QPushButton(Dialog)
		self.w_a.setEnabled(True)
		self.w_a.setGeometry(QtCore.QRect(20, 420, 41, 41))
		self.w_a.setMaximumSize(QtCore.QSize(41, 41))
		self.w_a.setStyleSheet(_fromUtf8("QPushButton {\n"
"  padding: 7px;\n"
"  font-weight: bold;\n"
"  font-size:15px;\n"
"  background: red;\n"
"  color: #FFF;\n"
"  border-radius: 4px;\n"
" }\n"
"QPushButton::checked {\n"
"  background: orange;\n"
"  color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"  background: darkgrey;\n"
"  color: grey;\n"
" }"))
		self.w_a.setCheckable(True)
		self.w_a.setChecked(True)
		self.w_a.setObjectName(_fromUtf8("w_a"))

		self.warnLabel = QtGui.QLabel(Dialog)
		self.warnLabel.setGeometry(QtCore.QRect(10, 10, 321, 21))
		self.warnLabel.setStyleSheet(_fromUtf8("color:yellow;font-size:10pt;background:grey;"))
		self.warnLabel.setObjectName(_fromUtf8("warnLabel"))

		self.retranslateUi(Dialog)
		QtCore.QMetaObject.connectSlotsByName(Dialog)

	def retranslateUi(self, Dialog):
		Dialog.setWindowTitle(_translate("Dialog", "Set Sails", None))
		self.w_c.setText(_translate("Dialog", "C", None))
		self.w_b.setText(_translate("Dialog", "B", None))
		self.w_e.setText(_translate("Dialog", "E", None))
		self.w_k.setText(_translate("Dialog", "K", None))
		self.w_h.setText(_translate("Dialog", "H", None))
		self.w_f.setText(_translate("Dialog", "F", None))
		self.w_i.setText(_translate("Dialog", "I", None))
		self.w_g.setText(_translate("Dialog", "G", None))
		self.w_j.setText(_translate("Dialog", "J", None))
		self.w_d.setText(_translate("Dialog", "D", None))
		self.w_a.setText(_translate("Dialog", "A", None))
		self.warnLabel.setText(_translate("Dialog", " Warning: Multiple shots with different values selected", None))


if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Dialog = QtGui.QDialog()

	ui = Ui_Dialog()
	ui.setupUi(Dialog)
	Dialog.show()
	sys.exit(app.exec_())

