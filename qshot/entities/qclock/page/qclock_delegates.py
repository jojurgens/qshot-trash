import datetime as dt
from qshot import qgrid
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.widgets.lineEdit2 import FunkyFloatEdit
import qshot.gui.columns.icon_columns as icon_columns


class DayDelegate(qgrid.delegates.BaseDelegate):
	def __init__(self, *args, **kwargs):
		super(DayDelegate, self).__init__(*args, **kwargs)

		self._colors = {
		    'darkGrey': QtGui.QColor('darkgrey'),
		    'black': QtGui.QColor('black'),
		    'green': QtGui.QColor('pink'),
		    'orange':   QtGui.QColor('orange'),
		    'black':    QtGui.QColor(1,1,1),
		    'darkgreen':   QtGui.QColor(40, 100, 40),
		    'orange':   QtGui.QColor('orange'),
		    'yellow':   QtGui.QColor('yellow'),
		    'grey200':  QtGui.QColor(200,200,200),
		    'darkGrey': QtGui.QColor('darkgrey')
		}

	def getColors2019(self, painter, option, index, columnConfig,
                     itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
		fontColor, bgColor = qgrid.delegates.BaseDelegate.getColors2019(self, painter, option, index, columnConfig,
	                                                                    itemX, colConfigX, rowDataX, cellDataX)
		if columnConfig.code in rowDataX['days']:
			day = rowDataX['days'][columnConfig.code]
			if day['date'] == dt.date.today():
				# highlight current day
				fontColor = self._colors['yellow']
		return fontColor, bgColor

	def paintText2019(self, *args, **kwargs):
		kwargs['horizontalAlign'] = Qt.AlignRight
		kwargs['verticalAlign'] = Qt.AlignVCenter
		return qgrid.delegates.BaseDelegate.paintText2019(self, *args, **kwargs)

	def sizeHint(self, option, index):
		if index.internalPointer().isGroupingRow: # This must be at beginning of all sizeHint methods
			return QtCore.QSize(1, self._groupRow_height)
		return QtCore.QSize(1, 40) # self.delegateConfig['delegateRowHeight']

	def createEditor(self, parent, option, index):
		if index.internalPointer().isGroupingRow:
			return

		if not self.editable:
			# Create a none-editable text editor so that user can copy the contents
			return super(DayDelegate, self).createEditor(parent, option, index)

		self.editor = FunkyFloatEdit(parent)
		self.editor.setCursor(QtCore.Qt.SizeVerCursor)
		self.editor.setAlignment(Qt.AlignRight|Qt.AlignVCenter|Qt.AlignTrailing)

		self.editor.setMinimum(0)
		self.editor.setMaximum(999999 if 'dev' in __file__ else 24)
		self.editor.setButtonSymbols(QtGui.QAbstractSpinBox.NoButtons)

		self.parent().isEditing = True # must be included in all createEditor methods
		return self.editor

	def setModelData(self, editor, model, index):
		if not self.editable:
			return
		value = editor.value()
		model.setData(index, value, QtCore.Qt.EditRole)



class IconDelegate(icon_columns.IconTextDelegate):

	def _doPaint(self, painter, icon, value, x, y, width, height, iconPos, textPos,
		              itemX, colConfigX, rowDataX, cellDataX, drawText=True, rect=None):
		if width <= self.narrowColumn_iconOnly:
			icon = cellDataX.get('pixmap_big', cellDataX.get('pixmap'))
			if icon:
				# Show icon in middle of volumn
				iconPos = (x + (width - icon.rect().width()) / 2, y + 2)
				if self.narrowColumn_textBelow:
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