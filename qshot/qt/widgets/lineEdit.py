from lineEdit2 import FunkyLineEdit as ClearableLineEdit
##import os, sys
##from qshot.qt import Qt, QtCore, QtGui
##import qshot.qt.qthelpers as qth
##import qshot.icons2 as qicons
##ICONS = qicons.actions.clear_small
##import qshot.loggers2 as loggers
##LOG = loggers.getLogger(loggers.getLogName(__file__))
##
##
### TODO: Various widget border functionality, to highlight selection and whether it has been edited
### TODO: Merge with AutoSizeTextEdit2?
####	def setBorder(self, state=None):
####		currentText = self._getText()
####		if hasattr(self, '_placeholderText') and currentText==self._placeholderText:
####			self.setStyleSheet('border: 1px solid transparent; color:grey')
####		elif hasattr(self, '_defaultText'):
####			if currentText == self._defaultText:
####				if self.hasFocus():
####					self.setStyleSheet('border: 1px solid rgb(100,100,100)')
####				else:
####					self.setStyleSheet('border: 1px solid transparent')
####			else:
####				self.setStyleSheet('border: 1px solid blue')
####
######		if state=='changed':
######			self.setStyleSheet('border: 1px solid blue')
######		if state:
######			self.setStyleSheet('border: 1px solid rgb(100,100,100)')
######		else:
######			self.setStyleSheet('border: 1px solid transparent')
##
##
##class ClearableLineEdit(QtGui.QLineEdit):
##	'''
##	ClearableLineEdit Copyright (C) 2009  Chris Marsh.
##	Version 0.2.0.
##	Original C++ code Copyright (c) 2007 Trolltech ASA <info@trolltech.com>
##
##	LineEdit with a clear button. Clicking it will clear the field, or reset
##	the text to ``self.defaultText`` if that has been set.
##
##	Supports delayed signal, to avoid firing textEdited and textEdited for
##	every single character that is typed.
##
##	'''
##	textEditDone   = QtCore.pyqtSignal(unicode)
####	textEditedDelayed = QtCore.pyqtSignal(unicode)
####	textEditedUndelayed = QtCore.pyqtSignal(unicode)
##	enterKeyPressed = QtCore.pyqtSignal(unicode)
##
##	def __init__(self, parent):
##		parent = qth.assertParent(parent)
##		super(ClearableLineEdit, self).__init__(parent)
##		self.defaultText = ''
##		self._setupClearButton()
##		self._textWhenFocused = None
##		self.textEdited.connect(self.onTextEdited)
##		self._minimumLength = 1
##
##	def setValue(self, text, blockSignals=True, setClearButton=True):
##		self.setText(text, blockSignals=blockSignals)
##		if setClearButton:
##			self.updateClearButton(text)
##
##	def setText(self, text, blockSignals=False):
##		self._textWhenFocused = text
##		super(ClearableLineEdit, self).setText(text)
##
##	def _emit_textEditDone(self):
##		# We may be thrown into a loop here if user hits Enter,
##		# something happens and the widget looses focus
##		LOG.debug('')
##		if self._textWhenFocused != self.text():
##			self.textEditDone.emit(self.text())
##		self._textWhenFocused = self.text()
##
####	def setDelay(self, delay):
####		if not isinstance(delay, (int, float)):
####			raise TypeError('delay must be a number')
####		from qshot.qt.delayedSignalProxy import SignalProxy
####
####		self._signalProxy_textEdited = \
####	        SignalProxy(self, self.textEdited, delay=delay,
####		                slot=self.onTextEditedDelayed)
##
##	def setMinimumLength(self, value):
##		self._minimumLength = value
##
##	def focusInEvent(self, event):
##		super(ClearableLineEdit, self).focusInEvent(event)
##		#self._textWhenFocused = self.text()
##		self.selectAll()
##
##	def focusOutEvent(self, event):
##		self._emit_textEditDone()
##		super(ClearableLineEdit, self).focusOutEvent(event)
##
##	def onTextEdited(self, text):
##		LOG.nag(text)
##		self.updateClearButton(text)
##
####	def onTextEditedDelayed(self, text):
####		LOG.debug(text)
####		if isinstance(text, tuple):# oh, whatever
####			text = text[0]
####		# qshot shot search hackbang - search on first char if digit
####		if len(text) < self._minimumLength and all([x.isdigit() for x in text])\
####		   or len(text) >= self._minimumLength:
####			self.updateClearButton(text)
####			LOG.debug('emit textEditedUndelayed')
####			self.textEditedUndelayed.emit(text)
##
##	def keyPressEvent(self, event):
##		if event.key() == Qt.Key_Escape:
##			LOG.debug('clear')
##			self.clear()
##		if event.key() in (Qt.Key_Enter, Qt.Key_Return):
##			LOG.debug('emit textEditedUndelayed, enterKeyPressed')
##			self.enterKeyPressed.emit(self.text())
####			self.textEditedUndelayed.emit(self.text())
####			self.pressedEnter.emit(self.text())
##			self._emit_textEditDone() # will emit _emit_textEditDone
##		return super(ClearableLineEdit, self).keyPressEvent(event)
##
##	def event(self, event):
##		# Deprecated Tab/Enter/Return key handling. Look in Git 1dbe12ce23e5e86f24581f02f31d1df46ead729e
##		if event.type() == QtCore.QEvent.KeyPress and event.key() == Qt.Key_Escape:
##			self.clear()
##			return True
##		return super(ClearableLineEdit, self).event(event)
##
##	def resizeEvent(self,  evt):
##		if self.clearButton:
##			sz = self.clearButton.sizeHint()
##			frameWidth = self.style().pixelMetric(QtGui.QStyle.PM_DefaultFrameWidth)
##			self.clearButton.move(self.rect().right() - frameWidth - sz.width(), (self.rect().bottom() + 1 - sz.height())/2)
##
##	def updateClearButton(self, text):
##		if self.clearButton:
##			self.clearButton.setVisible(text not in('',None) \
##			                            and text != self.defaultText)
##
##	def reset(self):
##		self.setText(self.defaultText)
##		self.textEditedDelayed.emit('')
##		self.textEditDone.emit(self.text())
##		self._textWhenFocused != self.text()
##		self.clearButton.hide()
##
##	def clear(self, blockSignals=False):
##		self.setText(self.defaultText)
##		self.clearButton.hide()
##
##		if not blockSignals:
##			self._emit_textEditDone()
##			self.textEdited.emit('')
##
##	def _setupClearButton(self):
##		class Button(QtGui.QToolButton):
##			def __init__(self, parent):
##				super(Button, self).__init__(parent)
##				self.setMouseTracking(True)
##			def enterEvent(self, event):
##				super(Button, self).enterEvent(event)
##				self.setCursor(Qt.PointingHandCursor)
##			def leaveEvent(self, event):
##				super(Button, self).enterEvent(event)
##				self.setCursor(Qt.ArrowCursor)
##
##		self.__dict__.setdefault('defaultText','')
##		self.clearButton = Button(self)
##		#pixmap=QtGui.QPixmap(qicons.actions)
##		self.clearButton.setIcon(qicons.actions.clear_small.getQIcon())
##		self.clearButton.setIconSize(QtCore.QSize(10,10))
##		self.clearButton.setCursor(QtCore.Qt.ArrowCursor)
##		self.clearButton.setToolTip("Clear text")
##		self.clearButton.setStyleSheet("QToolButton {border: none; "
##		                               "padding-top: 2px; padding-bottom: "
##		                               "2px; padding-right: 4px;}")
##		self.clearButton.hide()
##
##		frameWidth = self.style().pixelMetric(QtGui.QStyle.PM_DefaultFrameWidth)
##		self.setStyleSheet("QLineEdit { padding-right: %spx;}" % (self.clearButton.sizeHint().width() + frameWidth - 2))
##		msz = self.minimumSizeHint()
##		self.setMinimumSize(max(msz.width(), self.clearButton.sizeHint().width() + frameWidth * 2 + 0),
##				            max(msz.height(), self.clearButton.sizeHint().height() + frameWidth * 2 + 0))
##
##		#if initSlots:
##		self.clearButton.clicked[bool].connect(self.reset)
##
##		return self.clearButton
##
##
##class DragDrop_LineEdit(ClearableLineEdit):
##	'''QLineEdit with drag and drop (text or file)'''
##
##	def __init__(self, parent, clearButton=True, initButtonSlots=True, *args):
##		super(DragDrop_LineEdit, self).__init__(parent)
##		makeDroppable(self)
##		if clearButton:
##			self._setupClearButton()
##		else:
##			self.clearButton = None
##
##
def makeDroppable(widget):
	"""Add drag\n drop support to a QLineEdit widget"""
	def event(self, event):
		if event.type() == QtCore.QEvent.KeyPress:
			#if (event.key()==Qt.Key_Tab):
			#	self.emit(SIGNAL("tabPressed"))
			#else:
			QtGui.QLineEdit.keyPressEvent(self, event)
			return True
		else:
			return QtGui.QLineEdit.event(self, event)

	def eventFired(self, *args, **kwargs):
		print 'DragDrop_LineEdit eventFired', args, kwargs

	def keyPressEvent(self, event):
		self.completion_items = ['abcd', 'def']
		if event.key() == Qt.Key_Tab:
			for item in self.completion_items:
				if item.startswith(self.text()):
					self.setText(item)
					break
			event.accept()
		else:
			QtGui.QLineEdit.keyPressEvent(self, event)

	def dragEnterEvent(self, e):
		print 'dragEnterEvent'
		e.acceptProposedAction()

	def dragLeaveEvent(self, e):
		print 'dragLeaveEvent'
		e.accept()

	def dropEvent(self, e):
		if e.mimeData().hasFormat("text/plain"):
			text = e.mimeData().text()
			self.setText(text)
			self.afterDrop(self, text)
		elif e.mimeData().hasUrls():
			text = e.mimeData().urls()[0].toLocalFile()
			self.setText(text)
			self.afterDrop(self, text)
		else:
			e.ignore()

	def afterDrop(self, widget, text):
		'''Do further shit after dropEvent has fired.

		dropEvent simply sets QLineEdit.text; use this to change text color,
		enable/disable other widgets, etc.'''
		pass

	def setColor(self, color='red'):
		'''Set text color. Call with ``setColor(False)`` to restore default.'''
		if color is False:
			color = 'black'
		pal = QtGui.QPalette(self.palette())
		pal.setColor(QtGui.QPalette.Text, QtGui.QColor(color)) # replace Text w Base to set bg color, for example
		self.setPalette(pal)

	widget.setAcceptDrops(True)
	widget.event = lambda e: event(widget, e)
	widget.eventFired = eventFired
	widget.dragEnterEvent = lambda e:  dragEnterEvent(widget, e)
	widget.dragLeaveEvent = lambda e: dragLeaveEvent(widget, e)
	widget.dropEvent = lambda e: dropEvent(widget, e)
	widget.afterDrop = lambda e: afterDrop(widget, e)


##if __name__=='__main__':
##	#from qshot.qt.window2 import launch
##	qapp = QtGui.QApplication([])
##	widget = QtGui.QWidget()
##	layout = QtGui.QVBoxLayout(widget)
##	widget.setLayout(layout)
##
##
##	lineEdit = ClearableLineEdit(widget)
##	lineEdit.setDelay(0.2)
##
##	l1 = QtGui.QLabel()
##	l2 = QtGui.QLabel()
##
##	lineEdit.textEdited.connect(lambda t: l1.setText('textEdited: '+t))
####	lineEdit.textEditedDelayed.connect(lambda t: l2.setText('textEditedDelayed: '+t))
##
##	layout.addWidget(lineEdit)
##	layout.addWidget(l1)
##	layout.addWidget(l2)
##
##	#makeDroppable(gui)
##	widget.show()
##	qapp.exec_()
