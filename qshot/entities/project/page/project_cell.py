import time
from qshot.qt import QtGui, QtCore, Qt
import qshot.qgrid.data
import qshot.icons2 as qicons
import qshot.qgrid.config as QGRID_CONFIG2
COLORS = QGRID_CONFIG2.colors

class ProjectTypeCell(qshot.qgrid.data.Cell):
	pixmaps = {}

	def set_data(self):
		tm = time.time()
		data = self._celldata
		self.value = data and data or ''
		self.value_sort = self.value
		self.value_display = self.value

		icons = self._columnConfig.icons()
		img = icons.get(self.value.lower().replace(' ','_').replace('/','_'))
		if img:
			self.pixmap = self.PIXMAP(img)
		else:
			self.pixmap = ''

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data

	def PIXMAP(self, img):
		if img not in self.pixmaps:
			self.pixmaps[img] = QtGui.QPixmap(img)
		return self.pixmaps[img]


class ProjectTechniqueCell(ProjectTypeCell):
	pass

class ProjectStatusCell(ProjectTypeCell):
	pass


class ProjectFileSizeCell(qshot.qgrid.data.Cell):
	def set_data(self):
		tm = time.time()

		data = self._celldata
		self.value = data and data or ''
		self.value_sort = self.value
		self.value_display = ''
		if self.value:
			self.value_display = _sizeof_fmt(self.value)

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data

class ProjectFileCountCell(qshot.qgrid.data.Cell):
	def set_data(self):
		tm = time.time()

		data = self._celldata
		self.value = data and data or ''
		self.value_sort = self.value
		self.value_display = ''
		if self.value:
			self.value_display = _group(self.value)

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data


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

import qshot.qgrid.delegates
class ProjectDelegate(qshot.qgrid.delegates.BaseDelegate):
	def paint(self, painter, option, index):

		'''Paints an icon on the left``'''

		painter.save()

		data = index.internalPointer().itemData[index.column()]

		if data['isGroupingRow']:
			return self.paintGroupRow(painter, option, index, data)

		self.paintBackground(painter, option, index)

		if data.get('pixmap'):
			painter.drawPixmap((option.rect.left() + 2),
			                   option.rect.y()+2, data['pixmap'])

		#if data.get('pixmap'):
		#QtGui.QColor(*self.colors['text'].rgb)
		fontColor = QtGui.QColor(*COLORS['text'][1])
		painter.setPen(fontColor.toRgb())

		r = option.rect
		if r.width() > 50:
			painter.drawText(r.x() + 22,
				             r.y() + 2,
				             r.width() - 6,
				             r.height() - 2,
				             Qt.AlignLeft | Qt.AlignTop,
				             data['value_display'])
		elif r.height() > 30 and r.width() > 30:
			painter.drawText(r.x() + 2,
				             r.y() + 20,
				             r.width() - 6,
				             r.height() - 2,
				             Qt.AlignLeft | Qt.AlignTop,
				             data['value_display'])
		painter.restore()
		self.drawGrid(painter, option, index)