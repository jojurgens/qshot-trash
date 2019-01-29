# -*- coding: utf-8-*-
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons

def filepath_unicode_check(widget, path):
	"""Check if path contains none-ASCII characters. Displays a QMessageBox
	error if ``widget`` is passed, otherwise raises an exception"""
	try:
		str(path)
	except:
		if any([x in path.lower() for x in (u'æ',u'ø',u'å')]):
			message =  u'The filæ ør følder påth cøntåins illægål chåråctærs'
		else:
			message =  (u'The file or folder path contains illegal characters.<br>'
			            'Only use A to Z, underscore, hyphen and numbers')

		try:
			chars = []
			for x in path:
				try:
					str(x)
					chars.append(x)
				except:
					chars.append(u'<font color=orange>%s</font>'%x)
			message += '<br><br>' + ''.join(chars)
		except:
			pass

		if widget:
			QtGui.QMessageBox.critical(widget, "You KNOW that's not allowed!",
				                       message, QtGui.QMessageBox.Ok)
		else:
			raise ValueError('Illegal characters inb path')
		return False
	return True


class TextDialog(QtGui.QDialog):
	def __init__(self, parent, text, title='message', html=False, icon=None, width=600, height=300):
		super(TextDialog, self).__init__(parent)
		self.setWindowTitle(title)
		if not icon:
			icon = qicons.qvisten.rails_unicorn.getQIcon()
		self.setWindowIcon(icon)
		self.verticalLayout_2 = QtGui.QVBoxLayout(self)

		self.plainTextEdit = QtGui.QTextEdit(self)
		self.plainTextEdit.setFrameShape(QtGui.QFrame.NoFrame)
		self.plainTextEdit.setReadOnly(True)
		self.verticalLayout_2.addWidget(self.plainTextEdit)

		self.horizontalLayout = QtGui.QHBoxLayout()
		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)
		self.okButton = QtGui.QPushButton(self)

		self.horizontalLayout.addWidget(self.okButton)
		self.verticalLayout_2.addLayout(self.horizontalLayout)
		self.okButton.setText('Ok')
		self.okButton.clicked.connect(self.close)
		if html:
			self.plainTextEdit.setAcceptRichText(True)
			self.plainTextEdit.setText(text)
		else:
			self.plainTextEdit.setPlainText(text)

		self.plainTextEdit.setStyleSheet('font: 10pt')

	def resizeEvent(self, event):
		super(TextDialog, self).resizeEvent(event)
		print self.width(), self.height()