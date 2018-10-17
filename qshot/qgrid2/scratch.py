from qshot.qt import QtGui, QtCore, Qt
q = QtGui
from qshot import Path
import qshot.config as QCONFIG
import qshot.icons2 as qicons
from qshot.config_tasks import STATUSES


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