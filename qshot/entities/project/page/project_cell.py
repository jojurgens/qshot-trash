import time
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
if qshot.QGRID1:
	import qshot.qgrid.data as qgrid_data
	import qshot.qgrid.config as QGRID_CONFIG2
	import qshot.qgrid.delegates as qgrid_delegates
else:
	import qshot.qgrid2.data as qgrid_data
	import qshot.qgrid2.config as QGRID_CONFIG2
	import qshot.qgrid2.delegates as qgrid_delegates

class ProjectTypeCell(qgrid_data.Cell):
	#_pixmaps = {}

	def setCellData(self):
		tm = time.time()
		data = self._celldata
		self.value = data and data or ''
		self.value_sort = self.value
		self.value_display = self.value

		icons = self._columnConfig.icons()
		img = icons.get(self.value.lower().replace(' ','_').replace('/','_'))
		if img:
			self.pixmap = self.cachedPixmap(img)
		else:
			self.pixmap = ''

		self._cellTime = time.time()-tm


class ProjectTechniqueCell(ProjectTypeCell):
	pass

class ProjectStatusCell(ProjectTypeCell):
	pass


class ProjectFileSizeCell(qgrid_data.Cell):
	def setCellData(self):
		tm = time.time()

		data = self._celldata
		self.value = data and data or ''
		self.value_sort = self.value
		self.value_display = ''
		if self.value:
			self.value_display = _sizeof_fmt(self.value)

		self._cellTime = time.time()-tm


class ProjectFileCountCell(qgrid_data.Cell):
	def setCellData(self):
		tm = time.time()

		data = self._celldata
		self.value = data and data or ''
		self.value_sort = self.value
		self.value_display = ''
		if self.value:
			self.value_display = _group(self.value)

		self._cellTime = time.time()-tm


def _sizeof_fmt(num):
	#num = num / 1024.0 / 1024.0
	for x in [' mb',' gb',' tb']:
		if num < 1024.0:
			return "%3.1f %s" % (num, x)
		num /= 1024.0

def _group(number):
	s = '%d' % number
	groups = []
	while s and s[-1].isdigit():
		groups.append(s[-3:])
		s = s[:-3]
	return s + ','.join(reversed(groups))

# ------------------------------------------------------------------------------

class ProjectDelegate(qgrid_delegates.BaseDelegate):
	pass
	def paintXXXXX(self, painter, option, index):
		'''Paints an icon on the left``'''
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		r = option.rect
		painter.drawText(r.x() + 22,
	                     r.y() + 2,
	                     r.width() - 6,
	                     r.height() - 2,
	                     Qt.AlignLeft | Qt.AlignTop,
	                     cellDataX['display'])
		self.drawGrid(painter, option, index, colConfigX)


##		item, cell = self.getData(index)
##		if item.isGroupingRow:
##			return self.paintGroupRow(painter, option, index)
##
##		painter.save() # fastgrid
##		self.paintBackground(painter, option, index, cell._columnConfig)
##
##		if cell.get('pixmap'):
##			painter.drawPixmap((option.rect.left() + 2),
##			                   option.rect.y()+2, cell['pixmap'])
##
##		painter.setPen(self.cachedColors('fontColor'))
##
##		if r.width() > 50:
##			painter.drawText(r.x() + 22,
##				             r.y() + 2,
##				             r.width() - 6,
##				             r.height() - 2,
##				             Qt.AlignLeft | Qt.AlignTop,
##				             cell['value_display'])
##		elif r.height() > 30 and r.width() > 30:
##			painter.drawText(r.x() + 2,
##				             r.y() + 20,
##				             r.width() - 6,
##				             r.height() - 2,
##				             Qt.AlignLeft | Qt.AlignTop,
##				             cell['value_display'])
##		painter.restore()
##		self.drawGrid(painter, option, index)