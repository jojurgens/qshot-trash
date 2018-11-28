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
Card view - DONE
'''
__all__ = [ 'ColumnError' , 'DataError' , 'DragDropMixin' , 'GroupingMixin' , 'GuiError' ,
 'ListView' , 'MSG' , 'ModelError' , 'POINT' , 'Path' , 'Property' , 'ResizeImage_mixin' ,
 'SIGNAL' , 'SLOT' , 'Signal' , 'Slot' , 'TreeModel' , 'TreeView' , 'TreeViewHeader' ,
 'ViewBase' , 'ViewError' ]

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
import qshot._shameful_hacks as shame
import qshot._compat as compat
import delegates
from model import TreeModel
import columns as _columns
import menus

CHECKBOX_BETA = False
KEYPRESS = True
import qshot.loggers
NAG = qshot.loggers.annoying_logging

EMIT_DATA = qshotConfig.EMIT_DATA

CRAZYPRINT = False
#tits = qshot.loggers.register_logger('fitte').debug
def _DEBUG(text):
	if CRAZYPRINT:
		tits(text)
# ==============================================================================

class GroupingMixin(object):

	__logname = 'qgrid.view.GroupingMixin'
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

		#self.CONTROLLER.updateView(groupBy=columnName)

##		if refreshModel:
##			# only if called explicitely; otherwise, model already knows
##			self.model().setGrouping(columnName)
####			self.signal_setGrouping.emit(columnName)
		self.expandAll()
		self.spanAll(True)


	def setTaskGrouping(self, step, what):
		step, what = str(step), str(what)
		self.setGrouping('task:%s/%s'%(step, what))


	def setGroupingOff(self, groupingHACK=False, setModelShit=True, secretArgument=None):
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

class DragDropMixin(QtCore.QObject):

	__logname = 'qgrid.view.DragDropMixin'
	__debug   = qshot.loggers.register_logger(__logname).debug
	__signal  = qshot.loggers.register_logger(__logname+'.signals').debug

	def _mousePressEvent(self, event):
		'''Start drag and drop operation.'''
		# # PySide fix: slots are overridden on QTreeView/QListView classes, which call this
		indexAt = self.indexAt(event.pos())
		itemAt = indexAt.internalPointer()
		selectedIndexes = self.getSelectedIndexes('DragDropMixin._mousePressEvent')
		self.selectedRowsOnMouseDown_NOT_ON_DRAG_DAMNIT = [idx.row() for idx in selectedIndexes]

		if self.isDraggable(event, indexAt, itemAt):
			"""If clicked row is among those already selected, do not change
			selection, so that all selected rows will be dragged.
			If another set of rows are selected than the one clicked,
			change selection to clicked row."""
			selectedRows = [x.row() for x in selectedIndexes]
			if indexAt.row() not in selectedRows:
				# select the row
				self.__debug('clicked draggable area; select clicked row (call mouseClickEvent %s/%s)' % (indexAt.row(), selectedRows))
				# calls to super mousePressEvent have to go through QTreeView/QListView classes
				# (PySide stupidity)
				self._super_mousePressEvent(event)
				selectedIndexes = [indexAt]
			else:
				self.__debug('clicked draggable area; SKIP mouseClickEvent %s/%s' % (indexAt.row(), selectedRows))
			# 2014-04-14 self._setDragState(mouseDown=True, indexAt=indexAt, isDragging=False)
			self._drag = {
				'mouseDown': True,
				'indexAt': indexAt,
				'itemAt': -1,
				'isDragging': False
			}
		else:
			# calls to super mousePressEvent have to go through QTreeView/QListView classes
			# (PySide stupidity)
			self._super_mousePressEvent(event)

		if self._popupMessage and self._popupMessage.showWhileMouseDown: # middlemouse Release didnt work,so just kill it now
			self._popupMessage.hide()
			self._popupMessage.showWhileMouseDown = False

		if indexAt.isValid():
			item = indexAt.internalPointer()
			if item and item.columnConfig(indexAt)\
			   and item.columnConfig(indexAt).singleClick:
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
				# event.pos OR cvursor pos - isnt that completely pointless
				raise Exception("indexAt = self.indexAt(self.cursor().pos())")
			elif not indexAt:
				indexAt = self.indexAt(self.cursor().pos())
			if not indexAt:
				return

			itemAt = indexAt.internalPointer()
			dataAt = itemAt and itemAt.itemData[indexAt.column()] or None # 2.6.5 gridCheckBox
			if dataAt and not isinstance(dataAt, dict):
				if dataAt._columnConfig.datatype=='bool': # 2.6.5 gridCheckBox
					# Todo: Having to emit dataChanged constantly while hovering
					# checkbox columns - otherwise, cell may not refresh when mouse leaves hover area
					self.model().dataChanged.emit(indexAt, indexAt)

				if self.isDraggable(event, indexAt, itemAt):
					# If currently selected cell can be dragged
					if self.isInDragArea(indexAt):
						self.setCursor(Qt.OpenHandCursor)
					else:
						self.setCursor(Qt.ArrowCursor) # todo: restore whichever cursor was showing
				else:
					self.setCursor(Qt.ArrowCursor) # todo: restore whichever cursor was showing

				self.underCursor['index'] = indexAt
				self.underCursor['data'] = dataAt
	##			print (indexAt.row(),indexAt.column())

				# Emit dataChanged, so that the filmstrip updates (perhaps we can use repaint?)
				if dataAt.__class__.__name__=='FilmStripCell'\
			       or isinstance(self, ListView):
					self.model().dataChanged.emit(indexAt, indexAt)

		if self.resizingColumns:
			self._updateThumbnailSize()

		selectedIndexes = self.getSelectedIndexes('DragDropMixin._mouseMoveEvent')
		self.selectedRowsOnMouseDown = [idx.row() for idx in selectedIndexes]


	def _startDragging(self, event):
		from qshot.gui.main_config import DRAGDROP_HACK_USJA_BUSJA as dragOptions
		from qshot import Path
		import qshot._compat.qgrid_dragdrop as qgrid_dragdrop

		DRAG_ACTION = None
		indexAt = self._drag['indexAt']

		selectedIndexes = self.getSelectedIndexes('DragDropMixin._startDragging')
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
		if 1:#(event.button() == Qt.LeftButton and isWithinDragArea):
			pixmap = self._getDragImage(slected, indexAt)
			mimeData = QtCore.QMimeData()

			# set pickled row data. This is used when (huh? 2016-12)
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
			#mimeData.setData('sourcedata', sourcedata)

			if sourcedata['entity_type'] == 'Note':
				mimeData.setData('note_id', sourcedata['id'])
				mimeData.setText("  ### Please drop this note on a shot ###")

			elif sourcedata.get('movieDrop'):
				mimeData.setData('movieDrop', str('true'))
				qgrid_dragdrop.qgrid_dragFile('movieDrop', {}, slected, mimeData)

			elif sourcedata['entity_type'] == 'Shot':
				mimeData.setData('shot_id', str(sourcedata['id']))
				if dragOptions['Shot']=='nukeReadNode':
					qgrid_dragdrop.qgrid_drag_to_nuke('Shot', slected, mimeData)
				else:
					qgrid_dragdrop.qgrid_dragFile('Shot', dragOptions['Shot'],
					                              slected, mimeData)
					DRAG_ACTION = Qt.CopyAction

			elif sourcedata['entity_type'] in ('Take', 'Version'):
				if dragOptions['Shot']=='nukeReadNode':
					qgrid_dragdrop.qgrid_drag_to_nuke(sourcedata['entity_type'],
					                                  sourcedata, mimeData)
				else:
					qgrid_dragdrop.qgrid_dragFile(sourcedata['entity_type'],
					                        dragOptions['Shot'], slected, mimeData)

			elif sourcedata['entity_type'] == 'Movie':
				paths = [os.path.normpath(x['path_base']) for x in slected]
				#if os.name=='nt':
				#	paths = map(os.path.normpath, paths)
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
					return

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

			# create the drag
			drag = QtGui.QDrag(self)
##			if DRAG_ACTION:
##				drag.setA(Qt.CopyAction)
			drag.setMimeData(mimeData)
			drag.setPixmap(pixmap)
			#drag.setHotSpot(event.pos())
			dropAction = drag.exec_(Qt.CopyAction, Qt.CopyAction)

		else:
			event.ignore()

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

		elif entity_type=='Assetfile':
			import qshot.api.gallery as api_gallery
			paths = api_gallery.get_paths([x])
			filepath = paths[0] if paths else ''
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

		#// paints a midget of icon2 onto icon1
		#icon2 = icon2.scaled(QSize(12,12),Qt::KeepAspectRatio, Qt::SmoothTransformation);
		if len(slected)>1:
			#painter.setCompositionMode(painter.CompositionMode_DestinationIn)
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
		"""The DragArea is the part of the row that can be clicked in order to
		initiate dragging a row. By default, this is the top 20 pixels of the
		thumbnail cell."""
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

		if not self.gridConfig['enableDragXXX']:
			return False
		if event.button() == Qt.MiddleButton:
			return True

		itemAt = indexAt.internalPointer()
		if not itemAt:
			return False
		columnConfig = itemAt.columnConfig(indexAt)
		if not columnConfig:
			return
		if columnConfig.draggable:
			# whole cell is draggable
			return True

		isInDragArea = self.isInDragArea(indexAt, itemAt)

		if isinstance(self, QtGui.QListView) and isInDragArea:
			return True

		return isInDragArea\
		       and itemAt.columnConfig(indexAt).datatype \
		       in ('filmstrip','thumbnail','image')


	def dragEnterEvent(self, event):
		if event.mimeData().hasUrls()\
		   or str(event.mimeData().data('entity_type'))=='Note':
			# only accept drags that have urls - ie dragged from
			# file system or a web browser
			self.__debug('dragEnterEvent accept')
			event.accept()
		else:
			self.__debug('dragEnterEvent ignore')
			event.ignore()


	def dragMoveEvent(self, event):
		#if event.mimeData().hasFormat('application/qgrid_dragdrop'):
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


	def dropEvent(self, event):
		self.__signal('')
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
				url_str = url.toString()
				if 'http:' in url_str.lower() or 'https:' in url_str.lower():
					filename = self._downloadImage(url_str)
					if filename:
						filepaths.append(filename)
				else:
					filepaths.append(unicode(url.toLocalFile()))
			else:
				filepaths.append(unicode(url.toLocalFile()))

		index = self.indexAt(event.pos())
		internalPointer = index.internalPointer()
		dataAtPointer = internalPointer and internalPointer.itemData[index.column()] or None

		#print '\t','\n\t'.join(filepaths)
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
		self.__signal('')
		if event.mimeData().hasUrls:
			event.setDropAction(Qt.CopyAction)
			event.accept()
		else:
			event.ignore()

	# text drop
	def __dropEvent(self, event):
		self.__signal('')
		if event.mimeData().hasUrls:
			event.setDropAction(Qt.CopyAction)
			event.accept()
			l = []
			for url in event.mimeData().urls():
				l.append(str(url.toLocalFile()))
			self.emit(SIGNAL("dropped"), l)
		else:
			event.ignore()


# ==============================================================================


class ResizeImage_mixin(object):

	__logname = 'qgrid.view.ResizeImage_mixin'
	__info     = qshot.loggers.register_logger(__logname).info
	__debug   = qshot.loggers.register_logger(__logname).debug
	__nag     = qshot.loggers.register_logger(__logname).warn
	__signal  = qshot.loggers.register_logger(__logname+'.signals').debug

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
		self.resizingColumns = True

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
		self.model().layoutChanged.emit()

		"""Set resizingColumns to True while resizing columns. When dragging is
		done, the view.mouseMoveEvent will emit a final 'layoutChanged' signal, to
		ensure the gui is updated correctly (doesnt always happen when resizing
		thumbnail columns quickly)"""
		self.resizingColumns = False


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

##		# gallery shot  hack
##		if set([(e['entity_type'], e['link_type']) \
##		        for e in self.CONTROLLER.sourceData()]) == set([('Assetfile', u'Shot')]):
##			# TODO: store ratio in thumbnail
##			ratio = 1.7777777

		# very very cheap hack - switch to square images for certain entity types
		try:
			if self.paXrent().page.page_type in ('Asset', 'User'):
				ratio = 1
		except:
			pass
		self.CONTROLLER.sourceData()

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

class ViewBase(DragDropMixin):
	_last_under_mouse = [None]

	__logname = 'qgrid.view.ViewBase'
	__debug   = qshot.loggers.register_logger(__logname).debug
	__signal  = qshot.loggers.register_logger(__logname+'.signals').debug

	#_timers = {'getSelected':[0,0,0],
	#           'selectionChanged':[0,0,0]}
	_styleSheets = {
	    'focused': """
	         QTreeView{
	            border: 1px solid rgb(87,102,124);
	            padding:2px;
	            border-radius: 3px;}""",
	    'noFocus': """
	        QTreeView {
	            border: 1px solid transparent;
	            padding:2px;
	            border-radius: 3px;}""",
	    'header': 'QTreeView QHeaderView:section{}'
	}

	def __init__(self, gridConfig):
		self.DICT = self.__dict__

		self._popupMessage = None
		self._isEditingCell = False
		self.resizingColumns = None
		self.gridConfig = gridConfig
		self.selectedRowsOnMouseDown = []
		self.selectedRowsOnMouseDown_NOT_ON_DRAG_DAMNIT = []
		self._focused = None
		if qshotConfig.SHOW_GRID_FOCUS:
			self.setStyleSheet('{noFocus}{header}'.format(**self._styleSheets))

		self.setAcceptDrops(gridConfig['acceptDropXXX'])
		self._drag = {
			    'mouseDown': False,
			    'indexAt': None,
			    'isDragging': False
			}
		if 	KEYPRESS:
			self._delayedSignalProxy = \
				qshot.qt.delayedSignalProxy.SignalProxy(
				        self._delayedSignalReceiver, 0.2, self._emitDelayedSignal)

##		import qshot.qt.flickcharm.flickcharm as flick
##		self.flickCharm = flick.FlickCharm()
##		self.flickCharm.activateOn(self)

	def focusInEvent(self, event):
		if qshotConfig.SHOW_GRID_FOCUS or 'qshot-dev' in __file__:
			self.setStyleSheet('{focused}{header}'.format(**self._styleSheets))
		# 0: Not focused, 1: focused, 2: set after first mousePress
		self._focused = 1

	def focusOutEvent(self, event):
		if qshotConfig.SHOW_GRID_FOCUS or 'qshot-dev' in __file__:
			self.setStyleSheet('{focused}{noFocus}'.format(**self._styleSheets))
		# 0: Not focused, 1: focused, 2: set after first mousePress
		self._focused = 0


	def _emitDelayedSignal(self):
		self.__debug('')
		scle = self.getSelected()
		self.signal_afterSelectionChanged_delayed.emit(self, self.getSelected())


	def initSlots(self):
		self.__debug('')
		self.setContextMenuPolicy(Qt.CustomContextMenu)
		self.customContextMenuRequested.connect(self.contextMenu)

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

		# mouseReleased is emitted every time
		self.signal_mouseReleased.emit(self, indexes)

##		print selected != self.selectedRowsOnMouseDown, selected, self.selectedRowsOnMouseDown
##		print selected != self.selectedRowsOnMouseDown_NOT_ON_DRAG_DAMNIT, selected, self.selectedRowsOnMouseDown_NOT_ON_DRAG_DAMNIT
##		print 'mouseRelease - selected:', selected, 'onMouseDown:', self.selectedRowsOnMouseDown_NOT_ON_DRAG_DAMNIT
		if selected == self.selectedRowsOnMouseDown_NOT_ON_DRAG_DAMNIT:
			# hmmm, should we call super or will that mess up dragging or what
			# i think this works, but let's be careful
			self._super_mouseReleaseEvent(event)
			selected = [idx.row() for idx in self.getSelectedIndexes()]
			if selected != self.selectedRowsOnMouseDown_NOT_ON_DRAG_DAMNIT:
				self._emit_AFTER_selectionChanged()
			return

		# selectionChanged signals are onl emitted when user has selected a
		# *different* row
		if selected != self.selectedRowsOnMouseDown_NOT_ON_DRAG_DAMNIT:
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

	def selectRows(self, indexes, blockSignals=False, scrollToFirst=None, scrollToLast=None):
		if QtGui.qt5:
			return
		self.__debug('')
		#visibleTop = self.indexAt(self.rect().topLeft())
		#visibleBottom = self.indexAt(self.rect().bottomRight())
		#self.visualRect(indexes[0])
		#self.indexAt(self.rect().bottomLeft()).row()
		if isinstance(indexes, int):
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

##		if scrollToFirst:
##			self.scrollTo(indexes[0], QtGui.QAbstractItemView.EnsureVisible)
##		elif scrollToLast:
##			# Hm... Doesnt seem to work - at least not in Note grid
##			self.scrollTo(indexes[-1], QtGui.QAbstractItemView.EnsureVisible)
		if indexes[0] not in self.getVisibleRows():
			# Hm, should this be the default (scrollToFirst/scrollToLast are false by default)
			self.scrollTo(indexes[-1], QtGui.QAbstractItemView.EnsureVisible)
			self.scrollTo(indexes[0], QtGui.QAbstractItemView.EnsureVisible)

		# Reset selectionMode
		self.setSelectionMode(currentSelectionMode)
		selectionModel.blockSignals(False)

		if not blockSignals:
			self._emit_ALL_selectionChanged()

		self.model().layoutChanged.emit()


	def _selectionChanged(self, deselected, selected):
		# PySide fix: slots are overridden on QTreeView/QListView classes, which call this
		#print 'selectionChanged', deselected, selected
		if self._isEditingCell:
			raise Exception('_isEditingCell')
		if self._drag['mouseDown'] and not self._drag['isDragging']:
			self.__debug('Dragging; cancel selectionChanged')
			return
		self.__debug('self.model().layoutChanged.emit()')
		#_DEBUG('_selectionChanged() > self.model().layoutChanged.emit()')
		# fuck me: self.model().layoutChanged.emit()

		#_DEBUG('_selectionChanged() > self._emit_ON_selectionChanged()')
		self._emit_ON_selectionChanged()

##	if qshotConfig.ASSTOOL_TEST:
##		def setActiveCell(self, index):
##			if len(self.getSelectedIndexes()) != 1:
##				self.ACTIVE_ITEM = None
##			else:
##				row, col = index.row(), index.column()
##				if self.ACTIVE_ITEM != [row, col]:
##					self.ACTIVE_ITEM = [row, col]#, item, columnConfig
##					self.model().layoutChanged.emit()


	def _emit_ON_selectionChanged(self):
		'''Emits the selectionChanged signal.

		This can also be called manually in order to force updating guis that
		rely on the grid selection.'''
		self.__debug('_emit_ON_selectionChanged start')

		if qshotConfig.EMIT_DATA:
			#_DEBUG('_emit_ON_selectionChanged() > self.getSelected()')
			selected = self.getSelected()
			#_DEBUG('_emit_ON_selectionChanged() > self.signal_selectionChanged_DATA.emit(self, selected)')
			self.signal_selectionChanged_DATA.emit(self, selected)
		if qshotConfig.EMIT_INDEXES:
			#_DEBUG('_emit_ON_selectionChanged() > self.getSelectedIndexes()')
			selectedIndexes = self.getSelectedIndexes('ViewBase._emit_ON_selectionChanged')
			#_DEBUG('_emit_ON_selectionChanged() > self.signal_selectionChanged_INDEXES.emit(self, selected)')
			self.signal_selectionChanged_INDEXES.emit(self, selectedIndexes)
		self.__debug('_emit_ON_selectionChanged done')

	def _emit_AFTER_selectionChanged(self):
		self.__debug('')
		if qshotConfig.EMIT_DATA:
			#_DEBUG('_emit_AFTER_selectionChanged() > self.getSelected()')
			selected = self.getSelected()
			#_DEBUG('_emit_AFTER_selectionChanged() > self.signal_afterSelectionChanged_DATA.emit(self, selected)')
			self.signal_afterSelectionChanged_DATA.emit(self, selected)
		if qshotConfig.EMIT_INDEXES:
			#_DEBUG('_emit_AFTER_selectionChanged() > self.getSelectedIndexes()')
			selectedIndexes = self.getSelectedIndexes('ViewBase._emit_AFTER_selectionChanged')
			#_DEBUG('_emit_AFTER_selectionChanged() > self.signal_afterSelectionChanged_INDEXES.emit(self, selectedIndexes)')
			self.signal_afterSelectionChanged_INDEXES.emit(self, selectedIndexes)

	def _emit_ALL_selectionChanged(self):
		self.__debug('')
		selectedIndexes = self.getSelectedIndexes('ViewBase._emit_ALL_selectionChanged')

		if qshotConfig.EMIT_DATA:
			selected = self.getSelected()
			self.signal_selectionChanged_DATA.emit(self, selected)
			self.signal_afterSelectionChanged_DATA.emit(self, selected)
		if qshotConfig.EMIT_INDEXES:
			self.signal_selectionChanged_INDEXES.emit(self, selectedIndexes)
			self.signal_afterSelectionChanged_INDEXES.emit(self, selectedIndexes)

	def __getRows(): pass

	def getIndexes(self):
		indexes = []
		for row in range(self.model().rowCount()):
			index = self.model().index(row, 1)
			indexes.append(index)
		return indexes

	def getItems(self):
		#_DEBUG('getItems() > [r.internalPointer() for r in self.getIndexes()]')
		return [r.internalPointer() for r in self.getIndexes()]

	TIMER_GET_SELECTED_count = 0

	def getRows(self, indexes=True): # DEPRECATED!
		if indexes:
			return self.getIndexes()
		return self.getRowData()


	def getVisibleRows(self):
		'''Returns QModelIndexes for currenty visible rows'''
		#_DEBUG('getVisibleRows')

		# use first visible column, or we won't be able to get the visualRect
		columns = self.columns()
		visible = []
		if not columns:
			return []
		visibleRows = columns.getVisible()
		if not visibleRows:
			return []
		colNum = visibleRows[0]['num']
		for rowNum in range(self.model().rowCount()):
			index = self.model().index(rowNum, colNum)
			visualRect = self.visualRect(index)

			if visualRect.y() >= 0: # y is below 0 if it's above visible area
				# check if row is inside
				if visualRect.y() > self.viewport().height():
					break
				visible.append(index)
		return visible

	TIMER_GET_SELECTED = 0

	def getSelected(self):
		# TODO: ? Get selected column number. This remains the same when columns are reordered. Maybe it's SelectionModel, dunno
		# TODO: ? The last selection is returned when in fact nothing is selected
		#return []
		#print 'getSelected',
		tm = time.time()
		indexes = self.selectionModel().selectedRows()
		currentIndex = self.selectionModel().currentIndex()
		rows = []
		for index in indexes:
			item = index.internalPointer()
			if item.isGroupingRow:
				continue
			colnum = currentIndex.column()
			# this fails if grouping, i think
			columnConfig = item.itemData[colnum]._column
			# jammen faen da
			# item.columnConfig(index)

			rows.append(sdict(
				#item =      item,
				#row =      item,
				treeItemx = item,
				#index =    index,
				#currentIndex = currentIndex,
				rownum =   index.row(),
				colnum =   colnum,
				rowdata =  item.itemData,
				sourcedata = {},
				columnConfig = columnConfig,
				celldata = item.itemData[colnum]
			))
			rows[-1]['sourcedata'] = item.itemData[0]._rowSourceData
			self.__debug('getSelected %i rows'%len(rows))

		self.TIMER_GET_SELECTED += (time.time()-tm)
		self.TIMER_GET_SELECTED_count += 1
		#print self.TIMER_GET_SELECTED_count, self.TIMER_GET_SELECTED

		return rows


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

			menu = self._setupViewContextMenu(self, 'thumbnail', itemAt=itemAt)
			menu.exec_(globalPosition)
			return

		first = selected[0]

		# roolbar debug use only:
		try:
			# misc debug data to use with tracebacks
			_LOG_DEBUG_controller_name = self.CONTROLLER._name
			if 'ID' in first['sourcedata']:
				_LOG_DEBUG_selected_ID = first['sourcedata']['ID']
				_LOG_DEBUG_selected = [x.sourcedata.get('ID', x.sourcedata.get('code')) for x in selected]
		except:
			pass

		controlKeyDown =  QtGui.QApplication.keyboardModifiers() & Qt.ControlModifier

		if first.treeItemx.isGroupingRow:
			# Show default qGrid menu on grouping rows.
			# isGroupingRow is set by model on each TreeItem
			menu = self._setupViewContextMenu(self, '')

		elif first.columnConfig.cellContextMenu and not controlKeyDown:
			# Clicked column has a custom contextmenu. This is set in the column config
			try:
				menu = first.columnConfig.cellContextMenu(self, self.APP_HACK)
			except TypeError as err:
				# BREAKPOINT 2015-10-07
				# dont think this ever happens, actually
				# 2015-08-24 oh yeah it does!
				# https://rollbar.com/flipthefrog/Qshot/items/327/
				# set some dbug vars so we can know where we are in Rollbar
				_LOG_DEBUG_errmess = repr(err)
				menu_class = first.columnConfig.cellContextMenu
				menu = menu_class(self, self.APP_HACK)

		elif self.classes.get('GridContextMenuX'):
			# Entity type has custom menu class. Note that this is overridden by
			# the cell specific option above (first.columnConfig.cellContextMenu)
			# TODO: clean this up a lot better later
			#if qshotConfig.debug['reload_menu']
			if qshotConfig.debug['reload_menu']:
				entity_type = first.sourcedata.get('entity_type')
				if entity_type=='Shot':
					import qshot.entities.shot.page.shot_menu as module
				elif entity_type=='Asset':
					import qshot.entities.asset.page.asset_menu as module
				elif entity_type=='Project':
					import qshot.entities.project.page.project_menu as module
				else:
					import qshot.gui.menus as module
				reload(module)
				menu_class = module.ViewContextMenu
				menu = menu_class(self, position)
			else:
				menu_class = self.classes['GridContextMenuX']
				menu = menu_class(self, self.APP_HACK)

		self.emit_signal(self.showingContextMenu, menu)

		if hasattr(menu, 'signal_command'):
			menu.signal_command.connect(self.signal_command)

		menu.exec_(globalPosition)

	def _setupViewContextMenu(self, parent, colname, itemAt=None):
		if qshotConfig.debug['reload_menu']:
			reload(menus) #r

		menu = menus.ViewMenu(
	                   parent,
	                   view = self,
	                   columns = self.columns(),
	                   gridConfig = self.gridConfig,
	                   tearOff = False,
		               itemAt = itemAt,
		               APP_HACK = self.APP_HACK)
		menu.setupMenu(colname)

		menu.sig_showHideColumn.connect(lambda x: self.showHideColumn(x))
		menu.sig_showHideMultipleColumns.connect(
		    lambda *x: self.showHideColumns(*x))
		menu.sig_sortTaskColumn.connect( lambda *x: self.sortTaskColumn(*x))

		if hasattr(menu, 'groupingMenu') and isinstance(self, TreeView):
			menu.sig_setGrouping.connect(    lambda x: self.signal_setGrouping.emit(x))
			menu.sig_setGroupingOff.connect( lambda:   self.signal_setGrouping.emit('turnOffMotherFucker'))
			menu.sig_setTaskGrouping.connect(lambda *x:self.sig_setTaskGrouping.emit(*x))
			menu.sig_expandGroups.connect(   lambda:   self.expandGroups())
			menu.sig_collapseGroups.connect( lambda:   self.collapseGroups())

		if hasattr(menu, 'debugarooni'):
			self.CONTROLLER.debugarooni()

		menu.sig_setViewLayout_grid.connect(lambda: self.CONTROLLER.setViewLayout('gridView'))
		menu.sig_setViewLayout_box.connect( lambda: self.CONTROLLER.setViewLayout('boxView'))
		menu.sig_setViewLayout_card.connect(lambda: self.CONTROLLER.setViewLayout('cardView'))

		return menu


	def emit_signal(self, signal, *args):
		name = str(signal).split(' ')[2]
		try:
			self.__signal(u'emit %s(*%s)' % (name, args))
		except:
			self.__signal(u'emit %s(...)' % name)

		signal.emit(*args)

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


	def hide_info_popup(self):
		if self._popupMessage:
			self._popupMessage.hide()

	def _debug_info(self, detailed=True):
		errlog = {
		    'ERRLOG:entities': [x.get('ID') for x in self.CONTROLLER.sourceData()],
		    'ERRLOG:selected': [x.get('ID') for x in self.CONTROLLER.selectedData()],
		    'ERRLOG:grouping': self.CONTROLLER.grouping()}
		return errlog



class TreeViewHeader(QtGui.QHeaderView):
	signal_clickedSection = QtCore.pyqtSignal(int, str)

	def mousePressEvent(self, event):
		"""Hide column if holding Control+Alt while clicking it. Fails in PySide"""
		modifiers = int(event.modifiers())# QApplication.keyboardModifiers()
		if modifiers != Qt.ControlModifier \
		   and modifiers != int(Qt.ControlModifier | Qt.AltModifier):
			super(TreeViewHeader, self).mousePressEvent(event)
		indexAt = self.logicalIndexAt(event.pos())
		self.signal_clickedSection.emit(indexAt,
				               self.model().headerData(indexAt, Qt.Horizontal))
##		indexAt = self.logicalIndexAt(event.pos())
##		if modifiers == Qt.ControlModifier\
##		   :
##			self.signal_clickedSection.emit(indexAt,
##				               self.model().headerData(indexAt, Qt.Horizontal))
##		elif int(event.modifiers()) == Qt.ControlModifier + Qt.AltModifier:
##			print 'control alt'
##		else:
##			super(TreeViewHeader, self).mousePressEvent(event)
####			logicalIndexAt = self.logicalIndexAt(event.pos())
####		if QtGui.QApplication.keyboardModifiers() \
####		   == Qt.ControlModifier + Qt.AltModifier:
####			print 'control alt'
####		else:
####			self.signal_clickedSection.emit(
####				logicalIndexAt,
####				self.model().headerData(logicalIndexAt, Qt.Horizontal))

##	def paintSection(self, *x):
##		import qshot.scratch as skssk
##		reload(skssk)
##		skssk.headerPaintEvent(self, *x)
##def headerPaintEvent(self, painter, r, section):
##	#print x
##	#painter = QtGui.QPainter()
##	#painter.begin(self.viewport())
##	#painter.end()
##	#painter.save()
##	#logicalIndexAt = self.logicalIndexAt(event.pos())
##	print self.indexAt(section)
##	option = QtGui.QStyleOptionHeader
##	painter.setPen(QtGui.QPen(Qt.darkGray,3))
##	#r = self.rect()
####	painter.drawLine(r.x(),r.y(),r.width(),r.height())
##	painter.drawText(r.x(),r.y(),r.width(),r.height(), Qt.AlignVCenter, option.text)()
##	option.textAlignment = Qt.AlignHCenter | Qt.AlignVCenter
##	#option.text = "Datse %d"%section
##	option.rect = r
##	p = option.palette
##	p.setBrush(p.Button, Qt.red)
##	self.style().drawControl(QtGui.QStyle.CE_Header, option, painter)
##	painter.restore()
##	painter.end()
# ==============================================================================


class TreeView(QtGui.QTreeView, ViewBase, GroupingMixin, ResizeImage_mixin):
	if qshotConfig.EMIT_DATA:
		signal_selectionChanged_DATA              = QtCore.pyqtSignal(object, list) # emits self.getSelected()> items/selection data
		signal_afterSelectionChanged_DATA         = QtCore.pyqtSignal(object, list)

	if qshotConfig.EMIT_INDEXES:
		signal_selectionChanged_INDEXES      = QtCore.pyqtSignal(object, list)
		signal_afterSelectionChanged_INDEXES = QtCore.pyqtSignal(object, list)

	if qshotConfig.EMIT_VIEW:
		signal_selectionChanged_VIEW      = QtCore.pyqtSignal(object)
		signal_afterSelectionChanged_VIEW = QtCore.pyqtSignal(object)

	signal_afterSelectionChanged_delayed = QtCore.pyqtSignal(object, list)
	_delayedSignalReceiver = QtCore.pyqtSignal(str)
	signal_mouseReleased = QtCore.Signal(object, list)

	signal_command = QtCore.pyqtSignal(str, dict)
	signal_setGrouping = QtCore.pyqtSignal(str)
	sig_setTaskGrouping = QtCore.pyqtSignal(str, str)

	showingContextMenu = QtCore.pyqtSignal(object)
	restoreDefaults = QtCore.pyqtSignal()

	receivedDropShit = QtCore.pyqtSignal(object, object, list)
	mousePressed = QtCore.pyqtSignal(object)

	__logname = 'qgrid.view.TreeView'
	__debug   = qshot.loggers.register_logger(__logname).debug
	__signal  = qshot.loggers.register_logger(__logname+'.signals').debug


	def __init__(self,
		         parent = None,
		         controller = None,
		         classes = None,
		         model = None,

		         app = None,
		         groupBy = None,
		         sortBy=None,

		         sortingEnabled = True,
		         alternatingRowColors = False,
		         expandsOnDoubleClick = True,
		         uniformRowHeights = True,

		         gridConfig = None,

		         #acceptDrops = False
		         ):

		QtGui.QTreeView.__init__(self, parent)
		ViewBase.__init__(self, gridConfig)

		self.__debug('')

		self.CONTROLLER = controller
		self.APP_HACK = app or qshot._get_app_from_parent(parent)
		self.classes = classes or {}
		self.DELEGATE_WITH_EDITOR = None
		self.setModel(model)
		self.isEditing = False

		self.viewConfig = locals().copy()
		del(self.viewConfig['self'])

		header = TreeViewHeader(Qt.Horizontal, self)
		if not qt5:
			header.setMovable(True)
		self.setHeader(header)
		header.signal_clickedSection.connect(self._onHeaderClicked)
		header.setStretchLastSection(True)

		self.groupBy = groupBy
		self.sortBy = sortBy
		self.ACTIVE_ITEM = None

		self.underCursor = {'index': None, 'data': None}
		self.model().underCursor = {'index': None, 'data': None}
		self.currentCursor = Qt.ArrowCursor

		self._setDelegates()

##		# set darker base color for view
##		if dark_scheme():
##			try:
##				import qshot.qt.darkscheme#_dependencies.window2 as qtwindow
##				colorScheme = qshot.qt.darkscheme.DarkScheme(lazy=True)
##				colorScheme.applyViewScheme(self)
##			except AttributeError:
##				print 'PyQt5 what the FUCK!'

		self.setDefaults()

		if groupBy:
			self.spanAll()
			self.expandGroups()
			self.setRootIsDecorated(True)
			self.setUniformRowHeights(False)

		if self.groupBy: # haaa!
			self.__expandGroups()

		if sortBy is not None:
			self.sort(sortBy)

		self._setupHeaderMenu()
		self.initSlots()

		# qtreeview stuff
		#self.setAcceptDrops(acceptDrops)
		self.thumbnailDrop = False
		try:
			# ha ha so temp hacky it hurts
			if parent.page.page_type in ('Asset', 'Shot', 'Sequence', 'Project', 'User'):
				self.setAcceptDrops(True)
				self.thumbnailDrop = True
		except:
			pass

		self.viewport().setAttribute(Qt.WA_Hover)
		self.viewport().setMouseTracking(True) # delegate hover?
		#self.setAttribute(Qt.WA_AlwaysShowToolTips)

		self.collapsed.connect(self.onCollapse)
		self.expanded.connect(self.onExpand)

##		self.setStyleSheet('QTreeView{show-decoration-selected: 0}')
##		self.setStyleSheet('QTreeView{outline: 0}')
##
##		self.setStyleSheet("""
##				QTreeView{
##		            outline: 0;
##		            show-decoration-selected: 0;
##		        }
##		        QTreeView:item {
##		            outline: 0;
##		            show-decoration-selected: 0;
##		        }
##		        QTreeView:item:selected {
##		            outline: 0;
##                    border: red solid 1px;
##		            show-decoration-selected: 0;
##		        }
##
##				QToolTip {
##                    background-color: rgb(245,234,178);
##                    color: black;
##                    white-space:pre;
##                    border: black solid 1px
##		        }
##		        """)

	def onCollapse(self, index):
		reload(compat)
		compat.grid_onCollapse(self, index)

	def onExpand(self, index):
		reload(compat)
		compat.grid_onExpand(self, index)

	def setDefaults(self):
		self.__debug('')
		kw = self.viewConfig
		if kw['sortingEnabled']:
			model = self.model()

			model.setting_sortingEnabled = True
			self.setSortingEnabled(kw['sortingEnabled'])
			del(model.setting_sortingEnabled)

		#if kw['sortingEnabled']:
		#	self.header().setClickable(True)
		self.model().initialLoad = False

		#self.setIndentation(0)

		self.setMouseTracking(True)
		self.setEditTriggers(QtGui.QAbstractItemView.DoubleClicked)

		self.setExpandsOnDoubleClick(kw['expandsOnDoubleClick'])
		self.setHorizontalScrollMode(QtGui.QAbstractItemView.ScrollPerPixel)
		self.setUniformRowHeights(True)
		self.setTextElideMode(Qt.ElideRight)
		self.setMidLineWidth(1)


		self.setSelectionBehavior(QtGui.QAbstractItemView.SelectRows)
		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
		self.setRootIsDecorated(False)

		# no frame
##		self.setFrameShape(QtGui.QFrame.NoFrame)


	def initSlots(self):
		super(TreeView, self).initSlots()
		self.__debug('')
		# should be connected by controller?
		header = self.header()
		header.sectionResized.connect(self.onColumnResized)
		header.sectionMoved.connect(self.onColumnMoved)

		if self.viewConfig['sortingEnabled']:
			header.setSortIndicatorShown(True)
			if not qt5:
				header.setClickable(True)
			header.clicked.connect(self.sort)

		self.clicked.connect(self.onClicked)
		self.doubleClicked.connect(self.onDoubleClicked)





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
		item = index.internalPointer()

		if item.isGroupingRow:
			return()

		columnConfig = item.cell(index)._columnConfig
		if columnConfig.get('showMenuOnSingleClick'):
			self.contextMenu(None)
			return

##		if qshotConfig.ASSTOOL_TEST:
##			self.setActiveCell(index)

		if CHECKBOX_BETA:
			data = index.internalPointer().itemData[index.column()]
			if data['datatype']=='bool':
				data['value'] = not data['value']
			self.model().layoutChanged.emit()

		row,col = index.row(), index.column()
		if self.DELEGATE_WITH_EDITOR \
		   and self.DELEGATE_WITH_EDITOR[:2] != [row, col]:
			# why are we doing this?
			# Some old cheap CompleterDelegate thing or something. Not sure.
			# Once the user clicks on a different cell, the view will know that
			# it should close the current editor
			print 'onClicked ', self.DELEGATE_WITH_EDITOR[:2],  [row, col], self.DELEGATE_WITH_EDITOR[:2] == [row, col]
			self.DELEGATE_WITH_EDITOR[2].widget.close()
			self.DELEGATE_WITH_EDITOR = None


	def onDoubleClicked(self, index):
		# show contextMenu if required
		item = index.internalPointer()
		if item.isGroupingRow:
			print 'IMPLEMENT EXPAMND/COLLAPSE HERE, MAN'
			return
		columnConfig = item.cell(index)._columnConfig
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
			self.model().layoutChanged.emit()

	def __select(): pass

	def selectAll(self):
		"""http://doc.qt.io/qt-4.8/qabstractitemview.html#selectAll"""
		super(TreeView, self).selectAll()
		self._emit_ALL_selectionChanged()


	def clearSelection(self, blockSignals=False):
		"""http://doc.qt.io/qt-4.8/qabstractitemview.html#clearSelection"""
		# this must be set on both classes. Putting it on ViewBase didnt work. Investigate.
		super(TreeView, self).clearSelection()
		if not blockSignals:
			self._emit_ALL_selectionChanged()


	def setDelegateHover(self, onOff):
		self.__debug('')
		for dlg in self.delegates.values():
			dlg.hoverCell = onOff


	def _setDelegates(self, wordwrap_list=True):
		self.__debug('')
		dark = darkScheme=dark_scheme()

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
				'MEGA': self.APP_HACK,
			    'columnSingle': col,
				'editable': col['editable'],
				'underCursor': self.underCursor
			}
			args.update(col.get('cellDelegateArgs',{}))

			# todo: using both datatype and delegate is messy
			# eg {datatype':'entity',html:True}
			if col.get('cellDelegateClass') is not None:
				delegate = col['cellDelegateClass'](**args)

			elif col['datatype'] in ('image', 'filmstrip'):
				delegate = delegates.FilmStripDelegate(**args)
				self.delegates_image = delegate

			elif col['datatype']=='icon':
				delegate = delegates.ImageDelegate(**args)

			elif col['datatype']=='tags':
				raise Exception('delegate = delegates.TagDelegate(**args)')

##			elif col['datatype']=='link':
##				delegate = delegates.LinkItemDelegate(**args)

			elif col['datatype']=='bool':
				delegate = delegates.CheckBoxDelegate(**args)

			elif col['datatype']=='html' \
				 or col['html']\
				 or (col.get('delegate')=='html' or col.get('wordwrap'))\
				 and (col['datatype'] not in ('entity', 'entitylist')):
				# todo: clean up html delegate mess
				# silly: neeed to assert that this aint another delgate class (Entity)
				delegate = delegates.HtmlDelegate(**args)

			elif col.get('delegate')=='ProgressBar':
				delegate = delegates.ProgressBarDelegate(**args)

				self.setStyleSheet( '''
				QProgressBar {
					 border: 2px solid grey;
					 border-radius: 5px;
				 }

				 QProgressBar::chunk {
					 background-color: #05B8CC;
					 width: 20px;
				 }
				 ''')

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

##	def drawRow(self, painter, styleopt, index):
##		#if not hasattr(self._drawRow):
##		#	super(TreeView, self).drawRow(painter, styleopt, index)
##		#	return
##		#if index.data(Playlist.RoleQueryIsPlaying).toBool():
##		styleopt = QtGui.QStyleOptionViewItem(styleopt)  # Make a copy.
##		styleopt.font.setItalic(True)
##
##		super(TreeView, self).drawRow(painter, styleopt, index)
##
##		pen = QPen(QColor(150,150, 150))
##		pen.setWidthF(0.4)
##		painter.setPen(pen)
##		r = styleopt.rect
##		painter.drawLine(QtCore.QLine(r.x(), r.bottom(), r.right(), r.bottom()))

	def keyPressEvent(self, event):
		"""http://doc.qt.io/qt-4.8/qwidget.html#keyPressEvent"""
		self.__debug('')
		#(event.type()==QEvent.KeyPress) and (event.key()==Qt.Key_Tab):
		keyPress = QtCore.QEvent.KeyPress
		if event.type() == keyPress:
			if event.modifiers():# == Qt.ControlModifier:
				if event.key() == Qt.Key_A:
					self.selectAll()
##				if event.key() == Qt.Key_E:
##					indexAt = self.indexAt(event.pos())
##					self.edit(indexAt)
####				elif event.key() == Qt.Key_Alt:
####					self.setEditTriggers(QtGui.QAbstractItemView.AllEditTriggers)
			elif event.key() == Qt.Key_Escape and self.hasFocus():
					self.clearSelection()
			elif KEYPRESS and event.key() in (Qt.Key_Up, Qt.Key_Down, Qt.Key_PageUp,
			                                  Qt.Key_PageDown, Qt.Key_Home, Qt.Key_End):
				self._delayedSignalReceiver.emit('keyPress')
			elif event.key() == Qt.Key_F2:
				pos = self.mapFromGlobal(self.cursor().pos())
				indexAt = self.indexAt(QtCore.QPoint(pos.x(),pos.y()-self.header().height()))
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


	def sort(self, key, direction=0):
		# direction 0: A-Z, 1: Z-A
		self.__debug('')

		if not isinstance(key, int):
			cols = self.columns().getColumnNames()
			if key in cols:
				key = cols.index(key)
		self.model().sort(key, direction)
		self.sortBy = key

	def setSortOrder(self, direction):
		colummn = self.model().modelSortConfig['name']
		self.sort(colummn, direction)

	def sortTaskColumn(self, step, what): # if is summaryColumn
		col = self.columns().findOne('step', step)
		model = self.model()
		model.modelSortConfig['taskSort'] = what
		self.header().setSortIndicator(col['num'], 0)


	def _setupHeaderMenu(self):
		self.__debug('')

		def headerMenu(pos):
			globalPos = self.header().mapToGlobal(pos)
			colnum = self.header().logicalIndexAt(pos)
			colname = self.columns().getColName(colnum)

			menu = self._setupViewContextMenu(self.header(), colname)

			selectedItem = menu.exec_(globalPos)
			if selectedItem:
				print "_setupHeaderMenu()>headerMenu() selected: ", selectedItem

		self.header().setContextMenuPolicy(Qt.CustomContextMenu)
		self.header().customContextMenuRequested.connect(headerMenu)


	def columns(self):
		x = self.CONTROLLER.COLUMNS
		isinstance(x, _columns.ColumnList)
		return x


	def data(self):
		return self.CONTROLLER.COLUMNS # huh


	def __columns(): pass

	def showHideColumn(self, name):
		name = str(name) #sip
		#self.__debug('')
		if self.columns().isVisible(name):
			self.hideColumn(name)
		else:
			self.showColumn(name)
		self.model().layoutChanged.emit()

	def showHideColumns(self, showHide, names):
		#name = str(name) #sip
		#self.__debug('')
		for name in names:
			if showHide=='show':
				self.showColumn(name)
			elif name!='code':
				self.hideColumn(name)
		self.model().layoutChanged.emit()


	def hideColumn(self, name):
		"""http://doc.qt.io/qt-4.8/qtreeview.html#hideColumn"""
		col = self.columns().hide(name)
		#visibleIndex = self.header()
		self.__debug('%i - hide %s/%i (v: %i)' % (id(self), name, col['num'], self.header().visualIndex(col['num'])))
		super(TreeView, self).hideColumn(col['num'])


	def showColumn(self, name):
		"""http://doc.qt.io/qt-4.8/qtreeview.html#showColumn"""
		self.__debug('')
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
		self.resizingColumns = False

	def wheelEvent(self, event):
		"""http://doc.qt.io/qt-4.8/qwidget.html#wheelEvent"""
		if QtGui.QApplication.keyboardModifiers() == \
		   (Qt.ControlModifier | Qt.ShiftModifier):
			print 'wheelEvent', event.delta()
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
	# ViewBase or DragDrop_mixin, but we still have to override the actual slots
	# on the QTreeView/QList View classes, as they won't work in stupid PySide
	# otherwise.

	def mousePressEvent(self, event):
		"""http://doc.qt.io/qt-4.8/qwidget.html#mousePressEvent"""
		self._mousePressEvent(event)

	def _super_mousePressEvent(self, event):
		super(TreeView, self).mousePressEvent(event)

	def mouseReleaseEvent(self, event):
		"""http://doc.qt.io/qt-4.8/qwidget.html#mouseReleaseEvent"""
		self._mouseReleaseEvent(event)

	def _super_mouseReleaseEvent(self, event):
		super(TreeView, self).mouseReleaseEvent(event)

	def mouseMoveEvent(self, event):
		"""http://doc.qt.io/qt-4.8/qwidget.html#mouseMoveEvent"""
		self._mouseMoveEvent(event)

	def _super_mouseMoveEvent(self, event):
		super(QTreeView, self).mouseMoveEvent(event)

	def selectionChanged(self, deselected, selected):
		"""http://doc.qt.io/qt-4.8/qabstractitemview.html#selectionChanged"""
		super(TreeView, self).selectionChanged(selected, deselected)
		self._selectionChanged(deselected, selected)

	def closeEditor(self, editor, endEditHint):
		"""http://doc.qt.io/qt-4.8/qabstractitemview.html#closeEditor"""
		self.isEditing = False
		super(TreeView, self).closeEditor(editor, endEditHint)

	def editorDestroyed(self, editor):
		print 'editorDestroyed'
		self.isEditing = False
		super(TreeView, self).editorDestroyed(editor)






# ==============================================================================


class ListView(QtGui.QListView, ViewBase):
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
	signal_mouseReleased = QtCore.Signal(object, list)

	signal_command = QtCore.pyqtSignal(str, dict)

	showingContextMenu = QtCore.pyqtSignal(object)
	receivedDropShit = QtCore.pyqtSignal(object, object, list)
	signal_requestResize = QtCore.pyqtSignal(int)
	mousePressed = QtCore.pyqtSignal(object)


	__logname = 'qgrid.view.ListView'
	__debug   = qshot.loggers.register_logger(__logname).debug

	def __init__(self, parent,
	             controller = None,
	             classes = None,
	             gridConfig = None,
	             columnConfig = None,
	             #acceptDrops = False,
	             thumbnailRatio = 1  # FIX
	             ):
		QtGui.QListView.__init__(self, parent)
		ViewBase.__init__(self, gridConfig)
		self.APP_HACK = qshot._get_app_from_parent(parent)

		self.selectedRowsOnMouseDown = []
		self.classes = classes or {}

		self.setMouseTracking(True)
		self.setVerticalScrollMode(QtGui.QAbstractItemView.ScrollPerItem)

		self.__debug('')

		self.underCursor = {'index': None, 'data': None}

		self.delegate = \
		    delegates.HtmlBoxDelegate(self,
		                              delegateConfig = gridConfig['delegates'],
		                              underCursor = self.underCursor)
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
		self.initSlots()

	def setThumbSize(self, size):
		self.__debug('')
		self.delegate.setDimensions(size)
		self.model().layoutChanged.emit()

	def wheelEvent(self, event):
		if QtGui.QApplication.keyboardModifiers() == Qt.ControlModifier:
			print 'wheelEvent', event.delta()
			mouseDirection = ('down','up')[event.delta()>0]
			currentSize = self.delegate.imageWidth
			size = [currentSize-15,currentSize+15][mouseDirection=='up']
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
			self._emit_ALL_selectionChanged()

	def __super(): pass

	def selectAll(self):
		super(ListView, self).selectAll()
		self._emit_ALL_selectionChanged()

	# --------------------------------------------------------------------------
	def __super(): pass
	# Various slots that exist on both views. Most of these are implemented on
	# ViewBase or DragDrop_mixin, but we still have to override the actual slots
	# on the QTreeView/QList View classes, as they won't work in stupid PySide
	# otherwise.

	def mousePressEvent(self, event):
		self._mousePressEvent(event)

	def _super_mousePressEvent(self, event):
		super(ListView, self).mousePressEvent(event)

	def mouseReleaseEvent(self, event):
		self._mouseReleaseEvent(event)

	def _super_mouseReleaseEvent(self, event):
		super(ListView, self).mouseReleaseEvent(event)

	def mouseMoveEvent(self, event):
		self._mouseMoveEvent(event)

	def _super_mouseMoveEvent(self, event):
		super(ListView, self).mouseMoveEvent(event)

	def selectionChanged(self, deselected, selected):
		super(ListView, self).selectionChanged(selected, deselected)
		self._selectionChanged(deselected, selected)
