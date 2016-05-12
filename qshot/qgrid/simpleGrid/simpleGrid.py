# -*- coding: utf-8 -*-
"""
https://github.com/laanwj/qfilesizer
"""
from qshot.qt import QtGui, QtCore, Qt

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

	def _setupData(self, headers, sourceData, dataFormat='dict'):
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
				ch.append(TreeItem(self._headers, {'Key': key, 'Value': values}))
		return ch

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
		"""QStyledItemDelegate.paint implementation
		"""
		QStyle = QtGui.QStyle
		option.state &= ~QStyle.State_HasFocus  # never draw focus rect

		options = QtGui.QStyleOptionViewItemV4(option)
		self.initStyleOption(options,index)

		style = QtGui.QApplication.style() if options.widget is None else options.widget.style()

##		painter.save()
##		painter.setBrush(QtGui.QBrush(QtGui.QColor(100, 200, 0, 200)))
##		painter.drawRect(option.rect)
##		painter.restore()

		#painter.save()
		#text = index.data(Qt.DisplayRole) #or ''
		#print index.row(), index.column(), options.text, text
		painter.drawText(option.rect, Qt.AlignLeft, options.text)
		#painter.restore()
		#super(Delegate, self).paint(painter, option, index)


##		super(Delegate, self).paint(painter, option, index)
##
##		doc = QtGui.QTextDocument()
##		doc.setDocumentMargin(1)
##		doc.setHtml(options.text)
##		#if options.widget is not None:
##		#	doc.setDefaultFont(options.widget.font())
##		#  bad long (multiline) strings processing doc.setTextWidth(options.rect.width())
##
##		#options.text = ""
##		style.drawControl(QtGui.QStyle.CE_ItemViewItem, options, painter);
##
##		#ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()
##		ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()
##		#painter.save()
##		#painter.setPen(fontColor.toRgb()) # does this work?
##		painter.translate(option.rect.topLeft())#, option.rect.top());
##		painter.setClipRect(option.rect.translated(-option.rect.topLeft()))
##		#dl = self._doc.documentLayout()
##		self._doc.documentLayout().draw(painter, ctx)
##
##		#painter.restore()

##		# Highlighting text if item is selected
##		if option.state & QtGui.QStyle.State_Selected:
##			ctx.palette.setColor(QtGui.QPalette.Text,
##			                     option.palette.color(QtGui.QPalette.Active, QtGui.QPalette.HighlightedText))
##
##		textRect = style.subElementRect(QtGui.QStyle.SE_ItemViewItemText, options)
##		painter.save()
##		#painter.translate(textRect.topLeft())
##		"""Original example contained line
##			painter.setClipRect(textRect.translated(-textRect.topLeft()))
##		but text is drawn clipped with it on kubuntu 12.04
##		"""
##		doc.documentLayout().draw(painter, ctx)
##
##		painter.restore()


class View(QtGui.QTreeView):
	def __init__(self, parent):
		super(View, self).__init__(parent)
		self.setItemDelegate(Delegate(self))
		self.setSelectionBehavior(QtGui.QAbstractItemView.SelectRows)
		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
		self.setMouseTracking(True)
		self.setAlternatingRowColors(True)
		self.setTextElideMode(Qt.ElideRight)




def setupView(parent, headers, sourceData, dataFormat='dict', dark=True,
              model=Model, view=View):
	model = model(parent)
	model._setupData(headers, sourceData, dataFormat)
	view = view(parent)
	view.setModel(model)
	#if dark:
	#	import qshot.qt.darkscheme as dark
	#	dark.applyScheme(view)
	return view


def _example1():
	headers = ['Name']
	data = [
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
	view = setupView(None, headers, data, 'fancy')
	return view



def _example2():
	headers = ['Name', 'Type', 'Status']
	data = [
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
	view = setupView(None, headers, data, 'fancy')
	return view


def _example3():
	headers = ['step']
	data = [
		{'value': 'Shot Steps',
		 'children': ('layout', 'block', 'anim', 'light', 'render', 'vfx', 'comp')
		 },
		{'value': 'Asset Steps',
		 'children': ('design', 'model', 'texture', 'shading', 'shapes', 'rig',
		              'skin', 'fur', 'cloth')}]
	view = setupView(None, headers, data, 'fancy')
	print 'Im gonna crash now'
	return view

def _example4_dragon(xmlfile):
	headers = ['Key', 'Value']
	import time
	tm = time.time()
	import qshot.programs.dragon.untangle_xml as xml
	data = xml.extract(xmlfile)
	del(data['xml'])
	tm = round(time.time()-tm, 3)
	#import p# print
	# print p# print.pformat(data)
	# print tm

	view = setupView(None, headers, data)
	return view


#def fittefuck():

if __name__=='__main__':
	qapp = QtGui.QApplication([])
##	view4 = _example4_dragon(r"C:\QVISTEN\solan2\shooting\q666-6_s666-6.dgn\q666-6_s666-6_Take_anim2-t1\take.xml")
##	view4.show()
##	qapp.exec_()

	headers = ['Key', 'Value']
	data = {
	    '{project}/editorial/sequences': {
	        '{seq}':{
	            'shots':{
	                '{step}': {'{shot}_step.mov': "{'tiss':'blah blah blah'}"}}}}}
	view = setupView(None, headers, data)
	view.show()


	qapp.exec_()