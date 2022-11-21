# -*- coding: utf-8-*-
from __future__ import print_function
from qshot.qsix import basestring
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
				 okButton=True, cancelButton=True,
	             html=False, acceptedCallback=None, rejectedCallback=None):
		super(TextDialog, self).__init__(parent)
		self.setWindowTitle(title)
		self.setWindowIcon(qicons.qshot_logo.QIcon)
		self._acceptedCallback = acceptedCallback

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
		if okButton and cancelButton:
			self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel|QtGui.QDialogButtonBox.Ok)
		elif cancelButton:
			self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel)
		else:
			self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Ok)
		self.verticalLayout.addWidget(self.buttonBox)

		#if acceptedCallback:
		#	self.buttonBox.accepted.connect(acceptedCallback)
		#else:
		self.buttonBox.accepted.connect(self.accept)

		if rejectedCallback:
			self.buttonBox.rejected.connect(rejectedCallback)
		else:
			self.buttonBox.rejected.connect(self.close)

	def accept(self):
		if self._acceptedCallback:
			self._acceptedCallback()
		self.close()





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
	msg.setWindowTitle(title)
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


def showMessageBox2022(
	parent = None,
	level = 'info',
	title = '',
	text = '',
	infomativeText = '',
	detailedText = '',
	defaultButton = None,
	buttons = None,
	moveToCursor = True,
	moveToWidget = False,
	exec_ = True
):
	"""The box factory that makes nice boxes for all purposes"""
	# text
	if title and not text:
		text = title
		title = level.capitalize()
	msg = QMessageBox(parent)

	msg.setWindowTitle(title)
	if detailedText:
		msg.setDetailedText(detailedText)
	if infomativeText:
		msg.setInformativeText(infomativeText)
	if text:
		msg.setText(text)

	# icon
	level = level.lower()
	if level=='info':
		msg.setIcon(QMessageBox.Information)
	elif level.startswith('warn'):
		level = 'warning'
		msg.setIcon(QMessageBox.Warning)
	elif level in ('error', 'critical', 'fuuuuuuck'):
		level = 'error'
		msg.setIcon(QMessageBox.Critical)
	elif level=='question':
		msg.setIcon(QMessageBox.Question)

	msg.setWindowTitle(title or level.capitalize())

	# buttons
	if isinstance(defaultButton, basestring):
		defaultButton = getattr(QMessageBox, defaultButton)
		returnText = True
	elif defaultButton is None:
		defaultButton = QMessageBox.Ok
	if buttons:
		if isinstance(buttons[0], basestring):
			buttons = [
				getattr(QMessageBox, buttons[0]),
				getattr(QMessageBox, buttons[1]),
			]
		buttons = buttons[0] | buttons[1]
	else:
		buttons = QMessageBox.Ok

	msg.setStandardButtons(buttons)
	msg.setDefaultButton(defaultButton)

	# size
	sizeHint = msg.sizeHint()
	msg.resize(sizeHint)

	# move
	if moveToWidget:
		msg.move(moveTo.mapToGlobal(moveToWidget.pos()))
	elif moveToCursor:
		cpos = QtGui.QCursor.pos()
		msg.move(QtCore.QPoint(cpos.x() - sizeHint.width()/2, cpos.y()))

	if exec_:
		x = msg.exec_()

		qmsg = QMessageBox
		if x in (qmsg.Ok, qmsg.Apply, qmsg.Ok, qmsg.Save, qmsg.Yes):
			return True
		elif x in (qmsg.No, qmsg.Cancel):
			return False
		else:
			raise NotImplementedError(str(x))
	else:
		return msg


def showMessageBox(parent, level, title='', message='',
				   buttons=None, defaultButton=None):
	from qshot import RAISE_HELL
	from qshot.qt.QtGui import QMessageBox
	from qshot.qt import QtGui
	RAISE_HELL('old showMessageBox')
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

	if defaultButton:
		defaultButton = getattr(QtGui.QMessageBox, defaultButton)
	if buttons:
		buttons = [
			getattr(QtGui.QMessageBox, buttons[0]),
			getattr(QtGui.QMessageBox, buttons[1]),
		]
		buttons = buttons[0] | buttons[1]
	box(parent, title, message, buttons, defaultButton)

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
##		six.reraise(*sys.exc_info())
##	else:
##		self.app.report_exception()

if __name__ == "__main__":
	app = QtGui.QApplication([])

	quest = showMessageBox2022(None, 'question', 'Riddle me this', '',
							   'TEXT',
							   'infomativeText'
							   '\ndetailedText',
							   defaultButton='Apply',
							   buttons=['Apply', 'No'])



	Dialog = TextDialog(None, 'Title', '<b>Mess</b>age', 'Headline', html=True)
	Dialog.show()
	app.exec_()

	mainWidget = QtGui.QWidget()
	mainWidget.show()
	filepath_unicode_check(mainWidget, u'c:/MyMovie/abc_æøå_ÆØÅ_xyz.ma')
	app.exec_()

