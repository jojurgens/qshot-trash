from __future__ import absolute_import
import os
import qshot.core
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qtwidgets as qtw
import qshot.qt.widgets.stateful2 as stateful2
from qshot import loggers

from .. import settings
from ..load_publishevents import load_publishevents
from ..projectfile import projectfile_page as projectfile_page
from ..projectfile import projectfile_toolbar as prf_toolbar
from . import grouped_view

_RIGHTPANEL_TABS = True

if qshot.TYPE_CHECKING:
	from ..application import QloadGuiApp


class GroupedViewWidget(QtGui.QWidget):
	def __init__(self, parent, app):
		super(GroupedViewWidget, self).__init__(parent)
		self.app = qshot.core.connect_app(self, app, 'GroupedViewWidget')
		self._firstShown = False
		self.mainLayout = QtGui.QVBoxLayout(self)
		self.setLayout(self.mainLayout)

		self.splitter = stateful2.StatefulSplitter(
			self, self.app, 'qload/mainSplitter',
			stretchFactor = [(0,1),(1,0)], initialSize = (None, 30)
		)

		w = self.groupedView = grouped_view.GroupedListView(None)

		w._default_item_delegate = grouped_view.GroupedListViewItemDelegate(w)
		model = grouped_view.GroupedViewModel(w)
		w.setModel(model)

		self.toolBar = prf_toolbar.ToolBar(self)

		self.mainLayout.addWidget(self.toolBar)
		self.mainLayout.addWidget(self.splitter)
		self.splitter.addWidget(w)

		from . import publishevents_panel2

		self.publishEvents = publishevents_panel2.PublishEventList(self, app)

		if _RIGHTPANEL_TABS:
			# Add right side panel containing Snapshot history
			self.rightTabPanel = stateful2.StatefulTabWidget(
			    self, self.app, 'QLOAD/RIGHTpANEL', parentSplitter=None
			)
			self.rightTabPanel.addTab(self.publishEvents, 'Snapshots')
			self.rightTabPanel.setTabPosition(QtGui.QTabWidget.East)
			self.splitter.addWidget(self.rightTabPanel)
			self.splitManager = stateful2.SplitterManager(
			    self, self.splitter, self.rightTabPanel, collapsed=False
			)
		else:
			self.splitter.addWidget(self.publishEvents)

		self.contextLabel = qtw.EllideLabel(self)
		self.contextLabel.setText('Context:')
		self.contextLabel.setMaximumHeight(20)
		self.contextLabel.setStyleSheet('color:grey')
		self.mainLayout.addWidget(self.contextLabel)
		self.contextLabel.setVisible(qshot.DEBUGMODE)

	def showEvent(self, event):
		super(GroupedViewWidget, self).showEvent(event)
		if getattr(self, '_firstShown', None) is False:
			# Splitter east tabWidget has already been collapsed, but doing
			# this on show helps getting margins correct
			self.splitter.setSizes([self.width() - 20, 20])
			del self._firstShown


if settings.MAINPANEL_TYPE == 'stack':
	_mainWidgetBase = QtGui.QStackedWidget

elif settings.MAINPANEL_TYPE == 'split':

	class _mainWidgetBase(QtGui.QSplitter):
		def currentIndex(self):
			return 0

else:
	_mainWidgetBase = QtGui.QTabWidget


class MainWidget(_mainWidgetBase):
	_log = loggers.getLogger(__name__+'.MainWidget')
	itemDoubleClicked = QtCore.Signal(object) # entities
	slectionChanged = QtCore.Signal(list) # entities
	filtersChanged = QtCore.Signal()

	def __init__(self, parent, app):
		# type: (QtGui.QWidget, QloadGuiApp)
		super(MainWidget, self).__init__(parent)
		self.app = qshot.core.connect_to_app2(self, app) # type: QloadGuiApp

		# Old QGrid widget. This may crash with PySide2 - so dangerous too use.
		#if settings.DEPR_OLD:
		#	self.fileList = _OldGuiPlaceholder(self)
		#else:
		if settings.MAINPANEL_QGRID:
			self.fileList = projectfile_page.Page(
			    self, self.app,
			    objectName2018 = 'fileList',
			    project = self.app.project,
			    gridConfig = {
			        'enableDragXXX': 1,
			        'acceptDropXXX': 123,
			        },
			)
			self.fileList.buildPage()
			app._connect_child(self.fileList)
			self.fileList.widget.signal_command.connect(app._qload_execute_command)
			self.fileList.pageGrid.signal_doubleClick.connect(self.onDoubleClick)
			self.fileList.pageGrid.signal_afterGridSelectionChanged.connect(
				lambda slection: self.onSelectionChanged(slection))
##			self.fileList.toolBar.filtersChanged.connect(self.filtersChanged)

		# -------------------------------------------------------------------------
		self.groupedViewWidget = GroupedViewWidget(self, self.app)
		self.groupedView = self.groupedViewWidget.groupedView

		self.app._connect_child(self.groupedView)
		self.groupedView.SIGNAL_COMMAND.connect(app._qload_execute_command)

		# -------------------------------------------------------------------------
		if settings.MAINPANEL_EXPLORER:
			self.explorer = MyFunkyExplorerWidget(
			    self, app, name_filters=[], show_all=True
			)

		if settings.MAINPANEL_QGRID:
			crashyWidget = QtGui.QWidget(self)
			lay = QtGui.QVBoxLayout()
			crashyWidget.setLayout(lay)
			lab = QtGui.QLabel('Debug only - stay away. This tab may crash Maya!')
			lab.setStyleSheet('color:yellow')
			lab.setFixedHeight(20)
			lay.addWidget(lab)
			lay.addWidget(self.fileList.widget)

		if settings.MAINPANEL_TYPE=='tabs':
			self.addTab(
			    self.groupedViewWidget,
			    ' New Gui ' if settings.MAINPANEL_QGRID else 'Things'
			)
			if settings.MAINPANEL_EXPLORER:
				self.addTab(self.explorer, 'Files')
			if settings.MAINPANEL_QGRID:
				self.addTab(self.explorer, 'Files')
				self.addTab(crashyWidget, ' Old Gui ')
		elif settings.MAINPANEL_TYPE=='split':
			self.addWidget(self.groupedViewWidget)
			self.addWidget(self.explorer)
		else:
			self.addWidget(self.groupedViewWidget)

		# -------------------------------------------------------------------------

		# Bloody Maya2020 nightmare here
		def ITEMS_SELECTED(x):
			self._log.debug(
			    'groupedView.ITEMS_SELECTED > MainWidget.onSelectionChanged'
			)
			self.onSelectionChanged(x)

		def ITEM_DOUBLECLICK(x):
			self._log.debug('groupedView.ITEM_DOUBLECLICK > MainWidget.onDoubleClick')
			self.onDoubleClick(x)

		def SIGNAL_COMMAND(x):
			self._log.debug('SIGNAL_COMMAND')

		self.groupedView.ITEMS_SELECTED.connect(ITEMS_SELECTED)
		self.groupedView.ITEM_DOUBLECLICK.connect(ITEM_DOUBLECLICK)
		self.groupedView.SIGNAL_COMMAND.connect(SIGNAL_COMMAND)
##		self.groupedViewWidget.toolBar.filtersChanged.connect(self.filtersChanged)

	def setProject(self, project):
		#self.groupedViewWidget.toolBar.stepCombo._populateStepCombo('Asset', project)
		#if settings.MAINPANEL_QGRID:
		#	self.fileList.toolBar.stepCombo.populate('Asset', project)
		self.clear()

	def slectedFiles(self):
		if not settings.MAINPANEL_QGRID or self.currentIndex()==0:
			return self.groupedView.slected()
		else:
			return self.fileList.selectedEntities()

	def loadShit_DoLoadHoHey(self, files, grouping=''):
		self.groupedView.pageLoadFiles(files, grouping)
		if settings.MAINPANEL_QGRID:
			self.fileList.pageGrid._loadGrid(files)

	def clear(self):
		self.groupedView.pageLoadFiles([])
		if settings.MAINPANEL_QGRID:
			self.fileList.clear()
		self.groupedViewWidget.publishEvents.clear()

	def window(self):
		return self.parent().parent() # huh?

	def panelVisible(self, name):
		if self.currentIndex()==0:
			return True
		else:
			return False
		#return self.window().panelVisible(name)

	def getTab(self, name):
		if self.currentIndex()==0:
			if name=='publishEvents':
				return self.groupedViewWidget.publishEvents
		else:
			return self.window().getTab(name)

	def onSelectionChanged(self, rows):
		if self.currentIndex()==0:
			self.slectionChanged.emit(rows)
		else:
			self.slectionChanged.emit(rows['selectedRowsData'])

		if self.panelVisible('publishEvents'):
			self.loadPublishEvents(rows)

	def loadPublishEvents(self, rows):
		snapshotPanel = self.getTab('publishEvents')
		if snapshotPanel is None:
			return

		"""
		# fucking mess:
		#  getting {'page': <qload...Page>, 'selectedRowsData': [AssetVariant]} OR just list of assetvars
		try:
			rows['selectedRowsData']
			selectedData = rows['selectedRowsData']
		except:
			selectedData = rows
		##if self.currentIndex()==1:
		##	selectedData = rows['selectedRowsData']
		##selectedData = rows['selectedRowsData']
		"""
		if self.currentIndex()==1:
			rows = rows['selectedRowsData']

		if rows:
			publishEvents = load_publishevents(rows[0])

			if self.currentIndex()==0:
				self.groupedViewWidget.publishEvents.load(publishEvents)
			else:
				snapshotPanel.clear()
				snapshotPanel.content.pageGrid.LOADER.fillGrid(
					publishEvents,
					emit_selection_changed=True,
					caller='_onFileListClicked_old/load snapshots'
				)
		else:
			snapshotPanel.clear() # not sure which method to use where - fix later

	def onDoubleClick(self, *args):
		if self.currentIndex()==0:
			self.itemDoubleClicked.emit(args[0])
		else:
			index = args[1]
			item = index.internalPointer()
			data = item.sourceData
			self.itemDoubleClicked.emit(data)

from  qshot.filesys.paths import path_from_entity
from qshot.gui.explorer import asset_explorer
#from  qshot.filesys.paths import path_from_entity

class MyFunkyExplorerWidget(asset_explorer.AssetExplorerWidget):
	def __init__(self,
				 parent=None, # type: QtGui.QWidget
				 app=None, # type: QloadGuiApp
				 name_filters=['*.py', '*.pyw'],
				 show_all=False, show_cd_only=None, show_icontext=True):
		super(MyFunkyExplorerWidget, self).__init__(parent)
		app.subscribe(
		    self, ['current_variations', 'current_entities', 'steps', 'variations']
		)
		self._entity = None
		self._step = None
		self._variant = None

	def propsChanged(self, props):
		# variants = props['current_variations']['selectedRowData']
		# if props['current_variations']['selectedRowData']
		entity = props['current_entities'][0] if props['current_entities'] else None
		step = props['steps'][0] if props['steps'] else None
		variant = (
		    props['current_variations'][0] if props['current_variations'] else None
		)
		if variant:
			step = variant['step']
		#variants = [v for v in props['variations'] if v['ste']
		#entity = (
		#	props['current_entities'][0] if props['current_entities'] else None
		#)
		if (self._entity, self._step, self._variant) != (entity, step, variant):
			path = path_from_entity(entity=entity, step=step, variation=variant)
			path += '/default/dev'
			if path.exists():
				self.treewidget.chdir(path)
			else:
				i = 0
				while True:
					if '/' in path:
						path = path.parent
						if path.exists():
							# Show folder missing message...
							self.treewidget.chdir(path)
							break
					i += 1
					if i > 20:
						break
