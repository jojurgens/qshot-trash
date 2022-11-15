from __future__ import print_function
import time
import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.color import Color2
from qshot import loggers
import qshot.qgrid as qgrid
import qshot.icons2 as qicons
import qshot.qgrid.columns as qgrid_columns
import qshot.qgrid.formatters as qgrid_formatters
import qshot.qgrid.delegates as qgrid_delegates
import qshot.gui.columns.icon_columns as icon_columns
from qshot.entities.deadjob.page import STATUS_ROWCOLORS, QUBE_ICONS

from qshot import qgrid


COLORS = {
	'dark': {
		'framecount': Color2([47, 63, 63]),
	}
}
def getColors2019(self, painter, option, index, columnConfig,
				  itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
	args = locals().copy(); args.pop('self')
	colors = COLORS['dark']
	fontColor, backgroundColor = \
		qgrid.delegates.BaseDelegate.getColors2019(self, **args)

	colname = columnConfig.code
	customBgColor = False
	if colname in ('waiting', 'fucked', 'running', 'complete', 'chunks'):
		qshot.RAISE_HELL('old qube colors')
		backgroundColor = colors['framecount']
		qshot.RAISE_HELL('old qube colors')
		customBgColor = True
	elif colname in ('cpu_hours','work_avg'):
		qshot.RAISE_HELL('old qube colors')
		backgroundColor = Color2([78, 69, 92])

		customBgColor = True
	elif colname in ('week', 'timesubmit', 'timestart', 'timecomplete'):
		qshot.RAISE_HELL('old qube colors')
		#backgroundColor = Color2([61, 89, 170])
		backgroundColor = Color2([55, 66, 99])
		customBgColor = True

	itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
	status = rowDataX['status']

	if status in ('deleted', 'ignored'):# and colname=='name':
		fontColor = STATUS_ROWCOLORS['deleted'].qcolor
	elif status and status in STATUS_ROWCOLORS:
		fontColor = STATUS_ROWCOLORS[status].qcolor

	# The original row hover/selected color code is horribly messy.
	# Testing a little i this method to try to clean it up a bit
	HOVER = (option.state & QtGui.QStyle.State_MouseOver)
	if customBgColor:

		# selected row
		hey = 0
		if option.state & QtGui.QStyle.State_Selected:
			if index.row() % 2==0:
				hey = 'A selected hsv(0, 30, 30)'
				backgroundColor = backgroundColor.hsvChange(0, 30, 30)
			else:
				hey = 'B hsv(0, 30, 30)'
				backgroundColor = backgroundColor.hsvChange(0, 30, 20)
			if HOVER:
				hey += ' HOVER hsvChange(0, 20, 10)'
				backgroundColor = backgroundColor.hsvChange(0, 20, 10)
		else:
			if index.row() % 2==0:
				if HOVER:
					hey = 'A hsv(0, 10, -10) HOVER'
					backgroundColor = backgroundColor.hsvChange(0, 10, -10)
				else:
					hey = 'A hsv(0, 0, 10)'
					backgroundColor = backgroundColor.hsvChange(0, 0, 10)
			elif HOVER:
				hey = 'B hsv(0, 0, -15)'
				backgroundColor = backgroundColor.hsvChange(0, 0, -15)

		backgroundColor = backgroundColor.hsvChange(0, 50, 50)
		backgroundColor = backgroundColor.qcolor

	return fontColor, backgroundColor


class TextDelegate(qgrid.delegates.BaseDelegate):
	getColors2019 = getColors2019

class IconTextDelegate(icon_columns.IconTextDelegate):
	getColors2019 = getColors2019

class StatusDelegate(TextDelegate):
	def __init__(self, *args, **kwargs):
		super(StatusDelegate, self).__init__(*args, **kwargs)
		self._icons = QUBE_ICONS

	def paint(self, painter, option, index):
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)

		if itemX.isGroupingRow:
			return self.paintGroupRow(painter, option, index)

		painter.save()
		fontColor, backgroundColor = \
		    self.getColors2019(painter, option, index, colConfigX)


		self.paintBackground(painter, option, index, colConfigX)
		r = option.rect

		status = cellDataX['value']
		if status:
			pixmap = self._icons.get(status,None)
			if pixmap:
				if r.width() > 49:
					painter.drawPixmap((option.rect.left() + 2),
					                   option.rect.y()+2, pixmap)
				else:
					painter.drawPixmap((option.rect.left() + 10),
					                   option.rect.y()+2, pixmap)

		painter.setPen(fontColor.toRgb())

		value = cellDataX['display']

		if r.width() > 49:#hack
			painter.drawText(r.x() + 22,
		                     r.y() + 2,
		                     r.width() - 6,
		                     r.height() - 2,
		                     Qt.AlignLeft | Qt.AlignTop,
			                 cellDataX['display'].capitalize())
		elif r.height() > 30 and r.width() > 30:
			painter.drawText(r.x() + 2,
		                     r.y() + 20,
		                     r.width() - 6,
		                     r.height() - 2,
		                     Qt.AlignLeft | Qt.AlignTop,
		                     cellDataX['display'].capitalize())
		painter.restore()
		self.drawGrid(painter, option, index, colConfigX)

from qshot.gui.columns import status as status_column
from qshot.entities.task.page import task_columns

class TaskStepColumn(task_columns.TaskStepColumn):
	getColors2019 = getColors2019

class TaskUserColumn(task_columns.TaskUserColumn):
	getColors2019 = getColors2019

class TaskStatusColumn(status_column.StatusColumn):
	getColors2019 = getColors2019
