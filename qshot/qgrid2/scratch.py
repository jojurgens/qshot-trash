from qshot.qt import QtGui, QtCore, Qt
q = QtGui
from qshot import Path
import qshot.config as QCONFIG
import qshot.icons2 as qicons
from qshot.config_tasks import STATUSES

if 1:
	def controller(self, position):

		# -----------------------------------------------------
		def emit_signal(signal, *args):
			name = str(signal).split(' ')[2]
			try:
				self.__debug(u'emit %s(*%s)' % (name, args))
			except:
				self.__debug(u'emit %s(...)' % name)

			signal.emit(*args)
		# -----------------------------------------------------

		selected = self.getSelected()
		if not selected:
			return
		first = selected[0]

		if first.treeItemx.isGroupingRow:
			# Show default qGrid menu on grouping rows.
			# isGroupingRow is set by model on each TreeItem
			menu = self._setupViewContextMenu(self, '')

		elif first.columnConfig.cellContextMenu:
			# Clicked column has a custom contextmenu. This is set in the column config
			if QCONFIG.debug['reload_menu'] \
			   and first.columnConfig.__module__ == 'qshot.entities.task.page.task_cell':
				qshot.RAISE_HELL('qshot.entities.task.page.task_cell')
				import qshot.entities.task.page.task_cell as cell
				import qshot.entities.task.page.task_menu as task_menu

				task_menu
				code = first.columnConfig.code
				show_task_history = False
				if code=='status':
					class_ = task_menu.TaskStatusMenu
				elif code=='usernames':
					class_ = task_menu.TaskUserMenu
				else:
					class_ = task_menu.TaskSummaryMenu
					show_task_history = True

				menu = class_(self, position, selected,
				              columnConfig = first.columnConfig,
				              show_task_history = show_task_history)
			else:
				menu = first.columnConfig.cellContextMenu(self, position, selected,
				                                          columnConfig=first.columnConfig)

		elif self.classes.get('GridContextMenuX'):
			# Entity type has custom menu class. Note that this is overridden by
			# the cell specific option above (first.columnConfig.cellContextMenu)
			# TODO: clean this up a lot better later
			#if QCONFIG.debug['reload_menu']
			if QCONFIG.debug['reload_menu']:
				entity_type = first.sourcedata.get('entity_type')
				if entity_type=='Shot':
					import qshot.entities.shot.page.shot_menu as module
				elif entity_type=='Asset':
					import qshot.entities.asset.page.asset_menu as module
				elif entity_type=='Project':
					import qshot.entities.project.page.project_menu as module
				else:
					import qshot.gui.menus as module
				menu = module.ViewContextMenu(self, position)
			else:
				menu = self.classes['GridContextMenuX'](self, position)

		if not position:
			globalPosition = QtGui.QCursor.pos()
		else:
			globalPosition = self.viewport().mapToGlobal(position)

		# signals (passed up to parent)
		self.emit_signal(self.showingContextMenu, menu)
		menu.exec_(globalPosition)


def VIEW_spanAll(self):
	model = self.model()
	rowCount = model.rowCount
	INDEXES = []
	ITEMS = []

	def iterChildren(self, parentIndex):
		model = self.model()
		rowCount = model.rowCount(parentIndex)
		for rowNum in range(rowCount):
			#print 'ITER A', rowNum, parentIndex.internalPointer().groupKey, '\t\t',parentIndex.__class__.__name__
			#yield parentIndex
			#continue
##			parentItem = parentIndex.internalPointer()
##			print '  ' * parentItem.groupLevel, ' - ', parentItem.ID

			childIndex = model.index(rowNum, 0, parentIndex)
			childItem = childIndex.internalPointer()
			childCount = childItem.childCount()
##			print '  ' * childItem.groupLevel, ' - ', childItem.ID
			if childCount:
				print 'iter child: ',childItem.groupKey
				for x in iterChildren(self, childIndex):
					try:
						print '  ITER B', x.row(), x.internalPointer().groupKey, '\t\t', x.__class__.__name__
					except:
						print '  ITER C', x.row(), '\t\t', x.__class__.__name__

					#yield x
					self.setFirstColumnSpanned(x.row(), parentIndex, True)
			else:
				print '  ITER D', childIndex.row(), '\t\t', childIndex.__class__.__name__
				yield childIndex
				#self.setFirstColumnSpanned(childIndex.row(), parentIndex, True)

	for g1_rowNum in range(model.rowCount(QtCore.QModelIndex())):

		g1_index = model.index(g1_rowNum, 0)
		item_g1  = g1_index.internalPointer()
		#print '1 ',item_g1.groupKey
		if item_g1.isGroupingRow:
			self.setFirstColumnSpanned(g1_rowNum, QtCore.QModelIndex(), True)
			#self.setFirstColumnSpanned(g1_rowNum, g1_index, True)

			for g2_rowNum in range(model.rowCount(g1_index)):
				g2_index = model.index(g2_rowNum, 0, g1_index)
				item_g2  = g2_index.internalPointer()
				if item_g2.isGroupingRow:
					self.setFirstColumnSpanned(g2_rowNum, g1_index, True)

				for g3_rowNum in range(model.rowCount(g2_index)):
					g3_index = model.index(g3_rowNum, 0, g2_index)
					item_g3  = g3_index.internalPointer()
					if item_g3.isGroupingRow:
						self.setFirstColumnSpanned(g3_rowNum, g2_index, True)



class GroupingMenuButton(QtGui.QPushButton):
	signal_value_changed = QtCore.pyqtSignal(object)

	def __init__(self, parent, view, currentValue='             '):
		super(GroupingMenuButton, self).__init__(parent)
		self.setLayoutDirection(Qt.LeftToRight)

		from menus import GroupingMenu
		self._menu = GroupingMenu(self, view.columns(),
		                          view = view,
		                          columnsOnly = True,
		                          addNoneValue = True)
		self.setMenu(self._menu)
		self._menu.sig_setGrouping_emitColumn.connect(self.onValueChanged)
		self._menu.sig_setTaskGrouping.connect(
		    lambda step, what: self.onValueChanged('%s/%s'%(step,what)))

##		if currentStatus:
##			if isinstance(currentStatus, basestring):
##				currentStatus = cnft.STATUSES[currentStatus]
##			self._menu.setChecked(currentStatus)
##			self.setText(currentStatus.name)

	def onValueChanged(self, column):
		if not column:
			self.setText('')
		else:
			self.setText(column.nicename)
			self.signal_value_changed.emit(column.code)

	def getValue(self):
		return self._menu.getValue()

	def setValue(self, status):
		return self._menu.setChecked(status)


def injectRow(controller, rowData):
	"""Very hacky solution for inserting a row. Will be improved and changed a lot"""
	import datetime as dt
	displayData = controller.DATA
	if not displayData:
		# qgrid.DisplayData hasnt been instanced yet
		controller.load([])
		displayData = controller.DATA
	#row = displayData.setRowData(len(displayData.rows), rowData)
	displayData.sourceData.append(rowData)
	displayData.rows.append(row) # fixme 2018
	assert controller.sourceData()[-1] == rowData

	model = controller.MODEL
	grouping = controller.savedSettings.grouping()
	model.clear()
	model.setupModelData()
	if controller.gridGrouping():
		controller.setGroupingNEW(grouping)

from delegates.delegates_base import TIMING
import time
DRAW_COLUMN_NAME = False
DRAW_DEBUG_BOX = False

def treeViewPaintEvent(self, event, TreeView):
	if self.CONTROLLER.grouping():
		super(TreeView, self).paintEvent(event)
		return
	view = self
	header = self.header()
	scrollOffset = self.horizontalScrollBar().value()
	visibleColumns = [(x.num, x.code) for x in self.CONTROLLER.COLUMNS.getVisible()]

	super(TreeView, self).paintEvent(event)

	tm = time.time()
	painter = QtGui.QPainter()
	painter.begin(self.viewport())

	evrect = event.rect()
	vprect = self.viewport().rect()
	x,y,width,height = vprect.x(), vprect.y(), vprect.width(), vprect.height()

	if DRAW_COLUMN_NAME:
		painter.setPen(self._paintEventTest['yellowPen'])

	lines = []
	for num, code in visibleColumns:
		offset_x = header.sectionViewportPosition(num) + scrollOffset
		lines.append(QtCore.QLine(x+offset_x-1, y, x+offset_x-1, height))
		if DRAW_COLUMN_NAME:
			painter.drawText(x+offset_x+2, y, 100, 20,
				             Qt.AlignLeft | Qt.AlignTop,
				             code)

	painter.setPen(self._paintEventTest['greyPen'])
	painter.drawLines(lines)
	if TIMING:
		TIMING['view.paintEvent'][0] +=  1
		TIMING['view.paintEvent'][1] +=  time.time()-tm

	if DRAW_DEBUG_BOX:
		if not DRAW_COLUMN_NAME:
			painter.setPen(self._paintEventTest['yellowPen'])
		debugBoxRect = QtCore.QRect(vprect.x()-scrollOffset,
		                            vprect.y()+20,
		                            130, 70)
		painter.fillRect(debugBoxRect, self._paintEventTest['color'])

		text = ('paintEvent: %i calls'
		        '\n%s sec'
		        '\nvrect: %s %s %s %s'
		        '\nscrollOffset: %s')% (TIMING['view.paintEvent'][0] + 1,
		                                round(TIMING['view.paintEvent'][1], 4),
		                                debugBoxRect.x(),debugBoxRect.y(),debugBoxRect.width(),debugBoxRect.height(),
		                                scrollOffset)
		painter.drawText(debugBoxRect,
			             Qt.AlignRight | Qt.AlignTop,
			             text)


import qshot._timing
def treeViewPaintDebug(self, event, TreeView):
	view = self
	header = self.header()
	scrollOffset = self.horizontalScrollBar().value()
	visibleColumns = [(x.num, x.code) for x in self.CONTROLLER.COLUMNS.getVisible()]

	super(TreeView, self).paintEvent(event)

	tm = time.time()
	painter = QtGui.QPainter()
	painter.begin(self.viewport())

	vprect = self.viewport().rect()
	x,y,width,height = vprect.x(), vprect.y(), vprect.width(), vprect.height()

	painter.setPen(self._paintEventTest['yellowPen'])
	painter.setFont(self._paintEventTest['courier'])

	boxWidth = 450
	boxHeight = 590
	debugBoxRect = QtCore.QRect(vprect.x() + (width-boxWidth-10) - scrollOffset,
                                vprect.y() + 20 + (height-boxHeight-10),
                                boxWidth, boxHeight)
	painter.fillRect(debugBoxRect, self._paintEventTest['color'])

	if TIMING['view.paintEvent'][0] % 10 == 0:
		data = qshot._timing.printTiming2016(None, False)
		text = """
		qgrid data:
		{qgrid_data}
		delegates colors:
		{delegates_colors}
		delegates colors:
		{delegates_timing}""".format(**data)
		self._paintEventTest['text'] = text

	painter.drawText(debugBoxRect,
                     Qt.AlignRight | Qt.AlignTop,
                     self._paintEventTest['text'])

	TIMING['view.paintEvent'][0] +=  1
	TIMING['view.paintEvent'][1] +=  time.time()-tm