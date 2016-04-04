#!/usr/bin/python
from qshot.qt import QtCore, QtGui, Qt
import qshot.entities.note.note_widgets as note_widgets


class NewNoteBox(QtGui.QWidget):
	def __init__(self, parent, oldTitleEdit, oldContentWidget):
		super(NewNoteBox, self).__init__(parent)
		self.DICT = self.__dict__
		self.notePanel = parent
		self._disableReset = False
		#self.setStyleSheet('background-color:rgb(77,77,77)')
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

		lay.addWidget(self.f_subject)
		lay.addWidget(self.f_content)

		self.setContentsMargins(0,0,0,0)
		lay.setContentsMargins(0,0,0,0)
##		self.setMinimumHeight(20)
##		self.setMaximumHeight(20)
		self.setSizePolicy(QtGui.QSizePolicy.Expanding,
		                   QtGui.QSizePolicy.Minimum)
		self.setEditingDisabled('__init__')

	def setCreateMode(self, onOff):
		if onOff:
			return
			self.f_subject.setText('')
			self.f_subject.setPlaceholderText('Write Note...')
			self.f_subject.setEnabled(True)
		else:
			self.reset()
##			self.f_subject.setText('')
##			self.f_subject.setPlaceholderText('Fuck You')
##			self.f_subject.setEnabled(False)

	def reset(self, enableTotle=None):
		if self._disableReset:
			return
		if enableTotle is None:
			enableTotle = self.notePanel.linked_entity is not None
		if self.f_content.isVisible():
			title = self.f_subject
			title.setText('')
			title._currentValue = ''
			title.setEnabled(enableTotle)
			title.setPlaceholderText(['','Write Note...'][enableTotle])

			self.f_content.hide()
			self.setMinimumHeight(20)
			self.setMaximumHeight(20)

	def setEditingEnabled(self, caller):
		self.reset(True)
		title = self.f_subject
		title.setEnabled(True)
		title.setPlaceholderText('Write Note...')

	def setEditingDisabled(self, caller):
		self.reset(False)
		self.f_subject._startedEditing = False

##	def isEditing(self):
##		return self.f_subject.text() != '' or self.f_subject.hasFoxus()\
##		       or self.f_content.toPlainText() != '' or self.f_content.hasFoxus()

	def startedEditing(self):
		if not self.f_content.isVisible():
			self._disableReset = True
			self.notePanel.add_note()
			self._disableReset = False

			self.f_content.show()
			self.f_subject.setFocus()

			self.setMinimumHeight(100)
			self.setMaximumHeight(100)
			
			note_edit = self.parent().parent()
			note_edit.set_create_note_mode('creating_note')
			
##			self.parent()
##			self.notePanel.edit_area.gui._row4_noteTextWidgets.hide()
##			self.notePanel.edit_area.gui._row1_authorDateStatus.hide()
##			self.notePanel.edit_area.gui.noteCreateButtonsWidget.hide()
##			self.notePanel.edit_area.set_create_note_mode('creating_note')

	def cancelEdit(self, caller):
		self.reset(True)
		self.f_subject._startedEditing = False
		self.oldTitleEdit.setPlainText('')
		
		note_edit = self.parent().parent()
		note_edit.set_create_note_mode('read_note')		

##		self.notePanel.edit_area.gui._row4_noteTextWidgets.show()
##		self.notePanel.edit_area.gui._row1_authorDateStatus.show()
##		self.notePanel.edit_area.gui.widget.hide()
##		self.notePanel.edit_area.gui.noteCreateButtonsWidget.show()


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
		print 'onTextEdited', text
		self._onStartedEditing(text)
		self.parent().oldTitleEdit.setPlainText(text)
		self._check_subject_text()
		self.setFocus()		

	def _check_subject_text(self):
		"""Clean up contents of subject line. Applies color warning when text is too long."""
		#LOG('')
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
			if noteWidget.popups['subject_length_warning'] \
			   and  noteWidget.popups['subject_length_warning'].isVisible():
				return
			note_widgets.show_popup_message(
		        noteWidget, 'subject_length_warning',
		        "Subject line shouldn't be more than %i characters" % self.subject_max_length,
		        timeout = 2000,
		        move_to = self)
		else:
			self.setStyleSheet('border: 1px solid grey')
			if noteWidget.popups['subject_length_warning']:
				noteWidget.popups['subject_length_warning'].hide()
				
				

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
