from __future__ import print_function, absolute_import
from qshot.qt import Qt, QtCore, QtGui

import sys
##sys.path.insert(0, '../') # They really blew with in Python 3
##from widgets.lineEdit2 import FunkyLineEdit
##sys.path.pop(0)

from .lineEdit2 import FunkyLineEdit as ClearableLineEdit

class DragDrop_LineEdit(ClearableLineEdit):
	'''QLineEdit with drag and drop (text or file)'''

	def __init__(self, parent, clearButton=True, initButtonSlots=True, *args):
		super(DragDrop_LineEdit, self).__init__(parent)
		makeDroppable(self)
		if clearButton:
			self._setupClearButton()
		else:
			self.clearButton = None


def makeDroppable(widget):
	"""Add drag'n drop support to a QLineEdit widget"""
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
		print('DragDrop_LineEdit eventFired', args, kwargs)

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
		print('dragEnterEvent')
		e.acceptProposedAction()

	def dragLeaveEvent(self, e):
		print('dragLeaveEvent')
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


