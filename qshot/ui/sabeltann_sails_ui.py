# -*- coding: utf-8-*-
import os
from qshot import ROOT_PACKAGE
from qshot.qt import QtCore, QtGui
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
		Dialog.resize(899, 693)

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("../../icons/icons/sailboat.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		Dialog.setWindowIcon(icon)

		self.label = QtGui.QLabel(Dialog)
		self.label.setGeometry(QtCore.QRect(0, -10, 911, 711))
		self.label.setText(_fromUtf8(""))
		self.label.setPixmap(QtGui.QPixmap(os.path.dirname(__file__)+"/sabeltann_sails.png"))
		self.label.setObjectName(_fromUtf8("label"))

		self.pushButton_2 = QtGui.QPushButton(Dialog)
		self.pushButton_2.setGeometry(QtCore.QRect(60, 550, 41, 41))
		self.pushButton_2.setMaximumSize(QtCore.QSize(41, 41))
		self.pushButton_2.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"    font-weight: bold;\n"
"    font-size:15px;\n"
"    background: rgb(55,55,55);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: yellow;\n"
"	color: black;\n"
" }\n"
"QPushButton::checked {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.pushButton_2.setCheckable(True)
		self.pushButton_2.setChecked(True)
		self.pushButton_2.setObjectName(_fromUtf8("pushButton_2"))

		self.pushButton_3 = QtGui.QPushButton(Dialog)
		self.pushButton_3.setGeometry(QtCore.QRect(140, 410, 41, 41))
		self.pushButton_3.setMaximumSize(QtCore.QSize(41, 41))
		self.pushButton_3.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"    font-weight: bold;\n"
"    font-size:15px;\n"
"    background: rgb(55,55,55);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: yellow;\n"
"	color: black;\n"
" }\n"
"QPushButton::checked {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.pushButton_3.setCheckable(True)
		self.pushButton_3.setChecked(True)
		self.pushButton_3.setObjectName(_fromUtf8("pushButton_3"))

		self.pushButton_4 = QtGui.QPushButton(Dialog)
		self.pushButton_4.setGeometry(QtCore.QRect(250, 410, 41, 41))
		self.pushButton_4.setMaximumSize(QtCore.QSize(41, 41))
		self.pushButton_4.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"    font-weight: bold;\n"
"    font-size:15px;\n"
"    background: rgb(55,55,55);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: yellow;\n"
"	color: black;\n"
" }\n"
"QPushButton::checked {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.pushButton_4.setCheckable(True)
		self.pushButton_4.setChecked(True)
		self.pushButton_4.setObjectName(_fromUtf8("pushButton_4"))

		self.pushButton_5 = QtGui.QPushButton(Dialog)
		self.pushButton_5.setGeometry(QtCore.QRect(380, 440, 41, 41))
		self.pushButton_5.setMaximumSize(QtCore.QSize(41, 41))
		self.pushButton_5.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"    font-weight: bold;\n"
"    font-size:15px;\n"
"    background: rgb(55,55,55);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: yellow;\n"
"	color: black;\n"
" }\n"
"QPushButton::checked {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.pushButton_5.setCheckable(True)
		self.pushButton_5.setChecked(True)
		self.pushButton_5.setObjectName(_fromUtf8("pushButton_5"))

		self.pushButton_6 = QtGui.QPushButton(Dialog)
		self.pushButton_6.setGeometry(QtCore.QRect(380, 320, 41, 41))
		self.pushButton_6.setMaximumSize(QtCore.QSize(41, 41))
		self.pushButton_6.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"    font-weight: bold;\n"
"    font-size:15px;\n"
"    background: rgb(55,55,55);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: yellow;\n"
"	color: black;\n"
" }\n"
"QPushButton::checked {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.pushButton_6.setCheckable(True)
		self.pushButton_6.setChecked(True)
		self.pushButton_6.setObjectName(_fromUtf8("pushButton_6"))

		self.pushButton_7 = QtGui.QPushButton(Dialog)
		self.pushButton_7.setGeometry(QtCore.QRect(380, 200, 41, 41))
		self.pushButton_7.setMaximumSize(QtCore.QSize(41, 41))
		self.pushButton_7.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"    font-weight: bold;\n"
"    font-size:15px;\n"
"    background: rgb(55,55,55);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: yellow;\n"
"	color: black;\n"
" }\n"
"QPushButton::checked {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.pushButton_7.setCheckable(True)
		self.pushButton_7.setChecked(True)
		self.pushButton_7.setObjectName(_fromUtf8("pushButton_7"))

		self.pushButton_8 = QtGui.QPushButton(Dialog)
		self.pushButton_8.setGeometry(QtCore.QRect(560, 410, 41, 41))
		self.pushButton_8.setMaximumSize(QtCore.QSize(41, 41))
		self.pushButton_8.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"    font-weight: bold;\n"
"    font-size:15px;\n"
"    background: rgb(55,55,55);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: yellow;\n"
"	color: black;\n"
" }\n"
"QPushButton::checked {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.pushButton_8.setCheckable(True)
		self.pushButton_8.setChecked(True)
		self.pushButton_8.setObjectName(_fromUtf8("pushButton_8"))

		self.pushButton_9 = QtGui.QPushButton(Dialog)
		self.pushButton_9.setGeometry(QtCore.QRect(560, 230, 41, 41))
		self.pushButton_9.setMaximumSize(QtCore.QSize(41, 41))
		self.pushButton_9.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"    font-weight: bold;\n"
"    font-size:15px;\n"
"    background: rgb(55,55,55);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: yellow;\n"
"	color: black;\n"
" }\n"
"QPushButton::checked {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.pushButton_9.setCheckable(True)
		self.pushButton_9.setChecked(True)
		self.pushButton_9.setObjectName(_fromUtf8("pushButton_9"))

		self.pushButton_10 = QtGui.QPushButton(Dialog)
		self.pushButton_10.setGeometry(QtCore.QRect(560, 80, 41, 41))
		self.pushButton_10.setMaximumSize(QtCore.QSize(41, 41))
		self.pushButton_10.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"    font-weight: bold;\n"
"    font-size:15px;\n"
"    background: rgb(55,55,55);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: yellow;\n"
"	color: black;\n"
" }\n"
"QPushButton::checked {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.pushButton_10.setCheckable(True)
		self.pushButton_10.setChecked(True)
		self.pushButton_10.setObjectName(_fromUtf8("pushButton_10"))

		self.pushButton_11 = QtGui.QPushButton(Dialog)
		self.pushButton_11.setGeometry(QtCore.QRect(730, 190, 41, 41))
		self.pushButton_11.setMaximumSize(QtCore.QSize(41, 41))
		self.pushButton_11.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"    font-weight: bold;\n"
"    font-size:15px;\n"
"    background: rgb(55,55,55);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: yellow;\n"
"	color: black;\n"
" }\n"
"QPushButton::checked {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.pushButton_11.setCheckable(True)
		self.pushButton_11.setChecked(True)
		self.pushButton_11.setObjectName(_fromUtf8("pushButton_11"))

		self.pushButton_12 = QtGui.QPushButton(Dialog)
		self.pushButton_12.setGeometry(QtCore.QRect(730, 370, 41, 41))
		self.pushButton_12.setMaximumSize(QtCore.QSize(41, 41))
		self.pushButton_12.setStyleSheet(_fromUtf8("QPushButton {\n"
"	padding: 7px;\n"
"    font-weight: bold;\n"
"    font-size:15px;\n"
"    background: rgb(55,55,55);\n"
"    color: #FFF;\n"
"    border: solid 1px #20538D;\n"
"    border-radius: 4px;\n"
" }\n"
"QPushButton::hover {\n"
"    background: yellow;\n"
"	color: black;\n"
" }\n"
"QPushButton::checked {\n"
"    background: orange;\n"
"	color: black;\n"
" }\n"
"QPushButton::disabled {\n"
"    background:  rgb(85,85,85);\n"
"	color:  rgb(125,125,125);\n"
" }"))
		self.pushButton_12.setCheckable(True)
		self.pushButton_12.setChecked(True)
		self.pushButton_12.setObjectName(_fromUtf8("pushButton_12"))

		self.retranslateUi(Dialog)
		QtCore.QMetaObject.connectSlotsByName(Dialog)

	def retranslateUi(self, Dialog):
		Dialog.setWindowTitle(_translate("Dialog", "Set Sails â„¢", None))
		self.pushButton_2.setText(_translate("Dialog", "A", None))
		self.pushButton_3.setText(_translate("Dialog", "B", None))
		self.pushButton_4.setText(_translate("Dialog", "C", None))
		self.pushButton_5.setText(_translate("Dialog", "D", None))
		self.pushButton_6.setText(_translate("Dialog", "E", None))
		self.pushButton_7.setText(_translate("Dialog", "F", None))
		self.pushButton_8.setText(_translate("Dialog", "G", None))
		self.pushButton_9.setText(_translate("Dialog", "H", None))
		self.pushButton_10.setText(_translate("Dialog", "I", None))
		self.pushButton_11.setText(_translate("Dialog", "K", None))
		self.pushButton_12.setText(_translate("Dialog", "J", None))


if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Dialog = QtGui.QDialog()

	ui = Ui_Dialog()
	ui.setupUi(Dialog)
	Dialog.show()
	sys.exit(app.exec_())

