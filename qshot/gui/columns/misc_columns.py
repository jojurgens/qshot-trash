import qshot
from qshot import qgrid
from qshot.qt import QtGui, Qt
import qshot.icons2 as qicons
import qshot.qgrid.delegates as qgrid_delegates


class AssetCheckBoxDelegate(qgrid.delegates.CheckBoxDelegate):
	iconOn  = qicons.gui.checkbox_12_grey
	iconOff = qicons.gui.transparent


class TimeOfDayDelegate(qgrid.delegates.BaseDelegate):
	# Old delegate with various nice colors for diffenet times of day
	# No longer used, but naybe should reimplement it

	# Old config with Angel's chosen colors from Solan 3
	_ANGEL_COLORS = {
		#                 # sabel    # solan3
		'day':            '#adb2cf', #'#ffff00', # yellow
		'sunset':         '#d78473', #ff6600', # orange
		'blue dusk':      '#b77cf3', #'#9933ff', # violet
		'blue dawn':      '#849ed0', #'#3366ff', # blue
		'cloudy day':     '#7f9494', #'#669999', # cyanish grey
		'night':          '#8b6857', #'#993300', # brown
		'space':          '#ff00ff', # pink
		'storm':          '#22629a',
		'moon day':       '#33cc33', # green
		'sunrise':        '#fcb178', #'#ff0000', # orange
		##'Blue Dawn':      '#666633',
		#'Low Sun':        '#ff0000',
		#'Morning':        '#ff33cc',
		##'Night':          '#0033cc',
		#'Afternoon':      '#66ff33',
		#'Before Sunrise': '#006600',
		#'Soft Sunrise':   '#ff9933',
		##'Sunrise':        '#ff6600',
		#'Soft sunset':    '#cc99ff',
		##'Sunset':         '#6600cc',
		#'After Sunset':   '#00ccff',
		##'Space':          '#996633',
	}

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

		# solan3 time of day color
		if cellDataX['display'] and cellDataX['display'].lower() in self._ANGEL_COLORS:
			fontColor = QtGui.QColor(self._ANGEL_COLORS[cellDataX['display'].lower()])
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
	# Only used on Candidate page
	def getColors(self, painter, option, index, cell=None, alternatingRowColors=-1, hover=-1):
		fontColor, backgroundColor = super(InterestDelegate, self).getColors(
		    painter, option, index, cell, alternatingRowColors, hover)

		if cell.value in self._ANGEL_COLORS:
			fontColor = QtGui.QColor(self._ANGEL_COLORS[cell.value])
		else:
			fontColor = self._CACHED_COLORS['fontColor']

		return fontColor, backgroundColor