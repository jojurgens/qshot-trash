# 2019-06-09: Deleted tiny NoteBox - used by InfoPanel in Qshot 2.x
# Last seen in 1a09956c64cd822b8152c242dde76ebfe07122d1

import qshot
from qshot.qt import QtCore, QtGui, Qt, qthelpers as qth, qtwidgets2 as qtw
import qshot.entities.note.__init__ as note_init
from qshot.entities.note import CSS

import qshot.entities.note.widgets as note_widgets
import qshot.entities.note.widgets.text as text_widgets

from qshot import loggers
from qshot.qsix import unicode
_NOTES_LOGNAME = note_init._getLogName(__file__)

class NewNoteBox(qtw.Frame):
	_defaultHeight = 40
	subjectEdited = QtCore.Signal(unicode)
	enterKeyPressed = QtCore.Signal()
	saveBitch = QtCore.Signal()
	pasteImageOnUnsavedNote = QtCore.Signal()

	log = loggers.getLogger(_NOTES_LOGNAME+'.NewNoteBox')
	log.debug2 = log.nag #if note_init.LOTSALOG else lambda x: x

	def __init__(self, parent, noteApp18,  oldTitleEdit, oldContentWidget):
		super(NewNoteBox, self).__init__(parent)
		self.log.debug('')
		self.DICT = self.__dict__
		self.notePanel = parent
		self.setObjectName(parent.objectName()+'/NewNoteBox')
		self.NoteApp = qshot.connect_app2018(self, noteApp18)
		self._disableReset = False
		self.oldTitleEdit = oldTitleEdit
		self.oldContentWidget = oldContentWidget
		self.buildWidget()

	def buildWidget(self):
		self.f_subject = NewNoteLineEdit(self)
		self.f_subject.setObjectName('f_subject')
		self.f_subject.textEdited.connect(self.startedEditing)
		self.f_subject.textEdited.connect(lambda x: self.subjectEdited.emit(x))
		self.f_subject.setMinimumHeight(25)
		self.f_subject.pasteImageOnUnsavedNote.connect(self.pasteImageOnUnsavedNote)

		self.f_content = text_widgets.AutoSizeTextEdit(self)
		self.f_content.setObjectName('f_content')
		self.f_content.pasteImage.connect(self.pasteImageOnUnsavedNote)

		lay = self.mainLayout = QtGui.QVBoxLayout(self)
		lay.setContentsMargins(0,5,0,0) # ltrb
		self.setLayout(lay)

		if note_init.SHOW_PENCIL_ICON:
			subjectLineLayout = QtGui.QHBoxLayout()
			lay.addLayout(subjectLineLayout)
			label = QtGui.QPushButton(self)
			label.setFlat(True)
			label.setIcon(icon.QIcon)
			label.setIconSize(QtCore.QSize(20, 20))
			label.setFixedSize(QtCore.QSize(20, 20))

			subjectLineLayout.addWidget(label)
			subjectLineLayout.addWidget(self.f_subject)
		else:
			lay.addWidget(self.f_subject)
		lay.addWidget(self.f_content)

		self.f_subject.enterKeyPressed.connect(self.enterKeyPressed)
		self.f_content.enterKeyPressed.connect(self.enterKeyPressed)

		self.setContentsMargins(0,0,0,10) # ltrb
		lay.setContentsMargins(0,0,0,0)
		self.setEditingDisabled('build')

	def reset(self, enable=False, caller=None):
		self.log.debug2('caller=%s'%caller)
		if self._disableReset:
			return
		context = self.NoteApp.context
		enable = enable or (context is not None and context.entity is not None)
		self.f_subject.setText('')
		self.f_subject._currentValue = ''
		self.f_subject.setEnabled(True if enable else False)
		self.f_subject.setPlaceholderText(['','Write New Note...'][enable])
		self.f_subject.setStyleSheet('')

		self.f_content.hide()
		self.f_content.setPlainText('')
		if self._defaultHeight:
			self.setMinimumHeight(self._defaultHeight)
			self.setMaximumHeight(self._defaultHeight)

	def setEditingEnabled(self, caller):
		self.log.debug('caller=%s'%caller)
		self.reset(True)
		title = self.f_subject
		title.setEnabled(True)
		title.setPlaceholderText('Write Note...')

	def setEditingDisabled(self, caller):
		self.log.debug('caller=%s'%caller)
		self.reset(False)
		self.f_subject._startedEditing = False

	def startedEditing(self, text, doAddNoteSjhit=True, caller=''):
		self.log.debug2('caller=%s'%caller)
		if not self.f_content.isVisible():
			self._disableReset = True
			if doAddNoteSjhit and 'Note' in str(self.notePanel):
				# If this widget belongs to the NotePanel (not the MoviePanel)
				# set visibility and enabled state of various widgets, fill combos, etc
				self.notePanel.add_note()
			self._disableReset = False

			self.f_content.show()
			self.f_subject.setFocus() # is this necessary?
			self.setMinimumHeight(100)
			self.setMaximumHeight(100)

	def _isNotePanel(self):
		# is this the NotePanel or the InfoPanel?
		return 'Note' in str(self.notePanel)

	def cancelEdit(self, caller):
		self.log.debug('caller=%s'%caller)
		self.reset(True)
		self.f_subject._startedEditing = False

		note_edit = self.parent().parent()
		note_edit.set_create_note_mode('')


class NewNoteLineEdit(QtGui.QLineEdit):
	startedEditing = QtCore.Signal()
	enterKeyPressed = QtCore.Signal()
	pasteImageOnUnsavedNote = QtCore.Signal()

	log = loggers.getLogger(_NOTES_LOGNAME+'.NewNoteLineEdit')
	log.debug2 = log.debug if note_init.LOTSALOG else lambda x: x

	def __init__(self, parent):
		super(NewNoteLineEdit, self).__init__(parent)
		self.log.debug('')
		self.textChanged.connect(self.onTextEdited)

	def onTextEdited(self, text):
		#self.log.nag2(text)
		self._onStartedEditing(text)
		self._check_subject_text(text)
		self.setFocus()

	def _onStartedEditing(self, text):
		#self.log.debug2(text)
		if not self._startedEditing:
			self._startedEditing = True
			self.startedEditing.emit()

	def _check_subject_text(self, text):
		"""Clean up contents of subject line. Applies color warning when text is too long."""
		text = self.text() # stupid: make it QLineEdit
		if '\n' in text or '\t' in text or text.startswith(' '):
			self.log.debug(text)
			text = text.replace('\n', ' ').replace('\t', ' ').replace('  ', ' ')

			cursor_position = self.cursorPosition()
			if text.startswith(' '):
				if cursor_position==1:
					cursor_position = 0
				text = text[1:]

			self.setText(text)
			self.setCursorPosition(cursor_position)#, QtGui.Qcursor.KeepAnchor)
			return

	def _checkTextLength(self, text):
		noteWidget = self.parent().parent().parent().parent().parent()
		if len(text) > self.subject_max_length:
			self.log.debug(text)
			self.setStyleSheet('color: red}')
			if noteWidget.edit_area.popups['subject_length_warning'] \
			   and  noteWidget.edit_area.popups['subject_length_warning'].isVisible():
				return
			note_widgets.show_popup_message(
		        noteWidget, 'subject_length_warning',
		        "Subject line shouldn't be more than %i characters" % self.subject_max_length,
		        timeout = 2000,
		        move_to = self)
		else:
			self.setStyleSheet(CSS)
			if noteWidget.edit_area.popups['subject_length_warning']:
				noteWidget.edit_area.popups['subject_length_warning'].hide()

	def keyPressEvent(self, event):
		if event.type() == QtCore.QEvent.KeyPress \
		   and event.key() in (Qt.Key_Enter, Qt.Key_Return):
			self.enterKeyPressed.emit()

		if event.modifiers() & Qt.ControlModifier:
			if event.key()==Qt.Key_V:
				mimedata = qth.clipboardMimeData()
				if mimedata.hasImage() or mimedata.hasUrls():
					self.pasteImageOnUnsavedNote.emit()
					event.ignore()
					return

		super(NewNoteLineEdit, self).keyPressEvent(event)

	def editingFinished(self, *x):
		super(NewNoteLineEdit, self).editingFinished(*x)

	def returnPressed(self, *x):
		super(NewNoteLineEdit, self).returnPressed(*x)

import qshot.entities.note.ui.reply_ui as reply_ui

##_GOBSCHMACK = ['red', 'green', 'yellow', 'blue', 'brown', 'fuchsia', 'maroon', 'pink']
class ReplyWidget(QtGui.QWidget):
	log = loggers.getLogger(_NOTES_LOGNAME+'.ReplyWidget')
	#_debugColor = 0

	def __init__(self, parent, objectName=''):
		super(ReplyWidget, self).__init__(parent)
		replybox = self
		replybox.gui = reply_ui.Ui_Form()
		replybox.gui.setupUi(self)
		self.gui.f_content.setStyleSheet(note_init.CSS['textWidgets'])
		replybox.gui.label.hide()
		replybox.gui.label_2.hide()
		replybox.gui.f_note_id.hide()
		replybox.gui.f_id.hide()
		self.setObjectName(objectName)
		self.gui.f_content.setObjectName(objectName+'/content')
		self.currentSize = self.width(), self.height()


	def loadReply(self, reply):
		gui = self.gui
		gui.f_author.setText(reply['author']+'   ')
		gui.f_created_at.setText(reply['created_at'].strftime('%b %d'))
		gui.f_note_id.setText(str(reply['note_id']))
		gui.f_id.setText(str(reply['id']))
		gui.f_content.setText(reply['content'])

		self.show()
##		#QtGui.QApplication.processEvents() # damnit
##		if 1:
##			self.setToolTip('height: %i' % self.height())
##			print('NISSE', size.height(), self.gui.f_content.toPlainText(), self)
##			#self.setStyleSheet('background-color: %s' % _GOBSCHMACK[ReplyWidget._debugColor])
##			#if ReplyWidget._debugColor == len(_GOBSCHMACK)-1:
##			#	ReplyWidget._debugColor = 0
##			#else:
##			#	ReplyWidget._debugColor += 1
		self.adjustSizes()

	def adjustSizes(self, processEvents=True):

##		self.setMinimumHeight(12345)
##		self.setMaximumHeight(12345)
		##if processEvents:
		##	QtGui.QApplication.processEvents()
		gui = self.gui
		textHeight = gui.f_content.sizeHint().height()
		if textHeight > 250:
			textHeight = 250
##		contentExtraHeight = 0
		gui.f_content.setFixedHeight(textHeight)

##		widgetHeight
		extraHeight = 50
		targetHeihght = textHeight + extraHeight
##		if targetHeihght > 250:
##			targetHeihght = 250
		self.setMinimumHeight(targetHeihght)
		self.setMaximumHeight(targetHeihght)
##		gui.f_author.setText(gui.f_author.text() + ' %ipx' % size.height())
####		self.currentSize = self.width(), self.height()
##		print('adjustSizes', self.width(), self.height())
##		cont = gui.f_content
##		text = gui.f_content.toPlainText()

##
##		from qshot.qt.QtGui import QFontMetrics
##		fontMetrics =  QFontMetrics(cont.document().defaultFont())
##
	def resizeEvent(self, e):
		#if (self.width(), self.height()) != self.currentSize:
		self.adjustSizes()
##
##		super(ReplyWidget, self).resizeEvent(e)

##	def resetSizes(self):



"""
-------------------------------------------------------------------------------
|  {label}                                                       |   blablabla |
--------------------------------------------------------------------------------
|      |  text                                                                 |
--------------------------------------------------------------------------------

"""