"""
http://doc.qt.io/qt-4.8/qtreeview.html
http://doc.qt.io/qt-4.8/qtreeview-members.html

"""
# pyright: reportAttributeAccessIssue=false
# pyright: reportOptionalMemberAccess=false
# pyright: reportIncompatibleMethodOverride=false
# pyright: reportFunctionMemberAccess=false
# pyright: reportIndexIssue=false


from __future__ import division
from qshot.qsix import basestring, unicode, long, range2, map2

__all__ = ['TreeView', 'ListView', '_ViewBase']

import os, time
import json

import qshot
from qshot import loggers
from qshot import constants as c
import qshot.icons2 as qicons
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.QtGui import QTreeView

import qshot.config as qshotConfig
from qshot.lib.dicts import sdict
import qshot.qt.darkscheme

from . import menus
from . import delegates
from . import config as _qgrid_config
from . import config as _qgconf
from . import columns as qgrid_columns
from . import methods as qgrid_methods
from . import constants as qconst
from . import view_header
from . config import LOGLEVELS, REFACTOR_2024
from . import view_plugins

if qshot.TYPE_CHECKING:
	from qshot import qgrid

def _cast(cls, obj):
	# type: (...) -> TreeView
	return obj
# ==============================================================================

class _GroupingMixin(object):

	def _viewSetGrouping(self,
						 columns # type: list[dict]
						 ):#, refreshModel=True):
		"""
		Make a few changes to view when grouping

		`columns` may be something like `[{'collapse': False, 'column': u'value1', 'groupSort': [], 'rowSort': []}]`
		"""
		self = _cast(TreeView, self)
		self._log.debug('')
		self._setStupidHackColunmVisibilityThisDoesntFuckingWorkInQt5(True)
		self.setRootIsDecorated(True) # show expand/collapse arrows
		self.setUniformRowHeights(False)
		self.setIndentation(_qgconf.firstColIndentation)
		self.expandAll()
		self.spanAll(True)

	def setTaskGrouping(self, step, what):
		step, what = str(step), str(what)
		self._viewSetGrouping('task:%s/%s'%(step, what))

	def setGroupingOff(self):
		self._log.debug('')
		self = _cast(TreeView, self)
		self.setRootIsDecorated(False)
		self.setUniformRowHeights(True)
		self.setIndentation(0)
		self.spanAll(False)
		self._setStupidHackColunmVisibilityThisDoesntFuckingWorkInQt5(False)

	def _setStupidHackColunmVisibilityThisDoesntFuckingWorkInQt5(self, show):
		self = _cast(TreeView, self)

		def _setColumnWidth_signalsBlocked(width):
			self.blockSignals(True)
			self.setColumnWidth(0, width)
			self.blockSignals(False)

		columns = self.columns()
		firstColumn = columns.get(0) # type: qgrid.Column
		if firstColumn.code not in (_qgconf.firstColName, _qgconf.firstColNameDeprecated):
			return

		if show:
			groupLevelCount = len(self.CONTROLLER.gridGrouping())
			self.showColumn(_qgconf.firstColName)
			#width = _qgconf.firstColWidth
			#extraWidth = 10 if len(columns)==1 else 12
			#indentPerColumn = _qgconf.firstColAutoHide
			#self.setColumnWidth(0, (width + offsetPerGroupLevel + extraWidth))
			width = _qgconf.firstColWidth
			extraWidth = 0 #10 if len(columns)==1 else 12
			#if _qgconf.SUBCHILDREN_TEST and any([hasattr(x, 'subChildren') for x in self.model().store.allItems]):
			#	extraWidth += 25
			offsetPerGroupLevel = _qgconf.firstColIndentation * groupLevelCount

			_setColumnWidth_signalsBlocked(width + offsetPerGroupLevel + extraWidth)
		else:
			self.hideColumn(_qgconf.firstColName)
		"""
		else:
			if show:
				groupLevelCount = len(self.CONTROLLER.gridGrouping())
				width = _qgconf.firstColWidth
				extraWidth = 0#10 if len(columns)==1 else 12
				#if _qgconf.SUBCHILDREN_TEST and any([hasattr(x, 'subChildren') for x in self.model().store.allItems]):
				#	extraWidth += 25
				offsetPerGroupLevel = _qgconf.firstColIndentation * groupLevelCount
				_setColumnWidth_signalsBlocked(width + offsetPerGroupLevel + extraWidth)
			else:
				_setColumnWidth_signalsBlocked(1)
		"""

	def spanAll(self, state):
		"""Span all top level entries (grouping rows)."""
		self = _cast(TreeView, self)
		model = self.model()

		def iterChildren(self, parentIndex):
			model = self.model() # type: qgrid.TreeModel
			rowCount = model.rowCount(parentIndex)
			for rowNum in range2(rowCount):
				# Removed bunch of debug printing from here - 072282f69e1320dc1a69ab45f2f6c149a58071a7
				childIndex = model.index(rowNum, 0, parentIndex, caller='View.spanAll-1')
				childItem = childIndex.internalPointer() # type: qgrid.TreeItem # type: ignore
				childCount = childItem.trChildCount()
				if childCount:
					for x in iterChildren(self, childIndex):
						self.setFirstColumnSpanned(x.row(), parentIndex, True)
				else:
					yield childIndex

		for g1_rowNum in range2(model.rowCount(QtCore.QModelIndex())):

			g1_index = model.index(g1_rowNum, 0, caller='View.spanAll-2')
			item_g1  = g1_index.internalPointer() # type: qgrid.TreeItem # type: ignore

			if item_g1.isGroupingRow:
				self.setFirstColumnSpanned(g1_rowNum, QtCore.QModelIndex(), True)

				for g2_rowNum in range2(model.rowCount(g1_index)):
					g2_index = model.index(g2_rowNum, 0, g1_index, caller='View.spanAll-3')
					item_g2  = g2_index.internalPointer() # type: qgrid.TreeItem # type: ignore
					if item_g2.isGroupingRow:
						self.setFirstColumnSpanned(g2_rowNum, g1_index, True)

					for g3_rowNum in range2(model.rowCount(g2_index)):
						g3_index = model.index(g3_rowNum, 0, g2_index, caller='View.spanAll-4')
						item_g3  = g3_index.internalPointer() # type: qgrid.TreeItem # type: ignore
						if item_g3.isGroupingRow:
							self.setFirstColumnSpanned(g3_rowNum, g2_index, True)

	def expandGroups(self, matchText=''):
		self._log.debug('')
		self = _cast(TreeView, self)

		indexes = self.getIndexes('expandGroups')
		for index in indexes:
			self.expand(index)

	def collapseGroups(self, matchText=''):
		self._log.debug('')
		self = _cast(TreeView, self)

		if qshot.qt.QT_VERSION=='PySide2':
			# Seems only collapseAll works in PySide2. Using that is okay, except it
			# will also collapse children of the top items, which is usually overkill
			self.collapseAll()
		else:
			indexes = self.getIndexes('collapseGroups')
			for index in indexes: # [idx.internalPointer().isGroupingRow for idx in indexes]
				self.collapse(index)

# ==============================================================================

class _DragDropMixin(QtCore.QObject):

	def _mousePressEvent(self, event):
		"""Start drag and drop operation."""
		self = _cast(TreeView, self)

		indexAt = self.indexAt(event.pos())
		itemAt = indexAt.internalPointer()
		self._selectedOnMousePress = [item.sourceData['id']
		                              for item in self.getSelectedItems()
		                              if not item.isGroupingRow]

		if self.isDraggable(event, indexAt, itemAt):
			"""
			If clicked row is among those already selected, do not change
			selection, so that all selected rows will be dragged.
			If another set of rows are selected than the one clicked,
			change selection to clicked row."""
			selectedIndexes = self.getSelectedIndexes('_DragDropMixin._mousePressEvent')
			selectedRows = [x.row() for x in selectedIndexes]
			if indexAt.row() not in selectedRows:
				# Select the row
				self._log.debug('clicked draggable area; select clicked row (call mouseClickEvent %s/%s)' % (indexAt.row(), selectedRows))
				# Calls to super mousePressEvent have to go through QTreeView/QListView
				# classes because PySide
				self._super_mousePressEvent(event)
##				selectedIndexes = [indexAt]
			else:
				self._log.debug('clicked draggable area; SKIP mouseClickEvent %s/%s' % (indexAt.row(), selectedRows))

			self._drag = {
				'mouseDown': True,
				'indexAt': indexAt,
				'itemAt': -1,
				'isDragging': False
			}
		else:
			# Calls to super mousePressEvent have to go through QTreeView/QListView
			# classes because PySide
			self._super_mousePressEvent(event)

		if self._popupMessage and self._popupMessage.showWhileMouseDown: # middlemouse Release didnt work,so just kill it now
			self._popupMessage.hide()
			self._popupMessage.showWhileMouseDown = False

		# Activate editor immediately if clicking with left button and
		# `singleClick` is True on clicked column
		if event.button() == Qt.LeftButton and indexAt.isValid():
			columnConfig = itemAt.trColumnConfig(indexAt)
			if itemAt and not itemAt.isGroupingRow:
				if columnConfig.get('showMenuOnSingleClickWhenMultipleSelected'):
					self.contextMenu(None)
				if columnConfig.code == 'PLACEHOLDER':
					raise TypeError('placeholder')
				elif columnConfig.singleClick:
					self.edit(indexAt)

		# Emit mousePressed *after* super().mousePressEvent has been called
		# This is used by Note grid's status menu
		if not _qgrid_config.CRASHY.disableMousePressSignalsFromView:
			self.mousePressed.emit(event)

	def _getRowDataStupidDebug(self, index, item, colConfigX, rowDataX, cellDataX):
		if REFACTOR_2024.use_item_getRowData:
			colConfigX2, rowDataX2, cellDataX2 = item.rowInfo(index2017=index, caller='_getRowDataStupidDebug')
			assert colConfigX is colConfigX2
			assert rowDataX is rowDataX2
			assert cellDataX == cellDataX2 # not assert is!

	def _mouseMoveEvent(self, event):
		"""If mouse is over thumbnail's drag area, start drag and drop operation
		OR show ForbiddenCursor."""
		self = _cast(TreeView, self)

		# PySide fix: slots are overridden on QTreeView/QListView classes, which call this
		self = _cast(TreeView, self)
		_CRAZYLOG = False

		# This is pointless until we know for sure if file exists
		self.__class__._last_under_mouse = [self]
		#previousUnderCursor = self._underCursor

		if self._drag['mouseDown'] and not self._drag['isDragging']:
			self._startDragging(event)
			self._drag['isDragging'] = True
		else:
			self._super_mouseMoveEvent(event)

			indexAt = self.indexAt(event.pos())
			if not indexAt:
				indexAt = self.indexAt(self.cursor().pos())
			if not indexAt:
				if _CRAZYLOG:
					print('not indexAt', self.cursor().pos())
				return

			itemAt = indexAt.internalPointer() # type: qgrid.TreeItem
			if itemAt and not itemAt.isGroupingRow:

				if REFACTOR_2024.use_item_getRowData:
					item2, colConfigX, rowDataX, cellDataX = itemAt.rowObject.getRowData(indexAt)
					assert item2 is itemAt
					self._getRowDataStupidDebug(indexAt, itemAt, colConfigX, rowDataX, cellDataX)
				else:
					colConfigX, rowDataX, cellDataX = itemAt.rowInfo(index2017=indexAt, caller='Model.data') # deprecating, or at least not use internally

				if colConfigX.datatype=='bool':
					# FixMe: Having to emit dataChanged constantly while hovering
					# checkbox columns - otherwise, cell may not refresh when
					# mouse leaves hover area
					if qshot.qt._QT5:
						self.model().dataChanged.emit(indexAt, indexAt, [Qt.DisplayRole])  # type: ignore
					else:
						self.model().dataChanged.emit(indexAt, indexAt)  # type: ignore

				if self.gridConfig['enableDragXXX'] and self.isDraggable(event, indexAt, itemAt):
					if self.isInDragArea(indexAt):
						self._currentCursor = self.cursor()
						self.setCursor(Qt.OpenHandCursor)
					else:
						self.setCursor(Qt.ArrowCursor)
				else:
					self.setCursor(Qt.ArrowCursor)

				if not itemAt or itemAt.isGroupingRow:
					self._underCursor['column'] = colConfigX
					self._underCursor['index'] = indexAt
					self._underCursor['data'] = None
					self._underCursor['rowData'] = None
				else:
					if colConfigX.datatype=='filmstrip' or self._isListView:
						# Emit dataChanged, so that the filmstrip updates (perhaps we can use repaint?)
						# FixMe: Should only emit from ListView if we actually have a filmstrip
						if qshot.qt._QT5:
							self.model().dataChanged.emit(indexAt, indexAt, [Qt.DisplayRole])  # type: ignore
						else:
							self.model().dataChanged.emit(indexAt, indexAt)  # type: ignore
					self._underCursor['column'] = colConfigX
					self._underCursor['index'] = indexAt
					self._underCursor['data'] = cellDataX
					self._underCursor['rowData'] = rowDataX

				if _CRAZYLOG:
					print("'%s' default: %s, grid: %s, col: %s"
						% (colConfigX.code,
						   _qgrid_config.HTML_HEADERS['highlight'],
						   self.gridConfig['htmlHeaders'].get('highlight'),
						   colConfigX.htmlHeaders.get('highlighgt')))

				if (
					_qgrid_config.HTML_HEADERS['default']
					or colConfigX.htmlHeaders
					or self.gridConfig['htmlHeaders']
					) and hasattr(self, 'header'):
					#cellUncerCursorChanged =  (
					#   previousUnderCursor
					#    and self._underCursor
					#    and previousUnderCursor['column'].code != self._underCursor['column'].code
					#)
					#if cellUncerCursorChanged:
					self.header().repaint()

		if self._resizeHelper and self._resizingColumns:
			self._resizeHelper._updateThumbnailSize()

		if _qgrid_config.PAINT_GRIDLINE_CELL_UNDERCURSOR:
			self.repaint()

	def _startDragging(self, event):
		self = _cast(TreeView, self)

		indexAt = self._drag['indexAt']
		selectedIndexes = self.getSelectedIndexes('_DragDropMixin._startDragging')

		if indexAt.row() not in [x.row() for x in selectedIndexes]:
			print('SELECT DRAG ROW: %s' % indexAt.row())
			itemAt = indexAt.internalPointer()
			if not itemAt:
				self.stopDrag()
				return
			indexes = [indexAt]
			slected = [itemAt.sourceData] # Gallery fail 2021-09-07
		else:
			indexes = self._getTooMuchSelectionData()
			slected = [x.sourcedata for x in indexes]

		if not slected:
			return

		mimeData, pixmap = self._setMimeData(slected, indexAt)
		if mimeData is None:
			return
		# create the drag
		drag = QtGui.QDrag(self)
		drag.setMimeData(mimeData) # type: ignore # PyQ5 bla ba
		drag.setPixmap(pixmap)
		drag.exec_(Qt.CopyAction, Qt.CopyAction)

	def _setMimeData(self, slected, indexAt):
		# type: (list[dict], QtCore.QModelIndex) -> tuple[QtCore.QMimeData, QtGui.QPixmap]
		"""This method is completely refactored in the dnd branch"""
		import qshot.gui.pages.qgrid_dragdrop as dnd
		from qshot.gui.main_config import _DRAGDROP_GLOBAL_PREFS_HACK as dragOptions

		pixmap = self._getDragImage(slected, indexAt)
		mimeData = QtCore.QMimeData()

		# This will tell the drop handlers that drop originates from Qshot
		# (meaning it's not files,  text from another application, or similar)
		mimeData._setData_py23('application/qgrid_dragdrop', qshot.__version__)

		# Store selection data as pickle
		selectionData = []
		for row in slected:
			cleaned = {}
			for k, v in row.items():
				if v is None or isinstance(v, (dict, list, tuple)):
					continue
				elif isinstance(v, (int, float, long, basestring, bool)):
					cleaned[k] = v
				else:
					cleaned[k] = unicode(v)
			selectionData.append(cleaned)

		mimeData.setData(
			'droppedEntities',
			json.dumps(selectionData).encode('utf-8')
		)

		# We store the object id for this grid, so that we can reject dropEvents
		# originating from the same grid
		mimeData._setData_py23('dragSource', id(self))


		# Bit redundant, but hey...
		entity_type = slected[0]['entity_type']
		mimeData._setData_py23('entity_type', entity_type)

		##if not (entity_type in ('Shot', 'Take', 'Version')
		##        and dragOptions['Shot']=='nukeReadNode'):
		##	# Set text to entity code, so that we can drag drop into mails etc
		##	# Note that if urls are added to the MimeData, that takes precedense
		##	mimeData.setText(', '.join([x['code'] for x in slected]))

		# In addition to various Qshot data, we will add files (usually
		# thumbnails or version frames) or Nuke ReadNodes
		if entity_type=='Asset':
			qshot_pyfile = self._getQshotDataText(slected)
			mimeData.setUrls([QtCore.QUrl.fromLocalFile(qshot_pyfile)])

		if entity_type in ('Shot', 'Take', 'Version'):
			#if dragOptions['Shot']=='nukeReadNode':
			#	text = dnd._setupNukeDrag(entity_type, slected)
			#	mimeData.setText(text)
			#else:
			files = dnd._setupVersionDragFiles(entity_type, dragOptions['Shot'],
											   slected)
			if files:
				mimeData.setUrls(map2(QtCore.QUrl.fromLocalFile, files))

		elif entity_type == 'Movie':
			paths = [os.path.normpath(x['path_base']) for x in slected]
			mimeData.setUrls(map2(QtCore.QUrl.fromLocalFile, paths))

		elif entity_type == 'Assetfile':
			from qshot.api import gallery as api_gallery
			paths = api_gallery.get_paths(slected)
			paths = map2(os.path.normpath, paths)
			mimeData.setUrls(map2(QtCore.QUrl.fromLocalFile, paths))

		# Removed a lot of filthy hack code to drag'n drop assets into Maya.
		# This has to be redone in a more professional way that works with QLoad.
		# Last version of code in Git 8f115e27a94d6bc45e16c601bf7c7312a20edc3c

##		# trying in a new way - drag drop qshot json data to Maya/Nuke:
##		qshotJson = self._getQshotDataText(slected)
##		mimeData.setText(qshotJson)
		return mimeData, pixmap

	def _getQshotDataText(self, slected):
		import qshot.actions.drag_data as dr
		return dr.getMayaDragData(slected)

	def _getDragImage(self, slected, indexAt):
		"""This method is mega refactored in the dnd branch"""
		QImage, QPainter, QRect, QColor = (QtGui.QImage, QtGui.QPainter,
		                                   QtCore.QRect, QtGui.QColor)
		offsetIncrease_X = 3
		offsetIncrease_Y = 3
		thumbnails = []
		for x in slected:
			try:
				thumbnails.append(x['thumbnail']['thumbnail_path'])
			except:
				pass # Just to avoid as lot of checking

		if not thumbnails:
			thumbnails = [qshot.environment.STORAGE + '/misc/placeholders/square_163.png']
		elif '%' in thumbnails[0]:
			thumbnails = [t % 128 for t in thumbnails if t]

		thumb1 = QImage(thumbnails[0])

		# Maya fail - https://github.com/qvistenanimation/qshot/issues/93
		##TypeError: 'PySide2.QtGui.QImage.scaled' called with wrong argument types:
		##	PySide2.QtGui.QImage.scaled(int, int, int)
		##	Supported signatures:
		##	PySide2.QtGui.QImage.scaled(PySide2.QtCore.QSize, PySide2.QtCore.Qt.AspectRatioMode = Qt.IgnoreAspectRatio, PySide2.QtCore.Qt.TransformationMode = Qt.FastTransformation)
		##	PySide2.QtGui.QImage.scaled(int, int, PySide2.QtCore.Qt.AspectRatioMode = Qt.IgnoreAspectRatio, PySide2.QtCore.Qt.TransformationMode = Qt.FastTransformation)
		if qshot.qt._PYSIDE2:
			thumb1 = thumb1.scaled(128, 96, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
		else:
			thumb1 = thumb1.scaled(128, 96, Qt.IgnoreAspectRatio|Qt.SmoothTransformation)

		count = len(thumbnails)
		count = 5 if count>5 else count

		totalSize = (thumb1.width() + (offsetIncrease_X * (count-1)),
	                 thumb1.height() + (offsetIncrease_Y * (count-1)))

		image = QtGui.QImage(qicons.gui.transparent)
		image = image.scaled(*totalSize)

		painter = QPainter()
		painter.setOpacity(10)
		painter.begin(image)

		painter.setCompositionMode(QPainter.CompositionMode_Source)
		r = image.rect()
		imgRect = QtCore.QRect(r.x(), r.y(), totalSize[0], totalSize[1])
		painter.fillRect(imgRect, Qt.transparent)

		offsetX, offsetY = 0, 0
		for thumbnail_path in thumbnails:
			thumb = QImage(thumbnail_path)
			if qshot.qt.QT_VERSION=='PySide2':
				_qgrid_config.CRASHY.pysideThumbScaleFix
				thumb = thumb.scaled(QtCore.QSize(128, 96),
									 Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
			else:
				thumb = thumb.scaled(128, 96, Qt.IgnoreAspectRatio|Qt.SmoothTransformation)
				if _qgrid_config.CRASHY.pysideThumbScaleFix:
					# This is raised by PySide2, but not by PyQt4
					thumb = thumb.scaled(QtCore.QSize(128, 96),
										 Qt.IgnoreAspectRatio, Qt.SmoothTransformation)

			painter.setCompositionMode(QPainter.CompositionMode_SourceOver)
			painter.drawImage(offsetX, offsetY, thumb)

			offsetX += offsetIncrease_X
			offsetY += offsetIncrease_Y

		if len(slected) > 1:
			# draw a dark rectangle under attachment iconButtons
			#painter.setPen(QColor(255,255,255))
			#text = '%i items' % len(slected)
			box = QRect(
				imgRect.x() + (imgRect.width()  // 2 - 25) + (offsetIncrease_X * (count-1)),
				imgRect.y() + (imgRect.height() // 2 - 10) + (offsetIncrease_Y * (count-1)),
				45, 20
			)
			##pixmap1 = QtGui.QPixmap.fromImage(image)
			##box = QRect(pixmap1.width() - (totalSize[0] / 2) -25,
			##            pixmap1.height() - (totalSize[1] / 2) -10,
			##            45, 20)
			painter.fillRect(box, QColor(204, 232, 255, 200))

			painter.setPen(QtGui.QPen(QColor('black')))
			painter.drawText(box,
		                     Qt.AlignCenter | Qt.AlignCenter, '%i items' % len(slected))

		painter.end()
		pixmap = QtGui.QPixmap.fromImage(image)
		return pixmap

	def isInDragArea(self, indexAt, itemAt=None):#, event):
		"""
		The DragArea is the part of the row that can be clicked in order to
		initiate dragging a row. By default, this is the top 20 pixels of the
		thumbnail cell.
		"""
		self = _cast(TreeView, self)

		if isinstance(self, QtGui.QTreeView):
			itemAt = itemAt or indexAt.internalPointer()
			if not itemAt:
				return False
			if itemAt.trColumnConfig(indexAt).draggable:
				# whole cell is draggable
				return True
			if itemAt.isGroupingRow\
			   or itemAt.trColumnConfig(indexAt).datatype not in (None, '', 'filmstrip','thumbnail'):
				return False

		if not indexAt:
			return False
		rect = self.visualRect(indexAt)
		point = self.mapToGlobal(QtCore.QPoint(rect.x(), rect.y()))

		x,y, h = point.x(), point.y(), rect.height()

		if isinstance(self, QtGui.QTreeView):
			y += self.header().height()

		curPos = (self.cursor().pos())

		if h<100:
			return curPos.y() < y + 30 #or curPos.x() < x + 10
		elif h<200:
			return curPos.y() < y + 60 #or curPos.x() < x + 10
		else:
			return curPos.y() < y + 100 #or curPos.x() < x + 10

	def isDraggable(self, event, indexAt, itemAt):
		"""Returns True if currently selected cell can be dragged.

		Usually at least one of the following has to be true for a cell to be
		draggable:

		 * The view is a QListView.
		 * The middle mouse button is down.
		 * The user is hovering the upper 20 pixels of the thumbnail cell.
		 """
		self = _cast(TreeView, self)

		if not self.gridConfig['enableDragXXX']:
			return False
		if event.button() == Qt.MiddleButton:
			return True

		itemAt = indexAt.internalPointer()
		if not itemAt or itemAt.isGroupingRow:
			return False

		columnConfig = itemAt.trColumnConfig(indexAt, caller='View.isDraggable')
		if columnConfig.draggable:
			# whole cell is draggable
			return True

		isInDragArea = self.isInDragArea(indexAt, itemAt)

		if self._isListView and isInDragArea:
			return True
		return isInDragArea\
		       and itemAt.trColumnConfig(indexAt).datatype \
		       in ('filmstrip','thumbnail')

	def _dragAcceptable(self, event):
		self = _cast(TreeView, self)

		mimeData = event.mimeData() # type: QtCore.QMimeData
		draggedType = mimeData.data('entity_type').data().decode('utf-8')
		dragSource = mimeData.data('dragSource').data().decode('utf-8')

		try:
			pageType = self.CONTROLLER.page_type
		except:
			qshot.RAISE_HELL('self.CONTROLLER.page_type')
			pageType = self.CONTROLLER.gridConfig['config_page']['page_type']

		if dragSource == str(id(self)) and (draggedType, pageType) != ('Slate', 'Slate'):
			# Mouse is over view that drag originated from.
			return False
		elif mimeData.hasUrls():
			# Dragging files. Not all entity types accept this, but deal with later
			return True
		else:
			# hack - ned to set config for this in a smarter place
			if draggedType in self.gridConfig['acceptEntityDrop']:
				return True
			##if ((draggedType=='Asset' and pageType=='Shot')
			##    or (draggedType in ('Shot', 'Version') and pageType in ('Playlist', 'ShotGroup'))
			##	or (draggedType in ('Shot', 'Sequence') and pageType == 'Slate')):
			##	return True
		return False

	def _dragEvent(self, event):
		if self._dragAcceptable(event):
			event.accept()
		else:
			event.ignore()

	def stopDrag(self):
		self._drag = {
			    'mouseDown': False,
			    'indexAt': None,
			    'isDragging': False
			}

	def _dropEvent(self, event):
		"""This method is completely refactored in the dnd branch"""
		self = _cast(TreeView, self)

		if not self._dragAcceptable(event):
			return
		# Removed cheap hacks for drag'n dropping notes (4279fada9771ebf85793d4c820ec635983f956cb)

		filepaths = []
		for url in event.mimeData().urls():
			if isinstance(url, QtCore.QUrl): # probably dont need this
				urlString = url.toString()
				if 'http:' in urlString.lower() or 'https:' in urlString.lower():
					filename = self._downloadImage(urlString)
					if filename:
						filepaths.append(filename)
				else:
					localFile = url.toLocalFile()
					if not localFile:
						# QUrl.toLocalFile() just returns an empty string (in PySide and PyQt5)
						if qshot._PY3:
							import urllib.parse
							urllib.parse.unquote(urlString)
						else:
							import urllib
							localFile = urllib.unquote(urlString)
					if localFile:
						filepaths.append(localFile)
			else:
				filepaths.append(unicode(url.toLocalFile()))

		dataUnderCursor = None
		indexAt = self.indexAt(event.pos())
		if indexAt.isValid():
			item = indexAt.internalPointer()

			"""

			if REFACTOR_2024.use_item_getRowData:
				item2, colConfigX, rowDataX, cellDataX = itemAt.rowObject.getRowData(indexAt, itemAt)
				if REFACTOR_2024.use_item_getRowData_validate:
					colConfigX2, rowDataX2, cellDataX2 = itemAt.rowInfo(index2017=indexAt, caller='Model.data')
					assert itemAt is item2
					assert colConfigX is colConfigX2
					assert rowDataX is rowDataX2
					assert cellDataX == cellDataX2 # not assert is!
			else:
				colConfigX, rowDataX, cellDataX = itemAt.rowInfo(index2017=indexAt, caller='Model.data') # deprecating, or at least not use internally

			"""

			dataUnderCursor = item.rowInfo('row', index2017=indexAt, caller='_DragDropMixin._dropEvent') # deprecating, or at least not use internally

		droppedEntities = []
		if event.mimeData().hasFormat('droppedEntities'):
			# Drag originates from another qgrid
			droppedEntities = json.loads(
				event.mimeData().data('droppedEntities').data().decode('utf-8')
			)

		dropData = {
	        'droppedFiles': filepaths,
	        'droppedEntities': droppedEntities,
	        'entity_type': event.mimeData().data('entity_type').data().decode('utf-8')
	    }
		self._log.debug(
			'Received %i files, %i files'
			% (len(dropData['droppedFiles']), len(dropData['droppedEntities']))
		)
		self.receivedDropShit.emit(self, dataUnderCursor, dropData)

	def _downloadImage(self, url):
		message = (
			"Couldn't figure out image url.\n\n"
			"Try to right click the image in the browser and select"
			" 'Open image in new tab', then drag that image into Qshot."
			" If that doesn't work, save it to disk first. Or, simply take"
			" a screengrab of the image, right click and select 'Paste Thumbnail'"
		)
		app = qshot.get_app_strict(self)
		ext = url.lower().split('.')[-1]
		if ext not in ('png', 'jpg', 'jpeg', 'gif'):
			QtGui.QMessageBox.information(
				app.window, 'Error', message
			)
			return
		if qshot._PY3:
			from urllib.request import urlretrieve
		else:
			from urllib import urlretrieve
		import tempfile
		tempdir = tempfile.gettempdir()
		filename = url.split('/')[-1]

		try:
			urlretrieve(url, tempdir+'/'+filename)
		except:
			QtGui.QMessageBox.information(
				app.window, 'Error', message
			)
			return
		return tempdir+'/'+filename


# ==============================================================================

'''
class _ResizeImage_mixin(object):

	def onColumnResized(self, colnum, width, *x):
		# {x: v for x, v in self.getColumnWidths().items() if v not in (0, 50)}
		if LOGLEVELS['TreeView.onColumnResized']:
			self._log.nag2('onColumnResized')

		# todo: setting for whether grid has thumbnail or not
		imageColNum = self.resizableImage()
		if not imageColNum:
			return

		if not colnum==imageColNum['num']:
			return

		if not self.data():
			return

		self._updateThumbnailSize(imageColNum['num'])
		self._resizingColumns = True

	def _updateThumbnailSize(self, num=None):
		if LOGLEVELS['TreeView.thumbnail_resize']:
			self._log.nag('_updateThumbnailSize')

		column = None
		if num:
			column = self.columns().get(num)
		else:
			column = self.resizableImage()
			if column:
				num = column['num']
			else:
				return

		displayWidth, rowHeight, thumbSize = self.getInitialThumbnailSize()
		self.gridConfig['delegates'].update({
			'thumbnailWidth': displayWidth,
			'delegateRowHeight': rowHeight,
			'thumbSize': thumbSize
		})

		"""We've resized a thumbnail column (todo: check for this), so emit
		'layoutChanged' in order to redraw the gui (model.data is called with the
		SizeHint role when 'layoutChanged'; by default this only happens when
		initing the model)"""
		if _qgrid_config.SIGNALS:
			self.model()._emitLayoutChanged()

		"""Set resizingColumns to True while resizing columns. When dragging is
		done, the view.mouseMoveEvent will emit a final 'layoutChanged' signal, to
		ensure the gui is updated correctly (doesnt always happen when resizing
		thumbnail columns quickly)"""
		self._resizingColumns = False


	def getInitialThumbnailSize(self):
		column = self.resizableImage()
		columnWidth = int(self.columnWidth(column['num']))

		if any([c.code=='thumbnail' for c in self.columns().getHidden()]):
			return (columnWidth, self.gridConfig['delegates']['minimumRowHeight'], 1)

		minimumWidth = self.gridConfig['delegates']['minimumColumnWidth']# 35
		displayWidth = ((columnWidth >= minimumWidth) \
		                 and columnWidth or minimumWidth)
		if _qgrid_config.CINEMASCOPE_HACK:
			self.gridConfig['delegates']['thumbnailRatio'] = 2.39
		ratio = self.gridConfig['delegates']['thumbnailRatio']

		rowHeight = int(displayWidth / ratio)
		if rowHeight < self.gridConfig['delegates']['minimumRowHeight']:
			rowHeight = self.gridConfig['delegates']['minimumRowHeight']

		if displayWidth < (rowHeight * ratio):
			displayWidth = (rowHeight * ratio)

		thumbSize = self.getThumbnailSize(column, rowHeight)
		return displayWidth, rowHeight, thumbSize

	def getThumbnailSize(self,
						 column, # type: qgrid_columns.Column
						 rowHeight # type: int
						 ):
		if LOGLEVELS['TreeView.thumbnail_resize']:
			self._log.nag('getThumbnailSize')

		sizes = _qgrid_config.THUMBNAIL_SIZES[:]
		sizes = column.get('thumbnail_sizes', sizes)[:] # type: list # type: ignore
		sizes.reverse()

		assert rowHeight is not None
		#rowHeight = rowHeight or self.getRowHeight()

		for i, (width, height) in enumerate(sizes):
			if rowHeight >= height:
				if i != 0:
					return sizes[i-1][0]
				else:
					return sizes[i][0]
		return sizes[-1][0]

	def resizableImage(self):
		for c in self.columns():
			if c.datatype in ('thumbnail', 'filmstrip'):
				return c

'''
# ==============================================================================

class _ViewBase(_DragDropMixin):
	_last_under_mouse = [None]

	if 'dark' in qshot._GUI_STYLE:
		_focusColor = '87,102,124'
		_noFocusColor = 'rgb(22,22,22)' # transparent
	else:
		_focusColor = '95,150,223'
		_noFocusColor = 'rgb(155,155,155)' # transparent

	_styleSheets = {
	    'focused': """
	         QTreeView{
	            border: 1px solid rgb(%s);
	            padding:2px;
	            border-radius: 3px;}""" % _focusColor,
	    'noFocus': """
	        QTreeView {
	            border: 1px solid %s;
	            padding:2px;
	            border-radius: 3px;}""" % _noFocusColor,
	    'header': 'QTreeView QHeaderView:section{}'
	}

	def __init__(self, controller, gridConfig, classes,
	             groupBy, sortBy, objectName2018=''): # , **swallow
		self = _cast(TreeView, self)

		self.DICT = self.__dict__
		self._hex = str(self).split(' ')[-1][:-1]
		self.objectName2018 = qshot.qt.setStrictObjectName(self, objectName2018)
		##qtdb.monitor_qobject_lifetime(self)

		self.CONTROLLER = controller
		from . import controller
		isinstance(self.CONTROLLER, controller.Controller) # ide helper

		self._underCursor = {
			'index': None, 'data': None, 'rowData': None, 'column': None
			} # type: dict[str, object|None]
		self._classes = classes or {}
		self.isEditing = False

		# 0: Not focused, 1: focused, 2: set after first mousePress
		self._focused = 0

		self.groupBy = groupBy
		self.sortBy = sortBy
		self.gridConfig = gridConfig
		self._popupMessage = None
		self._isEditingCell = False
		self._resizingColumns = None
		self._selectedOnMousePress = []
		self._wheelEventHappened = None
		if qshotConfig.SHOW_GRID_FOCUS:
			self.setStyleSheet('{noFocus}{header}'.format(**self._styleSheets))

		self.setMouseTracking(True)
		self.setAcceptDrops(bool(gridConfig['acceptDropXXX']))
		self._drag = {
			    'mouseDown': False,
			    'indexAt': None,
			    'isDragging': False
			}
		self.setContextMenuPolicy(Qt.CustomContextMenu)
		self.customContextMenuRequested.connect(self.contextMenu)

	def getAppHack(self):
		return self.CONTROLLER.appGrid

	def _focusInEvent(self, event):
		self = _cast(TreeView, self)

		if qshotConfig.SHOW_GRID_FOCUS:
			self.setStyleSheet('{focused}{header}'.format(**self._styleSheets))
		# 0: Not focused, 1: focused, 2: set after first mousePress
		self._focused = 1
		self.focused.emit()

	def _focusOutEvent(self, event):
		self = _cast(TreeView, self)

		if qshotConfig.SHOW_GRID_FOCUS:
			self.setStyleSheet('{focused}{noFocus}'.format(**self._styleSheets))
		# 0: Not focused, 1: focused, 2: set after first mousePress
		self._focused = 0
		self.focusLost.emit()

	def __selectionChanges(self):pass

	def clear(self):
		qshot.RAISE_HELL('View.clear')
		self.CONTROLLER._clearGrid()

	# --------------------------------------------------------------------------
	# Various slots that exist on both views. The actual slots have to be set
	# on each view, as putting them on mixin classes doesn't work with PySide
	def _mouseReleaseEvent(self, event): # knut 14 apr removed
		self = _cast(TreeView, self)

		indexes = self.getSelectedIndexes()
		selectedRowIds = [item.itemRowSourceData['id']
		                  for item in self.getSelectedItems()
		                  if not item.isGroupingRow]

		if event.button() == Qt.LeftButton:
			# CheckBox stuff
			if _qgrid_config.INSTACLICK_CHECKBOX and not self._isListView:
				# Just act immediately when clicking checkboxes, rather than waiting
				# for second click. Requiring another click was done to avoid accidental
				# value changes when focusing the grid, but it's just bloody annoying
				# and makes the user (me!) think that he checkBox isn't working
				indexAt = self.indexAt(event.pos())
				cbRect, cursLocPos, hovering = \
					delegates.checkBoxRect(self, self.visualRect(indexAt))
				if hovering:
					item = indexAt.internalPointer()
					if 'dev' in __file__.lower():
						assert item.isGroupingRow == (not indexAt.isValid())

					if item and not item.isGroupingRow:
						if REFACTOR_2024.use_item_getRowData:
							item2, colConfigX, rowDataX, cellDataX = item.rowObject.getRowData(indexAt)
							assert item2 is item
							self._getRowDataStupidDebug(indexAt, item, colConfigX, rowDataX, cellDataX)

						colConfigX, rowDataX, cellDataX = item.rowInfo(
							returnWhat = ['col','row','cell'],
							index2017 = indexAt,
							caller = '_ViewBase._mouseReleaseEvent'
						)
						if 'dev' in __file__.lower():
							ballz = item.rowObject.getRowData(indexAt, item)
							item2, colConfigX2, rowDataX2, cellDataX2 = ballz
							assert item is item2
							assert colConfigX is colConfigX2
							assert rowDataX is rowDataX2
							assert cellDataX == cellDataX2 # not assert is!

						if colConfigX.datatype=='bool' and colConfigX.editable:
							self.model().modelDataEdited.emit({
								'column': colConfigX.code,
								'rows': [rowDataX],
								'value': not cellDataX['value'],
								'caller': 'Model.setData'
							})
							self.model()._emitLayoutChanged()
			elif self._focused==2 and not self._isListView:
				# Possible bug: What happens if releasing a drop
				# self._focused==2 means that this is the second time user clicks the grid.
				# This is to avoid accidentally setting vakues when focusing the grid.
				indexAt = self.indexAt(event.pos())
				cbRect, cursLocPos, hovering = \
					delegates.checkBoxRect(self, self.visualRect(indexAt))
				if hovering:
					item = indexAt.internalPointer()
					colConfigX, rowDataX, cellDataX = item.rowInfo(['col','row','cell'],
																   index2017=indexAt,
																   caller='_ViewBase._mouseReleaseEvent')

					if colConfigX.datatype=='bool':
						self.model().modelDataEdited.emit({'column': colConfigX.code,
														   'rows':   [rowDataX],
														   'value':  not cellDataX['value'],
														   'caller': 'Model.setData'})
						self.model()._emitLayoutChanged()
		# 0: Not focused, 1: focused, 2: set after first mousePress
		self._focused = 2

		# .....................................................................
		# I *think* this is some kind of hack that has to do with dragging multiple
		# rows, but not sure. Adding some debug code here to see how it operates
		if selectedRowIds == self._selectedOnMousePress:
			# hmmm, should we call super or will that mess up dragging or what
			# i think this works, but let's be careful
			self._super_mouseReleaseEvent(event)
			selectedRowIds2 = [item.sourceData['id']
			                   for item in self.getSelectedItems()
			                   if not item.isGroupingRow]
			if selectedRowIds != selectedRowIds2:
				# breakpoint 2018-09-11
				self._emitSelectionChange('afterSelectionChanged', '_mouseReleaseEvent')
			return

		# mouseReleased is emitted every time - @d939 Subtab change NotePanel etc
		self.signal_mouseReleased__view.emit(self, indexes)

		# selectionChanged signals are only emitted when user has selected a
		# *different* row
		if selectedRowIds != self._selectedOnMousePress:
			self._emitSelectionChange('afterSelectionChanged', '_mouseReleaseEvent')

		if hasattr(self, 'stopDrag'): # if inheriting DragDrop_mixin
			self.stopDrag()

		self._super_mouseReleaseEvent(event)

	def eventFilter(self, widget, event):
		if widget is self\
		   and event.type() == QtCore.QEvent.MouseButtonRelease \
		   and event.button() == Qt.MidButton:
			if self._popupMessage and self._popupMessage.showWhileMouseDown:
				self._popupMessage.hide()
				self._popupMessage.showWhileMouseDown = False
			return True
		return False

	def selectRows(self, indexes, blockSignals=False, caller=''):
		# type: ( int|list[QtCore.QModelIndex], bool, str) -> None
		self._log.debug('')
		self = _cast(TreeView, self)
		#indexes = _cast(list, indexes) # type: list[QtCore.QModelIndex]

		#visibleTop = self.indexAt(self.rect().topLeft())
		#visibleBottom = self.indexAt(self.rect().bottomRight())
		#self.visualRect(indexes[0])
		#self.indexAt(self.rect().bottomLeft()).row()
		if indexes==-1:
			self.selectionModel().clearSelection()
		if not isinstance(indexes, list):
			indexes = [indexes]
		elif not indexes:
			return
		if isinstance(indexes[0], int):
			indexes = [ind for ind in self.getIndexes('View.selectRows') if ind.row() in indexes]
			if not indexes:
				return

		selectionModel = self.selectionModel()
		selectionModel.blockSignals(True)
		currentSelectionMode = self.selectionMode()

		if currentSelectionMode != QtGui.QAbstractItemView.SingleSelection:
			# must set selectionMode to MultiSelection, or only one row is selected
			self.setSelectionMode(QtGui.QAbstractItemView.MultiSelection)

		for i, index in enumerate(indexes):
			selectionModel.setCurrentIndex(index,
			                               QtGui.QItemSelectionModel.Current)
			self.setCurrentIndex(index)

		if indexes[0] not in self.visibleIndexes():
			self.scrollTo(indexes[-1], QtGui.QAbstractItemView.EnsureVisible)
			self.scrollTo(indexes[0], QtGui.QAbstractItemView.EnsureVisible)

		# reset selectionMode
		self.setSelectionMode(currentSelectionMode)
		selectionModel.blockSignals(False)

		if not blockSignals:
			self._emitSelectionChange('afterSelectionChanged', caller=caller or 'View.selectRows')

		if _qgrid_config.SIGNALS:
			self.model()._emitLayoutChanged()

	def _selectionChanged(self, deselected, selected):
		# PySide fix: slots are overridden on QTreeView/QListView classes, which call this
		#print 'selectionChanged', deselected, selected
		if self._isEditingCell:
			raise Exception('_isEditingCell')
		if self._drag['mouseDown'] and not self._drag['isDragging']:
			return

		# PySide2/Maya2020: Someone suddenly decided to remove a lot of methods
		# from QtGui.QApplication.instance(). They're only available on QtGui.QApplication
		# https://bugreports.qt.io/browse/QTBUG-33161
		if QtGui.QApplication.mouseButtons() == Qt.LeftButton:
			self._emitSelectionChange('emitSelectionChanged', '_selectionChanged')
		##if hasattr(qapp, 'mouseButtons'):
		##	if qapp.mouseButtons() == Qt.LeftButton:
		##		self._emitSelectionChange('emitSelectionChanged', '_selectionChanged')
		##else:
		##	# Maya2020: How do we tell whether this was a leftclick or right click,
		##	#           the QApplication.mouseButtons() method has been removed
		##	# https://bugreports.qt.io/browse/QTBUG-33161
		##	# Just emit, regardless of which mousebutton is pressed - for now
		##	self._emitSelectionChange('emitSelectionChanged', '_selectionChanged')

	if _qgrid_config.HIGHLIGHT_ACTIVE_CELL:
		def setActiveCell(self, index):
			self = _cast(TreeView, self)
			if len(self.getSelectedIndexes()) != 1:
				self.gridConfig['delegates']['activeCell'] = None
			else:
				row, col = index.row(), index.column()
				if self.gridConfig['delegates'].get('activeCell') != [row, col]:
					self.gridConfig['delegates']['activeCell'] = [row, col] #, item, columnConfig
					self.repaint()
					# self.model()._emitLayoutChanged() NOOOOOO

	def _emitSelectionChange(self, what, caller):
		"""
		Emits the ``selectionChanged`` signal as soon as selection is changed,
		including when mouse is down during drag select. ``afterSelectionChanged``
		is only emitted *after* the mouse is released.

		This can also be called manually in order to force updating guis that
		rely on the grid selection.
		"""
		# Todo: I don't think signal_afterGridSelectionChanged__view is emitted after CLEARING
		# selection, whereas signal_gridSelectionChanged__view is
		self = _cast(TreeView, self)

		selected = self._getTooMuchSelectionData()
		rowdata = [x['sourcedata'] for x in selected]
		if _qgrid_config.CRASHY.emitLessSelectionData:
			args = {
				#qconst.SL_SELECTION_INFO: selected, # selectionInfo
				qconst.SL_ROWDATA:  rowdata, # selectedRowsData
				#qconst.SL_TIME: time.time(),
				#qconst.SL_CALLER: caller,
				#qconst.SL_VIEW: self
			}
		else:
			args = {
				qconst.SL_SELECTION_INFO: selected, # selectionInfo
				qconst.SL_ROWDATA:  rowdata, # selectedRowsData
				qconst.SL_TIME: time.time(),
				qconst.SL_CALLER: caller,
				qconst.SL_VIEW: self
			}
		msg = ('%s - emit %%s selectionChange (%i rows selected)'
		       % (self.objectName(), len(rowdata)))
		if what=='emitSelectionChanged':
			self._log.nag(msg % 'ON')
			self.signal_gridSelectionChanged__view.emit(args)
			# QuickFix: This is called with emitSelectionChanged after CLEARING
			# selection, but not with afterSelectionChanged. So just call that from here.
			if not len(rowdata):
				self._emitSelectionChange('afterSelectionChanged', '_emitSelectionChange')
		elif what=='afterSelectionChanged':
			self._log.nag(msg % 'AFTER')
			self.signal_afterGridSelectionChanged__view.emit(args)

	def __getRows(self): pass
	# Note: The getXXX method naming does not follow the Qt naming conventions.
	# We will be renaming these, so that methods will be named `indexes()`,
	# not `getIndexes()`, etc

	def cellUnderMouse(self): # type: () -> dict|None
		# not much used, and seems to fail when selecting the lowest part of a row
		# 2023-03: Actually, this fails quite a lot with QClock rightclick
		self = _cast(TreeView, self)

		pos = QtGui.QCursor.pos()
		localPos = self.mapFromGlobal(pos)

		indexAt = self.indexAt(localPos)
		if not indexAt.isValid():
			return None
		itemAt = indexAt.internalPointer()
		if itemAt.isGroupingRow:
			return None

		colConfigX, rowDataX, cellDataX = itemAt.rowInfo(
			index2017=indexAt, caller='_ViewBase.cellUnderMouse'
		)
		if 'dev' in __file__.lower():
			ballz = itemAt.rowObject.getRowData(indexAt, itemAt)
			item2, colConfigX2, rowDataX2, cellDataX2 = ballz
			assert itemAt is item2
			assert colConfigX is colConfigX2
			assert rowDataX is rowDataX2
			assert cellDataX == cellDataX2 # not assert is!
		return {
			'index': indexAt,
			'item': itemAt,
			'columnConfig': colConfigX,
			'rowData': rowDataX,
			'cellData': cellDataX,
		}

	def getIndexes(self, caller=''):
		return qgrid_methods.getViewIndexes(self, caller='')

	def getItems(self, caller=''):
		return [r.internalPointer() for r in self.getIndexes(caller)]

	TIMER_GET_SELECTED_count = 0

	def getRows(self, indexes=True): # DEPRECATED!
		qshot.RAISE_HELL('deprecated method: _ViewBase.getRows()')
		self = _cast(TreeView, self)
		if indexes:
			return self.getIndexes('View.getRows')
		return self.getRowData()

	def visibleIndexes(self):
		"""Returns QModelIndexes for currenty visible rows"""
		# use first visible column, or we won't be able to get the visualRect
		# this is not enough? v=self;(v.indexAt(v.rect().topLeft()), v.indexAt(v.rect().bottomRight()))
		self = _cast(TreeView, self)

		if self._isListView:
			colNum = 0
		else:
			columns = self.columns()
			if not columns:
				return []
			visibleColumns = columns.getVisible()
			if not visibleColumns:
				return []
			colNum = visibleColumns[0]['num']

		visibleRows = []
		for rowNum in range2(self.model().rowCount()):
			index = self.model().index(rowNum, colNum)
			visualRect = self.visualRect(index)

			if visualRect.y() >= 0: # y is below 0 if it's above visible area
				# check if row is inside
				if visualRect.y() > self.viewport().height():
					break
				visibleRows.append(index)

		return visibleRows

	TIMER_GET_SELECTED = 0
	TIMER_GET_SELECTED_whatthefuck = dict((x,0) \
	        for x in ('selectionModel','selectedIndexes',
	                  'currentIndex','doodah','total',
	                  'internalPointer','colnum','columnConfig',
	                  'cell','rownum',
	                  'count'))
	TIMER_GET_SELECTED_whatthefuck_single = {}

	# Sep 2017: qshot.QGRID_SELECTIONCHANGED_DRASTIC_REFACTOR was added in May 2017;
	# removed old code and made this the new default

	def getSelected(self, secret=''):
		# TODO: ? Get selected column number. This remains the same when columns
		#         are reordered. Maybe it's SelectionModel, dunno
		# TODO: ? The last selection is returned when in fact nothing is selected
		self = _cast(TreeView, self)

		def timeit(what, tm):
			tm2 = time.time()
			self.TIMER_GET_SELECTED_whatthefuck[what] += (tm2-tm)
			self.TIMER_GET_SELECTED_whatthefuck_single[what] = (tm2-tm)
			return tm2

		TM = tm = time.time()
		indexes = self.selectionModel().selectedRows()
		if time.time()-tm > 0.2:
			print('*** %s selectionModel indexes: %s' % (self._hex, round(time.time()-tm, 4)))
		tm = timeit('selectionModel', tm)

		currentIndex = self.selectionModel().currentIndex()
		tm = timeit('currentIndex', tm)
		colnum = currentIndex.column()
		tm = timeit('colnum', tm)

		rows = []
		for index in indexes:
			item = index.internalPointer()  # type: qgrid.TreeItem
			tm = timeit('internalPointer', tm)

			if item.isGroupingRow:
				continue

			## this fails if grouping, i think
			columnConfig = item.trColumnConfig(colnum, caller='View.getSelected')
			tm = timeit('columnConfig', tm)

			tm = timeit('rownum', tm)

			rows.append(sdict(
		        treeItemx = item,
		        getSelected_REFACTORING_index = index,
		        sourcedata = item.itemRowSourceData,
		        kolumnConfig = columnConfig
		    ))
			tm = timeit('doodah', tm)

		self.TIMER_GET_SELECTED += (time.time()-TM)
		self.TIMER_GET_SELECTED_count += 1
		if time.time()-TM > 0.2:
			print('Get selection %s' % (time.time()-TM))
		return rows
	_getTooMuchSelectionData = lambda slf: slf.getSelected('sljdowdiwjidjwijd')

	def getSelectedIndexes(self, caller=''): # rename
		self = _cast(TreeView, self)
		if LOGLEVELS['View.getSelectedIndexes']:
			self._log.nag2('')
		return self.selectionModel().selectedRows()

	def getSelectedItems(self): # rename
		# type: () -> list[qgrid.TreeItem]
		self = _cast(TreeView, self)
		if LOGLEVELS['View.getSelected']:
			self._log.debug('')
		return [index.internalPointer() for index in self.selectionModel().selectedRows()]

	def contextMenu(self, position):
		"""Builds the right click menu for the view."""
		self = _cast(TreeView, self)
		self._log.debug('')

		menu = QtGui.QMenu(self) # this will be overrridden below in pretty much all cases
		menu.addAction('Delete whole bloody movie')

		if not position:
			# position isnt passed when double clicking
			globalPosition = QtGui.QCursor.pos()
			position = self.viewport().mapFromGlobal(globalPosition)
		else:
			# what's the point passing the position anyway
			globalPosition = self.viewport().mapToGlobal(position)

		selected = self._getTooMuchSelectionData()
		if not selected:
			# Show default qgrid menu when nothing is selected
			try:
				itemAt = self.indexAt(position).internalPointer()
			except:
				itemAt = None

			menu = self._setupViewContextMenu(self, '', itemAt=itemAt)
			menu.exec_(globalPosition)
			return

		first = selected[0]
		# debug use only:
		try:
			# misc debug data to use with tracebacks
			_DEBUG_CONTROLLER_NAME = self.CONTROLLER._name
			_DEBUG_SELECTED = [x.sourcedata.get('ID', x.sourcedata.get('code')) for x in selected]
		except:
			pass

		controlKeyDown =  QtGui.QApplication.keyboardModifiers() & Qt.ControlModifier

		if first.treeItemx.isGroupingRow:
			# Show default qGrid menu on grouping rows.
			# isGroupingRow is set by model on each TreeItem
			menu = self._setupViewContextMenu(self, '')

		elif first.kolumnConfig.cellContextMenu and not controlKeyDown:
			menuClass = first.kolumnConfig.cellContextMenu
			# Clicked column has a custom contextmenu. This is set in the column config
			if getattr(menuClass, 'REFACTOR_MENUS_2022', False):
				# CustomListMenu something
				cellContextMenuArgs = first.kolumnConfig.cellContextMenuArgs.copy() or {}
				if 'values' not in cellContextMenuArgs:
					cellContextMenuArgs['values'] = None
				try:
					if qshot._NAVIGATION_HELPER:
						from qshot.entities.taskwork.page.activity_column import ActivityMenu       # type: ignore
						from qshot.gui.widgets.value_widgets import SimpleCellValueMenu             # type: ignore
						from qshot.entities.taskworkpivot.page.activity_column import ActivityMenu  # type: ignore
					menu = menuClass(
						parent = self,
						column = first.kolumnConfig,
						entities = [x.sourcedata for x in selected],
						**cellContextMenuArgs
					)
				except TypeError:
					if qshot._NAVIGATION_HELPER:
						from qshot.gui.widgets.value_widgets2 import SimpleCellValueMenu # type: ignore
						from qshot.gui.widgets.value_widgets import CustomListMenu # type: ignore

					menu = menuClass(
						parent = self,
						columnConfig = first.kolumnConfig,
						entities = [x.sourcedata for x in selected],
						**cellContextMenuArgs
					)
			else:
				try:
					menu = menuClass(self)
				except TypeError:
					menu = menuClass(self)

		elif self._classes.get(c.QGRID_MENU):
			# Entity type has custom menu class. Note that this is overridden by
			# the cell specific option above (first.columnConfig.cellContextMenu)
			# TODO: clean this up a lot better later
			menuClass = self._classes[c.QGRID_MENU]
			menu = menuClass(self)

		if not _qgrid_config.CRASHY.disableMousePressSignalsFromView: # False
			self.showingContextMenu.emit(menu)

			if hasattr(menu, 'signal_command'):
				menu.signal_command.connect(
					lambda *x: self.signal_command_view.emit(*x))
			else:
				qshot.RAISE_HELL('No signal_command')

		menu.exec_(globalPosition)

	def _setupViewContextMenu(self, parent, colname, itemAt=None):
		self = _cast(TreeView, self)

		menu = menus.ViewMenu(parent = parent,
		                      appGrid = self.getAppHack(),
		                      view = self,
		                      columns = self.columns(),
		                      gridConfig = self.gridConfig,
		                      tearOff = False,
		                      itemAt = itemAt)
		menu.setupMenu(colname)

		menu.sig_showHideColumns.connect(lambda *x: self.showHideColumns(*x))
		menu.sig_setGlobalGridOption.connect(lambda x: self.setGlobalGridOption(**x))
		#menu.sig_restoreGridDefaults.connect(self.CONTROLLER.__restoreDefaults)
		menu._customColumnsSignalFromMenu.connect(
		    lambda what: self.CONTROLLER.signal_command_view.emit(what, {}))
		menu.sig_sortTaskColumn.connect( lambda *x: self._sortTaskColumnHack(*x))

		if (_qgrid_config.CONTEXT_SIGNALS
		    and hasattr(menu, 'groupingMenu')
		    and not self._isListView):
			menu.sig_showAdvancedGrouping.connect(self.sig_showAdvancedGrouping)
			menu.sig_setGrouping.connect(    lambda x: self.signal_setGrouping.emit(x))
			menu.sig_setGroupingOff.connect( lambda:   self.signal_setGrouping.emit('turnOffMotherFucker'))
			menu.sig_setTaskGrouping.connect(lambda *x:self.sig_setTaskGrouping.emit(*x))
			menu.sig_expandGroups.connect(   lambda:   self.expandGroups())
			menu.sig_collapseGroups.connect( lambda:   self.collapseGroups())

		if hasattr(menu, 'debugarooni'):
			self.CONTROLLER.debugarooni()

		if _qgrid_config.CONTEXT_SIGNALS:
			menu.sig_setViewLayout_grid.connect(lambda: self.CONTROLLER.setViewLayout('gridView'))
			menu.sig_setViewLayout_box.connect( lambda: self.CONTROLLER.setViewLayout('boxView'))
			menu.sig_setViewLayout_card.connect(lambda: self.CONTROLLER.setViewLayout('cardView'))

		return menu

	def showPopupMessage(self, text, timeout=1000, showWhileMouseDown=False, pos=None,
	                     styleSheet=''):
		from qshot.qt.gpl.message import PopupMessageWidget

		self = _cast(TreeView, self)
		self._log.debug('')

		if not self._popupMessage:
			self._popupMessage = PopupMessageWidget(self)
		#if showWhileMouseDown:
		self._popupMessage.showWhileMouseDown = showWhileMouseDown
		#timeout = 99999999
		styleSheet = styleSheet or 'background-color: rgb(248,203,244); color:black'
		self._popupMessage.setStyleSheet(styleSheet)
		self._popupMessage.showMessage(' '+text+' ', timeout=timeout)

		if not pos:
			pos = QtCore.QPoint((self.width() // 2) - (self._popupMessage.width() // 2),
			                    self.y() + 10)
		self._popupMessage.updatePosition(pos)
		return self._popupMessage


	def _debug_info(self):
		# Cheap hack: Try to grab some debug info from the parent page. This
		# is added to RollBar error reports, so we can tell which page/grid the
		# error originates from
		data = self.CONTROLLER.parent().page._debug_info()
		return data

class _TreeViewHeader(QtGui.QHeaderView):
	signal_clickedSection = QtCore.pyqtSignal(int, str)

	def __init__(self, *x):
		super(_TreeViewHeader, self).__init__(*x)
		self.setMovable(True) # Qt5: setSectionsMovable
		self.setStretchLastSection(True)
		self._styleSheet = None
		self._defaultFont = self.font()
		self._underMouse = None
		self._fuckHack = {}

	def setDisabledStyleSHeet(self, state):
		if self._styleSheet is None:
			self._styleSheet = self.styleSheet()
		if state:
			self.setStyleSheet('QHeaderView::section {'
			                   '    background-color: rgb(70, 70, 70);'
			                   '    color: rgb(115, 115, 115);}')
		else:
			self.setStyleSheet(self._styleSheet)

	def mousePressEvent(self, event):
		"""Hide column if holding Control+Alt while clicking it. Fails in PySide"""
		modifiers = int(event.modifiers())# QApplication.keyboardModifiers()
		if modifiers != Qt.ControlModifier \
		   and modifiers != int(Qt.ControlModifier) + int(Qt.AltModifier):# Pyside need int
			super(_TreeViewHeader, self).mousePressEvent(event)
		indexAt = self.logicalIndexAt(event.pos())
		if _qgrid_config.SIGNALS:
			self.signal_clickedSection.emit(indexAt,
			                                self.model().headerData(indexAt, Qt.Horizontal))


	def paintSection(self, painter, rect, logicalIndex):
		"""Paint header - with icon if ``gridConfig['htmlHeaders']`` is True"""
		model = self.parent().model()
		columnConfig = model.headerData(logicalIndex, None, 'columnConfig')
		if view_header.ENABLE:

			if not view_header.paintSection(self, painter, rect, logicalIndex):
				return super(_TreeViewHeader, self).paintSection(painter, rect, logicalIndex)
		else:
			v = self.parent()
			if v.gridConfig['htmlHeaders'] or columnConfig.htmlHeaders:
				# Paint icon in header. Original version of this method with some
				# alternative attempts can befound in d217f333ba1a64dfd25b6db98cd0dd5a7196439d
				# https://stackoverflow.com/questions/32035251/displaying-latex-in-pyqt-pyside-qtablewidget
				text = model.headerData(logicalIndex, Qt.DisplayRole)
				icon = model.headerData(logicalIndex, None, Qt.DecorationRole)

				if not rect.isValid():
					return

				#------------------------------ paint section (without the label) ----
				opt = QtGui.QStyleOptionHeader()
				self.initStyleOption(opt)

				opt.rect = rect
				opt.section = logicalIndex
				opt.text = ""

				#---- mouse over highlight ----
				mouse_pos = self.mapFromGlobal(QtGui.QCursor.pos())
				if rect.contains(mouse_pos):
					opt.state |= QtGui.QStyle.State_MouseOver

				#---- paint ----
				painter.save()
				self.style().drawControl(QtGui.QStyle.CE_Header, opt, painter, self)

				doc = QtGui.QTextDocument(self)
				doc.setTextWidth(rect.width()+100)

				if icon:
					doc.addResource(QtGui.QTextDocument.ImageResource,
									icon.QUrl, icon.QPixmap)
					html = '<img src="file:///{icon}"> {text}'.format(icon=icon.fslash, text=text)
				else:
					html = text.replace('\n', ' ')
				doc.setHtml(html)

				painter.translate(rect.topLeft())
				doc.drawContents(painter, QtCore.QRectF(rect.translated(-rect.topLeft())))
				painter.restore()
			else:
				super(_TreeViewHeader, self).paintSection(painter, rect, logicalIndex)

	if view_header.ENABLE and view_header.DOUBLE_HEADER:
		def sizeHint(self):
			return QtCore.QSize(1, 37)

# ==============================================================================


class TreeView(QtGui.QTreeView, _ViewBase, _GroupingMixin):
	_log = loggers.getLogger('qshot.qgrid.store..TreeView')
	_log.setLevel(_qgrid_config.LOGLEVELS['qshot.qgrid.view'])

	__all_instances = []

	signal_gridSelectionChanged__view = QtCore.Signal(dict)
	signal_afterGridSelectionChanged__view = QtCore.Signal(dict)
	signal_mouseReleased__view = QtCore.Signal(object, list)

	signal_command_view = QtCore.pyqtSignal(str, dict)
	signal_setGrouping = QtCore.pyqtSignal(str)
	sig_showAdvancedGrouping = QtCore.pyqtSignal()
	sig_setTaskGrouping = QtCore.pyqtSignal(str, str)

	showingContextMenu = QtCore.pyqtSignal(object)
	restoreDefaults = QtCore.pyqtSignal()

	receivedDropShit = QtCore.pyqtSignal(object, object, dict)
	mousePressed = QtCore.pyqtSignal(object)
	focused = QtCore.Signal()
	focusLost = QtCore.Signal()

	_isListView = False

	def __init__(self,
		         parent = None,
		         controller = None,
		         classes = None,
		         model = None,
		         groupBy = None,
		         sortBy=None,
		         gridConfig = None,
	             objectName2018 = '',
		         ):

		self.__all_instances.append(self)

		QtGui.QTreeView.__init__(self, parent)
		_ViewBase.__init__(self, controller, gridConfig, classes,
						  groupBy, sortBy, objectName2018)

		self._resizeHelper = view_plugins.ResizeThumbnails(self)
		self._initialShowHideColumn = {'hide': False, 'show': False}

		self._log.debug('')
		self.DELEGATE_WITH_EDITOR = None

		self.setModel(model) # FixMe: This is messy, should be done upstairs
		model.underCursor = {'index': None, 'data': None}
		self._setDelegates()
		self._setupHeader()

		if groupBy:
			qshot.RAISE_HELL('groupBy')
			self.spanAll()
			self.expandGroups()
			self.setRootIsDecorated(True)
			self.setUniformRowHeights(False)
			self.__expandGroups()

		if sortBy is not None:
			qshot.RAISE_HELL('sortBy')
			self.sort(sortBy)

		self.clicked.connect(self.onClicked)
		self.doubleClicked.connect(self.onDoubleClicked)
		self.ACTIVE_ITEM = None

		# Stop model from getting sorted while setting sort=True on view
		model.setting_sortingEnabled = True
		self.setSortingEnabled(True)
		del model.setting_sortingEnabled

		self.viewport().setAttribute(Qt.WA_Hover)
		self.model().initialLoad = False

		# Use QtGui.QAbstractItemView.CurrentChanged for single click editing
		self._setEditTriggers()
		self.setExpandsOnDoubleClick(True)
		self.setHorizontalScrollMode(QtGui.QAbstractItemView.ScrollPerPixel)
		self.setUniformRowHeights(True)
		self.setTextElideMode(Qt.ElideRight)
		self.setMidLineWidth(1)

		self.setSelectionBehavior(QtGui.QAbstractItemView.SelectRows)
		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
		self.setRootIsDecorated(False)


	# GRID SETTINGS
	def setGlobalGridOption(self, **kwargs):
		settings = self.getAppHack().global_config.savedQsettings.get('qgrid',{})
		if not self.__all_instances:
			# probably due to code reload while debugging
			self.__all_instances.append(self)
		for view in self.__all_instances:
			for k,v in kwargs.items():
				settings[k] = v
		if 'singleClickEdit' in kwargs:
			self._setEditTriggers()

	def _setEditTriggers(self):
		"""
		- `NoEditTriggers`	No editing possible.
		- `CurrentChanged`	Editing start whenever current item changes.
		- `DoubleClicked`	Editing starts when an item is double clicked.
		- `SelectedClicked`	Editing starts when clicking on an already selected item.
		- `EditKeyPressed`	Editing starts when the platform edit key has been pressed over an item.
		- `AnyKeyPressed`	Editing starts when any key is pressed over an item.
		- `AllEditTriggers`	Editing starts for all above actions.
		"""
		app = self.getAppHack()
		if app and hasattr(app, 'global_config'):
			settings = app.global_config.savedQsettings.get('qgrid',{})
			singleClick = settings.get('singleClickEdit', False)
		else:
			singleClick = False
		if singleClick:
			self.setEditTriggers(QtGui.QAbstractItemView.CurrentChanged)
		else:
			self.setEditTriggers(QtGui.QAbstractItemView.DoubleClicked)

	def header(self):
		return super(TreeView, self).header() # type: _TreeViewHeader

	def _setupHeader(self):
		header = _TreeViewHeader(Qt.Horizontal, self)
		self.setHeader(header)
		header.signal_clickedSection.connect(self._onHeaderClicked)
		header.setMinimumSectionSize(20)
		self._setupHeaderMenu()

		# should be connected by controller?
		header = self.header()
		if self._resizeHelper:
			header.sectionResized.connect(self._resizeHelper.onColumnResized)

		header.setSortIndicatorShown(True)
		header.setClickable(True) # pyqt5 deprecated? Use setSectionsClickable?
		header.clicked.connect(self.sort)

	if qshot._NAVIGATION_HELPER:
		def _CLICKING________(self): pass

	def  scrollTo(self, index, hint):
		"""http://doc.qt.io/qt-4.8/qabstractitemview.html#scrollTo"""
		hor = self.horizontalScrollBar().value()
		super(TreeView, self).scrollTo(index, hint)
		self.horizontalScrollBar().setValue(hor)

	def onClicked(self, index):
		"""
		The ``clicked`` signal - which calls
		this method - is emitted for every single click when the
		mouse is *released* - and *not* when drag selecting.

		or maybe...

		The ``clicked`` signal - which calls
		this method - is emitted for every single click when the
		mouse is *released*, whereas ``selectionChanged`` is only called when the
		mouse is *pressed* on a new row. If the user hold down the mouse, or
		``selectionChanged`` initiates loading of data, ``onClicked`` may
		end up being called quite a bit later. Therefore, we may want to implement
		some custom mousePress/mouseReleaseEvent stuff later"""
		# some kinda bug here; only called on doubleClick
		# CLEANUP THIS:
		# Call order is _mouseReleaseEvent > super > this (this method is
		# connected to clicked signal). There's not really any point having any
		# code here, is there? Should all be done by _mouseReleaseEvent
		# if not _qgrid_config.CLICK:
		# 	return
		item = index.internalPointer()  # type: qgrid.TreeItem
		columnConfig = item.trColumnConfig(index)
		row, col = index.row(), index.column()

		try:
			_DEBUG = {
				'clicked cell': columnConfig.code,
				'clicked cell data': qshot._entity_hash(item.itemData),
				'page': self.CONTROLLER.appGrid.page()
			} # type: ignore
		except:
			pass

		if item.isGroupingRow:
			return()

		if columnConfig.get('showMenuOnSingleClick'):
			self.contextMenu(None)
			return

		if _qgrid_config.HIGHLIGHT_ACTIVE_CELL:
			self.setActiveCell(index)

		if self.DELEGATE_WITH_EDITOR \
		   and self.DELEGATE_WITH_EDITOR[:2] != [row, col]:
			# Old hack from 2016. Not entirely sure about this, but I think we end
			# up here when view is showing one of those cheap old CompleterDelegate
			# widgets or something, and then the user clicks somewhere else in the
			# grid. When that happens, I assume user is trying to make the editor
			# go away and doesn'\t want to change any value, so just hide the
			# editor and hope for the best.
			self._log.debug('DELEGATE_WITH_EDITOR - clicked somewhere else; hiding row')
			self.DELEGATE_WITH_EDITOR[2].widget.close()
			self.DELEGATE_WITH_EDITOR = None

	def onDoubleClicked(self, index):
		# show contextMenu if required
		if not _qgrid_config.DOUBLECLICK:
			return
		item = index.internalPointer()  # type: qgrid.TreeItem
		if item.isGroupingRow:
			# Implement Expand/Collapse here, Man'
			return
		columnConfig = item.trColumnConfig(index)
		if columnConfig.get('showMenuOnDoubleClick'):
			self.contextMenu(None)

	def _onHeaderClicked(self, col, text):
		# Must cast to int for this to work in PySide
		code = self.columns().get(col).code
		keyboardModifiers = int(QtGui.QApplication.keyboardModifiers())
		if keyboardModifiers == int(Qt.ControlModifier | Qt.AltModifier):
			# hide clicked column
			self.hideColumn(code)
		elif keyboardModifiers == Qt.ControlModifier and _qgrid_config.HIGHLIGHT_VERTICAL:
			# Vertical column highlight
			if self.gridConfig['delegates']['verticalHighlight']==code:
				self.gridConfig['delegates']['verticalHighlight'] = None
			else:
				self.gridConfig['delegates']['verticalHighlight'] = code
			if _qgrid_config.SIGNALS:
				self.model()._emitLayoutChanged()

	def __select(self): pass

	def _setDelegates(self, wordwrap_list=True):
		self._log.nag('')
		self.delegates = {}
		tm = TIME_TOTAL = time.time()

		if self._resizeHelper and self._resizeHelper.resizableImage():
			thumbnailWidth, rowHeight, thumbSize = \
				self._resizeHelper.getInitialThumbnailSize()

			self.gridConfig['delegates'].update({
				'thumbnailWidth': thumbnailWidth,
				'rowHeight': rowHeight,
				'thumbSize': thumbSize,
			    'verticalHighlight': None
			})
		##self._log.debug('_setDelegates {0:.2f} - {1}.format(time.time()-tm, self.objectName()))

		for col in self.columns():
			tm = time.time()
			delegate = None
			args = {
			    'parent': self,
				'delegateConfig': self.gridConfig['delegates'],
				'globalGridOptions2018': self.CONTROLLER._globalGridOptions2018,
			    'columnSingle': col,
				'editable': col['editable'],
				'underCursor': self._underCursor
			}
			if col.cellDelegateArgs:
				args.update(col.cellDelegateArgs)

			# Fixme: using both datatype and delegate is messy
			# eg {datatype':'entity',html:True}
			if col.get('cellDelegateClass') is not None:
				delegate = col['cellDelegateClass'](**args)

			elif col['datatype'] in ('filmstrip', 'thumbnail'):
				delegate = delegates.FilmStripDelegate(**args)
				self.delegates_image = delegate

			elif col['datatype']=='icon':
				delegate = delegates.ImageDelegate(**args)

			elif col['datatype']=='tags':
				raise Exception('delegate = delegates.TagDelegate(**args)')

			elif col['datatype']=='bool':
				delegate = delegates.CheckBoxDelegate(**args)

			elif col['datatype']=='html' \
				 or col['html']\
				 or (col.get('delegate')=='html' or col.get('wordwrap'))\
				 and (col['datatype'] not in ('entity', 'entitylist')):
				# Fixme: clean up html delegate mess
				# Silly: neeed to assert that this ain't another delegate class (Entity)
				delegate = delegates.HtmlDelegate(**args)

			elif col.get('delegate')=='ProgressBar':
				delegate = delegates.ProgressBarDelegate(**args)

			elif col['datatype'] in ('int', 'id'):
				delegate = delegates.SpinBoxDelegate(**args)

			elif col['datatype'] == 'float':
				delegate = delegates.DoubleSpinBoxDelegate(**args)

			elif col['datatype'] in ('entity', 'entitylist'):
				delegate = delegates.EntityDelegate(**args)

			elif col['datatype'] == 'url':
				delegate = delegates.UrlDelegate(**args)

			else:
				delegate = delegates.BaseDelegate(**args)

			self.delegates[col['name']] = delegate
			col['delegate'] = delegate
			#self._log.info('{} - {:.2f}'.format(delegate.__class__.__name__, time.time()-tm))
			tm = time.time()-tm

			#self._log.nag2('{:.2f} sec ({})'.format(tm, delegate.__class__.__name__))
			if delegate:
				self.setItemDelegateForColumn(col['num'], delegate)
				#self._log.info('set {} - {:.2f}'.format(delegate.__class__.__name__, time.time()-tm))

		tm = time.time()-TIME_TOTAL
		logfunc = loggers.chooseLevel(self._log, tm, 0.3)
		logfunc('_setDelegates took {0:.2f} total for {1} columns ({2})'
		        .format(time.time()-TIME_TOTAL, len(self.columns()), self.objectName()))

	def keyPressEvent(self, event):
		"""http://doc.qt.io/qt-4.8/qwidget.html#keyPressEvent"""
		self._log.debug('')
		#(event.type()==QEvent.KeyPress) and (event.key()==Qt.Key_Tab):
		keyPress = QtCore.QEvent.KeyPress
		if event.type() == keyPress:
			if event.modifiers() and event.key() == Qt.Key_A:
				self._log.debug('Select all')
				self.selectAll()
			elif event.key() == Qt.Key_Escape and self.hasFocus():
				self._log.debug('Clear Selection')
				self.clearSelection()
			elif event.key() in (Qt.Key_F2, Qt.Key_Enter):
				self._log.debug('Edit column under mouse')
				pos = self.mapFromGlobal(self.cursor().pos())
				indexAt = self.indexAt(QtCore.QPoint(pos.x(),pos.y()-self.header().height()))
				self.edit(indexAt)
		if not self.isEditing and not self._isListView:
			super(TreeView, self).keyPressEvent(event)

	def keyReleaseEvent(self, event):
		"""http://doc.qt.io/qt-4.8/qwidget.html#keyReleaseEvent"""
		if event.key() in (Qt.Key_Down, Qt.Key_Up, Qt.Key_Left, Qt.Key_Right):
			self._emitSelectionChange('afterSelectionChanged', caller='View.keyPressEvent')
		super(TreeView, self).keyReleaseEvent(event)
		#self.setEditTriggers(QtGui.QAbstractItemView.DoubleClicked)

	if qshot._NAVIGATION_HELPER:
		def _COLUMN_OPERATIONS_______(self): pass

	def _columnHideHack(self, hidden=None): # devcrepate argument?
		"""Stupid hack: can't show columns that are initially hidden, unless
		they're *all* shown first. Deal with later. We could do insertColumns at
		the point where they're first displayed, but that just gets way too
		complicated for silly little me."""
		self._log.debug('')
		hidden = hidden or self.columns().getHidden() # [h['name'] for h in hidden]
		for col in hidden:
			if not col.alwaysVisible:
				super(TreeView, self).hideColumn(col['num'])

	def sort(self, key, direction=0):
		# direction 0: A-Z, 1: Z-A
		self._log.debug('')

		if not isinstance(key, int):
			cols = self.columns().getColumnNames()
			if key in cols:
				key = cols.index(key)
		self.model()._modelSort(key, direction)
		self.sortBy = key

	def setSortOrder(self, direction):
		colname = self.model().modelSortConfig['name']
		self.sort(colname, direction)

	def _sortTaskColumnHack(self, step, what): # hack - obviously this belongs to controller
		for colConfig in self.columns()._columns_:
			if colConfig.code.startswith('task:'):
				colConfig._sortTaskColumnHack = what
		clickedColumn = self.columns().findOne('step', step)
		self.header().setSortIndicator(clickedColumn['num'], Qt.AscendingOrder) # Not really necessary (PySide?)

	def _setupHeaderMenu(self):
		def headerMenu(pos):
			globalPos = self.header().mapToGlobal(pos)
			colnum = self.header().logicalIndexAt(pos)
			colname = self.columns().getColName(colnum)
			menu = self._setupViewContextMenu(self.header(), colname)
			menu.exec_(globalPos)

		self.header().setContextMenuPolicy(Qt.CustomContextMenu)
		self.header().customContextMenuRequested.connect(headerMenu)

	def columns(self):
		# type: () -> qgrid_columns.ColumnList
		return self.CONTROLLER.COLUMNS

	def showHideColumns(self, operation, names):
		# type: (str, list[str]) -> None
		if operation=='toggle':
			operation = 'hide' if self.columns().isVisible(names[0]) else 'show'

		def stupid_py3_qt_whatever():
			for name in names:
				if operation=='show':
					self.showColumn(name)
				else:
					self.hideColumn(name)
		stupid_py3_qt_whatever()

		if qshot._PY3 and not self._initialShowHideColumn[operation]:
			# Insanely annoying bug in Python 3 where the show/hide command won't
			# have any effect the FIRST time it is used on each grid.
			# Just run it again and move on to more intersting problems.
			stupid_py3_qt_whatever()
		self._initialShowHideColumn[operation] = True

	def hideColumn(self, name):
		col = self.CONTROLLER.COLUMNS.hideColumn(name) # update qgrid.columns.ColumnList
		if col:
			self._log.debug(
				'GRID COLUMNS hide {name}/{col[num]} (v: {index})'.format(
					index=self.header().visualIndex(col['num']), **locals()
			))
			super(TreeView, self).hideColumn(col['num'])

	def showColumn(self, name):
		col = self.columns().showColumn(name)
		self._log.debug(
			'GRID COLUMNS show {name}/{col[num]} (v: {index})'.format(
				index=self.header().visualIndex(col['num']), **locals()
		))
		super(TreeView, self).showColumn(col['num'])

	def getColumnWidths(self):
		columns = {}
		for column in self.columns().getColumns(hidden=True):
			""" mega refactor
			Ask for columns WITH index and shit on model()
			Get col index by name()
			"""
			num = self.columns().getColNum(column['name'])
			columns[column['name']] = self.columnWidth(num)
		return columns

	def setColumnWidths(self, widths=None, resizeTheRest=True):
		# type: (list[tuple[int, str, int]], bool) -> None
		self._log.debug('')
		widths = widths or self.columns().getColumnWidths()

		self.blockSignals(True)
		for i, col in enumerate(self.columns()):
			width = col.get('width')
			if width is None:
				continue
			if width == 0:
				width = 30
			if width:
				self.setColumnWidth(i, width)
			elif resizeTheRest:
				self.resizeColumnToContents(i)
				if self.columnWidth(i) > 300: # widths: minimumDefaltWidth
					self.setColumnWidth(i, 300)
		self.blockSignals(False)

		cols = self.columns()._columns_[:]
		cols.reverse()
		for col in cols:
			if not col['hidden']:
				# Set last visible column very short; column stretch will do the rest
				# `num` is (usually) set on the column to indicate their default order,
				# but have seen at least one case where it\s been missing, so try/except
				try:
					self.setColumnWidth(col['num'], 10) # huh?
				except:
					pass
				break

		if self._resizeHelper:
			self._resizeHelper._updateThumbnailSize()
		self._resizingColumns = False

	def wheelEvent(self, event):
		if self.isEditing:
			return
		if QtGui.QApplication.keyboardModifiers() == Qt.ControlModifier:
			mouseDirection = ('down','up')[event.delta()>0]
			thumbColumn = self._resizeHelper.resizableImage()
			if thumbColumn:
				currentWidth = self.columnWidth(thumbColumn.num)
				newWidth = [currentWidth-20, currentWidth+20][mouseDirection=='up']
				self.setColumnWidth(thumbColumn.num, newWidth)
		elif QtGui.QApplication.keyboardModifiers() != Qt.ControlModifier:
			super(TreeView, self).wheelEvent(event)

	def getColumnOrder(self, byName=True):
		ordered = self.columns().getColumnNames()
		h = self.header()
		for c in self.columns():
			ordered[h.visualIndex(c['num'])] = c

		for i, c in enumerate(ordered):
			if isinstance(c, basestring):
				# if columns hasnt been shown, visualIndex only returns column name,
				# so get config from columns
				ordered[i] = self.columns().get(c)
		return ordered

	def getSelectedLevel(self):
		"""Returns how deep in the tree hierarchy currently (last?) selected item is."""
		self._log.debug('')
		indexes = self.selectedIndexes()
		if len(indexes) == 0:
			return None
		level = 0
		index = indexes[0]
		while index.parent().isValid():
			index = index.parent()
			level += 1
		return level

	# --------------------------------------------------------------------------
	def __super(self): pass
	# Various slots that exist on both views. Most of these are implemented on
	# _ViewBase or DragDrop_mixin, but we still have to override the actual slots
	# on the QTreeView/QList View classes, as they won't work in stupid PySide
	# otherwise.
	def _super_mousePressEvent(self, event):
		##from . import model
		##model.ii['i'] = 0 # Ugly old code dealing with various crashes with PyQt5 and Python 2.7.
		##model.ii['getItem'] = 0
		##model.MOUSE_PRESSED = True
		super(TreeView, self).mousePressEvent(event)

	def _super_mouseReleaseEvent(self, event):
		##from . import model
		##model.MOUSE_PRESSED = False
		super(TreeView, self).mouseReleaseEvent(event)

	def _super_mouseMoveEvent(self, event):
		super(QTreeView, self).mouseMoveEvent(event)

	def selectionChanged(self, deselected, selected):
		"""http://doc.qt.io/qt-4.8/qabstractitemview.html#selectionChanged"""
		super(TreeView, self).selectionChanged(deselected, selected) # ha! 2015-06-04
		self._selectionChanged(deselected, selected)

	def closeEditor(self, editor, endEditHint):
		"""http://doc.qt.io/qt-4.8/qabstractitemview.html#closeEditor"""
		self.isEditing = False
		super(TreeView, self).closeEditor(editor, endEditHint)

	def editorDestroyed(self, editor):
		print('editorDestroyed')
		self.isEditing = False
		super(TreeView, self).editorDestroyed(editor)

	# A few helper methods to stop PyLance from being such a pain in the butthole
	def model(self):
		model = super(TreeView, self).model() # type: qgrid.TreeModel
		return model # type: qgrid.TreeModel



# Various slots that exist on both views. Most of these are implemented on
# _ViewBase or DragDrop_mixin, but we still have to override the actual slots
# on the QTreeView/QList View classes, as PySide doesn't notice overriden methods
# in inherited classes.
##TreeView.selectionChanged = TreeView._selectionChanged

# _mousePressEvent was disabled on TreeView (not ListView) - don't know why.
TreeView.mousePressEvent = TreeView._mousePressEvent

TreeView.mouseReleaseEvent = TreeView._mouseReleaseEvent
TreeView.mouseMoveEvent = TreeView._mouseMoveEvent
TreeView.dragEnterEvent = TreeView._dragEvent
TreeView.dragMoveEvent = TreeView._dragEvent
TreeView.dropEvent = TreeView._dropEvent
TreeView.focusInEvent = TreeView._focusInEvent
TreeView.focusOutEvent = TreeView._focusOutEvent


# ==============================================================================


class ListView(QtGui.QListView, _ViewBase):
	_isListView = True
	signal_gridSelectionChanged__view = QtCore.Signal(dict)
	signal_afterGridSelectionChanged__view = QtCore.Signal(dict)
	signal_mouseReleased__view = QtCore.Signal(object, list)
	signal_command_view = QtCore.pyqtSignal(str, dict)
	showingContextMenu = QtCore.pyqtSignal(object)
	receivedDropShit = QtCore.pyqtSignal(object, object, dict)
	signal_requestResize = QtCore.pyqtSignal(int)
	mousePressed = QtCore.pyqtSignal(object)
	focused = QtCore.Signal()
	focusLost = QtCore.Signal()

	_log = loggers.getLogger('qshot.qgrid.ListView')
	_log.setLevel(_qgrid_config.LOGLEVELS['qshot.qgrid.view'])

	def __init__(self, parent,
	             controller = None,
	             model = None,
	             classes = None,
	             gridConfig = None,
	             columnConfig = None,
	             objectName2018 = ''):
		assert parent is None or isinstance(parent, QtGui.QWidget)
		assert 'model' in str(model).lower()
		assert isinstance(gridConfig, dict)
		assert isinstance(objectName2018, basestring)
		self.REFRESH_THREAD_TIMING = 0

		QtGui.QListView.__init__(self, parent)
		_ViewBase.__init__(self, controller, gridConfig, classes,
						   '', '', objectName2018)
		self._resizeHelper = None

		self._classes = classes or {}
		self.setVerticalScrollMode(QtGui.QAbstractItemView.ScrollPerItem)
		self._log.debug('')

		self.delegate = \
		    delegates.HtmlBoxDelegate(self,
		                              globalGridOptions2018 = self.CONTROLLER._globalGridOptions2018,
		                              delegateConfig = gridConfig['delegates'],
		                              underCursor = self._underCursor)
		self.setItemDelegate(self.delegate)

		self.setSpacing(5)
		self.setResizeMode(QtGui.QListView.Adjust)
		try:
			# PyQt/Pyside difference
			self.setViewMode(QtGui.QListView.ViewMode.IconMode)
		except:
			self.setViewMode(1)

		self.setSelectionBehavior(QtGui.QAbstractItemView.SelectRows)
		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)	# custom signal - received by window
		self.setFocusPolicy(Qt.StrongFocus)
		self.setDragEnabled(False)

		self.CONTROLLER = controller

	def setThumbSize(self, size):
		self._log.debug('')
		self.delegate.setDimensions(size)
		if hasattr(self, '_visibleRowsWhenSizeSliderPressed'):
			firstVisible = self._visibleRowsWhenSizeSliderPressed[0]
			firstVisible = self.model().index(*firstVisible)
			lastRow = self.model().index(self.model().rowCount()-1, 0)

			# hacky and maybe stupid: Scroll to last row first, to try to ensure that
			# firstRow is top of view when we scroll back to it
			self.scrollTo(lastRow)#, QtGui.QAbstractItemView.EnsureVisible)
			self.scrollTo(firstVisible)#, QtGui.QAbstractItemView.EnsureVisible)
		self.model()._emitLayoutChanged()

	def wheelEvent(self, event):
		self._wheelEventHappened = time.time()
		if QtGui.QApplication.keyboardModifiers() == Qt.ControlModifier:
			print('wheelEvent %s' % event.delta())
			mouseDirection = ('down','up')[event.delta()>0]
			currentSize = self.delegate.imageWidth
			size = [currentSize-15,currentSize+15][mouseDirection=='up']
			if _qgrid_config.SIGNALS and not _qgrid_config.CRASHY.disableMousePressSignalsFromView: # False
				self.signal_requestResize.emit(size)
			self.delegate.setDimensions([currentSize-20,currentSize+20][mouseDirection=='up'])
			self.model()._emitLayoutChanged()
		else:
			super(ListView, self).wheelEvent(event)

	def columns(self):
		return self.CONTROLLER.COLUMNS

	# --------------------------------------------------------------------------
	def __super(self): pass
	# Various slots that exist on both views. Most of these are implemented on
	# _ViewBase or DragDrop_mixin, but we still have to override the actual slots
	# on the QTreeView/QList View classes, as they won't work in stupid PySide
	# otherwise.
	def _super_mousePressEvent(self, event):
		super(ListView, self).mousePressEvent(event)

	def _super_mouseReleaseEvent(self, event):
		super(ListView, self).mouseReleaseEvent(event)

	def _super_mouseMoveEvent(self, event):
		super(ListView, self).mouseMoveEvent(event)

	def selectionChanged(self, deselected, selected):
		super(ListView, self).selectionChanged(deselected, selected) # ha! 2015-06-04
		self._selectionChanged(deselected, selected)

# Various slots that exist on both views. Most of these are implemented on
# _ViewBase or DragDrop_mixin, but we still have to override the actual slots
# on the QTreeView/QList View classes, as PySide doesn't notice overriden methods
# in inherited classes.
ListView.selectionChanged = TreeView._selectionChanged
ListView.mousePressEvent = TreeView._mousePressEvent
ListView.mouseReleaseEvent = TreeView._mouseReleaseEvent
ListView.mouseMoveEvent = TreeView._mouseMoveEvent
ListView.dragEnterEvent = TreeView._dragEvent
ListView.dragMoveEvent = TreeView._dragEvent
ListView.dropEvent = TreeView._dropEvent
ListView.focusInEvent = TreeView._focusInEvent
ListView.focusOutEvent = TreeView._focusOutEvent


# Same as above, but better way of doing it
def _selectAll(self, class_):
	super(class_, self).selectAll()
	self._emitSelectionChange('emitSelectionChanged', 'selectAll')
	self._emitSelectionChange('afterSelectionChanged', 'selectAll')
TreeView.selectAll = lambda slf: _selectAll(slf, TreeView)
ListView.selectAll = lambda slf: _selectAll(slf, ListView)

def _clearSelection(self, class_): #, blockSignals=False
	"""http://doc.qt.io/qt-4.8/qabstractitemview.html#clearSelection"""
	super(class_, self).clearSelection()
	self._emitSelectionChange('emitSelectionChanged', caller='View.clearSelection')
	self._emitSelectionChange('afterSelectionChanged', 'selectAll')
TreeView.clearSelection = lambda slf: _clearSelection(slf, TreeView)
ListView.clearSelection = lambda slf: _clearSelection(slf, ListView)


def _paintEvent(self, class_, event):
	"""Paint some debuig info in corner of view"""
	super(class_, self).paintEvent(event)
	if not hasattr(self, 'REFRESH_THREAD_TIMING') or not qshot.DEBUGMODE:
		return

	painter = QtGui.QPainter()
	painter.begin(self.viewport())

	scrollOffset = self.horizontalScrollBar().value()
	vprect = self.viewport().rect()
	x,y,width,height = vprect.x(), vprect.y(), vprect.width(), vprect.height()

	painter.setPen(QtGui.QPen(QtGui.QColor('yellow')))

	boxWidth = 25
	boxHeight = 18
	debugBoxRect = QtCore.QRectF(vprect.x() + (width-boxWidth) - scrollOffset - 3,
                                vprect.y() + (height-boxHeight) + 3,
                                boxWidth, boxHeight)
	painter.fillRect(debugBoxRect, QtGui.QColor('brown'))


	painter.drawText(debugBoxRect,
                     Qt.AlignRight | Qt.AlignTop,
                     '{0:.2f}'.format(self.REFRESH_THREAD_TIMING))
# TreeView.paintEvent = lambda slf, ev: _paintEvent(slf, TreeView, ev)
# ListView.paintEvent = lambda slf, ev: _paintEvent(slf, ListView, ev)
