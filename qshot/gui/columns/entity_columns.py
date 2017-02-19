from qshot.qt import QtGui,Qt,QtCore
import qshot.qgrid.delegates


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

		self.paintText(painter, option, index, fontColor, data, value+' '+str(self.LIGHTNESS))
		self.drawGrid(painter, option, index) # blur
		option.state &= ~QtGui.QStyle.State_HasFocus


	def getColors(self, painter, option, index, data=None, alternatingRowColors=-1, hover=-1):
		data = data or index.internalPointer().itemData[index.column()]
		import qshot.qt.color3 as color3
		import qshot.gui.pages.details_config_solan3 as config_solan3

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