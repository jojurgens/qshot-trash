#!/usr/bin/python
from qshot.qt import QtCore, QtGui, Qt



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

			self.notePanel.edit_area.gui.frame_edit_note.hide()
			self.notePanel.edit_area.gui.row_authorDate.hide()
			self.notePanel.edit_area.gui.noteCreateButtonsWidget.hide()
			self.notePanel.edit_area.gui.widget.show()

	def cancelEdit(self, caller):
		self.reset(True)
		self.f_subject._startedEditing = False
		self.oldTitleEdit.setPlainText('')
		self.notePanel.edit_area.gui.frame_edit_note.show()
		self.notePanel.edit_area.gui.row_authorDate.show()
		self.notePanel.edit_area.gui.widget.hide()
		self.notePanel.edit_area.gui.noteCreateButtonsWidget.show()


class NewNoteLineEdit(QtGui.QLineEdit):
	startedEditing = QtCore.Signal()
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
		self.setFocus()

	##def onTextChanged(self, text):
	##	print 'onTextChanged', text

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