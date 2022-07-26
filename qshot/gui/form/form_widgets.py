"""
This is still in use, but it's old code from the Grini SM movies that
should be completely rewritten
"""
from __future__ import print_function


# http://rowinggolfer.blogspot.no/2010/08/qtextedit-with-autocompletion-using.html

from qshot.qt import Qt, QtGui, QtCore
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.icons2 as qicons
import qshot.entities.shot.page.shot_actions as shot_actions
import qshot.gui.widgets.tagEditor as tagEditor
import qshot.icons2 as qicons2

from qshot.loggers import getLogger
from qshot.qsix import unicode
from qshot.qsix import basestring
from qshot.qsix import range2

STARTTEXT = ('This TextEdit provides autocompletions for words that have ' +
'more than MINIMUM_LENGTH characters.\nYou can trigger autocompletion using %s\n\n'''% (
QtGui.QKeySequence("Ctrl+E").toString(QtGui.QKeySequence.NativeText)))

STARTTEXT = ''
MINIMUM_LENGTH = 2
HIGHLIGHT_COLOR = 119, 148, 174
SET_STYLESHEET = False
RELOAD = CONFIG.debug['reload_details_scratch']


class LineEdit(QtGui.QLineEdit):
	valueChanged = QtCore.pyqtSignal(object, unicode)
	looseFocus = QtCore.pyqtSignal(object, unicode)

	# TODO: A bit confusing that valueChanged and looseFocus have overlapping functionality.
	# I'm not sure _onTextChanged > is even called

	__debug = getLogger(__name__+'.LineEdit').debug
	__debug2 = lambda *x: x

	def __init__(self, parent):
		super(LineEdit, self).__init__(parent)
		self.__debug2('init')
		self._defaultValue = None
		if SET_STYLESHEET:
			self.setStyleSheet('border: 1px solid rgb(%i, %i, %i)' % (99,99,99))

	def setText(self, *x):
		raise Exception('dont call setText, use setValue')

	def setValue(self, text, blockSignals=True):
		self.__debug2('setValue')
		self.blockSignals(blockSignals)
		super(LineEdit, self).setText(text)
		self._defaultValue = text
		self.blockSignals(False)
		self.setDirty(False)

	def focusOutEvent(self, event):
		self.__debug2('')
		super(LineEdit, self).focusOutEvent(event)
		#print('focusOutEvent', self.objectName())
		self.looseFocus.emit(self, self.text())

	def setDirty(self, state):
		self.__debug2('')
		if state and SET_STYLESHEET:
			self.setStyleSheet('border: 1px solid rgb(%i, %i, %i)' % HIGHLIGHT_COLOR)
		elif SET_STYLESHEET:
			self.setStyleSheet('border: 2px solid transparent')
		self.dirty = state
		if not self._defaultValue and SET_STYLESHEET:
			self.setStyleSheet('border: 1px solid rgb(%i, %i, %i)' % (99,99,99))

	def afterSave(self, value):
		self.__debug2('')
		self._defaultValue = value
		self.setDirty(False)

	def _onTextChanged(self, *x):
		self.__debug(self.toPlainText())
		self.valueChanged.emit(self, self.toPlainText())
		self.setDirty(True)

	def keyPressEvent(self, event):
		self.__debug2('')
		if event.key() in (Qt.Key_Return, Qt.Key_Enter):
			self.looseFocus.emit(self, self.text()) # silly
			self.setDirty(False)
		else:
			super(LineEdit, self).keyPressEvent(event)

class DoubleSpinBox(QtGui.QDoubleSpinBox):
	looseFocus = QtCore.pyqtSignal(object, float)

	def focusOutEvent(self, event):
		super(DoubleSpinBox, self).focusOutEvent(event)
		print('focusOutEvent', self.objectName())
		self.looseFocus.emit(self, self.value())


class ComboBox(QtGui.QComboBox):
	"""
	ComboBo that emits the same signal - ``valueChanged`` - when the
	selection is changed (``currentIndexChanged``) AND when it is edited
	manually (``lineEdit().editingFinished``). ::

	  app = QtGui.QApplication([])
	  widget = ComboBox()
	  widget.fill([
		  {'code': 'a', 'name': 'A'},
		  {'code': 'b', 'name': 'B'},
		  {'code': 'c', 'name': 'C'}])
	  widget.show()
	  app.exec_()
	"""
	# todo: emit data; in case we need custom stuff, not just string value
	valueChanged = QtCore.pyqtSignal(object, unicode)

	__debug = getLogger(__name__+'.ComboBox').debug
	__debug2 = lambda *x: x

	def __init__(self, parent,
	             updateListWithEdit=True,
	             firstEmpty=False,
	             displayKey='name',
	             valueKey='code'):
		assert parent is not None
		super(ComboBox, self).__init__(parent)
		self.__debug2('init')
		self.setLineEdit(QtGui.QLineEdit(self))
		self.lineEdit().editingFinished.connect(self.onEditingFinished)
		self.currentIndexChanged[str].connect(self.onIndexChanged)
		self._updateListWithEdit = updateListWithEdit
		self._firstEmpty = firstEmpty
		self._displayKey = displayKey
		self._valueKey = valueKey
		self._data = None

	def onIndexChanged(self, value):
		text = self.lineEdit().text()
		self.__debug(text)
		self.valueChanged.emit(self, text)

	def onEditingFinished(self, *x):
		# this is ugly since it's fired when looses focus; should detect enter/return KeyEvents
		text = self.lineEdit().text()
		self.__debug(text)
		if self.lineEdit().text() not in self.getItems():
			self.valueChanged.emit(self, self.lineEdit().text())

	def getItems(self):
		self.__debug2('')
		m = self.model()
		return [m.data(m.index(i, 0), 0) for i in range2(m.rowCount())]

	def addItem(self, *x):
		self.__debug2(repr(x[0]))
		super(ComboBox, self).addItem(*x)

	def getValue(self):
		text = self.lineEdit().text()
		self.__debug2(text)
		return self.lineEdit().text()

	def getCondition(self, key='sm_mattepaint'):
		# todo: use contains if this is partial value; is if its same as original values
		value = self.getValue()
		self.__debug2(repr(value))
		return ([key, 'contains', value])

	def fill(self, data, displayKey=None, firstEmpty=None):
		self.__debug2('')
		self._data = data
		displayKey = displayKey or self._displayKey
		firstEmpty = firstEmpty or self._firstEmpty

		self.blockSignals(True)
		self.clear()
		if firstEmpty:
			self.addItem('')

		for entry in data:
			if isinstance(entry, basestring):
				self.addItem(entry)
			elif 'icon' in entry:
				icon = qicons.Icon(entry['icon']).getQIcon()
				self.addItem(icon, entry[displayKey])
			else:
				self.addItem(entry[displayKey])
		self.blockSignals(False)


class CompletionTextEdit(QtGui.QTextEdit):
	valueChanged = QtCore.pyqtSignal(object, unicode)
	looseFocus = QtCore.pyqtSignal(object, unicode)
	focusPrevious = QtCore.pyqtSignal()
	focusNext = QtCore.pyqtSignal()
	__debug = getLogger(__name__+'.CompletionTextEdit').debug
	__debug2 = lambda *x: x

	def __init__(self, parent, highlightDirty=True):
		assert parent is not None
		super(CompletionTextEdit, self).__init__(parent)
		self.__debug2('init')
		#self.setCompleter(DictionaryCompleter())
		#self.moveCursor(QtGui.QTextCursor.End)
		self.completer = None
		self._defaultValue = ''
		self._highlightDirty = highlightDirty
		self.minimumCompletionLength = MINIMUM_LENGTH
		self.textChanged.connect(self._onTextChanged)

	def focusOutEvent(self, event):
		super(CompletionTextEdit, self).focusOutEvent(event)
		self.__debug2('')
		#print 'focusOutEvent', self.objectName()
		self.looseFocus.emit(self, self.toPlainText())

	def setDirty(self, state=None):
		self.__debug2('')
		#print 'setDirty', state, 'default: %s, current: %s' % (self._defaultValue, self.toPlainText())
		if state is None:
			currentText = self.toPlainText()
			if currentText in (None, '') and self._defaultValue in (None, ''):
				state = False
			else:
				state = currentText != self._defaultValue
		if state and self._highlightDirty and SET_STYLESHEET:
			self.setStyleSheet('border: 2px solid rgb(%i, %i, %i)' % HIGHLIGHT_COLOR)
		elif SET_STYLESHEET:
			self.setStyleSheet('')
		self.dirty = state

	def hasChanged(self):
		self.__debug2('')
		# this is already covered by setDirty, but somehow it didnt work in QTake comment field
		if self.getValue() in ('',None) and self._defaultValue in ('',None):
			return False
		return self.getValue() != self._defaultValue

	def afterSave(self, value):
		self.__debug2('')
		self._defaultValue = value
		self.setDirty(False)

	def _onTextChanged(self, *x):
		text = self.toPlainText()
		self.__debug(text)
		self.valueChanged.emit(self, text)
		self.setDirty()

	def setText(self, *x):
		raise Exception('dont call setText, use setValue')

	def setPlainText(self, *x):
		raise Exception('dont call setPlainText, use setValue')

	def setValue(self, text, blockSignals=True):
		self.__debug2('')
		self._defaultValue = text
		self.blockSignals(blockSignals)
		super(CompletionTextEdit, self).setText(text)
		self.blockSignals(False)

	def getValue(self):
		text = self.toPlainText()
		self.__debug2(text)
		return self.toPlainText()

	def setCompleter(self, completer):
		self.__debug2('')
		# https://github.com/git-cola/git-cola/blob/master/cola/widgets/completion.py
		if self.completer:
			self.completer.deleteLater()
			#self.disconnect(self.completer.activated, self.insertCompletion)
			#self.disconnect(self.completer, 0, self, 0)

		completer.setWidget(self)
		completer.setCompletionMode(QtGui.QCompleter.PopupCompletion)
		completer.setCaseSensitivity(QtCore.Qt.CaseInsensitive)
		self.completer = completer
		self.completer.activated.connect(self.insertCompletion)

	def insertCompletion(self, completion):
		#print 'insertCompletion', completion
		self.__debug(completion)
		tc = self.textCursor()
		extra = (len(completion) - len(self.completer.completionPrefix()))
		tc.movePosition(QtGui.QTextCursor.Left)
		tc.movePosition(QtGui.QTextCursor.EndOfWord)
##		for i in (1,2,3,4,5,6,7):
##			tc.movePosition(QtGui.QTextCursor.StartOfWord)
##			tc.deleteChar()
		tc.insertText(completion[len(self.completer.completionPrefix()):])#.right(extra)
		self.setTextCursor(tc)

	def textUnderCursor(self):
		tc = self.textCursor()
		tc.select(QtGui.QTextCursor.WordUnderCursor)
		text = tc.selectedText()
		self.__debug(text)
		return text

	def focusInEvent(self, event):
		self.__debug2('')
		if self.completer:
			self.completer.setWidget(self);
		QtGui.QTextEdit.focusInEvent(self, event)

	def keyPressEvent(self, event):
		self.__debug2('')
		if event.modifiers() == Qt.ControlModifier\
		   and event.key() in (Qt.Key_Return,Qt.Key_Enter):
			self.looseFocus.emit(self, self.toPlainText())
			return

##		if self.toPlainText() == self._defaultValue:
##			self.setDirty(False)

		if self.completer is None:
			return super(CompletionTextEdit, self).keyPressEvent(event)

		if self.completer is not None and self.completer.popup().isVisible():
			if event.key() in (
			    QtCore.Qt.Key_Enter,
			    QtCore.Qt.Key_Return,
			    QtCore.Qt.Key_Escape,
			    QtCore.Qt.Key_Tab,
			    QtCore.Qt.Key_Backtab):
				event.ignore()
				return

		if event.key() == QtCore.Qt.Key_Tab:
			self.focusNext.emit()
			return
		elif event.key() == QtCore.Qt.Key_Backtab:
			self.focusPrevious.emit()
			return

		## has ctrl-E been pressed??
		isShortcut = (event.modifiers() == QtCore.Qt.ControlModifier and
		              event.key() == QtCore.Qt.Key_E)
		if (not self.completer or not isShortcut):
			QtGui.QTextEdit.keyPressEvent(self, event)

		## ctrl or shift key on it's own??
		ctrlOrShift = event.modifiers() in (QtCore.Qt.ControlModifier ,
		                                    QtCore.Qt.ShiftModifier)
		if ctrlOrShift and not event.text():
			# ctrl or shift key on it's own
			return

		eow = ("~!@#$%^&*()_+{}|:\"<>?,./;'[]\\-=") #end of word

		hasModifier = ((event.modifiers() != QtCore.Qt.NoModifier) and
		               not ctrlOrShift)

		completionPrefix = self.textUnderCursor()
		if not isShortcut \
		   and (hasModifier \
		        or not event.text() \
		        or len(completionPrefix) < self.minimumCompletionLength \
		        or event.text()[-1] in eow):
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

