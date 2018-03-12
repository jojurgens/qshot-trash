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

import sys
import os.path
import vlc
import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.QtCore import Qt, QTimer
from qshot.qt.QtGui import QPalette, QColor
from qshot.qt.QtGui import QMainWindow, QWidget, QFrame, QSlider, QHBoxLayout, QPushButton, \
     QVBoxLayout, QAction, QFileDialog, QApplication


# https://wiki.videolan.org/VLC_command-line_help/
# https://www.olivieraubert.net/vlc/python-ctypes/doc/vlc.MediaPlayer-class.html

##class PlayControl(QObject):
##    stateChanged = QtCore.Signal(str)
##    def __init__(self, parent):
##        super(PlayControl, self).__init__(parent)
##        self.GUI = parent
##        self.mediaPlayer = parent.mediaPlayer
##
##
##    def togglePlay(self):
##        if self.mediaPlayer.is_playing():
##            self.mediaPlayer.pause()
##            self.GUI.playbutton.setText("Play")
##            self.isPaused = True
##            self.stateChanged.emit('paused')
##        else:
##            if self.mediaPlayer.play() == -1:
##                self.openFile()
##                return
##            self.mediaPlayer.play()
##            self.GUI.playbutton.setText("Pause")
##            self.timer.start()
##            self.isPaused = False
##            self.stateChanged.emit('playing')

##class SomeFilter(QtCore.QObject):
##	def eventFilter(self, obj, event):
##		if event.type()  in  (QtCore.QEvent.MouseMove,
##                              QtCore.QEvent.MouseButtonDblClick):
##			print("Event filtering ok", obj.objectName())
##		return False


# FixMe: --qt-system-tray=0
class PlayerWidget(QtGui.QWidget):
	"""A simple Media Player using VLC and Qt
	"""
	toggledFullScreen = QtCore.Signal(bool)

	def __init__(self, parent=None, app=None):
		super(PlayerWidget, self).__init__(parent)
		self.DICT = self.__dict__
		self.app = qshot.connect_app2018(self, app, 'PlayerWidget')
		self.setWindowTitle("Media Player")
		# creating a basic vlc instance
		self.instance = vlc.Instance(['vlc',
                                      '--plugin-path='+vlc.plugin_path,
                                      '--input-repeat=999999'])
		# creating an empty vlc media player
		self.mediaPlayer = self.instance.media_player_new()
		#self.mediaPlayer = self.instance.media_list_player_new()
		#self.mediaPlayer.video_set_mouse_input(False)

##        eventManager = self.mediaPlayer.event_manager()
##        def cb(*x):
##            print x
##        eventManager.event_attach(vlc.EventType.MediaListPlayerNextItemSet, cb)
##
##        self.mediaPlayer.set_fullscreen(True)
##        self.mediaPlayer.video_set_key_input(True)
		isinstance(self.mediaPlayer, vlc.MediaPlayer)
		self.setMouseTracking(True)
		self.build()
		self.isPaused = False
		settings = self.settings()
		if 'volume' in settings:
			self.gui.volumeSlider.setValue(settings['volume'])

	def settings(self):
		return self.app.preferences2018.mediaviewer

	def build(self):
		"""Set up the user interface, signals & slots
		"""
		import qshot.qt.mediaviewer.vlc.player_ui as ui
		self.gui = ui.Ui_Form()
		self.gui.setupUi(self)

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
		self.gui.tolsButton.setMenu(self.settingsMenu)

		self.timer = QTimer(self)
		self.timer.setInterval(10)
		self.timer.timeout.connect(self.updateUI)
		self.gui.volumeSlider.valueChanged.connect(self.volumeChanged)
		#self.mediaPlayer.audio_set_volume(0)

	def togglePlay(self):
		"""Toggle play/pause status
		"""
		if self.mediaPlayer.is_playing():
			self.mediaPlayer.pause()
			#self.gui.playButton.setText("Play")
			self.isPaused = True
		else:
			if self.mediaPlayer.play() == -1:
				self.openFile()
				return
			self.mediaPlayer.play()
			#self.gui.playButton.setText("Pause")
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

	def openFile(self, filename=None): # N:\kutoppen\editorial\sequences\q015.0\shots\layout
		"""Open a media file in a MediaPlayer
		"""
		import vlc
##		if not filename:
##			filename = QFileDialog.getOpenFileName(self, "Open File", os.path.expanduser('~'))#[0] fucking wanker
##		if not filename:
##			return
		if not filename or not os.path.exists(filename):
			filename = r"S:\pipeline\qshot_storage2\placeholders\jelly.cow.mov"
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
	# Make handle jump right to mouse position. Doesnt work pervertly, but better than nothing
	sl = slider
	if parent.mediaPlayer.is_playing():
		parent.pause()
		sl.setValue(sl.minimum() + ((sl.maximum()-sl.minimum()) * event.x()) / sl.width() ) ;
		QtGui.QApplication.processEvents()
		#sl.setValue(sl.minimum() + ((sl.maximum()-sl.minimum()) * event.x()) / sl.width() ) ;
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
		self.app = qshot.connect_app2018(self, app, 'PlayerWidget/SettingsMenu')
		super(SettingsMenu, self).__init__(parent, app.global_config, None)

	def build(self):
		settings = self.settings()
		self.createAction('Auto Play', 'auto_play', None,
		           lambda x: self.setValue('auto_play', x),
		           checked=settings.get('auto_play'))
##		self.createAction('Loop', 'loop', None,
##		           lambda x: self.setValue('loop', x),
##		           checked=settings.get('loop'))


if __name__ == "__main__":
	qapp = QtGui.QApplication([])
	from _qshot_core import Application
	import qshot.gui.main_config as main_config
	app = Application(application_id=['qshot','MeidaPlayerDemo'])
	conf = main_config.Config(None, APP=app)
	app.global_config = conf

	#app.installEventFilter(SomeFilter(app))
	#from qshot.qt.darkscheme import applyScheme
	player = PlayerWidget(app=app)
	#applyScheme(player)
	player.show()
	player.resize(640, 480)

	player.openFile(r"N:\kutoppen\editorial\q032.0_s028.0_render.mov")
	sys.exit(qapp.exec_())
