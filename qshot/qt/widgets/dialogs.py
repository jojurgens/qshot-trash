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

if __name__=='__main__':
	app = QtGui.QApplication([])
	mainWidget = QtGui.QWidget()
	mainWidget.show()
	filepath_unicode_check(mainWidget, u'c:/MyMovie/abc_æøå_ÆØÅ_xyz.ma')
	app.exec_()