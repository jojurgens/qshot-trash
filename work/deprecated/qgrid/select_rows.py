import warnings
import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.color import Color2
from qshot.qsix import range2


def showSelectColumns(controller):
	import qshot.icons2 as qicons
	from qshot.qt.projexui.xlistwidget import XListWidget, XListWidgetItem

	class ColumnListWidget(XListWidget):
		def __init__(self, parent, columns):
			super(ColumnListWidget, self).__init__(parent)
			self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
			self.items = []
			widget = self
			view = controller.VIEW

			columnList = view.columns()
			columnNames = [(x.code,x.nicename.replace('\n',' '))
			               for x in columnList.getColumns(hidden=True)]
			visibleColumns = [x.code for x in columnList.getVisible()]

			for i, (code, name) in enumerate(columnNames):
				item = XListWidgetItem(name)
				widget.addItem(item)
				self.items.append(item)
				if code in visibleColumns:
					item.setSelected(True)


	class Dialog(QtGui.QDialog):
		def __init__(self, parent):
			super(Dialog, self).__init__(parent)
			self.setWindowTitle("Select Columns")
			self.setWindowIcon(qicons.icons.very_happy.QIcon)
			self.resize(200,700)

			lay = QtGui.QVBoxLayout(self)
			self.setLayout(lay)
			self.listWidget = ColumnListWidget(self, controller.VIEW)
			lay.addWidget(self.listWidget)

	dialog = Dialog(controller.VIEW)
	dialog.exec_()

###def _selectChildrenById(
##def selectColumnsById(self, ids, emit_selection_changed=False,
##                      highlight=0, highlightColor=None, limit=666):
##	# this doesnt work when grouping!
##	#self.__debug('maintain selection: %s'%ids)
##	view = self.currentView
##	if not ids:
##		view.clearSelection(blockSignals=not emit_selection_changed)
##		return
##
##	if not isinstance(ids[0], (int,long)):
##		raise TypeError('ids')
##
##	model = view.model()
##	indexes, items = [], []
##
##	for index in view.getIndexes():
##		item = index.internalPointer()
##		if item.isGroupingRow:
##			_selectChildrenById(view, item, index, indexes)
##			continue
##
##			#print childRowNum, colNum, index.child(childRowNum,colNum).internalPointer()
##		#	continue
##		#id = item.getCell('id')['value']
##		#if id in ids:
##		#	indexes.append(index)
##		#	items.append(item)
##
##	# Disabled for now
##	highlight = 0
##	if highlight:
##		for it in items:
##			for cell in it.itemData:
##				cell.highlightCell(self.model(), color=highlightColor,
##				                   duration=highlight)
##
##	view.clearSelection(blockSignals=True)
##	if limit is None or len(indexes) <= limit:
##		view.selectRows(indexes, blockSignals=not emit_selection_changed)

def _selectChildrenById(view, item, index, indexes, ids):
	m = view.model()
	for childRowNum in range2(item.childCount()):
		child = m.index(childRowNum, 0, index)
		#if child.isValid():
		#	child_isValid
		item = child.internalPointer()
		if item:
			row = item.rowObject
			getter = row['_qgrid']['getter']
			itemX, colConfigX, rowDataX, cellDataX = getter(index=None, item=item, colConfigX='id')
			if cellDataX['value'] in ids:
				indexes.append(child)
		#child = index.child(childRowNum,colNum)
		#print childRowNum, colNum, child.isValid(), child.data(), child.internalPointer()
		#indexes.append(child)
		##if 0:
		##	QtGui.QApplication.processEvents()
		##	persistentIndexes = model.persistentIndexList()
		##	for index in persistentIndexes:
		##		item = index.internalPointer()
		##		if not item.isGroupingRow:
		##			if item.getCell('id')['value'] in ids:
		##				indexes.append(index)
		##				items.append(item)
		##

def selectRowsByKey(self, key, values, blockSignals=False,
                    highlight=0, highlightColor=None):
	"""Select rows by index or row number"""
	warnings.warn('selectRowsByKey doesnt work')

	view = self.currentView
	if not values:
		view.clearSelection(blockSignals=blockSignals)
		return
	if not isinstance(values, (list, tuple)):
		raise TypeError('values must be list')

	if any([x is None for x in values]):
		# We can't reselect rows if id isnt set on all rows
		raise qshot.exc.ArgumentError('Some values are None')

	indexes = []
	for index in view.getIndexes():
		item = index.internalPointer()
		if item.isGroupingRow:
			# selecting children REALLY doesnt work
			##if key=='id':
			##	_selectChildrenById(view, item, index, indexes, values)
			continue

		cellDataX = item.rowInfo('cell', key, caller='selectRowsByKey')
		if cellDataX['value'] in values:
			indexes.append(index)

	##view.clearSelection(blockSignals=True)
	view.selectRows(indexes, blockSignals=blockSignals, caller='selectRowsByKey')
