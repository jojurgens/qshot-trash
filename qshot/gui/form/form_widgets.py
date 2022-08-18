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

from qshot import loggers


STARTTEXT = ('This TextEdit provides autocompletions for words that have ' +
'more than MINIMUM_LENGTH characters.\nYou can trigger autocompletion using %s\n\n'''% (
QtGui.QKeySequence("Ctrl+E").toString(QtGui.QKeySequence.NativeText)))

STARTTEXT = ''
MINIMUM_LENGTH = 2
SET_STYLESHEET = True

HIGHLIGHT_COLOR = (119, 148, 174)
FOCUSED_COLOR = (55, 74, 100)
DEFAULT_COLOR = (60, 60, 60)

RELOAD = CONFIG.debug['reload_details_scratch']

LINEEDIT_CSS = """
QLineEdit {
    border: 1px solid rgb(70, 70, 70);
}
QLineEdit:disabled {
    background-color: rgb(60,60,60);
    border: 1px solid rgb(60, 60, 60);
}
QLineEdit:hover{
    border: 1px solid rgb(100, 100, 100);
}
QLineEdit:editable {
    background-color: rgb(45,45,45);
}
"""

def highlightWidget(widget, changed=None, focused=False,
					defaultValue=None, currentValue=None):
	if changed or (changed is not False and defaultValue != currentValue):
		widget.setStyleSheet('border: 1px solid rgb(119, 148, 174)')
	else:
		widget.setStyleSheet(LINEEDIT_CSS)

class FormLineEdit(QtGui.QLineEdit):
	formValueChanged = QtCore.Signal(object, unicode)

	# TODO: A bit confusing that valueChanged and looseFocus have overlapping functionality.
	# I'm not sure _onTextChanged > is even called

	_log = loggers.getLogger(__name__+'.FormLineEdit')

	def __init__(self, parent):
		super(FormLineEdit, self).__init__(parent)
		self._log.nag('init')
		self._defaultValue = None

		# textEdited is emitted whenever the text is edited by the user. Unlike
		# textChanged(), this signal is not emitted when the text is changed
		# programmatically, for example, by calling setText(). textEdited covers
		# most of our needs, but we also want to ensure border color is set
		# correctly after hitting Control+Z. This is only picked up by
		# textChanged, so we'll use that
		self.textChanged.connect(self._onTextEdited)
		self.setStyleSheet(LINEEDIT_CSS)
		highlightWidget(self, False)

	def setText(self, text):
		self.setValue(text)

	def setValue(self, text, blockSignals=True):
		self._log.nag('setValue: %s' % text)
		self.blockSignals(blockSignals)
		super(FormLineEdit, self).setText(text)
		self._defaultValue = text
		self.blockSignals(False)
		highlightWidget(self, False)

	def keyPressEvent(self, event):
		self._log.nag('')
		if event.key() in (Qt.Key_Return, Qt.Key_Enter):
			self._onEditingFinished()
		else:
			highlightWidget(self, defaultValue=self._defaultValue,
							currentValue=self.text())
		super(FormLineEdit, self).keyPressEvent(event)

	def focusInEvent(self, event):
		highlightWidget(self, focused=True)
		super(FormLineEdit, self).focusInEvent(event)

	def focusOutEvent(self, event):
		self._log.nag('')
		self._onEditingFinished()
		super(FormLineEdit, self).focusOutEvent(event)

		#print('focusOutEvent', self.objectName())
		#self.looseFocus.emit(self, self.text())

	def _onTextEdited(self, text):
		highlightWidget(self, None, self._defaultValue, text)

	def _onEditingFinished(self):
		text = self.text()
		if self.objectName()=='w_code' and self._defaultValue and text!=self._defaultValue:
			reply = QtGui.QMessageBox.question(
			    self.parent(), 'Careful!',
			    "Are you sure you want to change code? This may cause various problems.",
			    QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
			    QtGui.QMessageBox.Yes)
			if reply == QtGui.QMessageBox.No:
				self.setText(self._defaultValue)
				return

		print('onEdiTFinsnISED', (self._defaultValue, text))
		if text != self._defaultValue:
			print('EMIT VALUE CHAGEND')
			self.formValueChanged.emit(self, text)
		highlightWidget(self, False)
		self._defaultValue = text

##	def highlightChanged(self, enable):
##		#self._log.nag('')
##		if not SET_STYLESHEET:
##			return
##		if enable:
##			self.setStyleSheet('border: 1px solid rgb(%i, %i, %i)'
##							   % HIGHLIGHT_COLOR)
##		else:
##			self.setStyleSheet('border: 1px solid yellow')
##		#self.dirty = state
##		#if not self._defaultValue and SET_STYLESHEET:
##		#	self.setStyleSheet('border: 1px solid rgb(%i, %i, %i)'
##		#					   % (99,99,99))

##	def afterSave(self, value):
##		self._log.nag('')
##		self._defaultValue = value
##		self.highlightChanged(False)
##
####	def _onTextChanged(self, text):
####		self._log.debug(text)
####		if text != self._defaultValue:
####			self.highlightChanged(True)
####		#self.valueChanged.emit(self, text)
####		#self.highlightChanged(True)



class DoubleSpinBox(QtGui.QDoubleSpinBox):
	looseFocus = QtCore.pyqtSignal(object, float)

	def focusOutEvent(self, event):
		super(DoubleSpinBox, self).focusOutEvent(event)
		print('focusOutEvent', self.objectName())
		self.looseFocus.emit(self, self.value())

LineEdit = FormLineEdit

class FormComboBox(QtGui.QComboBox):
	"""
	ComboBo that emits the same signal - ``valueChanged`` - when the
	selection is changed (``currentIndexChanged``) AND when it is edited
	manually (``lineEdit().editingFinished``). ::

	  app = QtGui.QApplication([])
	  widget = FormComboBox()
	  widget.fill([
		  {'code': 'a', 'name': 'A'},
		  {'code': 'b', 'name': 'B'},
		  {'code': 'c', 'name': 'C'}])
	  widget.show()
	  app.exec_()
	"""
	# todo: emit data; in case we need custom stuff, not just string value
	valueChanged = QtCore.pyqtSignal(object, unicode)

	_log = loggers.getLogger(__name__+'.FormComboBox')

	def __init__(self, parent,
	             updateListWithEdit=True,
	             firstEmpty=False,
	             displayKey='name',
	             valueKey='code'):
		assert parent is not None
		super(FormComboBox, self).__init__(parent)
		self._log.nag('init')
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
		self._log.debug(text)
		self.valueChanged.emit(self, text)

	def onEditingFinished(self, *x):
		# this is ugly since it's fired when looses focus; should detect enter/return KeyEvents
		text = self.lineEdit().text()
		self._log.debug(text)
		if self.lineEdit().text() not in self.getItems():
			self.valueChanged.emit(self, self.lineEdit().text())

	def getItems(self):
		self._log.nag('')
		m = self.model()
		return [m.data(m.index(i, 0), 0) for i in range(m.rowCount())]

	def addItem(self, *x):
		self._log.nag(repr(x[0]))
		super(FormComboBox, self).addItem(*x)

	def getValue(self):
		text = self.lineEdit().text()
		self._log.nag(text)
		return self.lineEdit().text()

	def getCondition(self, key='sm_mattepaint'):
		# todo: use contains if this is partial value; is if its same as original values
		value = self.getValue()
		self._log.nag(repr(value))
		return ([key, 'contains', value])

	def fill(self, data, displayKey=None, firstEmpty=None):
		self._log.nag('')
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

ComboBox = FormComboBox

class FormCompletionTextEdit(QtGui.QTextEdit):
	valueChanged = QtCore.pyqtSignal(object, unicode)
	looseFocus = QtCore.pyqtSignal(object, unicode)
	focusPrevious = QtCore.pyqtSignal()
	focusNext = QtCore.pyqtSignal()

	_log = loggers.getLogger(__name__+'.FormCompletionTextEdit')

	def __init__(self, parent, highlightDirty=True):
		assert parent is not None
		super(FormCompletionTextEdit, self).__init__(parent)
		self._log.nag('init')
		#self.setCompleter(DictionaryCompleter())
		#self.moveCursor(QtGui.QTextCursor.End)
		self.completer = None
		self._defaultValue = ''
		self._highlightDirty = highlightDirty
		self.minimumCompletionLength = MINIMUM_LENGTH
		self.textChanged.connect(self._onTextChanged)

	def focusOutEvent(self, event):
		super(FormCompletionTextEdit, self).focusOutEvent(event)
		self._log.nag('')
		#print 'focusOutEvent', self.objectName()
		self.looseFocus.emit(self, self.toPlainText())

	def highlightChanged(self, state=None):
		self._log.nag('')
		#print 'highlightChanged', state, 'default: %s, current: %s' % (self._defaultValue, self.toPlainText())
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
		self._log.nag('')
		# this is already covered by highlightChanged, but somehow it didnt work in QTake comment field
		if self.getValue() in ('',None) and self._defaultValue in ('',None):
			return False
		return self.getValue() != self._defaultValue

	def afterSave(self, value):
		self._log.nag('')
		self._defaultValue = value
		self.setDirty(False)

	def _onTextChanged(self, *x):
		text = self.toPlainText()
		self._log.debug(text)
		self.valueChanged.emit(self, text)
		self.setDirty()

	def setText(self, *x):
		raise Exception('dont call setText, use setValue')

	def setPlainText(self, *x):
		raise Exception('dont call setPlainText, use setValue')

	def setValue(self, text, blockSignals=True):
		self._log.nag('')
		self._defaultValue = text
		self.blockSignals(blockSignals)
		super(FormCompletionTextEdit, self).setText(text)
		self.blockSignals(False)

	def getValue(self):
		text = self.toPlainText()
		self._log.nag(text)
		return self.toPlainText()

	def setCompleter(self, completer):
		self._log.nag('')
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
		self._log.debug(completion)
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
		self._log.debug(text)
		return text

	def focusInEvent(self, event):
		self._log.nag('')
		if self.completer:
			self.completer.setWidget(self);
		QtGui.QTextEdit.focusInEvent(self, event)

	def keyPressEvent(self, event):
		self._log.nag('')
		if event.modifiers() == Qt.ControlModifier\
		   and event.key() in (Qt.Key_Return,Qt.Key_Enter):
			self.looseFocus.emit(self, self.toPlainText())
			return

##		if self.toPlainText() == self._defaultValue:
##			self.setDirty(False)

		if self.completer is None:
			return super(FormCompletionTextEdit, self).keyPressEvent(event)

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

CompletionTextEdit  = FormCompletionTextEdit

class ThumbnailButton(QtGui.QPushButton):
	receivedDrop  = QtCore.Signal(unicode)
	_log = loggers.getLogger(__name__ + '.ThumbnailButton')

	def __init__(self, parent, entity_type=''):
		super(ThumbnailButton, self).__init__(parent)
		self.entity_type = entity_type
		self.id = -666
		self.source_file = None

		self.setMinimumWidth(292)
		self.setMinimumHeight(165)
		self.setMaximumHeight(292)
		self.setMaximumWidth(165)
		self.setAcceptDrops(True)
		self.setIconSize(QtCore.QSize(290, 163))

	def setThumbnail(self, thumbnail):
		if '%i' in thumbnail['thumbnail_path']:
			path = thumbnail['thumbnail_path'] % 320
		else:
			path = thumbnail['thumbnail_path']
		self.setImage(path)

	def setImage(self, path):
		self._log.debug('')
		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(path))
		self.setIcon(icon1)
		QtGui.QApplication.processEvents()

	def dragEnterEvent(self, event):
		if event.mimeData().hasUrls:
			event.accept()
		else:
			event.ignore()

	def dragMoveEvent(self, event):
		event.accept()

	def dropEvent(self, event):
		self._log.debug('')
		urls = event.mimeData().urls() # tests the actual presence of an url in the mimeData
		l = []
		for url in event.mimeData().urls(): # todo: fix unicode errors w strangely named files
			l.append(url.toLocalFile()) # url.toEncoded()

		self.receivedDrop.emit(l[0]) # @30i90edi