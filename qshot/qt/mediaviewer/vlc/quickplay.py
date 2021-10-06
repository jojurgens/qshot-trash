from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.mediaviewer.vlc import PlayerWidget

class PopupPlayer(QtGui.QMainWindow):
	"""A simple Media Player using VLC and Qt
	"""
	closed =  QtCore.Signal()

	defaultSize = (1200, 800)
	position = None
	maximized = False
	audioVolume = 50

	def __init__(self, parent, app):
		super(PopupPlayer, self).__init__(parent)

		widget = PlayerWidget(self, app)
		self.setCentralWidget(widget)
		self.player = widget

		self.resize(*self.defaultSize)
		if self.position:
			self.move(self.position.x(), self.position.y())
		if self.maximized:
			self.showMaximized()

	def setMovie(self, path):
		built = self.player.mediaPlayer is not None
		self.player.openFile(path)
		if not built:
			self.player.mediaPlayer.audio_set_volume(self.audioVolume)
			self.player.gui.volumeSlider.setValue(self.audioVolume)

	def keyPressEvent(self, event):
		if event.key() == Qt.Key_Escape:
			self.close()
		elif event.key() == Qt.Key_Q:
			self.close()
		super(PopupPlayer, self).keyPressEvent(event)

	def destroyPlayer(self):
		self.player.destroyInstance()
		self.__class__.defaultSize = (self.width(), self.height())
		self.__class__.audioVolume = self.player.audioVolume
		self.__class__.position = self.pos()
		self.closed.emit()

	def closeEvent(self, e):
		self.__class__.maximized = self.isMaximized()
		if self.maximized:
			self.showNormal()
		self.destroyPlayer()
		super(PopupPlayer, self).closeEvent(e)