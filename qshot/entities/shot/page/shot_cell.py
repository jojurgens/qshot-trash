import time
from qshot.qt import QtCore, QtGui, Qt
import qshot.qgrid.delegates
import qshot.qgrid.delegates_base
import qshot.gui.scratch as guiscratch
from qshot.qt.color import Color2
from qshot.qgrid.config import colors as COLORS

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