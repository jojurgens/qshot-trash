import time
import sys, os
import qshot
from qshot.qt import QtGui,QtCore,Qt
import qshot.config_tasks as config_tasks
from qshot.loggers import register_logger, get_logname

from qshot.qt.projexui.xwidgets import xtreewidget

##IMPORTS = []
##import inspect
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
def WITH(x):
	return True


tm = time.time()

import qshot.gui.widgets.projectmenu as projectmenu

class SideBar(QtGui.QWidget):
	def __init__(self, parent, MEGA):
		super(SideBar, self).__init__(parent)
		#self._widget = QtGui.QWidget(self)
		self.APP = MEGA
		self.build()

	def build(self):
		self.projectButton = projectmenu.ProjectMenuButton(self)
		if WITH(self.projectButton):
			if self.APP.project:
				self.projectButton.setProject(self.APP.project['code'])
				self.projectButton.setText(self.APP.project.get('name', self.APP.project['code']))
				self.projectButton.changed.connect(lambda prj: self.APP.set_project(prj))

		self._contextComboWidget = QtGui.QWidget(self)
		if WITH(self._contextComboWidget):
			lay = QtGui.QHBoxLayout(self._contextComboWidget)
			lab = QtGui.QLabel('Work Context')

			combo = QtGui.QComboBox(self)
			for label in ['Asset','Animate','Light','Comp']:
				combo.addItem(label)
			lay.addWidget(lab)
			lay.addWidget(combo)
			self._contextComboWidget.setContentsMargins(0,0,5,5)
			lay.setContentsMargins(0,0,0,0)


		self.assetList = AssetTocWidget(self)
		if WITH(self.assetList):
			projectname = self.APP.project.get('code')
			if projectname:
				self.assetList.load(self.APP.project.get('code'))
			self.assetList.itemClicked.connect(lambda *x: self._onAssetListClicked(self.assetList, *x))
		#self._log.debug('_buildSidebar done')

		layout = QtGui.QVBoxLayout(self)
		if WITH(layout):
			self.setLayout(layout)
			layout.addWidget(self.projectButton)
			layout.addWidget(self._contextComboWidget)
			layout.addWidget(self.assetList)
			layout.setContentsMargins(0,0,0,0)
		self.setContentsMargins(10,0,5,0)
		self.setFixedWidth(180)


class AssetTocWidget(xtreewidget.XTreeWidget):
	_log = register_logger(get_logname(__file__)+'.AssetTocWidget')
	def __init__(self, parent):
		super(AssetTocWidget, self).__init__(parent)
		self._log.info('')
		self = self
		header = QtGui.QTreeWidgetItem(['',"Name"])
		self.setHeaderItem(header)
		self.header().setResizeMode(1, QtGui.QHeaderView.Stretch)
		self.header().hide()

		# hackety hock - we set task/asset id on each item, then will use
		# these two dicts to get hold of actual entity data
		self.lazyAssModelHack = {}

		self.setColumnWidth(0, 40)
		self.setMouseTracking(True)
		self._hoverHack = True
		self.setHoverMode(xtreewidget.XTreeWidget.HoverMode.HoverRows)
		#self.setHoverBackground
		self.setHoverBackground(QtGui.QBrush(QtGui.QColor('darkgreen')))
		#self.setStyleSheet("QTreeWidget::item:hover{background-color:#999966;}")

		self.setItemDelegateForColumn(0, QCustomDelegate(self))
		self.setItemDelegateForColumn(1, QCustomDelegate(self))

	def load(self, projectname):
		self._log.info("AssetTocWidget.load('%s')" % projectname)
		self.projectname = projectname
		widget = self
		widget.clear()
		assets_sorted = fetch_assets_tasks(projectname)
		if not assets_sorted:
			return []

		for typ, assets in assets_sorted.items():
			typeItem = QtGui.QTreeWidgetItem(widget, [typ])
			#typeItem.setData(0, 0, {'type': 'asset_category', 'data': typ})
			#	assetItem.setData(1, Qt.DisplayRole, ass['code'])
			#	assetItem.setData(1, Qt.EditRole, ass)
			widget.setFirstItemColumnSpanned(typeItem, True)

			for ass in assets:
				assetItem = QtGui.QTreeWidgetItem(typeItem)#, ['', ass['code']])
				assetItem.setData(1, Qt.DisplayRole, ass['code'])
				key = ('Asset',ass['id'])
				assetItem.setData(1, Qt.EditRole, key)

				self.lazyAssModelHack[key] = ass
				#assetItem.setData(0, 0, {'type': 'Asset', 'data': ass})
# task submenu disabled for now
##				for task in ass['_tasks']:
##					#name = '%s-%i (%s/%s)' % (task['code'], task['id'],task['usernames'],task['status'])
##					#name = task['step'].capitalize()
##					key = ('Task',task['id'])
##					self.lazyAssModelHack[key] = task
##
##					taskItem = QtGui.QTreeWidgetItem(assetItem)
##					taskItem.setData(1, Qt.DisplayRole, task['step'].capitalize())
##					taskItem.setData(1, Qt.EditRole, key)

		widget.expandToDepth(0)
		return assets



class QCustomDelegate (QtGui.QItemDelegate):

	def paint (self, painter, option, index):
		# Avoid ugly stipled selection border
		option.state &= ~QtGui.QStyle.State_HasFocus
		super(QCustomDelegate, self).paint(painter, option, index)

		m = index.model()
##		lazyAssModelHack = self.parent().lazyAssModelHack

		column = index.column()
		rect = option.rect
		x,y = rect.x(), rect.y()
		if column == 0:
			pass
			#data = m.data(index, QtCore.Qt.EditRole)
		elif column == 1:
			key = index.model().data(index, QtCore.Qt.EditRole)
			if QtGui.PYSIDE:
				# Strange bug - tuple is transformed to list
				key = tuple(key)

			data = self.parent().lazyAssModelHack[key]
			if data['entity_type'] == 'Asset':
				painter.drawPixmap (x, y,
				                    QtGui.QPixmap(r"C:\qvisten_pipeline\qshot\icons\shotgun\entities\icon_Asset.png"))
				painter.drawText(x+16, y+12, data['code'])
			else:
				try:
					pixmap = data['step_icon'].QPixmap
				except:
					data['step_icon'].QPixmap
##				except:
##					# wtf, error in Maya, fix later
##					pixmap = data['step_icon'] = QtGui.QPixmap(data['step_icon'])
				# paint the step icon
				painter.drawPixmap(x+16, y, pixmap)

				# paint the step text
				painter.drawText(x+34, y+10, data['step'])

				# paint the status icon (to the right)
				offset = 100
				if data['status_icon']:
					painter.drawPixmap(x+offset, y, data['status_icon'].QPixmap)

USE_CACHE = False
def fetch_assets_tasks(projectname):
	from qshot import Path
	import qshot.api.find as find
	# caching assets, used when developing gui
	if USE_CACHE:
		cache = Path(r'c:\qvisten_pipeline\qshot-dev\qshot\qt\projexui\assets_pickle_%s.pcl' % projectname)
		#assets_sorted = cache.read(pickle=True)
		try:
			if not USE_CACHE:
				raise Exception('USE_CACHE')
			assets_sorted = cache.read(pickle=True)
			return assets_sorted
		except:
			pass

	tm = tm_total = time.time()
	assets = find('Asset', project=projectname,
                  query_name='fetch_assets_tasks')
	assets.execute()
	##print 'published.sidebar: Fetch %i assets: %s sec' % (len(assets), round(time.time()-tm, 3))
	tm = time.time()
	tasks = assets.fetch_tasks()
	##print 'published.sidebar: Fetch %i tasks: %s sec' % (len(tasks), round(time.time()-tm, 3))
	##print 'published.sidebar: Fetched Assets/Tasks in %s sec' % round(time.time()-tm_total, 3)

	assets_sorted = dict((x.type, []) for x in assets)
	for x in assets:
		assets_sorted[x.type].append(x)

	if USE_CACHE:
		cache.write(assets_sorted, pickle=True)
	return assets_sorted
##
##	# add pixmaps to task entity data (hackety splot)
##	for typ, assets in assets_sorted.items():
##		for ass in assets:
##			for task in ass._tasks:
##				# move this to task entity
##
##				task['step_icon'] = config_tasks.get_step_icon(task['step'])
##				try:
##					task['step_icon'].QPixmap
##				except:
##					task['step_icon']
##
##				name, icon, weight = config_tasks.get_status_name_icon_weight(task['status'])
##				task['status_icon'] = icon
##
####		# Use dicts with only main data, instead of complete entities
####		#
####		for typ in sorted(assets_sorted):
####			assets = sorted(assets_sorted[typ], key=lambda x: x.code.lower())
####			assets_sorted[typ] = assets
####			asstasks = []
####			for i, asset in enumerate(assets):
####				assetdata = dict((k,asset[k]) for k in ('id','code','type','entity_type', 'project'))
####				assetdata['tasks'] = []
####				for task in asset.tasks:
####					taskdata = dict((k,task[k]) for k in ('id','code','step','status',
####										                  'usernames','link_type', 'entity_type'))
####					assetdata['tasks'].append(taskdata)
####				assetdata['tasks'] = config_tasks.sort_tasks_by_step(assetdata['tasks'])
####				assets[i] = assetdata
####
##	for assets1 in assets_sorted.values():
##		for ass in assets1:
##			for task in ass['tasks']:
##				task['step_icon'] = config_tasks.get_step_icon(task['step'])
##				try:
##					task['step_icon'].QPixmap
##				except:
##					task['step_icon']
##
##				name, icon, weight = config_tasks.get_status_name_icon_weight(task['status'])
##				task['status_icon'] = icon
##	return assets_sorted

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	widget = SideBar(None)
	widget._assetList.load('odd')
	'odd'

##	def onClicked(item, colnum):
##		print item.text(colnum)
##		print item.data(0, 0)
##	widget.itemClicked.connect(onClicked)

	from qshot.qt.darkscheme import applyScheme
	applyScheme(widget)
	widget.show()
	qapp.exec_()
