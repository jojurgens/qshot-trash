# -*- coding: utf-8-*-
from __future__ import print_function
import sys
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.QtGui import QMessageBox
import qshot.icons2 as qicons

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


class TextDialog2(QtGui.QDialog): # from 2.7.6
	def __init__(self, parent, text, title='message', html=False, icon=None, width=600, height=300):
		super(TextDialog2, self).__init__(parent)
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

		if width or height:
			self.resize(width or self.width(), height or self.height())

	def resizeEvent(self, event):
		super(TextDialog2, self).resizeEvent(event)
		print(self.width(), self.height())


def showQuestion(parent, question, title='Question', default_yes=True):
	reply = QMessageBox.question(parent, title, question,
                                 QMessageBox.Yes | QMessageBox.No,
                                 [QMessageBox.No, QMessageBox.Yes][default_yes])
	return reply == QMessageBox.Yes


def showQuestion2(parent, text, title='Question',
                 informative_text = '',
                 detailed_text = '',
                 default_button = None,
                 buttons = None,
                 move_to_cursor = True,
                 move_to_widget = False):
	default_button = default_button or QtGui.QMessageBox.Yes
	buttons = buttons or QtGui.QMessageBox.Yes | QtGui.QMessageBox.No

	msg = QtGui.QMessageBox(parent)
	if detailed_text:
		msg.setDetailedText(detailed_text)
	if informative_text:
		msg.setInformativeText(informative_text)
	if text:
		msg.setText(text)

	msg.setStandardButtons(buttons)
	msg.setDefaultButton(default_button)
	msg.setIcon(QtGui.QMessageBox.Question)
	sizeHint = msg.sizeHint()
	msg.resize(sizeHint)
	if move_to_widget:
		msg.move(moveTo.mapToGlobal(move_to_widget.pos()))
	if move_to_cursor:
		cpos = QtGui.QCursor.pos()
		msg.move(QtCore.QPoint(cpos.x() - sizeHint.width()/2, cpos.y()))
	x = msg.exec_()
	return x

def showMessageBox(parent, level, title, message=''):
	from qshot.qt.QtGui import QMessageBox
	from qshot.qt import QtGui

	if not message and title:
		message = title
		if level.lower() in ('critical', 'error'):
			title = 'Error'
		elif level.startswith('warn'):
			title = 'Warning'
		else:
			title = 'Info'

	if level=='info':
		box = QMessageBox.information
		title = title or 'Qshot'
	elif 'warn' in level:
		box = QMessageBox.warning
		title = title or 'Warning'
	else:
		box = QMessageBox.critical
		title = title or 'Error'
	box(parent, title, message, QMessageBox.Ok)

##	msgBox = QtGui.QMessageBox(self)
##	msgBox.setText('Fuck yeah, man!')
##	msgBox.addButton(QtGui.QPushButton('Awesome'), QtGui.QMessageBox.RejectRole)
##	msgBox.addButton(QtGui.QPushButton('Nice'), QtGui.QMessageBox.NoRole)
##	msgBox.addButton(QtGui.QPushButton('Qshot Rulez'), QtGui.QMessageBox.YesRole)
##	msgBox.addButton(QtGui.QPushButton("Nice going, daddy'o"), QtGui.QMessageBox.AcceptRole)
##	#msgBox.addButton(QtGui.QPushButton('Ok'), QtGui.QMessageBox.RejectRole)
##	import pprint
##	msgBox.setDetailedText(pprint.pformat(result))
##	ret = msgBox.exec_()

##def showError(self, message, title='', raise_exception=False):
##	if isinstance(message, Exception):
##		if not title:
##			self._show_messagebox('critical', message.message,
##		                          message.__class__.__name__)
##		else:
##			self._show_messagebox('critical', repr(message), title)
##	else:
##		self._show_messagebox('critical', message, title)
##	if raise_exception:
##		raise type(err), err, sys.exc_info()[2]
##	else:
##		self.app.report_exception()

def showTraceback(parent, exception, raise_exception=False):
	"""
	Show a big and scary dialog to the user displaying a complete traceback
	and the exception text. Then re-raise the actual exception.
	"""
	# todo: Show a slightly more friendly gui, with traceback text hidden by default.
	from qshot.qt import QtGui
	exception_message = unicode(exception)
	message = unicode('%s: %s' % (exception.__class__.__name__, exception_message))

	from qshot.lib.qdebug import format_traceback
	format_traceback = stacktrace(exception)

	#if 'stacktrace_window' not in self.registry.things:
	import qshot.sm.qtake.window as smwindow
	dlg = smwindow.AngryBobby(parent)#, showDialog=False)
	dlg.resize(700, 350)
##	self.registry.things['stacktrace_window'] = dlg

##	dlg = self.registry.things['stacktrace_window']
	dlg.update(exception.__class__.__name__, exception_message, '\n'.join(stack))
	dlg.show()

	raise type(exception), exception, sys.exc_info()[2]



if __name__ == "__main__":
	app = QtGui.QApplication([])
	Dialog = TextDialog(None, 'Title', '<b>Mess</b>age', 'Headline', html=True)
	Dialog.show()
	app.exec_()

	mainWidget = QtGui.QWidget()
	mainWidget.show()
	filepath_unicode_check(mainWidget, u'c:/MyMovie/abc_æøå_ÆØÅ_xyz.ma')
	app.exec_()

