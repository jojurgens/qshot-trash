import qshot
from qshot.qt import QtGui, Qt
import qshot.icons2 as qicons
import qshot.qgrid2.delegates as qgrid_delegates


class AssetCheckBoxDelegate(qgrid_delegates.CheckBoxDelegate):
	iconOn  = qicons.gui.checkbox_12_grey
	iconOff = qicons.gui.transparent


class TimeOfDayDelegate(qgrid_delegates.BaseDelegate):

	def paint(self, painter, option, index):
		painter.save()
		r = option.rect
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)

		if itemX.isGroupingRow:
			return self.paintGroupRow(painter, option, index, cell)
		if not cellDataX['value']:
			self.paintBackground(painter, option, index, colConfigX)
			return

		r = option.rect
		fontColor, backgroundColor = self.getColors2019(painter, option, index, colConfigX)

		if rowDataX['projectname']=='solan3':
			# solan3 time of day color
			import qshot.gui.pages.details_config_solan3 as solan3
			if cellDataX['display'] and cellDataX['display'] .lower() in solan3.ANGEL_COLORS:
				fontColor = QtGui.QColor(solan3.ANGEL_COLORS[cellDataX['display'].lower()])
			else:
				fontColor = self._CACHED_COLORS['fontColor']

		WHAT = 'blocks'

		if WHAT in ('fontColor','bg'):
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

		painter.restore()