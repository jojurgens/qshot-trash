import warnings
from qshot.qt import QtGui, QtCore, Qt
import qshot.gui.tagEditor2

class TagEditor2017(qshot.gui.tagEditor2.Editor2):
	def __init__(self, parent):
		super(TagEditor2017, self).__init__(parent)
		self._completerClass = TagCompleter
		self.tagCreated.connect(self.afterTagCreated)

	def setCompleterArguments(self, class_=None, words=None,
	                          app = None,
	                          reader=None, readerArguments=None):
		self._completerClass = class_ or TagCompleter
		self._words = words
		self.app = app
		self._reader = reader
		self._readerArguments = readerArguments


	def setCompleter(self, completer=None):
		if completer is None:
			completer = self._completerClass(self._words, self, self.app,
			                                 self._reader, self._readerArguments)
		super(TagEditor2017, self).setCompleter(completer)
		return

	def afterTagCreated(self, tag):
		if tag not in self._words:
			if not self._completerClass:
				warnings.warn('Cannot update completer when completerClass not defined')
			else:
				self._words.append(tag)
				self.setCompleter()



class TagCompleter(QtGui.QCompleter):
	def __init__(self, words, parent, app, reader, _readerArguments):
		self.app = app
		if words:
			self._words = words
		else:
			self._words = reader(**_readerArguments)
		super(TagCompleter, self).__init__(self._words, parent)

		self.setCaseSensitivity(Qt.CaseInsensitive)
		self.setPopup(qshot.gui.tagEditor2.CompleterPopup(parent))



