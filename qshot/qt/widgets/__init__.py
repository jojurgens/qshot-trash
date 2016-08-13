from qshot.qt import QtCore, QtGui, Qt

class LabelWithMenu(QtGui.QLabel):
	def setMenu(self, menu, window=None):
		self._menu = menu

	def contextMenuEvent(self, event):
		self._menu.exec_(event.globalPos())