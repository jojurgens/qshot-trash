from __future__ import print_function
from __future__ import division
from qshot.qsix import unicode, basestring, map2, cPickle
import datetime as dt

import os
import pprint


import qshot
from qshot import Path
from qshot.qt.QtGui import QColor
import qshot.qt.style.colors
from qshot import icons2 as qicons
import qshot.entities.note as note_init
from qshot.lib import helpers as h
from qshot import loggers
from qshot.qt import QtGui, QtCore, qthelpers as qth, Qt
import qshot.qt.qtwidgets2 as qtw
import qshot.sql.helpers as sqh

_COLORS = qshot.qt.style.colors.accordion

from qshot import loggers
_NOTES_LOGNAME = note_init._getLogName(__file__)


DELETE_ATTACHMENT_BUTTON = True
REMOVE_ANNOTATION = True
DRAW_DARK_SQUARE = True

class DroppableFrame(QtGui.QFrame):
	receivedDrop = QtCore.Signal(str)
	requestResize = QtCore.Signal()
	pasteImage = QtCore.Signal()

	_highlightWhenDragging = True

	_log = loggers.getLogger(_NOTES_LOGNAME+'.DroppableFrame')
	_nag = _log.nag if note_init.LOTSALOG else lambda *x: x

	def __init__(self, parent=None):
		super(DroppableFrame, self).__init__(parent)
		if self._highlightWhenDragging:
			self.setStyleSheet('DroppableFrame{border: 1px solid transparent}')

	def focusInEvent(self, e):
		self.setStyleSheet('DroppableFrame{border: 1px solid magenta}')
		super(DroppableFrame, self).focusInEvent(e)

	def focusOutEvent(self, e):
		self._nag('')
		self.showDragHighlight(False)
		super(DroppableFrame, self).focusInEvent(e)

	def dragEnterEvent(self, e):
		self._nag('')
		mime = e.mimeData()
		if str(mime.data('entity_type'))=='Version':
			e.ignore()
		elif mime.hasFormat('application/qgrid_dragdrop'):
			self.showDragHighlight(False)
			e.accept()
		elif mime.hasUrls():
			url = mime.urls()[0].toLocalFile().lower()
			#if url.split('.')[-1] in DROP_FILETYPES:
			self.showDragHighlight(True)
			e.accept()
		super(self.__class__, self).dragEnterEvent(e)

	def showDragHighlight(self, state):
		if self._highlightWhenDragging:
			if state:
				self.setStyleSheet('DroppableFrame{border: 1px solid rgb(183, 197, 223);}')
			else:
				self.setStyleSheet('DroppableFrame{border: 1px solid transparent}')
			self.repaint()

	def dragLeaveEvent(self, e):
		self._nag('')
		e.accept()
		self.showDragHighlight(False)
		super(self.__class__, self).dragLeaveEvent(e)

	def dropEvent(self, e):
		mime = e.mimeData()
		if mime.hasUrls():
			urls = map2(unicode, [url.toLocalFile() for url in e.mimeData().urls()])
			for url in urls:
				self.showDragHighlight(False)
				QtGui.QApplication.processEvents()
				self._log.debug('Received drop: %s' % url)
				self.receivedDrop.emit(url)
		elif mime.hasFormat('application/qgrid_dragdrop'):
			sourcedata = cPickle.loads(mime.data('application/qgrid_dragdrop').data())
			#print(pprint.pformat(sourcedata))
			self._log.info('DROPEVENT application/qgrid_dragdrop')
			e.ignore()
		super(self.__class__, self).dropEvent(e)

	def resizeEvent(self, event):
		super(DroppableFrame, self).resizeEvent(event)
		self.requestResize.emit()


class _ThumbnailMenu(QtGui.QMenu):
	_log = loggers.getLogger(_NOTES_LOGNAME+'.ThumbnailMenu')

	def __init__(self, parent):
		super(_ThumbnailMenu, self).__init__(parent)
		from qshot import Path
		self._log.nag('')

		qth.makeAction(self, 'Annotate Image',
		               lambda *x: parent.show_scribble_window(),
		               (os.path.dirname(__file__)+'/ui/icons/Paintbrush.png'))

		qth.makeAction(self, 'Delete Attachment',
	                   lambda *x: parent._deleteAttachment(),
	                   qicons.actions.trash_blue)

		if len(parent.ALL_ATTACHMENTS) > 1:
			qth.makeAction(self, 'Remove Annotations',
			               lambda *x: parent._removeAnnotation(),
			               qicons.actions.undo_blue_16)

		thm = self.parent().THUMBNAIL[-1]

		qth.makeAction(self, 'Show Attachment (original)',
		               lambda *x: self.showAttachment(),
		               qicons.folder_open,
		               enabled = thm['thumbnail_origin'] and stupidPathFailFix(thm['thumbnail_origin']).exists())

		qth.makeAction(self, 'Show Attachments (cached)',
		               lambda *x: self.showAttachment(False),
		               qicons.folder_open,
		               enabled = thm['thumbnail_source'] and stupidPathFailFix(thm['thumbnail_source']).exists())

	def showAttachment(self, original=True):
		self._log.debug('')
		thm = self.parent().THUMBNAIL[0]
		orig, cache = (
			stupidPathFailFix(thm['thumbnail_origin']),
			stupidPathFailFix(thm['thumbnail_source'])
		)
		if original:
			if orig.exists():
				orig.selectfile()
			else:
				if cache:
					QtGui.QMessageBox.warning(
						self, 'File not found',
						"Could not find %s. Showing QShot's cached copy o the file" % orig
					)
					cache.selectfile()
				else:
					QtGui.QMessageBox.warning(
						self, 'File not found',
						"Could not find %s" % orig
					)
		else:
			cache.selectfile()

def stupidPathFailFix(path):
	path = Path(path).fslash
	if path[0] == '/' and path[1] != '/':
		return Path('/' + path)
	return path


class ThumbnailButton(QtGui.QPushButton):
	thumbnailButtonSignal = QtCore.Signal(str, dict)

	_log = loggers.getLogger(_NOTES_LOGNAME+'.ThumbnailButton')
	_nag = _log.nag if note_init.LOTSALOG else lambda *x: x
	_nag2 = _log.nag if note_init.LOTSALOG else lambda *x: x

	def __init__(self, parent):
		super(ThumbnailButton, self).__init__(parent)
		self._nag('')
		self.DICT = self.__dict__
		self.PIXMAP = None
		self.THUMBNAIL = None
		self.mouseIsOver = False
		#self.menu = _ThumbnailMenu(self)
		#self.setMenu

		self._icons = {
		    'brush': QtGui.QPixmap(qshot.ROOT+r'\entities\note\ui\icons\Paintbrush.png'),
		    'trash': qicons.actions.trash_blue.QPixmap,
		    'revert':  qicons.actions.undo_blue_16.QPixmap
		}
		self._dimensions = {
		    'thumbnail': (0, 0),
		    'pixmap':  (0, 0),
		    'button': (0, 0),
		    'result':  (0, 0),
		}

	def contextMenuEvent(self, event):
		self._nag('')
		self.menu = _ThumbnailMenu(self)
		self.menu.exec_(event.globalPos())

##		self.contextMenu = QtGui.QMenu(self)
##		x = qth.makeAction(self.contextMenu, 'sjsjsjs')
##		self.contextMenu.addAction(x)
##		self.setMenu(self.contextMenu)


	def setThumbnail(self, attachment, all_attachments):
		self._nag('')
		#print(i, Path(attached[-1]['thumbnail_path']).exists(),
		#      str(button).split(' ')[-1][:-1], attached[-1]['thumbnail_path'])
		pixmap = QtGui.QPixmap(attachment[-1]['thumbnail_path'])
		self.THUMBNAIL = attachment
		self.PIXMAP = pixmap
		self.ALL_ATTACHMENTS = all_attachments
		self.resizeThumbnail()
		self.setToolTip(attachment)
		self.setIcon(QtGui.QIcon(self.PIXMAP))
		# Update MediaViewwer if it's torn off. Fix later
##		import qshot.qt.imageviewer as imageviewer
##		if not imageviewer.PARENT_TO_MAIN_WINDOW and self.imageViewer:
##			self.imageViewer.setImage(self.THUMBNAIL[-1]['thumbnail_path'])
##
##	def setIcon(self, pixmap):
##		self._log.debug('')
##		super(ThumbnailButton, self).setIcon(pixmap)
	"""

	def setIcon(self, pixmap):
		self._log.debug('')
		super(ThumbnailButton, self).setIcon(pixmap)
		import qshot.qt.imageviewer as imageviewer
		if not imageviewer.PARENT_TO_MAIN_WINDOW and self.imageViewer:
			self.imageViewer.setImage(self.THUMBNAIL[-1]['thumbnail_path'])

	"""
	def clearThumbnail(self):
		self._nag('')
		self.PIXMAP = None
		self.THUMBNAIL = None
		self.setIcon(QtGui.QIcon())

	@qshot.catch_errors
	def setToolTip(self, attached):
		self._nag('')
		if isinstance(attached, basestring):
			return super(ThumbnailButton, self).setToolTip(attached)
		import pprint
		import qshot.lib.helpers as h
		import datetime as dt
		try:
			filedate = dt.datetime.strptime(attached[0]['thumbnail_source_date'],
			                                '%Y-%m-%d %H:%M:%S')
			_prettyDate = filedate.strftime('%B %d, %Y - %H:%M')
			age = h.time_ago(filedate)
		except TypeError:
			_prettyDate = attached[0].get('thumbnail_source_date')
			age = ''

		tooltip = ('{thumbnail_origin}<br>'
		           '{_prettyDate} ({age})')\
		    .format(thumbnail_origin = attached[0]['thumbnail_origin'],
		            _prettyDate = _prettyDate,
		            age = age)
		if qshot.DEBUGMODE:
			tooltip += '<br><pre>%s #8je93</pre>' % pprint.pformat(attached[0])

		super(ThumbnailButton, self).setToolTip(tooltip)
		self.setStyleSheet('color:rgb(220,220,220)')


	def resizeThumbnail(self):
		# BUG: When resizing Note panel, only the FIRST picture box is called, so
		# the remaining boxes arent resized. Just skip this for now.
		if not getattr(self, 'PIXMAP', None):
			return

		w, h = self.PIXMAP.width(), self.PIXMAP.height()
		if (w,h) == (0,0):
			print('Image has no size', self.THUMBNAIL[0]['thumbnail_path'])
			return
		aspect = w//h
		frame_width = self.parent().width()
		max_width = frame_width - 20
		scale_factor = w / max_width # float
		max_height = h / scale_factor # float
		max_width, max_height = map2(int, (max_width, max_height))

		if max_width > 320:
			max_width = 320
		if max_height > 320:
			max_height = 320
		##if max_width < 220:
		##	max_width = 220
		##if max_height < 220:
		##	max_height = 220

		if self.width()!=max_width or self.height()!=max_height:
			self._log.nag2('resizeThumbnail: %i/%i' % (max_width, max_height))
			self.setFixedWidth(max_width)
			self.setFixedHeight(max_height)
			self.setIconSize(QtCore.QSize(max_width, max_height))
			self._dimensions = {
				'thumbnail': (w, h),
				'pixmap': (max_width, max_height),
				'button': (self.width(),self.height()),
				'result': (max_width, max_height)}
		if self.iconSize().width()!=max_width or self.iconSize().height()!=max_height:
			qshot.RAISE_HELL('iconSize')

	##	print(max_height, max_height, self.THUMBNAIL[-1]['thumbnail_path'])
	def enterEvent(self, event):
		self._nag2('')
		self.mouseIsOver = True
		return super(ThumbnailButton, self).enterEvent(event)

	def leaveEvent(self, event):
		self._nag2('')
		self.mouseIsOver = False
		return super(ThumbnailButton, self).enterEvent(event)

	def mouseMoveEvent(self, event):
		self._nag2('')
		super(ThumbnailButton, self).mouseMoveEvent(event)

	def mousePressEvent(self, event):
		"""Launch the Scribble window if mouse press is in upper right corner"""
		pos = event.pos()
		x, y = pos.x(), pos.y()
		rect = self.rect()
		w,y = rect.width(), rect.y()
		x,y,w,h = pos.x(),pos.y(), rect.width(), rect.height()
		##print('x/w: %i/%i - w-x: %i' % (x,w, (w-x)))

		if x >= w-20 and y <= 25:
			self._log.debug('showScribbleWindow')
			self.thumbnailButtonSignal.emit('show_scribble', {'attachment': self.THUMBNAIL})

		elif  x >= w-45 and x < w-30  and y <= 25:
			self._log.debug('_deleteAttachment')
			self.thumbnailButtonSignal.emit('remove_attachment', {'attachment': self.THUMBNAIL})

		elif x >= w-72 and x < w-50  and y <= 25 and len(self.THUMBNAIL) > 1:
			self._log.debug('_removeAnnotation')
			self.thumbnailButtonSignal.emit('revert_annotations', {'attachment': self.THUMBNAIL})
		else:
			self._log.debug('call onClicked')
			self.onClicked(event)

	def onClicked(self, event):
		"""Launch the ImageViewer window if mouse press is in upper right corner"""
		from qshot.entities.note.widgets.attachments import stupidPathFailFix

		if QtGui.QApplication.mouseButtons() == Qt.RightButton:
			return
		self._log.debug('')
		images, startAt = [], 0
		for i, attachment in enumerate(self.ALL_ATTACHMENTS):
			if attachment[-1] == self.THUMBNAIL:
				startAt = i
			images.append(attachment[-1])

		# Not sure about this, but seems we need to modify `images`	to make
		# compatible, since ImageViewer excepts Assetfile data
		for i, img in enumerate(images):
			img = img.copy()
			img['path'] = img['thumbnail_source']
			# stupid fucking bug
			if not Path(img['thumbnail_source']).exists():
				img['path'] = stupidPathFailFix(img['thumbnail_origin'])
			img['entity_type'] = 'atttachment_hack'
			images[i] = img
		self.thumbnailButtonSignal.emit('show_in_viewer',
		                                {'mediaItems': images, 'startAt': startAt})

##	def removeAnnotationRect(self, event, rect):
##		w,y = rect.width(), rect.y()
##		xrect = QtCore.QRect(w-72, y+2, 16, 16)
##		print(rect)
##		print(xrect)
##		print(self.cursor().pos())
##		print()
##		return xrect, xrect.contains(self.cursor().pos())

	def paintEvent(self, event):
		super(ThumbnailButton, self).paintEvent(event)

		if self.THUMBNAIL and self.mouseIsOver:
			painter = QtGui.QPainter()
			rect = self.rect()
			w, y = rect.width(), rect.y()
			painter.begin(self)

			if DRAW_DARK_SQUARE:
				# draw a dark rectangle under attachment iconButtons
				painter.setPen(QtGui.QColor(22,22,22))
				if len(self.THUMBNAIL)>1:
					painter.drawRect(w-75, 0, w, 25)
					painter.fillRect(w-75, 0, w, 25, QtGui.QColor(1,1,1, 80))
				else:
					painter.drawRect(w-50, 0, w, 25)
					painter.fillRect(w-50, 0, w, 25, QtGui.QColor(1,1,1, 80))

			painter.drawPixmap(w-20, y+5, self._icons['brush'])
			painter.drawPixmap(w-45, y+5, self._icons['trash'])
			if  len(self.THUMBNAIL) > 1:
				painter.drawPixmap(w-70, y+5, self._icons['revert'])
			##painter.drawText(self.rect(), qt.Qt.AlignLeft | qt.Qt.AlignTop, str(self._dimensions))
			painter.end()



class LinkedImageButton(QtGui.QPushButton):
	playLinkedVersion = QtCore.Signal(object)
	linkButtonSignal = QtCore.Signal(str, dict)

	_log = loggers.getLogger(_NOTES_LOGNAME+'.LinkedImageButton')

	config = {'dayLabelHeight': 30,
		      'emptySucker': 20,
		      'shotBoxHeight': 105,
		      'shotBoxSpacing': 5,
		      'shotBoxWidth': 138,
		      'shotSpacing': 15,
		      'showThumbnails': True,
		      'thumbnailHeight': 72,
	          'offsetTop': 5,
	          'offsetLeft': 7,
	          'titleTop': True}
	_offset = 7
	_height = 105

	def __init__(self, parent, app):
		super(LinkedImageButton, self).__init__(parent)
		self._log.nag('')
		self.entity = None
		self._hover = False
		self.app = qshot.connect_app2018(self, app) # APP NOT OK
		self.DICT = self.__dict__
		self._playIcon = qicons.Icon(qshot.ROOT+r'\qt\tank\playback_label\play_icon.png').QPixmap
		self._playIconInactive = qicons.Icon(qshot.ROOT+r'\qt\tank\playback_label\play_icon_inactive.png').QPixmap

		#self.setFixedWidth(140)
		self.setFixedHeight(self._height)
		self.setStyleSheet('background-color:fuchsia')
		self.setObjectName('LinkedImageButton')

		boldFont = QtGui.QFont()
		boldFont.setBold(True)
		self._painting = {
		    'rectColor': QColor(*_COLORS['headerColor']),
		    'shotNamePen': QtGui.QPen(QColor('lightBlue')),
		    'shotNameFont': boldFont,
		    'infoPen': QtGui.QPen(QColor(150,150,150)) # QtGui.QPalette.Shadow
		    }
		self._paintOptions = {
		    'title_below_thumbnail': False,
		    'shorten_shotname': True
		}

	def loadAttachment(self, version, attachments=None):
		self._log.nag('')
		self.show()
		self.entity = version
		self.attachments = attachments
	load = loadAttachment
##		self.repaint()

	def clear(self):
		self._log.nag('')
		self.hide()
		self.entity = None

##	def playCommand(self):
##		self._log.debug('')
##		import qshot.gui.main_config as main_config
##		import qshot.programs.rv.rv as rv
##		import qshot.reader2 as read2
##
##		self.config_global = main_config.Config(self)
##		self.page_type = 'Shot'
##		rd.add_latest_version_to_shots(shotlist, inject=True)
##
##		playback, playlist = rv.get_playlist_ from_shotlist(self, shotlist)
##		rv.Rv(playlist).play()

	def mousePressEvent(self, event):
		pos, iconPos = event.pos(), self._iconPositions

		if self.entity['entity_type']=='Version':
			self.linkButtonSignal.emit('play_version',
			                           {'version': self.entity})
		elif self.entity['entity_type']=='Assetfile':
			images, startAt = [], 0
			if self.attachments:
				#for i, attachment in enumerate(self.attachments):
				#	if attachment[-1] == self.THUMBNAIL:
				#		startAt = i
				#	images.append(attachment[-1])
				images = [self.attachments[0][-1]]

				# Not sure about this, but seems we need to modify `images`	to make
				# compatible, since ImageViewer excepts Assetfile data
				for i, img in enumerate(images):
					img = img.copy()
					img['path'] = img['thumbnail_source']
					img['entity_type'] = 'atttachment_hack'
					images[i] = img
			else:
				images = [self.entity]

			# This signal is never received by app for some bizarre reason
			##self.linkButtonSignal.emit('show_in_viewer',
			##                           {'mediaItems': [self.entity], 'startAt': 0})
			# just call app directly and deal with this some other sunny day
			self.app.execute_command('show_in_viewer',
			                         {'mediaItems': images, 'startAt': startAt})
		else:
			what = ''
			if iconPos['scribble'] and iconPos['scribble'].contains(pos):
				what = 'show_scribble'
			elif iconPos['trash'] and iconPos['trash'].contains(pos):
				what = 'remove_attachment'
			elif iconPos['revert'] and iconPos['revert'].contains(pos):
				what = 'revert_annotations'
			else:
				self

			self._log.debug('emit '+what)
			self.linkButtonSignal.emit(what, {'attachment': None})

	def mouseMoveEvent(self, e):
		if e.pos().x() > self.width()-100 and e.pos().y() < 30:
			self.repaint()
		super(LinkedImageButton, self).mouseMoveEvent(e)

	def enterEvent(self, event):
		super(LinkedImageButton, self).enterEvent(event)
		self._hover = True
		self.repaint()

	def leaveEvent(self, event):
		super(LinkedImageButton, self).leaveEvent(event)
		self._hover = False
		self.repaint()

	def paintEvent(self, event ):
		if not self.entity:
			return

		painter = QtGui.QPainter()
		painter.begin(self)

		rect = self.rect()
		x, y, w, h = rect.x(), rect.y(), rect.width(), rect.height()

		paintRect = QtCore.QRect(x, y, w, self._height)
		painter.fillRect(paintRect, self._painting['rectColor'])

		self._paintShotName(painter, x, y, w, h)
		pixmap = self._paintThumbnail(painter, x, y, w, h)
		self._paintVersionInfo(painter, pixmap.width())

		if self._hover:
			self._paintToolIcons(painter, x, y, w, h)
			thumbnailRect = self._thumbnailRect(pixmap, x, y, w, h)
			x = (thumbnailRect.width() // 2) - 20 + self._offset
			y = thumbnailRect.y() + (thumbnailRect.height()//2) - (self._playIcon.height() // 2)
			painter.setRenderHint(QtGui.QPainter.Antialiasing)
			if QtGui.QApplication.mouseButtons() == Qt.LeftButton:
				painter.drawPixmap(x, y, self._playIcon)
			else:
				painter.drawPixmap(x, y, self._playIconInactive)

		painter.end()

	def _paintThumbnail(self, painter, x, y, w, h):
		if self.attachments:
			thumbnail = self.attachments[0][-1]
		else:
			thumbnail = qshot.thumbnail.extract_thumbnail(self.entity)

		if thumbnail and thumbnail['thumbnail_path']:
			img = thumbnail['thumbnail_path']
			if '%' in img:
				img = img % 64
			pixmap = QtGui.QPixmap(img)
			pixmap = pixmap.scaled(pixmap.width()*2, pixmap.height()*2)\
		                   .scaled(120, 120, Qt.KeepAspectRatio, Qt.SmoothTransformation)

			thumbNailRect = self._thumbnailRect(pixmap, x, y, w, h)
			painter.drawPixmap(thumbNailRect.x(), thumbNailRect.y(), pixmap)
			return pixmap

	def _paintShotName(self, painter, x, y, w, h):
		painter.save()
		painter.setPen(self._painting['shotNamePen'])
		painter.setFont(self._painting['shotNameFont'])

		text = self.entity['code']

		# Ellide text from left, since usually that will be the shot name
		if self._hover and self._showScribbleIcon():
			w -= 80
		rect = self._shotNameRect(x, y, w, h)
		vis = self.visibleRegion().rects()[0]
		metrics = QtGui.QFontMetrics(self._painting['shotNameFont'])
		if self.attachments:
			title =  os.path.basename(self.attachments[0][0]['thumbnail_source'])
		else:
			title =  (self.entity['code'] + ' (%s)'
				      %  ('Gallery' if self.entity['entity_type']=='Assetfile'
				          else self.entity['entity_type']))
		elided  = metrics.elidedText(title, Qt.ElideLeft, vis.width())

		painter.drawText(rect,  Qt.AlignLeft | Qt.AlignTop, elided)

		rect.setY(rect.y()+20)
		painter.drawText(rect,  Qt.AlignLeft | Qt.AlignTop, str((x, y, w, h)))

		painter.restore()

	def _paintVersionInfo(self, painter, thumbnailWidth, ):
		painter.setPen(self._painting['infoPen'])
		x, y, w, ht = self._versionInfoRectNumbers(thumbnailWidth)
		if self.entity['entity_type']=='Version':
			prefix = 'Rendered '
			date = self.entity['newest']
		else:
			prefix = 'Modified '
			date = self.entity['file_modified']

		painter.drawText(x, y, w, ht,
				         Qt.AlignLeft | Qt.AlignTop,
		                 prefix+self._prettyDate(date))

		painter.drawText(x, y+18, w, ht,
				         Qt.AlignLeft | Qt.AlignTop,
				         '(%s)' % h.time_ago(date))

		if self.entity['length']:
			frames = ('1 frame' if self.entity['length'] ==1 \
		          else '%i frames' % self.entity['length'])
			painter.drawText(x, y+36, w, ht,
		                     Qt.AlignLeft | Qt.AlignTop,
		                     frames)

	def _paintToolIcons(self, painter, x, y, w, h):
		self._iconPositions = {'scribble': None, 'trash': None, 'revert': None}
		bgColor = QtGui.QColor(255,255,255,40)
		pos = self.mapFromGlobal(QtGui.QCursor.pos())
		offset = 20
		W, H = 21, 20
		if self._showScribbleIcon():
			self._iconPositions['scribble'] = QtCore.QRect(w-offset-3, y+3, W, H)
			if self._iconPositions['scribble'].contains(pos):
				painter.fillRect(self._iconPositions['scribble'], bgColor)
			painter.drawPixmap(w-offset, y+5, self._icons.paintBrush)

		if self._showDeleteAttachmentIcon():
			offset += 25
			self._iconPositions['trash'] = QtCore.QRect(w-offset-3, y+3, W, H)
			if self._iconPositions['trash'].contains(pos):
				painter.fillRect(self._iconPositions['trash'], bgColor)
			painter.drawPixmap(w-offset, y+5, self._icons.trash)

		if self._showRemoveAnnotationIcon():
			offset += 25
			self._iconPositions['revert'] = QtCore.QRect(w-offset-3, y+3, W, H)
			if self._iconPositions['revert'].contains(pos):
				painter.fillRect(self._iconPositions['revert'], bgColor)
			painter.drawPixmap(w-offset, y+5, self._icons.revert)

	def _shotNameRect(self, x, y, w, h):
		cnf = self.config
		if cnf['titleTop']:
			y += 4
		else:
			if cnf['showThumbnails']:
				y += cnf['thumbnailHeight'] + cnf['shotBoxSpacing'] * 2
			else:
				y += cnf['shotBoxSpacing']
		return QtCore.QRect(x + cnf['offsetLeft'],
		                    y + cnf['offsetTop'], w,  16)

	def _thumbnailRect(self, pixmap, x, y, w, h):
		cnf = self.config
		pixw, pixh = pixmap.width(), pixmap.height()
		if cnf['titleTop']:
			return QtCore.QRect(x + cnf['offsetLeft'],
			                    y + cnf['offsetTop'] + 25,
				                pixw, pixh)
		else:
			return QtCore.QRect(x + self._offset,
				                y + self._offset,
				                pixw, pixh)

	def _versionInfoRectNumbers(self, thumbnailWidth):
		cnf = self.config
		if cnf['titleTop']:
			return (thumbnailWidth + cnf['offsetLeft'] + 10, cnf['offsetTop'] + 25, 200, 20)
		else:
			return (thumbnailWidth + cnf['offsetLeft'] + 10, cnf['offsetTop'], 200, 20)

	def _prettyDate(self, date):
		# FixMe: This code is repeated in so many places
		ddate = date.date()
		datestring = date.strftime('%Y-%m-%d')
		timestr = date.strftime('%H.%M.%S')
		today = dt.datetime.now().date()

		time_ago = ''
		if ddate == today:
			datestring = 'Today, '+timestr
		elif ddate == today - dt.timedelta(1):
			datestring = 'Yesterday, '+timestr
		elif self.is_this_week(date):
			datestring = date.strftime('%A %d,') + timestr
		elif self._isLastWeek(date):
			datestring = date.strftime('%A %d')
		else:
			datestring = date.strftime('%B %d, %Y')
			datestring = datestring.replace(', 2017','')
		return datestring

	def is_this_week(self, day):
		return day.isocalendar()[1] == dt.date.today().isocalendar()[1]

	def _isLastWeek(self, day):
		return day.isocalendar()[1] == dt.date.today().isocalendar()[1]-1

	def _showRemoveAnnotationIcon(self):
		return False
		#return self.entity['entity_type'] != 'Version'

	def _showDeleteAttachmentIcon(self):
		return False
		#return self.entity['entity_type'] != 'Version'

	def _showScribbleIcon(self):
		return False
		#return self.entity['entity_type'] != 'Version'

	def _debug_info(self, detailed=True):
		return {'# entity': qshot._entity_hash(self.entity)}



class LinkedAssetfileButton(LinkedImageButton):
	_height = 155

	def show(self):
		# This is just for setting breakpoint
		LinkedImageButton.show(self) # super

	def _paintVersionInfo(self, painter, thumbnailWidth, ):
		painter.setPen(self._painting['infoPen'])
		x,y,w,ht = self._versionInfoRectNumbers(thumbnailWidth)
		if self.entity['entity_type']=='Version':
			qshot.RAISE_HELL('Version on AssetFile button')
			painter.drawText(x, y, w, ht,
							 Qt.AlignLeft | Qt.AlignTop,
							 self._prettyDate(self.entity['newest']))
			painter.drawText(x, y+18, w, ht,
							 Qt.AlignLeft | Qt.AlignTop,
							 '%i frames' % (self.entity['length']))
		else:
			painter.drawText(x, y, w, ht,
				         Qt.AlignLeft | Qt.AlignTop,
		                 self._prettyDate(self.entity['file_modified']))
			painter.drawText(x, y+18, w, ht,
							 Qt.AlignLeft | Qt.AlignTop,
							 '(added by %s, %s)' % (self.entity['created_by_str'],
													self._prettyDate(self.entity['created_at'])))

class LinkedVersionButton(LinkedImageButton):
	_height = 100

	def show(self):
		# This is just for setting breakpoint
		LinkedImageButton.show(self) # super

	def _paintVersionInfo(self, painter, thumbnailWidth, ):
		painter.setPen(self._painting['infoPen'])
		x,y,w,ht = self._versionInfoRectNumbers(thumbnailWidth)
		painter.drawText(x, y, w, ht,
						 Qt.AlignLeft | Qt.AlignTop,
						 self._prettyDate(self.entity['newest']))
		painter.drawText(x, y+18, w, ht,
						 Qt.AlignLeft | Qt.AlignTop,
						 '%i frames' % (self.entity['length']))

class AttachedFilesWidget(QtGui.QWidget):
	"""
	Widget for showing attachments below the main note area.
	This is NOT the same as the attcachment drop target widget
	"""
	openAttachedFile = QtCore.Signal(dict)
	revealAttachedFile = QtCore.Signal(dict)

	def __init__(self, parent):
		super(AttachedFilesWidget, self).__init__(parent)
		self.mainLayout = QtGui.QVBoxLayout(self)
		self.setLayout(self.mainLayout)
		self._labels = []
		self.setStyleSheet('')

	def setStuff(self, note):
		if note.get('attached_files'):
			files = sqh.json_decode(note['attached_files'])
		else:
			files = []

		for l in self._labels:
			l.hide()

		for i, f in enumerate(files):
			label = self.getLabel(i)
			label.setFileData(f)
			label.show()
		#for i, label in enumerate(self._labels):
		#	if i-1 > len(files):
		#		label.hide()
		#		label.setFiledata(None)

	def getLabel(self, i):
		if i > len(self._labels)-1:
			label = AttachedFileLabel(self)
			label.clicked.connect(self.openAttachedFile)
			self._labels.append(label)
			self.mainLayout.addWidget(label)
			# we need an open button, but that will have to wait
			##with qtw.HBoxLayout(margins=0) as lay:
			##	label = AttachedFileLabel(self,
			##							  clicked=self.openAttachedFile)
			##	self._labels.append(label)
			##	qtw.PushButton(self,
			##				   text='o',
			##				   maximumWidth=25,
			##				   clicked=self.revealAttachedFile)
			##self.mainLayout.addLayout(lay)
		return self._labels[i]


class AttachedFileLabel(qtw.Label):
	clicked = QtCore.Signal(dict)

	def __init__(self, parent, **kwargs):
		super(AttachedFileLabel, self).__init__(parent, **kwargs)
		self.setStyleSheet('color:lightblue; font-size:13px')
		self._fileData = None
		self.setTextInteractionFlags(Qt.TextBrowserInteraction)
		self.setOpenExternalLinks(True)
		self.setPixmap(qicons.actions.attach.QPixmap)

	def setFileData(self, fileData):
		self._fileData = fileData
		if fileData:
			self.setText('<img src=":/stuff/attach.png">'
						 '<span style="color:lightblue; font-size:13px">%s</span>'
						 % Path(fileData['source_path']).name)
			#self.setText(Path(fileData['source_path']).name)
		else:
			self.setText('')

	def mousePressEvent(self, event):
		self.clicked.emit(self._fileData)
		super(AttachedFileLabel, self).mousePressEvent(event)
		self.setStyleSheet('color:lightgreen; font-size:12px')
		self.setCursor(Qt.BusyCursor)
		QtGui.QApplication.processEvents()
		QtCore.QTimer.singleShot(
			2000, lambda: self.setCursor(Qt.ArrowCursor))
		QtCore.QTimer.singleShot(
			2000, lambda: self.setStyleSheet('color:lightblue; font-size:12px'))


