import sys, os
from qshot.qt import QtCore, QtGui
import qshot.icons2 as qicons
from qshot.qt.phonon import Phonon

SHOWOPTIONS = False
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

class VideoPlayer(QtGui.QWidget):
	def __init__(self, parent, url):
		QtGui.QWidget.__init__(self, parent)
		self.DICT = self.__dict__

		self.setSizePolicy(QtGui.QSizePolicy.Expanding,
				           QtGui.QSizePolicy.Preferred)

		self.setStyleSheet(STYLESHEET)

		if SHOWOPTIONS:
			optionsLayout = QtGui.QHBoxLayout()
			optionsLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
						                            QtGui.QSizePolicy.Fixed))
			optionsLayout.addWidget(QtGui.QCheckBox('Auto Play'))
			optionsLayout.addWidget(QtGui.QPushButton('Tear Off'))
			optionsLayout.addWidget(QtGui.QPushButton('Fullscreen'))

		# add player
		self.player = Phonon.VideoPlayer(Phonon.VideoCategory,self)
		self.player.mediaObject().setTickInterval(100)
		self.player.mediaObject().tick.connect(self.tock)
		self.player.setMaximumWidth(500)

		if url:
			self.setMovie(url)
		#self.player.play()

		# add play button
		self.play_pause = QtGui.QPushButton(self)
		self.play_pause.setFlat(True)
		self.play_pause.setFixedSize(QtCore.QSize(20,20))
		self.play_pause.setIconSize(QtCore.QSize(20,20))
		self.play_pause.setIcon(qicons.film.play_darktheme.getQIcon())
		self.play_pause.clicked.connect(self.togglePlay)
		self.player.mediaObject().stateChanged.connect(self.stateChanged)

		# ad video scrub slider
		self.videoSlider = Phonon.SeekSlider(self.player.mediaObject() , self)
		self.videoSlider.setSingleStep(0.1) # update video a lot while dragging

		# add volume slider
		self.volumeSlider = Phonon.VolumeSlider(self)
		self.volumeSlider.setAudioOutput(self.player.audioOutput())
		self.volumeSlider.setMaximumWidth(100)
		self.player.setVolume(0)

		# add timecode label
		self.status = QtGui.QLabel(self)
		self.status.setAlignment(QtCore.Qt.AlignRight |
				                 QtCore.Qt.AlignVCenter)

		# do self.subLayout thing
		self.topLayout = QtGui.QVBoxLayout(self)
		if SHOWOPTIONS:
			self.topLayout.addLayout(optionsLayout)
		self.topLayout.addWidget(self.player)
		self.subLayout = QtGui.QHBoxLayout()
		self.subLayout.addWidget(self.play_pause)
		self.subLayout.addWidget(self.videoSlider)
		self.subLayout.addWidget(self.volumeSlider)
		self.subLayout.addWidget(self.status)
		self.topLayout.addLayout(self.subLayout)
		self.setLayout(self.topLayout)

		self.setContentsMargins(0,0,0,0)
		self.topLayout.setContentsMargins(0,0,0,0)
		self.subLayout.setContentsMargins(0,0,0,0)


	def togglePlay(self):
		if self.player.mediaObject().state() == Phonon.PlayingState:
			self.player.pause()
		else:
			self.player.play()

	def stateChanged(self, new, old):
		return
		if new == Phonon.PlayingState:
			self.play_pause.setIcon(QtGui.QIcon(':/icons/player_pause.svg'))
		else:
			self.play_pause.setIcon(QtGui.QIcon(':/icons/player_play.svg'))

	def tock(self, time):
		time = time/1000
		h = time/3600
		m = (time-3600*h) / 60
		s = (time-3600*h-m*60)
		self.status.setText('%02d:%02d:%02d'%(h,m,s))
		"""
		MainWindow::MainWindow(QWidget *parent)
			: QMainWindow(parent), ui(new Ui::MainWindow)
		{
			ui->setupUi(this);

			//setup media object
			//
			media = new Phonon::MediaObject();
			media->setCurrentSource(Phonon::MediaSource(QString("C:\\workspace\\sample_mpeg4.mp4")));

			//setup player
			//
			videoPlayer = new Phonon::VideoPlayer(Phonon::VideoCategory);
			videoPlayer->setFixedSize(QSize(400,300));
			videoPlayer->move(1280-400,0);
			videoPlayer->show();
			connect(videoPlayer, SIGNAL(finished()), videoPlayer, SLOT(deleteLater()));
			videoPlayer->play(media->currentSource());

		}
		"""

	def destroyPlayer(self):
		self.player.deleteLater()

		self.player = Phonon.VideoPlayer(Phonon.VideoCategory,self)
		self.player.mediaObject().setTickInterval(100)
		self.player.mediaObject().tick.connect(self.tock)
		self.player.setMinimumHeight(300)
		self.player.setMaximumWidth(500)

		self.player.mediaObject().stateChanged.connect(self.stateChanged)
		self.videoSlider.setMediaObject(self.player.mediaObject())
		self.player.setVolume(0)
		self.topLayout.addWidget(self.player)

	def setMovie(self, url):
		self.url = url
		#self.destroyPlayer()

		source = Phonon.MediaSource(url)
		media = Phonon.MediaObject()
		media.setCurrentSource(source)
		#self.player.load(mediaSource)
		self.player.mediaObject().setCurrentSource(source)
		self.player.play(media.currentSource())
		#self.player.setcu

		#self.player.setMaximumWidth(989898)



def main():
	qapp = QtGui.QApplication(sys.argv)
	window=VideoPlayer(None, 'D:/flaklypa_til_godkjenning_1280x720.mp4')
	window.resize(QtCore.QSize(800,500))
	window.show()
	window.player.play()
	# It's exec_ because exec is a reserved word in Python
	sys.exit(qapp.exec_())

if __name__ == "__main__":
	main()