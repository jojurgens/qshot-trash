from __future__ import division
from qshot.qt import QtGui, Qt, QtCore

class ArtLabel(QtGui.QLabel):

	"""
    A QLabel that scales album art images properly.

	http://duganchen.ca/using-pyqt4-to-download-images-from-last-fm/
    """

	def __init__(self, parent):

		""" Initializes the art label. """

		super(ArtLabel, self).__init__(parent)
		self.pixmap = QtGui.QPixmap()
		self.setSizePolicy(QtGui.QSizePolicy.Ignored, QtGui.QSizePolicy.Ignored)
		self.setAlignment(Qt.AlignHCenter | Qt.AlignVCenter)

	def resizeEvent(self, event):

		""" Handles resize events. """

		if not self.pixmap.isNull():
			size = event.size()
			self.refresh(size.width(), size.height())

	def load(self, filename):
		self.pixmap.load(filename)
		self.refresh(self.width(), self.height())

	def refresh(self, width, height):
		pixmapWidth = self.pixmap.width()
		pixmapHeight = self.pixmap.height()

		if pixmapHeight > 0:
			pixmapRatio = pixmapWidth // pixmapHeight
		else:
			pixmapRatio = pixmapWidth

		w = width
		h = height

		if h > 0:
			ratio = w // h
		else:
			ratio = w

		if pixmapRatio < ratio:
			self.setPixmap(self.pixmap.scaledToHeight(h, Qt.SmoothTransformation))
		else:
			self.setPixmap(self.pixmap.scaledToWidth(w, Qt.SmoothTransformation))

if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = ArtLabel(None)
	widget.load(r"C:\qvisten_pipeline\qshot\icons\BigBuckBunny_640.png")
	widget.show()
	app.exec_()