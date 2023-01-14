from  __future__ import absolute_import

import qshot.core
from qshot.qt import QtGui, QtCore, QtWebKit, Qt
import qshot.qt.qtwidgets as qtw
import qshot.qt.widgets.stateful2 as stateful2
from qshot import loggers
import qshot.sql.helpers as sqh

from .. import load
from ..projectfile import projectfile_page as projectfile_page
from ..projectfile import projectfile_toolbar as prf_toolbar
from . import grouped_view

_RIGHTPANEL_TABS = True

class GroupedViewWidget(QtGui.QWidget):
	def __init__(self, parent, app):
		super(GroupedViewWidget, self).__init__(parent)
		self.app = qshot.core.connect_app(self, app, 'GroupedViewWidget')
		self._firstShown = False
		self.mainLayout = QtGui.QVBoxLayout(self)
		self.setLayout(self.mainLayout)

		self.splitter = stateful2.StatefulSplitter(self, self.app, 'qload/mainSplitter',
		                                          stretchFactor = [(0,1),(1,0)],
		                                          initialSize = (None, 30))

		#toolBar
		# new ShotGun widget. Hopefully won't crash!
		w = self.groupedView = grouped_view.GroupedListView(None)

		w._default_item_delegate = grouped_view.GroupedListViewItemDelegate(w)
		model = grouped_view.GroupedViewModel(w)
		w.setModel(model)

		self.toolBar = prf_toolbar.GroupedViewToolBar(self)

		self.mainLayout.addWidget(self.toolBar)
		self.mainLayout.addWidget(self.splitter)
		self.splitter.addWidget(w)

		from . import publishevents_panel2
		self.publishEvents = publishevents_panel2.PublishEventList(self, app)

		if _RIGHTPANEL_TABS:
			self.rightTabPanel = stateful2.StatefulTabWidget(self, self.app,
															 'QLOAD/RIGHTpANEL',
															 parentSplitter=None)
			self.rightTabPanel.addTab(self.publishEvents, 'Snapshots')
			self.rightTabPanel.setTabPosition(QtGui.QTabWidget.East)
			self.splitter.addWidget(self.rightTabPanel)
			self.splitManager = stateful2.SplitterManager(self, self.splitter,
														  self.rightTabPanel,
														  collapsed=True)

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
			self.splitter.setSizes([self.width()-20, 20])
			del self._firstShown

DEPR_OLD = False
HIDE_OLD = True
if HIDE_OLD:
	_mainWidgetBase = QtGui.QStackedWidget
else:
	_mainWidgetBase = QtGui.QTabWidget

if DEPR_OLD:
	class _OldGuiPlaceholder(QtGui.QWidget):
		def __init__(self, parent, *x, **xx):
			super(_OldGuiPlaceholder, self).__init__(parent)
			self.widget = self

class MainWidget(_mainWidgetBase):
	_log = loggers.getLogger(__name__+'.MainWidget')
	itemDoubleClicked = QtCore.Signal(object) # entities
	slectionChanged = QtCore.Signal(list) # entities
	filtersChanged = QtCore.Signal()

	def __init__(self, parent, app):
		super(MainWidget, self).__init__(parent)
		self.app = qshot.core.connect_to_app2(self, app, 'MainWidget')

		# Old QGrid widget. This may crash with PySide2 - so dangerous too use.
		if DEPR_OLD:
			self.fileList = _OldGuiPlaceholder(self)
		else:
			self.fileList = projectfile_page.Page(self, self.app,
												  objectName2018 = 'fileList',
												  project = self.app.project,
												  gridConfig = {'enableDragXXX': 1,
																'acceptDropXXX': 123,})
			self.fileList.buildPage()
			app.register_widget('fileList', self.fileList)
			app.connect_signal(self.fileList.widget.signal_command)
			self.fileList.pageGrid.signal_doubleClick.connect(self.onDoubleClick)
			self.fileList.pageGrid.signal_afterGridSelectionChanged.connect(
				lambda slection: self.onSelectionChanged(slection))
			self.fileList.toolBar.filtersChanged.connect(self.filtersChanged)

		# -------------------------------------------------------------------------
		self.groupedViewWidget = GroupedViewWidget(self, self.app)
		self.groupedView = self.groupedViewWidget.groupedView

		self.app.register_widget('groupedView', self.groupedView)
		self.app.connect_signal(self.groupedView.SIGNAL_COMMAND)

		# -------------------------------------------------------------------------
		crashyWidget = QtGui.QWidget(self)
		lay = QtGui.QVBoxLayout()
		crashyWidget.setLayout(lay)
		lab = QtGui.QLabel('Debug only - stay away. This tab may crash Maya!')
		lab.setStyleSheet('color:yellow')
		lab.setFixedHeight(20)
		lay.addWidget(lab)
		lay.addWidget(self.fileList.widget)

		if HIDE_OLD:
			self.addWidget(self.groupedViewWidget)
			self.addWidget(crashyWidget)
		else:
			self.addTab(self.groupedViewWidget, ' New Gui ')
			self.addTab(crashyWidget, ' Old Gui ')

		# -------------------------------------------------------------------------

		# Bloody Maya2020 nightmare here
		def ITEMS_SELECTED(x):
			self._log.debug('groupedView.ITEMS_SELECTED > MainWidget.onSelectionChanged')
			self.onSelectionChanged(x)
		def ITEM_DOUBLECLICK(x):
			self._log.debug('groupedView.ITEM_DOUBLECLICK > MainWidget.onDoubleClick')
			self.onDoubleClick(x)
		def SIGNAL_COMMAND(x):
			self._log.debug('SIGNAL_COMMAND')
		self.groupedView.ITEMS_SELECTED.connect(ITEMS_SELECTED)
		self.groupedView.ITEM_DOUBLECLICK.connect(ITEM_DOUBLECLICK)
		self.groupedView.SIGNAL_COMMAND.connect(SIGNAL_COMMAND)
		self.groupedViewWidget.toolBar.filtersChanged.connect(self.filtersChanged)

	def setProject(self, project):
		self.groupedViewWidget.toolBar.stepCombo._populateStepCombo('Asset', project)
		if not DEPR_OLD:
			self.fileList.toolBar.stepCombo.populate('Asset', project)
		self.clear()

	def slectedFiles(self):
		if DEPR_OLD or self.currentIndex()==0:
			return self.groupedView.slected()
		else:
			return self.fileList.selectedEntities()

	def loadShit(self, entities, context, STEPS2023=None):
		self._log.debug('')
		if not qshot.DEBUGMODE:
			sqh.replace_sessions(caller=__name__+'MainWidget.loadShit') # Reconnect before loading files in qload

		if not isinstance(entities, (list, tuple)):
			raise TypeError('entities should be list')
		if 1:#self.currentIndex()==0:
			if ((entities and entities[0] in ('Favorites', 'Recent', 'References'))
				or getattr(self.window(), '_customSelection', None)):
				files = load.load_custom_filelist(self.app, self.window()._customSelection[0])
			else:
				if STEPS2023:
					filters = {'step': STEPS2023}
				else:
					filters = {}#self.groupedViewWidget.toolBar.getFilters()
				self.fileList._loadArguments_hack = (entities, context) # probably redundant

				# filter hack @9e4901
				# Simplify entity data so that it only contains what is needed.
				# Not really necessary, but makes debugging easier
				data = []
				for ent in entities:
					entry = {}
					data.append(entry)
					for k in ('id','code','type','type','entity_type',
							  'project', 'path_root', 'path_ref'):
						entry[k] = ent.get(k)

				files = load.load_filelist(data, filters)

			self.loadShit_DoLoadHoHey(files)

	def loadShit_DoLoadHoHey(self, files):
		self.groupedView.pageLoadFiles(files)


	def clear(self):
		self.groupedView.pageLoadFiles([])
		if not DEPR_OLD:
			self.fileList.clear()
		self.groupedViewWidget.publishEvents.clear()

	def window(self):
		return self.parent().parent() # huh?

	def panelVisible(self, name):
		if self.currentIndex()==0:
			return True
		else:
			return self.window().panelVisible(name)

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
		if self.currentIndex()==1:
			rows = rows['selectedRowsData']

		if rows:
			publishEvents = load.loadSnapshotList(rows[0], fuckingHackOhMyGod=rows[0]['id'])

			if self.currentIndex()==0:
				self.groupedViewWidget.publishEvents.load(publishEvents)
			else:
				snapshotPanel.clear()
				snapshotPanel.content.pageGrid.LOADER.fillGrid(publishEvents,
															   emit_selection_changed=True,
															   caller='_onFileListClicked_old/load snapshots')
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