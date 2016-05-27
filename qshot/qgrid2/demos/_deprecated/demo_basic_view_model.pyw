'''
Basic implemntation of the PyQt AbstractItemModel demo, stripped down as much as possible for clarity.


Copyright (C) 2010 Nokia Corporation and/or its subsidiary(-ies).

BSD license, bla bla bla
'''
## Copyright (C) 2010 Riverbank Computing Limited.
## Copyright (C) 2010 Nokia Corporation and/or its subsidiary(-ies).
## All rights reserved.



# This is only needed for Python v2 but is harmless for Python v3.
#import sip
#sip.setapi('QVariant', 2)

from qshot.qt import QtCore, QtGui

class TreeItem(object):
	def __init__(self, data, parent=None):
		self.parentItem = parent
		self.itemData = data
		self.childItems = []

	def child(self, row):
		return self.childItems[row]

	def lastChild(self):
		return self.child(self.childCount()-1)

	def childCount(self): # qt unchanged
		return len(self.childItems)

	def childNumber(self): # qt unchanged
		if self.parentItem != None:
			return self.parentItem.childItems.index(self)
		return 0

	def columnCount(self): # qt unchanged
		return len(self.itemData)

	def data(self, column): # qt unchanged
		return self.itemData[column]

	def insertChildren(self, position, count, columnCount): # qt unchanged
		if position < 0 or position > len(self.childItems):
			return False

		for row in range(count):
			data = [None for v in range(columnCount)]
			item = TreeItem(data, self)
			self.childItems.insert(position, item)

		return True

	def parent(self): # qt unchanged
		return self.parentItem

	def setData(self, column, value): # qt unchanged
		if column < 0 or column >= len(self.itemData):
			return False

		self.itemData[column] = value

		return True


class TreeModel(QtCore.QAbstractItemModel):
	def __init__(self, headers, data, parent=None, dataFormat='list'):
		super(TreeModel, self).__init__(parent)

		rootData = [header for header in headers]
		self.rootItem = TreeItem(rootData)

		if dataFormat=='list':
			self.setupModelData_list(data, self.rootItem)

		self.HEIGHT = 66

	def columnCount(self, parent=QtCore.QModelIndex()):
		return self.rootItem.columnCount()

	def data(self, index, role):

		if not index.isValid(): # qt
			return None

		if role != QtCore.Qt.DisplayRole and role != QtCore.Qt.EditRole: # qt
			return None

		item = self.getItem(index) # qt
		return item.data(index.column()) # qt

	def flags(self, index): # qt unchanged
		if not index.isValid():
			return 0

		return QtCore.Qt.ItemIsEditable | QtCore.Qt.ItemIsEnabled | QtCore.Qt.ItemIsSelectable

	def getItem(self, index): # qt unchanged
		if index.isValid():
			item = index.internalPointer()
			if item:
				return item

		return self.rootItem

	def headerData(self, section, orientation, role=QtCore.Qt.DisplayRole): # qt unchanged
		if orientation == QtCore.Qt.Horizontal and role == QtCore.Qt.DisplayRole:
			return self.rootItem.data(section)

		return None

	def index(self, row, column, parent=QtCore.QModelIndex()): # qt unchanged
		if parent.isValid() and parent.column() != 0:
			return QtCore.QModelIndex()

		parentItem = self.getItem(parent)
		childItem = parentItem.child(row)
		if childItem:
			return self.createIndex(row, column, childItem)
		else:
			return QtCore.QModelIndex()

	def parent(self, index): # qt unchanged
		if not index.isValid():
			return QtCore.QModelIndex()

		childItem = self.getItem(index)
		parentItem = childItem.parent()

		if parentItem == self.rootItem:
			return QtCore.QModelIndex()

		return self.createIndex(parentItem.childNumber(), 0, parentItem)


	def rowCount(self, parent=QtCore.QModelIndex()): # qt unchanged
		'''Number of rows. This DOES NOT count expanded rows, gotta fix???'''
		parentItem = self.getItem(parent)
		return parentItem.childCount()

	def setData(self, index, value, role=QtCore.Qt.EditRole):
		if role != QtCore.Qt.EditRole:
			return False

		item = self.getItem(index)
		result = item.setData(index.column(), value)

		if result:
			self.dataChanged.emit(index, index)

		return result


	def setupModelData_list(self, data, parent):
		'''Most basic implementation - only shows a flat with no identation'''
		parents = [parent]
		for entry in data:
			parent.insertChildren(
			             position = parent.childCount(),
			             count = 1,
			             columnCount = self.rootItem.columnCount())
			child = parent.lastChild()

			for num, value in enumerate(entry):
				child.setData(num, value)
		return

		parents = [parent]
		indentations = [0]

		number = 0

	def setupModelData_DECREPATED(self, data, parent):

		while number < len(lines):
			position = 0
			while position < len(lines[number]):
				if lines[number][position] != " ":
					break
				position += 1

			lineData = lines[number][position:].trimmed()

			if lineData:
				# Read the column data from the rest of the line.
				columnData = [s for s in lineData.split('\t') if s]

				if position > indentations[-1]:
					# The last child of the current parent is now the new
					# parent unless the current parent has no children.

					if parents[-1].childCount() > 0:
						parents.append(parents[-1].child(parents[-1].childCount() - 1))
						indentations.append(position)

				else:
					while position < indentations[-1] and len(parents) > 0:
						parents.pop()
						indentations.pop()

				# Append a new item to the current parent's list of children.
				parent = parents[-1]
				parent.insertChildren(parent.childCount(), 1,
				                      self.rootItem.columnCount())
				for column in range(len(columnData)):
					parent.child(parent.childCount() -1).setData(column, columnData[column])

			number += 1


import qshot.qgrid.grid_delegate as dlgt

class TreeView(QtGui.QTreeView):
	def __init__(self, parent=None):
		super(self.__class__, self).__init__(parent)

		self.setAlternatingRowColors(False)
		self.setSelectionBehavior(QtGui.QAbstractItemView.SelectItems)
		self.setHorizontalScrollMode(QtGui.QAbstractItemView.ScrollPerPixel)
		self.setAnimated(False)
		self.setAllColumnsShowFocus(True)

		# ----------------------------------------------------------------------
		# Everything below is optional and may be moved to subclassses

		self.initSlots()
		self.setDelegates()

	def initSlots(self):
		self.connect(self.header(), QtCore.SIGNAL("sectionResized(int, int, int)"), self.onColumnResized)


	def setDelegates(self, grid=True, thumbnail=True):
		if grid:
			self.setItemDelegate(dlgt.GridDelegate(self))

		if thumbnail:
			self.delegate_image = dlgt.ImageDelegate(self)
			self.setItemDelegateForColumn(0, self.delegate_image)

	def onColumnResized(self, old, new):
		self.delegate_image.sizeHint(None, None)



def doBitch(app, headers, data, grid=True, thumbnail=False):

	view = TreeView(None)
	model = TreeModel(headers, data)
	view.setModel(model)

	for column in range(model.columnCount()):
		view.resizeColumnToContents(column)

	view.show()
	app.exec_()


if __name__=='__main__':
	app = QtGui.QApplication([])

	headers = ("a", "b", "c", "d")
	data = [list('abcd'),list('efgh'),list('ijkl'),list('mnop')]

	#doBitch(app, headers, data)
	doBitch(app, headers, data, True, True)