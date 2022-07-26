"""
A collection of methods that *should* work with any view and model,
including views that aren't based on qgrid
"""
from __future__ import print_function, absolute_import
from qshot.qsix import range2

__all__ = ['selectIndexes', 'getViewIndexes']

from qshot.qt import QtGui, QtCore, Qt, BlockAppSignals

# VIEW
def selectIndexes(view, indexes, blockSignals=True, scrollTo=True):#, qgrid=False):
	from . import view as qv
	isinstance(view, qv.TreeView)

	selectionModel = view.selectionModel()
	if blockSignals:
		blockState = view.signalsBlocked()
		selectionModel.blockSignals(True)

	currentSelectionMode = view.selectionMode()

	if currentSelectionMode != QtGui.QAbstractItemView.SingleSelection:
		# Must set selectionMode to MultiSelection, or only one row is selected
		view.setSelectionMode(QtGui.QAbstractItemView.MultiSelection)

	selectionModel.clear()
	for i, index in enumerate(indexes):
		selectionModel.setCurrentIndex(index,
	                                   QtGui.QItemSelectionModel.Current)
		view.setCurrentIndex(index)

	if indexes and scrollTo:
		view.scrollTo(indexes[-1], QtGui.QAbstractItemView.EnsureVisible)
		view.scrollTo(indexes[0], QtGui.QAbstractItemView.EnsureVisible)

	# reset selectionMode
	view.setSelectionMode(currentSelectionMode)

	if blockSignals and blockState is False:
		selectionModel.blockSignals(False)

##	if qgrid and not blockSignals:
##		view.signal_selectio.emit(view.getSelected()) # rows may be different


def getViewIndexes(view, caller=''):
	indexes = []
	for row in range2(view.model().rowCount()):
		index = view.model().index(row, 1, caller=caller)
		indexes.append(index)
	return indexes
