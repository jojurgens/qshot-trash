import time
import sys, os
import qshot
from qshot import Path
import qshot.qt
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.projexui
import qshot.config.tasks.status as cnf_status
import projexui.widgets.xtreewidget.xtreewidget as xtree
from qshot.loggers import register_logger, get_logname
import qshot.gui.widgets.projectmenu as projectmenu
from qshot.qt.widgets.lineEdit import ClearableLineEdit
import qshot.lib.debug as qsdebug

CACHE = Path(Path(__file__).parent, '_cache/pickle_%s_%s.pcl')
def WITH(x):
	return True


class FolderBrowseWidget(QtGui.QWidget):
	def __init__(self, parent, APPX, standalone=True):
		#assert parent is not None
		super(FolderBrowseWidget, self).__init__(parent)
		#self._widget = QtGui.QWidget(self)
		#self.appx = qshot.core.connect_to_app2(self, APPX, 'FolderBrowseWidget')
		if standalone:
			self.bootstrap(APPX)
		self.build()

	def bootstrap(self, APPX):
		self._app_id_refactor = APPX.__id__ # damnit
		self.project = APPX.set_project(set_default=True)

		import qshot.gui.main_config as main_config
		self.config_global = main_config.GuiConfig(self, APPX) # bootstrap

		self.appx = qshot.core.connect_to_app2(self, APPX, 'FolderBrowseWidget')
		APPX.window = self

	def build(self):
		self.projectButton = projectmenu.ProjectMenuButton(self)
		if WITH(self.projectButton):
			if self.appx.project:
				self.projectButton.setProject(self.appx.project)
				self.projectButton.setText(self.appx.project.get('name', self.appx.project['code']))
				self.projectButton.changed.connect(lambda prj: self.appx.set_project(prj))


		self.folderList = SearchListWidget(self, self.appx)
		if WITH(self.folderList):
			projectname = self.appx.project.get('code')
			if projectname:
				self.folderList.load(self.appx.project.get('code'))
			#self.folderList.itemClicked.connect(lambda *x: self._onAssetListClicked(self.folderList, *x))
		#self._log.debug('_buildSidebar done')
		mainLayout = QtGui.QVBoxLayout(self)

		if WITH(mainLayout):
			self.setLayout(mainLayout)
			mainLayout.addWidget(self.projectButton)
			mainLayout.addWidget(self.folderList)
			mainLayout.setContentsMargins(0,0,0,0)
			mainLayout.setSpacing(0)

		if 1:#self.appx._gui_settings['sidebar_show_debug_buttons']:
			debugButtons = QtGui.QHBoxLayout()
			if WITH(debugButtons):
				wingButton = qsdebug.build_reload_button(self)
				reloadButton = qsdebug.build_wing_button(self)
				debugButtons.addWidget(wingButton)
				debugButtons.addWidget(reloadButton)
				debugButtons.addItem(QtGui.QSpacerItem(1, 1,
				                                       QtGui.QSizePolicy.Expanding,
				                                       QtGui.QSizePolicy.Minimum))
				mainLayout.insertLayout(0, debugButtons)

##		if self.appx._gui_settings['sidebar_show_workspace_combo']:
##			self._contextComboWidget = QtGui.QWidget(self)
##			if WITH(self._contextComboWidget):
##				lay = QtGui.QHBoxLayout(self._contextComboWidget)
##				lab = QtGui.QLabel('Work Context')
##
##				combo = QtGui.QComboBox(self)
##				for label in ['Asset','Animate','Light','Comp']:
##					combo.addItem(label)
##				lay.addWidget(lab)
##				lay.addWidget(combo)
##				self._contextComboWidget.setContentsMargins(0,0,5,5)
##				lay.setContentsMargins(0,0,0,0)
##				mainLayout.addWidget(self._contextComboWidget)

		self.setContentsMargins(10,5,5,0)
		self.setFixedWidth(270)


class SearchListWidget(QtGui.QWidget):
	itemClicked = QtCore.Signal(object, int)
	entitySelectionChanged = QtCore.Signal(list)

	def __init__(self, parent, APPX):
		super(SearchListWidget, self).__init__(parent)
		self.appx = qshot.core.connect_to_app2(self, APPX, 'SearchListWidget')
		self.setContentsMargins(0,0,0,0)
		lay = QtGui.QVBoxLayout(self)
		from qshot.qt.widgets.lineEdit import ClearableLineEdit

		self.searchLine = ClearableLineEdit(self)
		self.searchLine.setPlaceholderText('Filter Items')

		widget = AssetTocWidget(self, APPX)
		isinstance(widget, xtree.XTreeWidget)
		header = QtGui.QTreeWidgetItem(['',"Name"])
		widget.setHeaderItem(header)

		widget.setColumnWidth(0, 40)
		widget.setMouseTracking(True)
		widget._hoverHack = True
		widget.setHoverMode(xtree.XTreeWidget.HoverMode.HoverItems)
		widget.setHoverBackground(QtGui.QBrush(QtGui.QColor('darkgreen')))
		widget.setFilteredColumns([1])
		widget.itemClicked.connect(lambda *x: self.itemClicked.emit(*x))
		widget.entitySelectionChanged.connect(lambda x: self.entitySelectionChanged.emit(x))
		widget.entitySelectionChanged.connect(lambda x: self.onSelectionChanged(x))
		self.listWidget = widget

		self.searchLine.textChanged.connect(self._onTextChanged)
		lay.addWidget(self.searchLine)
		lay.addWidget(self.listWidget)

	def _onTextChanged(self, text):
		text = text.split(',')
		text = ', '.join(x.strip() for x in text)
		self.listWidget.filterItems(text, filterColumnsHack=[0])

	def load(self, *args, **kwargs):
		self.listWidget.load(*args, **kwargs)

	def saveSettings(self, qsettings=None):
		if qsettings is not None:
			self.listWidget.saveSettings(qsettings)


	def onSelectionChanged(self, *x):
		self



def recurse_folders(widget, level, rootItem, entries):
	if ':files' in entries:
		return
		for f in entries[':files']:
			try:
				fname = Path(f['path']).name
			except:
				fname = f.text
			fileItem = QtGui.QTreeWidgetItem(rootItem, [fname])
			#fileItem.setData(0, 0, {'type': 'asset_category', 'data': f})
	else:
		widget
		foldernames = sorted([x for x in entries.keys()])
		for fname in foldernames:
			print level, fname
			stupidHack = tuple(fname.tokens)
			folderItem = QtGui.QTreeWidgetItem(rootItem)
			folderItem.setData(0, Qt.DisplayRole, unicode(fname))
			folderItem.setData(1, Qt.EditRole, stupidHack)

			#folderItem.setData(1, Qt.DisplayRole, unicode(fname))
			#folderItem.setData(2, Qt.DisplayRole, unicode(fname))

			#folderItem.setData(0, Qt.DisplayRole, unicode(fname))
			#folderItem.setData(0, Qt.EditRole, stupidHack)
##			folderItem.setData(level-1, Qt.EditRole, stupidHack)
##			folderItem.setData(level-1, Qt.EditRole, stupidHack)
##			folderItem.setData(level, Qt.EditRole, stupidHack)
			widget.setFirstItemColumnSpanned(folderItem, True)

			fname.children = entries[fname]
			fname.isfolder = True
			widget.lazyAssModelHack[stupidHack] = fname
			recurse_folders(widget, level+1, folderItem, entries[fname])


class AssetTocWidget(xtree.XTreeWidget):
	_log = register_logger(get_logname(__file__)+'.AssetTocWidget')
	entitySelectionChanged = QtCore.Signal(list)

	def __init__(self, parent, APPX):
		super(AssetTocWidget, self).__init__(parent)
		self.appx = qshot.core.connect_to_app2(self, APPX, 'AssetTocWidget')
		self._log.info('')
		self = self
		header = QtGui.QTreeWidgetItem(['',"Name"])
		self.setHeaderItem(header)
		#self.header().setResizeMode(1, QtGui.QHeaderView.Stretch)
		#self.header().hide()

		self.setColumnCount(10)
		for i in range(10):
			self.setColumnWidth(i, 7)
			self.setItemDelegateForColumn(i, QCustomDelegate(self))

		self.setMouseTracking(True)
		self._hoverHack = True
		self.setHoverMode(xtree.XTreeWidget.HoverMode.HoverRows)
		#self.setHoverBackground
		self.setHoverBackground(QtGui.QBrush(QtGui.QColor('darkgreen')))
		#if self.appx._gui_settings['multi_select']:
		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
		#self.setStyleSheet("QTreeWidget::item:hover{background-color:#999966;}")

		self.setItemDelegateForColumn(1, QCustomDelegate(self))

	def load(self, projectname):
		self._log.info("AssetTocWidget.load('%s')" % projectname)

		# hackety hock - we set task/asset id on each item, then we'll use
		# these two dicts to get hold of actual entity data
		self.lazyAssModelHack = {}

		self.projectname = projectname
		widget = self
		widget.clear()
		""" remote

		assets_sorted = fetch_the_shit_this_should_be_merged(projectname)
		if not assets_sorted:
			return []
		"""
		hierarchy = fetch_the_shit_this_should_be_merged(projectname)

		for k in sorted(hierarchy.keys()):
			if k==' Unknown':
				continue
			folderItem = QtGui.QTreeWidgetItem(widget, [k])
			widget.setFirstItemColumnSpanned(folderItem, True)
			recurse_folders(self, 1, folderItem, hierarchy[k])

##			#assets = assets_sorted[asstype]
##			#typeItem.setData(0, 0, {'type': 'asset_category', 'data': asstype})
##			#	assetItem.setData(1, Qt.DisplayRole, ass['code'])
##			#	assetItem.setData(1, Qt.EditRole, ass)
##			if 0:
##				for ass in entries[':files']:
##					stupidHack = ('Asset',ass['id'],ass['code'])
##					assetItem = QtGui.QTreeWidgetItem(typeItem)
##					#assetItem.setData(0, Qt.DisplayRole, "Qt.DisplayRole")
##					#assetItem.setData(0, Qt.EditRole,    "Qt.EditRole")
##
##					assetItem.setData(1, Qt.DisplayRole, ass['code'])
##					assetItem.setData(1, Qt.EditRole, stupidHack)
##					self.lazyAssModelHack[stupidHack] = ass
##				#assetItem.setData(0, 0, {'type': 'Asset', 'data': ass})
### task submenu disabled for now
####				for task in ass['_tasks']:
####					#name = '%s-%i (%s/%s)' % (task['code'], task['id'],task['usernames'],task['status'])
####					#name = task['step'].capitalize()
####					key = ('Task',task['id'])
####					self.lazyAssModelHack[key] = task
####
####					taskItem = QtGui.QTreeWidgetItem(assetItem)
####					taskItem.setData(1, Qt.DisplayRole, task['step'].capitalize())
####					taskItem.setData(1, Qt.EditRole, key)

		#widget.expandToDepth(0)
		return hierarchy

	def selectionChanged(self, *selection):
		super(AssetTocWidget, self).selectionChanged(*selection)
		items = self.selectedItems()
		entities = []
		for it in items: # it = items[0]
			key = it.data(1, QtCore.Qt.EditRole)
			if qshot.qt._PYSIDE:
				# PySide/PyQt incmpatibility - tuple is cast to list
				key = tuple(key)
			if key:
				entities.append(self.lazyAssModelHack[key])

		#print 'onSelectionChanged', len(items), entities
		self.entitySelectionChanged.emit(entities)
		super(AssetTocWidget, self).selectionChanged(*selection)


class QCustomDelegate (QtGui.QItemDelegate):
	def __init__(self, parent):
		assert parent is not None
		super(QCustomDelegate, self).__init__(parent)
		self.status_icons = dict((x.code, x.icon.QPixmap)
		                         for x in cnf_status.get_statuses('Asset',''))
		self.asset_icon = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot\icons\shotgun\entities\icon_Asset.png")

	def paint (self, painter, option, index):
		option.state &= ~QtGui.QStyle.State_HasFocus # Avoid selection border
		super(QCustomDelegate, self).paint(painter, option, index)


		m = index.model()

		column = index.column()
		rect = option.rect
		x,y = rect.x(), rect.y()
##		if column == 0:
##			pass
##			#data = m.data(index, QtCore.Qt.EditRole)
##		elif column == 1:
		key = index.model().data(index, QtCore.Qt.EditRole)
		if qshot.qt._PYSIDE:
			# PySide/PyQt incmpatibility - tuple is cast to list
			key = tuple(key)

			data = self.parent().lazyAssModelHack[key]
##			# Set status icon on each asset representing the status each asset has.
##			# Todo: Maybe support showing task/step specific icons
##			if data['entity_type'] == 'Asset':
##				status_icon = None
##				if data['status']:
##					status_icon = self.status_icons.get(data['status'].lower())
##				if not status_icon:
##					status_icon = self.status_icons['wtg']
##
##				painter.drawPixmap(x, y, status_icon)      # asset icon
##				painter.drawText(x+20, y+12, data['code']) # text
##
##				# paint just asset icon on left, status  icon on right
####				painter.drawPixmap(x, y, self.asset_icon) # asset icon
####				painter.drawPixmap(rect.width(), y, status_icon) # status icon
####				painter.drawText(x+20, y+12, data['code']) # text
##			else:
##				try:
##					pixmap = data['step_icon'].QPixmap
##				except:
##					data['step_icon'].QPixmap
##
##				# paint the step icon
##				painter.drawPixmap(x+16, y, pixmap)
			if 1:
				# paint the step text
				painter.drawText(x, y+10, data.text)

##				# paint the status icon (to the right)
##				offset = 100
##				if data['status_icon']:
##					painter.drawPixmap(x+offset, y, data['status_icon'].QPixmap)

USE_CACHE = True
CACHE_FILE = r'c:\qvisten_pipeline\qshot-dev\qshot\qt\projexui\_cache\gallery_folders_%s.pcl'
def fetch_the_shit_this_should_be_merged(projectname):
	# caching assets, used when developing gui
	if USE_CACHE:
		cache = Path(CACHE_FILE % projectname)
		try:
			hierch = cache.read(pickle=True)
			return hierch
		except:
			pass

	from qshot.api.gallery import folder_hierarchy
	hierch = folder_hierarchy([['projectname','is',projectname]], False)

	if USE_CACHE is not False:
		if not isinstance(projectname, basestring):
			projectname = projectname['code']
		cache = Path(CACHE_FILE % projectname, 'w')
		cache.write(hierch, pickle=True)
	return hierch
##
##	# add pixmaps to task entity data (hackety splot)
##	for typ, assets in assets_sorted.items():
##		for ass in assets:
##			for task in ass._tasks:
##				# move this to task entity
##
##				task['step_icon'] = cnf_tasks.get_step_icon(task['step'])
##				try:
##					task['step_icon'].QPixmap
##				except:
##					task['step_icon']
##
##				name, icon, weight = cnf_tasks.get_status_name_icon_weight(task['status'])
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
####				assetdata['tasks'] = cnf_tasks.sort_tasks_by_step(assetdata['tasks'])
####				assets[i] = assetdata
####
##	for assets1 in assets_sorted.values():
##		for ass in assets1:
##			for task in ass['tasks']:
##				task['step_icon'] = cnf_tasks.get_step_icon(task['step'])
##				try:
##					task['step_icon'].QPixmap
##				except:
##					task['step_icon']
##
##				name, icon, weight = cnf_tasks.get_status_name_icon_weight(task['status'])
##				task['status_icon'] = icon
##	return assets_sorted

if __name__=='__main__':
	PROJECT = {'code': 'sabeltann', 'name':'sabeltann', 'id':1003}
	import qshot.core
##	class App(qshot.core.application.Application):
##		__id__ = ('qshot','sldklkdlsk')
##		__name__= 'GalleryBrowser'
##		project = PROJECT
##		_gui_settings = {'sidebar_show_debug_buttons': True}
	qapp = QtGui.QApplication([])
	APPX = qshot.core.Application(id_2018=[qshot.__id2__,'Demo/GalleryBrowser'])
	widget = FolderBrowseWidget(None, APPX)
	widget.resize(600, 800)
	widget.folderList.load(PROJECT)
	APPX.gui.apply_dark_scheme()

##	def onClicked(item, colnum):
##		print item.text(colnum)
##		print item.data(0, 0)
##	widget.itemClicked.connect(onClicked)

	from qshot.qt.darkscheme import applyScheme
	applyScheme(widget)
	widget.show()
	qapp.exec_()
