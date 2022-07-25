"""
Taken from Camelot

Todo: Complete rewrite (none-GPL)
"""
from __future__ import print_function, absolute_import
from qshot.qsix import basestring

__all__ = ['TextLineEditor', 'PlainTextEditor']

import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.config._stupid_gui_config
if qshot._GUI_STYLE != 'light':
	from qshot.qt.style.stylesheet.dark_stylesheet import DARK_SCROLLBAR_MINIMAL


import time
tm = time.time()

class TextLineEditor(QtGui.QLineEdit):#, AbstractCustomEditor):
	def __init__(self, parent, readOnly=False):
		super(TextLineEditor, self).__init__(parent)
		self._editing = False
		if readOnly:
			self.setReadOnly(True)
		else:
			self.textChanged.connect(self._onTextChanged)


	def _onTextChanged(self, *x):
		self._editing = True

	def setValue(self, value):
		if value is not None and not isinstance(value, basestring):
			value = str(value)
		self.setText(('',value)[value is not None])
		self.selectAll()
		return value

	def getValue(self):
		return self.text()


class PlainTextEditor(QtGui.QPlainTextEdit):#, AbstractCustomEditor):
	def __init__(self, parent, allowLineBreaks, readOnly=False):
		super(PlainTextEditor, self).__init__(parent)
		self._editing = False
		self._allowLineBreaks = allowLineBreaks
		if readOnly:
			self.setReadOnly(True)
		else:
			self.textChanged.connect(self._onTextChanged)
		self.resize(222,222) # huh?
		if qshot._GUI_STYLE != 'light':
			self.setStyleSheet(DARK_SCROLLBAR_MINIMAL)

	def _onTextChanged(self, *x):
		self._editing = True

	def setValue(self, value):
		if not isinstance(value, basestring):
			value = str(value)
		self.setPlainText(('',value)[value is not None])
		self.selectAll()
		return value

	def getValue(self):
		return self.toPlainText()

	def keyPressEvent(self, event):
		key = event.key()
		if key == Qt.Key_Return and not self._allowLineBreaks:
			print('lineBreak')
		if key == Qt.Key_Return and not self._allowLineBreaks\
		   or (key == Qt.Key_Return and event.modifiers() == Qt.ControlModifier)\
		   or key  == Qt.Key_Enter:
			self.parent().setFocus()
			return
		super(PlainTextEditor, self).keyPressEvent(event)

	def paintEvent(self, event):
		super(PlainTextEditor, self).paintEvent(event)
		painter = QtGui.QPainter(self.viewport())
		#painter.drawLine(10, 10, 200, 10)
		if self.isReadOnly():
			import qshot.icons2 as qicons2
			pixmap = qicons2.shotgun.na.getQPixmap()
			rect = self.rect()
			iconRect = QtCore.QRect(rect.x()+rect.width()-14, rect.y()+2,
				                    12, 12)
			painter.drawPixmap(iconRect, pixmap)

	def wheelEvent(self, event):
		'''Cancel scrolling when user reaches start or end of widget, to avoid
		scrolling parent grid'''
		verticalScrollBar = self.verticalScrollBar()
		minimum = verticalScrollBar.minimum()
		maximum = verticalScrollBar.maximum()
		value = verticalScrollBar.value()

		if value >= maximum and event.delta()==-120\
		   or value <= minimum and event.delta()==120:
			return

		super(PlainTextEditor, self).wheelEvent(event)