# -*- coding: utf-8-*-
from __future__ import division
from qshot.qsix import basestring, map2
import sys
import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.QtGui import QMessageBox
import qshot.qt.all as qt
import qshot.icons2 as qicons

def filepath_unicode_check(widget, path):
	"""Check if path contains none-ASCII characters. Displays a QMessageBox
	error if ``widget`` is passed, otherwise raises an exception"""
	wrongness = False
	try:
		if sys.version_info.major==2:
			path.decode('ascii')
		else:
			if len(path) != len(path.encode()):
				wrongness = True
	except UnicodeDecodeError:
		wrongness = True

	if wrongness:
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
			QtGui.QMessageBox.critical(
				widget, "Unicode Unicorn", u"ÆØÅ!"
			)
		else:
			raise ValueError('Illegal characters in path')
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
	def __init__(self, parent, text, title='message', html=False, icon=None, width=600, height=300, textStyleSheet=None):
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

		if textStyleSheet is not None:
			self.plainTextEdit.setStyleSheet(textStyleSheet)
		else:
			self.plainTextEdit.setStyleSheet('font: 10pt')

		if width or height:
			self.resize(width or self.width(), height or self.height())

	def resizeEvent(self, event):
		super(TextDialog2, self).resizeEvent(event)
		print(self.width(), self.height())


class MegaDialog(QtGui.QDialog):
	"""
	Only used once, but quite useful. This class probably exists somewhere
	as well, but I can't remember where
	"""
	buttonClicked = QtCore.Signal(str)

	def __init__(self, parent,
	             title = 'title',
	             message ="message",
	             text = 'text',
	             message2 = "message2",
				 readOnly = False,
	             offerRestart = False,
	             buttons = None,
	             showOk = False,
	             showYes = True,
	             showCancel = True,
	             width = 400,
	             height = 130,
	             exitOnClose = False,
	             showDetails= False,
				 font = None
	             ):
		# FIXME:
		# use rich text edit
		# rename message=inforantiveText, text=detailedText, message2=finalText/bottomText/something:
		# accepted, reject, pass callbacks
		super(MegaDialog, self).__init__(parent)

		self.setWindowModality(QtCore.Qt.ApplicationModal)
		self.resultText = ''
		self.resultCodes = {
		  'Ok': QtGui.QDialogButtonBox.Ok,
		  'Cancel': QtGui.QDialogButtonBox.Cancel,
		  'Yes': QtGui.QDialogButtonBox.Yes,
		}
		self.exitOnClose = exitOnClose
		self.defaultHeight = None
		self.offerRestart = offerRestart

		from qshot.gui.ui.message_with_details_ui import Ui_Form
		self.gui = Ui_Form()
		self.gui.setupUi(self)
		self.gui.message.setTextInteractionFlags(Qt.TextSelectableByMouse)
		#import qshot.icons2 as qicons2
		#self.gui.unicorn.setPixmap(qicons2.stupid.rails_unicorn.getQPixmap())

		import qshot.icons2 as qicons2
		self.setWindowIcon(qicons2.stupid.rails_unicorn.getQIcon())
		self.gui.plainTextEdit.setVisible(showDetails)
		if font:
			self.gui.plainTextEdit.setFont(font)
		self.gui.showDetails.hide()
		self.gui.showDetails.setChecked(showDetails)
		self.gui.unicorn.hide()

		self.setWindowTitle(title)
		self.resize(width, height)

		self.gui.message.setText(message)
		if text:
			self.gui.plainTextEdit.setPlainText(text)
			self.gui.showDetails.show()

		if readOnly:
			self.gui.plainTextEdit.setReadOnly(True)

		if offerRestart:
			self.gui.message2.setText(message2)
		else:
			self.gui.message2.hide()

		if showOk and showCancel:
			self.gui.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel|QtGui.QDialogButtonBox.Ok)
		elif showYes and showCancel:
			self.gui.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel|QtGui.QDialogButtonBox.Yes)
		else:
			if showOk:
				self.gui.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Ok)
			elif showCancel:
				self.gui.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel)
			else:
				self.gui.buttonBox.hide()
			self.gui.buttonBox.setMaximumWidth(75)

##		self.gui.buttonBox.accepted.connect(lambda *x: self.onClicked('Ok'))
##		self.gui.buttonBox.rejected.connect(lambda *x: self.onClicked('Cancel'))

		self.buttons = {}
		if buttons:
			layout = self.gui.buttonArea.layout()
			buttons.reverse()
			for label in buttons:
				self.buttons[label] = QtGui.QPushButton(label)
				self.gui.buttonArea.layout().insertWidget(1, self.buttons[label])
				self.buttons[label].clicked.connect(lambda *x: self.onClicked(label))
				#self.resultCodes[label] = resultCode
		self.show()

		self.gui.buttonBox.rejected.connect(lambda *x: self.onClicked('Cancel'))
		self.gui.buttonBox.accepted.connect(lambda *x: self.onClicked('OK'))
		self.gui.showDetails.clicked[bool].connect(self.toggleDetails)

	def toggleDetails(self, onOff):
		if not self.defaultHeight:
			self.defaultHeight = self.height()
		if onOff:
			self.gui.plainTextEdit.show()
			self.resize(self.width(), self.defaultHeight + 200)
		else:
			self.gui.plainTextEdit.hide()
			self.resize(self.width(), self.defaultHeight)

	def onClicked(self, what):
		#self.clicked.emit(what)
		#print what, self.resultCodes[what]
		#self.setResult(self.resultCodes[what])
		self.resultText = what
		self.buttonClicked.emit(what)
		self.close()
		if self.offerRestart and what.lower()=='ok':
			self.parent().restart()

	def closeEvent(self, event):
		super(MegaDialog, self).closeEvent(event)
		if self.exitOnClose:
			# probably redundant, but just to be on the safe side
			sys.exit(0)

class SomeOtherOldDialog(QtGui.QMainWindow):
	"""From old version of qshot.qt.window. Only used once"""
	clickedOk = QtCore.pyqtSignal()
	clickedCancel = QtCore.pyqtSignal()

	def __init__(self, parent, title='', text='', font='', fontSize=9,
	             okButtonText='OK', cancelButtonText='Cancel',
	             buttons=True, show=True, width=300, height=200, app_id=None,
	             horizontalLayout = True, wait=None):
		assert parent is not None
		QtGui.QDialog.__init__(self, parent)
		print('windows.Dialog is deprecated') # breakpoint 2015-09-02
		self._app_id = app_id
		self.title = title

		if horizontalLayout:
			self.layout = QtGui.QHBoxLayout(self)
		else:
			self.layout = QtGui.QVBoxLayout(self)
		self.setLayout(self.layout)
		self.textBox = QtGui.QTextBrowser()

		self.textBox.setOpenLinks(False)
		self.textBox.anchorClicked.connect(self.linkClicked)

		if title:
			try:
				self.setCaption(title)
			except:
				pass
		if text:
			self.textBox.setText(text)
		if font:
			self.textBox.setStyleSheet('font: %spt "%s";' % (fontSize, font))
		self.layout.addWidget(self.textBox)


		if QtCore.PYSIDE:
			self.resize(width, height)
		else:
			geometry = None
			if self._app_id:
				qsettings = QtCore.QSettings(*self._app_id)
				qsettings.beginGroup('Dialog/'+self.title)
				if map2(str, qsettings.allKeys()):
					geometry = qsettings.value('geometry', None).toByteArray()

			if geometry:
				self.restoreGeometry(geometry)
			elif width:
				self.resize(width, height)

		if wait:
			pushButton = WaitButton(self, text='Close', wait=wait)
			self.layout.addWidget(pushButton)
			self.connect(pushButton, QtCore.SIGNAL("clicked()"), self.close)
		elif buttons:
			pushButton = QtGui.QPushButton(okButtonText)
			self.layout.addWidget(pushButton)
			self.connect(pushButton, QtCore.SIGNAL("clicked()"), self.close)

		if show:
			self.show()

	def linkClicked(self, url):
		#prinxt str(url.toString()) #PYSIDE
		print('Dialog.linkClicked', url)

	def addResource(self, url, pixmap):
		self.textBox.addResource(QtGui.QTextBrowser.ImageResource,
		                         QtGui.QUrl(url), pixmap)

	def closeEvent(self, event):
		if self._app_id:
			qsettings = QtCore.QSettings(*self._app_id)
			qsettings.beginGroup('WaitWindow/'+self.title)
			qsettings.setValue('geometry', self.saveGeometry())
			qsettings.endGroup()
		super(Dialog, self).closeEvent(event)


def showQuestion(parent, # type QtGui.QWidget
				 text = '',
				 title = 'Confirm',
				 informativeText = '',
				 detailedText = '',
				 defaultButton = None, # type: ignore # (QtGui.QMessageBox button or string)
				 buttons = None, # type: ignore # (QtGui.QMessageBox button or string)
				 moveToCursor = True,
				 moveToWidget = None, # type QtGui.QWidget
				 returnBool = True,
				 showDetails = True,
				 exec_ = True
				 ):
	""" ::
	Shows a question QMessageBox.

		--------------------------------------
	   | title                                |
	   |--------------------------------------|
	   |   text                               |
	   |                                      |
	   |   detailedText                       |
	   |                                      |
	   |   button detailedText-button button  |
	   |                                      |
	   |   -------------------------------    |
	   |  |      detailedText box         |   |
	   |  |                               |   |
	   |   -------------------------------    |
	   |                                      |
		--------------------------------------

	* Returns QMessageBox if ``returnBool`` and ``exec_`` are False.
	* Returns True or False if ``returnBool`` and ``exec_`` are True.
	* Returns button role if ``returnBool`` is False and ``exec_`` is True.
	* Type hinting be damned.
	"""
	QMessageBox = QtGui.QMessageBox

	defaultButton = defaultButton or QMessageBox.Yes
	buttons = buttons or QMessageBox.Yes | QMessageBox.No

	msg = QMessageBox(parent)
	if text:
		msg.setText(text)
	if informativeText:
		msg.setInformativeText(informativeText)
	if detailedText:
		msg.setDetailedText(detailedText)
		if showDetails:
			for button in msg.buttons():
				if msg.buttonRole(button) == QMessageBox.ActionRole:
					button.click()
	if title:
		msg.setWindowTitle(title)

	msg.setStandardButtons(buttons)
	msg.setDefaultButton(defaultButton)
	msg.setIcon(QMessageBox.Question)
	sizeHint = msg.sizeHint()
	msg.resize(sizeHint)

	if moveToWidget:
		msg.move(moveTo.mapToGlobal(moveToWidget.pos()))

	if moveToCursor:
		cpos = QtGui.QCursor.pos()
		msg.move(QtCore.QPoint(cpos.x() - sizeHint.width() // 2, cpos.y()))

	if not exec_:
		return x
	else:
		x = msg.exec_()
		if returnBool:
			return x in  (QMessageBox.Ok, QMessageBox.Yes,
						  QMessageBox.YesAll, QMessageBox.YesToAll)
		else:
			return x


def showMessageBox(
	    parent = None,
	    level = 'info',
	    title = '',
	    text = '',
	    infomativeText = '',
	    detailedText = '',
		showDetailedText = True,
		detailedTextFont = '', # type: str | qt.QFont
 	    defaultButton = None, # type: QMessageBox.StandardButton | str
	    buttons = None,
	    moveToCursor = False,
	    moveToWidget = False,
	    exec_ = True
	):
	"""
	The box factory that makes all other box factories look stupid. ::


		--------------------------------------
	   | title                                |
	   |--------------------------------------|
	   |   text                               |
	   |                                      |
	   |   detailedText                       |
	   |                                      |
	   |   button detailedText-button button  |
	   |                                      |
	   |   -------------------------------    |
	   |  |      detailedText box         |   |
	   |  |                               |   |
	   |   -------------------------------    |
	   |                                      |
		--------------------------------------

	"""
	# FixMe: showMessageBox and showMessageBox are very similar
	if isinstance(parent, qt.QMenu):
		raise TypeError('parent is QMenu')

	# text
	if level and level not in ('info', 'warning', 'warn', 'error', 'critical', 'question'):
		qshot.RAISE_HELL("level not in ('info', 'warning', 'warn', 'error', 'critical')") # question
		if not title and not text:
			title = 'info'
			text = level
			level = 'info'

	if title and not text:
		text = title
		title = level.capitalize()

	msg = QMessageBox(parent)
	msg.setWindowTitle(title)

	if infomativeText:
		msg.setInformativeText(infomativeText)

	if text:
		msg.setText(text)

	if detailedText:
		msg.setDetailedText(detailedText)
		if detailedTextFont:
			widget = msg.findChild(QtGui.QTextEdit)
			if widget:
				if isinstance(detailedTextFont, basestring):
					detailedTextFont = QtGui.QFont(detailedTextFont)
				widget.setFont(detailedTextFont)
		if showDetailedText:
			for button in msg.buttons():
				if msg.buttonRole(button) == QMessageBox.ActionRole:
					button.click()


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
	elif defaultButton is None:
		defaultButton = QMessageBox.Ok

	if buttons:
		"""
		If passing butts as text...

		for i, butt in enumerate(buttons):
			if isinstance(butt, basestring):
				buttons[i] = getattr(QMessageBox, butt)
		if len(buttons)>1:
			from functools import reduce
			import operator
			buttons = reduce(operator.or_, buttons)
		"""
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
		msg.move(moveToWidget.mapToGlobal(moveToWidget.pos()))
	elif moveToCursor:
		cursorPos = QtGui.QCursor.pos()
		msg.move(QtCore.QPoint(cursorPos.x() - sizeHint.width() / 2, cursorPos.y()))

	if exec_:
		result = msg.exec_()
		b = QMessageBox if hasattr(QMessageBox, 'Apply') else QMessageBox.StandardButton
		if result in (
			b.Apply,
			b.Ok,
			b.Yes,
			b.YesAll,
			b.YesToAll,
			b.Save,
			b.SaveAll,
			b.Retry
		):
			return True
		elif result in (
			b.Cancel,
			b.Close,
			b.Discard,
			b.Escape,
			b.Ignore,
			b.No,
			b.NoAll,
			b.NoToAll,
		): # Reset RestoreDefaults Retry
			return False
		else:
			return False
	else:
		return msg




##	msgBox = QtGui.QMessageBox(self)
##	msgBox.setText('Fuck yeah, man!')
##	msgBox.addButton(QtGui.QPushButton('Awesome'), QtGui.QMessageBox.RejectRole)
##	msgBox.addButton(QtGui.QPushButton('Nice'), QtGui.QMessageBox.NoRole)
##	msgBox.addButton(QtGui.QPushButton('Qshot Rulez'), QtGui.QMessageBox.YesRole)
##	msgBox.addButton(QtGui.QPushButton("Nice going, daddy'o"), QtGui.QMessageBox.AcceptRole)
##	#msgBox.addButton(QtGui.QPushButton('Ok'), QtGui.QMessageBox.RejectRole)

	#app.exec_()

def fileSavedDialog(parent, filepath, message='Oh Boy!', openFile=True):
	from qshot import Path
	msg_box = QtGui.QMessageBox(parent)
	msg_box.setText(message)

	if isinstance(filepath, (list, tuple)):
		filepath = filepath[0]

	if sys.platform != 'darwin':
		 # defaultButton to the left on Windows/Linux, or Randi will be angry
		msg_box.addButton("Ok", QtGui.QMessageBox.AcceptRole)

	show_file_button = msg_box.addButton("Show File", QtGui.QMessageBox.ActionRole)
	show_file_button.clicked.connect(lambda: Path(filepath).selectfile())
	if openFile:
		open_file_button = msg_box.addButton("Open File", QtGui.QMessageBox.ActionRole)
		open_file_button.clicked.connect(lambda: Path(filepath).startfile())
	msg_box.addButton('Qshot Rulez', QtGui.QMessageBox.RejectRole)

	if sys.platform == 'darwin':
		 # defaultButton to the right on Mac
		msg_box.addButton("Ok", QtGui.QMessageBox.AcceptRole | QtGui.QMessageBox.ButtonRole.RejectRole)
	msg_box.exec_()



if __name__ == "__main__":
	app = QtGui.QApplication([])
	showFilesDialog(None, [__file__], 'Happy Ballz')

	dlg = MegaDialog(
		None,
		title='MegaDialog',
		message="I'm Angry Now",
		text='asdsadasdasd',
		message2="Do you want to restart Qshot?",
		offerRestart=False,
		buttons=None,
		showOk=False,
		showYes=True,
		showCancel=True,
		width=400,
		height=130,
		exitOnClose=False,
		showDetails=False,
	)
	dlg.move(300,300)
	dlg.show()

	quest = showMessageBox(
		None,
		level='question',
		title='Riddle me this',
		text='text',
		infomativeText='infomativeText',
		detailedText='\ndetailedText',
		defaultButton='Apply',
		buttons=['Apply', 'No']
		#buttons=['Apply', QMessageBox.StandardButton.Yes, QMessageBox.StandardButton.SaveAll]
	)

	Dialog = TextDialog(None, 'TextDialog', text='<b>Mess</b>age', headerText='Headline', html=True)
	Dialog.move(1000, 300)
	Dialog.show()

	mainWidget = QtGui.QWidget()
	mainWidget.show()
	filepath_unicode_check(mainWidget, u'c:/MyMovie/abc_æøå_ÆØÅ_xyz.ma')
	mainWidget.hide()
