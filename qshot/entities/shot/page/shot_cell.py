import time
from qshot.qt import QtCore, QtGui, Qt
import qshot.qgrid.delegates
import qshot.qgrid.delegates_base
import qshot.gui.scratch as guiscratch
from qshot.qt.color import Color2
from qshot.qgrid.config import colors as COLORS
import qshot.entities.shot.shot_info as shot_info


RELOAD_SHOTNAME_PAINT = False
class ShortNameDelegate(qshot.qgrid.delegates.BaseDelegate):
	def getColors(self, painter, option, index, data=None, alternatingRowColors=-1, hover=-1):
		item = index.internalPointer()
		data = item.itemData[index.column()]
		fontColor, backgroundColor = super(ShortNameDelegate, self).getColors(painter, option, index, data)
		if RELOAD_SHOTNAME_PAINT:
			reload(guiscratch)
		fontColor = guiscratch.ShortNameDelegate__getColors(data)
		return fontColor, backgroundColor

	def paintText(self, painter, option, index,
	              fontColor, data, text, margin_left=0, margin_right=0,
	              horizontal_align=None, vertical_align=Qt.AlignTop):
		guiscratch.ShortNameDelegate__paintText(self, painter, option, index,
		                                        fontColor, data, text, margin_left, margin_right,
		                                        horizontal_align, vertical_align)


class PriorityColorDelegate(qshot.qgrid.delegates.BaseDelegate):
	def getColors(self, painter, option, index, data=None, alternatingRowColors=-1, hover=-1):
		data = data or index.internalPointer().itemData[index.column()]
		columnCode = data._columnConfig['code']

		fontColor =  QtGui.QColor(22,22,22)

		if data['value'] in (1,'1'):
			backgroundColor = Color2((255,224,123)).qbrush
		elif data['value'] in (2,'2'):
			backgroundColor = Color2((254,194,58)).qbrush
		elif data['value'] in (3,'3'):
			backgroundColor = Color2((255,90,90)).qbrush
		else:
			backgroundColor = Color2((120,120,120)).qbrush

		return fontColor, backgroundColor


class FuckYouRasmusDelegate(qshot.qgrid.delegates.BaseDelegate):
	def getColors(self, painter, option, index, data=None, alternatingRowColors=-1, hover=-1):
		data = data or index.internalPointer().itemData[index.column()]
		columnCode = data._columnConfig['code']

		fontColor =  QtGui.QColor(22,22,22)

		if data['value'] ==  'c: 1, f: 1':
			backgroundColor = Color2((100,200,85)).qbrush
		elif data['value'] ==  'c: 0, f: 0':
			backgroundColor = Color2((120,220,85)).qbrush
		elif data['value'] == 'c: 1, f: 0':
			backgroundColor = Color2((255,91,90)).qbrush
		elif data['value'] == 'c: 0, f: 1':
			backgroundColor = Color2((144,144, 255)).qbrush
		elif data['value'] == 'NEW':
			backgroundColor = Color2((255,210,0)).qbrush
		else:
			return super(FuckYouRasmusDelegate, self).getColors(painter, option, index, data)

		return fontColor, backgroundColor


class FuckYouMaipoDelegate(qshot.qgrid.delegates.BaseDelegate):
	def getColors(self, painter, option, index, data=None, alternatingRowColors=-1, hover=-1):
		data = data or index.internalPointer().itemData[index.column()]
		fontColor, backgroundColor = \
		    super(FuckYouMaipoDelegate, self).getColors(
		        painter, option, index, data, alternatingRowColors, hover)
		columnCode = data._columnConfig['code']

		fontColor =  QtGui.QColor(1,1,1)
		value = data['value']
		value = value.lower() if value else ''

		if value ==  'new shot':
			backgroundColor = Color2((255,189,68)).qbrush
		elif value == 'anim':#,'comp') or 'comp' in value:
			backgroundColor = Color2((240,95,95)).qbrush
		elif 'comp' in value:
			backgroundColor = Color2((112,195,95)).qbrush
		elif value == 'ignore':
			backgroundColor = Color2((120,120,120)).qbrush
		elif value =='hold':
			backgroundColor = Color2((211,190,159)).qbrush
		elif value =='slowdown':
			backgroundColor = Color2((121,189,168)).qbrush
		elif value =='speedup':
			backgroundColor = Color2((122,171,200)).qbrush
		elif value =='reversed':
			backgroundColor = Color2((162,176,209)).qbrush
		elif value =='edit':
			backgroundColor = Color2((155,121,221)).qbrush

		return fontColor, backgroundColor


class FuckYouShortcutDelegate(qshot.qgrid.delegates.BaseDelegate):
	def getColors(self, painter, option, index, data=None, alternatingRowColors=-1, hover=-1):
		data = data or index.internalPointer().itemData[index.column()]
		columnCode = data._columnConfig['code']

		fontColor =  QtGui.QColor(40,40,40)

		if data['value'] ==  '2':
			backgroundColor = Color2((154,219,255)).qbrush
		elif data['value'] ==  '3':
			backgroundColor = Color2((255,228,154)).qbrush
		elif data['value'] ==  '4':
			backgroundColor = Color2((255,203,245)).qbrush
		else:
			backgroundColor = Color2((120,120,120)).qbrush
		return fontColor, backgroundColor


class CutDataCell(qshot.qgrid.data.Cell):
	"""Only used on Solan 2, probably deprecate"""
	def set_data(self):
		from qshot.lib.edl.timecode import f2t
		if self.value:
			try:
				self.value_display = shot_info.get_reel_summary_html(self.value)
				self.value_edit = '\n'.join([f2t(x[2]) for x in self.value])
			except:
				# BUG 2016-04-04: 'cut_data': u'asdasdfasdf', id:21791
				self.value_display = ''
		else:
			self.value_display = ''
		self.value_sort = self.value_display


# too much magic to figure out
##class PlayInOutCell(qshot.qgrid.data.Cell):
##	def set_data(self):
##		if not self.value:
##			if self._column.code == 'play_in':
##				self.value_display = '11'
##			else:
##				self.value_display = str(11 + self._rowSourceData['cut_duration'] - 1)
##		else:
##			self.value_display = str(self.value)
##
##
##class PlayInOutDelegate(qshot.qgrid.delegates.BaseDelegate):
##	def getColors(self, painter, option, index, cell=None, alternatingRowColors=-1, hover=-1):
##		fontColor, backgroundColor = super(PlayInOutDelegate, self)\
##		    .getColors(painter, option, index, cell, alternatingRowColors, hover)
##
##		if not cell.value:
##			fontColor = self._CACHED_COLORS['veryDimmed']
##		return fontColor, backgroundColor