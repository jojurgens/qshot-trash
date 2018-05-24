"""Base classes that are inherited by the main Note classes. Thse inherit
from Qt widgets, an d all calls to super happen from here. This makes
reloading live code work a lot better"""
from qshot.qt import QtGui, QtCore


# base classes for variuos Note classes. These inherit from
class _NoteEditArea_base(QtGui.QWidget): # less errors when reloading live code
	signal_request_reload = QtCore.Signal(int)
	signal_reply_saved = QtCore.Signal(int, int, str)

class NewNoteLineEdit(QtGui.QLineEdit):
	startedEditing = QtCore.Signal()

	def __init__(self, parent):
		super(NewNoteLineEdit, self).__init__(parent)
		self.setPlaceholderText('Write Note...')
		self._startedEditing = False
		self._currentValue = ''
		self.textEdited.connect(self.onTextEdited)
		##self.textChanged.connect(self.onTextChanged)