from qshot.qt import QtCore, QtGui, Qt
import qshot.gui.main as main
from qshot.gui.main import SPLASH
from qshot.gui import misc
import qshot.configg.gui as config_gui
import qshot.gui.header as header
import qshot.icons2 as qicons
WINDOW_DRAGBORDER = 15


class QshotWindow(main.QshotWindow):

	def __init__(self, *args, **kwargs):
		super(QshotWindow, self).__init__(*args, **kwargs)
		self._isResizing = False
		#self._frameLess = self.width(), self.height()

	def setupUi(self, parent):
		# make sure database connection works. This needs to be done here, because
		# this method is called as part of calling the QMainWindow.__init__,
		# and we can't show any error messsage before that has been done
		check_db = misc.test_database_connection(self)
		if not check_db:
			SPLASH.hide()
			self.DATABASE_ERROR = True
			return
		SPLASH.showMessage('Building GUI', True)

		# execute the auto generated Qt Designer UI file

		import qshot.gui.header as header # avoid circular
		self.gui = Header(self, self.APP)#, no_chrome=True
		self.gui.signal_command.connect(self._command_delegator)
		self.gui.setupUi(self)

		self.statusbar_contents = header.StatusBarContents(self, self.statusBar())

		self.setup_pages()
		self.gui.verticalLayout.addWidget(self.pages)

		#-----------------------------------------------------------------------
		self.restoreWindowSettings()
		# ----------------------------------------------------------------------+

		self.setFrameless()


	def setFrameless(self):
		self.setWindowFlags(Qt.FramelessWindowHint)
		self._frameLess = True
		self.resizeEvent = self._frameless_resizeEvent
		#self.event = self._frameless_event
		self.maximize = self._frameless_maximize


	def toggleMaximize(self, restorePosition=True):
		"""Maximize window; taking Windows taskbar into account."""
		# TODO: move to qt.window
		desktop = QtGui.QApplication.desktop()
		geometry = desktop.screenGeometry(self.gui.widget)
		availableGeometry = desktop.availableGeometry(self.gui.widget)

		if self._unMaximisedSize:
			siz = self._unMaximisedSize
			self.resize(siz[0], siz[1])
			if restorePosition:
				self.move(siz[2], siz[3])
			self._unMaximisedSize = None
		else:
			self._unMaximisedSize = self.width(), self.height(), self.x(), self.y()
			self.resize(availableGeometry.width(), availableGeometry.height())
			self.move(geometry.x(), geometry.y())


	def setHalfBitch(self, corner):
		#x,y = QtGui.QCursor().x()
		desktop = QtGui.QApplication.desktop()
		geometry = desktop.screenGeometry(window.gui.widget)
		availableGeometry = desktop.availableGeometry(window.gui.widget)
		window._unMaximisedSize = window.width(), window.height(), window.x(), window.y()

		window.resize(availableGeometry.width()/2, availableGeometry.height())
		if corner=='left':
			window.move(0, 0)
		else:
			window.move(availableGeometry.width()/2, 0)





	def paintEvent(self, event):
		'''Draw border around window if no chrome'''
		# hasnt this been moved to qt.window.MainWindow?

		super(QshotWindow, self).paintEvent(event)

		rect = self.rect()
		x,y,w,h,l,r = rect.x(), rect.y(), rect.width(), rect.height(), \
	        rect.left(), rect.right()
		painter = QtGui.QPainter()

		painter.begin(self)

		border_color = [(30,30,30),(130,130,130)][config_gui.SCHEME=='light']
		pen = QtGui.QPen(QtGui.QColor(*border_color))
		pen.setWidth(1)
		painter.setPen(pen)

		painter.drawLine(x, y, x, h) # left
		painter.drawLine(w-1, y, w-1, h) # right
		painter.drawLine(x, h-1, w, h-1) # bottom

		painter.save()
		painter.restore()


	def event(self, event):
		TOOLTIP = False

		def click_is_within_resize_area(event):
			return event.x() > (self.width() - WINDOW_DRAGBORDER) \
			       or event.y() > (self.height() - WINDOW_DRAGBORDER)

		if event.type() == QtCore.QEvent.MouseButtonPress:
			self._isResizing = click_is_within_resize_area(event)

			self.startResize = self.width(), self.height()
			self.initialNigger = self.width()-event.x(), self.height()-event.y()
			self.isResizeing = click_is_within_resize_area(event)
			#event.x(), event.y()
			print 'MainWindow.press', event.x(), event.y()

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
			                   'nigger X: %i, nigger Y: %i\n'
			                   'current X: %i, current Y: %i\n'
			                   'width: %i, height: %i\n'
			                   'resizeWidth/Height: %s/%s\n'
			                   'previousSize: %s\n')\
			                   % (event.globalX(), event.globalY(),
			                      self.startResize[0], self.startResize[1],
			                      self.initialNigger[0], self.initialNigger[1],
			                      x,y,width,height, resizeWidth, resizeHeight, self._previousSize
			                  )
			newWidth = width
			newHeight = height

			widthChange = x - self.initialNigger[0]
			#prinxt 'is:',x, 'was:', self.startResize[0], 'change:', widthChange, 'full:',self._previousSize[0]
			#prinxt widthChange, self.initialNigger

			if resizeWidth:
				if x < self._previousSize[0]:
					newWidth = newWidth - (self._previousSize[0]-x) + self.initialNigger[0]
				elif x > self._previousSize[0]:
					newWidth = newWidth + (x-self._previousSize[0]) + self.initialNigger[0]

			if resizeHeight:
				if x < self._previousSize[1]:
					newHeight = newHeight - (self._previousSize[1]-y) + self.initialNigger[1]
				elif x > self._previousSize[1]:
					newHeight = newHeight + (y-self._previousSize[1]) + self.initialNigger[1]
			self.resize(newWidth, newHeight)

			if TOOLTIP:
				tooltiptext += 'new width/height: %i/%i' % (newWidth, newHeight)
				QtGui.QToolTip.hideText() #Hide the old tooltip, so that it can move
				QtGui.QToolTip.showText(event.globalPos(), tooltiptext, self)
		return super(QshotWindow, self).event(event)


	def _frameless_resizeEvent(self, event):
		'''Crazy-ass code to draw rounded corners on window when no titlebar.
		http://stackoverflow.com/a/3127035'''
		super(QshotWindow, self).resizeEvent(event)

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
			print 'PySide ERROR: ', str(err)

	def _frameless_maximize(self):
		# http://stackoverflow.com/questions/7269008/qt-win-showmaximized-overlapping-taskbar-on-a-frameless-window
		super(QshotWindow, self).maximize()

	def _setup_dragging(self, *x):
		super(QshotWindow, self)._setup_dragging(noChrome=True)

class Header(header.Header):

	def _setup_chrome(self):
		super(Header, self)._setup_chrome()

		self.window_closeButton.show()
		self.window_minimizeButton.show()
		self.window_maximizeButton.show()

		self.window_minimizeButton.clicked[bool].connect(self._parent.showMinimized)
		self.window_maximizeButton.clicked[bool].connect(self._parent.toggleMaximize)
		self.window_closeButton.setIcon(qicons.gui.windows7_close.getQIcon())
		self.window_minimizeButton.setIcon(qicons.gui.windows7_minimize.getQIcon())
		self.window_maximizeButton.setIcon(qicons.gui.windows7_maximize.getQIcon())

##		maxLeftButton = QtGui.QPushButton()
##		helpButton.setToolTip('Maximize window on left side of monitor')
##		helpButton.setStatusTip('Maximize window on left side of monitor')
##		maxLeftButton.setFlat(True)
##		maxLeftButton.setMaximumSize(QtCore.QSize(16, 16))
##		maxLeftButton.setIcon(qicons2.gui.maximize_window_left.getQIcon())
##		maxLeftButton.clicked.connect(lambda *x: self._parent.setHalfBitch('left'))

##		maxRightButton = QtGui.QPushButton()
##		helpButton.setToolTip('Maximize window on right side of monitor')
##		helpButton.setStatusTip('Maximize window on right side of monitor')
##		maxRightButton.setFlat(True)
##		maxRightButton.setMaximumSize(QtCore.QSize(18, 16))
##		maxRightButton.setIcon(qicons2.gui.maximize_window_right.getQIcon())
##		maxRightButton.clicked.connect(lambda *x: self._parent.setHalfBitch('right'))
##
##		self.horizontalLayout_3.setSpacing(0)
##		self.horizontalLayout_3.insertWidget(1, QtGui.QLabel(' '))
##		self.horizontalLayout_3.insertWidget(1, maxRightButton)
##		self.horizontalLayout_3.insertWidget(1, maxLeftButton)

import qshot.application
class QshotGuiApp(qshot.application.QshotApp):
	def build_gui(self):
		self.window = QshotWindow(None, self, **self.gui_args)


if __name__=='__main__':
	app = QshotGuiApp()
	app.exec_()