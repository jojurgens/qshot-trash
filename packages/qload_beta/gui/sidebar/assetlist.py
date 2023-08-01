from qload import load

import qshot
import qshot.config.tasks
import qshot.config.tasks.status as cnf_status
import qshot.gui.widgets.projectmenu as projectmenu
import qshot.icons2 as qicons
import qshot.qt
import qshot.qt.projexui
import qshot.qt.projexui.widgets.xtreewidget.xtreewidget as xtree
import qshot.qt.qthelpers as qth
from qshot import Path
from qshot import loggers
from qshot.lib.qdebug import widgets as qdebug_widgets
from qshot.qt import QtGui, QtCore, Qt

CACHE = Path(Path(__file__).parent, '_cache/pickle_%s_%s.pcl')
def WITH(x):
	return True

if qshot.TYPE_CHECKING:
	from ...application import QloadGuiApp

class AssetSidebarTab(QtGui.QWidget):
	selectionChanged = QtCore.Signal(list)
	def __init__(self, parent, app):
		super(AssetSidebarTab, self).__init__(parent)
		self.buildSidebar()
		self.assetList.entitySelectionChanged.connect(self.selectionChanged)
		self.setContentsMargins(0,0,0,0)

	def buildSidebar(self): # qload sidebar
		app = qshot.get_app(self)
		project = app.project
		self.projectButton = projectmenu.ProjectMenuButton(self)
		if project:
			self.projectButton.setProject(project['code'])
			self.projectButton.setText(project.get('name', project['code']))
		self.projectButton.changed.connect(lambda project: app.set_project(project))

		self.assetList = SearchListWidget(self, app)

		# Don't load assetlist here - we need to set project explicitely anyway
		# after gui has been loaded #if project: #
		##self.assetList.load(project['code'])
		mainLayout = QtGui.QVBoxLayout(self)

		if WITH(mainLayout):
			self.setLayout(mainLayout)
			mainLayout.addWidget(self.projectButton)
			mainLayout.addWidget(self.assetList)
			mainLayout.setContentsMargins(0,0,0,0)
			mainLayout.setSpacing(0)

		if app._gui_settings['sidebar_show_debug_buttons']:
			debugButtons = QtGui.QHBoxLayout()
			if WITH(debugButtons):
				wingButton = qdebug_widgets.makeWingButton(self)
				reloadButton = qdebug_widgets.makeReloadButton(self)
				debugButtons.addWidget(wingButton)
				debugButtons.addWidget(reloadButton)
				debugButtons.addItem(QtGui.QSpacerItem(1, 1,
				                                       QtGui.QSizePolicy.Expanding,
				                                       QtGui.QSizePolicy.Minimum))
				mainLayout.insertLayout(0, debugButtons)

		if app._gui_settings.get('sidebar_show_workspace_combo'):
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
				mainLayout.addWidget(self._contextComboWidget)

		self.setContentsMargins(10,5,5,0)
		self.setFixedWidth(250)

	def setProject(self, project):
		self.populate(project['code'])

	def populate(self, projectname):
		self.assetList.load(projectname)

class SearchListWidget(QtGui.QWidget):
	itemClicked = QtCore.Signal(object, int)
	entitySelectionChanged = QtCore.Signal(list)
	_log = loggers.getLogger(__name__+'.SideBar')

	def __init__(self, parent, APPX):
		super(SearchListWidget, self).__init__(parent)
		self.appx = qshot.core.connect_to_app2(self, APPX, 'SearchListWidget')
		self.setContentsMargins(0,0,0,0)
		lay = QtGui.QVBoxLayout(self)
		from qshot.qt.widgets.lineEdit import ClearableLineEdit

		self.searchLine = ClearableLineEdit(self)
		self.searchLine.setPlaceholderText('Filter Items')

		widget = AssetTocWidget(self, self.appx)
		isinstance(widget, xtree.XTreeWidget)

		##widget.setSelectionMode(QtGui.QAbstractItemView.SingleSelection);
		##widget.setDragEnabled(True);
		##widget.viewport().setAcceptDrops(True)
		##widget.setDropIndicatorShown(True);
		##widget.setDragDropMode(QtGui.QAbstractItemView.InternalMove);

		header = QtGui.QTreeWidgetItem(['',"Name"])
		widget.setHeaderItem(header)

		widget.setColumnWidth(0, 40)
		widget.setMouseTracking(True)
		widget._hoverHack = True
		widget.setHoverMode(xtree.XTreeWidget.HoverMode.HoverItems)
		widget.setHoverBackground(QtGui.QBrush(QtGui.QColor('darkgreen')))
		widget.setFilteredColumns([1])
		widget.itemClicked.connect(lambda *x: self.itemClicked.emit(*x))
##		widget.entitySelectionChanged.connect(lambda x: self.onSelectionChanged))
		widget.entitySelectionChanged.connect(lambda x: self.onSelectionChanged(x))
		self.listWidget = widget

		self.searchLine.textChanged.connect(self._onTextChanged)
		lay.addWidget(self.searchLine)
		lay.addWidget(self.listWidget)

	def onSelectionChanged(self, entities):
		app = qshot.get_app(self) # type: QloadGuiApp
		app._asset_selection_changed(entities)

	def _onTextChanged(self, text):
		self._log.nag(text)
		text = text.split(',')
		text = ', '.join(x.strip() for x in text)
		self._log.nag('_onTextChanged > listWidget.filterItems')
		self.listWidget.filterItems(text, filterColumnsHack=[0])

	def load(self, *args, **kwargs):
		self._log.nag('')
		self.listWidget.load(*args, **kwargs)

	def saveSettings(self, qsettings=None):
		self._log.nag('')
		if qsettings is not None:
			self.listWidget.saveSettings(qsettings)

	def clear(self):
		self.listWidget.clear()
	clearForm = clear


class AssetTocMenu(QtGui.QMenu):
	requestReload = QtCore.Signal()
	_runClickTest = QtCore.Signal(bool)

	def __init__(self, parent):
		super(AssetTocMenu, self).__init__(parent)
		qth.makeAction(self,'Reload', self.requestReload)
		qth.makeAction(self,'Run ClickTest (visible)', lambda: self._runClickTest.emit(True))
		qth.makeAction(self,'Run ClickTest (all)', lambda: self._runClickTest.emit(False))


class AssetTocWidget(xtree.XTreeWidget):
	entitySelectionChanged = QtCore.Signal(list)
	_log = loggers.getLogger(__name__+'.AssetTocWidget')

	def __init__(self, parent, APPX):
		super(AssetTocWidget, self).__init__(parent)
		self.appx = qshot.core.connect_to_app2(self, APPX, 'AssetTocWidget')
		self._log.info('')
		self = self
		headerItem = QtGui.QTreeWidgetItem(['',"Name"])
		self.setHeaderItem(headerItem)
		try:
			self.header().setResizeMode(1, QtGui.QHeaderView.Stretch)
		except AttributeError:
			warnings.warn(str(self.header()) + ' - setResizeMode')

		self.header().hide()

		self.setColumnWidth(0, 30)
		self.setMouseTracking(True)
		self._hoverHack = True
		self.setHoverMode(xtree.XTreeWidget.HoverMode.HoverRows)
		self.setHoverBackground(QtGui.QBrush(QtGui.QColor('darkgreen')))
		if self.appx._gui_settings['multi_select']:
			self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)

		self.setItemDelegateForColumn(0, QCustomDelegate(self))
		self.setItemDelegateForColumn(1, QCustomDelegate(self))

		self.setContextMenuPolicy(Qt.CustomContextMenu)
		self.customContextMenuRequested.connect(self.contextMenu)
		self._contextMenu = AssetTocMenu(self)
		self._contextMenu.requestReload.connect(self.reload)
		self._contextMenu._runClickTest.connect(self._runClickTest)

	def reload(self):
		self._log.nag('')
		self.load(self.projectname)

	def load(self, projectname):
		self._log.info("AssetTocWidget.load('%s')" % projectname)
		return load.load_assetlist(self, projectname,
								   show_quicklinks = self.appx._gui_settings.get('show_quicklinks', True))

	def selectionChanged(self, *selection):
		self._log.debug('')
		items = self.selectedItems()
		entities = []
		for it in items: # it = items[0]
			key = it.data(1, QtCore.Qt.EditRole)
			if key in ('Favorites', 'Recent', 'References'):
				self.entitySelectionChanged.emit([key])
				return
			if not key:
				continue
			if qshot.qt._PYSIDE:
				# PySide/PyQt incompatibility - tuple is cast to list
				key = tuple(key)

			entities.append(self.lazyAssModelHack[key])

		self.entitySelectionChanged.emit(entities)
		super(AssetTocWidget, self).selectionChanged(*selection)

	def contextMenu(self, position):
		self._log.debug('')
		globalPosition = self.viewport().mapToGlobal(position)
		self._contextMenu.exec_(globalPosition)

	def _runClickTest(self, visibleOnly=True):
		import qshot.gui._qt_tests as qt_tests
		qt_tests.clickXlistWidgetTest(self, visibleOnly)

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
		if column == 0:
			pass
			#data = m.data(index, QtCore.Qt.EditRole)
		elif column == 1:
			key = index.model().data(index, QtCore.Qt.EditRole)
			if qshot.qt._PYSIDE:
				# PySide/PyQt incompatibility - tuple is cast to list
				key = tuple(key)

			if key in ('Favorites','Recent','References','Sequences'):
				#painter.drawText(x+5, y+10, key)
				return
			# QLOAD_SHOTS
			if key in self.parent().lazyAssModelHack:
				data = self.parent().lazyAssModelHack[key]
				# Set status icon on each asset representing the status each asset has.
				# Todo: Maybe support showing task/step specific icons
				if key[0] == 'Asset':
					status_icon = None
					if data['status']:
						status_icon = self.status_icons.get(data['status'].lower())
					if not status_icon:
						status_icon = self.status_icons['wtg']

					painter.drawPixmap(x, y, status_icon)      # asset icon
					painter.drawText(x+20, y+12, data['code']) # text
				elif key[0] == 'Shot':
					painter.drawPixmap(x+12, y, qicons.shotgun.Shot.QPixmap)
					painter.drawText(x+27, y+10, data['code'])
				elif key[0] == 'Sequence':
					painter.drawText(x+23, y+10, data['code'])
				else:
					try:
						pixmap = data['step_icon'].QPixmap
					except:
						data['step_icon'].QPixmap

					# paint the step icon
					painter.drawPixmap(x+16, y, pixmap)

					# paint the step text
					painter.drawText(x+34, y+10, data['step'])

					# paint the status icon (to the right)
					offset = 100
					if data['status_icon']:
						painter.drawPixmap(x+offset, y, data['status_icon'].QPixmap)

	def sizeHint(self, options, index):
		hint =  super(QCustomDelegate, self).sizeHint(options, index)
		key = index.model().data(index, QtCore.Qt.EditRole)
		if key in ('Favorites','Recent','References','Sequences'):
			return QtCore.QSize(hint.width(), 20)
		return hint

def demo(parent=None, app=None):
	if app is None:
		# FixMe: Make this not depend on having an app
		from qshot.core import DemoApplication
		class App(DemoApplication):
			id_2018 = (qshot.__id2__, 'AssetSideBarDemo')
			#project = {'code': 'kardemommeby', 'id': 1008}
			_gui_settings = {'multi_select': True,
							 'sidebar_show_debug_buttons': qshot.DEBUGMODE,
							 'sidebar_show_workspace_combo': False}
			def set_project(self, project):
				self.window.assetList.load(project['code'])

	if QtGui.QApplication.instance():
		qapp = None
	else:
		qapp = QtGui.QApplication([])

	app = App()
	app.gui.apply_dark_scheme()

	app.window = SideBar(None, app)
	app.set_project({'code': 'kardemommeby', 'id': 1008})

	app.window.resize(400, 800)
	app.window.show()
	if qapp:
		qapp.exec_()
	else:
		return app


if __name__=='__main__':
	demo()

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
