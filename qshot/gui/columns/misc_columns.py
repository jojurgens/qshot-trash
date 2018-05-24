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
			import qshot.sm.gui.shotform_config.shotform_cnf_solan3 as solan3
			if cell.value and cell.value.lower() in solan3.ANGEL_COLORS:
				fontColor = QtGui.QColor(solan3.ANGEL_COLORS[cell.value.lower()])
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


class InterestDelegate(TimeOfDayDelegate):

	def getColors(self, painter, option, index, cell=None, alternatingRowColors=-1, hover=-1):
		fontColor, backgroundColor = super(InterestDelegate, self).getColors(
		    painter, option, index, cell, alternatingRowColors, hover)
		rowdata = cell._rowSourceData
		from qshot.entities.candidate import ANGEL_COLORS
		if cell.value in ANGEL_COLORS:
			fontColor = QtGui.QColor(ANGEL_COLORS[cell.value])
		else:
			fontColor = self._CACHED_COLORS['fontColor']

		return fontColor, backgroundColor