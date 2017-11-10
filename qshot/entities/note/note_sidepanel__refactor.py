# -*- coding: utf-8-*-

from qshot.qt import QtCore, QtGui, Qt
import qshot.entities.note.__init__ as note_init
import qshot.entities.note as _note
from qshot.entities.note import CSS
import qshot.entities.note.note_widgets as note_widgets
import qshot.entities.note._base_classes as base

from qshot.loggers import register_logger
_LOGNAME = note_init.get_logname(__file__)

class NewNoteBox(QtGui.QFrame):
	_defaultHeight = 40
	subjectEdited = QtCore.Signal(unicode)
	enterKeyPressed = QtCore.Signal()


	log = register_logger(_LOGNAME+'.NewNoteBox')
	log.debug2 = log.debug if _note.LOTSALOG else lambda x: x

	def __init__(self, parent, oldTitleEdit, oldContentWidget):
		super(NewNoteBox, self).__init__(parent)
		self.log.debug('')
		self.DICT = self.__dict__
		self.notePanel = parent
		self._disableReset = False
		self.oldTitleEdit = oldTitleEdit
		self.oldContentWidget = oldContentWidget

		lay = QtGui.QVBoxLayout(self)
		self.setLayout(lay)

		self.f_subject = NewNoteLineEdit(self)
		self.f_content = note_widgets.AutoSizeTextEdit(self)

		self.f_subject.textEdited.connect(self.startedEditing)
		self.f_subject.textEdited.connect(lambda x: self.subjectEdited.emit(x))
		self.f_subject.setObjectName('f_subject')
		self.f_content.setObjectName('f_content')
		lay.addWidget(self.f_subject)
		lay.addWidget(self.f_content)

		self.f_subject.enterKeyPressed.connect(self.enterKeyPressed)
		self.f_content.enterKeyPressed.connect(self.enterKeyPressed)

		self.setContentsMargins(0,0,10,10)
		lay.setContentsMargins(0,0,0,0)
##		#self.setSizePolicy(QtGui.QSizePolicy.Expanding,
##		                  QtGui.QSizePolicy.Minimum)
		self.setEditingDisabled('__init__')

##		self.f_subject.setStyleSheet(_note.INPUT_WIDGETS_STYLE)
##		self.f_content.setStyleSheet(_note.INPUT_WIDGETS_STYLE)


	def reset(self, enable=False, caller=None):
		self.log.debug2('caller=%s'%caller)
		if self._disableReset:
			return
		f_subject = self.f_subject

		context = self.notePanel.context
		enable = enable or (context is not None and context.entity is not None)

		self.f_subject.setText('')
		self.f_subject._currentValue = ''
		self.f_subject.setEnabled(True if enable else False)
		self.f_subject.setPlaceholderText(['','Write Note...'][enable])
		self.f_subject.setStyleSheet('')

		self.f_content.hide()
		self.f_content.setPlainText('')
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
			if doAddNoteSjhit:
				self.notePanel.add_note()
			self._disableReset = False

			self.f_content.show()
			self.f_subject.setFocus()

			self.setMinimumHeight(100)
			self.setMaximumHeight(100)

			note_edit = self.parent().parent()
			if doAddNoteSjhit:
				note_edit.set_create_note_mode('create_note')

	def cancelEdit(self, caller):
		self.log.debug('caller=%s'%caller)
		self.reset(True)
		self.f_subject._startedEditing = False

		note_edit = self.parent().parent()
		note_edit.set_create_note_mode('')


class NewNoteLineEdit(QtGui.QLineEdit):
	startedEditing = QtCore.Signal()
	enterKeyPressed = QtCore.Signal()

	log = register_logger(_LOGNAME+'.NewNoteLineEdit')
	log.debug2 = log.debug if _note.LOTSALOG else lambda x: x

	def __init__(self, parent):
		super(NewNoteLineEdit, self).__init__(parent)
		self.log.debug('')
		self.textChanged.connect(self.onTextEdited)

	def onTextEdited(self, text):
		self.log.debug2(text)
		self._onStartedEditing(text)
		self._check_subject_text(text)
		self.setFocus()

	def _onStartedEditing(self, text):
		self.log.debug2(text)
		if not self._startedEditing:
			self._startedEditing = True
			self.startedEditing.emit()

	def _check_subject_text(self, text):
		"""Clean up contents of subject line. Applies color warning when text is too long."""
		text = self.text() # stupid: make it QLineEdit
		if '\n' in text or '\t' in text or text.startswith(' '):
			self.log.debug(text)
			text = text.replace('\n', ' ').replace('\t', ' ').replace('  ', ' ')

			textCursor = self.textCursor()
			textCursor_position = textCursor.position()

			if text.startswith(' '):
				if textCursor_position==1:
					textCursor_position = 0
				text = text[1:]

			self.gui.f_subject.setText(text)

			textCursor.setPosition(textCursor_position)#, QtGui.QTextCursor.KeepAnchor)
			self.gui.f_subject.setTextCursor(textCursor)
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
		keyPress = QtCore.QEvent.KeyPress
		if event.type() == QtCore.QEvent.KeyPress \
		   and event.key() in (Qt.Key_Enter, Qt.Key_Return):
			self.enterKeyPressed.emit()
		super(NewNoteLineEdit, self).keyPressEvent(event)


import qshot.entities.note.ui.reply_ui as reply_ui
class ReplyWidget(QtGui.QWidget):
	log = register_logger(_LOGNAME+'.ReplyWidget')

	def __init__(self, parent):
		super(ReplyWidget, self).__init__(parent)
		self.log.debug('')
		replybox = self
		replybox.gui = reply_ui.Ui_Form()
		replybox.gui.setupUi(self)
		self.gui.f_content.setStyleSheet(_note.INPUT_WIDGETS_STYLE)


##		Form = self
##		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Preferred, QtGui.QSizePolicy.Minimum)
##		sizePolicy.setHorizontalStretch(0)
##		sizePolicy.setVerticalStretch(0)
##		sizePolicy.setHeightForWidth(Form.sizePolicy().hasHeightForWidth())
##		Form.setSizePolicy(sizePolicy)

		#self._verticalLayout = QtGui.QVBoxLayout(Form)
		#self._verticalLayout.setSpacing(0)
		#self._verticalLayout.setSizeConstraint(QtGui.QLayout.SetMinimumSize)
		#self._verticalLayout.setMargin(0)


		replybox.gui.label.hide()
		replybox.gui.label_2.hide()
		replybox.gui.f_note_id.hide()
		replybox.gui.f_id.hide()