#! /usr/bin/python

#
# Qt example for VLC Python bindings
# Copyright (C) 2009-2010 the VideoLAN team
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, write to the Free Software
# Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston MA 02110-1301, USA.
#
from __future__ import division
import sys
import os.path
import vlc
import qshot
import qshot.icons2 as qicons
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.QtCore import Qt, QTimer
from qshot.qt.QtGui import QPalette, QColor
from qshot.qt.QtGui import QMainWindow, QWidget, QFrame, QSlider, QHBoxLayout, QPushButton, \
     QVBoxLayout, QAction, QFileDialog, QApplication


# https://wiki.videolan.org/VLC_command-line_help/
# https://www.olivieraubert.net/vlc/python-ctypes/doc/vlc.MediaPlayer-class.html


# FixMe: --qt-system-tray=0
class PlayerWidget(QtGui.QWidget):
	"""A simple Media Player using VLC and Qt
	"""
	toggledFullScreen = QtCore.Signal(bool)

	def __init__(self, parent=None, app=None):
		super(PlayerWidget, self).__init__(parent)
		self.DICT = self.__dict__
		self.app = app
		self.setWindowTitle("Media Player")
		# creating a basic vlc instance
		self.instance = vlc.Instance(['vlc',
                                      '--plugin-path='+vlc.plugin_path,
                                      '--input-repeat=999999'])

		# Create an empty vlc media player
		self.mediaPlayer = self.instance.media_player_new()
		self._deferredMovie = None
##		self.mediaPlayer.video_set_mouse_input(False)

##      eventManager = self.mediaPlayer.event_manager()
##      def cb(*x):
##          print x
##      eventManager.event_attach(vlc.EventType.MediaListPlayerNextItemSet, cb)
##
##      self.mediaPlayer.set_fullscreen(True)
##      self.mediaPlayer.video_set_key_input(True)
		isinstance(self.mediaPlayer, vlc.MediaPlayer)
		self.setMouseTracking(True)
		self.build()
		self.setIcons()
		self.isPaused = False
		settings = self.settings()
		if 'volume' in settings:
			self.gui.volumeSlider.setValue(settings['volume'])

	def settings(self):
		return self.app.global_config.mediaviewer

	def build(self):
		"""Set up the user interface, signals & slots
		"""
		import qshot.qt.mediaviewer.vlc.player_ui as ui
		self.gui = ui.Ui_Form()
		self.gui.setupUi(self)
		if not isinstance(self, PlayerWithFilmstrip) and hasattr(self.gui, 'filmStripWidget'):
			self.gui.filmStripWidget.hide()

		# In this widget, the video will be drawn
		"""if sys.platform == "darwin": # for MacOS
            from qshot.qt.QtWidgets import QMacCocoaViewContainer
            self.gui.videoFrame = QMacCocoaViewContainer(0)
        else:
            self.gui.videoFrame = QFrame()
        """
		self.gui.videoFrame.mouseReleaseEvent = self.mouseReleaseEvent # bah

		self.gui.timeSlider.sliderMoved.connect(self.setPosition)
		self.gui.timeSlider.mousePressEvent = \
            lambda e: _sliderMousePress(self, self.gui.timeSlider, e)

		self.gui.playButton.clicked.connect(self.togglePlay)
		self.gui.fullScreenButton.clicked.connect(self.toggleFullScreen)
		self.gui.volumeSlider.setValue(self.mediaPlayer.audio_get_volume())

		self.settingsMenu = SettingsMenu(self, self.app)
		self.gui.settingsButton.setMenu(self.settingsMenu)

		self.timer = QTimer(self)
		self.timer.setInterval(10)
		self.timer.timeout.connect(self.updateUI)
		self.gui.volumeSlider.valueChanged.connect(self.volumeChanged)

		self.setContentsMargins(0,0,0,0)
		self.gui.verticalLayout.setContentsMargins(0,0,0,0)
##		self.mediaPlayer.audio_set_volume(0)

	def setIcons(self):
		import qshot.qt.spyder.icon_manager as ima
		self.gui.playButton.setIcon(ima.icon2('fa.play'))
		self.gui.audioButton.setIcon(ima.icon2('fa.volume-off'))
		self.gui.fullScreenButton.setIcon(qicons.actions.fullscreen.QIcon)
		self.gui.settingsButton.setIcon(ima.icon2('fa.cog'))

	def togglePlay(self):
		"""Toggle play/pause status
		"""
		if self.mediaPlayer.is_playing():
			self.mediaPlayer.pause()
##			self.gui.playButton.setText("Play")
			self.isPaused = True
		else:
			if self.mediaPlayer.play() == -1:
				self.openFile()
				return
			self.mediaPlayer.play()
##			self.gui.playButton.setText("Pause")
			self.timer.start()
			self.isPaused = False

	def play(self):
		if not self.mediaPlayer.is_playing():
			self.mediaPlayer.play()
			self.isPaused = False

	def pause(self):
		if self.mediaPlayer.is_playing():
			self.mediaPlayer.pause()
			self.isPaused = True

	def stop(self):
		"""stop player
		"""
		self.mediaPlayer.stop()
		self.gui.playButton.setText("Play")

	def openFile(self, filename):
		"""Open a media file in a MediaPlayer
		"""
		import vlc
##		if not filename:
##			filename = QFileDialog.getOpenFileName(self, "Open File", os.path.expanduser('~'))#[0] fucking wanker
##		if not filename:
##			return
		if not filename or not os.path.exists(filename):
			filename = r"S:\pipeline\qshot_storage2\placeholders\black.mov"
		# create the media
		if sys.version < '3':
			filename = unicode(filename)
		self.media = self.instance.media_new(filename)##,  '--input-repeat=999999')
		isinstance(self.media, vlc.Media)

		# put the media in the media player
		self.mediaPlayer.set_media(self.media)

##		self.media.add_option('--input-repeat=999999')
		self.instance.vlm_set_loop(self.media.get_mrl(), True)

		# parse the metadata of the file
		self.media.parse()
		# set the title of the track as window title
		self.setWindowTitle(self.media.get_meta(0))

		# the media player has to be 'connected' to the QFrame
		# (otherwise a video would be displayed in it's own window)
		# this is platform specific!
		# you have to give the id of the QFrame (or similar object) to
		# vlc, different platforms have different functions for this
		if sys.platform.startswith('linux'): # for Linux using the X Server
			self.mediaPlayer.set_xwindow(self.gui.videoFrame.winId())
		elif sys.platform == "win32": # for Windows
			self.mediaPlayer.set_hwnd(self.gui.videoFrame.winId())
		elif sys.platform == "darwin": # for MacOS
			self.mediaPlayer.set_nsobject(int(self.gui.videoFrame.winId()))

		if self.settings()['auto_play']:
			self.mediaPlayer.play()

	def setVolume(self, volume):
		"""Set the volume
		"""
		self.mediaPlayer.audio_set_volume(volume)

	def volumeChanged(self, value):
		self.settings()['volume'] = value
		self.setVolume(value)

	def setPosition(self, position):
		"""Set the position
		"""
		# setting the position to where the slider was dragged
		self.mediaPlayer.set_position(position / 1000.0)
		# the vlc MediaPlayer needs a float value between 0 and 1, Qt
		# uses integer variables, so you need a factor; the higher the
		# factor, the more precise are the results
		# (1000 should be enough)

	def updateUI(self):
		"""updates the user interface"""
		# setting the slider to the desired position
		#print 'update',self.mediaPlayer.get_position()
		self.gui.timeSlider.setValue(self.mediaPlayer.get_position() * 1000)

		if not self.mediaPlayer.is_playing():
			# no need to call this function if nothing is played
			self.timer.stop()
			if not self.isPaused:
				# after the video finished, the play button stills shows
				# "Pause", not the desired behavior of a media player
				# this will fix it
				self.stop()

	def toggleFullScreen(self):
		if self.isFullScreen():
			#if hasattr(self,'_defaultLayout'):
			#	self._defaultLayout
			self.showNormal()
			self.toggledFullScreen.emit(False)
		else:
			self.showFullScreen()
			self.toggledFullScreen.emit(True)

##	def destroy(self):
##		self

##	def mousePressEvent(self, event):
##		print event.pos()
##
##	def mouseReleaseEvent(self, event):
##		cursor = QtGui.QCursor()
##		print cursor.pos()
##
##	def eventFilter(self, source, event):
##		if event.type()  in  (QtCore.QEvent.MouseMove,
##                              QtCore.QEvent.MouseButtonDblClick):
##			print 'eventFilter', event.pos()
##		return QtGui.QWidget.eventFilter(self, source, event)


def _sliderMousePress(parent, slider, event):
	# Make handle jump right to mouse position. Doesnt work perfectly, but better than nothing
	sl = slider
	if parent.mediaPlayer.is_playing():
		parent.pause()
		sl.setValue(sl.minimum() + ((sl.maximum()-sl.minimum()) * event.x()) / sl.width() ) ;
		QtGui.QApplication.processEvents()
##		sl.setValue(sl.minimum() + ((sl.maximum()-sl.minimum()) * event.x()) / sl.width() ) ;
	sl.setValue(sl.minimum() + ((sl.maximum()-sl.minimum()) * event.x()) / sl.width() ) ;
	QtGui.QSlider.mousePressEvent(slider, event)

class ControlBar(QtGui.QWidget):
	def __init__(self, parent):
		super(ControlBar, self).__init__(parent)
##		self.setAutoFillBackground(False);
##		##setWindowFlags(Qt::FramelessWindowHint);
##		self.setAttribute(Qt.WA_TranslucentBackground)

##	def paintEvent(self, event):
##		painter = QtGui.QPainter(self)
##		painter.setRenderHint(QtGui.QPainter.Antialiasing);
##		painter.setPen(Qt.NoPen);
##		painter.setBrush(QtGui.QColor(100,100,100));
##		painter.drawRect(0, 0, self.width(),  self.height());


import qshot.gui.main_config as main_config
class SettingsMenu(main_config.SettingsMenu):
	_what = 'mediaviewer'
	def __init__(self, parent, app):
		self.app = app
		super(SettingsMenu, self).__init__(parent, app.global_config, None)

	def build(self):
		settings = self.settings()
		self.createAction('Auto Play', 'auto_play', None,
		           lambda x: self.setValue('auto_play', x),
		           checked=settings.get('auto_play'))
##		self.createAction('Loop', 'loop', None,
##		           lambda x: self.setValue('loop', x),
##		           checked=settings.get('loop'))


import qshot.thumbnail.widgets as thumbnail_widgets
_STRIP_DEBUG = False
_PAINT_DEBUG = False
class FilmStripButton(thumbnail_widgets.FilmStripButton):
	shown = False
	debug = False

	def setFilmStripSize(self):
##		print QtGui.QApplication.mouseButtons() == Qt.LeftButton
##		print QtGui.QApplication.mouseButtons() == Qt.RightButton
##		print QtGui.QApplication.mouseButtons() == Qt.MiddleButton
##		if QtGui.QApplication.mouseButtons() == Qt.LeftButton:
##			return
		parentWidth, parentHeight = self.parent().width(), self.parent().height()
		aspect = round(parentWidth/parentHeight,1)
		h2 = parentWidth // 1.777777
		w2 = int(parentHeight * 1.777777)
		self.scale_factor = aspect
		result = []
		if _STRIP_DEBUG or _PAINT_DEBUG:
##			self.setStyleSheet('background:lightblue')
			if _PAINT_DEBUG:
				self.info = {'parentWidth': parentWidth,
					         'parentHeight': parentHeight,
					         'rect': self.rect()}

		if aspect > 1.8:
			QtGui.QApplication.instance().blockSignals(True)
			w2 = int(parentHeight * 1.777777)
			print 'A, w/h: %i/%i - w2/h2: %i/%i  -- rz: %ix%i' % (parentWidth,parentHeight,w2,h2,w2, parentHeight)
			self.resize(w2, parentHeight)
##			self.updateGeometry()
			self.parent().resize(w2, parentHeight)
			if not self.shown:
				self.setMaximumWidth(w2)
				self.setMaximumHeight(parentHeight)
				self.setMaximumWidth(1111111)
				self.setMaximumHeight(1111111)
##			QtGui.QApplication.instance().blockSignals(False)
			self.shown = True
			if _STRIP_DEBUG:
				self.info.update({'width': w2, 'height': parentHeight})
			else:
				return (w2, parentHeight)
		else:
			QtGui.QApplication.instance().blockSignals(True)
##			print 'B, orig: %ix%i - new %ix%i - change: %ix%i' % (parentWidth,parentHeight, parentWidth,h2, 0, parentHeight-h2)
			self.resize(parentWidth, h2)
##			#self.updateGeometry()
##			#self.parent().resize(w2, parentHeight)
			if not self.shown:
				self.setMaximumWidth(parentWidth)
				self.setMaximumHeight(h2)
				self.setMaximumWidth(1111111)
				self.setMaximumHeight(1111111)
			self.shown = True

			if _STRIP_DEBUG:
				self.info.update({'width': parentWidth,
				                  'height': h2})
			else:
				return (parentWidth, h2)

		if _STRIP_DEBUG:
			self.info['aspectRatio'] = (self.info['width'] /  self.info['height'])

			return self.info['width'], self.info['height']

	if _STRIP_DEBUG:
		def paintEvent(self, event):
			thumbnail_widgets.FilmStrip.paintEvent(self, event)
			text = ('rect: {rect}'
		            '\nfilmstrip w/h: {width}/{height}'
		            '\nparent w/h: {parentWidth}/{parentHeight}'
		            '\n{aspectRatio}').format(**self.info)
			if _PAINT_DEBUG:
				painter = QtGui.QPainter(self)
				painter.setPen(QtGui.QPen(QtGui.QColor('white')))
				painter.drawText(self.rect(), Qt.AlignLeft | Qt.AlignTop, text)
			print '\n'+text

from qshot.qt.delayedSignalProxy import SignalProxy
class FilmStripWidget(QtGui.QFrame):
	requestResize = QtCore.Signal()
	spacerLabel = False
	def __init__(self, parent):
		super(FilmStripWidget, self).__init__(parent)
		self.setStyleSheet('background:black')
		self.delayedSignal = SignalProxy(self.requestResize, 0.3, self.setFilmStripSize)
		#self.widget = QtGui.QWidget(parent)
		self.setMouseTracking(True)

		self.filmStrip = FilmStripButton(self)
		self.filmStrip.setMaximumSize(QtCore.QSize(720, 16777215))
		self.filmStrip.setFocusPolicy(QtCore.Qt.NoFocus)
		self.filmStrip.setFlat(True)

		self.mainLayout = QtGui.QHBoxLayout(self)
		self.setLayout(self.mainLayout)
		self.mainLayout.setContentsMargins(0,0,0,0)
##		def label(x):
##			label = QtGui.QLabel(x)
##			label.setStyleSheet('background:yellow')
##			return label
##
##		if self.spacerLabel:
##			self.spacer1 = label('1')
##			self.spacer2 = label('2')
##			self.mainLayout.addWidget(self.spacer1)
##			self.mainLayout.addWidget(self.filmStrip)
##			self.mainLayout.addWidget(self.spacer2)
##		else:
		self.spacer1 = QtGui.QSpacerItem(10, 1, QtGui.QSizePolicy.Expanding,
	                                     QtGui.QSizePolicy.Minimum)
		self.spacer2 = QtGui.QSpacerItem(10, 1, QtGui.QSizePolicy.Fixed,
	                                     QtGui.QSizePolicy.Minimum)
		self.mainLayout.addItem(self.spacer1)
		self.mainLayout.addWidget(self.filmStrip)
		self.mainLayout.addItem(self.spacer2)

	def setThumbnail(self, entity):
		if not entity:
			self.gui.filmStrip.setSource(None, None, None)
			return
		if not entity.get('thumbnail') and entity.get('_thumbnail'):
			entity['thumbnail'] = qshot._extract_thumbnail(entity, sql=True)

		if entity.get('thumbnail'):
			if entity['thumbnail'] and entity['thumbnail']['thumbnail']:
				self.filmStrip.setSource(entity['thumbnail']['thumbnail'],
				                                  entity['thumbnail']['filmstrip'],
				                                  entity['thumbnail'].get('movie'),
				                                  reallyDoShowHaha = False)
				self.show()
				return
		self.filmStrip.setSource(None,None,None)

	def resizeEvent(self, event):
		if self.filmStrip.shown:
			#self.setFilmStripSize()
			self.requestResize.emit()
			self.fuckThisShit = True
		super(FilmStripWidget, self).resizeEvent(event)

	def showEvent(self, event):
		self.setFilmStripSize()

	def mouseMoveEvent(self, event):
		if getattr(self, 'fuckThisShit', False):
			self.filmStrip.updateGeometry()
			self.setFilmStripSize()
			self.fuckThisShit = False

	def setFilmStripSize(self):
		w, h = self.filmStrip.setFilmStripSize()
		remainingWidth = self.width()-w
##		if self.spacerLabel:
##			self.spacer1.resize(remainingWidth//2, 20)
##			self.spacer2.resize(remainingWidth//2, 20)
##		else:
		self.spacer1.changeSize(remainingWidth // 2, 20)
		self.spacer2.changeSize(remainingWidth // 2, 20)
		self.mainLayout.invalidate()

class PlayerWithFilmstrip(PlayerWidget):
	def __init__(self, parent=None, app=None):
		super(PlayerWithFilmstrip, self).__init__(parent, app)
		self._deferredMovie = None

	def build(self):
		super(PlayerWithFilmstrip, self).build()
		self.gui.videoFrame.hide()
		self.gui.filmStripWidget.show()
		self.gui.filmStripWidget.filmStrip.clicked.connect(
		    self.gui.filmStripWidget.filmStrip.setFilmStripSize)

	def setDeferredMovie(self, movie):
		self._deferredMovie = movie

	def loadDeferredMovie(self):
		if self._deferredMovie:
			self.openFile(self._deferredMovie)
		self._deferredMovie = None

##	def showEvent(self, event):
##		self.loadDeferredMovie()
##		super(PlayerWidget, self).showEvent(event)

if __name__ == "__main__":
	qapp = QtGui.QApplication([])
	from _qshot_core import Application
	import qshot.gui.main_config as main_config
	app = Application(app_id_2018='MediaPlayerDemo')
	conf = main_config.Config(None, APP=app)
	app.global_config = conf

	#app.installEventFilter(SomeFilter(app))
	#from qshot.qt.darkscheme import applyScheme
	player = PlayerWithFilmstrip(app=app)
	#applyScheme(player)
	player.show()
	player.resize(640, 480)

	player.setDeferredMovie(r"N:\kutoppen\editorial\q032.0_s028.0_render.mov")

	_thumbnail = """{'filmstrip_sizes': '320', 'f-rev': '2.6.10g',
	                 'thumbnail_sizes': '64,128,240,320,512,720',
	                 'thumbnail_created_at': datetime.datetime(2017, 12, 28, 13, 0, 20, 891000),
	                 'filmstrip_framenums': [1501, 1504, 1507, 1510, 1513, 1516, 1519, 1522, 1525, 1528, 1531, 1534, 1537, 1540, 1543, 1546],
	                 'filmstrip_created_at': datetime.datetime(2017, 12, 28, 13, 0, 20, 891000),
	                 'thumbnail_path': (u'S:/pipeline/qshot_storage2/thumbnails/kutoppen/Version/83009/q032.0_s003.0_thumbnail_%i.jpg'),
	                 'source_out': 1546L, 't-rev': '2.6.10g', 'filmstrip_path': (u'S:/pipeline/qshot_storage2/thumbnails/kutoppen/Version/83009/q032.0_s003.0_filmstrip_%i.jpg'),
	                 'source_in': 1501L, 'thumbnail_sourceframe': 1525, 'source': (u'N:/kutoppen/footage/q032.0/shots/q032.0_s003.0/output_comp/v001/q032.0_s003.0_comp_v001.%04d.jpg'),
	                 'ext': u'jpg', 'filmstrip_gapsize': 3L, 'filmstrip_frames': 16}"""

	player.gui.filmStripWidget.setThumbnail({'_thumbnail':_thumbnail})
	import qshot.qt.qthelpers as qth
	qth.addWidgetToolTips(player)

	sys.exit(qapp.exec_())
