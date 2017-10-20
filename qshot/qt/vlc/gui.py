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
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.QtCore import Qt, QTimer
from qshot.qt.QtGui import QPalette, QColor
from qshot.qt.QtGui import QMainWindow, QWidget, QFrame, QSlider, QHBoxLayout, QPushButton, \
    QVBoxLayout, QAction, QFileDialog, QApplication
import player_ui
import vlc
# https://wiki.videolan.org/VLC_command-line_help/

##class PlayControl(QObject):
##    stateChanged = QtCore.Signal(str)
##    def __init__(self, parent):
##        super(PlayControl, self).__init__(parent)
##        self.GUI = parent
##        self.mediaplayer = parent.mediaplayer
##
##
##    def togglePlay(self):
##        if self.mediaplayer.is_playing():
##            self.mediaplayer.pause()
##            self.GUI.playbutton.setText("Play")
##            self.isPaused = True
##            self.stateChanged.emit('paused')
##        else:
##            if self.mediaplayer.play() == -1:
##                self.openFile()
##                return
##            self.mediaplayer.play()
##            self.GUI.playbutton.setText("Pause")
##            self.timer.start()
##            self.isPaused = False
##            self.stateChanged.emit('playing')

class Player(QMainWindow):
    """A simple Media Player using VLC and Qt
    """
    def __init__(self, master=None):
        QMainWindow.__init__(self, master)
        self.DICT = self.__dict__
        self.setWindowTitle("Media Player")

        # creating a basic vlc instance
        self.instance = vlc.Instance(['vlc',
                                      '--plugin-path=C:\\Program Files\\VideoLAN\\VLC',
                                      '--input-repeat=999999'])
        # creating an empty vlc media player
        self.mediaplayer = self.instance.media_player_new()
        #self.mediaplayer.video_set_mouse_input(False)

##        eventManager = self.mediaplayer.event_manager()
##        def cb(*x):
##            print x
##        eventManager.event_attach(vlc.EventType.MediaListPlayerNextItemSet, cb)
##
##        self.mediaplayer.set_fullscreen(True)
##        self.mediaplayer.video_set_key_input(True)
        isinstance(self.mediaplayer, vlc.MediaPlayer)
        self.setMouseTracking(True)
        self.build()
        self.isPaused = False



    def build(self):
        """Set up the user interface, signals & slots
        """
        self.gui = player_ui.Ui_MainWindow()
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
        self.gui.volumeSlider.setValue(self.mediaplayer.audio_get_volume())

        self.timer = QTimer(self)
        self.timer.setInterval(50)
        self.timer.timeout.connect(self.updateUI)

    def togglePlay(self):
        """Toggle play/pause status
        """
        if self.mediaplayer.is_playing():
            self.mediaplayer.pause()
            #self.gui.playButton.setText("Play")
            self.isPaused = True
        else:
            if self.mediaplayer.play() == -1:
                self.openFile()
                return
            self.mediaplayer.play()
            #self.gui.playButton.setText("Pause")
            self.timer.start()
            self.isPaused = False

    def pause(self):
        """Toggle play/pause status
        """
        if self.mediaplayer.is_playing():
            self.mediaplayer.pause()
            self.isPaused = True

    def stop(self):
        """stop player
        """
        self.mediaplayer.stop()
        self.gui.playButton.setText("Play")

    def openFile(self, filename=None): # N:\kutoppen\editorial\sequences\q015.0\shots\layout
        """Open a media file in a MediaPlayer
        """
        if not filename:
            filename = QFileDialog.getOpenFileName(self, "Open File", os.path.expanduser('~'))#[0] fucking wanker
        if not filename:
            return

        # create the media
        if sys.version < '3':
            filename = unicode(filename)
        self.media = self.instance.media_new(filename,  '--input-repeat=999999')
        isinstance(self.media, vlc.Media)
        # put the media in the media player
        self.mediaplayer.set_media(self.media)

        self.media.add_option('--input-repeat=999999')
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
            self.mediaplayer.set_xwindow(self.gui.videoFrame.winId())
        elif sys.platform == "win32": # for Windows
            self.mediaplayer.set_hwnd(self.gui.videoFrame.winId())
        elif sys.platform == "darwin": # for MacOS
            self.mediaplayer.set_nsobject(int(self.gui.videoFrame.winId()))
        self.togglePlay()

    def setVolume(self, Volume):
        """Set the volume
        """
        self.mediaplayer.audio_set_volume(Volume)

    def setPosition(self, position):
        """Set the position
        """
        # setting the position to where the slider was dragged
        self.mediaplayer.set_position(position / 1000.0)
        # the vlc MediaPlayer needs a float value between 0 and 1, Qt
        # uses integer variables, so you need a factor; the higher the
        # factor, the more precise are the results
        # (1000 should be enough)

    def updateUI(self):
        """updates the user interface"""
        # setting the slider to the desired position
        #print 'update',self.mediaplayer.get_position()
        self.gui.timeSlider.setValue(self.mediaplayer.get_position() * 1000)

        if not self.mediaplayer.is_playing():
            # no need to call this function if nothing is played
            self.timer.stop()
            if not self.isPaused:
                # after the video finished, the play button stills shows
                # "Pause", not the desired behavior of a media player
                # this will fix it
                self.stop()

    def toggleFullScreen(self):
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    def mousePressEvent(self, event):
        print event.pos()

    def mouseReleaseEvent(self, event):
        cursor = QtGui.QCursor()
        print cursor.pos()

    def eventFilter(self, source, event):
        if event.type()  in  (QtCore.QEvent.MouseMove,
                              QtCore.QEvent.MouseButtonDblClick):
            print 'eventFilter', event.pos()
        return QtGui.QWidget.eventFilter(self, source, event)

def appEventFilter(*athgs):
    print athgs


def _sliderMousePress(parent, slider, event):
    # Make handle jump right to mouse position. Doesnt work pervertly, but better than nothing
    sl = slider
    if parent.mediaplayer.is_playing():
        parent.pause()
        sl.setValue(sl.minimum() + ((sl.maximum()-sl.minimum()) * event.x()) / sl.width() ) ;
        QtGui.QApplication.processEvents()
        #sl.setValue(sl.minimum() + ((sl.maximum()-sl.minimum()) * event.x()) / sl.width() ) ;
    sl.setValue(sl.minimum() + ((sl.maximum()-sl.minimum()) * event.x()) / sl.width() ) ;
    QtGui.QSlider.mousePressEvent(slider, event)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.eventFilter = appEventFilter
    from qshot.qt.darkscheme import applyScheme
    player = Player()
    #applyScheme(player)
    player.show()
    player.resize(640, 480)

    if sys.argv[1:]:
        player.openFile(sys.argv[1])
    sys.exit(app.exec_())
