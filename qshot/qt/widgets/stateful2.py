"""
This was supposed to contain a collection of Qt widgets that save and
restore their state automatically. But actually, at this point it's just a
QSplitter and QTabWidget, where size of splitter panes are saved/restored,
and you can click the tabs to expand or collapse the pane containing the
TabWidget, while still showing the tabs when it's collapsed

We'll clean this up a bit pretty soon (2022-08), but just did a major
refactor, so we're keeping some old trash - as well as the older version
of this module - stateful.py
"""
from __future__ import print_function
from __future__ import division
import sys, time
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.style as qtstyle
from qshot import loggers

class StatefulWidget(object):
	_objectNames = []
	_lazyInit = False
	_log = loggers.getLogger(__name__+'.StatefulWidget')

	def __init__(self, parent, app, objectName2018):
		self._log.debug(objectName2018)
		self.DICT = self.__dict__

		if not objectName2018:
			raise qshot.exc.ArgumentError('objectName2018 cannot be empty')
		if objectName2018 in self._objectNames:
			raise qshot.exc.ArgumentError("A stateful widget named '%s' already exists" % objectName2018)

		self._OBJECTNAME = objectName2018
		self.setObjectName(objectName2018)

		# Subclass may have already connected to app
		if not hasattr(self, 'app18'):
			self.app18 = qshot.connect_app2018(self)
		self._settingsApplied = False

	def __repr__(self):
		cls = str(self.__class__).split("'")
		return "<%s '%s' object at %s>" % (cls[1], self.objectName(), hex(id(self)))

	def __enter__(self):
		return self

	def __exit__(self, *x):
		pass

	def statefulWidgetState(self):
		if not self._settingsApplied:
			# gui not finished being built
			# I think maybe this can get called prematurely from MainWindow,
			# but it's certainly caused a whole bunch of problems, so hopefully
			# we can remove this
			return

		data =  {'geometry': self.saveGeometry()}
		if hasattr(self, 'saveState'):
			data['state'] = self.saveState()
		if isinstance(self, QtGui.QTabWidget):
			data['currentIndex'] = self.currentIndex()
		return data

	def hasState(self):
		"""
		Returns True if settings have been saved for this widget. If not, you can
		chose to apply default settings that will subsequently be saved and used
		the next time the widgets is built."""
		return self.savedPreferences() is not None

	def savedPreferences(self):
		if not qshot._RUNNING_QCLOCK2:
			return self.app18.preferences2018.get(self.objectName(), None)

	def applyPreferences(self):
		self._log.nag('')
		if self._settingsApplied:
			# Don't apply settings over and over again -it resets the layout
			# when going back to a previously shown page
			return None
		self._settingsApplied = True

		try:
			settings = self.savedPreferences()
			if not settings:
				return False
			self.restoreGeometry(settings['geometry'])
			if 'state' in settings:
				self.restoreState(settings['state'])
				return True
		except Exception as err:
			return False


class SplitterHandle(QtGui.QSplitterHandle):
	splitterHandleClicked = QtCore.Signal(int, int)
	splitterHandleDoubleClicked = QtCore.Signal(int, int)

	def __init__(self, orientation,  parent):
		super(SplitterHandle, self).__init__(orientation, parent)
		self._paintaDoodle = False

		palette = self.palette()
		self._defaultBrush = palette.window()
		self.setMouseTracking(True)
		self._mouseState = ''

	def enterEvent(self, event):
		self._mouseState = 'over'
		self.repaint()
		super(SplitterHandle, self).enterEvent(event)

	def leaveEvent(self, event):
		self._mouseState = ''
		self.repaint()
		super(SplitterHandle, self).leaveEvent(event)

	def mousePressEvent(self, event):
		self._mouseState = 'mouseDown'
		splitter = self.splitter()
		index = splitter.indexOf(self)
		self.splitterHandleClicked.emit(index, int(event.buttons()))
		self.repaint()
		super(SplitterHandle, self).mousePressEvent(event)

	def mouseReleaseEvent(self, event):
		self._mouseState = 'over' if self.underMouse() else ''
		self.repaint()
		super(SplitterHandle, self).mouseReleaseEvent(event)

	def mouseDoubleClickEvent(self, event):
		super(SplitterHandle, self).mouseDoubleClickEvent(event)
		splitter = self.splitter()
		index = splitter.indexOf(self)
		self.splitterHandleDoubleClicked.emit(index, int(event.buttons()))

	def paintEvent(self, event):
		painter = QtGui.QPainter(self)
		base = qtstyle.colors.BASE_RGB[0]
		wind = qtstyle.colors.WINDOW_RGB[0]

		if self._mouseState=='over':
			dotColor = QtGui.QColor(240,240,240)
			bgColor = QtGui.QColor(wind+20,wind+20,wind+20)
		elif self._mouseState=='mouseDown':
			dotColor = QtGui.QColor(255,255,255)
			bgColor = QtGui.QColor(wind+40,wind+40,wind+40)
		else:
			dotColor = QtGui.QColor(160,160,160)
			bgColor = QtGui.QColor(*qtstyle.colors.WINDOW_RGB)

		r = self.rect()
		w2 = r.width() // 2
		h2 = r.height() // 2

		painter.fillRect(r, bgColor)

		pen = QtGui.QPen(dotColor, 1, Qt.DotLine)
		painter.setPen(pen)
		if self.orientation()==Qt.Horizontal:
			painter.drawLine(2, h2-40, 2, h2+40)
		else:
			painter.drawLine(w2-40, 2, w2+40, 2)

_MINIMUM_PANE_SIZE = 27 # SHould be same as standard tabBar height

class StatefulSplitter(QtGui.QSplitter, StatefulWidget):
	# tabpanel.PagePanel is stateful2.StatefulSplitter
	# everyhthing else uses stateful1
	# Looks like difference is mainly in how prefs are saved
	splitterHandleClicked = QtCore.Signal(int, int)
	splitterHandleDoubleClicked = QtCore.Signal(int, int)

	_log = loggers.getLogger(__name__+'.SplitterHandle')
	_lazyInit = True

	def __init__(self, parent, app, objectName2018, stretchFactor=None,
                 initialSize=None, defaultCollapse=None, orientation=None):
		"""
		STRETCHFACTOR:
		stretch is not the effective stretch factor; the effective stretch factor
		is calculated by taking the initial size of the widget and multiplying it
		with stretch.

		SIZES
		Sets the child widgets respective sizes to the values given in the list.

		If the splitter is horizontal, the values set the widths of each widget
		in pixels, from left to right. If the splitter is vertical, the heights
		of each widget is set, from top to bottom.

		Extra values in the list are ignored. If list contains too few values,
		the result is undefined but the program will still be well-behaved.

		The overall size of the splitter widget is not affected. Instead, any
		additional/missing space is distributed amongst the widgets according to
		the relative weight of the sizes.

		If you specify a size of 0, the widget will be invisible. The size
		policies of the widgets are preserved. That is, a value smaller then the
		minimal size hint of the respective widget will be replaced by the value
		of the hint.
		"""
		self._stretchFactor = stretchFactor
		self._initialSize = initialSize
		#self._collapse = collapse
		QtGui.QSplitter.__init__(self, parent)
		StatefulWidget.__init__(self, parent, app, objectName2018)
		self.setOrientation(orientation or Qt.Horizontal)

		# Set initial size with everything collapsed - before applying preferences
		#if self.orientation()==Qt.Vertical:
		#self.setSizes([1, 0])

	def createHandle(self):
		handle = SplitterHandle(self.orientation(), self)
		handle.splitterHandleClicked.connect(lambda *x: self.splitterHandleClicked.emit(*x))
		handle.splitterHandleDoubleClicked.connect(self.splitterHandleDoubleClicked)
		return handle

	def showEvent(self, event):
		# Only apply settings once gui has been built and we actually need to show
		# this widget, since we will need to know the size of the widget
		if not self._settingsApplied:
			if self.hasState():
				self.applyPreferences()
				sizes = self.sizes()
				# Make sure the contents of collapsed pane show if splitters are
				# completely collapsed (so that we can see the tabs if child is a
				# tabWidget. This needs improvement)
				if sizes[0] == 0:
					self.setSizes([_MINIMUM_PANE_SIZE,
								   sizes[1]-_MINIMUM_PANE_SIZE])
				if len(sizes)==2 and sizes[1] == 0:
					self.setSizes([sizes[0]-_MINIMUM_PANE_SIZE,
								   _MINIMUM_PANE_SIZE])
			elif self._stretchFactor:# and not self.hasState():
				for factor in self._stretchFactor:
					self.setStretchFactor(*factor)
			elif self._initialSize not in (None, [None, None]):
				# We've *probably* never shown this widget before, so set to default size
				self.setDefaultSize()
		self._settingsApplied = True
		super(StatefulSplitter, self).showEvent(event)

	def setDefaultSize(self):
		a, b = self._initialSize
		if not a and not b:
			return
		widgetSize = (self.height() if self.orientation()==Qt.Vertical
		            else self.width())
		if a and not b:
			b = widgetSize-a
		elif b and not a:
			a = widgetSize-b
		if a > widgetSize-50:
			a = widgetSize - 100
		self.setSizes([a, b])
	"""
	def toggle(self, defaultPaneSize=500, force=False):
		return
		sizes = self.sizes()
		if sizes[1] <= _MINIMUM_PANE_SIZE+10:
			self.setSizes([sizes[0] - defaultPaneSize, defaultPaneSize])
		else:
			self.hide()
			self.setSizes([sizes[0] + sizes[1]-_MINIMUM_PANE_SIZE, _MINIMUM_PANE_SIZE])
	"""

class StatefulTabWidget(QtGui.QTabWidget, StatefulWidget):
	_log = loggers.getLogger(__name__+'.SplitterHandle')
	tabBarClicked = QtCore.Signal(int)

	def __init__(self, parent, app, objectName2018):
		QtGui.QTabWidget.__init__(self, parent)
		StatefulWidget.__init__(self, parent, app, objectName2018)
		self.setDocumentMode(True)
		self._beingTornOff = False
		self._currentIndex = None
		self.setTabBar(_StatefulTabBar(self))
		self.tabBar().tabBarClicked.connect(self.toggleCollapse)
		self._tabBarMinimumSize = 20
		isinstance(self.app18, qshot.core.Application) # WingIde
		#self.toggleCollapse(None, collapse=True)

		## fixme: make initial collapse optional
		#if self.tabPosition() in (QtGui.QTabWidget.West, QtGui.QTabWidget.East):
		#	self.setMaximumWidth(27)
		#else:
		#	self.setMaximumHeight(27)

	def applyPreferences2018(self):
		if qshot._RUNNING_QCLOCK2:
			return
		prefs = self.app18.preferences2018.get(self.objectName(), '')
		if not self._beingTornOff and prefs:
			self.setCurrentIndex(prefs['currentIndex'])
			self._settingsApplied = True

	def showEvent(self, event):
		self._log.nag('Showing '+self.objectName())
		if not self._settingsApplied:
			self.applyPreferences2018()
		super(StatefulTabWidget, self).showEvent(event)

	def statefulWidgetState(self):
		return {
			'currentIndex': self.currentIndex()
		}

	def collapsed(self):
		qshot.RAISE_HELL('collapsed')
		if tabw.tabPosition() in (QtGui.QTabWidget.West, QtGui.QTabWidget.East):
			return self.height() <= 30
		else:
			return self.width() <= 30

	def isCollapsed(self):
		qshot.RAISE_HELL('isCollapsed')
		if self.tabPosition() in (QtGui.QTabWidget.West, QtGui.QTabWidget.East):
			return self.width() <= self._tabBarMinimumSize+5
		else:
			return self.height() <= self._tabBarMinimumSize

	def toggleCollapse(self, index, expand=None, collapse=None):
		"""Emits tabBarClicked if user clicked the tab header for the currently selected tab"""
		splitter = self.parent().parent()
		tabw = self
		index = index or self.currentIndex()
		self._defaultTabSize = 300
		changingTab = self._currentIndex not in (index, None)
		self._currentIndex = index
		#self.tabBarClicked.emit(index)
		#forceInitialCollapse = False

		if tabw.tabPosition() in (QtGui.QTabWidget.West, QtGui.QTabWidget.East):
			#if forceInitialCollapse:
			#	# Do this when building guis, in which case Splitter may not be visible yet
			#	tabw.setFixedWidth(20)
			#	splitter.setSizes([splitter.width()-20, 0])
			#	tabw.tabBar()._previousClick = -666
			#else:
			tabwCollapsedSize = tabw.tabBar().width()
			tabwExpandedSize = getattr(tabw, '_expandedSize', self._defaultTabSize)
			if tabwExpandedSize > splitter.width() - 200:
				tabwExpandedSize = splitter.width() - 200

			if expand or tabw.width() < tabwCollapsedSize+10:
				# reveal tabs
				tabw.setMaximumWidth(12345)
				tabw.resize(tabwExpandedSize, tabw.height())
				splitter.setSizes([splitter.width()-tabwExpandedSize,
								   tabwExpandedSize])
			else:
				if changingTab and not collapse:
					# user is switching to another tab - do nothing
					pass
				else:
					# User clicked the curent tab, in which case we want to
					# collapse the parent splitter's pane. Note that we're hiding most of the tabWidget, while
					# but still showing the tabBar
					tabw._expandedSize = tabw.width()
					tabw.setFixedWidth(tabwCollapsedSize)
					splitter.setSizes([splitter.width()-tabwCollapsedSize, tabwCollapsedSize])

		else:
			# same as above - just swapping width and height values and methods
			tabwCollapsedSize = tabw.tabBar().height()
			tabwExpandedSize = getattr(tabw, '_expandedSize', self._defaultTabSize)
			if tabwExpandedSize > splitter.height() - 200:
				tabwExpandedSize = splitter.height() - 200

			if expand or tabw.height() < tabwCollapsedSize+10:
				# reveal tabs
				tabw.setMaximumHeight(12345)
				tabw.resize(tabwExpandedSize, tabw.height())
				splitter.setSizes([tabwExpandedSize,
								   splitter.height()-tabwExpandedSize])
			else:
				if changingTab and not collapse:
					# user is switching to another tab - do nothing
					pass
				else:
					# User clicked the curent tab, in which case we want to
					# collapse the parent splitter's pane. Note that we're hiding most of the tabWidget, while
					# but still showing the tabBar
					tabw._expandedSize = tabw.height()
					tabw.setFixedHeight(tabwCollapsedSize)
					splitter.setSizes([splitter.height()-tabwCollapsedSize, tabwCollapsedSize])


class _StatefulTabBar(QtGui.QTabBar):
	"""Emits tabBarClicked when, you know, someone does that."""
	tabBarClicked = QtCore.Signal(int)
	def __init__(self, parent):
		super(_StatefulTabBar, self).__init__(parent)
		self._previousClick = None

	def mouseReleaseEvent(self, e):
		#"""
		#Emit tabBarClicked when user clicks the currently active tab, so that we
		#can toggle tabWidget visibility upstairs. This doesn't catch the FIRST
		#click properly, but we'll deal with that later"""
		###	print("""_StatefulTabBar.mouseReleaseEvent\n_previousClick: %s\nparentCollapsed: %s""" % (self._previousClick, self.parent().isCollapsed()))
		#if self.parent().isCollapsed(): # access parent, bah
		#	self.tabBarClicked.emit(self.currentIndex())
		#elif (not self._previousClick is None
		#	and self.currentIndex() == self._previousClick):
		#	self.tabBarClicked.emit(self.currentIndex())
		#self._previousClick = self.currentIndex()
		#super(_StatefulTabBar, self).mouseReleaseEvent(e)
		self.tabBarClicked.emit(self.currentIndex())
		super(_StatefulTabBar, self).mouseReleaseEvent(e)


def getStatefulWidgets(topWidget):
	stateful = []
	def recurse_children(widget):
		if isinstance(widget, StatefulWidget):
			stateful.append(widget)

		try:
			for c in widget.children():
				recurse_children(c)
		except:
			pass
	recurse_children(topWidget)
	return stateful

def getStates(topWidget):
	widgets = getStatefulWidgets(topWidget)
	savedata = {}
	for widget in widgets:
		name = widget.objectName()
		if name:
			savedata[name] = widget.statefulWidgetState()
	return savedata

class SplitterManager(QtCore.QObject):
	"""Only used by Qload filelist. Handleds collapsing and expanding the tabpanel in the right splitter"""
	def __init__(self, parent, splitter, tabWidget, defaultTabSize=300, collapsed=False, lazy=False):
		super(SplitterManager, self).__init__(parent)
		assert isinstance(splitter, StatefulSplitter)
		assert isinstance(tabWidget, StatefulTabWidget)
		self._splitter = splitter
		self._tabWidget = tabWidget
		self._defaultTabSize = defaultTabSize
		if not lazy:
			self.setup()
			if collapsed:
				self.toggle(forceInitialCollapse=True)

	def setup(self):
		self._tabWidget.tabBarClicked.connect(lambda: self.toggle())
		self._splitter.splitterHandleClicked.connect(lambda *x: self.splitterHandleClicked())
		self._splitter.splitterHandleDoubleClicked.connect(lambda *x: self.toggle())

	def toggle(self, expand=False, collapse=False, forceInitialCollapse=False):
		# ToDO: Bottom tabs!
		splitter, tabw = self._splitter, self._tabWidget
		if tabw.tabPosition() in (QtGui.QTabWidget.West, QtGui.QTabWidget.East):
			if forceInitialCollapse:
				# Do this when building guis, in which case Splitter may not be visible yet
				tabw.setFixedWidth(20)
				splitter.setSizes([splitter.width()-20, 0])
				tabw.tabBar()._previousClick = -666
			else:
				tabwCollapsedSize = tabw.tabBar().width() + 0
				tabwExpandedSize = getattr(tabw, '_expandedSize', self._defaultTabSize)
				if tabwExpandedSize > splitter.width() - 200:
					tabwExpandedSize = splitter.width() - 200

				if expand or tabw.width() < tabwCollapsedSize+10:
					# reveal tabs
					tabw.setMaximumWidth(12345)
					tabw.resize(tabwExpandedSize, tabw.height())
					splitter.setSizes([splitter.width()-tabwExpandedSize,
									   tabwExpandedSize])
				else:
					# Hide most of tabWidget, showing only the tabBar
					tabw._expandedSize = tabw.width()
					tabw.setFixedWidth(tabwCollapsedSize)
					splitter.setSizes([splitter.width()-tabwCollapsedSize, tabwCollapsedSize])

		elif tabw.height() < 40:
			qshot.RAISE_HELL('Bottom tabs not implemented')

	def splitterHandleClicked(self):
		self._tabWidget.setMaximumWidth(12345)
		self._tabWidget.setMaximumHeight(12345)


def _splitterDemo(tabPosition):
	import qshot.qt.style
	import qshot.core.application
	import qshot.qt.qtwidgets2 as qtw

	class _FakeApp(qshot.core.application.Application):
		pass

	class _Window(QtGui.QMainWindow):
		def __init__(self, parent, app):
			# stateFulWidget needs app
			super(_Window, self).__init__(parent)
			self.app = app

	class DemoButt(qtw.PushButton):
		def __init__(self, parent, text):
			super(DemoButt, self).__init__(parent, text, styleSheet='background-color:darkgreen')
			self._origText = text
		def resizeEvent(self, event):
			self.setText(self._origText+'\n'+str(self.width()))
			super(DemoButt, self).resizeEvent(event)

	def _splitterDemoWindow(tabPosition):
		app = qshot.core.application.Application(id_2018=['qshot', 'ActivityTabDemo'])
		window = QtGui.QMainWindow(None)
		window.app = app

		splitter = StatefulSplitter(window, app, 'demoSplitter/%s' % tabPosition,
									stretchFactor = [(0,1),(1,0)],
									initialSize = (None, 20),
									collapse=True)
		window.setCentralWidget(splitter)

		tabw = StatefulTabWidget(window, app, 'demoTabs/%s' % tabPosition)
		tabw.setTabPosition(tabPosition)
		tabw.setDocumentMode(True)
		for i, name in enumerate(('ONE', 'TWO', 'THREE')):
			butt = DemoButt(tabw, name)
			tabw.addTab(butt, 'Tab %i' % i)

		window.splitterManager = SplitterManager(window, splitter, tabw)
		window.splitterManager.toggle(forceInitialCollapse=True)

		with qtw.Widget() as mainPanelWidget:
			with qtw.VBoxLayout():
				butt = qtw.PushButton('Toggle!', height=60,
									  clicked=window.splitterManager.toggle)
				butt2 = qtw.PushButton('Refresh', height=60,
									  clicked=qshot.refresh)
				qtw.SpacerItem(expandHeight=True)

		splitter.addWidget(mainPanelWidget)
		splitter.addWidget(tabw)

		window.resize(600, 300)
		qshot.qt.style.applyQshotStyle(window)
		window.show()
		return window

	return _splitterDemoWindow(tabPosition)

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	w = _splitterDemo(QtGui.QTabWidget.East)
	qapp.exec_()


