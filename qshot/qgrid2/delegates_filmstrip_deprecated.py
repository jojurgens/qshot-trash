
class FilmStripDelegate(_FilmStripMixin):
	"""
	new, crashy?
	if qshot.qt.PIXMAP_THREAD:
		def _onPixmapLoaded(self, pathTemplate, thumbOrigWidth, row, column):
			if '%' in pathTemplate:
				self._loadedPixmaps2[(pathTemplate, thumbOrigWidth)] = (pathTemplate % thumbOrigWidth)
			else:
				self._loadedPixmaps2[(pathTemplate, thumbOrigWidth)] = pathTemplate
			print Path(pathTemplate).name
			#self.parent().model().layoutChanged.emit()
			#self.parent().repaint()

			def emitDataChanged(index):
				#self.parent().model().layoutChanged.emit()
				#self.parent().repaint()
				self.parent().model().dataChanged.emit(index, index)

			index = self.parent().model().index(row, column)

			# model.layoutChanged emits may be swallowed if Qt is busy processing
			# thumbnails, so keep banging the model
			emitDataChanged(index)
			QtCore.QTimer.singleShot(250, lambda: emitDataChanged(index))
			if QtGui.QApplication.instance().mouseButtons() == Qt.LeftButton:
				QtCore.QTimer.singleShot(500, lambda: emitDataChanged(index))
				QtCore.QTimer.singleShot(1000, lambda: emitDataChanged(index))
			else:
				QtCore.QTimer.singleShot(250, lambda: emitDataChanged(index))
				QtCore.QTimer.singleShot(500, lambda: emitDataChanged(index))
				#QtCore.QTimer.singleShot(750, lambda: emitDataChanged(index))
				QtCore.QTimer.singleShot(1000, lambda: emitDataChanged(index))
				#QtCore.QTimer.singleShot(1250, lambda: emitDataChanged(index))
				QtCore.QTimer.singleShot(1500, lambda: emitDataChanged(index))
				QtCore.QTimer.singleShot(2000, lambda: emitDataChanged(index))
				QtCore.QTimer.singleShot(3000, lambda: emitDataChanged(index))
				QtCore.QTimer.singleShot(5000, lambda: emitDataChanged(index))
	"""
	def _drawDebugTooltip(self, option, cell, **kwargs):
		# show a tooltip BELOW the cell
		rect = option.rect

		text = ('row/column: %i/%i'
		        '<br>F@red>x/F  F@brown>y/F  F@green>w/F  F@blue>h/F'
		        ' = F@red>%s/F  F@brown>%s/F  F@green>%s/F  F@blue>%s/F')\
		    % (kwargs['index'].row(), kwargs['index'].column(),
		       rect.x(), rect.y(), rect.width(), rect.height())
		text = text.replace('F@', '<font color=').replace('/F', '</font>')

##		if 'thumbnailWidth' in self._delegatesSharedConfig:
##			# listView only
##			text += '<br>thumbnailWidth/rowHeight): %i/%i' \
##				   % (self._delegatesSharedConfig['thumbnailWidth'],
##				   self.delegateConfig['minimumRowHeight'])

		r = option.rect
		text += '<table>'
		text += '<tr><td>option.rect:</td><td>%s</td></tr>' % '%s/%s %s/%s' % (r.x(),r.y(),r.width(),r.height())
		r = option.rect
		text += '<tr><td>image rect:</td><td>%s</td></tr>' % '%s/%s %s/%s' % (r.x(),r.y(),r.width(),r.height())

##		coords = option.rect.getCoords()
##		coords_widget = self.parent().mapToGlobal(
##		    QtCore.QPoint(coords[0]+rect.width()+10, coords[3]))

		if 'filmstrip' in kwargs:
			#'<br>mouseLocalX:{mouseLocalX}'
			#'<br>unitsPerFrame: {unitsPerFrame}'
			#  '<br>frames: {frames}'
			#  '<br>offset:{offset}<br>'
			# '<br>crop:{crop}<br>'

			kwargs.update(kwargs['filmstrip'])
			text += ('<tr><td>scaleFactor:</td><td>{scaleFactor}</td></tr>'
			         '<tr><td>final w/h:</td><td>  {rectWidth}/{imageHeight}</td></tr>'
			         '</table>'
			         ).format(**kwargs)
		else:
			mapToGlobal = option.rect
			text += ('<br>option.rect: %s').format(**kwargs)
			text += ('<br>mouseLocalX:{mouseLocalX}').format(**kwargs)


		mousePos = self.parent().mapToGlobal(self.parent().cursor().pos())
		cell.tooltip = text
		#QtGui.QToolTip.showText(QtCore.QPoint(1,2), text, self.parent())
		#self.parent().setToolTip(text)




class _FilmStripMixin_QT_5_crashy(_FilmStripMixin):

	if not qshot.qt.PIXMAP_THREAD:

		def __init__(self, parent, *args, **kwargs):
			super(_FilmStripMixin, self).__init__(parent, *args, **kwargs)
			self._placeholderImage = QtImageClass(PLACEHOLDER_IMAGE)

	else:

		_emitDataChanged = QtCore.Signal(QtCore.QModelIndex)

		if qshot.QT_VERSION=='PyQt5':
			# awful attempt at fixing crash in  PyQt5 5.6/5.6.2 (Python 2.7.13 |Anaconda 4.3.0)
			# when model.dataChanged() is emitted.
			# Actually none of this works, so PIXMAP_THREAD is disabled in PyQt5 altogether.
			# This makes loading a lot slower, but so be it
			_emitLotsaSignals = False
			_emitDelayedSignal = 0.1
			qt5_emit = QtCore.Signal(QtCore.QModelIndex)
		else:
			_emitLotsaSignals = True
			_emitDelayedSignal = False

		def __init__(self, parent, *args, **kwargs):
			super(_FilmStripMixin, self).__init__(parent, *args, **kwargs)
			self._loadedPixmaps2 = {}
			if qshot.qt.PIXMAP_THREAD:
				self._pixmapThread = _PixmapThread(self)
				self._pixmapThread.loadedPixmap.connect(self._onPixmapLoaded)
				self._pixmapThread.start()
				self._loadedPixmaps = self._pixmapThread.LOADED
			else:
				self._loadedPixmaps = {}

			self._placeholderImage = QtImageClass(PLACEHOLDER_IMAGE)

			if self._emitDelayedSignal:
				from qshot.qt.delayedSignalProxy import SignalProxy
				tm = ttime()
				def dataChanged(index):
					print round(ttime()-tm, 3),'delayed layoutChanged'
					self.parent().model().layoutChanged.emit()
					#print 'delayed dataChanged'
					#self.parent().model().dataChanged.emit(index, index, [Qt.DisplayRole])

					self._delayedSignalProxy = SignalProxy(self,
					                                       signal = self._emitDataChanged,
					                                       delay = self._emitDelayedSignal,
					                                       slot = dataChanged)


		if _emitLotsaSignals:
			def emitDataChanged(self, index):
				##print '_emitLotsaSignals'
				##self.parent().model().layoutChanged.emit()
				##self.parent().repaint()
				if qshot.QT_VERSION.lower()=='pyqt5':
					self.parent().model().dataChanged.emit(index, index, [Qt.DisplayRole])
				else:
					self.parent().model().dataChanged.emit(index, index)

		def _onPixmapLoaded(self, pathTemplate, thumbOrigWidth, row, column):
			if '%' in pathTemplate:
				self._loadedPixmaps2[(pathTemplate, thumbOrigWidth)] = (pathTemplate % thumbOrigWidth)
			else:
				self._loadedPixmaps2[(pathTemplate, thumbOrigWidth)] = pathTemplate
			#print Path(pathTemplate).name

			index = self.parent().model().index(row, column)
			if self._emitDelayedSignal:
				self._emitDataChanged.emit(index)
			elif self._emitLotsaSignals:
				index = self.parent().model().index(row, column)

				# model.layoutChanged emits may be swallowed if Qt is busy processing
				# thumbnails, so keep banging the model
				emit = self.emitDataChanged
				emit(index)
				QtCore.QTimer.singleShot(250, lambda: emit(index))
				if QtGui.QApplication.instance().mouseButtons() == Qt.LeftButton:
					QtCore.QTimer.singleShot(500, lambda: emit(index))
					QtCore.QTimer.singleShot(1000, lambda: emit(index))
				else:
					QtCore.QTimer.singleShot(250, lambda: emit(index))
					QtCore.QTimer.singleShot(500, lambda: emit(index))
					#QtCore.QTimer.singleShot(750, lambda: emit(index))
					QtCore.QTimer.singleShot(1000, lambda: emit(index))
					#QtCore.QTimer.singleShot(1250, lambda: emit(index))
					QtCore.QTimer.singleShot(1500, lambda: emit(index))
					QtCore.QTimer.singleShot(2000, lambda: emit(index))
					QtCore.QTimer.singleShot(3000, lambda: emit(index))
					QtCore.QTimer.singleShot(5000, lambda: emit(index))
			else:
				self.qt5_emit.emit(index)