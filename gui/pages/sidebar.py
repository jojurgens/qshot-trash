# -*- coding: utf-8 -*-
from qshot.qt import QtGui, QtCore, Qt

class Box(QtGui.QWidget):
	def __init__(self, parent, projectname='', **kwargs):
		super(Box, self).__init__(parent)
		self._projectname = projectname
		self._entity_type = 'Shot'
		self._kwargs = kwargs
		self.build()

	def build(self):
		self.mainLayout = QtGui.QVBoxLayout(self)
		#self.mainLayout.setSpacing(0)
		self.mainLayout.setContentsMargins(5,10,5,10) # l t r b


##		buttonLayout = QtGui.QHBoxLayout()
##		buttonLayout.setSpacing(0)
##		buttonLayout.setMargin(0)
##		self.mainLayout.addLayout(buttonLayout)
##
##		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
##		buttonLayout.addItem(spacerItem)
##
##		self.menuButton = QtGui.QPushButton(self)
##		self.menuButton.setMaximumSize(QtCore.QSize(15, 15))
##		self.menuButton.setFlat(True)
##		self.menuButton.setText(u'▼')
##		buttonLayout.addWidget(self.menuButton)
##
##
##		self.clearButton = QtGui.QPushButton(self)
##		self.clearButton.setMaximumSize(QtCore.QSize(15, 15))
##		self.clearButton.setFlat(True)
##		self.clearButton.setText('x')
##		buttonLayout.addWidget(self.clearButton)


class EntityListWidget(QtGui.QListWidget):
	entitylist_selection_changed = QtCore.pyqtSignal(list)

	def __init__(self, parent, projectname='', height=None):
		super(EntityListWidget, self).__init__(parent)

		if height:
			self.setMinimumSize(QtCore.QSize(0, height))
			self.setMaximumSize(QtCore.QSize(6666, height))
		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)

		self.setMouseTracking(True)
		#self.setAlternatingRowColors(True)

	def fill(self, items):
		pass

##	def select_items(self, names):
##		pass

	def selectedNames(self):
		return map(unicode, self.selectedItems())

##	def selectionChanged(self, *x):
##		mouse_state = QtGui.QApplication.instance().mouseButtons()
##
##		if mouse_state==Qt.NoButton:
##			print 'Qt.NoButton', Qt.NoButton
##		if mouse_state==Qt.LeftButton:
##			print 'Qt.LeftButton', Qt.LeftButton
##		if mouse_state==Qt.RightButton:
##			print 'Qt.RightButton', Qt.RightButton
##
##		super(EntityListWidget, self).selectionChanged(*x)
##		self.entitylist_selection_changed.emit(self.selectedNames())

	def mouseReleaseEvent(self, event):
		'''Fired when selection is changed. We use ``mouseReleaseEvent`` instead
		of ``selectionChanged`` to avoid firing while the user is drag selecting multiple rows.'''
		super(EntityListWidget, self).mouseReleaseEvent(event)
		print 'THE MAN DID IT', self.selectedNames()
		self.entitylist_selection_changed.emit(self.selectedNames())

	def clear_selection(self, blockSignals=False):
		self.blockSignals(blockSignals)
		self.setCurrentIndex(self.rootIndex())
		self.blockSignals(False)

	def mouseMoveEvent(self, event):
		item_under_mouse = self.itemAt(event.pos())
		if item_under_mouse:
			self.setStatusTip(item_under_mouse.text())
			self.setToolTip(item_under_mouse.text())
		super(EntityListWidget, self).mouseMoveEvent(event)

	def wheelEvent(self, event):
		# this sucks
		verticalScrollBar = self.verticalScrollBar()
		minimum = verticalScrollBar.minimum()
		maximum = verticalScrollBar.maximum()
		value = verticalScrollBar.value()

		if value >= maximum and event.delta()==-120:
			return

		super(EntityListWidget, self).wheelEvent(event)