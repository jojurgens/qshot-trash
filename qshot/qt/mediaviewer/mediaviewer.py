from __future__ import division
from __future__ import print_function
from __future__ import unicode_literals
from __future__ import absolute_import

import sys
if sys.version_info.major==2:
	from future_builtins import *

import os
import qshot

import qshot.core.support
from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.qt.spyder.icon_manager as ima
import qshot.thumbnail
from qshot.qt.mediaviewer import vlc
from qshot.qt.mediaviewer import imageviewer

from qshot import loggers
from qshot.qsix import unicode
from qshot.qsix import basestring
from qshot.qsix import map2

ICONDIR = os.path.dirname(__file__) + '/icons/imageviewer/'
PLACEHOLDER = qshot.environment.STORAGE + '/misc/placeholders/gallery_fileformat.jpg'
DESTROY_VLC_ON_HIDE = True

_STACKLAYOUT = True

if _STACKLAYOUT:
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
	# Show ImageViewer and VLC in separate tabs. This is only for debug purposes
	class ViewersTabWidget(QtGui.QTabWidget):
		switchedViewer = QtCore.Signal(str)
		def __init__(self, parent, imageViewer, vlcPlayer):
			super(ViewersTabWidget, self).__init__(parent)
			self._imageViewer = imageViewer
			self.vlcPlayer = vlcPlayer
			self.addTab(self._imageViewer, 'Image Viewer')
			self.addTab(self.vlcPlayer, 'Movie Player')
		##	self.currentChanged.connect(self.onChange)
        ##
		##def onChange(self, tabnum):
		##	return
		##	if tabnum==0:
		##		self.vlcPlayer.pause()
		##		self.switchedViewer.emit('image')
		##	else:
		##		self.switchedViewer.emit('movie')

		def hideEvent(self, event):
			self.vlcPlayer.pause()
			super(ViewersTabWidget, self).hideEvent(event)

class MediaViewer(QtGui.QWidget):
	# TODO: Each FileInfo widget has its own MediaViewer. We're reusing the
	# same MediaViewer for the Gallery - maybe we want to do that here as well?
	closed = QtCore.Signal()
	mediaChanged = QtCore.Signal(unicode)
	_log = loggers.getLogger(__name__+'.MediaViewer')

	def __init__(self, parent, mediaItems, startAt=0,
	             parentWindow = None,
	             closeOnEscapePressed=False,
	             launchNewOnDoubleClick=False,
	             app=None,
	             setMedia=False,
	             tip = None,
	             objectname2018 = '', **kwargs):
		self._log.debug('')

		self.DICT = self.__dict__
		self.mediaItems = mediaItems

		self._parentWindow = parentWindow
		import qshot.gui.main as x
		isinstance(parentWindow, x.QshotWindow)
		self.currentImage = startAt
		self._firstShow = False
		self._attachedToMainWindow = False
		self.closeOnEscapePressed = closeOnEscapePressed

		super(MediaViewer, self).__init__(parent)

		#self.setWindowTitle(os.path.basename(self.imagePath(startAt)))
		self.setObjectName(objectname2018)
		self.app18 = qshot.connect_app2018(self, app, 'MediaViewer')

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
		self._imageViewer.toggleFullscreen.connect(self.toggleFullscreen)
		self._imageViewer._view.wheelChange.connect(self.switchImage)

		self.toolbar = self._addToolBar()
		self.buildPlayer()

		self.toolbar.wheelChange.connect(self.switchImage)
		layout.addWidget(self.toolbar)

		if _STACKLAYOUT:
			self.stackedLayout = ViewersStackedLayout(self, self._imageViewer, self.vlcPlayer)
		else:
			self.stackedLayout = ViewersTabWidget(self, self._imageViewer, self.vlcPlayer)
		layout.addWidget(self.stackedLayout)
		self.stackedLayout.switchedViewer.connect(self.toolbar.switchedViewer)

		self.eventCounter = 0
		if setMedia:
			self.setMedia(startAt)

		if tip:
			self.setStatusTip(tip)
		elif tip != '':
			self.setStatusTip('Right Click to Zoom. Scroll Wheel to change image. Press Enter for fullscreen')

	# ------------------------------------------------------------------

	def _addToolBar(self):
		tb = ToolBar(self, self._imageViewer, self._parentWindow, self.app18)
		tb.toggleFullscreen.connect(self.toggleFullscreen)
		return tb

	def buildPlayer(self):
		self.vlcPlayer = vlc.PlayerWidget(self, self.app18)
		self.vlcPlayer.toggledFullScreen.connect(lambda x: self.toggleFullscreen())
		if hasattr(self, 'stackedLayout'):
			self.stackedLayout.addWidget(self.vlcPlayer)
			self.stackedLayout.vlcPlayer = self.vlcPlayer

	def destroyPlayer(self):
		if self.vlcPlayer:
			self.vlcPlayer.stop()
			self.vlcPlayer.destroyInstance()
			self.vlcPlayer.deleteLater()
			self.vlcPlayer = None

	def _attachToMainWindow(self):
		# hack - this obviously doesnt belong here AT ALL!
		self._log.debug('')
		self._parentWindow.centralWidget().layout().addWidget(self)
		self._showInMainWindow()
		self._attachedToMainWindow = True
		self._parentWindowTitle = self._parentWindow.windowTitle()
		def setWindowTitle(path):
			self._parentWindow.setWindowTitle(os.path.basename(path))
		self.mediaChanged.connect(setWindowTitle)

	def _restoreMainWindow(self):
		self._log.debug('')
		window = self._parentWindow
		window.setUpdatesEnabled(False)
		if window.isFullScreen():
			window.showNormal()
			window.setUpdatesEnabled(True)
			return
		window.pageManager.widget.show()
		window.gui.widget.show()
		self.hide()
		window.setUpdatesEnabled(True)
		window.setWindowTitle(self._parentWindowTitle)

	def _showInMainWindow(self):
		self._log.debug('')
		self._parentWindow.pageManager.widget.hide()
		self._parentWindow.gui.widget.hide()
		self.show()

	def imagePath(self, num):
		if not self.mediaItems:
			return ''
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
		if qshot._PY3:
			imageFormats = [
			    x.data().decode('utf-8')
			    for x in QtGui.QImageReader.supportedImageFormats()
			]
		else:
			imageFormats = map2(str, QtGui.QImageReader.supportedImageFormats())

		path = self.imagePath(num)
		ext = os.path.splitext(path)[-1][1:]
		self._log.info("setMedia %i: '%s'" % (num, path))
		try:
			isImSeq = self.currentEntity.get('format')=='imseq' # Gallery view only needs this
		except TypeError:
			isImSeq = False

		if self.currentEntity.get('entity_type')=='Assetfile':
			try:
				# Gallery view only - use signal for this
				self.toolbar.setCheckedStatusButton(self.currentEntity['status'])
			except AttributeError:
				pass

		self.setWindowTitle(os.path.basename(self.imagePath(num)))
		self.mediaChanged.emit(path)

		if ext.lower() not in imageFormats or isImSeq:
			# Handle formats the ImageViewer can't display
			import qshot.qt.mediaviewer.vlc as vlc
			if ext.lower() in vlc.VLC_FORMATS:
				# Show movie in Vlc widget
				self._log.debug('Show in Vlc')
				if not self.vlcPlayer:
					self.buildPlayer()
				self.stackedLayout.setCurrentWidget(self.vlcPlayer)
				self.vlcPlayer.openFile(path)
				return
			else:
				# Unsupported fornat. Show the entity's thumbnail overlayed
				# on the default placeholder image
				self._log.debug('Show image placeholder')
				pix1 = QtGui.QPixmap(PLACEHOLDER)
				thumbnail = qshot.thumbnail.extract_thumbnail(self.currentEntity)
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
			self._imageViewer.pixmap = QtGui.QPixmap(path)

		self.stackedLayout.setCurrentWidget(self._imageViewer)
		if self.vlcPlayer and DESTROY_VLC_ON_HIDE:
			self.destroyPlayer()

	def pausePlayback(self):
		self._log.debug('Pause Vlc')
		if self.vlcPlayer:
			self.vlcPlayer.pause()

	def showEvent(self, event):
		self._log.debug('')
		super(MediaViewer, self).showEvent(event)
		if not self._firstShow:
			self._imageViewer.fitToWindow(force=True)
			self._firstShow = True

	def hideEvent(self, event):
		# FixMe: Don't hide window when it is fullscreen - only restore
		super(MediaViewer, self).hideEvent(event)

	def _fullscreenWindow(self, *x):
		if 'GalleryWindow' in str(self.parent()):
			return self.parent()
		elif self._parentWindow is not None:
			return self.app.window
		else:
			return self


	def toggleFullscreen(self, escape=False):
		# Ugly bugfix
		window = self._fullscreenWindow()

		if window.isFullScreen() or getattr(window, '_isFullScreen', False):
			window.showNormal()
			window._isFullScreen = False
		else:
			window.showFullScreen()
			window._isFullScreen = True

##		if self._parentWindow is not None:
##			if self.app.window.isFullScreen():
##				self.app.window.showNormal()
##			else:
##				self.app.window.showFullScreen()
##		elif escape and self.closeOnEscapePressed:
##			self.parent().close() # hacky
##			return
##
##		if self.isFullScreen() or escape:
##			self.showNormal()
##			self._imageViewer.fitToWindow(True)
##		else:
##			self.showFullScreen()

	def keyPressEvent(self, keyEvent):
		if keyEvent.key()==Qt.Key_Escape:
			window =  self._fullscreenWindow()
			if window.isFullScreen() or getattr(window, '_isFullScreen', False):
				self.toggleFullscreen()
				return
		elif keyEvent.key() in (Qt.Key_Return, Qt.Key_Enter):
			self.toggleFullscreen()
		super(MediaViewer, self).keyPressEvent(keyEvent)
		# 739b28614d87aeab09073cec054abde115eb4ac8
		# Removed overrides to enable panning while holding down spacebar.
		# Not currently needed, but maybe if we'll implement drawing.

	def _debug_info(self):
		errlog = {'#mediaItems': self.mediaItems,
	              '#currentImage': self.currentImage}
		return errlog

import qshot.qt.qthelpers as qth
class ToolBar(QtGui.QToolBar):
	wheelChange = QtCore.pyqtSignal(int)
	toggleFullscreen = QtCore.Signal()
	_returnToParentText = 'Back to Parent Window (esc)'

	def __init__(self, parent, viewer, parentWindow=None,
	             app=None, separateWindow=False):
		super(ToolBar, self).__init__(parent)
		self.DICT = self.__dict__
		self._parentWindow = parentWindow
		self._viewer = viewer
		self._actions = {}
		self.build(separateWindow)

	def build(self, separateWindow=False):
		self.setMaximumHeight(30)
		self._addNavButtons()
		self.addSeparator()
		self._addZoomButtons()

	def _addNavButtons(self):
		parent = self.parent()
		ac = self._actions
		ac['previous'] = qth.makeAction(self, 'Previous', lambda: parent.switchImage(0),
		                                ICONDIR+'previous.png',
		                                'Select previous image (use scroll wheel to browse images quickly)',
		                                shortcut='left')
		ac['next']     = qth.makeAction(self, 'Next', lambda: parent.switchImage(1),
		                                ICONDIR+'next.png',
		                                'Select next image (use scroll wheel to browse images quickly)',
		                                shortcut='right')

	def _addZoomButtons(self):
		viewer = self._viewer
		ac = self._actions
		ac['zoomIn']      = qth.makeAction(self, 'Zoom In',
		                                   viewer.zoomIn,  ICONDIR+'zoom_in.png',
		                                   'Zoom In - Shortcut: +, or drag image with right mouse button')
		ac['zoomOut']     = qth.makeAction(self, 'Zoom Out',
		                                   viewer.zoomOut, ICONDIR+'zoom_out.png',
		                                   'Zoom In - Shortcut: -, or drag image with right mouse button')
		ac['actualSize']  = qth.makeAction(self, '1:1',
		                                   viewer.actualSize, None,
		                                   'Shortcut: A')
		ac['fitToWindow'] = qth.makeAction(self, 'Fit',
		                                   lambda: viewer.fitToWindow(force=True), None, 'Shortcut: F')
		ac['fitWidth']    = qth.makeAction(self, 'Width', viewer.fitWidth,
		                                   ima.icon2('fa.arrows-v'),
		                                   'Shortcut: W')
		ac['fitHeight']   = qth.makeAction(self, 'Height', viewer.fitHeight,
		                                   ima.icon2('fa.arrows-h'),
		                                   'Shortcut: H')
		self.addSeparator()
		def jsdhsjhdjsdjh():
			self.toggleFullscreen.emit()
		ac['toggleFullscreen'] = qth.makeAction(self, 'FullScreen',
		                                        lambda x: self.toggleFullscreen.emit(),
		                                        qicons.actions.fullscreen.QIcon,
		                                        'Shortcut: Enter')
		ac['help'] = qth.makeAction(self, 'Help', self.showHelp,
		                            qicons.icons.questionmark)


	# 3.0 version
	#def _returnToParentButton(self):
	#	"""This only makes sense when viewer is shown full size inside a parent gui"""
	#	butt = QtGui.QPushButton('Return to Qshot (esc) ')
	#	butt.setIcon(qicons.Icon(ICONDIR+'return.png').QIcon)
	#	butt.clcked.connect(lambda: self.parent()._restoreMainWindow())
	#	butt.setStyleSheet(qtstyle.STYLESHEET.BUTTON_CSS['blue'])
	#	self.addWidget(butt)

	def wheelEvent(self, wheelEvent):
		self.wheelChange.emit((1,0)[wheelEvent.delta()>0])

	def switchedViewer(self, which):
		for name, action in self._actions.items():
			if name not in ('previous','next'):
				action.setEnabled(which=='image')

	def showHelp(self):
##		text = """
##<table>
##   <tr> <td> A </td><td>Show actual size></table>
##<table>"""
		text = """
Show 1:1 (actual size) - <b>A</b><br>
Fit to window - <b>F</b><br>
Fit width - <b>W</b><br>
Fit height - <b>H</b><br>
Zoom in - <b>Plus key</b>, or right click and drag<br>
Zoom Out - <b>Minus key</b>, or right click and drag<br>
Fullscreen - <b>Enter</b> (press Escape to restore window)<br>
Open in default application - <b>V</b><br>
Open in Rv - <b>R</b>
"""
		QtGui.QMessageBox.information(self, "Hotkeys", text,
		                              QtGui.QMessageBox.Ok)



def WITH(x):
	return True

if __name__ == '__main__':
	from qshot.qt.launch import launch
	#qapp = QtGui.QApplication([])
	from qshot import Path
	from qshot.core import DemoApplication
	import qshot.gui.main_config as main_config

	app = DemoApplication(id_2018=('Qshot','MediaViewerTest-%s' % qshot.__id2__))

	conf = main_config.GuiConfig(None, app=app)
	app.global_config = conf

	items = Path(
	    r'\\storage01\feature\kardemommeby\feature\movies\shots\comp\q012.0\dnxhd'
	    ).files(['*.mov'])

	qapp, widget = launch(
	    MediaViewer,
	    setMedia = True,
	    app = app,
	    mediaItems = items,
	    exec_ = False,
	    return_qapp = True,
	    size = (1280, 720)
	)
	sys.exit(qapp.exec_())