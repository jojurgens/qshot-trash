from __future__ import print_function
import os
from qshot.qt import QtGui, QtCore
from qshot import QT_VERSION

if QT_VERSION.lower()=='pyqt5':
	from PyQt5.phonon import Phonon
elif QT_VERSION.lower()=='pyqt4':
	from PyQt4.phonon import Phonon
else:
	from PySide.phonon import Phonon

class PlayAudioButton(QtGui.QPushButton):
	def __init__(self):
		QtGui.QPushButton.__init__(self, 'Play')
		self.mediaObject = Phonon.MediaObject(self)
		self.audioOutput = Phonon.AudioOutput(Phonon.MusicCategory, self)
		Phonon.createPath(self.mediaObject, self.audioOutput)
		self.mediaObject.stateChanged.connect(self.handleStateChanged)
		self.clicked.connect(self.handleButton)

	def setAudio(self, path, play=False):
		if self.mediaObject.state() == Phonon.PlayingState:
			self.mediaObject.stop()
		#else:
		if path:
			self.setEnabled(True)
			self.mediaObject.setCurrentSource(Phonon.MediaSource(path))
			self.setPlayButtonFilename()
			if play:
				self.mediaObject.play()
		else:
			self.setEnabled(False)
			self.setText('Play')

	def handleButton(self, *x):
		if self.mediaObject.state() == Phonon.PlayingState:
			self.mediaObject.stop()
		else:
			self.mediaObject.play()

	def setPlayButtonFilename(self):
		try:
			path = self.mediaObject.currentSource().fileName()
			fname = os.path.basename(path)
			self.setText('Play ' +fname)
		except:
			self.setText('Play')

	def handleStateChanged(self, newstate, oldstate):
		if newstate == Phonon.PlayingState:
			self.setText('Stop')
		elif newstate == Phonon.StoppedState:
			self.setPlayButtonFilename()

		elif newstate == Phonon.ErrorState:
			source = self.mediaObject.currentSource().fileName()
			print('ERROR: could not play:', source)

if __name__ == '__main__':
	import sys
	qapp = QtGui.QApplication(sys.argv)
	qapp.setApplicationName('Phonon')
	win = Window()
	win.setAudio(r"N:\solan2\editorial\sequences\q349.8\audio\shots\q349.8_s001.0_v001__0000-0073__00-10.wav")
	win.resize(200, 100)
	win.show()
	sys.exit(qapp.exec_())