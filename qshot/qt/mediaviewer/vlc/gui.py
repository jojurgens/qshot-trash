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

import os.path
import sys
import qshot
import qshot.icons2 as qicons
from qshot.qt import QtGui, QtCore
from qshot.qt.QtCore import QTimer
# FixMe: --qt-system-tray=0
import qshot.qt.spyder.icon_manager as ima
from qshot.qt.mediaviewer.vlc.player_widgets import FullScreenWidget, SettingsMenu
import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)


# https://wiki.videolan.org/VLC_command-line_help/
# https://www.olivieraubert.net/vlc/python-ctypes/doc/vlc.MediaPlayer-class.html
class PlayerWidget(QtGui.QWidget):
	"""A simple Media Player using VLC and Qt
	"""
	toggledFullScreen = QtCore.Signal(bool)
	toggledPlay = QtCore.Signal(bool)
	somethingHappened = QtCore.Signal(str)

	# reset audio volume to 0 in each Qshot session, instead of using saved preference
	audioVolume = 0

	log = loggers.register_logger(_LOGNAME+'.PlayerWidget')

	def __init__(self, parent=None, app=None, embedded=True):
		self.log.info(str(self))
		super(PlayerWidget, self).__init__(parent)
		self.DICT = self.__dict__
		self.app18 = qshot.connect_app2018(self, app)
		self.setWindowTitle("Media Player")

		self.vlcInstance = None
		self.mediaPlayer = None
		self._deferredMovie = None
		self._currentMovie = None
		self._fullScreenWidget = None
		self._embedded = embedded
		self.setMouseTracking(True)
		self.build()
		self.setIcons()
		self.isPaused = False
		self.toggledPlay.connect(self.setIcons)

	def settings(self):
		return self.app18.global_config.mediaviewer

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
		self.gui.stopButton.clicked.connect(self.stop)
		self.gui.fullScreenButton.clicked.connect(self.toggleFullScreen)

		from qshot.lib.debug import reload_scripts
		self.gui.audioButton.clicked.connect(reload_scripts)

		self.settingsMenu = SettingsMenu(self, self.app18)
		self.gui.settingsButton.setMenu(self.settingsMenu)

		self.timer = QTimer(self)
		self.timer.setInterval(1)
		self.timer.timeout.connect(self.updateUI)
		self.gui.volumeSlider.valueChanged.connect(self.volumeChanged)

		self.setContentsMargins(0,0,0,0)
		self.gui.verticalLayout.setContentsMargins(0,0,0,0)
##		self.mediaPlayer.audio_set_volume(0)

	def initVlc(self):
		self.log.info('INIT VLC')
		self.somethingHappened.emit('----------------------------------------')
		self.somethingHappened.emit('INIT VLC')
		import qshot.qt.mediaviewer.vlc.vlc as vlc
		self.vlcInstance = vlc.Instance(['vlc',
	                                  '--plugin-path='+vlc.plugin_path,
	                                  '--input-repeat=999999'])
		self.mediaPlayer = self.vlcInstance.media_player_new()

		self.mediaPlayer.audio_set_volume(self.audioVolume)
		self.gui.volumeSlider.setValue(self.mediaPlayer.audio_get_volume())
		isinstance(self.mediaPlayer, vlc.MediaPlayer)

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

		self.somethingHappened.emit('Init Vlc done')

##		self.mediaPlayer.video_set_mouse_input(False)

##      eventManager = self.mediaPlayer.event_manager()
##      def cb(*x):
##          print x
##      eventManager.event_attach(vlc.EventType.MediaListPlayerNextItemSet, cb)
##
##      self.mediaPlayer.set_fullscreen(True)
##      self.mediaPlayer.video_set_key_input(True)
	def destroyInstance(self):
		"""Delete the VLC instance"""
		if self.vlcInstance:
			self.log.info('DELETE VLC')
			self.somethingHappened.emit('Destroy Vlc')
			self.mediaPlayer.stop()
			self.vlcInstance.release()
			self.vlcInstance = None
			self.mediaPlayer = None
			self.somethingHappened.emit('Destroy Vlc done')

	def setIcons(self, isPlaying=False):
		if isPlaying:
			self.gui.playButton.setIcon(ima.icon2('fa.pause'))
		else:
			self.gui.playButton.setIcon(ima.icon2('fa.play'))
		self.gui.stopButton.setIcon(ima.icon2('fa.stop'))
		self.gui.audioButton.setIcon(ima.icon2('fa.volume-off'))
		self.gui.fullScreenButton.setIcon(qicons.actions.fullscreen.QIcon)
		self.gui.settingsButton.setIcon(ima.icon2('fa.cog'))

	def togglePlay(self):
		"""Toggle play/pause status
		"""
		self.log.debug('')
		if self.mediaPlayer.is_playing():
			self.pause()
##			self.mediaPlayer.pause()
##			self.toggledPlay.emit(False)
####			self.gui.playButton.setText("Play")
##			self.isPaused = True
		else:
			if self.mediaPlayer.play() == -1:
				self.openFile(self._deferredMovie or self._currentMovie)
				return
			self.play()
##			self.mediaPlayer.play()
##			self.toggledPlay.emit(True)
####			self.gui.playButton.setText("Pause")
##			self.timer.start()
##			self.isPaused = False

	def play(self):
		if self.mediaPlayer:
			self.log.debug('')
			#if not self.mediaPlayer.is_playing():
			self.mediaPlayer.play()
			self.isPaused = False
			self.toggledPlay.emit(True)
			self.timer.start()
			self.somethingHappened.emit('Play')

	def pause(self):
		if self.mediaPlayer:
			self.log.debug('')
			#if self.mediaPlayer.is_playing():
			self.mediaPlayer.pause()
			self.isPaused = True
			self.toggledPlay.emit(False)
			self.timer.stop()
			self.somethingHappened.emit('Pause')

	def stop(self):
		if self.mediaPlayer:
			self.log.debug('')
			self.mediaPlayer.stop()
			self.toggledPlay.emit(False)
			self.somethingHappened.emit('Stop')
			if self._embedded:
				self.destroyInstance()



	def openFile(self, filename):
		"""Open a media file in a MediaPlayer
		"""
		if self.vlcInstance is None:
			self.initVlc()
		if not filename or not os.path.exists(filename):
			filename = r"S:\pipeline\qshot_storage2\placeholders\black.mov"
		if self._currentMovie == filename:
			return
		self._currentMovie = filename
		self.somethingHappened.emit("Load '%s'" % os.path.basename(filename))

		# create the media
		if sys.version < '3':
			filename = unicode(filename)
		self.media = self.vlcInstance.media_new(filename)##,  '--input-repeat=999999')
		import qshot.qt.mediaviewer.vlc.vlc as vlc
		isinstance(self.media, vlc.Media)

		# put the media in the media player
		self.mediaPlayer.set_media(self.media)

##		self.media.add_option('--input-repeat=999999')
		self.vlcInstance.vlm_set_loop(self.media.get_mrl(), True)

		# parse the metadata of the file
		self.media.parse()
		# set the title of the track as window title
		self.setWindowTitle(self.media.get_meta(0))

		if self.settings()['auto_play']:
			self.mediaPlayer.play()

	def setVolume(self, volume):
		"""Set the volume
		"""
		self.mediaPlayer.audio_set_volume(volume)
		self.somethingHappened.emit('Set Volume %s' % volume)

	def volumeChanged(self, value):
		self.settings()['volume'] = value
		self.audioVolume = value
		self.setVolume(value)

	def setPosition(self, position):
		"""Set the positiona
		"""
		# setting the position to where the slider was dragged
		self.mediaPlayer.set_position(position / 1000.0)
		# the vlc MediaPlayer needs a float value between 0 and 1, Qt
		# uses integer variables, so you need a factor; the higher the
		# factor, the more precise are the results
		# (1000 should be enough)

	def updateUI(self):
		"""updates the user interface"""
		# Setting the slider to the desired position
		if self.mediaPlayer is None:
			self.timer.stop()
			self.gui.timeSlider.setValue(0)
		else:
			self.gui.timeSlider.setValue(self.mediaPlayer.get_position() * 1000)

		# This is buggy, just let the timer keep running for now
		##if not self.mediaPlayer.is_playing():
		##	# no need to call this function if nothing is played
		##	self.timer.stop()
		##	# This messes up the toggling - and we will be looping all the time in any case
		##	##if not self.isPaused:
		##	##	# after the video finished, the play button stills shows
		##	##	# "Pause", not the desired behavior of a media player
		##	##	# this will fix it
		##	##	self.stop()

	def toggleFullScreen(self):
		if self.parent() is None:
			if self.isFullScreen():
				#if hasattr(self,'_defaultLayout'):
				#	self._defaultLayout
				self.showNormal()
				self.toggledFullScreen.emit(False)
			else:
				self.showFullScreen()
				self.toggledFullScreen.emit(True)
		elif self._fullScreenWidget and self._fullScreenWidget.isFullScreen():
			self.restoreFullscreen()
		else:
			if not self._fullScreenWidget:
				self._fullScreenWidget = FullScreenWidget(self.gui.mainWidget)
				self._fullScreenWidget.restore.connect(self.restoreFullscreen)
			pos = self.mapToGlobal(self.pos())
			self._fullScreenWidget.move(pos)
			self._fullScreenWidget.resize(self.width(), self.height())
			self._fullScreenWidget.show()
			self._fullScreenWidget.showFullScreen()

	def restoreFullscreen(self):
		self._fullScreenWidget.showNormal()
		self._fullScreenWidget.hide()
		self.layout().addWidget(self.gui.mainWidget)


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
	"""if parent.mediaPlayer is not None:
		if parent.mediaPlayer.is_playing():
			parent.pause()
			sl.setValue(sl.minimum() + ((sl.maximum()-sl.minimum()) * event.x()) / sl.width() ) ;
			QtGui.QApplication.processEvents()
			##sl.setValue(sl.minimum() + ((sl.maximum()-sl.minimum()) * event.x()) / sl.width() ) ;
		sl.setValue(sl.minimum() + ((sl.maximum()-sl.minimum()) * event.x()) / sl.width() ) ;
	"""
	if parent.mediaPlayer.is_playing():
		parent.pause()
		sl.setValue(sl.minimum() + ((sl.maximum()-sl.minimum()) * event.x()) / sl.width() ) ;
		QtGui.QApplication.processEvents()
##		sl.setValue(sl.minimum() + ((sl.maximum()-sl.minimum()) * event.x()) / sl.width() ) ;
	sl.setValue(sl.minimum() + ((sl.maximum()-sl.minimum()) * event.x()) / sl.width() ) ;
	QtGui.QSlider.mousePressEvent(slider, event)


##		self.setAutoFillBackground(False);
##		##setWindowFlags(Qt::FramelessWindowHint);
##		self.setAttribute(Qt.WA_TranslucentBackground)

##	def paintEvent(self, event):
##		painter = QtGui.QPainter(self)
##		painter.setRenderHint(QtGui.QPainter.Antialiasing);
##		painter.setPen(Qt.NoPen);
##		painter.setBrush(QtGui.QColor(100,100,100));
##		painter.drawRect(0, 0, self.width(),  self.height());


##		self.createAction('Loop', 'loop', None,
##		           lambda x: self.setValue('loop', x),
##		           checked=settings.get('loop'))


class PlayerWithFilmstrip(PlayerWidget):
	log = loggers.register_logger(_LOGNAME+'.PlayerWithFilmstrip')

	def __init__(self, parent=None, app=None, embedded=True):
		super(PlayerWithFilmstrip, self).__init__(parent, app, embedded)
		self._deferredMovie = None
		self._built = False

	def buildWidget(self):
		super(PlayerWithFilmstrip, self).build()
		self.gui.filmStripWidget.filmStrip.clicked.connect(
		    self.gui.filmStripWidget.filmStrip.setFilmStripSize)

	def showEvent(self, event):
		self.log.debug('')
		self.gui.filmStripWidget.show()
		self.gui.videoFrame.hide()
		super(PlayerWithFilmstrip, self).showEvent(event)

	def setDeferredMovie(self, movie):
		self.log.debug(movie)
		self._deferredMovie = movie
		name = os.path.basename(self._deferredMovie) if movie else 'NONE'
		self.somethingHappened.emit("Set deferred movie '%s'" % name)

	def loadDeferredMovie(self):
		self.log.debug('')
		if self._deferredMovie:
			self.somethingHappened.emit("Load deferred movie '%s'"
			                            % os.path.basename(self._deferredMovie))
			self.openFile(self._deferredMovie)
		elif self._currentMovie:
			# bug, fix later
			self.somethingHappened.emit("No deferred movie - use current")
			self.openFile(self._currentMovie)
		else:
			self.somethingHappened.emit("No deferred or current movie to load")

		#self._deferredMovie = None

	def showPlayer(self):
		self.log.debug('')
		self.somethingHappened.emit("Show Player")
		self.gui.filmStripWidget.hide()
		self.gui.videoFrame.show()
		self.loadDeferredMovie()
		self.play()

	def showFilmStrip(self):
		self.log.debug('')
		self.somethingHappened.emit("Show FilmStrip")
		super(PlayerWithFilmstrip, self).pause()
		self.gui.videoFrame.hide()
		self.gui.filmStripWidget.show()

	def togglePlayerFilmstrip(self):
		self.log.debug('')
		if self.gui.filmStripWidget.isVisible():
			self.showPlayer()
		else:
			self.showFilmStrip()

	def togglePlay(self):
		self.log.debug('')
		self.somethingHappened.emit("Toggle Play")
		if self.gui.filmStripWidget.isVisible():
			self.showPlayer()
			self.toggledPlay.emit(True)
		#elif self.gui.videoFrame.isVisible() and not self.isPaused:
		#	self.showFilmStrip()
		else:
			super(PlayerWithFilmstrip, self).togglePlay()

	def stop(self):
		if self.mediaPlayer:
			super(PlayerWithFilmstrip, self).stop()
			self.showFilmStrip()

##	def showEvent(self, event):
##		self.loadDeferredMovie()
##		super(PlayerWidget, self).showEvent(event)

##if qshot._PYSIDE2:
##	class VlcPlaceHolder(QtGui.QWidget):
##		"""
##		Vlc makes PySide2 crash. This placeholder widget swallows all method
##		calls that normally go to ``vlc.Instance``"""
##		def __getattr__(self, k):
##			pass

if __name__ == "__main__":
	qapp = QtGui.QApplication([])
	from _qshot_core import Application
	import qshot.gui.main_config as main_config
	app = Application(app_id_2018='MediaPlayerDemo')
	conf = main_config.Config(None, APP=app)
	app.global_config = conf

	#app.installEventFilter(SomeFilter(app))
	#from qshot.qt.darkscheme import applyScheme

	mainWidget = QtGui.QWidget()
	layout = QtGui.QVBoxLayout(mainWidget)

	player = PlayerWithFilmstrip(app=app, embedded=False)
	layout.addWidget(player)
	mainWidget.show()
	mainWidget.resize(640, 480)

	player.setDeferredMovie(r"N:\kutoppen\editorial\sequences\q031.0\shots\comp\q031.0_s039.0_comp.mov")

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

	from qshot.qt.darkscheme import applyScheme
	applyScheme(player)

	sys.exit(qapp.exec_())
