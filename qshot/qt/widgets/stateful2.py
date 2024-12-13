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
from __future__ import print_function, division
from fnmatch import fnmatch

import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.style as qtstyle
from qshot import loggers

_DEBUG_PRINTING = False
def _dbgprint(msg, widget):
	if _DEBUG_PRINTING:
		_dbgprint('*** %s *** %s' % (msg, widget.objectName()))

class StatefulWidget(object):
	_lazyInit = False
	_log = loggers.getLogger(__name__+'.StatefulWidget')

	def __init__(self, parent, app, objectName):
		self._log.nag(objectName)
		if qshot.DEBUGMODE: self.DICT = self.__dict__
		qshot.qt.setStrictObjectName(self, objectName)

		# Subclass may have already connected to app
		if app:
			self.app18 = qshot.connect_app(self, app)
		elif not hasattr(self, 'app18'):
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
		raise RuntimeError('Must be implemented on child class')
		#if not self._settingsApplied:
		#	# gui not finished being built
		#	# I think maybe this can get called prematurely from MainWindow,
		#	# but it's certainly caused a whole bunch of problems, so hopefully
		#	# we can remove this
		#	return
        #
		#data =  {'geometry': self.saveGeometry()}
		#if hasattr(self, 'saveState'):
		#	data['state'] = self.saveState()
		#if isinstance(self, QtGui.QTabWidget):
		#	data['currentIndex'] = self.currentIndex()
		#return data

	def hasState(self):
		"""
		Returns True if settings have been saved for this widget.
		"""
		return self.savedStateSettings() is not None

	def savedStateSettings(self):
		if self.app18.preferences2018: # not qshot._RUNNING_QCLOCK
			return self.app18.preferences2018.get(self.objectName(), None)

	def restoreStateSettingsHoHey(self):
		raise RuntimeError('Must be implemented on child class')
		self._log.nag('')
		if self._settingsApplied:
			# Don't apply settings over and over again -it resets the layout
			# when going back to a previously shown page
			return None

		try:
			settings = self.savedStateSettings()
			if not settings:
				return False
			if 'geometry' in settings:
				self.restoreGeometry(settings['geometry'])
			if 'state' in settings:
				self.restoreState(settings['state'])
				return True
		except Exception as err:
			return False

		self._settingsApplied = True

##	def showEvent(self, event):
##		self._log.nag('Showing '+self.objectName())
##		if not self._settingsApplied:
##			self.restoreStateSettingsHoHey()
##		super(StatefulTabWidget, self).showEvent(event)


class SplitterHandle(QtGui.QSplitterHandle):
	movingSplitterHandle = QtCore.Signal()
	splitterHandleClicked = QtCore.Signal(int, int)
	splitterHandleDoubleClicked = QtCore.Signal(int, int)

	def __init__(self, orientation,  parent):
		super(SplitterHandle, self).__init__(orientation, parent)
		self._paintaDoodle = False

		palette = self.palette()
		self._defaultBrush = palette.window()
		self.setMouseTracking(True)
		self._mouseState = ''
		self._justPressedMouse = None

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
		_dbgprint('PRESS', self)
		self._justPressedMouse = True
		super(SplitterHandle, self).mousePressEvent(event)

	def mouseMoveEvent(self, event):
		if self._justPressedMouse:
			_dbgprint('Moving splitter', self)
			self.movingSplitterHandle.emit()
		self._justPressedMouse = False
		super(SplitterHandle, self).mouseMoveEvent(event)

	def mouseReleaseEvent(self, event):
		self._justPressedMouse = False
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
		base = qtstyle.Colors.base[0]
		wind = qtstyle.Colors.window[0]

		if self._mouseState=='over':
			dotColor = QtGui.QColor(240,240,240)
			bgColor = QtGui.QColor(wind+20,wind+20,wind+20)
		elif self._mouseState=='mouseDown':
			dotColor = QtGui.QColor(255,255,255)
			bgColor = QtGui.QColor(wind+40,wind+40,wind+40)
		else:
			dotColor = QtGui.QColor(160,160,160)
			bgColor = QtGui.QColor(*qtstyle.Colors.window)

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

_super = (StatefulWidget, QtGui.QSplitter) if qshot.qt.QT_VERSION=='PyQt5' \
    else (QtGui.QSplitter, StatefulWidget)
class StatefulSplitter(_super[0], _super[1]):
	# tabpanel.PagePanel is stateful2.StatefulSplitter
	# everyhthing else uses stateful1
	# Looks like difference is mainly in how prefs are saved
	splitterHandleClicked = QtCore.Signal(int, int)
	splitterHandleDoubleClicked = QtCore.Signal(int, int)
	_shittySplitterHackOhNo = QtCore.Signal()

	_log = loggers.getLogger(__name__+'.StatefulSplitter')
	_lazyInit = True

	def __init__(self, parent, app, objectName, stretchFactor=None,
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

		QtGui.QSplitter.__init__(self, parent)
		StatefulWidget.__init__(self, parent, app, objectName)

		self.setOrientation(orientation or Qt.Horizontal)

		# Set initial size with everything collapsed - before applying preferences
		#if self.orientation()==Qt.Vertical:
		#self.setSizes([1, 0])

	def createHandle(self):
		handle = SplitterHandle(self.orientation(), self)
		handle.splitterHandleClicked.connect(
		    lambda index, button: self.splitterHandleClicked.emit(index, button)
		)
		handle.splitterHandleDoubleClicked.connect(
		    lambda index, button: self.splitterHandleDoubleClicked.emit(index, button)
		)
		handle.movingSplitterHandle.connect(self._shittySplitterHackOhNo)
		return handle

	def showEvent(self, event):
		# Only apply settings once gui has been built and we actually need to show
		# this widget, since we will need to know the size of the widget
		if not self._settingsApplied:
			if self.hasState():
				self.restoreStateSettingsHoHey()
				self._ensureSizes()

			elif self._stretchFactor:# and not self.hasState():
				for factor in self._stretchFactor:
					_dbgprint('Set stretchFactor: %s' % str(factor), self)
					self.setStretchFactor(*factor)

			elif self._initialSize not in (None, [None, None]):
				# We've *probably* never shown this widget before, so set to default size
				_dbgprint('fuckt this and set default', self)
				self.setDefaultSize()
		self._settingsApplied = True
		super(StatefulSplitter, self).showEvent(event)

	def _ensureSizes(self):
		sizes1 = self.sizes() # no, don't! this may be wrong unless we call QApplication.processEvents
		sizes = self.savedStateSettings().get('sizes')
		if not sizes:
			return
		newSizes = None
		# Make sure the contents of collapsed pane show if splitters are
		# completely collapsed (so that we can see the tabs if child is a
		# tabWidget. This needs improvement)
		if sizes[0] == 0:
			newSizes = [_MINIMUM_PANE_SIZE,
						sizes[1]-_MINIMUM_PANE_SIZE]
			_dbgprint('Set minimum split 1: %s' % newSizes, self)

		if len(sizes)==2 and sizes[1] == 0:
			newSizes = [sizes[0]-_MINIMUM_PANE_SIZE,
						_MINIMUM_PANE_SIZE]
			_dbgprint('Set minimum split 2: %s' % newSizes, self)

		if sizes[1] < 200:
			# not enough room for the tabBar, jsut collapse (or should we expand?)
			newSizes = [sizes[0]-_MINIMUM_PANE_SIZE,
						_MINIMUM_PANE_SIZE]

			self.setSizes(newSizes)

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

	def statefulWidgetState(self):
		# Fixme: better way to avoid saving splitter state for subtab pages
		if fnmatch(self.objectName(), '*SubTabs*mainSplitter'):
			return

		if not self._settingsApplied:
			return

		# Do NOT save settings if splitter pane is completely collapsed - it will be restored wrongly
		sizes = self.sizes()
		if len(sizes)==1 or sizes[0]==0 or sizes[1]==0:
			return

		settings = {
			'sizes': sizes
			}
		_dbgprint('Save settings: %s' % settings, self)
		return settings

	def restoreStateSettingsHoHey(self, settings=None):
		self._log.nag('')
		if self._settingsApplied:
			# Don't apply settings over and over again -it resets the layout
			# when going back to a previously shown page
			return None

		#try:
		settings = settings or  self.savedStateSettings()
		if not settings:
			return False
		#if 'geometry' in settings:
		#	self.restoreGeometry(settings['geometry'])
		#if 'state' in settings:
		#	self.restoreState(settings['state'])
		#	return True
		sizes = settings.get('sizes')
		if sizes:
			_dbgprint('Set SAVED splitter sizes on %s: %s'
			        % (self.objectName().split('/')[-1], sizes), self)
			self.setSizes(sizes)
		#except Exception as err:
		#	return False

		self._settingsApplied = True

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


_super = (StatefulWidget, QtGui.QTabWidget) if qshot.qt.QT_VERSION=='PyQt5' \
    else (QtGui.QTabWidget, StatefulWidget)
class StatefulTabWidget(_super[0], _super[1]):
	_log = loggers.getLogger(__name__+'.StatefulTabWidget')

	def __init__(self, parent, app, objectName, parentSplitter):
		#if qshot.qt.QT_VERSION=='PyQt5':
		#	StatefulWidget.__init__(self, parent, app, objectName)
		#	QtGui.QTabWidget.__init__(self, parent)
		#else:
		QtGui.QTabWidget.__init__(self, parent)
		StatefulWidget.__init__(self, parent, app, objectName)
		self._beingTornOff = False
		self._expandedSize = None
		self._currentIndex = None
		self._defaultTabSize = 300
		self._tabBarMinimumSize = 27
		self._parentSplitter = parentSplitter
		if parentSplitter:
			# Qload FileList works differently
			parentSplitter._shittySplitterHackOhNo.connect(
				self._shittySplitterHackOhNoItHurts)
			parentSplitter.splitterHandleDoubleClicked.connect(
			    lambda *x: self.toggleCollapse(collapse=True))

		if qshot.qt._PYQT4:
			# Seems QTabBar in PyQt4 has no tabBarClicked signal
			tb = _PyQt4TabBar(self)
			self.setTabBar(tb)
		self.tabBar().tabBarClicked.connect(lambda x: self.toggleCollapse(x)) # StatefulTabWidget
		self.tabBar().setObjectName(self.objectName() + '/tabBar')
		isinstance(self.app18, qshot.core.Application) # WingIde
		#self.toggleCollapse(None, collapse=True)

		## fixme: make initial collapse optional
		#if self.tabPosition() in (QtGui.QTabWidget.West, QtGui.QTabWidget.East):
		#	self.setMaximumWidth(27)
		#else:
		#	self.setMaximumHeight(27)

		# FixMe: When to call restoreStateSettingsHoHey()
		#        No pont doing it yet, because tabs haven't been added

	def restoreStateSettingsHoHey(self):
		if self._beingTornOff: # or qshot._RUNNING_QCLOCK
			return
		settings = self.savedStateSettings()
		if settings:
			self.setCurrentIndex(settings['currentIndex'])
			self._settingsApplied = True
		self._currentIndex = self.currentIndex()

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

	def toggleCollapse(self, index=None, expand=None, collapse=None, force=False):
		splitter = self._parentSplitter
		if not splitter:
			return
		if force:
			# True when user double clicks splitter handle.
			# Works for collapsing, but not for expanding
			switchingTab = False
		else:
			index = index or self.currentIndex()
			switchingTab = self._currentIndex not in (index, None)
			self._currentIndex = index

		tabw = self

		eastWest   = tabw.tabPosition() in (QtGui.QTabWidget.West,  QtGui.QTabWidget.East)
		northSouth = tabw.tabPosition() in (QtGui.QTabWidget.North, QtGui.QTabWidget.South)
		splitterWidth = splitter.width()
		splitterHeight = splitter.height()
		splitterWidthOrHeight = splitter.width() if eastWest else splitter.height()
		tabwCollapsedSize = tabw.tabBar().height() if northSouth else tabw.tabBar().width()
		tabwExpandedSize = self._expandedSize or self._defaultTabSize


		if 1:

			if tabwExpandedSize < 100:
				tabwExpandedSize = self._defaultTabSize

			#if (eastWest and tabwExpandedSize > splitter.width() - 200)\
			#   or (northSouth and tabwExpandedSize > splitter.height() - 200):
			#if tabwExpandedSize > splitter.width() - 200)
			#	tabwExpandedSize = splitter.width() - 200

##			if expand or splitterWidthOrHeight < tabwCollapsedSize+10:
##			    #(eastWest and tabw.width() < tabwCollapsedSize+10)
##			    #or (northSouth and tabw.height() < tabwCollapsedSize+10)):
##				# reveal tabs
##				if eastWest:
##					tabw.setMaximumWidth(12345)
##					tabw.resize(tabwExpandedSize, tabw.height())
##					splitter.setSizes([splitter.width()-tabwExpandedSize,
##						               tabwExpandedSize])
##				else:
##					tabw.setMaximumHeight(12345)
##					tabw.resize(tabwExpandedSize, tabw.height())
##				splitter.setSizes([splitterWidthOrHeight-tabwExpandedSize,
##			                       tabwExpandedSize])
##			else:
##				if switchingTab and not collapse:
##					# user is switching to another tab - do nothing
##					pass
##				else:
##					# User clicked the curent tab, in which case we want to
##					# collapse the parent splitter's pane. Note that we're hiding most of the tabWidget, while
##					# but still showing the tabBar
##					tabw._expandedSize = tabw.width() if eastWest else tabw.width()
##					tabw.setFixedWidth(tabwCollapsedSize)
##					splitterSize = splitter.width() if eastWest else splitter.height()
##					splitter.setSizes([splitterSize-tabwCollapsedSize,
##					                   tabwCollapsedSize])
##
##		return
		if eastWest:
			#if forceInitialCollapse:
			#	# Do this when building guis, in which case Splitter may not be visible yet
			#	tabw.setFixedWidth(20)
			#	splitter.setSizes([splitter.width()-20, 0])
			#	tabw.tabBar()._previousClick = -666
			#else:
			if tabwExpandedSize < 100:
				tabwExpandedSize = self._defaultTabSize

			if tabwExpandedSize > splitter.width() - 200:
				tabwExpandedSize = splitter.width() - 200

			if expand or tabw.width() < tabwCollapsedSize+10:
				# reveal tabs
				tabw.setMaximumWidth(12345)
				tabw.resize(tabwExpandedSize, tabw.height())
				splitter.setSizes([splitter.width()-tabwExpandedSize,
								   tabwExpandedSize])
			else:
				if switchingTab and not collapse:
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
			if tabwExpandedSize > splitter.height() - 200:
				tabwExpandedSize = splitter.height() - 200

			if collapse or tabw.height() > tabwCollapsedSize+10:
				if switchingTab:
					# User is switching to another tab - do nothing
					return
				self._expandedSize = self.height() if northSouth else self.width()
				# reveal tabs
				self._expandedSize = self.height() if northSouth else self.width()
				if northSouth:
					tabw.setMaximumHeight(tabwCollapsedSize+10)
				else:
					tabw.setMaximumWidth(tabwCollapsedSize+10)

				#self.resize(self.width(), tabwCollapsedSize+10)
				#tabw.hide()
				splitter.setSizes([splitter.height()-tabwCollapsedSize,
				                   tabwCollapsedSize])
				#tabw.show()
				#tabw.setMaximumHeight(123456)

			else:
				#if not switchingTab and not collapse:
				#	pass
				#else:
				# User clicked the curent tab, in which case we want to
				# collapse the parent splitter's pane. Note that we're hiding most of the tabWidget, while
				# but still showing the tabBar
				#tabw._expandedSize = tabw.height()
				#tabw.setFixedHeight(tabwCollapsedSize)
				tabw.setMaximumHeight(123456)
				tabSize = self._expandedSize or self._defaultTabSize
				splitter.setSizes([splitter.height()-tabSize,
				                   tabSize])

	def _shittySplitterHackOhNoItHurts(self):
		self._log.nag('oh no')
		northSouth = self.tabPosition() in (QtGui.QTabWidget.North,
		                                    QtGui.QTabWidget.South)
		if northSouth:
			self._log.nag('max height', self.maximumHeight())
			if self.maximumHeight() < 100:
				self.setMaximumHeight(123456)
				self._log.nag('OUCH IN THE SOUTH')
		else:
			self._log.nag('max width', self.maximumWidth())
			if self.maximumWidth() < 100:
				self.setMaximumWidth(123456)
				self._log.nag('OUCH IN THE EAST')




class _PyQt4TabBar(QtGui.QTabBar):
	"""seems QTabBar in PyQt4 has no tabBarClicked signal."""
	tabBarClicked = QtCore.Signal(int) # _StatefulTabBar

	def mouseReleaseEvent(self, e):
		self.tabBarClicked.emit(self.currentIndex())
		super(_PyQt4TabBar, self).mouseReleaseEvent(e)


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
		if hasattr(self._tabWidget, 'tabBarClicked'):
			# QLoad FileList works differently
			# Also note that there is no QTabBar.tabBarClicked signal in PyQt4,
			# so we need to use _PyQt4TabBar with it
			self._tabWidget.tabBarClicked.connect(lambda: self.toggle()) # SplitterManager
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
				tabwExpandedSize = (getattr(tabw, '_expandedSize', None)
				                    or self._defaultTabSize)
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
	import qshot.core
	import qshot.qt.qtwidgets2 as qtw

	class _FakeApp(qshot.core.DemoApplication):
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
		app = qshot.core.DemoApplication(id_2018=['qshot', 'ActivityTabDemo'])
		window = QtGui.QMainWindow(None)
		window.app = app

		splitter = StatefulSplitter(window, app, 'demoSplitter/%s' % tabPosition,
									stretchFactor = [(0,1),(1,0)],
									initialSize = (None, 20))
		window.setCentralWidget(splitter)

		tabw = StatefulTabWidget(window, app,
		                         'demoTabs/%s' % tabPosition, splitter)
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

"""
if qshot.qt._PYQT5:
	# da fok
	class StatefulSplitter(QtGui.QSplitter):
		def __init__(self, parent, *args, **kwargs):
			super(StatefulSplitter, self).__init__(parent)
		def restoreStateSettingsHoHey(self):
			pass


	class StatefulTabWidget(QtGui.QTabWidget):
		def __init__(self, parent, *args, **kwargs):
			super(StatefulTabWidget, self).__init__(parent)
		def restoreStateSettingsHoHey(self):
			pass
"""


if __name__=='__main__':
	qapp = QtGui.QApplication([])
	w = _splitterDemo(QtGui.QTabWidget.East)
	qapp.exec_()
