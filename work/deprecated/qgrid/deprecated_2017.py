from __future__ import print_function
from __future__ import division
from qshot.qsix import range2
class TreeItem(object):
	# 2016 - FastGrid branch has insertChildren method here
	def insertItem(self, item, parent=None, position=None):
		# 2016-01-02 - we DONT use standard TreeItem.insertChildren method
		if position is None:
			position = parent.childCount()
		if position < 0 or position > len(self.childItems):
			return False

		self.childItems.insert(position, item)
		if parent:
			item.parentItem = parent
		return item


	def appendChild(self, item):
		if not item:
			item
		self.childItems.append(item)

class _TreeModelCore:
	def setData(self, index, newValue, role):

#		if qsconfig.PRINT_SETTING_DATA:
#			print '$edit: model.setData 1'
#		# fastgrid removed
#		"""
###-		if role == Qt.FontRole: # why? probably bullshit
###-			font = QtGui.QFont()
###-			font.setPointSize(26)
###-			font.setBold(True)
###-			return font"""

		if role != Qt.EditRole:
			return False

		treeItem = self.getItem(index, 'setData') # TreeItem
		cell = treeItem.getRowCell(index)
		#cellData = self.getItem(index).itemData[index.column()]
		if qsconfig.PRINT_SETTING_DATA:
			print('$edit: model.setData 2')

		valid, newValue, message = cell.validate(newValue)
		if qsconfig.PRINT_SETTING_DATA:
			print('$edit: model.setData 3')
		if not valid:
			QtGui.QMessageBox.warning(self.controller.VIEW, 'Validation Error',
			                          message, QtGui.QMessageBox.Ok)
			return
		if qsconfig.PRINT_SETTING_DATA:
			print('$edit: model.setData 4')

		if cell.value_edit == newValue:
			return False
		if qsconfig.PRINT_SETTING_DATA:
			print('$edit: model.setData 5')

		# qshot specific - extract

		# Emit the data changed signal, which will be picked up by someone...?
		self.__debug('emit DATA_EDITED')
		self.DATA_EDITED.emit(colConfigX,  rowDataX, newValue, int(time.time()))
		if qsconfig.PRINT_SETTING_DATA:
			print('$edit: model.setData 6')

		# todo: wait for ok signal from EntityPage, *then* do the insert?
		# task deprecate
		# TODO: Set value here; Wait for signal when thing is saved for real
		if cell._columnConfig.datatype not in ('task', 'task2'):
			# todo: Need setValue method on cell that can take value as argument
			cell.value = newValue
			cell.setCellData()
			self.dataChanged.emit(index, index)
		if qsconfig.PRINT_SETTING_DATA:
			print('$edit: model.setData 7')

		return True

class TreeView(QtGui.QTreeView, _ViewBase, _GroupingMixin, _ResizeImage_mixin):
	def __init__():


		# Eh... I don't quite remember what these onCollapse/onExpand slots were
		# supposed to do - probably expand children when multi grouping. They made Qt
		# go completely crazy, with onExpandCollapse() getting called thousands of
		# times. Look in the Git log for the original code - 2017-10-20.
		##self.collapsed.connect(self.onCollapse)
		##self.expanded.connect(self.onExpand)

		# DELEGATE_DRAW_GRID is an attempt at painting the grid only once,
		# rather than on every cell, but it ain't working  properly
		if not DELEGATE_DRAW_GRID:
			self._paintEventTest = {'yellowPen': QtGui.QPen(QtGui.QColor('yellow')),
				                    'color': QtGui.QColor('grey'),
				                    'greyPen': QtGui.QPen(QtGui.QColor(47,47,47)),
			                        'courier': QtGui.QFont('courier'),
			                        'timing': ''}
			self._paintEventTest['greyPen'].setWidthF(0.8)

		if qshotConfig.FLICKCHARM:
			import qshot.qt.gpl.flickcharm.flickcharm as flickcharm
			charm = flickcharm.FlickCharm()
			charm.activateOn(self)
			self.setVerticalScrollMode(QtGui.QAbstractItemView.ScrollPerPixel)


	if not DELEGATE_DRAW_GRID:
		def paintEvent(self, event):
			if event.type() == QtCore.QEvent.Paint:
				scratch.treeViewPaintEvent(self, event, TreeView)
				#scratch.treeViewPaintDebug(self, event, TreeView)
			else:
				super(TreeView, self).paintEvent(event)

	def drawRow(self, painter, styleopt, index):
		# Quick test of drawing stuff on top of the grid, spanning multiple cells.
		# This may be used for a lot of stuff in the future
		if index.data(Playlist.RoleQueryIsPlaying).toBool():
			styleopt = QtGui.QStyleOptionViewItem(styleopt)  # Make a copy.
			styleopt.font.setItalic(True)

		QtGui.QTreeView.drawRow(self, painter, styleopt, index)

		#if index.data(Playlist.RoleQueryIsCurrent).toBool():
		painter.save()
		r = styleopt.rect
		w = sum(self.columnWidth(x) for x in range2(self.header().count()))
		painter.setPen(QtGui.QColor('green'))
		painter.drawRect(r.x(), r.y(), w-1, r.height()-1)

		painter.fillRect(r.x()+125, r.y()+20, 150, r.height()-40, QtGui.QColor('blue'))
		painter.setPen(QtGui.QColor('white'))
		painter.drawText(r.x()+135, r.y()+30, 'Boom shackalacka')
		painter.restore()


	# GLP https://github.com/Bertram25/ceed/blob/e16c94e0095bcb0245c6ad2f82a14cd60a1811b8/ceed/propertytree/ui.py
	def drawRow(self, painter, option, index):
		"""Draws grid lines and draws alternating background colours, depending on the category.
		"""
		#self.paintAlternatingRowBackground(self, self.originalBackgroundColour, painter, option, index)

		# Calling the regular draw function
		super(TreeView, self).drawRow(painter, option, index)

		# Using a grey colour for the grid
		gridColor = QtGui.QColor(41, 41, 141)
		# setup a pen
		gridPen = QtGui.QPen(gridColor)
		# x coordinate to draw the vertical line (between the first and the second column)
		colX = self.columnViewportPosition(1) - 1

		# save painter state so we can leave it as it was
		painter.save()
		painter.setPen(gridPen)
		# Check if this is a category ( spanning the whole row )
		isCategory = self.isFirstColumnSpanned(index.row(), index.parent())
		# do not draw verticals on spanned rows (i.e. categories)
		painter.drawLine(option.rect.x(), option.rect.bottom(), option.rect.right(), option.rect.bottom())
		if not isCategory:
			painter.drawLine(colX, option.rect.y(), colX, option.rect.bottom())
		# aaaand restore
		r = option.rect
		painter.fillRect(r.x()+125, r.y()+20, 150, r.height()-40, QtGui.QColor('blue'))
		painter.setPen(QtGui.QColor('white'))
		painter.drawText(r.x()+135, r.y()+30, 'Boom shackalacka')
		painter.restore()
		painter.restore()

class _TreeViewHeader:
	def paintSection(self, painter, rect, logicalIndex):
		gradient = QtGui.QLinearGradient (QPointF(rect.topLeft()),QPointF(rect.bottomLeft()))
		pen =	QtGui.QPen(QtGui.QColor(44,44,44))
		u,m,d = 67, 70, 59
		gradient.setColorAt(0, QtGui.QColor(u,u,u))
		#gradient.setColorAt(0.3, QtGui.QColor(m,m,m))
		gradient.setColorAt(1, QtGui.QColor(d,d,d))

		painter.fillRect(rect,QBrush(gradient))
		painter.setPen(pen)

		lines = []

		x,y,r,b = rect.x(), rect.y(), rect.right(), rect.bottom()

		lines.append(QtCore.QLine(x, y, x, b)) # left down
		lines.append(QtCore.QLine(r, y, r, b)) # right down
		lines.append(QtCore.QLine(x, y, r, y)) # top
		lines.append(QtCore.QLine(x, b, r, b)) # bottom

		painter.drawLines(lines)
		pen =	QPen(QtGui.QColor(214,214,214))
		painter.setPen(pen)

		offsetX = 4
		icon = self.parent().CONTROLLER.COLUMNS.get(logicalIndex).headerIcon
		#self.model().headerData(logicalIndex, Qt.Vertical, Qt.DecorationRole)
		text = self.model().headerData(logicalIndex, Qt.Horizontal)
		if icon:
			if rect.width() <= 30:
				offsetX = 8
			pos = (16 - icon.height()) // 2
			painter.drawPixmap(x+offsetX, y+4+pos, icon)
			offsetX = icon.width() + 6
			if rect.width() > 30:
				painter.drawText(QRectF(x+offsetX,y+4, rect.width()+[666,0][_DOUBLE_HEADER], 20),text)
		else:
			painter.drawText(QRectF(x+offsetX,y+4, rect.width()+[666,0][_DOUBLE_HEADER], 40), text)






# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------

# icons are non-resizable images. Just draw it

"""
# Tried to load thumbnails in thread, but it crashes quite a lot, and the delay
# for each thumbnail is annoying. Try preloading in the background instead
BACKGROUND_IMAGE_LOAD = False
if BACKGROUND_IMAGE_LOAD:
	import time
	class PixThread(QtCo re.QTh read):
		loadedImage = QtCore.pyqtSignal(str, QtGui.QPixmap)
		def __init__(self, parent):
			super(PixThread, self).__init__(parent)
			self.queue = []
			self.done = []
			self.i = 0

		def run(self):
			while 1:
				if self.i < len(self.queue):
					tm = time.time()
					pixmap = QtGui.QPixmap(self.queue[self.i]) # shold we store this somewhere or keep redrawing?
					#prinxt round(time.time()-tm, 4),'    ',
					self.loadedImage.emit(self.queue[self.i], pixmap)
					self.i += 1
				else:
					time.sleep(0.1)
"""