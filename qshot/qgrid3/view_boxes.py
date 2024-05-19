"""
http://doc.qt.io/qt-4.8/qtreeview.html
http://doc.qt.io/qt-4.8/qtreeview-members.html

"""
from __future__ import print_function, absolute_import, division
from qshot.qsix import basestring, unicode, long, range2, map2, reload, cPickle

__all__ = ['TreeView', 'ListView', '_ViewBase']

import os, time
import inspect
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
# import qshot.qt.tank.debug as qtdb - Old Shitgun/Tank debug code
from . import menus
from . import delegates
from . import config as _qgrid_config
from . import config as _qgconf
from . import columns as qgrid_columns
from . import methods as qgrid_methods
from . import constants as qconst
from . config import LOGLEVELS

if qshot.TYPE_CHECKING:
	from . import model as qgrid_model


def fuckThis(func):
	def wrapper(*args, **kw):
		func(*args, **kw)
		raise RuntimeError('fuckThis')
	return wrapper


# ==============================================================================
if 0:
	# The TreeView class used to be split up in multiple classes, to make
	# code separation and navigation easier. However, that doesn't work AT
	# ALL with syntax completion and linting, so we have combined everything
	# back to one absoluely gigantic class - and have moved the ListView
	# class to a separate module that's pretty much an exact copy of this one
	# before the merge.

	# Unfortunately, the methods in this class appear in a fairly strange
	# order, with mixin stuff like thumbnail, drag'n drop and grouping
	# first, followed by the core functionality. We do it this way in order
	# to preserve Git blame and diff, which is pretty important with a class as big
	# and old as this one. We'll most likely fixd this within a couple of
	# years, promise
	pass


class AllTheDragNdropSuff(object):

	def __DRAGDROP_______________________________________________________________(self):
		pass

	def _mousePressEvent(self, event):
		"""Start drag and drop operation."""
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
			columnConfig = itemAt.columnConfig(indexAt)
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

	def _mouseMoveEvent(self, event):
		"""If mouse is over thumbnail's drag area, start drag and drop operation
		OR show ForbiddenCursor."""
		# PySide fix: slots are overridden on QTreeView/QListView classes, which call this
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

			itemAt = indexAt.internalPointer() # type: qgrid_model.TreeItem
			if itemAt and not itemAt.isGroupingRow:
				colConfigX, cellDataX, rowDataX = itemAt.rowInfo(
					['col', 'cell', 'row'],
					index2017 = indexAt,
					caller = 'View._mouseMoveEvent',
				)

				if colConfigX.datatype=='bool':
					# FixMe: Having to emit dataChanged constantly while hovering
					# checkbox columns - otherwise, cell may not refresh when
					# mouse leaves hover area
					if qshot.qt._QT5:
						self.model().dataChanged.emit(indexAt, indexAt, [Qt.DisplayRole])
					else:
						self.model().dataChanged.emit(indexAt, indexAt)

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
							self.model().dataChanged.emit(indexAt, indexAt, [Qt.DisplayRole])
						else:
							self.model().dataChanged.emit(indexAt, indexAt)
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
		drag.setMimeData(mimeData)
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
			import qshot.api.gallery as api_gallery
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
		if isinstance(self, QtGui.QTreeView):
			itemAt = itemAt or indexAt.internalPointer()
			if not itemAt:
				return False
			if itemAt.columnConfig(indexAt).draggable:
				# whole cell is draggable
				return True
			if itemAt.isGroupingRow\
			   or itemAt.columnConfig(indexAt).datatype not in (None, '', 'filmstrip','thumbnail'):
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
		if not self.gridConfig['enableDragXXX']:
			return False
		if event.button() == Qt.MiddleButton:
			return True

		itemAt = indexAt.internalPointer()
		if not itemAt or itemAt.isGroupingRow:
			return False

		columnConfig = itemAt.columnConfig(indexAt, caller='View.isDraggable')
		if columnConfig.draggable:
			# whole cell is draggable
			return True

		isInDragArea = self.isInDragArea(indexAt, itemAt)

		if self._isListView and isInDragArea:
			return True
		return isInDragArea\
		       and itemAt.columnConfig(indexAt).datatype \
		       in ('filmstrip','thumbnail')

	def _dragAcceptable(self, event):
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
			dataUnderCursor = item.rowInfo('row', index2017=indexAt,
			                               caller='_DragDropMixin._dropEvent')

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

		ext = url.lower().split('.')[-1]
		if ext not in ('png', 'jpg', 'jpeg', 'gif'):
			QtGui.QMessageBox.information(
				qshot.get_app(self).window,
				'Error', message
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
				qshot.get_app(self).window,
		        'Error', message
			)
			return
		return tempdir+'/'+filename


class ListView(QtGui.QListView, AllTheDragNdropSuff):
##class _ViewBase(_DragDropMixin):

	def _ORIG__VIEWBASE__________________________________________________________(self):
		pass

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

	def _ViewBase__init__(self, controller, gridConfig, classes,
	             groupBy, sortBy, objectName2018=''): # , **swallow

		self.DICT = self.__dict__
		self._hex = str(self).split(' ')[-1][:-1]
		self.objectName2018 = qshot.qt.setStrictObjectName(self, objectName2018)
		##qtdb.monitor_qobject_lifetime(self)

		self.CONTROLLER = controller
		from . import controller
		isinstance(self.CONTROLLER, controller.Controller) # ide helper

		self._underCursor = {'index': None, 'data': None, 'rowData': None, 'column': None}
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
		if qshotConfig.SHOW_GRID_FOCUS:
			self.setStyleSheet('{focused}{header}'.format(**self._styleSheets))
		# 0: Not focused, 1: focused, 2: set after first mousePress
		self._focused = 1
		self.focused.emit()

	def _focusOutEvent(self, event):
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
					if item and not item.isGroupingRow:
						colConfigX, rowDataX, cellDataX = item.rowInfo(['col','row','cell'],
																	   index2017=indexAt,
																	   caller='_ViewBase._mouseReleaseEvent')

						if colConfigX.datatype=='bool':
							self.model().modelDataEdited.emit({'column': colConfigX.code,
															   'rows':   [rowDataX],
															   'value':  not cellDataX['value'],
															   'caller': 'Model.setData'})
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
		self._log.debug('')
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

	def __getRows(): pass
	# Note: The getXXX method naming does not follow the Qt naming conventions.
	# We will be renaming these, so that methods will be named `indexes()`,
	# not `getIndexes()`, etc

	def cellUnderMouse(self):
		# not much used, and seems to fail when selecting the lowest part of a row
		# 2023-03: Actually, this fails quite a lot with QClock rightclick
		pos = QtGui.QCursor.pos()
		localPos = self.mapFromGlobal(pos)
		# print('Cursor pos: %s' % pos)
		# print('Cursor mapped to view: %s' % localPos)

		indexAt = self.indexAt(localPos)
		if not indexAt.isValid():
			return None
		itemAt = indexAt.internalPointer()
		colConfigX, rowDataX, cellDataX = itemAt.rowInfo(
			index2017=indexAt, caller='_ViewBase.cellUnderMouse'
		)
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
		if indexes:
			return self.getIndexes('View.getRows')
		return self.getRowData()

	def visibleIndexes(self):
		"""Returns QModelIndexes for currenty visible rows"""
		# use first visible column, or we won't be able to get the visualRect
		# this is not enough? v=self;(v.indexAt(v.rect().topLeft()), v.indexAt(v.rect().bottomRight()))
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
			item = index.internalPointer()
			tm = timeit('internalPointer', tm)

			if item.isGroupingRow:
				continue

			## this fails if grouping, i think
			columnConfig = item.columnConfig(colnum, caller='View.getSelected')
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
		if LOGLEVELS['View.getSelectedIndexes']:
			self._log.nag2('')
		return self.selectionModel().selectedRows()

	def getSelectedItems(self): # rename
		if LOGLEVELS['View.getSelected']:
			self._log.debug('')
		return [index.internalPointer() for index in self.selectionModel().selectedRows()]

	def contextMenu(self, position):
		"""Builds the right click menu for the view."""
		self._log.debug('')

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
			_DEBUG_SELECTED = [x.sourcedata.get('ID', x.sourcedata.get('code')) for x in selected]
			_DEBUG_CONTROLLER_NAME = self.CONTROLLER._name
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
					if qshot.TYPE_CHECKING:
						# navigation helpers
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
					# stupid debugging:
					if qshot.TYPE_CHECKING:
						# navigation helpers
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
		self._log.debug('')
		from qshot.qt.gpl.message import PopupMessageWidget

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





	# ==============================================================================

	def _ORIG__LISTVIEW__________________________________________________________(self):
		pass
##class ListView(QtGui.QListView, _ViewBase):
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
		self._ViewBase__init__(controller, gridConfig, classes,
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
	def __super(): pass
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

	# oh god, guck me

	

	def isInDragArea(self, indexAt, itemAt=None):#, event):
		"""
		The DragArea is the part of the row that can be clicked in order to
		initiate dragging a row. By default, this is the top 20 pixels of the
		thumbnail cell.
		"""
		if isinstance(self, QtGui.QTreeView):
			itemAt = itemAt or indexAt.internalPointer()
			if not itemAt:
				return False
			if itemAt.columnConfig(indexAt).draggable:
				# whole cell is draggable
				return True
			if itemAt.isGroupingRow\
			   or itemAt.columnConfig(indexAt).datatype not in (None, '', 'filmstrip','thumbnail'):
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
		if not self.gridConfig['enableDragXXX']:
			return False
		if event.button() == Qt.MiddleButton:
			return True

		itemAt = indexAt.internalPointer()
		if not itemAt or itemAt.isGroupingRow:
			return False

		columnConfig = itemAt.columnConfig(indexAt, caller='View.isDraggable')
		if columnConfig.draggable:
			# whole cell is draggable
			return True

		isInDragArea = self.isInDragArea(indexAt, itemAt)

		if self._isListView and isInDragArea:
			return True
		return isInDragArea\
		       and itemAt.columnConfig(indexAt).datatype \
		       in ('filmstrip','thumbnail')


	def _startDragging(self, event):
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
		drag.setMimeData(mimeData)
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
			import qshot.api.gallery as api_gallery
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



# Various slots that exist on both views. Most of these are implemented on
# _ViewBase or DragDrop_mixin, but we still have to override the actual slots
# on the QTreeView/QList View classes, as PySide doesn't notice overriden methods
# in inherited classes.

from .view import TreeView
ListView.selectionChanged  = TreeView._selectionChanged
ListView.mousePressEvent   = TreeView._mousePressEvent
ListView.mouseReleaseEvent = TreeView._mouseReleaseEvent
ListView.mouseMoveEvent    = TreeView._mouseMoveEvent
ListView.focusInEvent      = TreeView._focusInEvent
ListView.focusOutEvent     = TreeView._focusOutEvent


# Same as above, but better way of doing it
def _selectAll(self, class_):
	super(class_, self).selectAll()
	self._emitSelectionChange('emitSelectionChanged', 'selectAll')
	self._emitSelectionChange('afterSelectionChanged', 'selectAll')
#TreeView.selectAll = lambda slf: _selectAll(slf, TreeView)
ListView.selectAll = lambda slf: _selectAll(slf, ListView)

def _clearSelection(self, class_): #, blockSignals=False
	"""http://doc.qt.io/qt-4.8/qabstractitemview.html#clearSelection"""
	super(class_, self).clearSelection()
	self._emitSelectionChange('emitSelectionChanged', caller='View.clearSelection')
	self._emitSelectionChange('afterSelectionChanged', 'selectAll')
#TreeView.clearSelection = lambda slf: _clearSelection(slf, TreeView)
ListView.clearSelection = lambda slf: _clearSelection(slf, ListView)

'''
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
#TreeView.paintEvent = lambda slf, ev: _paintEvent(slf, TreeView, ev)
#ListView.paintEvent = lambda slf, ev: _paintEvent(slf, ListView, ev)
'''