from qshot.qt import QtGui, QtCore, Qt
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
