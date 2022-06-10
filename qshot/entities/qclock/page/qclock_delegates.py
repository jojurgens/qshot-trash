import datetime as dt
from qshot import qgrid
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.widgets.lineEdit2 import FunkyFloatEdit
import qshot.gui.columns.icon_columns as icon_columns
from qshot.apps.qclock.config import SHOW_COMMENT_POPUP

class HoursDelegate(qgrid.delegates.BaseDelegate):
	def __init__(self, *args, **kwargs):
		super(HoursDelegate, self).__init__(*args, **kwargs)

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
		    'grey150':  QtGui.QColor(150,150,150),
		    'darkGrey': QtGui.QColor('darkgrey')
		}

	def createEditor(self, parent, option, index):
		if index.internalPointer().isGroupingRow:
			return

		if not self.editable:
			# Create a none-editable text editor so that user can copy the contents
			return super(HoursDelegate, self).createEditor(parent, option, index)

		editor = FunkyFloatEdit(parent)
		editor.setCursor(QtCore.Qt.SizeVerCursor)
		editor.setAlignment(Qt.AlignRight|Qt.AlignVCenter|Qt.AlignTrailing)

		editor.setMinimum(0)
		editor.setMaximum(999999 if 'dev' in __file__ else 24)
		editor.setButtonSymbols(QtGui.QAbstractSpinBox.NoButtons)

		self.parent().isEditing = True # must be included in all createEditor methods
		return editor

	def setEditorData(self, editor, index):
		self._log.debug('')
		if self.parent().QMODELINDEX_BURN_IN_HELL:
			print('QMODELINDEX_BURN_IN_HELL')
			editor.hide()
			return
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		value = cellDataX.get('edit', cellDataX['value']) or 0
		editor.setValue(value)

	def setModelData(self, editor, model, index):
		if not self.editable:
			return
		value = editor.value()
		model.setData(index, value, QtCore.Qt.EditRole)

	def getColors2019(self, painter, option, index, columnConfig,
                     itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
		args = {k: v for k, v in locals().items() if k!='self'}
		fontColor, bgColor = qgrid.delegates.BaseDelegate.getColors2019(self, **args)
		if rowDataX.get('fm_activity_ended'):
			fontColor = self._colors['grey200']
		return fontColor, bgColor

class DayDelegate(HoursDelegate):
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

	def createEditor(self, parent, option, index):
		editor = super(DayDelegate, self).createEditor(parent, option, index)
		editor.setFocusPolicy(Qt.StrongFocus)
		if SHOW_COMMENT_POPUP:
			popup = self.parent().editorPopup
			if popup.isVisible():
				popup.hide(save=True)
				editor.close()
				return
			from qshot.apps.qclock.gui import comment_popup
			comment_popup.showPopup(self, parent, option, index, editor)
		return editor

	def _onCloseEditor(self, editor, endEditHint):
		box = getattr(self.parent(), 'editorPopup', None)
		if box and not box.isUnderCursor():
			box.hide()
		##if box:
		##	mousePos = QtGui.QCursor.pos()
		##	if not box.geometry().contains(mousePos):
		##		box.hide()
		##	print('box:    %s' %  (box.geometry()))

		bubble = getattr(self.parent(), 'bubblePopup', None)
		if bubble and not bubble.isUnderCursor():
			bubble.hide()
		##if bubble:
		##	mousePos = QtGui.QCursor.pos()
		##	if not bubble.geometry().contains(mousePos):
		##		bubble.hide()
		##	print('bub:    %s' %  (bubble.geometry()))
		##print('mouse:  %s' %  ( mousePos))


		super(DayDelegate, self)._onCloseEditor(editor, endEditHint)


		#print('box:  %s' %  box.geometry())
		#print('curs: %s' %  mousePos)
		#print(box.geometry().contains(mousePos))
		#import qshot.apps.qclock.scratch as fuck; reload(fuck)
		#fuck.onCloseEditor(self, editor, endEditHint)
		#super(DayDelegate, self)._onCloseEditor(editor, endEditHint)
		##box = getattr(self.parent(), 'editorPopup', None)
		##if bo
		##print('_onCloseEditor')
		##focusedWidget = QtGui.QApplication.focusWidget()
		##widgetUnderCursor = QtGui.QApplication.widgetAt(QtGui.QCursor.pos())
		##if widgetUnderCursor:
		##	print('widgetUnderCursor: %s' % widgetUnderCursor.objectName() or widgetUnderCursor)
		##if focusedWidget:
		##	print('Focused: %s' % focusedWidget.objectName() or focusedWidget)
		##	if 'CommentPopup' not in focusedWidget.objectName():
		##		box = getattr(self.parent(), 'editorPopup', None)
		##		if box:
		##			box.hide()
		##super(DayDelegate, self)._onCloseEditor(editor, endEditHint)

	def paintText2019(self, *args, **kwargs):
		kwargs['horizontalAlign'] = Qt.AlignRight
		kwargs['verticalAlign'] = Qt.AlignVCenter
		return qgrid.delegates.BaseDelegate.paintText2019(self, *args, **kwargs)

	def sizeHint(self, option, index):
		if index.internalPointer().isGroupingRow: # This must be at beginning of all sizeHint methods
			return QtCore.QSize(1, self._groupRow_height)
		return QtCore.QSize(1, 40) # self.delegateConfig['delegateRowHeight']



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