# -*- python -*-
#
#       image: image manipulation GUI
#
#       Copyright 2006 INRIA - CIRAD - INRA
#
#       File author(s): Jerome Chopard <jerome.chopard@sophia.inria.fr>
#                       Eric Moscardi <eric.moscardi@sophia.inria.fr>
#
#       Distributed under the Cecill-C License.
#       See accompanying file LICENSE.txt or copy at
#           http://www.cecill.info/licences/Licence_CeCILL-C_V1-en.html
#
#       OpenAlea WebSite : http://openalea.gforge.inria.fr
#
"""
Play an image sequence as a series of QPixmaps.
Adapted from OpenAlea's ``animator`` module.

http://openalea.gforge.inria.fr

LICENSE: CeCILL-C (compatible with LGPL)
"""

STYLESHEET = '''
    QSlider::handle:horizontal {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #b4b4b4, stop:1 #8f8f8f);
        border: 1px solid #5c5c5c;
        width: 18px;
        margin: -2px 0;
        border-radius: 3px;
    }

    QSlider::groove:horizontal {
        border: 1px solid #999999;
        height: 8px;
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #B1B1B1, stop:1 #c4c4c4);
        margin: 2px 0;
    }'''

__license__= "Cecill-C"
__revision__ = " $Id: __wralea__.py 2245 2010-02-08 17:11:34Z cokelaer $ "

from qshot.qt.QtCore import QObject,Qt,SIGNAL,QTimer
from qshot.qt.QtGui import (QMainWindow,QLabel,QToolBar,
                            QAction,QIcon,QSlider,
                            QPixmap,QSpinBox)
import qshot.icons2 as qicons2

#import icons_rc

def clone_action (ref_action, clone) :
	clone.setText(ref_action.text() )
	clone.setIcon(ref_action.icon() )
	clone.setToolTip(ref_action.toolTip() )
	clone.setShortcuts(ref_action.shortcuts() )

class FramePlayer(QMainWindow):
	"""
	Play an image sequence as a series of QPixmap.
	"""
	def __init__ (self, parent = None) :
		QMainWindow.__init__(self,parent)

		self._pix_no_frames = QPixmap(":/image/forbidden.png")
		self.CURRENT_PLAYING = -1

		self._pixmaps = [] #list of frame
		self._frames = []
		self._current_frame = None #currently displayed frame

		self._timer = QTimer() #used to animate the display
		self._timer.setInterval(40)
		QObject.connect(self._timer,SIGNAL("timeout()"),self.step)

		self._view = QLabel() #widget used to display the current frame
		#self.setCentralWidget(self._view)

		widget = QtGui.QWidget(self)
		self.setCentralWidget(widget)
		layout = QtGui.QVBoxLayout(widget)
		layout.addWidget(self._view)

		#UI
		self._menu = QtGui.QMenu(self)
		#self._action_bar = self.addToolBar("movie")
		self._slider_bar = QToolBar("slider")
		self._slider_bar.setMovable(False)
		self.addToolBar(Qt.BottomToolBarArea,self._slider_bar)

		#close
		self._action_close = QAction("close",self)
		self._action_close.setShortcut("Escape")
		self._menu.addAction(self._action_close)
		QObject.connect(self._action_close,
		                SIGNAL("triggered(bool)"),
		                self.close_window)

		self._menu.addSeparator()

		#clear frames
		self._action_clear = QAction("Clear",self)
		self._menu.addAction(self._action_clear)
		QObject.connect(self._action_clear,
		                SIGNAL("triggered(bool)"),
		                self.clear_frames)

		self._menu.addSeparator()

##		#stop play/pause step
##		self._action_stop =self._slider_bar.addAction("stop")
##		self._action_stop.setIcon(QIcon(":image/stop.png") )
##		QObject.connect(self._action_stop,
##		                SIGNAL("triggered(bool)"),
##		                self.stop)
##		self._menu.addAction(self._action_stop)

		self._action_play = QAction("Play",self)
		self._action_play.setIcon(QIcon(":image/play.png") )
		self._action_play.setShortcut("Space")
##		self._slider_bar.addAction(self._action_play)

		self._action_pause = QAction("Pause",self)
		self._action_pause.setIcon(QIcon(":image/pause.png") )
		self._action_pause.setShortcut("Space")
##		self._slider_bar.addAction(self._action_pause)

		self._toggle_running = self._slider_bar.addAction("Toggle")
		QObject.connect(self._toggle_running,
		                SIGNAL("triggered(bool)"),
		                self.toggle_running)
		self._menu.addAction(self._toggle_running)

		self._action_step = QAction("Step",self)
		self._action_step.setIcon(QIcon(":image/step.png") )
		self._action_step.setShortcut("Ctrl+Space")
		QObject.connect(self._action_step,
		                SIGNAL("triggered(bool)"),
		                self.step)
##		self._slider_bar.addAction(self._action_step)
		self._menu.addAction(self._action_step)

##		self._action_bar.addSeparator()
		self._menu.addSeparator()

		#loop
##		self._action_loop = self._action_bar.addAction("loop")
##		self._action_loop.setCheckable(True)
##		self._action_loop.setChecked(True)
##		self._action_loop.setIcon(QIcon(":image/loop.png") )
##		self._menu.addAction(self._action_loop)
##
##		QObject.connect(self._action_loop,
##		                SIGNAL("triggered(bool)"),
##		                self._loop_changed)
##
##		#fps
##		self._fps_edit = QSpinBox()
##		self._fps_edit.setRange(1,99)
##		self._fps_edit.setSuffix(" fps")
##		self._fps_edit.setValue(25)
##		self._action_bar.addWidget(self._fps_edit)
##
##		QObject.connect(self._fps_edit,
##		                SIGNAL("valueChanged(int)"),
##		                self._fps_changed)

		self._slider_bar.addAction(self._action_clear)
		fuckWhore = QtGui.QPushButton('t')
		fuckWhore.setFixedWidth(20)
		fuckWhore.setMenu(self._menu)
		self._slider_bar.addWidget(fuckWhore)

		#slider
		self._frame_slider = QSlider(Qt.Horizontal)
		self._frame_slider.setStyleSheet(STYLESHEET)
		self._slider_bar.addWidget(self._frame_slider)
		QObject.connect(self._frame_slider,
		                SIGNAL("valueChanged(int)"),
		                self._current_frame_changed)

		#self._action_bar.hide()

		#init GUI
		#self.pause()
		#self.set_frames([])

	def close_window (self) :
		self.pause()
		self.window().close()

	############################################
	#
	#	frame management
	#
	############################################
	def clear_frames (self) :
		"""Clear the list of frames
		"""
		self.stop()
		self._first_frame = self._pixmaps[0]
		self.set_frames([])

	def set_current_frame (self, ind) :
		"""Set the index of the frame to be displayed

		:Parameters:
		 - `ind` (int) - index of the frame to display
		"""
		self._frame_slider.setValue(ind)

	def _current_frame_changed (self, ind) :
		self._current_frame = ind
		self.update_pix()

	def load_imseq(self, i):
		self.CURRENT_PLAYING = i
		self.set_frames(self._playlist[i])

	def set_frames (self, frames) :
		"""Set frame names

		:Parameters:
		 - `frames` (list of str or QPixmap) - list of pixmap or frame path
		"""
		self.stop()
		self._frames = frames
		self._pixmaps = []
		#self._frame_to_pixmap(frames[0])
		for fr in frames:
			pixmap = QPixmap(fr)
			pixmap = pixmap.scaled(720, 480, Qt.KeepAspectRatio, Qt.SmoothTransformation)
			self._pixmaps.append(pixmap)
		self.nb_frame_changed()

	def _frame_to_pixmap(self, path):
		pixmap = QPixmap(path)
		pixmap = pixmap.scaled(720, 480, Qt.KeepAspectRatio, Qt.SmoothTransformation)
		self._pixmaps.append(pixmap)


	def append_frame (self, frame) :
		"""Append a new frame at the end of current list

		:Parameters:
		 - `frame` (str or QPixmap) - filename or pixmap
		"""
		self._pix.append(QPixmap(frame) )
		self.nb_frame_changed()

	def update_pix (self) :
		"""Change currently displayed frame
		"""
		if self._current_frame is None :
			self._view.setPixmap(self._pix_no_frames)
		else :
			if self._pixmaps:
				self._view.setPixmap(self._pixmaps[self._current_frame])
			else:
				self._view.setPixmap(self._first_frame)

	def nb_frame_changed (self) :
		"""Function to call when the number of frame has changed
		"""
		if len(self._pixmaps) == 0 :
			pass
##			self._current_frame = None
##			for ob in (self._frame_slider,self._action_bar,
##			           self._action_stop,self._action_step,
##			           self._toggle_running,self._fps_edit,
##			           self._action_loop) :
##				ob.setEnabled(False)
##			#self._menu.setEnabled(False)

		else :
			self._frame_slider.setRange(0,len(self._pixmaps) - 1)
##			for ob in (self._frame_slider,self._action_bar,
##			           self._action_stop,self._action_step,
##			           self._toggle_running,self._fps_edit,
##			           self._action_loop) :
##				ob.setEnabled(True)
##			#self._menu.setEnabled(True)

			if self._current_frame is None :
				self._current_frame = 0
			else :
				self._current_frame = min(self._current_frame,len(self._pixmaps) )

		self.update_pix()

	############################################
	#
	#	accessors
	#
	############################################
	def set_loop (self, loop) :
		"""Set animation to loop

		:Parameters:
		 - `loop` (bool) - if True animation will restart from start each time
		                   the end is reached
		"""
		self._action_loop.setChecked(loop)

	def _loop_changed (self, loop) :
		pass

	def set_cut(self, index): # not really implemented except for single cut
		if isinstance(index, bool):
			index = self.CURRENT_PLAYING + 1
		self.CURRENT_PLAYING = index
		if self.CURRENT_PLAYING == len(self._playlist)-1:
			self.load_imseq(0)
		else:
			self.load_imseq(self.CURRENT_PLAYING + 1)


	def set_fps (self, fps) :
		"""Set number of frame per second

		:Parameters:
		 - `fps` (int)
		"""
		self._fps_edit.setValue(fps)

	def _fps_changed (self, fps) :
		self._timer.setInterval(int(1000. / fps) )

	############################################
	#
	#	animate
	#
	############################################
	def stop (self) :
		self.pause()
		self.set_current_frame(0)
		self.update_pix()

	def step (self) :
		next_frame = self._current_frame + 1
		if next_frame == len(self._pixmaps) :
			if 1:#self._action_loop.isChecked() :
				self.set_current_frame(0)
				self.update_pix()
			else :
				self.pause()
		else :
			self.set_current_frame(next_frame)
			self.update_pix()

	def toggle_running (self) :
		if self._timer.isActive() :
			self.pause()
		else :
			self.play()

	def play (self) :
		self._action_step.setEnabled(False)
##		self._fps_edit.setEnabled(False)
		clone_action(self._action_pause,self._toggle_running)
		if len(self._frames) > len(self._pixmaps):
			for fr in self._frames:
				self._frame_to_pixmap(fr)
		self._timer.start()

	def pause (self) :
		self._timer.stop()
		self._action_step.setEnabled(True)
##		self._fps_edit.setEnabled(True)
		clone_action(self._action_play,self._toggle_running)

if __name__=='__main__':
	import sys

	from PyQt4 import QtGui
	app = QtGui.QApplication(sys.path)
	mainWidget = QtGui.QWidget()
	layout = QtGui.QVBoxLayout(mainWidget)
	player = FramePlayer()
	layout.addWidget(player)


	mainWidget.show()

	playlist = []
	for p in (
	    r'C:\QVISTEN\solan2\footage\q009.0\shots\q009.0_s003.0\take\q009-0_s003-0.dgn\q009-0_s003-0_Take_anim1-t1\q009-0_s003-0_anim1-t1_feed\hq',
	    r'C:\QVISTEN\solan2\footage\q009.0\shots\q009.0_s004.0\take\q009-0_s004-0.dgn\q009-0_s004-0_Take_anim1-t1\q009-0_s004-0_anim1-t1_feed\hq',
	    r'C:\QVISTEN\solan2\footage\q009.0\shots\q009.0_s006.0\take\q009-0_s006-0.dgn\q009-0_s006-0_Take_anim1-t1\q009-0_s006-0_anim1-t1_feed\hq',
	    r'C:\QVISTEN\solan2\footage\q009.0\shots\q009.0_s007.0\take\q009-0_s007-0.dgn\q009-0_s007-0_Take_anim1-t1\q009-0_s007-0_anim1-t1_feed\hq',
	    r'C:\QVISTEN\solan2\footage\q009.0\shots\q009.0_s009.0\take\q009-0_s009-0.dgn\q009-0_s009-0_Take_anim1-t1\q009-0_s009-0_anim1-t1_feed\hq',
	    r'C:\QVISTEN\solan2\footage\q009.0\shots\q009.0_s010.0\take\q009-0_s010-0.dgn\q009-0_s010-0_Take_anim1-t1\q009-0_s010-0_anim1-t1_feed\hq',
	    r'C:\QVISTEN\solan2\footage\q009.0\shots\q009.0_s011.0\take\q009-0_s011-0.dgn\q009-0_s011-0_Take_anim1-t1\q009-0_s011-0_anim1-t1_feed\hq',
	    r'C:\QVISTEN\solan2\footage\q009.0\shots\q009.0_s012.0\take\q009-0_s012-0.dgn\q009-0_s012-0_Take_anim1-t1\q009-0_s012-0_anim1-t1_feed\hq'):
		from qshot import Path
		frames = Path(p).files('*.jpg')
		frames = map(str, frames)
		frames = map(lambda i: frames[i],filter(lambda i: i%2 == 0,range(len(frames))))
		playlist.append(frames)

	player._playlist = playlist
	player.set_cut(0)

	app.exec_()




