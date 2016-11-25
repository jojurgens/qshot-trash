import qshot
from qshot.qt import QtGui, Qt
import qshot.icons2 as qicons
import qshot.qgrid.delegates as qgrid_delegates


class AssetCheckBoxDelegate(qgrid_delegates.CheckBoxDelegate):
	iconOn  = qicons.gui.checkbox_12_grey
	iconOff = qicons.gui.transparent





class TimeOfDayDelegate(qgrid_delegates.BaseDelegate):

	def getColors(self, painter, option, index, cell=None, alternatingRowColors=-1, hover=-1):
		fontColor, backgroundColor = super(TimeOfDayDelegate, self).getColors(
		    painter, option, index, cell, alternatingRowColors, hover)
		rowdata = cell._rowSourceData
		if rowdata['projectname']=='solan3':
			#solan3 time of day color
			import qshot.gui.pages.details_config_solan3 as solan3
			if cell.value in solan3.ANGEL_COLORS:
				fontColor = QtGui.QColor(solan3.ANGEL_COLORS[cell.value])
			else:
				fontColor = self._CACHED_COLORS['fontColor']

		return fontColor, backgroundColor


	def paint(self, painter, option, index):
##		import qshot.entities.shot.page.shot_columns as x
##		reload(x)
##		x.paint(self, painter, option, index)
##
##if 1:
##	def paint(self, painter, option, index):
		painter.save()
		r = option.rect

		cell = index.internalPointer().itemData[index.column()]

		if cell['isGroupingRow']:
			return self.paintGroupRow(painter, option, index, cell)

		r = option.rect
		fontColor, backgroundColor = self.getColors(painter, option, index, cell)

		WHAT = 'blocks'
		if not cell.value:
			self.paintBackground(painter, option, index)

		elif WHAT in ('fontColor','bg'):
			if WHAT=='fontColor':
				self.paintBackground(painter, option, index)
				painter.setPen(fontColor.toRgb())
			else:
				painter.fillRect(r, fontColor)
				if fontColor.toHsl().lightness() < 110:
					painter.setPen(QtGui.QColor('white').toRgb())
				else:
					painter.setPen(QtGui.QColor('black').toRgb())

			painter.drawText(r.x()+3,
			                 r.y() + 2,
			                 r.width() - 6,
			                 r.height() - 2,
			                 Qt.AlignLeft | Qt.AlignTop,
			                 cell.value)

		elif cell.value:
			self.paintBackground(painter, option, index)

			painter.fillRect(r.x()+1, r.y()+4, 10, 10, fontColor)
			painter.setPen(QtGui.QColor(222,222,222).toRgb())
			painter.drawText(r.x()+15,
			                 r.y() + 2,
			                 r.width() - 6,
			                 r.height() - 2,
			                 Qt.AlignLeft | Qt.AlignTop,
			                 cell.value)

		painter.restore()





class _SeqColorDelegate(qshot.qgrid.delegates.BaseDelegate):

	def paint(self, painter, option, index, data=None):
		option.state &= ~QtGui.QStyle.State_HasFocus # fuck you, qt
		item = index.internalPointer()
		data = data or index.internalPointer().itemData[index.column()]
		if item.isGroupingRow: # This must be at beginning of all sizeHint methods
			return self.paintGroupRow(painter, option, index, data)
		self.paintBackground(painter, option, index)

		value = data._rowSourceData['code']
		fontColor, backgroundColor = self.getColors(painter, option, index, data)

		self.paintText(painter, option, index, fontColor, data, value)
		self.drawGrid(painter, option, index) # blur
		option.state &= ~QtGui.QStyle.State_HasFocus


	def getColors(self, painter, option, index, data=None, alternatingRowColors=-1, hover=-1):
		data = data or index.internalPointer().itemData[index.column()]
		import qshot.qt.color3 as color3
		import qshot.gui.pages.details_config_solan3 as config_solan3
		#reload(config_solan3)

		seqname = data.value
		if seqname in config_solan3.SEQ_COLORS:
			colorName = config_solan3.SEQ_COLORS[seqname]
			backgroundColor = color3.Color2(color3.namedColors[colorName]).qbrush
			fontColor =  QtGui.QColor(22,22,22)

			return fontColor, backgroundColor
		else:
			return super(_SeqColorDelegate, self).getColors(painter, option, index, data)



class _SeqColorDelegate_BoldAgainstWhite(qshot.qgrid.delegates.BaseDelegate):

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
		import qshot.gui.pages.details_config_solan3 as config_solan3
		#reload(config_solan3)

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

	def getColors(self, painter, option, index, data=None, alternatingRowColors=-1, hover=-1):
		return QtGui.QColor('red'),QtGui.QColor('white')