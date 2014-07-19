
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_Dialog(object):
	def setupUi(self, Dialog):
		Dialog.setObjectName(_fromUtf8("Dialog"))

		Dialog.resize(323, 568)
		self.verticalLayout = QtGui.QVBoxLayout(Dialog)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.label_2 = QtGui.QLabel(Dialog)
		self.label_2.setMinimumSize(QtCore.QSize(63, 0))
		self.label_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_2.setObjectName(_fromUtf8("label_2"))

		self.horizontalLayout.addWidget(self.label_2)
		self.combo_collection = QtGui.QComboBox(Dialog)
		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Fixed)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.combo_collection.sizePolicy().hasHeightForWidth())
		self.combo_collection.setSizePolicy(sizePolicy)
		self.combo_collection.setFocusPolicy(QtCore.Qt.NoFocus)
		self.combo_collection.setObjectName(_fromUtf8("combo_collection"))

		self.horizontalLayout.addWidget(self.combo_collection)
		self.button_create = QtGui.QPushButton(Dialog)
		self.button_create.setMaximumSize(QtCore.QSize(45, 16777215))
		self.button_create.setFocusPolicy(QtCore.Qt.NoFocus)
		self.button_create.setObjectName(_fromUtf8("button_create"))

		self.horizontalLayout.addWidget(self.button_create)
		self.verticalLayout.addLayout(self.horizontalLayout)
		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.label = QtGui.QLabel(Dialog)
		self.label.setMinimumSize(QtCore.QSize(121, 0))
		self.label.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label.setObjectName(_fromUtf8("label"))

		self.horizontalLayout_3.addWidget(self.label)
		self.f_select_shot_placeholder = ShotOmnibar(Dialog)
		self.f_select_shot_placeholder.setObjectName(_fromUtf8("f_select_shot_placeholder"))

		self.horizontalLayout_3.addWidget(self.f_select_shot_placeholder)
		self.verticalLayout.addLayout(self.horizontalLayout_3)
		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.label_3 = QtGui.QLabel(Dialog)
		self.label_3.setMinimumSize(QtCore.QSize(121, 0))
		self.label_3.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_3.setObjectName(_fromUtf8("label_3"))

		self.horizontalLayout_5.addWidget(self.label_3)
		self.f_search_placeholder = ShotOmnibar(Dialog)
		self.f_search_placeholder.setPlaceholderText(_fromUtf8(""))
		self.f_search_placeholder.setObjectName(_fromUtf8("f_search_placeholder"))

		self.horizontalLayout_5.addWidget(self.f_search_placeholder)
		self.verticalLayout_2.addLayout(self.horizontalLayout_5)
		self.horizontalLayout_6 = QtGui.QHBoxLayout()
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		spacerItem = QtGui.QSpacerItem(121, 20, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_6.addItem(spacerItem)
		self.button_add_current_shot = QtGui.QPushButton(Dialog)
		self.button_add_current_shot.setObjectName(_fromUtf8("button_add_current_shot"))

		self.horizontalLayout_6.addWidget(self.button_add_current_shot)
		self.verticalLayout_2.addLayout(self.horizontalLayout_6)
		self.verticalLayout.addLayout(self.verticalLayout_2)
		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		spacerItem1 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_4.addItem(spacerItem1)
		self.button_remove_shot = QtGui.QPushButton(Dialog)
		self.button_remove_shot.setObjectName(_fromUtf8("button_remove_shot"))

		self.horizontalLayout_4.addWidget(self.button_remove_shot)
		self.verticalLayout.addLayout(self.horizontalLayout_4)

		self.retranslateUi(Dialog)
		QtCore.QMetaObject.connectSlotsByName(Dialog)

	def retranslateUi(self, Dialog):
		Dialog.setWindowTitle(QtGui.QApplication.translate("Dialog", "Dialog", None, QtGui.QApplication.UnicodeUTF8))
		self.label_2.setText(QtGui.QApplication.translate("Dialog", "Collection", None, QtGui.QApplication.UnicodeUTF8))
		self.button_create.setText(QtGui.QApplication.translate("Dialog", "New", None, QtGui.QApplication.UnicodeUTF8))
		self.label.setText(QtGui.QApplication.translate("Dialog", "Find collection with shot: ", None, QtGui.QApplication.UnicodeUTF8))
		self.f_select_shot_placeholder.setPlaceholderText(QtGui.QApplication.translate("Dialog", "Shot", None, QtGui.QApplication.UnicodeUTF8))
		self.label_3.setText(QtGui.QApplication.translate("Dialog", "Add Shot", None, QtGui.QApplication.UnicodeUTF8))
		self.f_search_placeholder.setToolTip(QtGui.QApplication.translate("Dialog", "Enter a shot name to search for collections", None, QtGui.QApplication.UnicodeUTF8))
		self.f_search_placeholder.setStatusTip(QtGui.QApplication.translate("Dialog", "Enter a shot name to search for collections", None, QtGui.QApplication.UnicodeUTF8))
		self.button_add_current_shot.setText(QtGui.QApplication.translate("Dialog", "Add Current Shot ", None, QtGui.QApplication.UnicodeUTF8))
		self.button_remove_shot.setText(QtGui.QApplication.translate("Dialog", " Remove Selected ", None, QtGui.QApplication.UnicodeUTF8))

from qshot.qt.omnibar.omnibar_shots import ShotOmnibar

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Dialog = QtGui.QDialog()
	ui = Ui_Dialog()
	ui.setupUi(Dialog)
	Dialog.show()
	sys.exit(app.exec_())

