import qshot
from qshot.qt import QtGui,Qt,QtCore
import qshot.qgrid.delegates as qgrid_delegates
import qshot.qgrid.config as QGRID_CONFIG2
COLORS = QGRID_CONFIG2.colors



class PriorityDelegate(qgrid_delegates.BaseDelegate):
	_colorRange = []
	def defineColors(self):
		self._grey = QtGui.QColor(150,150,150)
		try:
			from colour import Color
		except:
			import sys
			sys.path.append(qshot.ROOT_EXTERNAL)
			try:
				from colour import Color
			except:
				self._colorRange.append(QtGui.QColor('pink'))
		red = Color("yellow")
		colorRange = list(red.range_to(Color("brown"),101))
		for c in colorRange:
			self._colorRange.append(c.get_hex())

	def getColors(self, painter, option, index, data=None, alternatingRowColors=-1, hover=-1):
		PriorityDelegate._colorRange = []
		fontColor, bgColor = qgrid_delegates.BaseDelegate.getColors(self, painter, option, index, data)
		data = data or index.internalPointer().itemData[index.column()]
		#if not self._colorRange:
		self.defineColors()

		if int(data.value) > 100:
			priorityColor = self._grey
		else:
			try:
				priorityColor = self._colorRange[int(data.value)]
			except:
				priorityColor = self._colorRange[0]

		fontColor = QtGui.QColor(priorityColor)
		return fontColor, bgColor


class _SeqColorDelegate(qgrid_delegates.BaseDelegate):

	def paint(self, painter, option, index, data=None):
		option.state &= ~QtGui.QStyle.State_HasFocus # fuck you, qt
		item = index.internalPointer()
		data = data or index.internalPointer().itemData[index.column()]
		if item.isGroupingRow: # This must be at beginning of all sizeHint methods
			return self.paintGroupRow(painter, option, index, data)
		self.paintBackground(painter, option, index)

		value = data._rowSourceData['code']
		fontColor, backgroundColor = self.getColors(painter, option, index, data)

		self.paintText(painter, option, index, fontColor, data, value+' '+str(self.LIGHTNESS))
		self.drawGrid(painter, option, index) # blur
		option.state &= ~QtGui.QStyle.State_HasFocus


	def getColors(self, painter, option, index, data=None, alternatingRowColors=-1, hover=-1):
		data = data or index.internalPointer().itemData[index.column()]
		import qshot.qt.color3 as color3
		import qshot.gui.pages.details_config.details_config_solan3 as config_solan3

		seqname = data.value
		if seqname in config_solan3.SEQ_COLORS:
			colorName = config_solan3.SEQ_COLORS[seqname]
			color = color3.Color2(color3.namedColors[colorName])
			self.LIGHTNESS = color.qcolor.lightness()
			if color.qcolor.lightness() > 100:
				fontColor =  QtGui.QColor(22,22,22)
			else:
				fontColor =  QtGui.QColor(222,222,222)

			return fontColor, color.qbrush
		else:
			return super(_SeqColorDelegate, self).getColors(painter, option, index, data)



class _SeqColorDelegate_BoldAgainstWhite(qgrid_delegates.BaseDelegate):

	def paint(self, painter, option, index):
		painter.save()

		data = index.internalPointer().itemData[index.column()]
		value = data._rowSourceData['code']

		if data['isGroupingRow']:
			return self.paintGroupRow(painter, option, index, data)

		self.paintBackground(painter, option, index)

		font = QtGui.QFont()
		font.setBold(True)
		font.setPointSize(12)
		painter.setFont(font)

		import qshot.qt.color3 as color3
		import qshot.gui.pages.details_config.details_config_solan3 as config_solan3

		if value in config_solan3.SEQ_COLORS:
			colorName = config_solan3.SEQ_COLORS[value]
			fontColor =  color3.Color2(color3.namedColors[colorName]).qcolor
		else:
			fontColor =  QtGui.QColor('grey')

		backgroundColor = QtGui.QColor('white')
		painter.setPen(fontColor.toRgb())

		r = option.rect

		painter.drawText(r.x()+3,
		                 r.y() + 2,
		                 r.width() - 6,
		                 r.height() - 2,
		                 Qt.AlignLeft | Qt.AlignTop,
		                 value)
		painter.restore()

	def getColors(self, *args, **kwargs):
		return QtGui.QColor('red'),QtGui.QColor('white')


class ShotNameDelegate(qgrid_delegates.BaseDelegate):
	_colorRange = {}
	def paint(self, painter, option, index):
##		import qshot.entities.qgrid
##		qshot.entities.qgrid.paint(self, painter, option, index)
##
##def paint(self, painter, option, index):
##	if 1:
		painter.save()

		data = index.internalPointer().itemData[index.column()]
		value = data['value']

		if data['isGroupingRow']:
			return self.paintGroupRow(painter, option, index, data)

		self.paintBackground(painter, option, index)

		font = QtGui.QFont()
		font.setBold(True)
		painter.setFont(font)

		is_parent, is_child, suffix = False, False, ''
		if data._rowSourceData['_cache_parent_child']:
			if data._rowSourceData['parent_id']:
				is_child = True
				suffix = ' (subshot)'
				fontColor = QtGui.QColor('pink')
			else:
				is_parent = True
				suffix = ' (parent)'
				fontColor = QtGui.QColor('orange')
		else:
			fontColor = QtGui.QColor(*COLORS['text'][1])
		#fontColor = QtGui.QColor(235,235,235)
		painter.setPen(fontColor.toRgb())

		r = option.rect

		painter.drawText(r.x()+3,
				         r.y() + 2,
				         r.width() - 6,
				         r.height() - 2,
				         Qt.AlignLeft | Qt.AlignTop,
				         data['value_display']+suffix)

		painter.restore()

		if is_parent or is_child:
			import json
			parentchild = json.loads(data._rowSourceData['_cache_parent_child'])
			parent_name = parentchild['parent']['code']
			child_names = [x['code'] for x in parentchild['children']]
			text = 'Parent: %s\nSubshots: %s' % (parent_name, ', '.join(child_names))
			fontColor = QtGui.QColor('grey')
			painter.setPen(fontColor.toRgb())

			painter.drawText(r.x() + 6,
				             r.y() + 20,
				             r.width() - 6,
				             r.height() - 2,
				             Qt.AlignLeft | Qt.AlignTop,
				             text)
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
