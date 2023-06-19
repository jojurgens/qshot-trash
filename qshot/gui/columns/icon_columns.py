# Collecting all columns that use icons. Not much in use yet
from __future__ import division
import time

from qshot import qgrid
from qshot.qt import QtGui, QtCore, Qt
##import qshot.config.tasks as config_tasks
##import qshot.icons2 as qicons
##
##import qshot.qgrid.delegates as qgrid_delegates
##import qshot.qgrid.columns as qgrid_columns


class IconTextDelegate(qgrid.delegates.BaseDelegate):
	# FixMe: IconTextDelegate and ImageDelegate kind'a overlap

	def __init__(self, narrowColumnIconOnly=40, narrowColumnTextBelow=False, *args, **kwargs):
		super(IconTextDelegate, self).__init__(*args, **kwargs)
		self._narrowColumn_iconOnly = narrowColumnIconOnly
		self._narrowColumn_textBelow = narrowColumnTextBelow

	def paint(self, painter, option, index):
		'''Paints an icon on the left of the text'''
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		if itemX.isGroupingRow:
			return self.paintGroupRow(painter, option, index)

		painter.save()
		self.paintBackground(painter, option, index, colConfigX)

		icon = cellDataX.get('icon', cellDataX.get('pixmap'))

		if rowDataX.get('entity_type')=='Note'\
		   and rowDataX.get('closed'):
			# closed notes textColor hack
			fontColor = QtGui.QColor(188,188,188)
		else:
			fontColor, x = self.getColors2019(painter, option, index, colConfigX)
		painter.setPen(fontColor.toRgb())

		value = cellDataX['display']
		r = option.rect
		x, y, width, height = (option.rect.x(), option.rect.y(),
		                       option.rect.width(), option.rect.height())
		iconPos = [x + 2, y+2]
		textPos = [x + 22, y+2]

		self._doPaint(painter, icon, value, x, y, width, height, iconPos, textPos,
		              itemX, colConfigX, rowDataX, cellDataX, rect=option.rect)

	def _doPaint(self, painter, icon, value, x, y, width, height, iconPos, textPos,
	             itemX, colConfigX, rowDataX, cellDataX, drawText=True, rect=None):
		if width <= self._narrowColumn_iconOnly:
			if icon:
				# Show icon in middle of volumn
				iconPos = (x + (width - icon.rect().width()) // 2, y + 2)
				if self._narrowColumn_textBelow:
					textPos = (x+2, y + icon.rect().height() + 2)
				else:
					drawText = False
			else:
				textPos = iconPos

		if icon:
			painter.drawPixmap(iconPos[0], iconPos[1], icon)
		elif cellDataX.get('offsetText') in (0, False):
			textPos = [rect.x()+2, rect.y()+2]
		if drawText:
			painter.drawText(textPos[0], textPos[1], width-10, height-2,
		                     Qt.AlignLeft | Qt.AlignTop, value)
		painter.restore()

##		if colConfigX.code=='project_entity': # Note page hack - perhaps actual painting should be separate method
##			d = rowDataX
##			painter.drawText(r.x() + 22,
##						     r.y() + 2,
##						     r.width() - 6,
##						     r.height() - 2,
##						     Qt.AlignLeft | Qt.AlignTop,
##						     d['link_code'] or '')
##			fontColor = QtGui.QColor(155,155,155)
##			painter.setPen(fontColor.toRgb())
##			painter.drawText(r.x() + 2,
##						     r.y() + 22,
##						     r.width() - 6,
##						     r.height() - 2,
##						     Qt.AlignLeft | Qt.AlignTop,
##						     '(%s)' % d['projectname'])
##		else:
##			if r.height()<30 and colConfigX.code in ('start_date','due_date'):
##				# cheap hack - dont draw both lines of text when row height is < 30
##				value = value.split('\n')[0]

class IconTextDelegate_scaleIcon(IconTextDelegate):
	def _doPaint(self, painter, icon, value, x, y, width, height, iconPos, textPos,
		              itemX, colConfigX, rowDataX, cellDataX, drawText=True, rect=None):
			if width <= self._narrowColumn_iconOnly:
				icon = cellDataX.get('pixmap_big')
				if icon:
					# Show icon in middle of volumn
					iconPos = (x + (width - icon.rect().width()) // 2, y + 2)
					if self._narrowColumn_textBelow:
						textPos = (x+2, y + icon.rect().height() + 2)
					else:
						drawText = False
				else:
					textPos = iconPos

			if icon:
				painter.drawPixmap(iconPos[0], iconPos[1], icon)
			if drawText:
				painter.drawText(textPos[0], textPos[1], width-2, height-2,
			                     Qt.AlignLeft | Qt.AlignTop, value)
			painter.restore()