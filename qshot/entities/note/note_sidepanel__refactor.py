#!/usr/bin/python
from qshot.qt import QtCore, QtGui, Qt



class NewNoteBox(QtGui.QFrame):
	def __init__(self, parent, oldTitleEdit, oldContentWidget):
		super(NewNoteBox, self).__init__(parent)
		self.notePanel = parent
		self.setStyleSheet('background-color:rgb(77,77,77)')
		self.oldTitleEdit = oldTitleEdit
		self.oldContentWidget = oldContentWidget

		lay = QtGui.QVBoxLayout(self)
		self.setLayout(lay)

		self.newNote_titleEdit = NewNoteLineEdit(self)
		self.newNote_titleEdit.startedEditing.connect(self.startedEditing)
		self.newNote_contentEdit = QtGui.QTextEdit(self)
		self.newNote_contentEdit.setMaximumHeight(88)
##		self.newNote_contentEdit.hide()

		lay.addWidget(self.newNote_titleEdit)
		lay.addWidget(self.newNote_contentEdit)

		self.setContentsMargins(0,0,0,0)
		lay.setContentsMargins(0,0,0,0)
##		self.setMinimumHeight(20)
##		self.setMaximumHeight(20)
		self.setSizePolicy(QtGui.QSizePolicy.Expanding,
		                   QtGui.QSizePolicy.Minimum)
		self.setEditingDisabled('__init__')

	def setCreateMode(self, onOff):
		return
		if onOff:
			self.newNote_titleEdit.setText('')
			self.newNote_titleEdit.setPlaceholderText('Write Note...')
			self.newNote_titleEdit.setEnabled(True)
		else:
			self.newNote_titleEdit.setText('')
			self.newNote_titleEdit.setPlaceholderText('Fuck You')
			self.newNote_titleEdit.setEnabled(False)

	def reset(self, enableTotle):
		title = self.newNote_titleEdit
		title.setText('')
		title._currentValue = ''
		title.setEnabled(enableTotle)
		title.setPlaceholderText(['','Write Note...'][enableTotle])

		self.newNote_contentEdit.hide()
		self.setMinimumHeight(20)
		self.setMaximumHeight(20)

	def setEditingEnabled(self, caller):
		self.reset(True)
		title = self.newNote_titleEdit
		title.setEnabled(True)
		title.setPlaceholderText('Write Note...')

	def setEditingDisabled(self, caller):
		self.reset(False)
		self.newNote_titleEdit._startedEditing = False

	def startedEditing(self):
		self.notePanel.add_note()
		self.newNote_contentEdit.show()
		self.setMinimumHeight(100)
		self.setMaximumHeight(100)
		self.notePanel.edit_area.gui.frame_edit_note.hide()

	def cancelEdit(self, caller):
		self.reset(True)
		self.newNote_titleEdit._startedEditing = False
		self.oldTitleEdit.setPlainText('')
		self.notePanel.edit_area.gui.frame_edit_note.show()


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