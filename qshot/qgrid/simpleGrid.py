# -*- coding: utf-8 -*-
"""
https://github.com/laanwj/qfilesizer
"""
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

	def setupData(self, headers, sourceData, dataFormat='dict'):
		self._headers = headers
		self._sourceData = sourceData

		self._root = TreeItem('Root', None)
		if dataFormat == 'fancy':
			self._root.children = self._recurseFancyData(sourceData)
		else:
			self._root.children = self._recurseDict(sourceData)

		self._root.setParents()

	def _recurseFancyData(self, things):
		ch = []
		for thing in things:
			ch.append(TreeItem(self._headers, thing))
			if 'children' in thing:
				ch[-1].children = self._recurseFancyData(thing['children'])
		return ch

	def _recurseDict(self, things):
		ch = []
		for key, values in things.items():
			if isinstance(values, dict):
				ch.append(TreeItem(self._headers, key))
				ch[-1].children = self._recurseDict(values)
			else:
				ch.append(TreeItem(headers, {'Key': key, 'Value': values}))
		return ch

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
		"""QStyledItemDelegate.paint implementation
		"""
		QStyle = QtGui.QStyle
		option.state &= ~QStyle.State_HasFocus  # never draw focus rect

		options = QtGui.QStyleOptionViewItemV4(option)
		self.initStyleOption(options,index)

		style = QtGui.QApplication.style() if options.widget is None else options.widget.style()

		doc = QtGui.QTextDocument()
		doc.setDocumentMargin(1)
		doc.setHtml(options.text)
		if options.widget is not None:
			doc.setDefaultFont(options.widget.font())
		#  bad long (multiline) strings processing doc.setTextWidth(options.rect.width())

		options.text = ""
		style.drawControl(QtGui.QStyle.CE_ItemViewItem, options, painter);

		ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()

		# Highlighting text if item is selected
		if option.state & QtGui.QStyle.State_Selected:
			ctx.palette.setColor(QtGui.QPalette.Text,
			                     option.palette.color(QtGui.QPalette.Active, QtGui.QPalette.HighlightedText))

		textRect = style.subElementRect(QtGui.QStyle.SE_ItemViewItemText, options)
		painter.save()
		painter.translate(textRect.topLeft())
		"""Original example contained line
			painter.setClipRect(textRect.translated(-textRect.topLeft()))
		but text is drawn clipped with it on kubuntu 12.04
		"""
		doc.documentLayout().draw(painter, ctx)

		painter.restore()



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




def setupView(parent, headers, sourceData, dataFormat='dict'):
	model = Model(parent)
	model.setupData(headers, sourceData, dataFormat)

	view = View(parent)
	view.setModel(model)
	return view


if __name__=='__main__':
	app = QtGui.QApplication([])

	HEADERS1 = ['Name']
	DATA1 = [
	    {'value': 'char',
	     'children': sorted('billy bobby benny'.split(' '))},
	    {'value': 'prop',
	     'children': sorted(('chair table tv bed stuff gardenhose ladder '
	                         'dildo car revolver jekk'.split(' ')))},
	    {'value': 'set',
	    'children': [
	        {'value': 'house',
	         'children': sorted('chair table tv bed stuff'.split(' '))},
	        {'value': 'garden',
	         'children': sorted('gardenhose ladder dildo'.split(' '))},
	        {'value': 'garage',
	         'children': sorted('car revolver jekk'.split(' '))}]}]


	HEADERS2 = ['Name', 'Type', 'Status']
	DATA2 = [
	    {'value': 'char',
	     'children': [
	         {'Name': 'Billy', 'Type': 'Char', 'Status': 'ip'},
	         {'Name': 'Bobby', 'Type': 'Char', 'Status': 'rdy'},
	         {'Name': 'Benny', 'Type': 'Char', 'Status': 'fin'}]
	     },
	    {'value': 'prop',
	     'children': sorted(('chair table tv bed stuff gardenhose ladder '
	                         'dildo car revolver jekk'.split(' ')))},
	    {'value': 'set',
	    'children': [
	        {'Name': 'House', 'Type': 'Set', 'Status': 'ip',
	         'children': sorted('Chair Table Tv Bed Stuff'.split(' '))},

	        {'Name': 'Garden', 'Type': 'Set', 'Status': 'apr',
	         'children': sorted('GardenHose Ladder Bucket'.split(' '))},

	        {'Name': 'Garage', 'Type': 'Set', 'Status': 'fin',
	         'children': sorted('Car Truck Bus Tractor'.split(' '))}]}]


	HEADERS3 = ['step']
	DATA3 = [
		{'value': 'Shot Steps',
		 'children': ('layout', 'block', 'anim', 'light', 'render', 'vfx', 'comp')
		 },
		{'value': 'Asset Steps',
		 'children': ('design', 'model', 'texture', 'shading', 'shapes', 'rig',
		              'skin', 'fur', 'cloth')}]


	view1 = setupView(None, HEADERS1, DATA1, 'fancy')
	view2 = setupView(None, HEADERS2, DATA2, 'fancy')
	view3 = setupView(None, HEADERS3, DATA3, 'fancy')

##    Qg = QtGui
##    palette = view.palette()
##    brush = QtGui.QBrush(QtGui.QColor(1,111,222))
##    #palette.setBrush(Qg.QPalette.Active, Qg.QPalette.Base, brush)
##    #palette.setBrush(Qg.QPalette.Normal, Qg.QPalette.Highlight, brush)
##    palette.setBrush(Qg.QPalette.Normal, Qg.QPalette.Text, brush)
##    view.setPalette(palette)

	view1.show()
	view2.show()
	view3.show()

	headers = ['Key', 'Value']
	import time
	tm = time.time()
	import qshot.programs.dragon.untangle_xml as xml
	data = xml.extract(r"D:\solan2\footage\q004.0\takes\q004-0_s001-0.dgn\q004-0_s001-0_Take_anim-t1\take.xml")
	del(data['xml'])
	tm = round(time.time()-tm, 3)
	import pprint
	print pprint.pformat(data)
	print tm


	view4 = setupView(None, headers, data)
	import qshot.qt.darkscheme as dark
	dark.applyScheme(view4)
	view4.show()

	app.exec_()