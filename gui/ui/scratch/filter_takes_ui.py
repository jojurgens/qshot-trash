
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_Frame(object):
	def setupUi(self, Frame):
		Frame.setObjectName(_fromUtf8("Frame"))

		Frame.resize(227, 245)
		Frame.setFrameShape(QtGui.QFrame.NoFrame)
		Frame.setFrameShadow(QtGui.QFrame.Raised)
		self.verticalLayout = QtGui.QVBoxLayout(Frame)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.layerLabel = QtGui.QLabel(Frame)
		self.layerLabel.setMinimumSize(QtCore.QSize(66, 0))
		self.layerLabel.setMaximumSize(QtCore.QSize(66, 16777215))
		self.layerLabel.setObjectName(_fromUtf8("layerLabel"))

		self.horizontalLayout_3.addWidget(self.layerLabel)
		self.layerComboBox = QtGui.QComboBox(Frame)
		self.layerComboBox.setObjectName(_fromUtf8("layerComboBox"))

		self.layerComboBox.addItem(_fromUtf8(""))
		self.layerComboBox.setItemText(0, _fromUtf8(""))
		self.layerComboBox.addItem(_fromUtf8(""))
		self.layerComboBox.addItem(_fromUtf8(""))
		self.layerComboBox.addItem(_fromUtf8(""))
		self.layerComboBox.addItem(_fromUtf8(""))
		self.horizontalLayout_3.addWidget(self.layerComboBox)
		self.verticalLayout.addLayout(self.horizontalLayout_3)
		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.footageLabel = QtGui.QLabel(Frame)
		self.footageLabel.setMinimumSize(QtCore.QSize(66, 0))
		self.footageLabel.setMaximumSize(QtCore.QSize(66, 16777215))
		self.footageLabel.setObjectName(_fromUtf8("footageLabel"))

		self.horizontalLayout_4.addWidget(self.footageLabel)
		self.footageComboBox = QtGui.QComboBox(Frame)
		self.footageComboBox.setObjectName(_fromUtf8("footageComboBox"))

		self.footageComboBox.addItem(_fromUtf8(""))
		self.footageComboBox.setItemText(0, _fromUtf8(""))
		self.footageComboBox.addItem(_fromUtf8(""))
		self.footageComboBox.addItem(_fromUtf8(""))
		self.footageComboBox.addItem(_fromUtf8(""))
		self.footageComboBox.addItem(_fromUtf8(""))
		self.footageComboBox.addItem(_fromUtf8(""))
		self.footageComboBox.addItem(_fromUtf8(""))
		self.footageComboBox.addItem(_fromUtf8(""))
		self.horizontalLayout_4.addWidget(self.footageComboBox)
		self.verticalLayout.addLayout(self.horizontalLayout_4)
		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.abandonedLabel = QtGui.QLabel(Frame)
		self.abandonedLabel.setMinimumSize(QtCore.QSize(66, 0))
		self.abandonedLabel.setMaximumSize(QtCore.QSize(66, 16777215))
		self.abandonedLabel.setObjectName(_fromUtf8("abandonedLabel"))

		self.horizontalLayout_5.addWidget(self.abandonedLabel)
		self.abandonedComboBox = QtGui.QComboBox(Frame)
		self.abandonedComboBox.setObjectName(_fromUtf8("abandonedComboBox"))

		self.abandonedComboBox.addItem(_fromUtf8(""))
		self.abandonedComboBox.addItem(_fromUtf8(""))
		self.abandonedComboBox.addItem(_fromUtf8(""))
		self.horizontalLayout_5.addWidget(self.abandonedComboBox)
		self.verticalLayout.addLayout(self.horizontalLayout_5)
		self.checkBox = QtGui.QCheckBox(Frame)
		self.checkBox.setObjectName(_fromUtf8("checkBox"))

		self.verticalLayout.addWidget(self.checkBox)
		self.checkBox_2 = QtGui.QCheckBox(Frame)
		self.checkBox_2.setObjectName(_fromUtf8("checkBox_2"))

		self.verticalLayout.addWidget(self.checkBox_2)
		self.checkBox_3 = QtGui.QCheckBox(Frame)
		self.checkBox_3.setObjectName(_fromUtf8("checkBox_3"))

		self.verticalLayout.addWidget(self.checkBox_3)
		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.label = QtGui.QLabel(Frame)
		self.label.setMaximumSize(QtCore.QSize(37, 16777215))
		self.label.setObjectName(_fromUtf8("label"))

		self.horizontalLayout.addWidget(self.label)
		self.comboBox_13 = QtGui.QComboBox(Frame)
		self.comboBox_13.setEnabled(True)
		self.comboBox_13.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.comboBox_13.setObjectName(_fromUtf8("comboBox_13"))

		self.comboBox_13.addItem(_fromUtf8(""))
		self.comboBox_13.setItemText(0, _fromUtf8(""))
		self.comboBox_13.addItem(_fromUtf8(""))
		self.comboBox_13.addItem(_fromUtf8(""))
		self.comboBox_13.addItem(_fromUtf8(""))
		self.comboBox_13.addItem(_fromUtf8(""))
		self.comboBox_13.addItem(_fromUtf8(""))
		self.horizontalLayout.addWidget(self.comboBox_13)
		self.verticalLayout.addLayout(self.horizontalLayout)
		self.comboBox_9 = QtGui.QComboBox(Frame)
		self.comboBox_9.setEnabled(True)
		self.comboBox_9.setMaximumSize(QtCore.QSize(91, 16777215))
		self.comboBox_9.setObjectName(_fromUtf8("comboBox_9"))

		self.comboBox_9.addItem(_fromUtf8(""))
		self.comboBox_9.setItemText(0, _fromUtf8(""))
		self.comboBox_9.addItem(_fromUtf8(""))
		self.comboBox_9.addItem(_fromUtf8(""))
		self.comboBox_9.addItem(_fromUtf8(""))
		self.comboBox_9.addItem(_fromUtf8(""))
		self.comboBox_9.addItem(_fromUtf8(""))
		self.comboBox_9.addItem(_fromUtf8(""))
		self.comboBox_9.addItem(_fromUtf8(""))
		self.comboBox_9.addItem(_fromUtf8(""))
		self.verticalLayout.addWidget(self.comboBox_9)
		self.dateEdit_2 = QtGui.QDateEdit(Frame)
		self.dateEdit_2.setEnabled(False)
		self.dateEdit_2.setCalendarPopup(True)
		self.dateEdit_2.setObjectName(_fromUtf8("dateEdit_2"))

		self.verticalLayout.addWidget(self.dateEdit_2)

		self.retranslateUi(Frame)
		QtCore.QMetaObject.connectSlotsByName(Frame)

	def retranslateUi(self, Frame):
		Frame.setWindowTitle(QtGui.QApplication.translate("Frame", "Frame", None, QtGui.QApplication.UnicodeUTF8))
		self.layerLabel.setText(QtGui.QApplication.translate("Frame", "Layer", None, QtGui.QApplication.UnicodeUTF8))
		self.layerComboBox.setItemText(1, QtGui.QApplication.translate("Frame", "animation", None, QtGui.QApplication.UnicodeUTF8))
		self.layerComboBox.setItemText(2, QtGui.QApplication.translate("Frame", "fgplate", None, QtGui.QApplication.UnicodeUTF8))
		self.layerComboBox.setItemText(3, QtGui.QApplication.translate("Frame", "bgplate", None, QtGui.QApplication.UnicodeUTF8))
		self.layerComboBox.setItemText(4, QtGui.QApplication.translate("Frame", "cleanplate", None, QtGui.QApplication.UnicodeUTF8))
		self.footageLabel.setText(QtGui.QApplication.translate("Frame", "Footage", None, QtGui.QApplication.UnicodeUTF8))
		self.footageComboBox.setItemText(1, QtGui.QApplication.translate("Frame", "Shooting", None, QtGui.QApplication.UnicodeUTF8))
		self.footageComboBox.setItemText(2, QtGui.QApplication.translate("Frame", "Missing", None, QtGui.QApplication.UnicodeUTF8))
		self.footageComboBox.setItemText(3, QtGui.QApplication.translate("Frame", "Not Synced", None, QtGui.QApplication.UnicodeUTF8))
		self.footageComboBox.setItemText(4, QtGui.QApplication.translate("Frame", "Exr Missing", None, QtGui.QApplication.UnicodeUTF8))
		self.footageComboBox.setItemText(5, QtGui.QApplication.translate("Frame", "Denoise", None, QtGui.QApplication.UnicodeUTF8))
		self.footageComboBox.setItemText(6, QtGui.QApplication.translate("Frame", "No denoise", None, QtGui.QApplication.UnicodeUTF8))
		self.footageComboBox.setItemText(7, QtGui.QApplication.translate("Frame", "OK", None, QtGui.QApplication.UnicodeUTF8))
		self.abandonedLabel.setText(QtGui.QApplication.translate("Frame", "Abandoned", None, QtGui.QApplication.UnicodeUTF8))
		self.abandonedComboBox.setItemText(0, QtGui.QApplication.translate("Frame", "Skip", None, QtGui.QApplication.UnicodeUTF8))
		self.abandonedComboBox.setItemText(1, QtGui.QApplication.translate("Frame", "Only", None, QtGui.QApplication.UnicodeUTF8))
		self.abandonedComboBox.setItemText(2, QtGui.QApplication.translate("Frame", "Show All", None, QtGui.QApplication.UnicodeUTF8))
		self.checkBox.setText(QtGui.QApplication.translate("Frame", "Has Shoot Comments", None, QtGui.QApplication.UnicodeUTF8))
		self.checkBox_2.setText(QtGui.QApplication.translate("Frame", "Multiple Takes", None, QtGui.QApplication.UnicodeUTF8))
		self.checkBox_3.setText(QtGui.QApplication.translate("Frame", "Multiple Exposures", None, QtGui.QApplication.UnicodeUTF8))
		self.label.setText(QtGui.QApplication.translate("Frame", "Date:", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_13.setItemText(1, QtGui.QApplication.translate("Frame", "shoot", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_13.setItemText(2, QtGui.QApplication.translate("Frame", "sync", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_13.setItemText(3, QtGui.QApplication.translate("Frame", "denoise", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_13.setItemText(4, QtGui.QApplication.translate("Frame", "cleanup sent", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_13.setItemText(5, QtGui.QApplication.translate("Frame", "cleanup received", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_9.setItemText(1, QtGui.QApplication.translate("Frame", "before", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_9.setItemText(2, QtGui.QApplication.translate("Frame", "after", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_9.setItemText(3, QtGui.QApplication.translate("Frame", "yesterday", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_9.setItemText(4, QtGui.QApplication.translate("Frame", "today", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_9.setItemText(5, QtGui.QApplication.translate("Frame", "previous week", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_9.setItemText(6, QtGui.QApplication.translate("Frame", "this week", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_9.setItemText(7, QtGui.QApplication.translate("Frame", "this month", None, QtGui.QApplication.UnicodeUTF8))
		self.comboBox_9.setItemText(8, QtGui.QApplication.translate("Frame", "last 4 weeks", None, QtGui.QApplication.UnicodeUTF8))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	Frame = QtGui.QFrame()
	ui = Ui_Frame()
	ui.setupUi(Frame)
	Frame.show()
	sys.exit(app.exec_())

