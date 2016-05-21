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

class ShortNameDelegate(qgrid_delegates.BaseDelegate):
	"""Solan a9 e32 f21"""
	def getColors(self, painter, option, index, data=None, alternatingRowColors=-1, hover=-1):
		item = index.internalPointer()
		data = item.itemDataNOFUCK[index.column()] # fastgrid
		fontColor, backgroundColor = super(ShortNameDelegate, self).getColors(painter, option, index, data)

		from qshot.configg.gui import SCHEME
		NAMES = ['red','blue','green','pink','orange','brown',
			     'cock', 'shit', 'pussy', 'piss']
		# dark /' light
		COLORS = {
			'red':  [(1,1,1), (255,57,57)],
			'green': [(1,1,1), (59,167,0)],
			'pink': [(1,1,1), (255,90,241)],
			'orange': [(255,198,0), (255,156,0)],
			'brown': [(190,85,0), (184,108,0)],
			'turquoise': [(0,234,255), (0,176,189)],
			'blue': [(112,159,255),    (0,96,255)],
			'fuchsia': [(201, 137, 255), (172,32,207)]
			}

		color = data._rowSourceData['_color']
		if not color:
			fontColor = QtGui.QColor(220,220,220)
		else:
			rgb = COLORS[color][SCHEME=='light']
			if rgb == (1,1,1):
				rgb = COLORS[color][1]
			fontColor = QtGui.QColor(*rgb)

		return fontColor, backgroundColor

	def paintText(self, painter, option, index, cell,
	              fontColor, text, margin_left=0, margin_right=0,
	              horizontal_align=None, vertical_align=Qt.AlignTop):
		rect = option.rect
		height = rect.height()

		painter.save()
		try:
			painter.setPen(fontColor.toRgb()) # cache this! # fontColor.toRgb().red(),fontColor.toRgb().green(),fontColor.toRgb().blue()
		except:
			painter.setPen(fontColor)

		font = QtGui.QFont('Trebuchet')
		font.setBold(True)
		font.setLetterSpacing(font.AbsoluteSpacing, 1.2)
		#font.setPixelSize(16)
		painter.setFont(font)

		#text += ' ' + data._rowSourceData['_color']
		painter.drawText(rect.x() + 2 + margin_left,
			             rect.y() + 2,
			             rect.width() - 4 - (margin_left + margin_right),
			             height - 4, # not -10, because the row might not be high enough for this
			             Qt.AlignLeft | Qt.AlignTop,
			             text)
		painter.restore()


##class PriorityColorDelegate(qgrid_delegates.BaseDelegate):
##	def getColors(self, painter, option, index, data=None, alternatingRowColors=-1, hover=-1):
##		data = data or index.internalPointer().itemData[index.column()]
##		columnCode = data._columnConfig['code']
##
##		fontColor =  QtGui.QColor(22,22,22)
##
##		if data['value'] in (1,'1'):
##			backgroundColor = Color2((255,224,123)).qbrush
##		elif data['value'] in (2,'2'):
##			backgroundColor = Color2((254,194,58)).qbrush
##		elif data['value'] in (3,'3'):
##			backgroundColor = Color2((255,90,90)).qbrush
##		else:
##			backgroundColor = Color2((120,120,120)).qbrush
##
##		return fontColor, backgroundColor


##class TagDelegate(qgrid_delegates.BaseDelegate):
##	def createEditor(self, parent, option, index):
##		self.eeditor = qshot.qgrid.editors.TagEditor(parent, index.internalPointer())
##		return self.eeditor
##
##	def setModelData(self, editor, model, index):
##		#super(TagDelegate, self).setModelData(editor, model, index)
##		delegates_base.EditDelegate_mixin.setModelData(self, editor, model, index)
##		import qshot.api.cache as api_cache
##		item = index.internalPointer()
##		tags = api_cache.Tags.get(item.sourceData_JUST_ONE()['entity_type'],
##		                          item.sourceData_JUST_ONE()['project_id'],
##		                          refresh=True)
##		print tags



class CutDataCell(qgrid_data.Cell):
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