import qshot
from qshot import qgrid
from qshot.qt import QtGui, Qt
import qshot.icons2 as qicons
import qshot.qgrid.delegates as qgrid_delegates


class AssetCheckBoxDelegate(qgrid.delegates.CheckBoxDelegate):
	iconOn  = qicons.gui.checkbox_12_grey
	iconOff = qicons.gui.transparent


class TimeOfDayDelegate(qgrid.delegates.BaseDelegate):

	def paint(self, painter, option, index):
		r = option.rect
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)

		if itemX.isGroupingRow:
			return self.paintGroupRow(painter, option, index, cell)
		if not cellDataX['value']:
			self.paintBackground(painter, option, index, colConfigX)
			return

		r = option.rect
		fontColor, backgroundColor = self.getColors2019(painter, option, index, colConfigX)

		showSquare = True # dbconfig
		#if rowDataX.get('projectname')=='solan3':
		# solan3 time of day color
		import qshot.entities.shot.form.config.old.shitform_cnf_solan3 as solan3
		if cellDataX['display'] and cellDataX['display'] .lower() in solan3.ANGEL_COLORS:
			fontColor = QtGui.QColor(solan3.ANGEL_COLORS[cellDataX['display'].lower()])
		else:
			fontColor = self._cachedColors2['fontColor']['qcolor']
		#showSquare = True

		if not showSquare:
			self.paintBackground(painter, option, index, colConfigX)
			painter.setPen(fontColor.toRgb())

			painter.drawText(r.x()+3,
			                 r.y() + 2,
			                 r.width() - 6,
			                 r.height() - 2,
			                 Qt.AlignLeft | Qt.AlignTop,
			                 cellDataX['display'])

		elif cellDataX['display']:
			self.paintBackground(painter, option, index, colConfigX)

			painter.fillRect(r.x()+1, r.y()+4, 10, 10, fontColor)
			painter.setPen(QtGui.QColor(222,222,222).toRgb())
			painter.drawText(r.x()+15,
			                 r.y() + 2,
			                 r.width() - 6,
			                 r.height() - 2,
			                 Qt.AlignLeft | Qt.AlignTop,
			                 cellDataX['display'])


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