'''
Fancy schamncy


TODO (big ones)

Multi level grouping
Multi columns sorting
Grouping in ListView (thumbnail mode)
Card view
'''

import os, time
import pprint

from qshot.qt.QtCore import *
from qshot.qt.QtGui import *
from qshot import Path

from _import_modules import *
import _import_modules as CONFIG
import qshot.config as QCONFIG
from qshot.lib.dicts import sdict
import delegates
from model import TreeModel
import data
import menus

CHECKBOX_BETA = False
NO_FOCUS = False
import qshot.loggers

EMIT_DATA = QCONFIG.EMIT_DATA

def _log(text):
	return time.time()

class GroupingMixin(object):

	__logname = 'qgrid.view.GroupingMixin'
	__debug   = qshot.loggers.register_logger(__logname).debug

	def setGrouping(self, columnName=None, refreshModel=True):
		'''Set grouping to given column. Remove all grouping if columnName is None'''
		self.__debug('')
		#if columnName:
		columnName = str(columnName)
		if self.columns()._columns_[0]['name']=='hack':
			self.showColumn('hack')
		self.groupBy = columnName
		self.setRootIsDecorated(True)
		self.setUniformRowHeights(False)
		self.setIndentation(12)
		#self.CONTROLLER.updateView(groupBy=columnName)

		if refreshModel:
			# only if called explicitely; otherwise, model already knows
			self.model().setGrouping(columnName)

		self.expandAll()
		self.spanAll()

	def setTaskGrouping(self, step, what):
		step, what = str(step), str(what)
		self.setGrouping('task:%s/%s'%(step, what))

	def setGroupingOff(self, groupingHACK=False):
		self.__debug('')
		self.groupBy = ''
		self.setRootIsDecorated(False)
		self.setUniformRowHeights(True)
		self.setIndentation(0)

		if self.columns()._columns_[0]['name']=='hack':
			self.hideColumn('hack')

		self.model().setGrouping('')
		if not groupingHACK:
			self.CONTROLLER.updateView()


	def spanAll(self):
		'''Span all top level entries (grouping rows).'''
		self.__debug('')
		row_count = self.model().rowCount(QtCore.QModelIndex())
		for row in range(row_count):
			self.setFirstColumnSpanned(row, QtCore.QModelIndex(), True)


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



class DragDropMixin(QtCore.QObject):

	__logname = 'qgrid.view.DragDropMixin'
	__debug   = qshot.loggers.register_logger(__logname).debug
	__signal  = qshot.loggers.register_logger(__logname+'.signals').debug

	def mousePressEvent(self, event):
		'''Start drag and drop operation.'''

		indexAt = self.indexAt(event.pos())
		itemAt = indexAt.internalPointer()
		self.selectedRowsOnMouseDown_NOT_ON_DRAG_DAMNIT = [idx.row() for idx in self.getSelectedIndexes()]

		if self.isDraggable(event, indexAt, itemAt):
			#        or event.button() == Qt.MiddleButton):
			# If clicked row is among those already selected, do not change
			# selection, so that all selected rows will be dragged.
			# If another set of rows are selected than the one clicked,
			# change selection to clicked row
			selected = self.getSelectedIndexes()
			selectedRows = [x.row() for x in selected]
			if indexAt.row() not in selectedRows:
				# select the row
				self.__debug('clicked draggable area; select clicked row (call mouseClickEvent %s/%s)' % (indexAt.row(), selectedRows))
				super(self.__class__, self).mousePressEvent(event)
				selected = [indexAt]
			else:
				self.__debug('clicked draggable area; SKIP mouseClickEvent %s/%s' % (indexAt.row(), selectedRows))
			# 2014-04-14 self._setDragState(mouseDown=True, 	indexAt=indexAt, isDragging=False)
			self._drag = {
				'mouseDown': True,
				'indexAt': indexAt,
				'itemAt': -1,
				'isDragging': False
			}
		else:
			super(self.__class__, self).mousePressEvent(event)
			if NO_FOCUS:
				self.setFocus()
				self.setFocusPolicy(Qt.NoFocus)
				self.clearFocus()

		if self._popupMessage and self._popupMessage.showWhileMouseDown: # middlemouse Release didnt work,so just kill it now
			self._popupMessage.hide()
			self._popupMessage.showWhileMouseDown = False


	def mouseReleaseEvent(self, event):
		print 'DragDropMixin.mouseReleaseEvent'
		super(self.__class__, self).mouseReleaseEvent(event)
##		if self._popupMessage and self._popupMessage.showWhileMouseDown:
##			self._popupMessage.hide()
##			self._popupMessage.showWhileMouseDown = False
		self.stopDrag()


	def mouseMoveEvent(self, event):
		'''If mouse is over thumbnail's drag area, start drag and drop operation
		OR show ForbiddenCursor.'''
		# This is pointless until we know for sure if file exists
		import qshot.qgrid.view_drag_scratch as scratch
		if self._drag['mouseDown'] and not self._drag['isDragging']:
			self._startDragging(event)
			self._drag['isDragging'] = True
		else:
			super(self.__class__, self).mouseMoveEvent(event)
			indexAt = self.indexAt(event.pos())
			if not indexAt:
				indexAt = self.indexAt(self.cursor().pos())
			if not indexAt:
				return
			itemAt = indexAt.internalPointer()

			if self.isDraggable(event, indexAt, itemAt):
				if self.isInDragArea(indexAt):
					self.setCursor(Qt.OpenHandCursor)
				else:
					self.setCursor(Qt.ArrowCursor) # todo: restore whichever cursor was showing
			else:
				self.setCursor(Qt.ArrowCursor) # todo: restore whichever cursor was showing

##			try:
##				if self.isDraggableCell(event, indexAt, itemAt):
##					if not scratch._getDragPath(self, itemAt.sourceData()):
##						self.setCursor(Qt.ForbiddenCursor)
##					else:
##						self.setCursor(Qt.SizeAllCursor)
##				else:
##					self.setCursor(Qt.ArrowCursor)
##			except:
##				self.setCursor(Qt.ArrowCursor)


			# FILMSTRIP BALOOBA
			dataAt = itemAt and itemAt.itemData[indexAt.column()] or None
			self.underCursor['index'] = indexAt
			self.underCursor['data'] = dataAt

			self.model().dataChanged.emit(indexAt, indexAt)

			# IF SINGLE CLICK
			# VERY silly hack to have checkboxes and combos activate on FIRST mouseclick
			# having to click three or four times to set a value is just bloody annoying
			# todo; Also use column.delegate, but stop setting in setDelegate lalala
##			if CHECKBOX_BETA:
##				if dataAt._columnConfig.datatype in ('list', 'boolFUCKYOU') \
##				   or dataAt._columnConfig.singleClick:
##					self.setEditTriggers(QtGui.QAbstractItemView.AllEditTriggers)
##				else:
##					self.setEditTriggers(QtGui.QAbstractItemView.DoubleClicked)
##
##				# change cursor to hand if checkbox column
##				if dataAt._columnConfig.datatype=='bool':
##					currentCursor = self.cursor().shape()
##					if currentCursor != Qt.PointingHandCursor:
##						self.currentCursor = currentCursor
##					self.setCursor(Qt.PointingHandCursor)
##				else:
##					self.setCursor(self.currentCursor)
##			else:
##				if dataAt and (
##				    dataAt._columnConfig.datatype in ('list', 'bool') \
##				    or dataAt._columnConfig.singleClick):
##					self.setEditTriggers(QtGui.QAbstractItemView.AllEditTriggers)
##				else:
##					self.setEditTriggers(QtGui.QAbstractItemView.DoubleClicked)

		if self.resizingColumns:
			#self.__info('resizing columns')
			self._updateThumbnailSize()

		#if event is not None: # hack when calling from setColumnSize
		#	super(TreeView, self).mouseMoveEvent(event)






		#self.is_dragging = True

##		altKeyDown = QtGui.QApplication.keyboardModifiers() == QtCore.Qt.AltModifier
		self.selectedRowsOnMouseDown = [idx.row() for idx in self.getSelectedIndexes()]
##
##		if self.gridConfig['enableDrag']:
##			# and (event.button() in (Qt.MiddleButton, Qt.MiddleButton) or altKeyDown):
##			indexAt = self.indexAt(event.pos())
##			item = indexAt.internalPointer()
##			#if not item:
##			#	super(self.__class__, self).mousePressEvent(event)
##			if item and (isinstance(self, QtGui.QListView) \
##				         or item.columnConfig(indexAt).datatype \
##			             in ('filmstrip','thumbnail','image')):
##				# todo: check if mouse is inside thumbnail area
##				self._startDragging(indexAt, event)
##		super(self.__class__, self).mousePressEvent(event)

	#def _startDragging(self, indexAt, event):
	def _startDragging(self, event):
		from qshot import Path

		indexAt = self._drag['indexAt']

		selectedIndexes = self.getSelectedIndexes()
		if indexAt.row() not in [x.row() for x in self.getSelectedIndexes()]:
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

			# set pickled row data. This is used when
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

			# maya
			#sourcedata = sourcedata
			if sourcedata['entity_type'] == 'Version':
				i = 0
				mimeData_entries = []
				passes = []
				if sourcedata['_render_passes']:
					passes = sourcedata['_render_passes'].split(',')
				passes.append('beauty')
				for rpass in passes:
					layer = ''
					if sourcedata['layer']:
						layer = sourcedata['layer']+'_'
					entry = '''Read [[
						         inputs 0
						         file {file}
						         format "1440 811 0 0 1440 811 1 "
						         first {first}
						         last {last}
						         origfirst {first}
						         origlast {last}
						         origset true
						         name {code}
						         selected true
						         xpos {i}
						         ypos 50
						]]'''.format(
						         file = sourcedata['path_fullres'].replace('-beauty', '-%s'%rpass).replace('\\','/'),
						         first = sourcedata['source_in'],
						         last = sourcedata['source_out'],
						         code = 'Read_%s%s-%s' % (sourcedata['name'], layer, rpass),
						         i = i)
					entry = entry.replace('[[', '{')
					entry = entry.replace(']]', '}')
					entry = entry.replace('\n','').replace('\t','')
					while '  ' in entry:
						entry = entry.replace('  ', ' ')
					i += 150
					mimeData_entries.append(entry)
					print entry
				mimeData.setText('\n'.join(mimeData_entries))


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
				#    r"P:\fjordland\fjordland_alver\footage\q001.0_alvefilm2013\q001.0_s002.0\output_comp\v003\q001.0_s002.0_comp_v003.0325.png")])

			# create the drag
			drag = QtGui.QDrag(self)
			drag.setMimeData(mimeData)
			drag.setPixmap(pixmap)

			dropAction = drag.exec_(QtCore.Qt.CopyAction, QtCore.Qt.CopyAction)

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
			filepath = x['path']

		elif entity_type == 'Shot':
			scene_id = x['scene_id']
			if scene_id:
				from qshot.sql.model import Scene
				scene = Scene.find_one(Scene.id == scene_id)
				filepath = 'N:/footage/%s/anim/%s_anim.ma' \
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
				#self.showPopupMessage(entry['error'])
				#return

			elif not Path(filepath).exists():
				#pos = self.mapToGlobal(self.cursor().pos())
				#self.showPopupMessage(
				entry['error'] = ("<b>%s:</b> File not found." % x['code'])
				#return

			elif Path(filepath).size_bytes()==0:
				entry['error'] = ("<b>%s:</b> File is 0 kb." % x['code'])
				#return

			#else:
			#	entry['path'] = unicode(filepath)

			if entity_type=='Asset':
				entry['namespace'] = x['code']
			#if not filepath:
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

		#// paints a midget of icon2 onto icon1
		#icon2 = icon2.scaled(QSize(12,12),Qt::KeepAspectRatio, Qt::SmoothTransformation);
		if len(slected)>1:
			painter = QtGui.QPainter(pixmap)
			#painter.setCompositionMode(painter.CompositionMode_DestinationIn)
			#painter.fillRect(pixmap.rect(), QtGui.QColor(10, 110, 220, 200))
			r = pixmap.rect()
			painter.fillRect(pixmap.rect(), QtGui.QColor(110, 110, 110, 210))
			paintRect = QtCore.QRect(r.x(), r.y(), r.width()+30, r.height()+30)
			#painter.setcol
			painter.drawText(r,
		                     Qt.AlignLeft | Qt.AlignBottom, '%i files' % len(slected))
			#painter.fillRect(paintRect, QtGui.QColor(220, 220, 220, 223))
			painter.end()
		return pixmap

##	def isDraggable(self, event, indexAt, itemAt):
##		altKeyDown = QtGui.QApplication.keyboardModifiers() == QtCore.Qt.AltModifier
##		middleButtonDown  = event.button() in (Qt.MiddleButton, Qt.MiddleButton)
##		if not altKeyDown \
##		   and not middleButtonDown \
##		   and not self.isInDragArea(indexAt):
##			return False
##		return self.gridConfig['enableDragXXX']

	def isInDragArea(self, indexAt, itemAt=None):#, event):
		"""The DragArea is the part of the row that can be clicked in order to
		initiate dragging a row. By default, this is the top 20 pixels of the
		thumbnail cell."""
		if isinstance(self, QtGui.QTreeView):
			itemAt = itemAt or indexAt.internalPointer()
			if not itemAt:
				return False
			if itemAt.columnConfig(indexAt).datatype not in ('filmstrip','thumbnail','image'):
				return False
		#import qshot.qgrid.scratch as scratch
		#reload(scratch)
		#return scratch._isInDragArea(self, indexAt)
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
		'''Returns True if currently selected cell can be dragged. Usually at least
		one of the following has to be true for a cell to be draggable:

		 * The view is a QListView.
		 * The middle mouse button is down.
		 * The user is hovering the upper 20 pixels of the thumbnail cell.
		 '''

		if not self.gridConfig['enableDragXXX']:
			return False
		if event.button() == Qt.MiddleButton:
			return True

		isInDragArea = self.isInDragArea(indexAt)

		if isinstance(self, QtGui.QListView) and isInDragArea:
			return True

		return isInDragArea\
		       and itemAt.columnConfig(indexAt).datatype \
		       in ('filmstrip','thumbnail','image')
##		rect = self.visualRect(indexAt)
##		rect = self.mapToGlobal(QtCore.QPoint(rect.x(), rect.y()))
##
##		if isinstance(self, QtGui.QTreeView):
##			x,y = rect.x(), rect.y() + self.header().height()
##		else:
##			x,y = rect.x(), rect.y()
##
##		curPos = (self.cursor().pos())
##		#print 'rect',x,y
##		#print 'curPos',curPos.x(), curPos.y()
##		#print
##		return curPos.y() < y + 10 #or curPos.x() < x + 10

##	def isDraggableCell(self, event, indexAt, itemAt):
##		if not self.gridConfig['enableDragXXX']:
##			return False
##		return itemAt and (isinstance(self, QtGui.QListView) \
##		                   or itemAt.columnConfig(indexAt).datatype \
##		                   in ('filmstrip','thumbnail','image'))

	def dragEnterEvent(self, event):
##		if event.mimeData().hasFormat('application/qgrid_dragdrop'):
##			# don't accept drops from other grids (for now)
##			print 'Rejecting drop from another grid'
##			event.ignore()
##			return

		if event.mimeData().hasUrls():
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
		if event.mimeData().hasUrls():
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
		'''I want to mention that your 'if event.mimeData().hasUrls:' is always
		true as (i think) that you test for the method of mimeData(). i guess
		you wanted to test whether the thing you are draging is some kind of
		file. thus you should test 'if event.mimeData().hasUrls():', which
		tests the actual presence of an url in the mimeData.
		'''
		self.__signal('')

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
			if isinstance(url, QtCore.QUrl): # probably dont nbeed this
				url_str = url.toString()
				if 'http:' in url_str.lower():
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

		print '\t','\n\t'.join(filepaths)
		self.receivedDropShit.emit(self, dataAtPointer, filepaths)

	def _downloadImage(self, url):
		message = ("Couldn't figure out image url.\n\n"
                   "Try to right click the image in the browser\n"
                   "and select 'Open image in new tab', then\n"
                   "drag that image into qShot. If that doesn't\n"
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


class ResizeImage_mixin(object):

	__logname = 'qgrid.view.ResizeImage_mixin'
	__info     = qshot.loggers.register_logger(__logname).info
	__debug   = qshot.loggers.register_logger(__logname).debug
	__nag     = qshot.loggers.register_logger(__logname).warn
	__signal  = qshot.loggers.register_logger(__logname+'.signals').debug

	def printColumnWidths(self):
		import pprint
		print pprint.pformat(self.getColumnWidths())

	def onColumnResized(self, colnum, width, *x): # self.printColumnWidths()
		if qshot.loggers.annoying_logging['TreeView.onColumnResized']:
			self.__nag(self._call_counter['onColumnResized'])
			self._call_counter['onColumnResized'] += 1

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
			self.__nag(self._call_counter['_updateThumbnailSize'])
			self._call_counter['_updateThumbnailSize'] += 1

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
		self.model().emit(QtCore.SIGNAL("layoutChanged()"))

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

		# thumbnail temp hack!
		# very very cheap - switch to square images for certain entity types
		# qshot only - totally incompetent
		try:
			if self.paXrent().page.page_type in ('Asset', 'User'):
				ratio = 1
		except:
			pass

		# get height
		rowHeight = int((displayWidth/ratio))
		if rowHeight < self.gridConfig['delegates']['minimumRowHeight']:
			rowHeight = self.gridConfig['delegates']['minimumRowHeight']

		if displayWidth < (rowHeight * ratio):
			displayWidth = (rowHeight * ratio)

		thumbSize = self.getThumbnailSize(column, rowHeight)
		return displayWidth, rowHeight, thumbSize


	def getThumbnailSize(self, column, rowHeight=None):
		if qshot.loggers.annoying_logging['TreeView.thumbnail_resize']:
			self.__nag(self._call_counter['getThumbnailSize'])
			self._call_counter['getThumbnailSize'] += 1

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

##	def getIndexUnderCursor(self, pos):
##		index = self.indexAt(self.cursor().pos())

##	def mouseMoveEvent(self, event):
##		if qshot.loggers.annoying_logging['view_mouseMoveEvent']:
##			self.__nag('')
####		prinxt self.mousePressed, QtGui.QApplication.mouseButtons()
####		prinxt event.button()
####		if self.mousePressed \
####		   and QtGui.QApplication.mouseButtons() == Qt.LeftButton:
####			self.drag(event)
##
####		#pos = event.pos(), self.cursor().pos()
####		index = self.indexAt(self.cursor().pos())
####		#index = self.getIndexUnderCursor(event.pos())
####		self.indexAt(event.pos())
####		if not index:
####			index = self.indexAt(self.cursor().pos())
##		#pos = event.pos(), self.cursor().pos()
##		#index = self.indexAt(self.cursor().pos())
##		index = self.indexAt(event.pos())
##		if not index:
##			index = self.indexAt(self.cursor().pos())
##
##		internalPointer = index.internalPointer()
##		dataAtPointer = internalPointer and internalPointer.itemData[index.column()] or None
##		#prinxt index.row(), dataAtPointer._rowSourceData['code']
####		visualRect = self.visualRect(index)
####		topLeft = self.mapToParent(visualRect.topLeft())
####		bottomRight = self.mapToParent(visualRect.bottomRight())
####		prinxt visualRect, topLeft, bottomRight
####		cellGlobalRect = QtCore.QRect(topLeft.x(),topLeft.y(),
####		                              bottomRight.x(),bottomRight.y())
####		cursor = QtGui.QCursor.pos()
####		prinxt cellGlobalRect, self.mapFromGlobal(cursor)
##
##
##		self.underCursor['index'] = index
##		self.underCursor['data'] = dataAtPointer
####		prinxt '\n',index.row(), index.column(),
####		try:
####			prinxt self.underCursor['data']['_rowSourceData']['code'],
####		except:
####			pass
##
##		self.model().dataChanged.emit(index, index)
##
##		if dataAtPointer:
##			if isinstance(dataAtPointer, dict):
##				# temp hack to  avoid groupingRows errors
##				return
##
##			# IF SINGLE CLICK
##			# VERY silly hack to have checkboxes and combos activate on FIRST mouseclick
##			# having to click three or four times to set a value is just bloody annoying
##			# todo; Also use column.delegate, but stop setting in setDelegate lalala
##			if CHECKBOX_BETA:
##				if dataAtPointer._columnConfig.datatype in ('list', 'boolFUCKYOU') \
##				   or dataAtPointer._columnConfig.singleClick:
##					self.setEditTriggers(QtGui.QAbstractItemView.AllEditTriggers)
##				else:
##					self.setEditTriggers(QtGui.QAbstractItemView.DoubleClicked)
##
##				# change cursor to hand if checkbox column
##				if dataAtPointer._columnConfig.datatype=='bool':
##					currentCursor = self.cursor().shape()
##					if currentCursor != Qt.PointingHandCursor:
##						self.currentCursor = currentCursor
##					self.setCursor(Qt.PointingHandCursor)
##				else:
##					self.setCursor(self.currentCursor)
##			else:
##				if dataAtPointer._columnConfig.datatype in ('list', 'bool') \
##				   or dataAtPointer._columnConfig.singleClick:
##					self.setEditTriggers(QtGui.QAbstractItemView.AllEditTriggers)
##				else:
##					self.setEditTriggers(QtGui.QAbstractItemView.DoubleClicked)
##
##		if self.resizingColumns:
##			self.__info('resizing columns')
##			self._updateThumbnailSize()
##
##		if event is not None: # hack when calling from setColumnSize
##			super(TreeView, self).mouseMoveEvent(event)

	def resizableImage(self):
		for c in self.columns():
			if c.datatype in ('image', 'filmstrip'):
				return c


class ViewBase(DragDropMixin):

	__logname = 'qgrid.view.ViewBase'
	__debug   = qshot.loggers.register_logger(__logname).debug
	__signal  = qshot.loggers.register_logger(__logname+'.signals').debug

	#_timers = {'getSelected':[0,0,0],
	#           'selectionChanged':[0,0,0]}

	def __init__(self, gridConfig):
		self.DICT = self.__dict__

		self._popupMessage = None
		self.resizingColumns = None
		self.gridConfig = gridConfig
		self.selectedRowsOnMouseDown = []
		self.selectedRowsOnMouseDown_NOT_ON_DRAG_DAMNIT = []

		self.setAcceptDrops(gridConfig['acceptDropXXX'])
		self._drag = {
			    'mouseDown': False,
			    'indexAt': None,
			    'isDragging': False
			}
		#self.installEventFilter(self)


	def initSlots(self):
		self.__debug('')
		self.setContextMenuPolicy(Qt.CustomContextMenu)
		self.customContextMenuRequested.connect(self.contextMenu)

	def __selectionChanges(self):pass

	def clear(self):
		self.__debug('')
		self.CONTROLLER.clear()

	def mouseReleaseEvent(self, event):
		self.__class__.mouseReleaseEvent(self, event)
		self.____mouseReleaseEvent(event) # knut 14 apr removed

	def ____mouseReleaseEvent(self, event): # knut 14 apr removed
		selected = [idx.row() for idx in self.getSelectedIndexes()]
		print selected != self.selectedRowsOnMouseDown, selected, self.selectedRowsOnMouseDown
		print selected != self.selectedRowsOnMouseDown_NOT_ON_DRAG_DAMNIT, selected, self.selectedRowsOnMouseDown_NOT_ON_DRAG_DAMNIT
		if selected != self.selectedRowsOnMouseDown_NOT_ON_DRAG_DAMNIT:
			self._emit_AFTER_selectionChanged()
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

		if indexes[0] not in self.getVisibleRows():
			self.scrollTo(indexes[-1], QtGui.QAbstractItemView.EnsureVisible)
			self.scrollTo(indexes[0], QtGui.QAbstractItemView.EnsureVisible)

		# reset selectionMode
		self.setSelectionMode(currentSelectionMode)
		selectionModel.blockSignals(False)

		if not blockSignals:
			self._emit_ALL_selectionChanged()

		self.model().layoutChanged.emit()


	def selectionChanged(self, deselected, selected):
		#print 'selectionChanged', deselected, selected
		if self._drag['mouseDown'] and not self._drag['isDragging']:
			self.__debug('Dragging; cancel selectionChanged')
			return
		self.__debug('self.model().layoutChanged.emit()')
		self.model().layoutChanged.emit()
		self.__debug('QtGui.QApplication.processEvents()')
		QtGui.QApplication.processEvents()
		#len(deselected),len(selected), len(self.getSelected())
		#self.signal_s electionChanged.emit(self.getSelected())
		#self.signal_s electionChanged_INDEXES.emit(self.selectionModel().selectedRows())
		self._emit_ON_selectionChanged()

		#print QtGui.QApplication.mouseButtons() == Qt.LeftButton



	def _emit_ON_selectionChanged(self):
		'''Emits the selectionChanged signal.

		This can also be called manually in order to force updating guis that
		rely on the grid selection.'''
		self.__debug('')
		selected = self.getSelected()
		selectedIndexes = self.getSelectedIndexes()

		self.signal_selectionChanged.emit(self, selected)
		self.signal_selectionChanged_INDEXES.emit(self, selectedIndexes)

	def _emit_AFTER_selectionChanged(self):
		self.__debug('')
		selected = self.getSelected()
		selectedIndexes = self.getSelectedIndexes()

		self.signal_afterSelectionChanged.emit(self, selected)
		self.signal_afterSelectionChanged_INDEXES.emit(self, selectedIndexes)

	def _emit_ALL_selectionChanged(self):
		self.__debug('')
		selected = self.getSelected()
		selectedIndexes = self.getSelectedIndexes()

		self.signal_selectionChanged.emit(self, selected)
		self.signal_selectionChanged_INDEXES.emit(self, selectedIndexes)
		selected = self.getSelected()
		selectedIndexes = self.getSelectedIndexes()

		self.signal_afterSelectionChanged.emit(self, selected)
		self.signal_afterSelectionChanged_INDEXES.emit(self, selectedIndexes)

	def __getRows(): pass

	def getIndexes(self):
		indexes = []
		for row in range(self.model().rowCount()):
			index = self.model().index(row, 1)
			indexes.append(index)
		return indexes

	def getItems(self):
		return [r.internalPointer() for r in self.getIndexes()]

	TIMER_GET_SELECTED_count = 0
##	def getItemData(self):
##		indexes = self.getIndexes()
##		rows = []
##		for index in indexes:
##			item = index.internalPointer()
##			#colnum = currentIndex.column()
##			# this fails if grouping, i think
##			#columnConfig = item.itemData[colnum]._column
##			# jammen faen da
##			# item.columnConfig(index)
##
##			rows.append(sdict(
####				item =      item,
####				row =      item,
####				treeItemx = item,
####				#index =    index,
####				#currentIndex = currentIndex,
##				rownum =   index.row(),
##				colnum =   colnum,
##				rowdata =  item.itemData,
##				sourcedata = {},
##				columnConfig = columnConfig,
##				celldata = item.itemData[colnum]
##			))
##			if not item.isGroupingRow:
##				rows[-1]['sourcedata'] = item.itemData[0]._rowSourceData
##			self.__debug('%i rows'%len(rows))
##		self.TIMER_GET_SELECTED += (time.time()-tm)
##		self.TIMER_GET_SELECTED_count += 1
##		print self.TIMER_GET_SELECTED_count, self.TIMER_GET_SELECTED
##
##		return rows
##
##
##		return [r.internalPointer() for r in self.getIndexes()]

	def getRows(self, indexes=True):
		#prinxt 'getRows has been decrepated'
		if indexes:
			return self.getIndexes()
		return self.getRowData()


	def getVisibleRows(self):
		'''Returns QModelIndexes for currenty visible rows'''

		# use first visible column, or we won't be able to get the visualRect
		colNum = self.columns().getVisible()[0]['num']
		for rowNum in range(self.model().rowCount()):
			index = self.model().index(rowNum, colNum)
			visualRect = self.visualRect(index)
			visible = []

			if visualRect.y() >= 0: # y is below 0 if it's above visible area
				# check if row is inside
				if visualRect.y() > self.viewport().height():
					break
				visible.append(index)
##				prinxt rowNum, colNum, visualRect, self.viewport().height(), self.height(), self.rect(),
##				if index.isValid():
##					prinxt index.internalPointer().get('code')['value']
##				else:
##					pass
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
			colnum = currentIndex.column()
			# this fails if grouping, i think
			columnConfig = item.itemData[colnum]._column
			# jammen faen da
			# item.columnConfig(index)

			rows.append(sdict(
				item =      item,
				row =      item,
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
			if not item.isGroupingRow:
				rows[-1]['sourcedata'] = item.itemData[0]._rowSourceData
			self.__debug('getSelected %i rows'%len(rows))

		self.TIMER_GET_SELECTED += (time.time()-tm)
		self.TIMER_GET_SELECTED_count += 1
		#print self.TIMER_GET_SELECTED_count, self.TIMER_GET_SELECTED

		return rows


	def getSelectedIndexes(self): # rename
		self.__debug('')
		return self.selectionModel().selectedRows()


	def getSelectedItems(self): # rename
		self.__debug('')
		return [index.internalPointer() for index in self.selectionModel().selectedRows()]


	def contextMenu(self, position):
		'''Builds the right click menu for the view.'''
		self.__debug('')

		# -----------------------------------------------------
		def emit_signal(signal, *args):
			name = str(signal).split(' ')[2]
			try:
				self.__signal(u'emit %s(*%s)' % (name, args))
			except:
				self.__signal(u'emit %s(...)' % name)

			signal.emit(*args)
		# -----------------------------------------------------

		selected = self.getSelected()
		if not selected:
			return
		first = selected[0]

		if first.treeItemx.isGroupingRow:
			# Show default qGrid menu on grouping rows.
			# isGroupingRow is set by model on each TreeItem
			menu = self._setupViewContextMenu(self, '')

		elif first.columnConfig.cellContextMenu:
			# Clicked column has a custom contextmenu. This is set in the column config
			if QCONFIG.debug['reload_menu'] \
			   and first.columnConfig.__module__ == 'qshot.entities.task.page.task_cell':
				import qshot.entities.task.page.task_cell as cell
				import qshot.entities.task.page.task_menu as task_menu

				code = first.columnConfig.code
				show_task_history = False
				if code=='status':
					class_ = task_menu.TaskStatusMenu
				elif code=='usernames':
					class_ = task_menu.TaskUserMenu
				else:
					class_ = task_menu.TaskSummaryMenu
					show_task_history = True

				menu = class_(self, position, selected,
				              columnConfig = first.columnConfig,
				              show_task_history = show_task_history)
			else:
				if QCONFIG.IS_DEV:
					menu = first.columnConfig.cellContextMenu(self, position,
					                        selected, columnConfig=first.columnConfig)
				else:
					try:
						menu = first.columnConfig.cellContextMenu(self, position,
					                        selected, columnConfig=first.columnConfig)
					except TypeError:
						menu = first.columnConfig.cellContextMenu(self)


		elif self.classes.get('GridContextMenuX'):
			# Entity type has custom menu class. Note that this is overridden by
			# the cell specific option above (first.columnConfig.cellContextMenu)
			# TODO: clean this up a lot better later
			#if QCONFIG.debug['reload_menu']
			if QCONFIG.debug['reload_menu']:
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
				menu = module.ViewContextMenu(self, position)
			else:
				menu = self.classes['GridContextMenuX'](self, position)

		if not position:
			globalPosition = QtGui.QCursor.pos()
		else:
			globalPosition = self.viewport().mapToGlobal(position)

		self.emit_signal(self.showingContextMenu, menu)

		if hasattr(menu, 'signal_command'):
			menu.signal_command.connect(self.signal_command)

		menu.exec_(globalPosition)


	def emit_signal(self, signal, *args):
		name = str(signal).split(' ')[2]
		try:
			self.__signal(u'emit %s(*%s)' % (name, args))
		except:
			self.__signal(u'emit %s(...)' % name)

		signal.emit(*args)

	def showPopupMessage(self, text, timeout=1000, showWhileMouseDown=False, pos=None):
		self.__debug('')
		from qshot.qt.gpl.message import PopupMessageWidget

		if not self._popupMessage:
			self._popupMessage = PopupMessageWidget(self)
		if showWhileMouseDown:
			self._popupMessage.showWhileMouseDown = True
			#timeout = 99999999
		self._popupMessage.setStyleSheet('background-color: rgb(248,203,244); color:black')
		self._popupMessage.showMessage(' '+text+' ', timeout=timeout)

		if not pos:
			pos = QtCore.QPoint((self.width()/2) - (self._popupMessage.width()/2),
			                    self.y()+10)
		self._popupMessage.updatePosition(pos)
		return self._popupMessage


	def hide_info_popup(self):
		if self._popupMessage:
			self._popupMessage.hide()


class TreeViewHeader(QtGui.QHeaderView):
	signal_clickedSection = QtCore.pyqtSignal(int, str)
	def mousePressEvent(self, event):
		if not QtGui.QApplication.keyboardModifiers() == QtCore.Qt.ControlModifier:
			super(TreeViewHeader, self).mousePressEvent(event)
		#indexAt = self.indexAt(event.pos())
		#itemAt = indexAt.internalPointer()
		#self
		logicalIndexAt = self.logicalIndexAt(event.pos())
		self.signal_clickedSection.emit(
		    logicalIndexAt,
		    self.model().headerData(logicalIndexAt, Qt.Horizontal))



class TreeView(QtGui.QTreeView, ViewBase, GroupingMixin, ResizeImage_mixin):
	signal_selectionChanged              = QtCore.pyqtSignal(object, list) # emits self.getSelected()> items/selection data
	signal_afterSelectionChanged         = QtCore.pyqtSignal(object, list)

	signal_selectionChanged_INDEXES      = QtCore.pyqtSignal(object, list)
	signal_afterSelectionChanged_INDEXES = QtCore.pyqtSignal(object, list)

	signal_command = QtCore.pyqtSignal(str, dict)

	showingContextMenu = QtCore.pyqtSignal(object)
	restoreDefaults = QtCore.pyqtSignal()

	receivedDropShit = QtCore.pyqtSignal(object, object, list)

	__logname = 'qgrid.view.TreeView'
	__debug   = qshot.loggers.register_logger(__logname).debug
	__signal  = qshot.loggers.register_logger(__logname+'.signals').debug


##	def paintEvent(self, event):
##		super(TreeView, self).paintEvent(event)
##		painter = QtGui.QPainter(self)
##		rect = self.rect()
##		x,y,w,h,l,r = rect.x(), rect.y(), rect.width(), rect.height(), \
##				rect.left(), rect.right()
##
##
##		painter.drawText(QtCore.QRect(x, y, w, h),
##			                 Qt.AlignLeft|Qt.AlignTop, 'debug_text')
##		#painter.end()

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
		         allColumnsShowFocus = True,
		         expandsOnDoubleClick = True,
		         uniformRowHeights = True,

		         gridConfig = None,

		         #acceptDrops = False
		         ):

		QtGui.QTreeView.__init__(self, parent)
		ViewBase.__init__(self, gridConfig)

		self.__debug('')
		if NO_FOCUS:
			self.setFocusPolicy(Qt.NoFocus)

		self.CONTROLLER = controller
		self.classes = classes or {}
		self.DELEGATE_WITH_EDITOR = None
		#self.is_dragging = False
##		self._drag = {
##			    'mouseDown': False,
##			    'indexAt': None,
##			    'isDragging': False
##			}

		self.setModel(model)

		self.viewConfig = locals().copy()
		del(self.viewConfig['self'])

		self._call_counter = {
			'onColumnResized': 0,
			'getThumbnailSize': 0,
			'_updateThumbnailSize': 0,
			'resizableImage': 0
		}

##		def mousePressEvent(self, event):
##			super(TreeViewHeader, self).mousePressEvent(event)
##			#indexAt = self.indexAt(event.pos())
##			#itemAt = indexAt.internalPointer()
##			#self
##			logicalIndexAt = self.logicalIndexAt(event.pos())
##			self.signal_clickedSection.emit(
##				logicalIndexAt,
##				self.model().headerData(logicalIndexAt, Qt.Horizontal))
##		#self.header()
		header = TreeViewHeader(Qt.Horizontal, self)
		header.setMovable(True)
		self.setHeader(header)
		header.signal_clickedSection.connect(self._onHeaderClicked)
		header.setStretchLastSection(True)

		self.groupBy = groupBy
		self.sortBy = sortBy

		self.underCursor = {'index': None, 'data': None}
		self.model().underCursor = {'index': None, 'data': None}
		self.currentCursor = Qt.ArrowCursor

		self._setDelegates()

		# set darker base color for view
		if dark_scheme():
			import qshot.qt.darkscheme#_dependencies.window2 as qtwindow
			colorScheme = qshot.qt.darkscheme.DarkScheme()
			colorScheme.applyViewScheme(self)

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

		self.viewport().setAttribute(QtCore.Qt.WA_Hover)
		self.viewport().setMouseTracking(True) # delegate hover?
		#self.setAttribute(Qt.WA_AlwaysShowToolTips)

		self.setStyleSheet('QTreeView{show-decoration-selected: 0}')
		self.setStyleSheet('QTreeView{outline: 0}')

		self.setStyleSheet("""
				QTreeView{
		            outline: 0;
		            show-decoration-selected: 0;
		        }
		        QTreeView:item {
		            outline: 0;
		            show-decoration-selected: 0;
		        }
		        QTreeView:item:selected {
		            outline: 0;
		            show-decoration-selected: 0;
		        }

				QToolTip {
                    background-color: rgb(245,234,178);
                    color: black;
                    white-space:pre;
                    border: black solid 1px
		        }

		        """)

		'''
		QAbstractItemView.NoEditTriggers 	No editing possible.
		QAbstractItemView.CurrentChanged 	Editing start whenever current item changes.
		QAbstractItemView.DoubleClicked 	Editing starts when an item is double clicked.
		QAbstractItemView.SelectedClicked 	Editing starts when clicking on an already selected item.
		QAbstractItemView.EditKeyPressed 	Editing starts when the platform edit key has been pressed over an item.
		QAbstractItemView.AnyKeyPressed 	Editing starts when any key is pressed over an item.
		QAbstractItemView.AllEditTriggers 	Editing starts for all above actions.
		'''
		#QtGui.QAbstractItemView.SelectedClicked) # new click on already clicked cell activates editor


	#def setSortingEnabled(self, onOff):

	def setDefaults(self):
		self.__debug('')
		kw = self.viewConfig
		#self.model().initialLoad = True # hack to avoid sort signal, fix this
		if kw['sortingEnabled']:
			model = self.model()

			model.setting_sortingEnabled = True
			self.setSortingEnabled(kw['sortingEnabled'])
			del(model.setting_sortingEnabled)

		#if kw['sortingEnabled']:
		#	self.header().setClickable(True)
		self.model().initialLoad = False

		self.setAllColumnsShowFocus(kw['allColumnsShowFocus'])
		self.setIndentation(0)

		self.setMouseTracking(True)

		#self.header().setResizeMode(self.header().ResizeToContents)
		self.setEditTriggers(QtGui.QAbstractItemView.DoubleClicked)
		#self.setEditTriggers(QtGui.QAbstractItemView.EditKeyPressed)

		self.setExpandsOnDoubleClick(kw['expandsOnDoubleClick'])
		self.setHorizontalScrollMode(QtGui.QAbstractItemView.ScrollPerPixel)
		self.setUniformRowHeights(True)
		self.setTextElideMode(Qt.ElideRight)
		self.setMidLineWidth(1)


		self.setSelectionBehavior(QtGui.QAbstractItemView.SelectRows)
		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
		self.setRootIsDecorated(False)

		# no frame
		self.setFrameShape(QtGui.QFrame.NoFrame)


	def initSlots(self):
		super(TreeView, self).initSlots()
		self.__debug('')
		# should be connected by controller?
		header = self.header()
		header.sectionResized.connect(self.onColumnResized)
		header.sectionMoved.connect(self.onColumnMoved)

		if self.viewConfig['sortingEnabled']:
			header.setSortIndicatorShown(True)
			header.setClickable(True)
			header.clicked.connect(self.sort)

		self.clicked.connect(self.onClicked)
		self.doubleClicked.connect(self.onDoubleClicked)

	def onClicked(self, index):
		'''
		The ``clicked`` signal - which calls
		this method - is emittted for every single click when the
		mouse is *released* - and *not* when drag selecting.

		or maybe

		The ``clicked`` signal - which calls
		this method - is emittted for every single click when the
		mouse is *released*, whereas ``selectionChanged`` is only called when the
		mouse is *pressed* on a new row. If the user hold down the mouse, or
		``selectionChanged`` initiates loading of data, ``onClicked`` may
		end up being called quite a bit later. Therefore, we may want to implement
		some custom mousePress/mouseReleaseEvent stuff later'''
		# some kinda bug here; only called on doubleClick

		columnConfig = index.internalPointer().cell(index)._columnConfig
		if columnConfig.get('showMenuOnSingleClick'):
			self.contextMenu(None)
			return

		if CHECKBOX_BETA:
			data = index.internalPointer().itemData[index.column()]
			if data['datatype']=='bool':
				data['value'] = not data['value']
			self.model().layoutChanged.emit()

		row, col = index.row(), index.column()
		if self.DELEGATE_WITH_EDITOR \
		   and self.DELEGATE_WITH_EDITOR[:2] != [row, col]:
			print 'onClicked ', self.DELEGATE_WITH_EDITOR[:2],  [row, col], self.DELEGATE_WITH_EDITOR[:2] == [row, col]
			#try:
			self.DELEGATE_WITH_EDITOR[2].widget.close()
##			except:
##				pass
			self.DELEGATE_WITH_EDITOR = None

##		self.underCursor['index'] = index
##		self.underCursor['data'] = dataAtPointer
##
##		if dataAtPointer:
##			# IF SINGLE CLICK
##			# VERY silly hack to have checkboxes and combos activate on FIRST mouseclick
##			# having to click three or four times to set a value is just bloody annoying
##			# todo; Also use column.delegate, but stop setting in setDelegate lalala
##			if dataAtPointer._columnConfig.datatype in ('list', 'boolFUCKYOU') \
##			   or dataAtPointer._columnConfig.singleClick:
##				self.setEditTriggers(QtGui.QAbstractItemView.AllEditTriggers)
##			else:
##				self.setEditTriggers(QtGui.QAbstr



	def keyReleaseEvent(self, event):
		super(TreeView, self).keyReleaseEvent(event)
		self.setEditTriggers(QtGui.QAbstractItemView.DoubleClicked)

	def onDoubleClicked(self, index):
		# show contextMenu if required
		columnConfig = index.internalPointer().cell(index)._columnConfig
		if columnConfig.get('showMenuOnDoubleClick'):
			self.contextMenu(None)

	def _onHeaderClicked(self, col, text):
		print 'header clicked', col,  QtGui.QApplication.keyboardModifiers(), QtGui.QApplication.keyboardModifiers() == QtCore.Qt.ControlModifier

		if QtGui.QApplication.keyboardModifiers() == QtCore.Qt.ControlModifier:
			code = self.columns().get(col).code
			if self.gridConfig['delegates']['verticalHighlight']==code:
				self.gridConfig['delegates']['verticalHighlight'] = None
			else:
				self.gridConfig['delegates']['verticalHighlight'] = code
			self.model().layoutChanged.emit()


			#delegateConfig = self.delegates[columnConfig.code]

			#self.delegates.values()[0].delegateConfig['verticalHighlight'] = columnConfig.code



	def clearSelection(self, blockSignals=False):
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

			elif col['datatype']=='link':
				delegate = delegates.LinkItemDelegate(**args)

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
		self.setDelegateHover(False)


	def keyPressEvent(self, event):
		'''Overrides QtreeView.keyPressEvent'''
		self.__debug('')
		#(event.type()==QEvent.KeyPress) and (event.key()==Qt.Key_Tab):
		keyPress = QtCore.QEvent.KeyPress
		if event.modifiers():# == Qt.ControlModifier:
			if event.type() == keyPress:
				if event.key() == Qt.Key_A:
					self.selectAll()
				elif event.key() == Qt.Key_Alt:
					self.setEditTriggers(QtGui.QAbstractItemView.AllEditTriggers)

			#self.setEditTriggers(QtGui.QAbstractItemView.AllEditTriggers)
			##				else:
			##					self.setEditTriggers(QtGui.QAbstractItemView.DoubleClicked)
		elif event.type() == keyPress and event.key() == Qt.Key_Escape:
			if self.hasFocus():
				self.clearSelection()
		super(TreeView, self).keyPressEvent(event)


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
			#sortBy = [i for c in self.columns().getColumnNames() if c==sortBy]
			#sortBy = sortBy and sortBy[0] or None]
		self.model().sort(key, 0)
		self.sortBy = key


	def sortTaskColumn(self, step, what): # if is summaryColumn
		col = self.columns().findOne('step', step)
		model = self.model()
		model.modelSortConfig['taskSort'] = what
		#model.sort(col['num'], key='task:%s/%s' % (step, what))
		#model.setting_sortIndicator = True
		self.header().setSortIndicator(col['num'], 0)
		#del(model.setting_sortIndicator)


##	def resizeEvent(self, *args):
##		''' Emit layoutChanged in order to redraw everything. Otherwise the headers
##		 that are outside the initial visible area will be painted wrong'''
##		self.__debug('')
##
##		self.model().emit(QtCore.SIGNAL("layoutChanged()"))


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

	def _setupViewContextMenu(self, parent, colname):
		if QCONFIG.debug['reload_menu']:
			reload(menus) #r

		menu = menus.ViewMenu(
	                   parent,
	                   view = self,
	                   columns = self.columns(),
	                   gridConfig = self.gridConfig,
	                   tearOff = False,
	    )
		menu.setupMenu(colname)

		def emit():
			self.__signal('')
			self.restoreDefaults.emit()

		menu.sig_restoreDefaults.connect(emit)
		menu.sig_showHideColumn.connect(self.showHideColumn)
		menu.sig_setGrouping.connect(self.setGrouping)
		menu.sig_setTaskGrouping.connect(self.setTaskGrouping)
		menu.sig_sortTaskColumn.connect(self.sortTaskColumn)
		menu.sig_setGroupingOff.connect(self.setGroupingOff)
		menu.sig_expandGroups.connect(self.expandGroups)
		menu.sig_collapseGroups.connect(self.collapseGroups)
		#menu.sig_hoverCells.connect(self.setHoverCells)

		menu.sig_setViewLayout_grid.connect(lambda: self.CONTROLLER.setViewLayout('gridView'))
		menu.sig_setViewLayout_box.connect( lambda: self.CONTROLLER.setViewLayout('boxView'))
		menu.sig_setViewLayout_card.connect(lambda: self.CONTROLLER.setViewLayout('cardView'))

		return menu


	def columns(self):
		return self.CONTROLLER.COLUMNS


	def data(self):
		return self.CONTROLLER.COLUMNS


	def showHideColumn(self, name):
		name = str(name) #sip
		#self.__debug('')
		if self.columns().isVisible(name):
			self.hideColumn(name)
		else:
			self.showColumn(name)
		self.model().layoutChanged.emit()


	def hideColumn(self, name):
		col = self.columns().hide(name)
		visibleIndex = self.header()
		self.__debug('%i - hide %s/%i (v: %i)' \
				     % (id(self), name, col['num'], self.header().visualIndex(col['num'])))
		super(TreeView, self).hideColumn(col['num'])


	def showColumn(self, name):
		self.__debug('')
		col = self.columns().show(name)
		self.__debug('%i - show %s/%s (v: %i)' \
				     % (id(self), name, col['num'], self.header().visualIndex(col['num'])))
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
			if col.get('width'):
				self.setColumnWidth(i, col['width'])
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




class ListView(QtGui.QListView, ViewBase):
	signal_selectionChanged              = QtCore.pyqtSignal(object, list)
	signal_selectionChanged_INDEXES      = QtCore.pyqtSignal(object, list)
	signal_afterSelectionChanged         = QtCore.pyqtSignal(object, list)
	signal_afterSelectionChanged_INDEXES = QtCore.pyqtSignal(object, list)
	signal_command = QtCore.pyqtSignal(str, dict)

	showingContextMenu = QtCore.pyqtSignal(object)
	receivedDropShit = QtCore.pyqtSignal(object, object, list)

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

		self.selectedRowsOnMouseDown = []
		self.classes = classes or {}

		#self.setAcceptDrops(gridConfig['acceptDrops'])
		#self.is_dragging = False
		#self.setDragEnabled(gridConfig['enableDrag'])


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
		self.setFocusPolicy(Qt.NoFocus)
		self.setDragEnabled(False)

		self.CONTROLLER = controller
		self.initSlots()

	def setThumbSize(self, size):
		self.__debug('')
		self.delegate.setDimensions(size)
		self.model().layoutChanged.emit()

	def columns(self):
		return self.CONTROLLER.COLUMNS

##	def mouseMoveEvent(self, event):
##		index = self.indexAt(event.pos())
##		if not index:
##			index = self.indexAt(self.cursor().pos())
##		internalPointer = index.internalPointer()
##		dataAtPointer = internalPointer and internalPointer.itemData[index.column()] or None
##		self.underCursor['index'] = index
##		self.underCursor['data'] = dataAtPointer
##
##		# if filmstrip
##		self.model().layoutChanged.emit()
##		ViewBase.mouseMoveEvent(self, event)


##	def mouseReleaseEvent(self, event):
##		QtGui.QListView.mouseReleaseEvent(self, event)
##		ViewBase.____mouseReleaseEvent(self)


##	def isDraggable(self, event, indexAt, itemAt):
##		altKeyDown = QtGui.QApplication.keyboardModifiers() == QtCore.Qt.AltModifier
##		middleButtonDown  = event.button() in (Qt.MiddleButton, Qt.MiddleButton)
##		if not altKeyDown \
##		   and not middleButtonDown \
##		   and not self.isInDragArea(indexAt):
##			return False
##		return self.gridConfig['enableDragXXX']


##	def dropEvent(self, event):
##		urls = event.mimeData().urls() # tests the actual presence of an url in the mimeData
##		l = []
##		for url in event.mimeData().urls(): # todo: fix unicode errors w strangely named files
##			l.append(url.toLocalFile()) # url.toEncoded()
##
##		self.received_drop.emit(l[0])

##	def dragMoveEvent(self, event):
##		prinxt 'dragMoveEvent', event.pos()
##		try:
##			return super(ListView, self).dragMoveEvent(event)
##		except Exception as err:
##			prinxt 'dragMoveEvent', err
####		if ( not self._dragDropMode ):
####			return
####
####		source = event.source()
####		if ( source != self and source.parent() == self.parent() and isinstance( source, AccordionItem ) ):
####			event.acceptProposedAction()