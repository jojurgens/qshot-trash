from qshot.qt import QtGui, QtCore, Qt
q = QtGui
from qshot import Path
import qshot.config as QCONFIG
import qshot.icons2 as qicons
from qshot.config_tasks import STATUSES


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