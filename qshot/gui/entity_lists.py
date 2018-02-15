"""Isnt this exactly the same as QLoad idebar?"""
import time
import sys, os

import qshot
from qshot import Path
from qshot.qt import QtGui,QtCore,Qt
from qshot.qt.projexui.xwidgets import xtreewidget
import qshot.config_tasks as config_tasks
from qshot.config import status as cnf_status
from qshot.loggers import register_logger, get_logname

BETA_3 = qshot.__version__.startswith('3')
CACHE = qshot.ROOT_PACKAGE + '/_cache/pickle_%s_%s.pcl'
USE_CACHE = True
SHOW_TASKS = False

def WITH(x):
	return True


class EntityListWidget(xtreewidget.XTreeWidget):
	_log = register_logger(get_logname(__file__)+'.EntityListWidget')
	def __init__(self, parent):
		super(EntityListWidget, self).__init__(parent)
		self._log.info('')
		self = self
		header = QtGui.QTreeWidgetItem(['',"Name"])
		self.setHeaderItem(header)
		self.header().setResizeMode(1, QtGui.QHeaderView.Stretch)
		#self.header().hide()

		# hackety hock - we set task/asset id on each item, then will use
		# these two dicts to get hold of actual entity data
		self.lazyAssModelHack = {}

		self.setColumnWidth(0, 35 if SHOW_TASKS else 30)
		self.setMouseTracking(True)
		self._hoverHack = True
		self.setHoverMode(xtreewidget.XTreeWidget.HoverMode.HoverRows)
		#self.setHoverBackground
		self.setHoverBackground(QtGui.QBrush(QtGui.QColor('darkgreen')))
		#self.setStyleSheet("QTreeWidget::item:hover{background-color:#999966;}")

		self.setItemDelegateForColumn(0, EntityListDelegate(self))
		self.setItemDelegateForColumn(1, EntityListDelegate(self))


	def load(self, entity_type, projectname):
		self._log.info("EntityListWidget.load('%s')" % projectname)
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
				if SHOW_TASKS:
					for task in ass['tasks']:
						#name = '%s-%i (%s/%s)' % (task['code'], task['id'],task['usernames'],task['status'])
						#name = task['step'].capitalize()
						key = ('Task',task['id'])
						self.lazyAssModelHack[key] = task

						taskItem = QtGui.QTreeWidgetItem(assetItem)
						taskItem.setData(1, Qt.DisplayRole, task['step'].capitalize())
						taskItem.setData(1, Qt.EditRole, key)

		widget.expandToDepth(0)
		return assets


class EntityListDelegate (QtGui.QItemDelegate):
	def __init__(self, parent):
		super(EntityListDelegate, self).__init__(parent)
		self.status_icons = dict((x.code, x.icon.QPixmap)
		                         for x in cnf_status.get_statuses('Asset',''))
		self.asset_icon = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot\icons\shotgun\entities\icon_Asset.png")

	def paint (self, painter, option, index):
		option.state &= ~QtGui.QStyle.State_HasFocus # Avoid selection border
		super(EntityListDelegate, self).paint(painter, option, index)

		m = index.model()

		column = index.column()
		rect = option.rect
		x,y = rect.x(), rect.y()
		if column == 0:
			pass
			#data = m.data(index, QtCore.Qt.EditRole)
		elif column == 1:
			key = index.model().data(index, QtCore.Qt.EditRole)
			if qshot._PYSIDE:
				# PySide/PyQt incmpatibility - tuple is cast to list
				key = tuple(key)

			data = self.parent().lazyAssModelHack[key]
			# Set status icon on each asset representing the status each asset has.
			# Todo: Maybe support showing task/step specific icons
			if data['entity_type'] == 'Asset':
				status_icon = None
				if data['status']:
					status_icon = self.status_icons.get(data['status'].lower())
				if not status_icon:
					status_icon = self.status_icons.get('wtg')

				if status_icon:
					painter.drawPixmap(x, y, status_icon)      # asset icon
				painter.drawText(x+20, y+12, data['code']) # text

				# paint just asset icon on left, status  icon on right
##				painter.drawPixmap(x, y, self.asset_icon) # asset icon
##				painter.drawPixmap(rect.width(), y, status_icon) # status icon
##				painter.drawText(x+20, y+12, data['code']) # text
			else:
				try:
					pixmap = data['step_icon'].QPixmap
				except:
					# just paint the step text
					painter.drawText(x+34, y+10, data['step'])
					return

				# paint the step icon
				painter.drawPixmap(x+16, y, pixmap)

				# paint the step text
				painter.drawText(x+34, y+10, data['step'])

				# paint the status icon (to the right)
				offset = 100
				if data['status_icon']:
					painter.drawPixmap(x+offset, y, data['status_icon'].QPixmap)

def fetch_assets_tasks(projectname):
	# caching assets, used when developing gui
	if USE_CACHE:
		cache = Path(CACHE % ('EntityList_Asset',projectname))
		try:
			assets_sorted = cache.read(pickle=True)
			return assets_sorted
		except:
			pass

	import qshot.api.find as find

	tm = tm_total = time.time()
	if BETA_3:
		assets = find('Asset', project=projectname)
	else:
		assets = find.find('Asset', project=projectname, joinedload=['tasks'])
	print 'fetch_assets_tasks: Fetch %i assets: %s sec' % (len(assets), round(time.time()-tm, 3))

	if BETA_3:
		tm = time.time()
		tasks = assets.fetch_tasks()
		##print 'published.sidebar: Fetch %i tasks: %s sec' % (len(tasks), round(time.time()-tm, 3))
		##print 'published.sidebar: Fetched Assets/Tasks in %s sec' % round(time.time()-tm_total, 3)

		assets_sorted = dict((x['type'], []) for x in assets)
		for x in assets:
			assets_sorted[x['type']].append(x)

	if USE_CACHE is not False:
		cache.write(assets_sorted, pickle=True)
	return assets_sorted

# ------------------------------------------------------------------------------

if __name__=='__main__':
	class App:
		project = {'code': 'kutoppen'}
	qapp = QtGui.QApplication([])
	widget = EntityListWidget(-1)
	widget.resize(300, 800)
	widget.load('Sequence', 'kutoppen')
	'odd'

##	def onClicked(item, colnum):
##		print item.text(colnum)
##		print item.data(0, 0)
##	widget.itemClicked.connect(onClicked)

	from qshot.qt.darkscheme import applyScheme
	applyScheme(widget)
	widget.show()
	qapp.exec_()

# fetch_assets_tasks - add pixmaps to task entity data (hackety splot)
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