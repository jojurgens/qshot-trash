# Some experiments with painting on top of the whole view
from delegates.delegates_base import TIMING
import time
DRAW_COLUMN_NAME = False
DRAW_DEBUG_BOX = 1

def treeViewPaintEvent(self, event, TreeView):
	#if self.CONTROLLER.grouping():
	#	super(TreeView, self).paintEvent(event)
	#	return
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
		painter.setPen(QtGui.QPen(QtGui.QColor('yellow')))

	lines = []
	for num, code in visibleColumns:
		offset_x = header.sectionViewportPosition(num) + scrollOffset
		lines.append(QtCore.QLine(x+offset_x-1, y, x+offset_x-1, height))
		if DRAW_COLUMN_NAME:
			painter.drawText(x+offset_x+2, y, 100, 20,
				             Qt.AlignLeft | Qt.AlignTop,
				             code)

	painter.setPen(QtGui.QPen(QtGui.QColor('grey')))
	painter.drawLines(lines)
	if TIMING:
		TIMING['view.paintEvent'][0] +=  1
		TIMING['view.paintEvent'][1] +=  time.time()-tm

	if DRAW_DEBUG_BOX:
		if not DRAW_COLUMN_NAME:
			painter.setPen(QtGui.QPen(QtGui.QColor('yellow')))
		debugBoxRect = QtCore.QRect(vprect.x()-scrollOffset,
		                            vprect.y()+20,
		                            130, 70)
		painter.fillRect(debugBoxRect, QtGui.QColor('blue'))

		#text = ('paintEvent: %i calls'
		#        '\n%s sec'
		#        '\nvrect: %s %s %s %s'
		#        '\nscrollOffset: %s')% (TIMING['view.paintEvent'][0] + 1,
		#                                round(TIMING['view.paintEvent'][1], 4),
		#                                debugBoxRect.x(),debugBoxRect.y(),debugBoxRect.width(),debugBoxRect.height(),
		#                                scrollOffset)
		painter.drawText(debugBoxRect,
			             Qt.AlignRight | Qt.AlignTop,
			             'blodburger')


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

	painter.setPen(QtGui.QPen(QtGui.QColor('yellow')))
	#painter.setFont(self._paintEventTest['courier'])

	boxWidth = 450
	boxHeight = 590
	debugBoxRect = QtCore.QRectF(vprect.x() + (width-boxWidth-10) - scrollOffset,
                                vprect.y() + 20 + (height-boxHeight-10),
                                boxWidth, boxHeight)
	painter.fillRect(debugBoxRect, QtGui.QColor('brown'))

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