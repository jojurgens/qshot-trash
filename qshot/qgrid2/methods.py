"""
A collection of methods that *should* work with any view and model,
including views that aren't based on qgrid
"""
__all__ = ['selectRows', 'getViewIndexes']

from qshot.qt import QtGui, QtCore, Qt

# VIEW
def selectRows(self, indexes, blockSignals=True):#, qgrid=False):
	if not indexes:
		return
	selectionModel = self.selectionModel()
	if blockSignals:
		selectionModel.blockSignals(True)

	currentSelectionMode = self.selectionMode()

	if currentSelectionMode != QtGui.QAbstractItemView.SingleSelection:
		# must set selectionMode to MultiSelection, or only one row is selected
		self.setSelectionMode(QtGui.QAbstractItemView.MultiSelection)

	selectionModel.clear()
	for i, index in enumerate(indexes):
		selectionModel.setCurrentIndex(index,
	                                   QtGui.QItemSelectionModel.Current)
		self.setCurrentIndex(index)

	self.scrollTo(indexes[-1], QtGui.QAbstractItemView.EnsureVisible)
	self.scrollTo(indexes[0], QtGui.QAbstractItemView.EnsureVisible)

	# reset selectionMode
	self.setSelectionMode(currentSelectionMode)

	if blockSignals:
		selectionModel.blockSignals(False)

##	if qgrid and not blockSignals:
##		self.signal_selectio.emit(self.getSelected()) # rows may be different


def getViewIndexes(view):
	indexes = []
	for row in range(view.model().rowCount()):
		index = view.model().index(row, 1)
		indexes.append(index)
	return indexes
