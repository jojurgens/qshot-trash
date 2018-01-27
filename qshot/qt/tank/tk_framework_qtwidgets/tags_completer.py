import time
from qshot.qt import QtGui, QtCore
tm = time.time()
from sgtk.platform.qt import QtGui, QtCore
import shotgun_fields.tags_widget as tags_widget#import TagsEditorWidget, BubbleWidget
print round(time.time()-tm, 3)
from qshot.qt.darkscheme import DarkScheme
API2 = True

class SgTagsEditorWidget(tags_widget.TagsEditorWidget):
	_endOfWord = "~!@#$%^&*()_+{}|:\"<>?,./;'[]\\-="
	if not API2:
		_endOfWord = QtCore.QString("~!@#$%^&*()_+{}|:\"<>?,./;'[]\\-=")

##	def __init__(self, parent=None):
##		super(SgTagsEditorWidget, self).__init__(parent)
##		#self.setMinimumWidth(400)
##		self.completer = None
##		#self.moveCursor(QtGui.QTextCursor.End)

	def setCompleter(self, completer):
		#if not hasattr(self, 'comple')
		if hasattr(self, 'completer'):
			self.disconnect(self.completer, 0, self, 0)
		if not completer:
			return

		completer.setWidget(self)
		completer.setCompletionMode(QtGui.QCompleter.PopupCompletion)
		completer.setCaseSensitivity(QtCore.Qt.CaseInsensitive)
		self.completer = completer
		self.connect(self.completer,
                     QtCore.SIGNAL("activated(const QString&)"), self.insertCompletion)

	def insertCompletion(self, completion):
		#tc = self.textCursor()
		#extra = len(completion) - len(self.completer.completionPrefix())
		#startAt = len(self.completer.completionPrefix())
		#tc.movePosition(QtGui.QTextCursor.Left)
		#tc.movePosition(QtGui.QTextCursor.EndOfWord)
		#tc.insertText(completion[startAt:])
		#self.setTextCursor(tc)
		self.clear_typed_text()
		self.add_tag(completion)

	def textUnderCursor(self):
		tc = self.textCursor()
		tc.select(QtGui.QTextCursor.WordUnderCursor)
		text = tc.selectedText()
		char_list = [c for c in text if c != self._OBJECT_REPLACEMENT_CHAR]
		return "".join(char_list)

	def focusInEvent(self, event):
		if getattr(self, 'completer'):
			self.completer.setWidget(self);
		QtGui.QTextEdit.focusInEvent(self, event)

	def keyPressEvent(self, event):
		if event.key() in (QtCore.Qt.Key_Enter, QtCore.Qt.Key_Return):
			#self.add_tag(self.get_typed_text())
			text = self.get_typed_text()
			self.clear_typed_text()
			event.ignore()
			return

		if self.completer and self.completer.popup().isVisible():
			if event.key() in (
                QtCore.Qt.Key_Enter,
                QtCore.Qt.Key_Return,
			    QtCore.Qt.Key_Escape,
			    QtCore.Qt.Key_Tab,
			    QtCore.Qt.Key_Backtab):
				event.ignore()
				return

		## has ctrl-E been pressed??
		isShortcut = (event.modifiers() == QtCore.Qt.ControlModifier and
                      event.key() == QtCore.Qt.Key_E)

##		if (not self.completer or not isShortcut):
		QtGui.QTextEdit.keyPressEvent(self, event)

		## ctrl or shift key on it's own??
		ctrlOrShift = event.modifiers() in (QtCore.Qt.ControlModifier ,
                                            QtCore.Qt.ShiftModifier)
		if ctrlOrShift and not event.text():
			# ctrl or shift key on it's own
			return

		hasModifier = ((event.modifiers() != QtCore.Qt.NoModifier) and
                       not ctrlOrShift)

		completionPrefix = self.textUnderCursor()

		# not isShortcut
		if API2:
			if (hasModifier
                #or not event.text()
                or not completionPrefix
                #or event.text()[-1] in self._endOfWord
                ):
				self.completer.popup().hide()
				return
		else:
			if (hasModifier or event.text().isEmpty()
                or completionPrefix.length() == 0
                or self._endOfWord.contains(event.text().right(1))):
				self.completer.popup().hide()
				return

		if (completionPrefix != self.completer.completionPrefix()):
			self.completer.setCompletionPrefix(completionPrefix)
			popup = self.completer.popup()
			popup.setCurrentIndex(
                self.completer.completionModel().index(0,0))

		cr = self.cursorRect()
		cr.setWidth(self.completer.popup().sizeHintForColumn(0)
                    + self.completer.popup().verticalScrollBar().sizeHint().width())
		self.completer.complete(cr) ## popup it up!

##class Completeter(QtGui.QCompleter ):
##	def splitPath(self, *args):
##		gakk = super(Completeter, self).splitPath(*args)
##		print gakk
##		return ['aard','bea']


##if __name__=='__main__':
##	app = QtGui.QApplication([])
##	widget = QtGui.QLineEdit()
##
##	import qshot.lib.debug
##	completer = QtGui.QCompleter(qshot.lib.debug.ANIMALS, widget)
##	widget.setCompleter(completer)
##	widget.show()
##	app.exec_()


if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = SgTagsEditorWidget()
	colorScheme = DarkScheme()

	import qshot.lib.debug
	completer = QtGui.QCompleter(qshot.lib.debug.ANIMALS, widget)
	widget.setCompleter(completer)

	#model = QStringListModel()
	#completer.setModel(model)
	#get_data(model)

	#edit.show()

	#colorScheme.applyStyle()
	#bubble = BubbleWidget(widget)
	#bubble.setStyleSheet('background: rgb(50,50,50)')
	#bubble.set_text('assdjkskjd')
	widget.add_tag('this my tag')
	widget.show()
	app.exec_()