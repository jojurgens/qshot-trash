import os, sys
from qshot.qt import Qt, QtCore, QtGui
import qshot.qt.qthelpers as qth
import qshot.qt.icons as qicons
#import widgets.dragDropLineEdit as drg
##def _context_hack_(self, *args, **kwargs):
##	pass
##QtGui.QHBoxLayout.__enter__ = _context_hack_
##QtGui.QHBoxLayout.__exit__ = _context_hack_
ICONS = os.path.dirname(__file__) + '/icons/'



try:
	from qt import QtCore, QtGui
except:
	from PySide import QtCore, QtGui




class ClearableLineEdit(QtGui.QLineEdit):
	'''
	ClearableLineEdit Copyright (C) 2009  Chris Marsh.
	Version 0.2.0.
	Original C++ code Copyright (c) 2007 Trolltech ASA <info@trolltech.com>
	'''
##	def __init__(self, parent=None, **kwargs):
##		super(ClearableLineEdit, self).__init__(parent)

	def initClearButton(self, initSlots):
		self.__dict__.setdefault('defaultText','')
		self.clearButton = QtGui.QToolButton(self)
		pixmap=QtGui.QPixmap(qicons.actions)
		self.clearButton.setIcon(QtGui.QIcon(pixmap))
		self.clearButton.setIconSize(pixmap.size())
		self.clearButton.setCursor(QtCore.Qt.ArrowCursor)
		self.clearButton.setToolTip("Clear text")
		self.clearButton.setStyleSheet("QToolButton {border: none; padding-top: 2px; padding-bottom: 2px; padding-right: 4px;}")
		self.clearButton.hide()

		frameWidth = self.style().pixelMetric(QtGui.QStyle.PM_DefaultFrameWidth)
		self.setStyleSheet("QLineEdit { padding-right: %spx;}" % (self.clearButton.sizeHint().width() + frameWidth - 2))
		msz = self.minimumSizeHint()
		self.setMinimumSize(max(msz.width(), self.clearButton.sizeHint().width() + frameWidth * 2 + 0),
				            max(msz.height(), self.clearButton.sizeHint().height() + frameWidth * 2 + 0))

		if initSlots:
			self.connect(self.clearButton, QtCore.SIGNAL("clicked()"),
			             self.reset)
			self.connect(self, QtCore.SIGNAL("textChanged(const QString&)"),
			             self.updateClearButton)
			#self.defaultText = 'sdkdlkasldkla'
			#self.setText(self.defaultText)

	def resizeEvent(self,  evt):
		if self.clearButton:
			sz = self.clearButton.sizeHint()
			frameWidth = self.style().pixelMetric(QtGui.QStyle.PM_DefaultFrameWidth)
			self.clearButton.move(self.rect().right() - frameWidth - sz.width(), (self.rect().bottom() + 1 - sz.height())/2)

	def updateClearButton(self, text):
		if self.clearButton:
			self.clearButton.setVisible(str(text)!=''
				                        and not self.text()==self.defaultText)

	def reset(self):
		self.setText(self.defaultText)






def __event(self, event):
	if event.type() == QtCore.QEvent.KeyPress:
		#if (event.key()==Qt.Key_Tab):
		#	self.emit(SIGNAL("tabPressed"))
		#else:
		QtGui.QLineEdit.keyPressEvent(self, event)
		return True
	else:
		return QtGui.QLineEdit.event(self, event)

def __eventFired(self, *args, **kwargs):
	print 'DragDrop_LineEdit eventFired', args, kwargs

def __keyPressEvent(self, event):
	self.completion_items = ['abcd', 'def']
	if event.key() == Qt.Key_Tab:
		for item in self.completion_items:
			if item.startswith(self.text()):
				self.setText(item)
				break
		event.accept()
	else:
		QtGui.QLineEdit.keyPressEvent(self, event)

def __dragEnterEvent(self, e):
	print 'dragEnterEvent'
	e.acceptProposedAction()

def __dragLeaveEvent(self, e):
	print 'dragLeaveEvent'
	e.accept()

def __dropEvent(self, e):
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

def __afterDrop(self, widget, text):
	'''Do further shit after dropEvent has fired.

	dropEvent simply sets QLineEdit.text; use this to change text color,
	enable/disable other widgets, etc.'''
	pass

def __setColor(self, color='red'):
	'''Set text color. Call with ``setColor(False)`` to restore default.'''
	if color is False:
		color = 'black'
	pal = QtGui.QPalette(self.palette())
	pal.setColor(QtGui.QPalette.Text, QtGui.QColor(color)) # replace Text w Base to set bg color, for example
	self.setPalette(pal)



class DragDrop_LineEdit(ClearableLineEdit):
	'''QLineEdit with drag and drop (text or file)'''

	def __init__(self, parent, clearButton=True, initButtonSlots=True, *args):
		super(DragDrop_LineEdit, self).__init__(parent)

		makeDroppable(self)

		if clearButton:
			self.initClearButton(initButtonSlots)
		else:
			self.clearButton = None


def makeDroppable(widget):
	widget.setAcceptDrops(True)
	widget.event = lambda *a: __event(widget, *a)
	widget.eventFired = __eventFired
	widget.dragEnterEvent = lambda *a, **kw:  __dragEnterEvent(widget, *a, **kw)
	widget.dragLeaveEvent = lambda *a: __dragLeaveEvent(widget, *a)
	widget.dropEvent = lambda *a: __dropEvent(widget, *a)
	widget.afterDrop = lambda *a: __afterDrop(widget, *a)


if __name__=='__main__':
	#from qshot.qt.window2 import launch
	app = QtGui.QApplication([])
	gui = QtGui.QLineEdit()
	makeDroppable(gui)
	gui.show()
	app.exec_()