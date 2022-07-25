# -*- coding: utf-8 -*-
"""
https://github.com/laanwj/qfilesizer
"""
from qshot.qt import QtGui, QtCore, Qt
from qshot.qsix import basestring

#from PySide import QtGui, QtCore
#Qt = QtCore.Qt


class TreeItem(object):

	def __init__(self, headers, data):
		self.children = None
		self.isGroupingRow = False

		if isinstance(data, basestring):
			setattr(self, headers[0], data)
			self.isGroupingRow = True

		elif isinstance(data, dict):
			if sorted(data.keys()) in (['value'], ['children', 'value']):
				self.isGroupingRow = True
				setattr(self, headers[0], data['value'])
			else:
				self.__dict__.update(data)

		for h in headers:
			if h not in self.__dict__:
				setattr(self, h, None)

	def setParents(self):
		"""Set parent attribute recursively on all children"""
		self.parent = None
		if self.children:
			for x in self.children:
				x.setParents()
				x.parent = self



class Model(QtCore.QAbstractItemModel):
	def __init__(self, parent):
		super(Model, self).__init__(parent)
		self._root = None
		self.idx_cache = {} # we must hold references to the indexes, oh but WHY

	def _setupData(self, headers, sourceDataRows, reader):
		self.idx_cache = {}
		self._headers = headers
		self._sourceRowData = sourceDataRows

		self._root = TreeItem('Root', None)
		#children = reader(headers, sourceDataRows)
		self._root.children = reader(headers, sourceDataRows)

	def headerData(self, section, orientation, role):
		if role == Qt.DisplayRole:
			return self._headers[section]
		else:
			return None

	def hasChildren(self, index):
		node = self._nodeFromIndex(index)
		if node is not None:
			return node.children is not None
		else:
			return False

	def rowCount(self, parent):
		parent = self._nodeFromIndex(parent)
		if parent is not None and parent.children:
			return len(parent.children)
		else:
			return 0

	def columnCount(self, parent):
		return len(self._headers)

	def index(self, row, column, parent):
		parent = self._nodeFromIndex(parent)
		child = parent.children[row]
		idx = self.createIndex(row, column, child)
		self.idx_cache[id(child)] = idx
		return idx

	def parent(self, child_):
		child = self._nodeFromIndex(child_)
		if child is None:
			raise ValueError
		if child.parent is not None:
			# Do not create a new index here!
			try:
				return self.idx_cache[id(child.parent)]
			except KeyError:
				return QtCore.QModelIndex()
		else: # Parent of the root
			return QtCore.QModelIndex()

	def data(self, index, role):
		node = self._nodeFromIndex(index)
		if role == Qt.DisplayRole:
			return node.__dict__[self._headers[index.column()]]
		else:
			return None

	def _nodeFromIndex(self, index):
		if index.isValid():
			return index.internalPointer()
		else:
			return self._root

	def getRoot(self):
		return self._root

	def setRoot(self, root):
		self._root = root
		self.reset()
		self.idx_cache = {} # we must hold references to the indexes
	root = property(getRoot,setRoot)



class Delegate(QtGui.QStyledItemDelegate):
	def paint(self, painter, option, index):
		"""QStyledItemDelegate.paint implementation - this only helps us get rid
		of the annoying dotted border around focused items.
		"""
		QStyle = QtGui.QStyle
		option.state &= ~QStyle.State_HasFocus  # never draw focus rect

		options = QtGui.QStyleOptionViewItemV4(option)
		self.initStyleOption(options,index)

		style = QtGui.QApplication.style() if options.widget is None else options.widget.style()
		super(Delegate, self).paint(painter, option, index)


class View(QtGui.QTreeView):
	def __init__(self, parent):
		super(View, self).__init__(parent)
		self.setItemDelegate(Delegate(self))
		self.setSelectionBehavior(QtGui.QAbstractItemView.SelectRows)
		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
		self.setMouseTracking(True)
		self.setAlternatingRowColors(True)
		self.setTextElideMode(Qt.ElideRight)



def fancyReader(headers, dataRows):
	children = []
	for rowData in dataRows:
		children.append(TreeItem(headers, rowData))
		if 'children' in rowData:
			children[-1].children = dictReader(rowData['children'])
	return children

def dictReader(headers, dataRows):
	children = []
	for key, values in dataRows.items():
		if isinstance(values, dict):
			children.append(TreeItem(headers, key))
			children[-1].children = dictReader(headers, values)
		else:
			children.append(TreeItem(headers, {'Key': key, 'Value': values}))
	return children


def setupView(parent, headers, sourceDataRows, reader=None,
              dark=True, model=Model, view=View):
	model = model(parent)
	model._setupData(headers, sourceDataRows, reader)
	view = view(parent)
	view.setModel(model)
	if dark:
		import qshot.qt.darkscheme as dark
		dark.applyScheme(view)
	return view