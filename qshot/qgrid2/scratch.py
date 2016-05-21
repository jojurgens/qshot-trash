from qshot.qt import QtGui, QtCore, Qt
q = QtGui
from qshot import Path
import qshot.config as QCONFIG
import qshot.icons2 as qicons
from qshot.config_tasks import STATUSES
DRAW_FILMSTRIP_DATA = False
if 1:
	def controller(self, position):

		# -----------------------------------------------------
		def emit_signal(signal, *args):
			name = str(signal).split(' ')[2]
			try:
				self.__signal(u'emit %s(*%s)' % (name, args))
			except:
				self.__signal(u'emit %s(...)' % name)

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
##				class_ = first.columnConfig.cellContextMenu
##				import qshot.entities.task.page.task_menu as task_menu
##				if QCONFIG.debug['reload_task_contextMenu']:
##					reload(task_menu)
##				menu = task_menu.TaskSummaryMenu(self, position, selected,
##				                                 columnConfig=first.columnConfig)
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
				reload(module)
				menu = module.ViewContextMenu(self, position)
			else:
				menu = self.classes['GridContextMenuX'](self, position)

		if not position:
			globalPosition = QtGui.QCursor.pos()
		else:
			globalPosition = self.viewport().mapToGlobal(position)

		# signals (passed up to parent)
		self.emit_signal(self.showingContextMenu, menu)

##		# signalsexecuted from view
##		if hasattr(menu, 'sig_emitDoubleClicked'):
##			menu.sig_emitDoubleClicked.connect(self.onDoubleClicked)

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


class GroupingDialog(q.QDialog):
	def __init__(self, parent, view):
		super(GroupingDialog, self).__init__(parent)
		self.mainLayout = q.QVBoxLayout(self)
		self.setLayout(self.mainLayout)
		self.view = view
		self.build()

	def build(self):
		for x in ('svik', 'pikk', 'fitte'):
			#row = q.QWidget()
			lay = q.QHBoxLayout()
			butt = GroupingMenuButton(self, self.view)
			butt.signal_value_changed
			butt.setMinimumWidth(90)
			lay.addWidget(butt)

			actionGroup = q.QButtonGroup(self)
			sortAZ = q.QPushButton('A-Z')
			sortAZ.setCheckable(True)
			sortAZ.setChecked(True)
			#sortAZ.setEnabled(False)
			#sortAZ.setAutoExclusive(True)
			actionGroup.addButton(sortAZ)
			lay.addWidget(sortAZ)

			sortZA = q.QPushButton('Z-A')
			sortZA.setCheckable(True)
			sortZA.setAutoExclusive(True)
			actionGroup.addButton(sortZA)
			lay.addWidget(sortZA)

			for b in (sortAZ,sortZA):
				b.setStyleSheet("""
QPushButton {
	padding: 5px;
	font-weight: bold;
    background: transparent;
    color: rgb(200,200,200);
    border: solid 1px #20538D;
    border-radius: 4px;
 }
QPushButton::hover {
    background: rgb(73,73,73);
	color: white;
 }
QPushButton::checked {
    background: rgb(90,90,90);
	color: white;
 }
QPushButton::disabled {
    background:  transparent;
	color:  rgb(88,88,88);
 }
QPushButton::checked:disabled {
    background:  rgb(40,40,40);
	color:  rgb(88,88,88);
 }""")

			self.mainLayout.addLayout(lay)


def injectRow(controller, rowData):
	"""Very hacky solution for inserting a row. Will be improved and changed a lot"""
	import datetime as dt
	displayData = controller.DATA
	if not displayData:
		# qgrid.DisplayData hasnt been instanced yet
		controller.load([])
		displayData = controller.DATA
	row = displayData.setRowData(len(displayData.rows), rowData)
	displayData.sourceData.append(rowData)
	displayData.rows.append(row)
	assert controller.sourceData()[-1] == rowData

	model = controller.MODEL
	grouping = controller._grouping
	model.clear()
	model.setupModelData()
	if grouping:
		controller.setGroupingNEW(grouping)
		
if __name__=='__main__':
	#from model import _demo
	#_demo()
	app = QtGui.QApplication([])
	widget = GroupingDialog(None)
	widget.show()
	app.exec_()
