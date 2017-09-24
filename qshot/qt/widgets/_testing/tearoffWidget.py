from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons2

class TearoffWidget(QtGui.QWidget):
	signal_window_torn_off = QtCore.pyqtSignal()
	signal_restore_panel = QtCore.pyqtSignal()

	def __init__(self, parent,
	             name = '',
	             iconMargin_x=10,
	             iconMargin_y=10):
		assert parent is not None
		super(TearoffWidget, self).__init__(parent)
		self._window = None
		self._name = name
		self._defaultParent = parent
		self._tornOff = False
		self.iconMargin_x = iconMargin_x
		self.iconMargin_y = iconMargin_y
		self._icon = qicons2.gui.open_in_new_window.getQPixmap()

	def _clickAreaRect( self ):
		rect = self.rect()
		return QtCore.QRect(rect.width() - 10 - self.iconMargin_x,
		                    rect.y() + self.iconMargin_y,
		                    rect.width(), rect.height())

	def paintEvent( self, event):
		if not self._tornOff:
			painter = QtGui.QPainter()
			painter.begin(self)

			clickArea = self._clickAreaRect()
			painter.drawPixmap(clickArea.x(), clickArea.y()+4, self._icon)
			painter.end()

		super(TearoffWidget, self).paintEvent(event)

	def mouseReleaseEvent(self, event):
		if self._clickAreaRect().contains(event.pos()):
			print 'mouseReleaseEvent', event.pos()
			self.tearOff()#(event.pos())
			event.accept()
		else:
			event.ignore()

	def tearOff(self):
		if not self._window:
			self._window = TornOffPanelWindow(self.parent())
			self._window.signal_closed.connect(self.restore)
			self._window.resize(self.width(), self.height())
			self._window.move(self.mapToGlobal(QtCore.QPoint(self.rect().x()+50,
			                                                 self.rect().y()+10)))
			if self._name:
				self._window.setWindowTitle(self._name)

			#self._window.closeEvent = self.restore

		self._tornOff = True
		self._window.setCentralWidget(self)
		self._window.show()

		# the signal_window_torn_off signal must be set on child TabWidget class
		self.signal_window_torn_off.emit()

	def restore(self):
		self._tornOff = False
		self._defaultParent.layout().addWidget(self)


class TornOffPanelWindow(QtGui.QMainWindow):
	signal_closed = QtCore.pyqtSignal()

##	def __init__(self, parent):
##		super(TornOffPanelWindow, self).__init__(parent)
##		self.resize(800, 600)

	def closeEvent(self, event):
		self.hide()
		self.signal_closed.emit()
		event.ignore()

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	widget = QtGui.QWidget()
	layout = QtGui.QVBoxLayout(widget)
	#widget.setLayout(layout)
	tearOff = TearoffWidget(widget, name='TearOffDemo')
	toLayout = QtGui.QVBoxLayout(tearOff)
	toLayout.addWidget(QtGui.QPushButton('hello'))
	#tearOff.setLayout(toLayout)
	layout.addWidget(tearOff)
	widget.show()
	qapp.exec_()