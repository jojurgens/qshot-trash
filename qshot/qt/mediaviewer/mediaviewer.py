from __future__ import division
from __future__ import print_function
from __future__ import unicode_literals
from future_builtins import *

import os

from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.config2.color as colorconf
import vlc
import imageviewer

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
ICONDIR = os.path.dirname(__file__) + '/mediaviewer/icons/'
PLACEHOLDER = "S:\pipeline\qshot_storage2\misc\placeholders\gallery_fileformat.jpg"

STACKLAYOUT = 1
if STACKLAYOUT:
	class ViewersStackedLayout(QtGui.QStackedWidget):
		switchedViewer = QtCore.Signal(str)
		def __init__(self, parent, imageViewer, vlcPlayer):
			super(ViewersStackedLayout, self).__init__(parent)
			self._imageViewer = imageViewer
			self._vlcPlayer = vlcPlayer
			self.addWidget(self._imageViewer)
			self.addWidget(self._vlcPlayer)
			self.currentChanged.connect(self.onChange)

		def onChange(self, tabnum):
			if tabnum==0:
				self._vlcPlayer.pause()
				self.switchedViewer.emit('image')
			else:
				self.switchedViewer.emit('movie')

		def hideEvent(self, event):
			self._vlcPlayer.pause()
			super(ViewersStackedLayout, self).hideEvent(event)
else:
	class ViewersTabWidget(QtGui.QTabWidget):
		switchedViewer = QtCore.Signal(str)
		def __init__(self, parent, imageViewer, vlcPlayer):
			super(ViewersTabWidget, self).__init__(parent)
			self._imageViewer = imageViewer
			self.vlcPlayer = vlcPlayer
			self.addTab(self._imageViewer, 'Image Viewer')
			self.addTab(self.vlcPlayer, 'Movie Player')
			self.currentChanged.connect(self.onChange)

		def onChange(self, tabnum):
			if tabnum==0:
				self.vlcPlayer.pause()
				self.switchedViewer.emit('image')
			else:
				self.switchedViewer.emit('movie')

		def hideEvent(self, event):
			self.vlcPlayer.pause()
			super(ViewersTabWidget, self).hideEvent(event)


class MediaViewer(QtGui.QWidget):
	# TODO: Each FileInfo widget has its own MediaViewer. We're reusing the
	# same MediaViewer for the Gallery - maybe we want to do that here as well?
	# Otherwise, we'll risk ending up with lot of VLC instances all over the
	# place
	closed = QtCore.Signal()
	signal_command = QtCore.Signal(str, object)
	_log = register_logger(_LOGNAME+'.MediaViewer')

	def __init__(self, parent, mediaItems, startAt=0,
	             parentWindow = None,
	             closeOnEscapePressed=False,
	             launchNewOnDoubleClick=False,
	             app=None,
	             setMedia=False):
		self._log.debug('')

		self.DICT = self.__dict__
		self.mediaItems = mediaItems
		self.app = app
		self._parentWindow = parentWindow
		self.currentImage = startAt
		self._firstShow = False
		self.closeOnEscapePressed = closeOnEscapePressed

		super(MediaViewer, self).__init__(parent)
		self.setWindowTitle(os.path.basename(self.imagePath(startAt)))

		layout = QtGui.QVBoxLayout(self)
		layout.setContentsMargins(0,0,0,0)
		layout.setSpacing(0)
		self.setLayout(layout)

		self._imageViewer = \
		    imageviewer.ImageViewer(self,
		                            pixmap = self.imagePath(startAt),
		                            name = "View 1",
		                            parentedToMainWindow=self._parentWindow is not None)
		self._imageViewer.enableHandDrag(True)
		self._imageViewer._view.wheelChange.connect(self.switchImage)

		self.toolbar = self._addToolBar()
		self.toolbar.wheelChange.connect(self.switchImage)
		layout.addWidget(self.toolbar)

		self.vlcPlayer = vlc.PlayerWidget(self, self.app)
		self.vlcPlayer.toggledFullScreen.connect(lambda x: self.toggleFullscreen())

		if STACKLAYOUT:
			self.stackedLayout = ViewersStackedLayout(self, self._imageViewer, self.vlcPlayer)
		else:
			self.stackedLayout = ViewersTabWidget(self, self._imageViewer, self.vlcPlayer)
		layout.addWidget(self.stackedLayout)
		self.stackedLayout.switchedViewer.connect(self.toolbar.switchedViewer)

		self.eventCounter = 0
		if setMedia:
			self.setMedia(startAt)

	# ------------------------------------------------------------------

	def _addToolBar(self):
		tb = ToolBar(self, self._imageViewer, self._parentWindow)
		tb.toggleFullscreen.connect(self.toggleFullscreen)
		return tb

	def _attachToMainWindow(self):
		self._log.debug('')
		self._parentWindow.centralWidget().layout().addWidget(self)
		self._showInMainWindow()

	def _restoreMainWindow(self):
		self._log.debug('')
		window = self._parentWindow
		window.setUpdatesEnabled(False)
		if window.isFullScreen():
			window.showNormal()
			window.setUpdatesEnabled(True)
			return
		window.pages.widget.show()
		window.gui.widget.show()
		self.hide()
		window.setUpdatesEnabled(True)

	def _showInMainWindow(self):
		self._log.debug('')
		self._parentWindow.pages.widget.hide()
		self._parentWindow.gui.widget.hide()
		self.show()

	def imagePath(self, num):
		img = self.mediaItems[num]
		if isinstance(img, basestring):
			return img
		self._log.debug("imagePath: '%s'" % img['path'])
		return img['path']

	def switchImage(self, direction):
		self._log.debug('switchImage(%i)' % direction)
		num = 0
		if direction==0:
			num = self.currentImage - 1
		else:
			num = self.currentImage + 1

		if num > -1 and num < len(self.mediaItems):
			##self._imageViewer.deleteLater()
			self.setMedia(num)

	def jumpTo(self, num):
		self._log.debug('jumpTo(%i)' % num)
		if num > -1 and num < len(self.mediaItems):
			self.setMedia(num)

	def addMedia(self, items, startAt=0, clear=True):
		"""Load images and movies onto the viewer.

		:param int startAt: Specifies the list index number for the item to show first.
		:param bool clear: Existing items are removed (default True)."""
		self._log.debug('addMedia (%i items, startAt: %s)' % (len(items), startAt))
		if not isinstance(items, (list, tuple)):
			items = [items]
		if clear:
			self.mediaItems = items
		else:
			self.mediaItems.extend(items)
		self.startAt = startAt
		self.jumpTo(startAt)

	def setMedia(self, num):
		# A bit messy, since this also contains code specific to GalleryViewer
		# for the time being
		# Todo: This expects all entries to be Asstfiles. Not  working all
		# that great with Note attachments
		self.currentImage = num
		self.currentEntity = self.mediaItems[num] # Gallery view only needs this
		if isinstance(self.currentEntity, basestring):
			self.currentEntity = {
			    'path': self.currentEntity
			}
		imageFormats = map(str, QtGui.QImageReader.supportedImageFormats())
		path = self.imagePath(num)
		ext = os.path.splitext(path)[-1][1:]
		self._log.info("setMedia %i: '%s'" % (num, path))
		try:
			isImSeq = self.currentEntity.get('format')=='imseq' # Gallery view only needs this
		except TypeError:
			isImSeq = False

		if ext.lower() not in imageFormats or isImSeq:
			import qshot.qt.mediaviewer.vlc as vlc
			if ext.lower() in vlc.VLC_FORMATS:
				self._log.debug('Show in Vlc')
				self.stackedLayout.setCurrentWidget(self.vlcPlayer)
				self.vlcPlayer.openFile(path)
			else:
				self._log.debug('Show Vlc placeholder')
				pix1 = QtGui.QPixmap(PLACEHOLDER)
				thumbnail = self.currentEntity['thumbnail']
				if thumbnail:
					pix2 = QtGui.QPixmap(thumbnail['thumbnail_path'])
					painter = QtGui.QPainter(pix1)
					scale = 1.5
					painter.drawPixmap(30, 30,
						               (pix2.width() * scale) +30,
						               (pix2.height() * scale) +30,
						               pix2)
					painter.end()
				self._imageViewer.pixmap = pix1
		else:
			self._log.debug('Show in ImageViewer')
			self.stackedLayout.setCurrentWidget(self._imageViewer)
			self._imageViewer.pixmap = QtGui.QPixmap(path)

		if self.currentEntity.get('entity_type')=='Assetfile':
			try:
				# Gallery view only - use signal for this
				self.toolbar.setCheckedStatusButton(self.currentEntity['status'])
			except AttributeError:
				pass

		name = os.path.basename(self.imagePath(num))
		try:
			if self.currentEntity.get('link_code'):
				name = u'%s: %s' % (self.currentEntity['link_code'], name)
		except TypeError:
			pass

		if self._parentWindow:
			self._parentWindow.setStatusTip(name)
			self._parentWindow.setWindowTitle(name)
		else:
			self.setWindowTitle(name)

	def pausePlayback(self):
		self._log.debug('Pause Vlc')
		self.vlcPlayer.pause()

	def showEvent(self, event):
		self._log.debug('')
		super(MediaViewer, self).showEvent(event)
		if not self._firstShow:
			self._imageViewer.fitToWindow(force=True)
			self._firstShow = True

	def hideEvent(self, event):
		super(MediaViewer, self).hideEvent(event)

	def toggleFullscreen(self, escape=False):
		if self._parentWindow is not None:
			if self.app.window.isFullScreen():
				self.app.window.showNormal()
			else:
				self.app.window.showFullScreen()

		elif escape and self.closeOnEscapePressed:
			self.parent().close() # hacky
			return

		if self.isFullScreen() or escape:
			self.showNormal()
			self._imageViewer.fitToWindow(True)
		else:
			self.showFullScreen()
	# ------------------------------------------------------------------


	#overriden events

##    def keyPressEvent(self, keyEvent):
##        """Overrides to enable panning while dragging.
##
##        :param QKeyEvent keyEvent: instance of |QKeyEvent|"""
##        assert isinstance(keyEvent, QtGui.QKeyEvent)
##        if keyEvent.key() == QtCore.Qt.Key_Space:
##            if (not keyEvent.isAutoRepeat() and
##                not self._imageViewer.handDragging):
##                self._imageViewer.enableHandDrag(True)
##            keyEvent.accept()
##        else:
##            keyEvent.ignore()
##            super(MediaViewer, self).keyPressEvent(keyEvent)
##
##    def keyReleaseEvent(self, keyEvent):
##        """Overrides to disable panning while dragging.
##
##        :param QKeyEvent keyEvent: instance of |QKeyEvent|"""
##        assert isinstance(keyEvent, QtGui.QKeyEvent)
##        if keyEvent.key() == QtCore.Qt.Key_Space:
##            if not keyEvent.isAutoRepeat() and self._imageViewer.handDragging:
##                self._imageViewer.enableHandDrag(False)
##            keyEvent.accept()
##        else:
##            keyEvent.ignore()
##            super(MediaViewer, self).keyReleaseEvent(keyEvent)



# ====================================================================

import qshot.qt.qthelpers as qth
class ToolBar(QtGui.QToolBar):
	wheelChange = QtCore.pyqtSignal(int)
	toggleFullscreen = QtCore.Signal()
	_returnToParentText = 'Back to Parent Window (esc)'

	def __init__(self, parent, viewer, parentWindow=None):
		super(ToolBar, self).__init__(parent)
		self.DICT = self.__dict__
		self._parentWindow = parentWindow
		self._viewer = viewer
		self._actions = {}
		self.build()

	def build(self):
		self.setMaximumHeight(30)
		if self._parentWindow:
			self._returnToParentButton()
			self.addSeparator()
		self._addNavButtons()
		self.addSeparator()
		self._addZoomButtons()

	def _addNavButtons(self):
		parent = self.parent()
		ac = self._actions
		ac['previous'] = qth.makeAction(self, 'Previous', lambda: parent.switchImage(0), ICONDIR+'previous.png', 'Select previous image (use scroll wheel to browse images quickly)')
		ac['next']     = qth.makeAction(self, 'Next', lambda: parent.switchImage(1),     ICONDIR+'next.png',     'Select next image (use scroll wheel to browse images quickly)' )

	def _addZoomButtons(self):
		viewer = self._viewer
		ac = self._actions
		ac['zoomIn']      = qth.makeAction(self, 'Zoom In',
		                                   viewer.zoomIn,  ICONDIR+'zoom_in.png',  'Zoom In - Shortcut: +, or drag image with right mouse button')
		ac['zoomOut']     = qth.makeAction(self, 'Zoom Out',
		                                   viewer.zoomOut, ICONDIR+'zoom_out.png', 'Zoom In - Shortcut: -, or drag image with right mouse button')
		ac['actualSize']  = qth.makeAction(self, 'Actual Size',
		                                   viewer.actualSize, None, 'Shortcut: A')
		ac['fitToWindow'] = qth.makeAction(self, 'Fit to Window',
		                                   lambda: viewer.fitToWindow(force=True), None, 'Shortcut: F')
		ac['fitWidth']    = qth.makeAction(self, 'Fit Width',
		                                   viewer.fitWidth, None, 'Shortcut: W')
		ac['fitHeight']   = qth.makeAction(self, 'Fit Height',
		                                   viewer.fitHeight, None, 'Shortcut: H')
		self.addSeparator()
		def jsdhsjhdjsdjh():
			self.toggleFullscreen.emit()
		ac['toggleFullscreen'] = qth.makeAction(self, 'FullScreen',
		                                        #lambda x: self.toggleFullscreen.emit(),
		                                        jsdhsjhdjsdjh,
		                                        None, 'Shortcut: Enter')

	def _returnToParentButton(self):
		"""This only makes sense when viewer is shown full size inside a parent gui"""
		butt = QtGui.QPushButton('Return to Qshot (esc) ')
		butt.setIcon(qicons.Icon(ICONDIR+'return.png').QIcon)
		butt.clicked.connect(lambda: self.parent()._restoreMainWindow())
		butt.setStyleSheet(colorconf.BUTTON_CSS['blue'])
		self.addWidget(butt)

	def wheelEvent(self, wheelEvent):
		self.wheelChange.emit((1,0)[wheelEvent.delta()>0])

	def switchedViewer(self, which):
		for name, action in self._actions.items():
			if name not in ('previous','next'):
				action.setEnabled(which=='image')



def WITH(x):
	return True

if __name__ == '__main__':
	qapp = QtGui.QApplication([])
	from qshot import Path
	from qshot.qt.launch import launch
	from _qshot_core import Application
	import qshot.gui.main_config as main_config
	app = Application(application_id=['qshot','MeidaPlayerDemo'])
	conf = main_config.Config(None, APP=app)
	app.global_config = conf

	gui = MediaViewer(parent=None,
	                  setMedia=True,
	                  app=app,
	                  mediaItems=[r"N:\kutoppen\editorial\q032.0_s028.0_render.mov",
	                              r"C:\qvisten_pipeline\qshot-dev\icons\BigBuckBunny_640.png",
	                              r"C:\qvisten_pipeline\qshot-dev\icons\launcher\launch.png"])
	app.window = gui
	app.apply_dark_scheme()
	gui.show()
	app.exec_()