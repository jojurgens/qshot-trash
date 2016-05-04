# -*- coding: utf-8-*-

from qshot.qt import QtCore, QtGui, Qt
import qshot.entities.note.note_widgets as note_widgets


class NewNoteBox(QtGui.QFrame):
	_defaultHeight = 40
	def __init__(self, parent, oldTitleEdit, oldContentWidget):
		super(NewNoteBox, self).__init__(parent)
		self.DICT = self.__dict__
		self.notePanel = parent
		self._disableReset = False
		#self.setStyleSheet('background-color:pink')
		self.oldTitleEdit = oldTitleEdit
		self.oldContentWidget = oldContentWidget

		lay = QtGui.QVBoxLayout(self)
		self.setLayout(lay)

		self.f_subject = NewNoteLineEdit(self)
		#self.f_subject.startedEditing.connect(self.startedEditing)
		self.f_content = QtGui.QTextEdit(self)
		self.f_content.setMaximumHeight(88)
##		self.f_content.hide()
		self.f_subject.textEdited.connect(self.startedEditing)
		self.f_subject.setObjectName('f_subject')
		self.f_content.setObjectName('f_content')
		lay.addWidget(self.f_subject)
		lay.addWidget(self.f_content)

		self.setContentsMargins(0,0,10,10)
		lay.setContentsMargins(0,0,0,0)
##		self.setMinimumHeight(20)
##		self.setMaximumHeight(20)
		self.setSizePolicy(QtGui.QSizePolicy.Expanding,
		                   QtGui.QSizePolicy.Minimum)
		self.setEditingDisabled('__init__')

	def setCreateMode(self, onOff):
		if onOff:
			retu2rn
			self.f_subject.setText('')
			self.f_subject.setPlaceholderText('Write Note...')
			self.f_subject.setEnabled(True)
		else:
			self.reset()

	def reset(self, enableTotle=None):
		if self._disableReset:
			return
		if enableTotle is None:
			enableTotle = self.notePanel.linked_entity is not None
		if self.f_content.isVisible():
			f_subject = self.f_subject
			f_subject.setText('')
			f_subject._currentValue = ''
			f_subject.setEnabled(enableTotle)
			f_subject.setPlaceholderText(['','Write Note...'][enableTotle])
			f_subject.setStyleSheet('')

			self.f_content.hide()
			self.f_content.setPlainText('')
			self.setMinimumHeight(self._defaultHeight)
			self.setMaximumHeight(self._defaultHeight)

	def setEditingEnabled(self, caller):
		self.reset(True)
		title = self.f_subject
		title.setEnabled(True)
		title.setPlaceholderText('Write Note...')

	def setEditingDisabled(self, caller):
		self.reset(False)
		self.f_subject._startedEditing = False

	def startedEditing(self, text, doAddNoteSjhit=True):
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
		self.reset(True)
		self.f_subject._startedEditing = False

		note_edit = self.parent().parent()
		note_edit.set_create_note_mode('')


class NewNoteLineEdit(QtGui.QLineEdit):
	startedEditing = QtCore.Signal()
	subject_max_length = 40

	def __init__(self, parent):
		super(NewNoteLineEdit, self).__init__(parent)
		self.setPlaceholderText('Write Note...')
		self._startedEditing = False
		self._currentValue = ''
		self.textEdited.connect(self.onTextEdited)
		##self.textChanged.connect(self.onTextChanged)

	def _onStartedEditing(self, text):
		if not self._startedEditing:
			self._startedEditing = True
			self.startedEditing.emit()

	def onTextEdited(self, text):
		self._onStartedEditing(text)
		self._check_subject_text()
		self.setFocus()

	def _check_subject_text(self):
		"""Clean up contents of subject line. Applies color warning when text is too long."""
		#LOG('')
		""" autostep
		firstword, step = get_step_from_text(self)

		stepCombo = self.gui.step_combo
		if step and stepCombo.currentText().lower() != step['code']:
			stepCombo.set_value(step['code'], blockSignals=True)
			originalPalette = stepCombo.palette()

			show_popup_message(self, 'step', 'Auto-set step', timeout=750)
			self.gui.step_label.setStyleSheet('color:yellow')
			stepCombo.setStyleSheet('color:yellow')
			QtCore.QTimer.singleShot(750, lambda: self.gui.step_label.setStyleSheet(''))
			QtCore.QTimer.singleShot(750, lambda: stepCombo.setStyleSheet(''))
		"""
		text = self.text() # stupid: make it QLineEdit
		if '\n' in text or '\t' in text or text.startswith(' '):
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

		noteWidget = self.parent().parent().parent().parent().parent()
		if len(text) > self.subject_max_length:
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
			self.setStyleSheet('border: 1px solid grey')
			if noteWidget.edit_area.popups['subject_length_warning']:
				noteWidget.edit_area.popups['subject_length_warning'].hide()



class BottomWidget(QtGui.QWidget):
	def __init__(self, parent):
		super(BottomWidget, self).__init__(parent)
		self._noteWidget = parent

		from qshot.qt.widgets import separator

		vLayout = QtGui.QVBoxLayout(self)
		hLayout1 = QtGui.QHBoxLayout()
		hLayout2 = QtGui.QHBoxLayout()

		vLayout.addWidget(separator.Separator(self))
		hLayout1.addItem(QtGui.QSpacerItem(137, 1, QtGui.QSizePolicy.Expanding,
	                                       QtGui.QSizePolicy.Minimum))
		hLayout2.addItem(QtGui.QSpacerItem(137, 1, QtGui.QSizePolicy.Expanding,
	                                       QtGui.QSizePolicy.Minimum))
		vLayout.addLayout(hLayout1)
		vLayout.addLayout(hLayout2)
		self.mainLayout = hLayout1

		#hLayout1.addWidget(QtGui.QPushButton('cock'))
		#hLayout1.addWidget(QtGui.QPushButton('faen'))
		self.labels = []
		for x in ("Task id:", "   Note id"):
			self.labels.append(QtGui.QLabel(self))
			self.labels[-1].setText(x)
			self.labels.append(QtGui.QLabel(self))
			self.labels[-1].setText(x)
		for lab in self.labels:
			lab.setEnabled(False)
			hLayout2.addWidget(lab)
		self.f_task_id = self.labels[1]
		self.f_note_id = self.labels[3]

	def insertButton(self, button):
		self.mainLayout.addWidget(button)


import qshot.entities.note.ui.reply_ui as reply_ui
class ReplyWidget(QtGui.QGroupBox):

	def __init__(self, parent, _DEBUG, _DEBUG_COLORS):
		super(ReplyWidget, self).__init__(parent)
		replybox = self
		replybox.gui = reply_ui.Ui_Form()
		replybox.gui.setupUi(replybox)
		self.setStyleSheet('background-color:darkgreen;border: 1px solid red')
		#self.gui._row6_replies.children()[0].addWidget(replybox)
		#self.reply_boxes.append(replybox)

		replybox.gui.label.hide()
		replybox.gui.label_2.hide()
		replybox.gui.f_note_id.hide()
		replybox.gui.f_id.hide()

		#notepanel_scratch.TEXTEDIT_on_textedit_sizechange(gui.f_content_edit)

		if _DEBUG:
			replybox.gui._verticalLayout.insertWidget(
				0, QtGui.QLabel('replyBox a971'))
		if _DEBUG_COLORS:
			replybox.setStyleSheet('background-color:orange')

		#		for box in self.reply_boxes:
		#box.hide()
		#box = self
		#box.gui.f_content_edit.setPlainText('')

##		#for i, reply in enumerate(replies):
##		#self.reply_boxes[i].show()
##		gui = self.reply_boxes[i].gui
##		gui.f_author.setText(reply['author']+'   ')
##		gui.f_created_at.setText(reply['created_at'].strftime('%b %d'))
##		gui.f_note_id.setText(str(reply['note_id']))
##		gui.f_id.setText(str(reply['id']))
##		gui.f_content_edit.setPlainText(reply['content'])