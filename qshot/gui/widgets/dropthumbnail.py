from qshot.qt import QtGui, QtCore, Qt
import qshot.loggers as log
_LOGNAME = log.get_logname(__file__)

class DropThumbnail(QtGui.QPushButton):
	signal_receivedDrop = QtCore.pyqtSignal(list)
	__debug = log.register_logger(_LOGNAME).debug

	def __init__(self, parent=None, setImageOnDrop=True):
		super(DropThumbnail, self).__init__(parent)
		self.__debug('')
		self.id = -666
		self.path = None
		self.setImageOnDrop = setImageOnDrop

		self.setMinimumWidth(292)
		self.setMinimumHeight(165)
		self.setMaximumHeight(292)
		self.setMaximumWidth(165)
		self.setAcceptDrops(True)
		self.setIconSize(QtCore.QSize(290, 163))

	def setImage(self, path):
		self.__debug('')
		self.path = path
		#image = QtGui.QImage(QtGui.QPixmap(path))
		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(path))
		self.setIcon(icon1)
		print 'processEvents 84878'
		QtGui.QApplication.processEvents()
		print 'processEvents 84878 done'

	def getValue(self):
		return self.path

	def dragEnterEvent(self, event):
		if event.mimeData().hasUrls:
			url = str(str(event.mimeData().urls()[0]))
			event.accept()
		else:
			event.ignore()

	def dragMoveEvent(self, event):
		event.accept()

	def dropEvent(self, event):
		self.__debug('')
		urls = event.mimeData().urls() # tests the actual presence of an url in the mimeData
		l = []
		for url in event.mimeData().urls(): # todo: fix unicode errors w strangely named files
			l.append(url.toLocalFile()) # url.toEncoded()

		self.signal_receivedDrop.emit(l) # @30i90edi

		if self.setImageOnDrop:
			self.setImage(l[0])

if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = DropThumbnail()
	widget.show()
	app.exec_()