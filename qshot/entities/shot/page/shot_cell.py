import time
from qshot.qt import QtCore, QtGui, Qt
import qshot.qgrid.delegates
import qshot.qgrid.delegates_base
from qshot.qt.color import Color2
from qshot.qgrid.config import colors as COLORS

class ShortNameDelegate(qshot.qgrid.delegates.BaseDelegate):
	"""Solan a9 e32 f21"""
	def getColors(self, painter, option, index, data=None, alternatingRowColors=-1, hover=-1):
		item = index.internalPointer()
		data = item.itemData[index.column()]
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

	def paintText(self, painter, option, index,
	              fontColor, data, text, margin_left=0, margin_right=0,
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


class TagDelegate(qshot.qgrid.delegates.BaseDelegate):
	def createEditor(self, parent, option, index):
		import qshot.qgrid.editors
		self.eeditor = qshot.qgrid.editors.TagEditor(parent, index.internalPointer())
		return self.eeditor

	def setModelData(self, editor, model, index):
		#super(TagDelegate, self).setModelData(editor, model, index)
		qshot.qgrid.delegates_base.EditDelegate_mixin.setModelData(self, editor, model, index)
		import qshot.api.cache as api_cache
		item = index.internalPointer()
		tags = api_cache.Tags.get(item.sourceData_JUST_ONE()['entity_type'],
		                          item.sourceData_JUST_ONE()['project_id'],
		                          refresh=True)
		print tags