import time
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.entities.shot.shot_info as shot_info
from qshot.qt.color import Color2
if qshot.QGRID1:
	import qshot.qgrid.delegates as qgrid_delegates
	import qshot.qgrid.delegates_base as delegates_base
	import qshot.qgrid.data as qgrid_data
else:
	import qshot.qgrid2.delegates as qgrid_delegates
	import qshot.qgrid2.delegates_base as delegates_base
	import qshot.qgrid2.data as qgrid_data


class CutDataCell(qgrid_data.Cell):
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