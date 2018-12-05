import time
import sys, os
import qshot
from qshot.qt import QtGui,QtCore,Qt

import inspect
import __init__
##IMPORTS = []
##
##def _track_imports():
##  import __builtin__
##  original_import_builtin = __builtin__.__import__
##  def newimp(name, *x):
##    tm = time.time()
##    caller = inspect.currentframe().f_back
##    imported = original_import_builtin(name, *x)
##    IMPORTS.append([time.time()-tm, name, caller.f_globals.get('__name__')])
##    #print round(time.time()-tm, 3), name, caller.f_globals.get('__name__')
##    return imported
##
##  __builtin__.__import__ = newimp
##
##if __name__=='__main__':
##  _track_imports()
##
##  import projex.sorting
##  import projex.enum
##  import projex.text
##
##  import projexui.resources
##  import projexui.xexporter
##  ##from projexui.widgets.xpopupwidget import XPopupWidget
##  import projexui.xpainter
##  from projexui.widgets.xtreewidget import *
##
##  for import_time, name, caller in sorted(IMPORTS):
##    print round(import_time, 3), name, caller



tm = time.time()
import projexui.widgets.xtreewidget.xtreewidget as xtree
XTreeWidget         = xtree.XTreeWidget
XTreeWidgetItem     = xtree.XTreeWidgetItem
XTreeWidgetDelegate = xtree.XTreeWidgetDelegate

def assetList(parent, projectname, cached=False):

	widget = xtree.XTreeWidget(parent)
	#isinstance(widget, XTreeWidget)
	#widget.se
	header = QtGui.QTreeWidgetItem(['',"Name"])
	widget.setHeaderItem(header)
	#widget.header().hide()

	widget.setColumnWidth(0, 40)
	widget.setMouseTracking(True)
	widget._hoverHack = True
	widget.setHoverMode(xtree.XTreeWidget.HoverMode.HoverItems)
	widget.setHoverBackground(QtGui.QBrush(QtGui.QColor('darkgreen')))
	widget.setFilteredColumns([1])


	loadAssetList(widget, projectname, cached)
	#root = QtGui.QTreeWidgetItem(widget, ["root"])
	return widget

def loadAssetList(widget, project, cached=False):
	import qshot.sql.helpers as sqh
	from qshot import Path
	cachefile = Path(Path(__file__).parent, '_cache/assets_%s.pickle' % project)

	widget.clear()
	if cached and cachefile.exists():
		data = cachefile.read(pickle=True)
		project, assets = data['project'],data['assets']
	else:
		# Use APP.select or something
		#
		if isinstance(project, basestring):
			WHERE = "code='%s'" % project
		else:
			WHERE = "id='%s'" % project
		project = sqh.execute(("SELECT id, code, name, path_root FROM Project WHERE retired=0"
			                  " AND %s")  % WHERE)
		project = project[0]
		project.update({
		    'ID': {'type': 'Project',
		           'id': project['id'],
		           'code':project['code'],'name':project['name']},
		    'hello': 'djdoehdo',
		    'entity_type': 'Project'})

		assets = sqh.execute(("SELECT id, code, type FROM Asset WHERE retired=0"
			                  " AND project_id='%s'"
			                  " AND type != 'Char subasset'")  % project['id'])
		if cached:
			cachefile.write({'project':project, 'assets': assets}, pickle=True)

	assetlist = {}
	for x in assets:
		typ = x['type'].capitalize()
		x['entity_type'] = 'Asset'
		x['project'] = project
		x['projectname'] = project['code']
		x['project_id'] = project['id']
		x['hello'] = 'edokeojkd'
		assetlist.setdefault(typ, [])
		assetlist[typ].append(x)

	for typ in sorted(assetlist):
		assets = sorted(assetlist[typ], key=lambda x: x['code'].lower())
		typItem = QtGui.QTreeWidgetItem(widget, [typ])
		widget.setFirstItemColumnSpanned(typItem, True)
		for ass in assets:
			item = QtGui.QTreeWidgetItem(typItem, ['', ass['code']])
			item.setData(0, 0, ass)

	widget.expandToDepth(1)
	return project, assets


class SearchListWidget(QtGui.QWidget):
	def __init__(self, parent):
		super(SearchListWidget, self).__init__(parent)
		lay = QtGui.QVBoxLayout(self)
		from qshot.qt.widgets.lineEdit import ClearableLineEdit

		self.searchLine = ClearableLineEdit(self)
		self.searchLine.setPlaceholderText('Filter Items')

		widget = xtree.XTreeWidget(self)
		#isinstance(widget, XTreeWidget)
		#widget.se
		header = QtGui.QTreeWidgetItem(['',"Name"])
		widget.setHeaderItem(header)
		#widget.header().hide()

		widget.setColumnWidth(0, 40)
		widget.setMouseTracking(True)
		widget._hoverHack = True
		widget.setHoverMode(xtree.XTreeWidget.HoverMode.HoverItems)
		widget.setHoverBackground(QtGui.QBrush(QtGui.QColor('darkgreen')))
		widget.setFilteredColumns([1])
		self.listWidget = widget

		self.searchLine.textChanged.connect(self.listWidget.filterItems)
		lay.addWidget(self.searchLine)
		lay.addWidget(self.listWidget)

	def load(self, *args, **kwargs):
		self.listWidget.load(*args, **kwargs)


if __name__=='__main__':
	app = QtGui.QApplication([])
	#from projexui.widgets.xtreewidget.xtreewidget import _demo
	# print round(time.time()-tm, 3)
	widget = SearchListWidget(None)
	loadAssetList(widget.listWidget, 'elias')

	def onClicked(item, colnum):
		print item.text(colnum)
		print item.data(0, 0)
	widget.listWidget.itemClicked.connect(onClicked)

	from qshot.qt.darkscheme import applyScheme
	applyScheme(widget)
	widget.show()
	app.exec_()
