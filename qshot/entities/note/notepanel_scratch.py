#!/usr/bin/python
# -*- coding: utf-8-*-

from qshot.qt import QtGui, QtCore

class _NoteEditArea_base(QtGui.QScrollArea):
	signal_request_reload = QtCore.Signal(int)
	signal_reply_saved = QtCore.Signal(int, int, str)
##	signal _note_saved = QtCore.Signal(list, str)
##	signal _note_closed = QtCore.Signal(list, str)
##	signal _note_opened = QtCore.Signal(list, str)


def filepath_unicode_check(widget, path):
	"""Check if path contains none-ASCII characters. Displays a QMessageBox
	error if ``widget`` is passed, otherwise raises an exception"""
	try:
		str(path)
	except:
		if any([x in path.lower() for x in (u'æ',u'ø',u'å')]):
			message =  u'The imågæ ør følder påth cøntåins illægål chåråctærs'
		else:
			message =  (u'The image or folder path contains illegal characters.<br>'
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