# -*- coding: utf-8-*-
from qshot.qt import QtGui, QtCore, Qt

def filepath_unicode_check(widget, path):
	"""Check if path contains none-ASCII characters. Displays a QMessageBox
	error if ``widget`` is passed, otherwise raises an exception"""
	try:
		path.decode('ascii')
	except:
		if any([x in path.lower() for x in (u'æ',u'ø',u'å')]):
			message =  u'The filæ år fålder pæth cåntæins illægål chæræctærs'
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
	def __init__(self, parent, title, text, headerText='',
	             html=False, acceptedCallback=None, rejectedCallback=None):
		super(TextDialog, self).__init__(parent)
		self.setWindowTitle(title)
		self.setWindowIcon(qicons.qshot_logo.QIcon)

		self.verticalLayout = QtGui.QVBoxLayout(self)

		if headerText:
			self.label = QtGui.QLabel(self)
			self.label.setText(headerText)
			self.verticalLayout.addWidget(self.label)

		self.textEdit = QtGui.QTextEdit(self)
		self.textEdit.setFrameShape(QtGui.QFrame.NoFrame)
		self.verticalLayout.addWidget(self.textEdit)
		if html:
			self.textEdit.setHtml(text)
		else:
			self.textEdit.setPlainText(text)

		self.buttonBox = QtGui.QDialogButtonBox(self)
		self.buttonBox.setOrientation(QtCore.Qt.Horizontal)
		self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel|QtGui.QDialogButtonBox.Ok)
		self.verticalLayout.addWidget(self.buttonBox)

		if acceptedCallback:
			self.buttonBox.accepted.connect(acceptedCallback)
		else:
			self.buttonBox.accepted.connect(self.close)

		if rejectedCallback:
			self.buttonBox.rejected.connect(rejectedCallback)
		else:
			self.buttonBox.rejected.connect(self.close)

if __name__ == "__main__":
	app = QtGui.QApplication([])
	Dialog = TextDialog(None, 'Title', '<b>Mess</b>age', 'Headline', html=True)
	Dialog.show()
	app.exec_()
	
	mainWidget = QtGui.QWidget()
	mainWidget.show()
	filepath_unicode_check(mainWidget, u'c:/MyMovie/abc_æøå_ÆØÅ_xyz.ma')
	app.exec_()