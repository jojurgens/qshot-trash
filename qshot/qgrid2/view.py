"""
http://doc.qt.io/qt-4.8/qtreeview.html
http://doc.qt.io/qt-4.8/qtreeview-members.html

"""
'''
Fancy schamncy


TODO (big ones)

Multi level grouping
Multi columns sorting
Grouping in ListView (thumbnail mode)
Card view
'''
__all__ = ['TreeView','ListView']


import os, time
import pprint
tm = time.time()

import qshot
from qshot.qt.QtCore import *
from qshot.qt.QtGui import *
import qshot.qt.delayedSignalProxy
from qshot import Path

from _import_modules import *
import _import_modules as CONFIG
import qshot.config as qshotConfig
from qshot.lib.dicts import sdict
import qshot.qt.darkscheme
import qshot.qt.tank.debug as qtdb
import qshot._shameful_hacks as shame
import qshot._compat as compat
import menus
import delegates
from config import SIGNALS, CLICK, DOUBLECLICK, DELEGATES, CONTEXT_SIGNALS, DELEGATE_DRAW_GRID
from model import TreeModel
import columns
import methods
import scratch

CHECKBOX_BETA = False
KEYPRESS = True
import qshot.loggers
NAG = qshot.loggers.annoying_logging

EMIT_DATA = qshotConfig.EMIT_DATA

CRAZYPRINT = False
def _DEBUG(text):
	if CRAZYPRINT:
		tits(text)
# ==============================================================================

class _GroupingMixin(object):

	__logname = 'qgrid.view._GroupingMixin'
	__debug   = qshot.loggers.register_logger(__logname).debug

	def setGrouping(self, columnName=None, secretArgument=None):#, refreshModel=True):
		'''Set grouping to given column. Remove all grouping if columnName is None'''
		self.__debug('')
		if not secretArgument:
			secretArgument
		#if columnName:
		columnName = str(columnName)
		if self.columns()._columns_[0]['name']==' ':
			self.showColumn(' ')
		self.groupBy = columnName
		self.setRootIsDecorated(True)
		self.setUniformRowHeights(False)
		self.setIndentation(12)

		self.expandAll()
		self.spanAll(True)


	def setTaskGrouping(self, step, what):
		step, what = str(step), str(what)
		self.setGrouping('task:%s/%s'%(step, what))


	def _setGroupingOff(self, groupingHACK=False, setModelShit=True, secretArgument=None):
		self.setGroupingOff2(groupingHACK, setModelShit, secretArgument) # breakpoint 2014-10-02

	def setGroupingOff2(self, groupingHACK=False, setModelShit=True, secretArgument=None):
		self.__debug('')
		if not secretArgument:
			secretArgument
		self.groupBy = ''
		self.setRootIsDecorated(False)
		self.setUniformRowHeights(True)
		self.setIndentation(0)
		self.spanAll(False)

		if self.columns()._columns_[0]['name']==' ':
			self.hideColumn(' ')

	def spanAll(self, state):
		'''Span all top level entries (grouping rows).'''
		self.__debug('')
		if qshotConfig.MULTI_GROUPING:
			scratch.VIEW_spanAll(self)
		else:
			row_count = self.model().rowCount(QtCore.QModelIndex())
			for row in range(row_count):
				self.setFirstColumnSpanned(row, QtCore.QModelIndex(), state)


	def expandGroups(self, matchText=''):
		self.__debug('')
		indexes = self.getIndexes()
		for index in indexes:
			self.expand(index)

	def collapseGroups(self, matchText=''):
		self.__debug('')
		indexes = self.getIndexes()
		for index in indexes:
			self.collapse(index)


# ==============================================================================

class _DragDropMixin(QtCore.QObject):

	__logname = 'qgrid.view._DragDropMixin'
	__debug   = qshot.loggers.register_logger(__logname).debug

	def _mousePressEvent(self, event):
		'''Start drag and drop operation.'''
		indexAt = self.indexAt(event.pos())
		itemAt = indexAt.internalPointer()
		selectedIndexes = self.getSelectedIndexes('_DragDropMixin._mousePressEvent')
		self._selectedRowsOnMouseDown_NOT_ON_DRAG_DAMNIT = [idx.row() for idx in selectedIndexes]

		if self.isDraggable(event, indexAt, itemAt):
			"""
			If clicked row is among those already selected, do not change
			selection, so that all selected rows will be dragged.
			If another set of rows are selected than the one clicked,
			change selection to clicked row."""
			selectedRows = [x.row() for x in selectedIndexes]
			if indexAt.row() not in selectedRows:
				# Select the row
				self.__debug('clicked draggable area; select clicked row (call mouseClickEvent %s/%s)' % (indexAt.row(), selectedRows))
				# Calls to super mousePressEvent have to go through QTreeView/QListView
				# classes because PySide
				self._super_mousePressEvent(event)
				selectedIndexes = [indexAt]
			else:
				self.__debug('clicked draggable area; SKIP mouseClickEvent %s/%s' % (indexAt.row(), selectedRows))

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

		if indexAt.isValid():
			item = indexAt.internalPointer()
			if item and not item.isGroupingRow:
				colConfig = item.columnConfig(indexAt)
				if colConfig.code == 'PLACEHOLDER':
					colConfig = item.columnConfig(indexAt)
					raise TypeError('placeholder')
				elif colConfig.singleClick:
					self.edit(indexAt)

		# Emit mousePressed *after* super().mousePressEvent has been called
		# This is used by Note grid's status menu
		self.mousePressed.emit(event)


	def _mouseMoveEvent(self, event):
		'''If mouse is over thumbnail's drag area, start drag and drop operation
		OR show ForbiddenCursor.'''
		# PySide fix: slots are overridden on QTreeView/QListView classes, which call this

		# This is pointless until we know for sure if file exists
		self.__class__._last_under_mouse = [self]

		if self._drag['mouseDown'] and not self._drag['isDragging']:
			self._startDragging(event)
			self._drag['isDragging'] = True
		else:
			self._super_mouseMoveEvent(event)
			indexAt = self.indexAt(event.pos())
			if not indexAt and 'qshot-dev' in __file_original__:
				# event.pos OR cursor pos - isnt that completely pointless
				raise Exception("indexAt = self.indexAt(self.cursor().pos())")
			elif not indexAt:
				indexAt = self.indexAt(self.cursor().pos())
			if not indexAt:
				return

			itemAt = indexAt.internalPointer()
			if itemAt and not itemAt.isGroupingRow:
				dataAt = itemAt.getRowCell(indexAt.column())

				if dataAt and not isinstance(dataAt, dict):
					if dataAt._columnConfig.datatype=='bool': # 2.6.5 gridCheckBox
						# Todo: Having to emit dataChanged constantly while hovering
						# checkbox columns - otherwise, cell may not refresh when mouse leaves hover area
						if qshot._QT5:
							self.model().dataChanged.emit(indexAt, indexAt, [Qt.DisplayRole])
						else:
							self.model().dataChanged.emit(indexAt, indexAt)

				# deprecated in dev branch
				#def restoreCursor():
				#	if hasattr(self, '_currentCursor'):
				#		if self.cursor() != self._currentCursor:
				#			self.setCursor(self._currentCursor)

				if self.isDraggable(event, indexAt, itemAt):
					if self.isInDragArea(indexAt):
						self._currentCursor = self.cursor()
						self.setCursor(Qt.OpenHandCursor)
					else:
						#restoreCursor() # group branch
						self.setCursor(Qt.ArrowCursor)
				else:
					#restoreCursor() # group branch
					self.setCursor(Qt.ArrowCursor)

				if not itemAt or itemAt.isGroupingRow:
					self._underCursor['index'] = indexAt
					self._underCursor['data'] = None
				else:
					# Emit dataChanged, so that the filmstrip updates (perhaps we can use repaint?)
					if dataAt.__class__.__name__=='FilmStripCell':
						if qshot._QT5:
							self.model().dataChanged.emit(indexAt, indexAt, [Qt.DisplayRole])
						else:
							self.model().dataChanged.emit(indexAt, indexAt)
					self._underCursor['index'] = indexAt
					self._underCursor['data'] = dataAt

					# Emit dataChanged, so that the filmstrip updates (perhaps we can use repaint?)
					if SIGNALS:
						if qshot._QT5:
							self.model().dataChanged.emit(indexAt, indexAt, [Qt.DisplayRole])
						else:
							self.model().dataChanged.emit(indexAt, indexAt)

		if self._resizingColumns:
			self._updateThumbnailSize()

		selectedIndexes = self.getSelectedIndexes('_DragDropMixin._mouseMoveEvent')
		self._selectedRowsOnMouseDown = [idx.row() for idx in selectedIndexes]


	def _startDragging(self, event):
		DRAG_ACTION = None
		indexAt = self._drag['indexAt']

		selectedIndexes = self.getSelectedIndexes('_DragDropMixin._startDragging')
		if indexAt.row() not in [x.row() for x in selectedIndexes]:
			print 'SELECT DRAG ROW', indexAt.row()
			itemAt = indexAt.internalPointer()
			if not itemAt:
				self.stopDrag()
				return
			indexes = [indexAt]
			slected = [itemAt.sourceData()]
		else:
			indexes = self.getSelected()
			slected = [x.sourcedata for x in indexes]
		print 'dragging %i files' % len(slected)

		isWithinDragArea = True
		mimeData, pixmap = self._dragHandler(slected, indexAt)
		if mimeData is None:
			return
		# create the drag
		drag = QtGui.QDrag(self)
		drag.setMimeData(mimeData)
		drag.setPixmap(pixmap)
		#drag.setHotSpot(event.pos())
		dropAction = drag.exec_(Qt.CopyAction, Qt.CopyAction)

	def _dragHandler(self, slected, indexAt):
		"""Qshot specific code"""
		from qshot import Path
		import view_drag_drop
		from qshot.gui.main_config import DRAGDROP_HACK_USJA_BUSJA as dragOptions

		pixmap = self._getDragImage(slected, indexAt)
		mimeData = QtCore.QMimeData()

		# set pickled row data. This is used - among other things - when dropping to Maya
		sourcedata = indexAt.internalPointer().sourceData()
		sourcedata = sourcedata.copy()

		for k, v in sourcedata.items():
			if v is None or isinstance(v, dict):
				continue
			if isinstance(v, Path):
				sourcedata[k] = unicode(v)
			elif not isinstance(v, (basestring, int, float)):
				sourcedata[k] = unicode(v)

		try:
			mimeData.setData('application/qgrid_dragdrop', cPickle.dumps(sourcedata))
		except:
			pass
		mimeData.setData('dragSource', str(id(self)))
		mimeData.setData('entity_type', sourcedata['entity_type'])

		if sourcedata['entity_type'] == 'Note':
			mimeData.setData('note_id', sourcedata['id'])
			mimeData.setText("  ### Please drop this note on a shot ###")

		elif sourcedata['entity_type'] == 'Shot':
			mimeData.setData('shot_id', str(sourcedata['id']))
			if dragOptions['Shot']=='nukeReadNode':
				view_drag_drop.drag_to_nuke('Shot', slected, mimeData)
			else:
				view_drag_drop.dragFile('Shot', dragOptions['Shot'], slected, mimeData)
				DRAG_ACTION = Qt.CopyAction

		elif sourcedata['entity_type'] in ('Take', 'Version'):
			if dragOptions['Shot']=='nukeReadNode':
				view_drag_drop.drag_to_nuke(sourcedata['entity_type'],
			                                sourcedata, mimeData)
			else:
				view_drag_drop.dragFile(sourcedata['entity_type'],
			                            dragOptions['Shot'], slected, mimeData)

		elif sourcedata['entity_type'] == 'Movie':
			paths = [os.path.normpath(x['path_base']) for x in slected]
			mimeData.setUrls(map(QtCore.QUrl.fromLocalFile, paths))

		else:
			operation = 'reference'
			paths = []
			entity_type = slected[0]['entity_type']
			if entity_type=='Shot':
				slected = [slected[0]]
				operation = 'open'

			paths = self._getDragFiles(entity_type, slected)

			if not paths:
				return None, None

			if any([e['error'] for e in paths]):
				self.showPopupMessage(
			        '<br>'.join([e['error'] for e in paths if e['error']]),
			        showWhileMouseDown = True,
			        timeout = 1000,
			        pos = event.pos()
			    )

			# for assets, use custom drag metadata format, in order to drag drop assets into Maya
			# TODO: Different drag options for shots/seqs: Maya Nuke Premiere etc
			if entity_type in ('Asset', 'Shot'):
				paths = 'qshot_drag|%s|%s||%s' % (entity_type, operation, paths)
				mimeData.setUrls([QtCore.QUrl.fromLocalFile(paths)])
			else:
				# two different path keys around here - path and filepath
				paths = [p.get('path', p.get('filepath')) for p in paths]
				urls = map(QtCore.QUrl.fromLocalFile, paths)
				mimeData.setUrls(urls)
		return mimeData, pixmap

	def _getDragPath(self, x):
		filepath = ''
		entity_type = x['entity_type']
		code = x['code']
		if entity_type=='Asset':
			filepath = x['path_ref']
			if not filepath:
				return
			if filepath and '/' not in filepath:
				# new/old style
				filepath = '{path_root}/{path_ref}'.format(**x)

		elif entity_type==qshot.ASSETFILE:
			filepath = x['path']

		elif entity_type == 'Shot':
			scene_id = x['scene_id']
			if scene_id:
				from qshot.sql.model import Scene
				scene = Scene.find_one(Scene.id == scene_id)
				filepath = 'WHAT FUCKING HACK IS THIS /footage/%s/anim/%s_anim.ma' \
			        % (scene.seqname, scene.code)

		return filepath

	def _getDragFiles(self, entity_type, slected):
		paths = []
		for x in slected:
			filepath = Path(self._getDragPath(x))
			entry = {'entity_type': entity_type,
		             'error': '',
		             'filepath': unicode(filepath),
		             'path': unicode(filepath)}

			if not filepath or filepath=='.':
				entry['error'] = ("<b>%s:</b> No master file." % x['code'])
				continue
			elif not Path(filepath).exists():
				entry['error'] = ("<b>%s:</b> File not found." % x['code'])
				continue
			elif Path(filepath).size_bytes()==0:
				entry['error'] = ("<b>%s:</b> File is 0 kb." % x['code'])
				continue

			if entity_type=='Asset':
				entry['namespace'] = x['code']

			paths.append(entry)
		return paths


	def _getDragImage(self, slected, indexAt):
		visualRect = self.visualRect(indexAt)
		if isinstance(self, QtGui.QTreeView) and self.header().isVisible():
			visualRect = QtCore.QRect(visualRect.x(),
		                              visualRect.y() + self.header().height(),
		                              visualRect.width(),
		                              visualRect.height())# + self.header().height())

		pixmap = QtGui.QPixmap.grabWidget(self, visualRect)

		painter = QtGui.QPainter(pixmap)
		r = pixmap.rect()

		if len(slected)>1:
			##painter.setCompositionMode(painter.CompositionMode_DestinationIn)
			painter.fillRect(pixmap.rect(), QtGui.QColor(188, 188, 188, 200))
			textRect = QtCore.QRect(r.x()+3, r.y(), r.width(), r.height()-2)
			painter.drawText(textRect,
		                     Qt.AlignLeft | Qt.AlignBottom, '%i files' % len(slected))
		else:
			painter.setCompositionMode(painter.CompositionMode_DestinationIn)
			painter.fillRect(pixmap.rect(), QtGui.QColor(0, 0, 0, 210))
		painter.end()
		return pixmap


	def isInDragArea(self, indexAt, itemAt=None):#, event):
		"""
		The DragArea is the part of the row that can be clicked in order to
		initiate dragging a row. By default, this is the top 20 pixels of the
		thumbnail cell.
		"""
		#if self.APP_HACK.__name__=='qload':
		#	return True

		if isinstance(self, QtGui.QTreeView):
			itemAt = itemAt or indexAt.internalPointer()
			if not itemAt:
				return False
			if itemAt.columnConfig(indexAt).draggable:
				# whole cell is draggable
				return True
			if itemAt.isGroupingRow\
			   or itemAt.columnConfig(indexAt).datatype not in (None, '', 'filmstrip','thumbnail','image'):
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
			return curPos.y() < y + 10 #or curPos.x() < x + 10
		elif h<200:
			return curPos.y() < y + 20 #or curPos.x() < x + 10
		else:
			return curPos.y() < y + 30 #or curPos.x() < x + 10


	def isDraggable(self, event, indexAt, itemAt):
		'''Returns True if currently selected cell can be dragged.

		Usually at least one of the following has to be true for a cell to be
		draggable:

		 * The view is a QListView.
		 * The middle mouse button is down.
		 * The user is hovering the upper 20 pixels of the thumbnail cell.
		 '''
		#if self.APP_HACK.__name__=='qload':
		#	return True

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

		if isinstance(self, QtGui.QListView) and isInDragArea:
			return True
		return isInDragArea\
		       and itemAt.columnConfig(indexAt).datatype \
		       in ('filmstrip','thumbnail','image')


	def _dragEnterEvent(self, event):
		if event.mimeData().hasUrls()\
		   or str(event.mimeData().data('entity_type'))=='Note':
			# only accept drags that have urls - ie dragged from
			# file system or a web browser
			self.__debug('dragEnterEvent accept')
			event.accept()
		else:
			self.__debug('dragEnterEvent ignore')
			event.ignore()


	def _dragMoveEvent(self, event):
		if str(event.mimeData().data('dragSource')) == str(id(self)):
			event.ignore()
			return
		if event.mimeData().hasUrls()\
		   or str(event.mimeData().data('entity_type'))=='Note':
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
		self.__debug('')
		if str(event.mimeData().data('entity_type'))=='Note':
			# cheap Note drag hack
			index = self.indexAt(event.pos())
			internalPointer = index.internalPointer()
			dataAtPointer = internalPointer and internalPointer.itemData[index.column()] or None
			sourcedata = dataAtPointer._rowSourceData
			if sourcedata['entity_type'] == 'Shot':
				note_id = int(event.mimeData().data('note_id'))
				import qshot.sql.model as m
				note = m.Note.find_one(m.Note.id==note_id)
				shot = m.Shot.find_one(m.Shot.id==sourcedata['id'])
				note.linked_entity_type = 'Shot'
				note.shots = [shot]
				note.link_code = shot.code
				if 'solan2' in shot.projectname:
					note.set_task_step('shoot')
				note.project = shot.project
				note.commit()
				self.showPopupMessage('  Assigned Note to %s  '%shot.code,
				                      styleSheet='background-color: rgb(255,255,204); color:black')
				return


		url_strings = [url.toString() for url in event.mimeData().urls()]
		print 'DragDropListWidget.QDropEvent: %s items' % len(url_strings)
		filepaths = []

		if event.mimeData().hasFormat('application/qgrid_dragdrop'):
			if str(event.mimeData().data('dragSource')) == str(id(self)):
				print 'Reject drop from same view'
				return
			# accept drop if this is a file path
			for url in url_strings:
				if not url.startswith('file:///'):
					print 'Rejecting drop from another grid'
					event.ignore()
					return

		for url in event.mimeData().urls():
			if isinstance(url, QtCore.QUrl): # probably dont need this
				urlString = url.toString()
				if 'http:' in urlString.lower() or 'https:' in urlString.lower():
					filename = self._downloadImage(urlString)
					if filename:
						filepaths.append(filename)
				else:
					# Possible solution if this won't work on OsX, not tested:
					#     from Foundation import NSURL
					#     localFile = str(NSURL.URLWithString_(str(url.toString())).filePathURL().path())
					#     https://gist.github.com/benjaminirving/f45de3bbabbcacd3ca29
					localFile = unicode(url.toLocalFile())
					if not localFile:
						# QUrl.toLocalFile() just returns an empty string (in PySide and PyQt5)
						import urllib
						localFile = urllib.unquote(urlString)
					if localFile:
						filepaths.append(localFile)
			else:
				filepaths.append(unicode(url.toLocalFile()))

		index = self.indexAt(event.pos())
		internalPointer = index.internalPointer()
		dataAtPointer = (internalPointer.getRowCell(index.column())
		                 if internalPointer else None)

		if SIGNALS:
			self.receivedDropShit.emit(self, dataAtPointer, filepaths)


	def _downloadImage(self, url):
		message = ("Couldn't figure out image url.\n\n"
                   "Try to right click the image in the browser\n"
                   "and select 'Open image in new tab', then\n"
                   "drag that image into Qshot. If that doesn't\n"
                   "work, save it to disk first")

		ext = url.lower().split('.')[-1]
		if ext not in ('png','jpg','jpeg','gif'):
			QtGui.QMessageBox.information(self,
		        'Error', message, QtGui.QMessageBox.Ok)
			return

		from urllib import urlretrieve
		import tempfile
		tempdir = tempfile.gettempdir()
		filename = url.split('/')[-1]

		try:
			urlretrieve(url, tempdir+'/'+filename)
		except:
			QtGui.QMessageBox.information(self,
		        'Error', message, QtGui.QMessageBox.Ok)
			return
		return tempdir+'/'+filename


	# text drop
	def __dragMoveEvent(self, event):
		self.__debug('')
		if event.mimeData().hasUrls:
			event.setDropAction(Qt.CopyAction)
			event.accept()
		else:
			event.ignore()

	# text drop
	def __dropEvent(self, event):
		self.__debug('')
		if event.mimeData().hasUrls:
			event.setDropAction(Qt.CopyAction)
			event.accept()
			l = []
			for url in event.mimeData().urls():
				l.append(str(url.toLocalFile()))
			if SIGNALS:
				self.emit(SIGNAL("dropped"), l)
		else:
			event.ignore()


# ==============================================================================


class _ResizeImage_mixin(object):

	__logname = 'qgrid.view._ResizeImage_mixin'
	__info     = qshot.loggers.register_logger(__logname).info
	__debug   = qshot.loggers.register_logger(__logname).debug
	__nag     = __debug

	def printColumnWidths(self):
		import pprint
		#xx = dict((x,v) for x,v in self.getColumnWidths().items() if v!=0)
		print pprint.pformat(self.getColumnWidths())

	def onColumnResized(self, colnum, width, *x): # self.printColumnWidths()
		if qshot.loggers.annoying_logging['TreeView.onColumnResized']:
			self.__nag('onColumnResized')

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
		if qshot.loggers.annoying_logging['TreeView.thumbnail_resize']:
			self.__nag('_updateThumbnailSize')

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
			'rowHeight': rowHeight,
			'thumbSize': thumbSize
		})

		"""We've resized a thumbnail column (todo: check for this), so emit
		'layoutChanged' in order to redraw the gui (model.data is called with the
		SizeHint role when 'layoutChanged'; by default this only happens when
		initing the model)"""
		if SIGNALS:
			self.model().layoutChanged.emit()

		"""Set resizingColumns to True while resizing columns. When dragging is
		done, the view.mouseMoveEvent will emit a final 'layoutChanged' signal, to
		ensure the gui is updated correctly (doesnt always happen when resizing
		thumbnail columns quickly)"""
		self._resizingColumns = False


	def getInitialThumbnailSize(self):
		column = self.resizableImage()
		columnWidth = int(self.columnWidth(column['num']))

		if any([c.code=='thumbnail' for c in self.columns().getHidden()]):
			return (columnWidth,
			        self.gridConfig['delegates']['minimumRowHeight'],
			        1)
		minimumWidth = self.gridConfig['delegates']['minimumColumnWidth']# 35
		displayWidth = ((columnWidth >= minimumWidth) \
		                 and columnWidth or minimumWidth)
		ratio = self.gridConfig['delegates']['thumbnailRatio']

		rowHeight = int((displayWidth/ratio))
		if rowHeight < self.gridConfig['delegates']['minimumRowHeight']:
			rowHeight = self.gridConfig['delegates']['minimumRowHeight']

		if displayWidth < (rowHeight * ratio):
			displayWidth = (rowHeight * ratio)

		thumbSize = self.getThumbnailSize(column, rowHeight)
		return displayWidth, rowHeight, thumbSize


	def getThumbnailSize(self, column, rowHeight=None):
		if qshot.loggers.annoying_logging['TreeView.thumbnail_resize']:
			self.__nag('getThumbnailSize')

		sizes = CONFIG.thumbnail_sizes[:]
		sizes = column.get('thumbnail_sizes', sizes)[:]
		sizes.reverse()

		rowHeight = rowHeight or self.getRowHeight()

		for i, (width, height) in enumerate(sizes):
			if rowHeight >= height:
				if i != 0:
					return sizes[i-1][0]
				else:
					return sizes[i][0]
		return sizes[-1][0]


	def resizableImage(self):
		for c in self.columns():
			if c.datatype in ('image', 'filmstrip'):
				return c


# ==============================================================================

class _ViewBase(_DragDropMixin):
	_last_under_mouse = [None]

	__logname = 'qgrid.view._ViewBase'
	__debug   = qshot.loggers.register_logger(__logname).debug


	if 'dark' in qshot._color_scheme():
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

	def __init__(self, controller, viewManager, gridConfig, classes,
	             groupBy, sortBy, objectName='', **swallow):

		self.DICT = self.__dict__
		self._hex = str(self).split(' ')[-1][:-1]
		if not objectName:
			print 'WARNING: View has no objectName'
			self.setObjectName(str(self))
		else:
			self.setObjectName('%s-%s' % (objectName, self.__class__.__name__))
		qtdb.monitor_qobject_lifetime(self)


		self.CONTROLLER = controller
		self.viewManager = viewManager
		self._underCursor = {'index': None, 'data': None}
		#self.currentCursor = Qt.ArrowCursor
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
		self._selectedRowsOnMouseDown = []
		self._selectedRowsOnMouseDown_NOT_ON_DRAG_DAMNIT = []
		self._wheelEventHappened = None
		if qshotConfig.SHOW_GRID_FOCUS:
			self.setSty2leSheet('{noFocus}{header}'.format(**self._styleSheets))

		self.setMouseTracking(True)
		self.setAcceptDrops(bool(gridConfig['acceptDropXXX']))
		self._drag = {
			    'mouseDown': False,
			    'indexAt': None,
			    'isDragging': False
			}
		if KEYPRESS:
			from qshot.qt.delayedSignalProxy import SignalProxy
			self._delayedSignalProxy =SignalProxy(self,
			                                      self._delayedSignalReceiver, 0.2, self._emitDelayedSignal)

		self.setContextMenuPolicy(Qt.CustomContextMenu)
		self.customContextMenuRequested.connect(self.contextMenu)

##		if not qshot.SCHEME=='light':
##			colorScheme = qshot.qt.darkscheme.DarkScheme(lazy=True)
##			colorScheme.applyViewScheme(self)

	def _focusInEvent(self, event):
		if qshotConfig.SHOW_GRID_FOCUS or 'qshot-dev' in __file__:
			self.setStyleSheet('{focused}{header}'.format(**self._styleSheets))
		# 0: Not focused, 1: focused, 2: set after first mousePress
		self._focused = 1

	def _focusOutEvent(self, event):
		if qshotConfig.SHOW_GRID_FOCUS or 'qshot-dev' in __file__:
			self.setStyleSheet('{focused}{noFocus}'.format(**self._styleSheets))
		# 0: Not focused, 1: focused, 2: set after first mousePress
		self._focused = 0


	def _emitDelayedSignal(self):
		self.__debug('')
		if SIGNALS:
			self.signal_afterSelectionChanged_delayed.emit(self, self.getSelected())

	def __selectionChanges(self):pass

	def clear(self):
		self.__debug('')
		self.CONTROLLER.clear()

	# --------------------------------------------------------------------------
	# Various slots that exist on both views. The actual slots have to be set
	# on each view, as putting them on mixin classes doesn't work with PySide
	def _mouseReleaseEvent(self, event): # knut 14 apr removed
		indexes = self.getSelectedIndexes()
		selected = [idx.row() for idx in indexes]
		# 2.6.5 gridCheckBox
		# possible bug: What happens if releasing a drop
		if qshotConfig.SINGLECLICK_CHECKBOX and self._focused==2\
		   and isinstance(self, TreeView):
			# Don't activate checkBoxes if this is after the first click that focuses the grid
			shame.checBox_view_mouseReleaseEvent(self, event, indexes)

		# 0: Not focused, 1: focused, 2: set after first mousePress
		self._focused = 2
##		print selected != self._selectedRowsOnMouseDown, selected, self._selectedRowsOnMouseDown
##		print selected != self._selectedRowsOnMouseDown_NOT_ON_DRAG_DAMNIT, selected, self._selectedRowsOnMouseDown_NOT_ON_DRAG_DAMNIT
		if selected == self._selectedRowsOnMouseDown_NOT_ON_DRAG_DAMNIT:
			# hmmm, should we call super or will that mess up dragging or what
			# i think this works, but let's be careful
			self._super_mouseReleaseEvent(event)
			selected = [idx.row() for idx in self.getSelectedIndexes()]
			if selected != self._selectedRowsOnMouseDown_NOT_ON_DRAG_DAMNIT:
				self._emit_AFTER_selectionChanged()
			return

		if selected != self._selectedRowsOnMouseDown_NOT_ON_DRAG_DAMNIT:
			self._emit_AFTER_selectionChanged()

		if hasattr(self, 'stopDrag'): # if inheriting DragDrop_mixin
			self.stopDrag()
		self._super_mouseReleaseEvent(event)
	"""
	knut 14 apr removed
	def _setDragState(self, mouseDown=-1, indexAt=-1, isDragging=-1):
		if mouseDown != -1:
			self._drag['mouseDown'] = mouseDown
		if indexAt != -1:
			self._drag['indexAt'] = indexAt
		if isDragging != -1:
			self._drag['isDragging'] = isDragging
	"""


	def eventFilter(self, widget, event):
		if widget is self\
		   and event.type() == QEvent.MouseButtonRelease \
		   and event.button() == Qt.MidButton:
			if self._popupMessage and self._popupMessage.showWhileMouseDown:
				self._popupMessage.hide()
				self._popupMessage.showWhileMouseDown = False
			return True
		return False

	def selectRows(self, indexes, blockSignals=False):
		self.__debug('')
		#visibleTop = self.indexAt(self.rect().topLeft())
		#visibleBottom = self.indexAt(self.rect().bottomRight())
		#self.visualRect(indexes[0])
		#self.indexAt(self.rect().bottomLeft()).row()
		if not isinstance(indexes, list):
			indexes = [indexes]
		elif not indexes:
			return
		if isinstance(indexes[0], int):
			indexes = [ind for ind in self.getIndexes() if ind.row() in indexes]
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
			# deprecated 2017-07 self._emit_ALL_selectionChanged()
			self._emit_AFTER_selectionChanged()


		if SIGNALS:
			self.model().layoutChanged.emit()


	def _selectionChanged(self, deselected, selected):
		# PySide fix: slots are overridden on QTreeView/QListView classes, which call this
		#print 'selectionChanged', deselected, selected
		if self._isEditingCell:
			raise Exception('_isEditingCell')
		if self._drag['mouseDown'] and not self._drag['isDragging']:
			self.__debug('Dragging; cancel selectionChanged')
			return
		self._emit_ON_selectionChanged()

	if qshotConfig.ASSTOOL_TEST:
		def setActiveCell(self, index):
			if len(self.getSelectedIndexes()) != 1:
				self.ACTIVE_ITEM = None
			else:
				row, col = index.row(), index.column()
				if self.ACTIVE_ITEM != [row, col]:
					self.ACTIVE_ITEM = [row, col]#, item, columnConfig
					self.model().layoutChanged.emit()


	def _emit_ON_selectionChanged(self):
		'''Emits the selectionChanged signal.

		This can also be called manually in order to force updating guis that
		rely on the grid selection.'''
		if not SIGNALS:
			return
		self.__debug('_emit_ON_selectionChanged start')

		if qshotConfig.EMIT_DATA:
			#_DEBUG('_emit_ON_selectionChanged() > self.getSelected()')
			selected = self.getSelected()
			#_DEBUG('_emit_ON_selectionChanged() > self.signal_selectionChanged_DATA.emit(self, selected)')
			self.TITFUCK = time.time()
			self.signal_selectionChanged_DATA.emit(self, selected)

			if qshot.QGRID_SELECTIONCHANGED_DRASTIC_REFACTOR:
				self.SELECTION_CHANGED_SIGNAL.emit({'selected': selected,
				                                    'time': time.time(),
				                                    'view': self})
			else:
				self.SELECTION_CHANGED_SIGNAL.emit({'view':self})

		if qshotConfig.EMIT_INDEXES:
			#_DEBUG('_emit_ON_selectionChanged() > self.getSelectedIndexes()')
			selectedIndexes = self.getSelectedIndexes('_ViewBase._emit_ON_selectionChanged')
			#_DEBUG('_emit_ON_selectionChanged() > self.signal_selectionChanged_INDEXES.emit(self, selected)')
			self.signal_selectionChanged_INDEXES.emit(self, selectedIndexes)
		self.__debug('_emit_ON_selectionChanged done')

	def _emit_AFTER_selectionChanged(self):
		if not SIGNALS:
			return
		self.__debug('')
		if qshotConfig.EMIT_DATA:
			#_DEBUG('_emit_AFTER_selectionChanged() > self.getSelected()')
			selected = self.getSelected()
			#_DEBUG('_emit_AFTER_selectionChanged() > self.signal_afterSelectionChanged_DATA.emit(self, selected)')
			self.signal_afterSelectionChanged_DATA.emit(self, selected)
		if qshotConfig.EMIT_INDEXES:
			#_DEBUG('_emit_AFTER_selectionChanged() > self.getSelectedIndexes()')
			selectedIndexes = self.getSelectedIndexes('_ViewBase._emit_AFTER_selectionChanged')
			#_DEBUG('_emit_AFTER_selectionChanged() > self.signal_afterSelectionChanged_INDEXES.emit(self, selectedIndexes)')
			self.signal_afterSelectionChanged_INDEXES.emit(self, selectedIndexes)

# deprecated 2017-07
##	def _emit_ALL_selectionChanged(self):
##		if not SIGNALS:
##			return
##		self.__debug('')
##
##		if qshotConfig.EMIT_DATA:
##			selected = self.getSelected()
##			self.signal_selectionChanged_DATA.emit(self, selected)
##			self.signal_afterSelectionChanged_DATA.emit(self, selected)
##		if qshotConfig.EMIT_INDEXES:
##			selectedIndexes = self.getSelectedIndexes('_ViewBase._emit_ALL_selectionChanged')
##			self.signal_selectionChanged_INDEXES.emit(self, selectedIndexes)
##			self.signal_afterSelectionChanged_INDEXES.emit(self, selectedIndexes)

	def __getRows(): pass

	def getIndexes(self):
		return methods.getViewIndexes(self)

	def getItems(self):
		#_DEBUG('getItems() > [r.internalPointer() for r in self.getIndexes()]')
		return [r.internalPointer() for r in self.getIndexes()]

	TIMER_GET_SELECTED_count = 0

	def getRows(self, indexes=True): # DEPRECATED!
		if indexes:
			return self.getIndexes()
		return self.getRowData()


	def visibleIndexes(self):
		'''Returns QModelIndexes for currenty visible rows'''
		# use first visible column, or we won't be able to get the visualRect
		if isinstance(self, ListView):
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
		for rowNum in range(self.model().rowCount()):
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
	                  'cell','rownum', 'getRowCell',
	                  'count'))
	TIMER_GET_SELECTED_whatthefuck_single = {}

	if qshot.QGRID_SELECTIONCHANGED_DRASTIC_REFACTOR:
		def __getSelected(self):
			def timeit(what, tm):
				tm2 = time.time()
				self.TIMER_GET_SELECTED_whatthefuck[what] += (tm2-tm)
				return tm2

			TM = tm = time.time()
			indexes = self.selectionModel().selectedRows()
			tm = timeit('selectionModel', tm)

			rows = []
			for index in indexes:
				item = index.internalPointer()

				if item.isGroupingRow:
					continue
				#colnum = currentIndex.column()
				#tm = timeit('colnum', tm)

				# this fails if grouping, i think
				#columnConfig = item.columnConfig(colnum, caller='View.getSelected')
				#tm = timeit('columnConfig', tm)
				#
				#rownum = index.row()
				#tm = timeit('rownum', tm)

				rows.append((index, item, item.itemRowSourceData))
				tm = timeit('doodah', tm)

			self.TIMER_GET_SELECTED += (time.time()-TM)
			self.TIMER_GET_SELECTED_count += 1
			self.TIMER_GET_SELECTED_whatthefuck['count'] += len(indexes)
			print 'selection:',self.TIMER_GET_SELECTED_count, self.TIMER_GET_SELECTED
			return rows

		def getSelected(self):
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

				rownum = index.row()
				tm = timeit('rownum', tm)

				##cell = item.getRowCell(colnum)
				##tm = timeit('getRowCell', tm)
				rows.append(sdict(
					#item =      item,
					#row =      item,
					treeItemx = item,
					##celldata   = cell,
					#index =    index,
					#currentIndex = currentIndex,
					#rownum =   rownum,
					#colnum =   colnum,
					#rowdata =  item.itemData,
					sourcedata = item.itemRowSourceData,
					kolumnConfig = columnConfig,
					#celldata = item.getRowCell[colnum]
				))
				tm = timeit('doodah', tm)
				#rows[-1]['sourcedata'] = item.itemData[0]._rowSourceData
				#self.__debug('getSelected %i rows' % len(rows))
				#print('View.getSelected %i rows - %s sec' % (len(rows), time.time()-tm))

			self.TIMER_GET_SELECTED += (time.time()-TM)
			self.TIMER_GET_SELECTED_count += 1
			#print self.TIMER_GET_SELECTED_count, self.TIMER_GET_SELECTED
			if time.time()-TM > 0.2:
				print 'Get selection', (time.time()-TM)
			return rows
	else:
		def getSelected(self):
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
			print('***selectionModel indexes: %s' % round(time.time()-tm, 4))
			tm = timeit('selectionModel', tm)

			TM = tm = time.time()
			indexes = self.selectedIndexes()
			print('***selectedIndexes: %s' % round(time.time()-tm, 4))
			tm = timeit('selectedIndexes', tm)

			currentIndex = self.selectionModel().currentIndex()
			tm = timeit('currentIndex', tm)

			rows = []
			for index in indexes:
				item = index.internalPointer()
				tm = timeit('internalPointer', tm)

				if item.isGroupingRow:
					continue
				colnum = currentIndex.column()
				tm = timeit('colnum', tm)

				# this fails if grouping, i think
				columnConfig = item.columnConfig(colnum, caller='View.getSelected')
				tm = timeit('columnConfig', tm)

				rownum = index.row()
				tm = timeit('rownum', tm)

				cell = item.getRowCell(colnum)
				tm = timeit('getRowCell', tm)
				rows.append(sdict(
					#item =      item,
					#row =      item,
					treeItemx = item,
					celldata   = cell,
					#index =    index,
					#currentIndex = currentIndex,
					#rownum =   rownum,
					#colnum =   colnum,
					#rowdata =  item.itemData,
					sourcedata = item.itemRowSourceData,
					columnConfig = columnConfig,
					#celldata = item.getRowCell[colnum]
				))
				tm = timeit('doodah', tm)
				#rows[-1]['sourcedata'] = item.itemData[0]._rowSourceData
				#self.__debug('getSelected %i rows' % len(rows))
				#print('View.getSelected %i rows - %s sec' % (len(rows), time.time()-tm))

			self.TIMER_GET_SELECTED += (time.time()-TM)
			self.TIMER_GET_SELECTED_count += 1
			print self.TIMER_GET_SELECTED_count, self.TIMER_GET_SELECTED
			return rows

	def __printSelection(self):
		for k, v in self.TIMER_GET_SELECTED_whatthefuck.items():
			print k.ljust(20), v


	def getSelectedIndexes(self, caller=''): # rename
		if NAG['View.getSelected']:
			self.__debug('')
		return self.selectionModel().selectedRows()


	def getSelectedItems(self): # rename
		if qshot.loggers.annoying_logging['View.getSelected']:
			self.__debug('')
		return [index.internalPointer() for index in self.selectionModel().selectedRows()]


	def contextMenu(self, position):
		'''Builds the right click menu for the view.'''
		self.__debug('')

		if not position:
			# position isnt passed when double clicking
			globalPosition = QtGui.QCursor.pos()
			position = self.viewport().mapFromGlobal(globalPosition)
		else:
			# what's the point passing the position anyway
			globalPosition = self.viewport().mapToGlobal(position)

		selected = self.getSelected()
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
			_SELECTED = [x.sourcedata.get('ID', x.sourcedata.get('code')) for x in selected]
			_CONTROLLER_NAME = self.CONTROLLER._name
		except:
			pass

		controlKeyDown =  QtGui.QApplication.keyboardModifiers() & Qt.ControlModifier

		if first.treeItemx.isGroupingRow:
			# Show default qGrid menu on grouping rows.
			# isGroupingRow is set by model on each TreeItem
			menu = self._setupViewContextMenu(self, '')

		elif first.kolumnConfig.cellContextMenu and not controlKeyDown:
			# Clicked column has a custom contextmenu. This is set in the column config
			menu = first.kolumnConfig.cellContextMenu(self, self.APP_HACK)

		elif self._classes.get('GridContextMenuX'):
			# Entity type has custom menu class. Note that this is overridden by
			# the cell specific option above (first.columnConfig.cellContextMenu)
			# TODO: clean this up a lot better later
			#if qshotConfig.debug['reload_menu']
			func = self._classes['GridContextMenuX']
			menu = func(self, self.APP_HACK)

		self.showingContextMenu.emit(menu)

		if hasattr(menu, 'signal_command'):
			menu.signal_command.connect(
		        lambda *x: self.signal_command_view.emit(*x))

		menu.exec_(globalPosition)

	def _setupViewContextMenu(self, parent, colname, itemAt=None):
		if qshotConfig.debug['reload_menu']:
			reload(menus) # ok

		menu = menus.ViewMenu(
	                   parent,
	                   self.APP_HACK,
	                   view = self,
	                   columns = self.columns(),
	                   gridConfig = self.gridConfig,
	                   tearOff = False,
		               itemAt = itemAt
	    )
		menu.setupMenu(colname)

		menu.sig_showHideColumn.connect(lambda x: self.showHideColumn(x))
		menu.sig_showHideMultipleColumns.connect(lambda *x: self.showHideColumns(*x))
		menu.sig_setGlobalGridOption.connect(lambda x: self.setGlobalGridOption(**x))

		menu.sig_sortTaskColumn.connect( lambda *x: self.sortTaskColumn(*x))

		if CONTEXT_SIGNALS and hasattr(menu, 'groupingMenu') and isinstance(self, TreeView):
			menu.sig_setGrouping.connect(    lambda x: self.signal_setGrouping.emit(x))
			menu.sig_setGroupingOff.connect( lambda:   self.signal_setGrouping.emit('turnOffMotherFucker'))
			menu.sig_setTaskGrouping.connect(lambda *x:self.sig_setTaskGrouping.emit(*x))
			menu.sig_expandGroups.connect(   lambda:   self.expandGroups())
			menu.sig_collapseGroups.connect( lambda:   self.collapseGroups())

		if hasattr(menu, 'debugarooni'):
			self.CONTROLLER.debugarooni()

		if CONTEXT_SIGNALS:
			menu.sig_setViewLayout_grid.connect(lambda: self.CONTROLLER.setViewLayout('gridView'))
			menu.sig_setViewLayout_box.connect( lambda: self.CONTROLLER.setViewLayout('boxView'))
			menu.sig_setViewLayout_card.connect(lambda: self.CONTROLLER.setViewLayout('cardView'))

		return menu

	def showPopupMessage(self, text, timeout=1000, showWhileMouseDown=False, pos=None,
	                     styleSheet=''):
		self.__debug('')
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
			pos = QtCore.QPoint((self.width()/2) - (self._popupMessage.width()/2),
			                    self.y()+10)
		self._popupMessage.updatePosition(pos)
		return self._popupMessage

_CUSTOM_HEADER = False
_DOUBLE_HEADER = False
class _TreeViewHeader(QtGui.QHeaderView):
	signal_clickedSection = QtCore.pyqtSignal(int, str)

	def __init__(self, *x):
		super(_TreeViewHeader, self).__init__(*x)
		self.setMovable(True)
		self.setStretchLastSection(True)

	def mousePressEvent(self, event):
		"""Hide column if holding Control+Alt while clicking it. Fails in PySide"""
		modifiers = int(event.modifiers())# QApplication.keyboardModifiers()
		if modifiers != Qt.ControlModifier \
		   and modifiers != int(Qt.ControlModifier) + int(Qt.AltModifier):# Pyside need int
			super(_TreeViewHeader, self).mousePressEvent(event)
		indexAt = self.logicalIndexAt(event.pos())
		if SIGNALS:
			self.signal_clickedSection.emit(indexAt,
			                                self.model().headerData(indexAt, Qt.Horizontal))

	if _CUSTOM_HEADER:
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
				pos = (16 - icon.height()) / 2
				painter.drawPixmap(x+offsetX, y+4+pos, icon)
				offsetX = icon.width() + 6
				if rect.width() > 30:
					painter.drawText(QRectF(x+offsetX,y+4, rect.width()+[666,0][_DOUBLE_HEADER], 20),text)
			else:
				painter.drawText(QRectF(x+offsetX,y+4, rect.width()+[666,0][_DOUBLE_HEADER], 40), text)

		if _DOUBLE_HEADER:
			def sizeHint(self):
				return QtCore.QSize(1, 37)

# ==============================================================================


class TreeView(QtGui.QTreeView, _ViewBase, _GroupingMixin, _ResizeImage_mixin):
	__all_instances = []
	if qshotConfig.EMIT_DATA:
		signal_selectionChanged_DATA              = QtCore.pyqtSignal(object, list) # emits self.getSelected()> items/selection data
		signal_afterSelectionChanged_DATA         = QtCore.pyqtSignal(object, list)

	SELECTION_CHANGED_SIGNAL = QtCore.Signal(object)

	if qshotConfig.EMIT_INDEXES:
		signal_selectionChanged_INDEXES      = QtCore.pyqtSignal(object, list)
		signal_afterSelectionChanged_INDEXES = QtCore.pyqtSignal(object, list)

	if qshotConfig.EMIT_VIEW:
		signal_selectionChanged_VIEW      = QtCore.pyqtSignal(object)
		signal_afterSelectionChanged_VIEW = QtCore.pyqtSignal(object)

	signal_afterSelectionChanged_delayed = QtCore.pyqtSignal(object, list)
	_delayedSignalReceiver = QtCore.pyqtSignal(str)

	signal_command_view = QtCore.pyqtSignal(str, dict)
	signal_setGrouping = QtCore.pyqtSignal(str)
	sig_setTaskGrouping = QtCore.pyqtSignal(str, str)

	showingContextMenu = QtCore.pyqtSignal(object)
	restoreDefaults = QtCore.pyqtSignal()

	receivedDropShit = QtCore.pyqtSignal(object, object, list)
	mousePressed = QtCore.pyqtSignal(object)

	__logname = 'qgrid.view.TreeView'
	__debug   = qshot.loggers.register_logger(__logname).debug

	def __init__(self,
		         parent = None,
		         controller = None,
	             viewManager = None,
		         classes = None,
		         model = None,

		         APPX = None,
		         groupBy = None,
		         sortBy=None,

		         #sortingEnabled = True,
		         #alternatingRowColors = False,
		         #expandsOnDoubleClick = True,
		         #uniformRowHeights = True,

		         gridConfig = None,
	             objectName = '',
		         #acceptDrops = False
		         ):
		self.__all_instances.append(self)
		loc = locals().copy()
		del(loc['self'])

		QtGui.QTreeView.__init__(self, parent)
		_ViewBase.__init__(self, **loc)

		self.__debug('')
		if APPX:
			self.APP_HACK = qshot.core.connect_to_app2(self, APPX, 'TreeView')
		else:
			self.APP_HACK = None
		self.DELEGATE_WITH_EDITOR = None

		self.setModel(model)
		model.underCursor = {'index': None, 'data': None}

##		self.viewConfig = locals().copy()
##		del(self.viewConfig['self'])

		self._build_setDelegates()
		self._build_setupHeader()
##		self._build_setDefaults()

		if groupBy:
			self.spanAll()
			self.expandGroups()
			self.setRootIsDecorated(True)
			self.setUniformRowHeights(False)
			self.__expandGroups()

		if sortBy is not None:
			self.sort(sortBy)

		# signals
		self.clicked.connect(self.onClicked)
		self.doubleClicked.connect(self.onDoubleClicked)
		self.ACTIVE_ITEM = None


##	def _build_setDefaults(self):
##		self.__debug('')
##		model = self.model()

		model.setting_sortingEnabled = True
		self.setSortingEnabled(True)
		del(model.setting_sortingEnabled)

		self.viewport().setAttribute(Qt.WA_Hover)
		#self.viewport().setMouseTracking(True) # whats this for? delegate hover?
		#if kw['sortingEnabled']:
		#	self.header().setClickable(True)
		self.model().initialLoad = False

		#self.setIndentation(0)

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

		self.collapsed.connect(self.onCollapse)
		self.expanded.connect(self.onExpand)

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

	def onCollapse(self, index):
		compat.grid_onCollapse(self, index)

	def onExpand(self, index):
		compat.grid_onExpand(self, index)

	# GRID SETTINGS
	def setGlobalGridOption(self, **kwargs):
		settings = self.APP_HACK.global_config.savedQsettings.get('qgrid',{})
		if not self.__all_instances:
			# probably due to code reload while debugging
			self.__all_instances.append(self)
		for view in self.__all_instances:
			for k,v in kwargs.items():
				settings[k] = v
		if 'singleClickEdit' in kwargs:
			view._setEditTriggers()

	def _setEditTriggers(self):
		"""
		NoEditTriggers	No editing possible.
		CurrentChanged	Editing start whenever current item changes.
		DoubleClicked	Editing starts when an item is double clicked.
		SelectedClicked	Editing starts when clicking on an already selected item.
		EditKeyPressed	Editing starts when the platform edit key has been pressed over an item.
		AnyKeyPressed	Editing starts when any key is pressed over an item.
		AllEditTriggers	Editing starts for all above actions.
		"""
		if self.APP_HACK and hasattr(self.APP_HACK, 'global_config'):
			settings = self.APP_HACK.global_config.savedQsettings.get('qgrid',{})
			singleClick = settings.get('singleClickEdit', False)
		else:
			singleClick = False
		if singleClick:
			self.setEditTriggers(QtGui.QAbstractItemView.CurrentChanged)
		else:
			self.setEditTriggers(QtGui.QAbstractItemView.DoubleClicked)


	def _build_setupHeader(self):
		header = _TreeViewHeader(Qt.Horizontal, self)
		self.setHeader(header)
		header.signal_clickedSection.connect(self._onHeaderClicked)
		self._setupHeaderMenu()

		# should be connected by controller?
		header = self.header()
		header.sectionResized.connect(self.onColumnResized)
		header.sectionMoved.connect(self.onColumnMoved)

		#if self.viewConfig['sortingEnabled']:
		header.setSortIndicatorShown(True)
		header.setClickable(True) # pyqt5 deprecated
		header.clicked.connect(self.sort)





	def __click(): pass



	def  scrollTo(self, index, hint):
		"""http://doc.qt.io/qt-4.8/qabstractitemview.html#scrollTo"""
		hor = self.horizontalScrollBar().value()
		super(TreeView, self).scrollTo(index, hint)
		self.horizontalScrollBar().setValue(hor);

	def onClicked(self, index):
		'''
		The ``clicked`` signal - which calls
		this method - is emitted for every single click when the
		mouse is *released* - and *not* when drag selecting.

		or maybe

		The ``clicked`` signal - which calls
		this method - is emitted for every single click when the
		mouse is *released*, whereas ``selectionChanged`` is only called when the
		mouse is *pressed* on a new row. If the user hold down the mouse, or
		``selectionChanged`` initiates loading of data, ``onClicked`` may
		end up being called quite a bit later. Therefore, we may want to implement
		some custom mousePress/mouseReleaseEvent stuff later'''
		# some kinda bug here; only called on doubleClick
		if not CLICK:
			return
		item = index.internalPointer()

		if item.isGroupingRow:
			return()

		columnConfig = item.columnConfig(index)
		if columnConfig.get('showMenuOnSingleClick'):
			self.contextMenu(None)
			return

		if qshotConfig.ASSTOOL_TEST:
			self.setActiveCell(index)

		if CHECKBOX_BETA:
			cell = index.internalPointer().itemData[index.column()]
			if cell.datatype=='bool':
				cell.value = not data['value']
			self.model().layoutChanged.emit()

		row,col = index.row(), index.column()
		if self.DELEGATE_WITH_EDITOR \
		   and self.DELEGATE_WITH_EDITOR[:2] != [row, col]:
			# why are we doing this?
			# Probly some old cheap CompleterDelegate thing or something *- dont remember
			print 'onClicked ', self.DELEGATE_WITH_EDITOR[:2],  [row, col], self.DELEGATE_WITH_EDITOR[:2] == [row, col]
			self.DELEGATE_WITH_EDITOR[2].widget.close()
			self.DELEGATE_WITH_EDITOR = None


	def onDoubleClicked(self, index):
		# show contextMenu if required
		if not DOUBLECLICK:
			return
		item = index.internalPointer()
		if item.isGroupingRow:
			# Implement Expand/Collapse here, Man'
			return
		columnConfig = item.columnConfig(index)
		if columnConfig.get('showMenuOnDoubleClick'):
			self.contextMenu(None)

	def _onHeaderClicked(self, col, text):
		# Must cast to int for this to work in PySide
		code = self.columns().get(col).code
		keyboardModifiers = int(QtGui.QApplication.keyboardModifiers())
		if keyboardModifiers == int(Qt.ControlModifier | Qt.AltModifier):
			# hide clicked column
			self.hideColumn(code)
		elif keyboardModifiers == Qt.ControlModifier:
			# Vertical column highlight
			if self.gridConfig['delegates']['verticalHighlight']==code:
				self.gridConfig['delegates']['verticalHighlight'] = None
			else:
				self.gridConfig['delegates']['verticalHighlight'] = code
			if SIGNALS:
				self.model().layoutChanged.emit()

	def __select(): pass

	##def selectAll(self):
	##	"""http://doc.qt.io/qt-4.8/qabstractitemview.html#selectAll"""
	##	super(TreeView, self).selectAll()
	##	self._emit_ALL_selectionChanged()


	def clearSelection(self, blockSignals=False):
		"""http://doc.qt.io/qt-4.8/qabstractitemview.html#clearSelection"""
		# this must be set on both classes. Putting it on _ViewBase didnt work. Investigate.
		super(TreeView, self).clearSelection()
		if not blockSignals:
			self._emit_ON_selectionChanged()


	def setDelegateHover(self, onOff):
		if not DELEGATES:
			return
		self.__debug('')
		for dlg in self.delegates.values():
			dlg.hoverCell = onOff

	if qshot.qt.PIXMAP_THREAD and qshot.QT_VERSION=='PyQt5':
		def qt5crash(self, index):
			print '   qt5crash'
			self.model().dataChanged.emit(index, index, [Qt.DisplayRole])

	def _build_setDelegates(self, wordwrap_list=True):
		self.__debug('')
		self.delegates = {}

		if self.resizableImage():
			thumbnailWidth, rowHeight, thumbSize = self.getInitialThumbnailSize()

			self.gridConfig['delegates'].update({
				'thumbnailWidth': thumbnailWidth,
				'rowHeight': rowHeight,
				'thumbSize': thumbSize,
			    'verticalHighlight': None
			})

		for col in self.columns():
			delegate = None
			delegate_unique = None
			#args = col.copy()
			args = {
			    'parent': self,
				'delegateConfig': self.gridConfig['delegates'],
				'app': self.APP_HACK,
			    'columnSingle': col,
				'editable': col['editable'],
				'underCursor': self._underCursor
			}
			if col.cellDelegateArgs:
				args.update(col.cellDelegateArgs)

			# fixme: using both datatype and delegate is messy
			# eg {datatype':'entity',html:True}
			if col.get('cellDelegateClass') is not None:
				delegate = col['cellDelegateClass'](**args)

			elif col['datatype'] in ('image', 'filmstrip'):
				delegate = delegates.FilmStripDelegate(**args)
				self.delegates_image = delegate
				#if qshot.qt.PIXMAP_THREAD and qshot.QT_VERSION=='PyQt5':
				#	delegate.qt5_emit.connect(self.qt5crash)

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
				# fixme: clean up html delegate mess
				# silly: neeed to assert that this ain't another delegate class (Entity)
				delegate = delegates.HtmlDelegate(**args)

			elif col.get('delegate')=='ProgressBar':
				delegate = delegates.ProgressBarDelegate(**args)

			elif col['datatype'] == 'int':
				delegate = delegates.SpinBoxDelegate(**args)

			elif col['datatype'] in ('entity', 'entitylist'):
				delegate = delegates.EntityDelegate(**args)

			else:
				delegate = delegates.BaseDelegate(**args)

			self.delegates[col['name']] = delegate
			col['delegate'] = delegate
			if delegate:
				self.setItemDelegateForColumn(col['num'], delegate)
		self.setDelegateHover(False) # not in use


	def keyPressEvent(self, event):
		"""http://doc.qt.io/qt-4.8/qwidget.html#keyPressEvent"""
		self.__debug('')
		#(event.type()==QEvent.KeyPress) and (event.key()==Qt.Key_Tab):
		keyPress = QtCore.QEvent.KeyPress
		if event.type() == keyPress:
			if event.modifiers() and event.key() == Qt.Key_A:
				self.selectAll()
			elif event.key() == Qt.Key_Escape and self.hasFocus():
					self.clearSelection()
			elif KEYPRESS and event.key() in (Qt.Key_Up, Qt.Key_Down, Qt.Key_PageUp,
			                                  Qt.Key_PageDown, Qt.Key_Home, Qt.Key_End):
				if SIGNALS:
					self._delayedSignalReceiver.emit('keyPress')
			elif event.key() in (Qt.Key_F2, Qt.Key_Enter):
				pos = self.mapFromGlobal(self.cursor().pos())
				indexAt = self.indexAt(QtCore.QPoint(pos.x(),pos.y()-self.header().height()))
				print 'HOTKEY EDIT'
				self.edit(indexAt)

		if not self.isEditing:
			super(TreeView, self).keyPressEvent(event)

	def keyReleaseEvent(self, event):
		"""http://doc.qt.io/qt-4.8/qwidget.html#keyReleaseEvent"""
##		if event.key() == Qt.Key_Tab \
##		   and self.hasFocus:
##			print 'TAB', self
		super(TreeView, self).keyReleaseEvent(event)
		#self.setEditTriggers(QtGui.QAbstractItemView.DoubleClicked)

	def _columnHideHack(self, hidden=None): # devcrepate argument?
		'''Stupid hack: can't show columns that are initially hidden, unless
		they're *all* shown first. Deal with later. We could do insertColumns at
		the point where they're first displayed, but that just gets way too
		complicated for silly little me.'''
		self.__debug('')

		hidden = hidden or self.columns().getHidden() # [h['name'] for h in hidden]
		for col in hidden:
			super(TreeView, self).hideColumn(col['num'])


	def sort(self, key):
		self.__debug('')

		if not isinstance(key, int):
			cols = self.columns().getColumnNames()
			if key in cols:
				key = cols.index(key)
		self.model().sort(key, 0)
		self.sortBy = key


	def sortTaskColumn(self, step, what): # hack - obviously this belongs to controller
		col = self.columns().findOne('step', step)
		model = self.model()
		model.modelSortConfig['taskSort'] = what
		self.header().setSortIndicator(col['num'], Qt.SortOrder.AscendingOrder)


	def _setupHeaderMenu(self):
		self.__debug('')

		def headerMenu(pos):
			globalPos = self.header().mapToGlobal(pos)
			colnum = self.header().logicalIndexAt(pos)
			colname = self.columns().getColName(colnum)

			menu = self._setupViewContextMenu(self.header(), colname)

			selectedItem = menu.exec_(globalPos) # fails in PySide
			if selectedItem:
				print "_setupHeaderMenu()>headerMenu() selected: ", selectedItem

		self.header().setContextMenuPolicy(Qt.CustomContextMenu)
		self.header().customContextMenuRequested.connect(headerMenu)


	def columns(self):
		columnList = self.CONTROLLER.COLUMNS
		isinstance(columnList, columns.ColumnList)
		return columnList


	def data(self):
		return self.CONTROLLER.COLUMNS


	def __columns(): pass

	def showHideColumn(self, name):
		if self.columns().isVisible(name):
			self.hideColumn(name)
		else:
			self.showColumn(name)
		if SIGNALS:
			self.model().layoutChanged.emit()

	def showHideColumns(self, showHide, names):
		for name in names:
			if showHide=='show':
				self.showColumn(name)
			else:
				if name!='code':
					self.hideColumn(name)
		if SIGNALS:
			self.model().layoutChanged.emit()


	def hideColumn(self, name):
		"""http://doc.qt.io/qt-4.8/qtreeview.html#hideColumn"""
		col = self.columns().hide(name)
		#visibleIndex = self.header()
		self.__debug('%i - hide %s/%i (v: %i)' % (id(self), name, col['num'], self.header().visualIndex(col['num'])))
		super(TreeView, self).hideColumn(col['num'])


	def showColumn(self, name):
		"""http://doc.qt.io/qt-4.8/qtreeview.html#showColumn"""
		col = self.columns().show(name)
		self.__debug('%i - show %s/%s (v: %i)' % (id(self), name, col['num'], self.header().visualIndex(col['num'])))
		super(TreeView, self).showColumn(col['num'])


	def getColumnWidths(self):
		self.__debug('')
		columns = {}
		for column in self.columns().getColumns(hidden=True):
			''' mega refactor
			Ask for columns WITH index and shit on model()
			Get col index by name()
			'''
			num = self.columns().getColNum(column['name'])
			columns[column['name']] = self.columnWidth(num)
		return columns


	def setColumnWidths(self, widths=None, resizeTheRest=True):
		self.__debug('')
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
				# set last visible column very short; column stretch will do the rest
				self.setColumnWidth(col['num'], 10)
				break

		self._updateThumbnailSize()
		self._resizingColumns = False

	def wheelEvent(self, event):
		if QtGui.QApplication.keyboardModifiers() == \
		   (Qt.ControlModifier | Qt.ShiftModifier):
##			print 'wheelEvent', event.delta()
			mouseDirection = ('down','up')[event.delta()>0]
			thumbColumn = self.resizableImage()
			currentWidth = self.columnWidth(thumbColumn.num)
			newWidth = [currentWidth-20,currentWidth+20][mouseDirection=='up']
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


	def onColumnMoved(self, *args):
		self.__debug(str(args))
		self.printColumnWidths()


	def getSelectedLevel(self):
		'''Returns how deep in the tree hierarchy currently (last?) selected item is.'''
		self.__debug('')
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
	def __super(): pass
	# Various slots that exist on both views. Most of these are implemented on
	# _ViewBase or DragDrop_mixin, but we still have to override the actual slots
	# on the QTreeView/QList View classes, as they won't work in stupid PySide
	# otherwise.
##
##	def mousePressEvent(self, event):
##		"""http://doc.qt.io/qt-4.8/qwidget.html#mousePressEvent"""
##		self._mousePressEvent(event)

	def _super_mousePressEvent(self, event):
		import model
		model.ii['i'] = 0
		model.ii['getItem'] = 0
		model.MOUSE_PRESSED = True
		super(TreeView, self).mousePressEvent(event)

##	def mouseReleaseEvent(self, event):
##		"""http://doc.qt.io/qt-4.8/qwidget.html#mouseReleaseEvent"""
##		self._mouseReleaseEvent(event)

	def _super_mouseReleaseEvent(self, event):
		import model
		model.MOUSE_PRESSED = False
		super(TreeView, self).mouseReleaseEvent(event)

##	def mouseMoveEvent(self, event):
##		"""http://doc.qt.io/qt-4.8/qwidget.html#mouseMoveEvent"""
##		self._mouseMoveEvent(event)

	def _super_mouseMoveEvent(self, event):
		super(QTreeView, self).mouseMoveEvent(event)

##	def selectionChanged(self, deselected, selected):
##		"""http://doc.qt.io/qt-4.8/qabstractitemview.html#selectionChanged"""
##		super(TreeView, self).selectionChanged(deselected, selected) # ha! 2015-06-04
##		self._selectionChanged(deselected, selected)

	def closeEditor(self, editor, endEditHint):
		"""http://doc.qt.io/qt-4.8/qabstractitemview.html#closeEditor"""
		self.isEditing = False
		super(TreeView, self).closeEditor(editor, endEditHint)

	def editorDestroyed(self, editor):
		print 'editorDestroyed'
		self.isEditing = False
		super(TreeView, self).editorDestroyed(editor)


# Various slots that exist on both views. Most of these are implemented on
# _ViewBase or DragDrop_mixin, but we still have to override the actual slots
# on the QTreeView/QList View classes, as PySide doesn't notice overriden methods
# in inherited classes.
TreeView.selectionChanged = TreeView._selectionChanged
TreeView.mousePressEvent = TreeView._mousePressEvent
TreeView.mouseReleaseEvent = TreeView._mouseReleaseEvent
TreeView.mouseMoveEvent = TreeView._mouseMoveEvent
TreeView.dragEnterEvent = TreeView._dragEnterEvent
TreeView.dragMoveEvent = TreeView._dragMoveEvent
TreeView.dropEvent = TreeView._dropEvent
TreeView.focusInEvent = TreeView._focusInEvent
TreeView.focusOutEvent = TreeView._focusOutEvent



# ==============================================================================


class ListView(QtGui.QListView, _ViewBase):
	SELECTION_CHANGED_SIGNAL = QtCore.Signal(object)
	if qshotConfig.EMIT_DATA:
		signal_selectionChanged_DATA         = QtCore.pyqtSignal(object, list)
		signal_afterSelectionChanged_DATA    = QtCore.pyqtSignal(object, list)
	if qshotConfig.EMIT_INDEXES:
		signal_selectionChanged_INDEXES      = QtCore.pyqtSignal(object, list)
		signal_afterSelectionChanged_INDEXES = QtCore.pyqtSignal(object, list)
	if qshotConfig.EMIT_VIEW:
		signal_selectionChanged_VIEW         = QtCore.pyqtSignal(object)
		signal_afterSelectionChanged_VIEW    = QtCore.pyqtSignal(object)

	signal_afterSelectionChanged_delayed = QtCore.pyqtSignal(object, list)
	_delayedSignalReceiver = QtCore.pyqtSignal(object)

	signal_command_view = QtCore.pyqtSignal(str, dict)

	showingContextMenu = QtCore.pyqtSignal(object)
	receivedDropShit = QtCore.pyqtSignal(object, object, list)
	signal_requestResize = QtCore.pyqtSignal(int)
	mousePressed = QtCore.pyqtSignal(object)


	__logname = 'qgrid.view.ListView'
	__debug   = qshot.loggers.register_logger(__logname).debug

	def __init__(self, parent,
	             controller = None,
	             viewManager = None,
	             classes = None,
	             gridConfig = None,
	             columnConfig = None,
	             objectName = '',
	             APPX = None,
	             **swallow):
		loc = locals().copy()
		del(loc['self'])
		QtGui.QListView.__init__(self, parent)
		_ViewBase.__init__(self, groupBy=None, sortBy=None, **loc)

		if APPX:
			self.APP_HACK = qshot.core.connect_to_app2(self, APPX, 'ListView')
		else:
			self.APP_HACK = None
		self._selectedRowsOnMouseDown = []
		self._classes = classes or {}

		self.setVerticalScrollMode(QtGui.QAbstractItemView.ScrollPerItem)

		self.__debug('')

		self._underCursor = {'index': None, 'data': None}

		self.delegate = \
		    delegates.HtmlBoxDelegate(self,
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
		self.viewManager = viewManager

	def setThumbSize(self, size):
		self.__debug('')
		self.delegate.setDimensions(size)
		firstVisible = self._visibleRowsWhenSizeSliderPressed[0]
		firstVisible = self.model().index(*firstVisible)
		lastRow = self.model().index(self.model().rowCount()-1, 0)

		# hacky and maybe stupid: Scroll to last row first, to try to ensure that
		# firstRow is top of view when we scroll back to it
		self.scrollTo(lastRow)#, QtGui.QAbstractItemView.EnsureVisible)
		self.scrollTo(firstVisible)#, QtGui.QAbstractItemView.EnsureVisible)
		self.model().layoutChanged.emit()

	def wheelEvent(self, event):
		self._wheelEventHappened = time.time()
		if QtGui.QApplication.keyboardModifiers() == Qt.ControlModifier:
			print 'wheelEvent', event.delta()
			mouseDirection = ('down','up')[event.delta()>0]
			currentSize = self.delegate.imageWidth
			size = [currentSize-15,currentSize+15][mouseDirection=='up']
			if SIGNALS:
				self.signal_requestResize.emit(size)
			#self.delegate.setDimensions([currentSize-20,currentSize+20][mouseDirection=='up'])
			#self.model().layoutChanged.emit()
		else:
			super(ListView, self).wheelEvent(event)

	def columns(self):
		return self.CONTROLLER.COLUMNS

	def clearSelection(self, blockSignals=False):
		super(ListView, self).clearSelection()
		if not blockSignals:
			self._emit_ON_selectionChanged()

	##def selectAll(self):
	##	super(ListView, self).selectAll()
	##	self._emit_ALL_selectionChanged()

	# --------------------------------------------------------------------------
	def __super(): pass
	# Various slots that exist on both views. Most of these are implemented on
	# _ViewBase or DragDrop_mixin, but we still have to override the actual slots
	# on the QTreeView/QList View classes, as they won't work in stupid PySide
	# otherwise.

##	def mousePressEvent(self, event):
##		self._mousePressEvent(event)

	def _super_mousePressEvent(self, event):
		super(ListView, self).mousePressEvent(event)

##	def mouseReleaseEvent(self, event):
##		self._mouseReleaseEvent(event)

	def _super_mouseReleaseEvent(self, event):
		super(ListView, self).mouseReleaseEvent(event)

##	def mouseMoveEvent(self, event):
##		self._mouseMoveEvent(event)

	def _super_mouseMoveEvent(self, event):
		super(ListView, self).mouseMoveEvent(event)

##	def selectionChanged(self, deselected, selected):
##		super(ListView, self).selectionChanged(deselected, selected) # ha! 2015-06-04
##		self._selectionChanged(deselected, selected)



# Various slots that exist on both views. Most of these are implemented on
# _ViewBase or DragDrop_mixin, but we still have to override the actual slots
# on the QTreeView/QList View classes, as PySide doesn't notice overriden methods
# in inherited classes.
ListView.selectionChanged = TreeView._selectionChanged
ListView.mousePressEvent = TreeView._mousePressEvent
ListView.mouseReleaseEvent = TreeView._mouseReleaseEvent
ListView.mouseMoveEvent = TreeView._mouseMoveEvent
ListView.dragEnterEvent = TreeView._dragEnterEvent
ListView.dragMoveEvent = TreeView._dragMoveEvent
ListView.dropEvent = TreeView._dropEvent
ListView.focusInEvent = TreeView._focusInEvent
ListView.focusOutEvent = TreeView._focusOutEvent