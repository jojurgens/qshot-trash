import os, sys
from qshot.qt import Qt, QtCore, QtGui, QApplicationContext, QT_VERSION
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets2 as qtw
from qshot.qt.delayedSignalProxy import SignalProxy
import qshot.icons2 as qicons


class FunkyLineEdit(qtw.LineEdit):
	'''
	LineEdit with a clear button. Clicking it will clear the field, or reset
	the text to ``self.defaultText`` if that has been set.

	Supports delayed signal, to avoid firing textEdited and textEdited for
	every single character that is typed.

	Partly based on ClearableLineEdit 0.2 - Copyright (C) 2009  Chris Marsh.
	Original C++ code Copyright (c) 2007 Trolltech ASA <info@trolltech.com>
	'''
	textEditedDelayed = QtCore.Signal(unicode)
	#textEditDone = QtCore.Signal(unicode)
	funkyTextEditDone = QtCore.Signal(unicode)
	funkyTextDone_notTested = QtCore.Signal(unicode)
	funkyTextEdited = QtCore.Signal(unicode) # same as standard textEdited signal, just different name to make it easier to find usage

	def __init__(self, parent=None, minimumEmitLength=3, delay=None,
				 highlight=True, showClearButton=True, **kwargs):
		super(FunkyLineEdit, self).__init__(parent, **kwargs)
		self.defaultText = ''
		self._textWhenFocused = None
		self.textEdited.connect(self.onTextEdited)
		self._minimumEmitLength = 3
		self._showClearButton = showClearButton

		if self._showClearButton: # fixme: make a setter for this
			self._setupClearButton()
		else:
			self.clearButton = None

		self._highlight = highlight
		if highlight:
			self.highlight(False)
		if delay:
			self.setDelay(delay)

	def setValue(self, text, blockSignals=True, setClearButton=True):
		self.setText(text, blockSignals=blockSignals)
		if setClearButton:
			self.updateClearButton(text)

	def setText(self, value, blockSignals=False):
		if value is None:
			text = ''
		else:
			text = value
		self._textWhenFocused = text
		super(FunkyLineEdit, self).setText(text)

	def setDelay(self, delay):
		if not isinstance(delay, (int, float)):
			raise TypeError('delay must be a number')

		self._signalProxy_textEdited = \
	        SignalProxy(self, signal=self.textChanged,
		                delay=delay, slot=self.onTextEditedDelayed)

	def setDefaultText(self, text):
		self.defaultText = text
		self.setText(text, blockSignals=True)

	def setMinimumEmitLength(self, value):
		self._minimumEmitLength = value

	def focusInEvent(self, event):
		super(FunkyLineEdit, self).focusInEvent(event)
		#self._textWhenFocused = self.text()
		self.selectAll()

	def focusOutEvent(self, event):
		if self.validate():
			self._emit_textEditDone()
			super(FunkyLineEdit, self).focusOutEvent(event)
		else:
			event.ignore()

	def onTextEdited(self, text):
		self.updateClearButton(text)
		self.highlight()
		self.funkyTextEdited.emit(text)

	def _emit_textEditDone(self, force=False):
		# We may be thrown into a loop here if user hits Enter,
		# something happens and the widget loses focus
		text = self.text()
		if self.validate(text) or force:
			if self._textWhenFocused != text or force:
				self.funkyTextEditDone.emit(text)
				self.funkyTextDone_notTested.emit(text)
			self._textWhenFocused = text

	def onTextEditedDelayed(self, text):
		##if isinstance(text, tuple):# dont swallow stupid bugs like this!
		##	text = text[0]
		# qshot shot search hackbang - search on first char if digit
		if self.validate(text):
			if len(text) < self._minimumEmitLength and all([x.isdigit() for x in text])\
			   or len(text) >= self._minimumEmitLength:
				self.updateClearButton(text)
				self.textEditedDelayed.emit(text)

	def clear(self, blockSignals=False):
		currentText = self.text()
		emit = currentText != self.defaultText
		self.setText(self.defaultText)
		self.clearButton.hide()
		self.highlight()

		if not blockSignals and emit:
			self._emit_textEditDone(force=True)

	def event(self, event):
		# The Tab and Shift+Tab keys are only passed to the widget if they are
		# not used by the focus-change mechanisms.
		# Tab isn't picked up by keyPressEvent - or so it seems, so using event()
		if QT_VERSION=='PySide2':
			# event may be PySide2.QtWidgets.QWidgetItem?
			if not hasattr(event, 'type'):
				return super(FunkyLineEdit, self).event(event)
		if event.type() == QtCore.QEvent.KeyPress:
			key = event.key()
			if key == Qt.Key_Escape:
				# This may not be caught if parent window has an Escape key action.
				# If so, hook up to ``escapePressed``
				self.clear()
			##if key in (Qt.Key_Enter, Qt.Key_Return, Qt.Key_Tab, Qt.Key_Escape):
			##	print 'event Key_Enter', key == Qt.Key_Enter; print 'event Key_Return', key == Qt.Key_Return
			##	print 'event Key_Tab', key == Qt.Key_Tab; print 'event Key_Escape', key == Qt.Key_Escape
			if key in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Tab):
				self._emit_textEditDone()
				if key == Qt.Key_Tab:
					return super(FunkyLineEdit, self).event(event)
				else:
					event.ignore()
		return super(FunkyLineEdit, self).event(event)

	def escapePressed(self):
		"""
		We may need the Escape key for other things in the gui, so the parent
		window/widget should catch Esc presses and call this"""
		self.clear()
		return True

	def updateClearButton(self, text):
		if self.clearButton:
			self.clearButton.setVisible(text not in('', None) \
			                            and text != self.defaultText)

	def _setupClearButton(self):
		self.clearButton = ClearButton(self)
		self.clearButton.setIcon(qicons.actions.clear_small.QIcon)
		self.clearButton.setIconSize(QtCore.QSize(10,10))
		self.clearButton.setCursor(QtCore.Qt.ArrowCursor)
		self.clearButton.setToolTip("Clear text")
		self.clearButton.setStyleSheet("QToolButton {border: none; "
		                               "padding-top: 2px; padding-bottom: "
		                               "2px; padding-right: 4px;}")
		self.clearButton.hide()

		frameWidth = self.style().pixelMetric(QtGui.QStyle.PM_DefaultFrameWidth)
		self.setStyleSheet("QLineEdit { padding-right: %spx;}"
		                   % (self.clearButton.sizeHint().width() + frameWidth - 2))
		msz = self.minimumSizeHint()
		self.setMinimumSize(max(msz.width(), self.clearButton.sizeHint().width() + frameWidth * 2 + 0),
				            max(msz.height(), self.clearButton.sizeHint().height() + frameWidth * 2 + 0))

		self.clearButton.clicked[bool].connect(self.clear)
		return self.clearButton

	def resizeEvent(self,  evt):
		if self.clearButton:
			sz = self.clearButton.sizeHint()
			frameWidth = self.style().pixelMetric(QtGui.QStyle.PM_DefaultFrameWidth)
			self.clearButton.move(self.rect().right() - frameWidth - sz.width(), (self.rect().bottom() + 1 - sz.height())/2)

	def setHighlightingEnabled(self, state):
		if state:
			self.highlight(False)
		else:
			self.setStyleSheet('')
		self._highlight = state

	def highlight(self, state=None):
		if not self._highlight:
			return
		tx, bg, br = '240', '55', '100'
		if state is None:
			state = self.text() != ''
		if state:
			self.setStyleSheet((
				    'QLineEdit{color: rgb(TX,TX,TX); '
				    'background-color: rgb(BG,BG,BG); '
				    'border: 1px solid rgb(68, 121, 186); '
				    'padding-left: 5px; '
				    'padding-right: 20px; '
				    'border-radius: 4px;}').replace('TX',tx).replace('BG',bg))

		else:
			self.setStyleSheet((
				    'QLineEdit{color: rgb(TX,TX,TX); '
				    'background-color: rgb(BG,BG,BG); '
				    'border: 1px solid rgb(BR,BR,BR); '
				    'padding-left: 5px; '
				    'padding-right: 20px; '
				    'border-radius: 4px;}').replace('TX',tx).replace('BG',bg).replace('BR',br))

	def validate(self, text='', forceShowMessage=None):
		text = text or self.text()
		return True


class ClearButton(QtGui.QToolButton):
	def __init__(self, parent):
		super(ClearButton, self).__init__(parent)
		self.setMouseTracking(True)
	def enterEvent(self, event):
		super(ClearButton, self).enterEvent(event)
		self.setCursor(Qt.PointingHandCursor)
	def leaveEvent(self, event):
		super(ClearButton, self).enterEvent(event)
		self.setCursor(Qt.ArrowCursor)


class FunkyFloatEdit(QtGui.QLineEdit):
	"""
	A QLineEdit for floats. Unlike QDoubleSpinBox, this can handle decimals with
	comma, and has keyboard modifiers for setting increment size when using the
	scrollwheeel. Values written in a hour:minute format are auto converted to
	floats.

	FixMe: Editing with + -
	FixMe: Close editor in delegates when pressing Tab
	"""
	_allowed = list('01234567890.,:')
	def __init__(self, parent=None):#, showClearButton=False):
		super(FunkyFloatEdit, self).__init__(parent)
		self.setAlignment(Qt.AlignRight)

	def event(self, event):
		if event.type() == QtCore.QEvent.KeyPress:
			if event.key() in (Qt.Key_Right, Qt.Key_Left,
							   Qt.Key_Backspace, Qt.Key_Delete):
				return super(FunkyFloatEdit, self).event(event)
			elif (QtGui.QApplication.keyboardModifiers() == Qt.ControlModifier
				or event.key() in (Qt.Key_Return, Qt.Key_Enter,
								   Qt.Key_Tab,
								   Qt.Key_Delete,
								   )):
				value = self.value()
				if str(value) != self.text():
					self.setText(str(value))
				return super(FunkyFloatEdit, self).event(event)
			elif event.text() not in self._allowed:
				event.ignore()
				return False
		return super(FunkyFloatEdit, self).event(event)

##	def	_emit_textEditDone(self, force=False):
##		floatStr = str(self.value())
##		if floatStr!=self.text():
##			self.setText(floatStr)
##		super(FunkyFloatEdit, self)._emit_textEditDone(force)

	def _time2float(self, value):
		vals = value.split(':')
		t, hours = divmod(float(vals[0]), 24)
		t, minutes = divmod(float(vals[1]), 60)
		minutes = minutes / 60.0
		return hours + minutes

	def setValue(self, value):
		self.setText(str(value))

	def value(self):
		text = self.text().replace(',', '.')
		if text=='':
			return 0

		if '+' in text or '-' in text:
			first, second = text.split('+') if '+' in text else text.split('-')
			first  = float(first.strip().replace(',', '.') or 0)
			second = float(second.strip().replace(',', '.') or 0)
			return (first + second) if '+' in text else (first - second)

		allowed = list('01234567890.:')
		validText = ''.join([x for x in text if x in allowed])

		if ':' in validText:
			return self._time2float(validText)
		else:
			if validText.startswith('.'):
				validText = '0'+validText
			return float(validText)

	def wheelEvent(self, event):
		change = 0.5
		if QtGui.QApplication.keyboardModifiers() == Qt.ShiftModifier:
			change = 10
		elif QtGui.QApplication.keyboardModifiers() == Qt.AltModifier:
			change = 0.1
		if event.delta()>0:
			value = self.value() + change
		else:
			value = self.value() - change
		self.setText(str(value))

	def setMinimum(*x):
		pass
	def setMaximum(*x):
		pass
	def setButtonSymbols(*x):
		pass



if __name__=='__main__':
	qapp = QtGui.QApplication([])
	funkyFloat = FunkyFloatEdit()
	funkyFloat.show()
	qapp.exec_()


def _demo(widgetClass=FunkyLineEdit, exit=True):
	with QApplicationContext(exit):
		widget = QtGui.QWidget()
		layout = QtGui.QVBoxLayout(widget)
		widget.setLayout(layout)

		lineEdit = widgetClass()
		lineEdit.setDelay(0.2)
		lineEdit.setDefaultText('Default Text')

		l1 = QtGui.QLabel()
		l2 = QtGui.QLabel()
		l3 = QtGui.QLabel()

		lineEdit.funkyTextEdited.connect(lambda t: l1.setText('textEdited: '+t))
		lineEdit.textEditedDelayed.connect(lambda t: l2.setText('textEditedDelayed: '+t))
		lineEdit.funkyTextEditDone.connect(lambda t: l3.setText('textEditDone: '+t))

		layout.addWidget(lineEdit)
		layout.addWidget(l1)
		layout.addWidget(l2)
		layout.addWidget(l3)

		#makeDroppable(gui)
		widget.show()
		return widget

if __name__=='__main__':
	_demo()