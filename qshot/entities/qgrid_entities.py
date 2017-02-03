from __future__ import division
import time
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.config as QCONFIG
import qshot.config_tasks as config_tasks
import qshot.gui.menus
import qshot.qt.qthelpers as qth
import qshot.lib.helpers as h
if qshot.QGRID1:
	import qshot.qgrid.data as qgrid_data
	import qshot.qgrid.columns as qgrid_columns
	import qshot.qgrid.delegates as qgrid_delegates
	import qshot.qgrid.config as QGRID_CONFIG2
else:
	import qshot.qgrid2.data as qgrid_data
	import qshot.qgrid2.columns as qgrid_columns
	import qshot.qgrid2.delegates as qgrid_delegates
	import qshot.qgrid2.config as QGRID_CONFIG2

# merge w project.ProjectDelegate
# deprecate identical class in task_cell

class IconTextDelegate(qgrid_delegates.BaseDelegate):
	def paint(self, painter, option, index):

		'''Paints an icon on the left of the text'''
##		if rowDataX.get('entity_type')=='Task'\
##		   and rowDataX.get('link_type')=='Shot':
##			font = painter.font()
##			font.setUnderline(True)
##			painter.setFont(font)
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		if itemX.isGroupingRow:
			return self.paintGroupRow(painter, option, index)

		painter.save()
		self.paintBackground(painter, option, index, colConfigX)

		if cellDataX.get('pixmap'):
			painter.drawPixmap((option.rect.left() + 2),
			                   option.rect.y()+2, cell['pixmap'])

		if rowDataX.get('entity_type')=='Note'\
		   and rowDataX.get('closed'):
			# closed notes textColor hack
			fontColor = QtGui.QColor(188,188,188)
		else:
			fontColor, bacgr = self.getColors2019(painter, option, index, colConfigX)
			#fontColor = QtGui.QColor(*COLORS['text'][1])
		painter.setPen(fontColor.toRgb())

		r = option.rect
		value = cellDataX['display']
		if colConfigX.code=='project_entity':
			d = rowDataX
			painter.drawText(r.x() + 22,
			                 r.y() + 2,
			                 r.width() - 6,
			                 r.height() - 2,
			                 Qt.AlignLeft | Qt.AlignTop,
			                 d['link_code'] or '')
			fontColor = QtGui.QColor(155,155,155)
			painter.setPen(fontColor.toRgb())
			painter.drawText(r.x() + 2,
			                 r.y() + 22,
			                 r.width() - 6,
			                 r.height() - 2,
			                 Qt.AlignLeft | Qt.AlignTop,
			                 '(%s)' % d['projectname'])
		else:
			if r.height()<30 and colConfigX.code in ('start_date','due_date'):
				# cheap hack - dont draw both lines pof text when row height is < 30
				value = value.split('\n')[0]
			if r.width() > 49:#hack
				painter.drawText(r.x() + 22,
					             r.y() + 2,
					             r.width() - 6,
					             r.height() - 2,
					             Qt.AlignLeft | Qt.AlignTop,
					             value)
			elif r.height() > 30 and r.width() > 30:
				painter.drawText(r.x() + 2,
					             r.y() + 20,
					             r.width() - 6,
					             r.height() - 2,
					             Qt.AlignLeft | Qt.AlignTop,
					             value)
		painter.restore()
		self.drawGrid(painter, option, index)


class __EntityCodeDelegate(qgrid_delegates.BaseDelegate):
##	def paint(self, painter, option, index):
##		import qshot.enti ties.qgrid
##		qshot.entit ies.q grid.paint(self, painter, option, index)

	def paint(self, painter, option, index):
		painter.save()
		item = index.internalPointer()
		data = item.itemData[index.column()]

		if qsconfig.FASTGRID \
		   and isinstance(data, qgrid_data.PlaceHolderCell):
			data = item.replacePlaceHolderCell(index.row(), index.column())
		value = data['value']

		if data['isGroupingRow']:
			return self.paintGroupRow(painter, option, index)

		self.paintBackground(painter, option, index, cell)

		font = QtGui.QFont()
		font.setBold(True)
		painter.setFont(font)

		fontColor = self._CACHED_COLORS['fontQColor']
		#fontColor = QtGui.QColor(235,235,235)
		painter.setPen(fontColor.toRgb())

		r = option.rect

		painter.drawText(r.x()+3,
			             r.y() + 2,
			             r.width() - 6,
			             r.height() - 2,
			             Qt.AlignLeft | Qt.AlignTop,
			             data['value_display'])
		painter.restore()
		self.drawGrid(painter, option, index)



##	note_count = {'open_sticky':0, 'open':0, 'open_todo':0,
##	               'open_comment':0, 'closed':0}
##	tasks = data._rowSourceData.get('tasks')
##	if isinstance(tasks, list):
##		for t in tasks:
##			if t['note_count']:
##				for k in ['open_sticky', 'open', 'open_todo', 'open_comment', 'closed']:
##					note_count[k] += t['note_count'][k]
##	if note_count['open']:
##		if note_count['open_todo']:
##			note_icon = qicons.qshot.note_yellow_10.getQPixmap()
##		else:
##			note_icon = qicons.qshot.note_10.getQPixmap()
##		painter.drawPixmap((r.x()+5),
##		                   option.rect.y()+23, note_icon)
##
##		note_count


# ==============================================================================

def __shit(): pass

class IntCell(qgrid_data.Cell):
	_lazy = True
	def setCellData(self):
		tm = time.time()
		#import locale
		#locale.setlocale(locale.LC_ALL, 'en_US')
		self.value = self._rowSourceData.get(self._columnConfig.code)
		self.value_sort = str(self.value)
		if self.value is None:
			self.value_display = ''
		elif self.value > 9999:
			self.value_display = self.value_grouping = "{:,}".format(self.value).replace(',',' ')
		else:
			self.value_display = self.value_grouping = str(self.value)
		self._cellTime = time.time()-tm
		return self.value_display



class HideZeroCell(qgrid_data.Cell):
	"""Dont't display anything if value is zero or less"""

	def setCellData(self):
		tm = time.time()
		self.value = self._rowSourceData.get(self._columnConfig.code)
		self.value_sort = str(self.value)
		if self.value in (666, -1, 0, '', None):
			self.value_display = ''
			self.value_grouping = 'None'
		else:
			self.value_display = self.value_grouping = str(self.value)
		self._cellTime = time.time()-tm



class DateCell(qgrid_data.Cell):
	_icons = qshot.config_tasks.STATUSES._icons

	def setCellData(self):
		tm = time.time()
		self.value = self._rowSourceData.get(self._columnConfig.code)
		if self.value:
			datestr = self.value.strftime('%d %B')
			self.value_display = datestr
		else:
			self.value_display = ''

		self._cellTime = time.time()-tm


# ------------------------------------------------------------------------------

def __editorial(): pass

def __moreshit(): pass

class PathColumn(qgrid_columns.Column):
	_defaults = {
		'datatype': 'str',
		#'name': 'status',
		#'nicename': 'Status',
		#'cellClass': 123, # defined below
		#'cellDelegateClass': 123, # defined below
		'cellContextMenu': 123, # defined below,
		'showMenuOnDoubleClick': True,
		#'width': 25,
		'copyable': False,
		#'progressBar': True
	}
	def __init__(self, *args, **kwargs):
		super(PathColumn, self).__init__(*args, **kwargs)

	def contextmenu(self):
		return None

	def save(self):
		pass


class AnimDaysCell(qgrid_data.Cell):

	def set_data(self):
		tm = time.time()
		rowdata = self._rowSourceData
		self.value = (rowdata['cut_duration'] / 24) / rowdata['sec_per_day']
		self.value_display = self.value_grouping = '%s d' % round(self.value, 1)
		self.value_sort = self.value
		self._cellTime = time.time()-tm




class __ListOfThings(qgrid_data.Cell):

	def setCellData(self):
		tm = time.time()
		super(ListOfThings, self).setCellData()

		#self.value = self._rowSourceData.get(self._columnConfig.code)
		#self.value = sourcedata
		if self.value:
			#self.value_sort = str(self.value)
			self.value_display = ', '.join([x.strip() for x in self.value.split('\n') if x])
			self.value_edit = self.value_display +', '
		else:
			#self.value_sort = 'zzzzzz'
			self.value_edit = self.value_display = ''

		self.value_edit = self.value_display
		self._cellTime = time.time()-tm

	def validate(self, value):
		if value:
			value = '\n'.join([x.strip() for x in value.split(',') if x])
		return True, value, ''