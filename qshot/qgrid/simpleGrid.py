# -*- coding: utf-8 -*-
from qshot.qt import QtGui, QtCore, Qt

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
				#for h in headers[1:]:
				#    setattr(self, h, None)
			else:
				self.__dict__.update(data)

		for h in headers:
			if h not in self.__dict__:
				setattr(self, h, None)


	def setParents(self):
		"""Set parent attribute for all children, recursively"""
		self.parent = None # assume no parent
		if not self.children:
			return # Nothing to do
		for x in self.children:
			x.setParents()
			x.parent = self



class Model(QtCore.QAbstractItemModel):
	def __init__(self, parent):
		super(Model, self).__init__(parent)
		self._root = None
		self.idx_cache = {} # we must hold references to the indexes, oh but WHY

	def setupData(self, headers, sourceData):
		self._headers = headers
		self._sourceData = sourceData

		def dooDah():
			def make_children(things):
				ch = []
				for thing in things:
					ch.append(TreeItem(headers, thing))
					if 'children' in thing:
						ch[-1].children = make_children(thing['children'])
				return ch

			f = TreeItem('Root', None)
			f.children = make_children(sourceData)
			return f
		self._root = dooDah()
		self._root.setParents()


	def headerData(self, section, orientation, role):
		if role == Qt.DisplayRole:
			return self._headers[section]
		else:
			return None


	def hasChildren(self, index):
		node = self.nodeFromIndex(index)
		if node is not None:
			return node.children is not None
		else:
			return False


	def rowCount(self, parent):
		parent = self.nodeFromIndex(parent)
		if parent is not None and parent.children:
			return len(parent.children)
		else:
			return 0


	def columnCount(self, parent):
		return len(self._headers)


	def index(self, row, column, parent):
		parent = self.nodeFromIndex(parent)
		child = parent.children[row]
		idx = self.createIndex(row, column, child)
		self.idx_cache[id(child)] = idx
		return idx


	def parent(self, child_):
		child = self.nodeFromIndex(child_)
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
		node = self.nodeFromIndex(index)
		if role == Qt.DisplayRole:
			return node.__dict__[self._headers[index.column()]]
		else:
			return None


	def nodeFromIndex(self, index):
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
		if option.state & QtGui.QStyle.State_Selected:
			backgroundColor = QtGui.QColor('blue')
		else:
			if option.state & QtGui.QStyle.State_MouseOver:
				backgroundColor = QtGui.QColor('pink')
			elif index.row()%2==0:
				backgroundColor = QtGui.QColor('green')
			else:
				backgroundColor =  QtGui.QColor('yellow')

		painter.fillRect(option.rect, backgroundColor)
		super(Delegate, self).paint(painter, option, index)



class View(QtGui.QTreeView):
	def __init__(self, parent):
		super(View, self).__init__(parent)
		self.setItemDelegate(Delegate(self))
		self.setSelectionMode(QtGui.QAbstractItemView.MultiSelection)

	def setupData(self, headers, data):
		self.model.setupData(headers, sourceData)


##    def __init__(self, *args):
##        apply(QtGui.QTreeView.__init__, (self, ) + args)
##
##        self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
##        self.setMinimumSize(400,300)
##
##
##    def afterModel(self):
##        header = self.header()
##        header.setStretchLastSection(False)
##
##        header.setResizeMode(0, QtGui.QHeaderView.Stretch)
##        header.setResizeMode(1, QtGui.QHeaderView.Fixed)
##        #header.setResizeMode(1, QtGui.QHeaderView.Interactive)
##        header.resizeSection(1, 120)
##        header.setMovable(False) # Don't allow moving header




def setupView(parent, headers, sourceData):
	model = Model(parent)
	model.setupData(headers, sourceData)

	view = View(parent)
	view.setModel(model)
	return view


if __name__=='__main__':
##    ASSETS = [
##        {'value': 'char',
##         'children': sorted('billy bobby benny'.split(' '))},
##        {'value': 'prop',
##         'children': sorted(('chair table tv bed stuff gardenhose ladder '
##                             'dildo car revolver jekk'.split(' ')))},
##        {'value': 'set',
##        'children': [
##            {'value': 'house',
##             'children': sorted('chair table tv bed stuff'.split(' '))},
##            {'value': 'garden',
##             'children': sorted('gardenhose ladder dildo'.split(' '))},
##            {'value': 'garage',
##             'children': sorted('car revolver jekk'.split(' '))}]}]
##    HEADERS = ['Name']
##
##    ASSETS = [
##        {'value': 'char',
##         'children': [
##             {'Name': 'Billy', 'Type': 'Char', 'Status': 'ip'},
##             {'Name': 'Bobby', 'Type': 'Char', 'Status': 'rdy'},
##             {'Name': 'Benny', 'Type': 'Char', 'Status': 'fin'}]
##         },
##        {'value': 'prop',
##         'children': sorted(('chair table tv bed stuff gardenhose ladder '
##                             'dildo car revolver jekk'.split(' ')))},
##        {'value': 'set',
##        'children': [
##            {'Name': 'House', 'Type': 'Set', 'Status': 'ip',
##             'children': sorted('Chair Table Tv Bed Stuff'.split(' '))},
##
##            {'Name': 'Garden', 'Type': 'Set', 'Status': 'apr',
##             'children': sorted('GardenHose Ladder Bucket'.split(' '))},
##
##            {'Name': 'Garage', 'Type': 'Set', 'Status': 'fin',
##             'children': sorted('Car Truck Bus Tractor'.split(' '))}]}]

	HEADERS = ['Name', 'Type', 'Status']

	HEADERS = ['step']
	ASSETS = [
		{'value': 'Shot Steps',
		 'children': ('layout', 'block', 'anim', 'light', 'render', 'vfx', 'comp')
		 },
		{'value': 'Asset Steps',
		 'children': ('design', 'model', 'texture', 'shading', 'shapes', 'rig',
		              'skin', 'fur', 'cloth')}]


	app = QtGui.QApplication([])
	view = setupView(None, HEADERS, ASSETS)

##    Qg = QtGui
##    palette = view.palette()
##    brush = QtGui.QBrush(QtGui.QColor(1,111,222))
##    #palette.setBrush(Qg.QPalette.Active, Qg.QPalette.Base, brush)
##    #palette.setBrush(Qg.QPalette.Normal, Qg.QPalette.Highlight, brush)
##    palette.setBrush(Qg.QPalette.Normal, Qg.QPalette.Text, brush)
##    view.setPalette(palette)

	view.show()
	#b = view.model().index(1,0, view.model()._root)
	#view.setExpanded(b)
	#dt = MainWindow()
	#dt.data = rv
	#dt.show()
	app.exec_()