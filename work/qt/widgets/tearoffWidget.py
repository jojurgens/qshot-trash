from __future__ import print_function
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons2

class TearoffWidget(QtGui.QWidget):
	signal_window_torn_off = QtCore.pyqtSignal()
	signal_restore_panel = QtCore.pyqtSignal()

	def __init__(self, parent=None,
	             name = '',
	             iconMargin_x=10,
	             iconMargin_y=10):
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
			print('mouseReleaseEvent', event.pos())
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
	widget.resize(300,200)
	widget.show()
	qapp.exec_()



# Older code found in qt/widgets/deprecated
# This seems to be the Qshot 2 code - not sure if any of this is needed, but
# keep it so we don't forget about it
'''
if SPLITTABWIDGET:
	class _tearOffableTabWidget_base(SplitTabWidget):
		#def tabBar(self):
		#	pass
		def setDocumentMode(self, x):
			pass
else:
	class _tearOffableTabWidget_base(qshot.qt.widgets.stateful.StatefulTabWidget):
		pass


class TearOffableTabWidget(_tearOffableTabWidget_base):
	"""
	Tabwidget that can be torn off to a new window. Has a tearoff button
	in the upper right corner."""
	# A similar class exists in qshot.qt.widgets.tearoffWidget
	signal_window_torn_off = QtCore.pyqtSignal()
	signal_restore_panel = QtCore.pyqtSignal()
	__debug = loggers.register_logger(_LOGNAME+'.EntityTabWidget').debug

	def __init__(self, parent, objectName='',
	             reparentMyself = True,
	             hideOnTearOff = None,
	             parentLayout = None,
	             positionInLayout = None,
	             paintTearoffButton = True):
		self.__debug('')
		self._window = None
		self._tornOff = False
		self._beingTornOff = False
		self._reparentMyself = reparentMyself
		self._hideOnTearOff = hideOnTearOff
		self._parentLayout = parentLayout
		self._positionInLayout = positionInLayout
		self._paintTearoffButton = paintTearoffButton

		self._icon = qicons.gui.open_in_new_window.QPixmap
		super(TearOffableTabWidget, self).__init__(parent, objectName)

		if not SPLITTABWIDGET:
			self.setDocumentMode(False)

	def setDisabled(self, state):
		self.__debug('')
		for code, widget in self.tabs.items():
			if hasattr(widget, 'clear'):
				widget.clear()
			else:
				print 'tab no clear:', code

	def _clickAreaRect(self):
		rect = self.rect()
		c = self.clik
		return QtCore.QRect(rect.width()+c[0], rect.y()+c[1], c[2], c[3])

	clik = [-35, 0, 30, 20]

	def paintEvent(self, event):
		if not self._tornOff and self._paintTearoffButton:
			mousePos = QtGui.QCursor.pos()
			painter = QtGui.QPainter()
			painter.begin(self)
			clickArea = self._clickAreaRect()
##			if clickArea.contains(mousePos):
##				painter.fillRect(clickArea, QtGui.QColor('yellow'))
			painter.drawPixmap(clickArea.x()+10, clickArea.y()+4, self._icon)
			painter.end()

		super(TearOffableTabWidget, self).paintEvent(event)

	def _mouseReleased(self, pos):
		clickArea = self._clickAreaRect()
		clickAreaGlobalPoint = self.mapToGlobal(QtCore.QPoint(clickArea.x(), clickArea.y()))
		clickAreaGlobal = QtCore.QRect(clickAreaGlobalPoint.x(), clickAreaGlobalPoint.y(),
		                               clickArea.width(), clickArea.height())
		globalPos = self.mapToGlobal(pos)
		globalPos = QtGui.QCursor.pos()
		print 'TearOffableTabWidget._mouseReleased', clickAreaGlobal, globalPos
		if self._paintTearoffButton and clickAreaGlobal.contains(globalPos):
			self.tearOff()

	def tearOff(self):
		self.__debug('tear off tabWidget')
		self._beingTornOff = True
		if self._hideOnTearOff:
			self._hideOnTearOff.hide()
		if not self._window:
			self._window = TornOffPanelWindow(self.parent(),
		                                      self._WIDGETNAMEX,
		                                      self.size(),
		                                      self.mapToGlobal(self.pos()))
			self._window.signal_closed.connect(self.restore)
		self._tornOff = True
		self._window.setCentralWidget(self)
		self._window.show()

		# the signal_window_torn_off signal must be set on child TabWidget class
		self.signal_window_torn_off.emit()
		self._beingTornOff = False

	def restore(self):
		self.__debug('restore tabWidget')
		self._beingTornOff = True
		self._tornOff = False
		if self._parentLayout is not None:
			if self._positionInLayout is not None:
				self._parentLayout.insertWidget(self._positionInLayout, self)
			else:
				self._parentLayout.addWidget(self)
		if self._hideOnTearOff:
			self._hideOnTearOff.show()
		self.signal_restore_panel.emit()
		def afterRestore(*x):
			self._beingTornOff = True
		QtCore.QTimer.singleShot(1000, afterRestore)


##	def showMenu(self, position):
##		menu = QtGui.QMenu(self)
##		menu.addAction('Move panel to right')
##		menu.addAction('Tear off panel')
##		menu.addSeparator()
##		menu.addAction('Move Versions tab to right')
##		menu.addAction('Tear off Versions tab')
##
##		quitAction = menu.addAction("Quit")
##
##		action = menu.exec_(self.mapToGlobal(position))a
##		if action == quitAction:
##			QtGui.QApplication.quit()




class TornOffPanelWindow(QtGui.QMainWindow):
	signal_closed = QtCore.pyqtSignal()
	def __init__(self, parent, name, defaultSize=None, defaultPosition=None):
		super(TornOffPanelWindow, self).__init__(parent)
		self.DICT = self.__dict__
		self._WIDGETNAMEX = name+'/TearOffWindow'
		self._defaultSize = defaultSize
		self._defaultPosition = defaultPosition
		self.showHideHack = None

		#self.setInitialGeometry(self._defaultSize)

	def showEvent(self, event):
		try:
			qsettings = QtCore.QSettings(*qshot.__id__)
			settings = qsettings.value('widgets///'+self._WIDGETNAMEX, {})
			if settings.get('geometry'):
				self.restoreGeometry(settings.get('geometry', None))
				self.restoreState(settings.get('state', 1))
			else:
				self.resize(self._defaultSize)
				self.move(self._defaultPosition)
		except:
			print "FAIL TornOffPanelWindow.showEvent 323092"
		self.showHideHack = True
		super(TornOffPanelWindow, self).showEvent(event)

	def closeEvent(self, event):
		self.hide()
		self.signal_closed.emit()
		self.saveSettings()
		self.showHideHack = False
		event.ignore()

	def saveSettings(self):
		qsettings = QtCore.QSettings(*qshot.__id__)
		values = {'geometry': self.saveGeometry(),
				  'state': self.saveState(1),
				  'size': self.size(),
				  'pos': self.pos()}
		qsettings.setValue('widgets///'+self._WIDGETNAMEX, values)
'''