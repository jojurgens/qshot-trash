import time
import sys, os
import qshot
from qshot.qt import QtGui,QtCore,Qt
import qshot.config_tasks as config_tasks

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
from projexui.widgets.xtreewidget import *

class AssetTocWidget(XTreeWidget):
	def __init__(self, parent):
		super(AssetTocWidget, self).__init__(parent)
		widget = self
		header = QtGui.QTreeWidgetItem(['',"Name"])
		widget.setHeaderItem(header)
		widget.header().setResizeMode(1, QtGui.QHeaderView.Stretch)
		#widget.header().hide()

		widget.setColumnWidth(0, 40)
		widget.setMouseTracking(True)
		widget._hoverHack = True
		widget.setHoverMode(XTreeWidget.HoverMode.HoverItems)
		widget.setHoverBackground(QtGui.QBrush(QtGui.QColor('darkgreen')))

		self.setItemDelegateForColumn(0, QCustomDelegate(self))
		self.setItemDelegateForColumn(1, QCustomDelegate(self))

	def load(self, projectname):
		self.projectname = projectname
		widget = self
		widget.clear()
		assets_sorted = fetch_assets_tasks(projectname)

		for typ, assets in assets_sorted.items():
			typeItem = QtGui.QTreeWidgetItem(widget, [typ])
			#typeItem.setData(0, 0, {'type': 'asset_category', 'data': typ})
			#	assetItem.setData(1, Qt.DisplayRole, ass['code'])
			#	assetItem.setData(1, Qt.EditRole, ass)
			widget.setFirstItemColumnSpanned(typeItem, True)

			for ass in assets:
				assetItem = QtGui.QTreeWidgetItem(typeItem)#, ['', ass['code']])
				assetItem.setData(1, Qt.DisplayRole, ass['code'])
				assetItem.setData(1, Qt.EditRole, ass)
				#assetItem.setData(0, 0, {'type': 'Asset', 'data': ass})
				for task in ass['tasks']:
					#name = '%s-%i (%s/%s)' % (task['code'], task['id'],task['usernames'],task['status'])
					name = task['step'].capitalize()
					#taskItem.setData(1, Qt.DisplayRole, ass['code'])

					taskItem = QtGui.QTreeWidgetItem(assetItem)
					taskItem.setData(1, Qt.EditRole, task)


		widget.expandToDepth(0)
		return assets



class QCustomDelegate (QtGui.QItemDelegate):

	def paint (self, painter, option, index):
		#super(QCustomDelegate, self).paint(painter, option, index)
		m = index.model()
		column = index.column()
		rect = option.rect
		x,y = rect.x(), rect.y()
		if column == 0:
			data = m.data(index, QtCore.Qt.EditRole)
			if data:
				painter.drawPixmap (x, y,
					                QtGui.QPixmap(r"C:\qvisten_pipeline\qshot\icons\fileicons\folders\folder_grey.png"))
				painter.drawText(x+18, y+12, data)
		elif column == 1:
			#text = m.data(index, QtCore.Qt.DisplayRole)
			data = m.data(index, QtCore.Qt.EditRole)
			if data['entity_type'] == 'Asset':
				painter.drawPixmap (x, y,
				                    QtGui.QPixmap(r"C:\qvisten_pipeline\qshot\icons\shotgun\entities\icon_Asset.png"))
				painter.drawText(x+16, y+12, data['code'])
			else:
				painter.drawPixmap(x+16, y, data['step_icon'].QPixmap)
				painter.drawText(x+34, y+10, data['step'])
				#painter.drawPixmap(rect.width()-16, y, data['status_icon'].QPixmap)
				offset = 100 if self.parent().projectname=='knutsen' else 110
				if data['status_icon']:
					painter.drawPixmap(x+offset, y, data['status_icon'].QPixmap)


			#print m.data(m.index(index.row(), 0))

##			data = index.model().data(index, 0)
##			painter.drawPixmap (
##				option.rect.x(),
##				option.rect.y(),
##				QtGui.QPixmap(textQString).scaled(180, 180, QtCore.Qt.KeepAspectRatio))
##		else:
##			QtGui.QItemDelegate.paint(self, painter, option, index)

def fetch_assets_tasks(projectname):
	try:
		from _assets_tasks_2testdata import DATA
		assets_sorted = DATA
	except:
		import qshot.api.find as find
		assets = find('Asset', projectname='just testing')

		tm = tm_total = time.time()
		assets = find('Asset', projectname=projectname)
		assets.execute()
		print 'Fetch %i assets: %s sec' % (len(assets), round(time.time()-tm, 3))
		tm = time.time()
		tasks = assets.fetch_tasks()
		print 'Fetch %i tasks: %s sec' % (len(tasks), round(time.time()-tm, 3))
		print 'Fetched Assets/Tasks in %s sec' % round(time.time()-tm_total, 3)

		assets_sorted = dict((x.type, []) for x in assets)
		for x in assets:
			assets_sorted[x.type].append(x)
		for typ in sorted(assets_sorted):
			assets = sorted(assets_sorted[typ], key=lambda x: x.code.lower())
			assets_sorted[typ] = assets
			asstasks = []
			for i, asset in enumerate(assets):
				assetdata = dict((k,asset[k]) for k in ('id','code','type','entity_type'))
				assetdata['tasks'] = []
				for task in asset.tasks:
					taskdata = dict((k,task[k]) for k in ('id','code','step','status',
										                  'usernames','link_type', 'entity_type'))
					assetdata['tasks'].append(taskdata)
				assetdata['tasks'] = config_tasks.sort_tasks_by_step(assetdata['tasks'])
				assets[i] = assetdata

	for assets1 in assets_sorted.values():
		for ass in assets1:
			for task in ass['tasks']:
				task['step_icon'] = config_tasks.get_step_icon(task['step'])
				name, icon, weight = config_tasks.get_status_name_icon_weight(task['status'])
				task['status_icon'] = icon
	return assets_sorted

if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = AssetTocWidget(None)
	widget.load('odd')
	'odd'

	def onClicked(item, colnum):
		print item.text(colnum)
		print item.data(0, 0)
	widget.itemClicked.connect(onClicked)

	from qshot.qt.darkscheme import applyScheme
	applyScheme(widget)
	widget.show()
	app.exec_()
