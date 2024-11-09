from __future__ import print_function
from __future__ import division
import os, sys
from qshot.qt import QtCore, QtGui, Qt
from qshot.qt.launch import launch
import qshot.qt.qthelpers as qth

WINDOW_DRAGBORDER = 15
class MainWindow(QtGui.QMainWindow):

	windowIcon = ''

	def __init__(self, parent=None,
	             title = '',
	             icon = None,
	             splashScreen = None,
		         hideWindowOnClose=False,
		         width=None,
		         height=None,
	             app_id = None,
	             frameLess = False):
		super(MainWindow, self).__init__(parent)
		self._isResizing = False

		if 'maya' in sys.executable:
			splashScreen = None

		if width and height:
			self.resize(width, height)

		self._previousSize = self.width(), self.height()
		self._frameLess = self.width(), self.height()
		self._hideWindowOnClose = hideWindowOnClose
		self._app_id = app_id

		self.setSplashMessage('Build Gui')

		if title:
			self.setWindowTitle(title)

		if icon:
			if not isinstance(icon, QtGui.QIcon):
				icon = QtGui.QIcon(icon)
			self.setWindowIcon(icon)

		if frameLess:
			self.setFrameless()


	@classmethod
	def launch(self, *args, **kwargs):
		return launch(self, *args, **kwargs)

	def show(self):
		'''Kill the splashScreen and show window.'''
		#if hasattr(self, 'splashScreen')  and self.splashScreen:
		#	self.splashScreen.finish(self)

		if self.isVisible():
			return

		self.restoreWindowSettings()

		super(MainWindow, self).show()
		#self.shown = True


	def showEvent(self, event):
		'''Called *after* window is shown'''
		pass


	def closeEvent(self, event):
		'''Triggered when window is closed. If running as child of another
		window or systray, only hides window and ignores close request.'''
		if self._hideWindowOnClose:
			event.ignore()
			self.hide()

		self.settingsWrite()
		super(MainWindow, self).closeEvent(event)


	def setSplashMessage(self, message):
		'''Updates the splash screen message'''
		pass

	def showSplash(self):
		self.splashScreen.showMessage(u'Click me to make me go away!', *self.splashConfig)
		self.splashScreen.show()


	def getName(self):
		return getattr(self, 'name', self.__class__.__name__)


	def textWindow(self):
		window = TextWindow(self.centralwidget, 'adsd')
		window.show()
		return window


	def centerOnScreen(self):
		'''Centers the window on the screen.'''
		# http://bashelton.com/2009/06/pyqt-center-on-screen
		# works by taking the desktop's current resolution and
		# dividing it by 2 to get half of the viewport. Next, it takes half of the
		# window size (including the border) and subtracts that from the viewport
		# half. This provides an origin for the upper-left corner of the window to be
		# located such that the window itself is fully 'centered'.
		resolution = QtGui.QDesktopWidget().screenGeometry()
		self.move((resolution.width() // 2) - (self.frameSize().width() // 2),
			              (resolution.height() // 2) - (self.frameSize().height() // 2))


	def settingsWrite(self):
		if not self._app_id:
			return
		settings = QtCore.QSettings(*self._app_id)
		settings.beginGroup("MainWindow")

		# http://pastebin.com/FCH5Wbk3
		settings.setValue('geometry', self.saveGeometry())
		settings.setValue('state', self.saveState(1))
		settings.setValue("size", self.size())
		settings.setValue("pos", self.pos())
		settings.endGroup()
		return settings


	def restoreWindowSettings(self):
		if not self._app_id:
			return
		settings = QtCore.QSettings(*self._app_id)
		settings.beginGroup("MainWindow")
		geometry = settings.value('geometry', None)
		if geometry:
			self.restoreGeometry(settings.value('geometry', None))
			self.restoreState(settings.value('state', 1))
		settings.endGroup()
		return settings



	def showInformation(self, title, message):
		QtGui.QMessageBox.information(self, title,  message,
		                              QtGui.QMessageBox.Ok)

	def showWarning(self, title, message):
		QtGui.QMessageBox.warning(self, title,  message,
		                          QtGui.QMessageBox.Ok)

	def showError(self, title, message):
		QtGui.QMessageBox.critical(self, title,  message,
		                           QtGui.QMessageBox.Ok)

	def showQuestion(self, title, message):
		reply = QtGui.QMessageBox.question(self,
		                        title, message,
		                        QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                        QtGui.QMessageBox.No)
		return reply==QtGui.QMessageBox.Yes


	def showUnicorn(self, title, message):
		return AngryBobby(self, message='Take already exists')

##class Header:
##
##		def _mousePressEvent(widget, event):
##			if self._parent._unMaximisedSize:
##				event.ignore()
##				return
##			if event.button() == Qt.LeftButton:
##				widget.moving = True
##				widget.offset = event.pos()
##
##		def _mouseMoveEvent(widget, event, parentWindow):
##			if self._parent._unMaximisedSize:
##				# window is maximized; cancel move for now
##				#self._parent.toggleMaximize()
##				event.ignore()
##				return
##			if widget.moving:
##				parentWindow.move(event.globalPos()-widget.offset)
##
##		bar = self.top_navBar_scrollAreaWidgetContents
##		bar.moving = False
##		bar.mouseDoubleClickEvent = self._parent.toggleMaximize
##		bar.mousePressEvent = lambda event: _mousePressEvent(bar, event)
##		bar.mousePressEvent = lambda event: _mousePressEvent(bar, event)
##		bar.mouseMoveEvent = lambda event: _mouseMoveEvent(bar, event, self._parent)

class PrettyUnicorn(QtGui.QDialog):
	def __init__(self, parent, title='Error', message="I'm Angry Now"):
		assert parent is not None
		super(AngryBobby, self).__init__(parent)
		from qshot.gui.ui.angry_error_ui import Ui_Form
		self.gui = Ui_Form()
		self.gui.setupUi(self)
		self.gui.message.setTextInteractionFlags(Qt.TextSelectableByMouse)
		import qshot.icons2 as qicons2
		self.gui.unicorn.setPixmap(qicons2.icons.rails_unicorn.getQPixmap())
		self.setWindowIcon(qicons2.icons.rails_unicorn.getQIcon())

		self.setWindowTitle(title)
		self.gui.message.setText(message)
		self.gui.okButton.clicked.connect(self.close)
		self.show()


class FrameLessWindow(MainWindow):


	def setFrameless(self):
		self.setWindowFlags(Qt.FramelessWindowHint)
		self._frameLess = True
		self.resizeEvent = self._frameless_resizeEvent
		#self.event = self._frameless_event
		self.maximize = self._frameless_maximize


	def toggleMaximize(self, *x):
		"""Maximize window; taking Windows taskbar into account."""
		# TODO: move to qt.window
		desktop = QtGui.QApplication.desktop()
		geometry = desktop.screenGeometry(self.gui.widget)
		availableGeometry = desktop.availableGeometry(self.gui.widget)

		if self._unMaximisedSize:
			siz = self._unMaximisedSize
			self.move(siz[2], siz[3])
			self.resize(siz[0], siz[1])
			self._unMaximisedSize = None
		else:
			self._unMaximisedSize = self.width(), self.height(), self.x(), self.y()
			self.move(geometry.x(), geometry.y())
			self.resize(availableGeometry.width(), availableGeometry.height())


	def event(self, event):
		TOOLTIP = False
		if not self._frameLess:
			return super(MainWindow, self).event(event)

		def click_is_within_resize_area(event):
			return event.x() > (self.width() - WINDOW_DRAGBORDER) \
			       or event.y() > (self.height() - WINDOW_DRAGBORDER)

		if event.type() == QtCore.QEvent.MouseButtonPress:
			self._isResizing = click_is_within_resize_area(event)

			self.startResize = self.width(), self.height()
			self.initialSize = self.width()-event.x(), self.height()-event.y()
			self.isResizeing = click_is_within_resize_area(event)
			#event.x(), event.y()
			print('MainWindow.press', event.x(), event.y())

		elif event.type() == QtCore.QEvent.MouseButtonRelease:
			self._isResizing = False

		elif event.type() == QtCore.QEvent.MouseMove:
			if not self._isResizing:
				return super(MainWindow, self).event(event)
			#if self.startResize is None:
			#	return super(MainWindow, self).event(event)
			rect = self.rect()
			width, height = self.width(), self.height()
			x, y = event.x(), event.y()

			resizeWidth = True#(x > width-WINDOW_DRAGBORDER)
			resizeHeight = True# = (y > height-WINDOW_DRAGBORDER)
			self._previousSize = self.width(), self.height()

			if TOOLTIP:
				tooltiptext = ('global X: %04f, global Y: %04f\n'
			                   'start X: %i, start Y: %i\n'
			                   'initialSize X: %i, initialSize Y: %i\n'
			                   'current X: %i, current Y: %i\n'
			                   'width: %i, height: %i\n'
			                   'resizeWidth/Height: %s/%s\n'
			                   'previousSize: %s\n')\
			                   % (event.globalX(), event.globalY(),
			                      self.startResize[0], self.startResize[1],
			                      self.initialSize[0], self.initialSize[1],
			                      x,y,width,height, resizeWidth, resizeHeight, self._previousSize
			                  )
			newWidth = width
			newHeight = height

			widthChange = x - self.initialSize[0]
			#prinxt 'is:',x, 'was:', self.startResize[0], 'change:', widthChange, 'full:',self._previousSize[0]
			#prinxt widthChange, self.initialSize

			if resizeWidth:
				if x < self._previousSize[0]:
					newWidth = newWidth - (self._previousSize[0]-x) + self.initialSize[0]
				elif x > self._previousSize[0]:
					newWidth = newWidth + (x-self._previousSize[0]) + self.initialSize[0]

			if resizeHeight:
				if x < self._previousSize[1]:
					newHeight = newHeight - (self._previousSize[1]-y) + self.initialSize[1]
				elif x > self._previousSize[1]:
					newHeight = newHeight + (y-self._previousSize[1]) + self.initialSize[1]
			self.resize(newWidth, newHeight)

			if TOOLTIP:
				tooltiptext += 'new width/height: %i/%i' % (newWidth, newHeight)
				QtGui.QToolTip.hideText() #Hide the old tooltip, so that it can move
				QtGui.QToolTip.showText(event.globalPos(), tooltiptext, self)
		return super(MainWindow, self).event(event)


	def _frameless_resizeEvent(self, event):
		'''Crazy-ass code to draw rounded corners on window when no titlebar.
		http://stackoverflow.com/a/3127035'''
		super(MainWindow, self).resizeEvent(event)

		image = QtGui.QImage(self.size(), QtGui.QImage.Format_Mono);
		image.fill(0);

		width, height = self.width, self.height

		image.setPixel(0, 0, 1); image.setPixel(1, 0, 1); image.setPixel(2, 0, 1); image.setPixel(3, 0, 1);
		image.setPixel(0, 1, 1); image.setPixel(1, 1, 1);
		image.setPixel(0, 2, 1);
		image.setPixel(0, 3, 1);

		image.setPixel(width() - 4, 0, 1); image.setPixel(width() - 3, 0, 1);
		image.setPixel(width() - 2, 0, 1); image.setPixel(width() - 1, 0, 1);
		image.setPixel(width() - 2, 1, 1); image.setPixel(width() - 1, 1, 1);
		image.setPixel(width() - 1, 2, 1);
		image.setPixel(width() - 1, 3, 1);

		image.setPixel(0, height() - 4, 1);
		image.setPixel(0, height() - 3, 1);
		image.setPixel(0, height() - 2, 1); image.setPixel(1, height() - 2, 1);
		image.setPixel(0, height() - 1, 1); image.setPixel(1, height() - 1, 1); image.setPixel(2, height() - 1, 1); image.setPixel(3, height() - 1, 1);

		image.setPixel(width() - 1, height() - 4, 1);
		image.setPixel(width() - 1, height() - 3, 1);
		image.setPixel(width() - 2, height() - 2, 1); image.setPixel(width() - 1, height() - 2, 1);
		image.setPixel(width() - 4, height() - 1, 1); image.setPixel(width() - 3, height() - 1, 1); image.setPixel(width() - 2, height() - 1, 1); image.setPixel(width() - 1, height() - 1, 1);

		try:
			self.setMask(QtGui.QBitmap(image))
		except Exception as err:
			print('PySide ERROR: ', str(err))

	def _frameless_maximize(self):
		# http://stackoverflow.com/questions/7269008/qt-win-showmaximized-overlapping-taskbar-on-a-frameless-window
		super(MainWindow, self).maximize()


if __name__=='__main__':
	win = FrameLessWindow.launch(app_id=('x','y'))