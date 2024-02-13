from . import config as _qgrid_config
from . config import LOGLEVELS


class ResizeThumbnails(object):
	# Not REALLY a plugin, but gotta call it something
	def __init__(self, view):
		from  .view import TreeView
		self.view = view # type: TreeView
		self.gridConfig = view.gridConfig

	def onColumnResized(self, colnum, width, *x):
		# {x: v for x, v in self.view.getColumnWidths().items() if v not in (0, 50)}
		if LOGLEVELS['TreeView.onColumnResized']:
			self.view._log.nag2('onColumnResized')

		# todo: setting for whether grid has thumbnail or not
		imageColNum = self.resizableImage()
		if not imageColNum:
			return

		if not colnum==imageColNum['num']:
			return

##		if not self.data():
##			return

		self._updateThumbnailSize(imageColNum['num'])
		self._resizingColumns = True

	def _updateThumbnailSize(self, num=None):
		if LOGLEVELS['TreeView.thumbnail_resize']:
			self.view._log.nag('_updateThumbnailSize')

		column = None
		if num:
			column = self.columns()._getColumn(num)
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

	def getThumbnailSize(self, column, rowHeight):
		# type: (qgrid_columns.Column, int) -> int
		#if LOGLEVELS['TreeView.thumbnail_resize']:
		#	self._log.nag('getThumbnailSize')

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

	def columns(self):
		return self.view.columns()

	def columnWidth(self, num):
		return self.view.columnWidth(num)

	def data(self):
		return self.view.data()

	def model(self):
		return self.view.model()
