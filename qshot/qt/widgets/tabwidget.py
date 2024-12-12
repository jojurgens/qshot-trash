import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.style as qtstyle
from qshot import loggers
import qshot.icons2 as qicons
from qshot.qt.widgets import stateful2

if qshot.TYPE_CHECKING:
	from qshot.gui.pages import _stuff
	from  qshot.core import application, app_2022

class FunkyTabWidgetOld(QtGui.QTabWidget, stateful2.StatefulWidget):
	# Extracting this from stateful2.StatefulTabWidget
	_log = loggers.getLogger(__name__+'.FunkyTabWidgetOld')

	def __init__(
		    self,
			parent, # type: _stuff.EntityPage_mainWidget
		    app, # type: application.Application | app_2022.CoreApp
		    objectName, # type: str
		    parentSplitter = None, # type: stateful2.StatefulSplitter
			enableTearoff = True,
			collapseExpandOnClick = True,
			tearOffCallback = None, # type: callable | None
			restoreCallback = None, # type: callable | None
		):
		QtGui.QTabWidget.__init__(self, parent) # PyQt5 fail
		stateful2.StatefulWidget.__init__(self, parent, app, objectName)

		self._enableTearoff = enableTearoff
		self._tearOffCallback = tearOffCallback
		self._restoreCallback = restoreCallback
		self._beingTornOff = False
		self._window = None # type: TornOffPanelWindow | None

		self._collapseExpandOnClick = collapseExpandOnClick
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
			    lambda index, button: self.toggleCollapse(index, collapse=True))

		tabBar = TabBarWithTearoffButton(self, enableTearoff=enableTearoff)
		self.setTabBar(tabBar)
		tabBar.requestToggleCollapse.connect(self.toggleCollapse)
		tabBar.requestTearOff.connect(self.tearOff)
		tabBar.setObjectName(self.objectName() + '/tabBar')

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

	# ..................................................................................
	# HANDLE TEAROFF....................................................................
	def tearOff(self): # ...............................................................
		#self._log.debug('TearOff disabled')
		#return
		self.tabBar()._isTornOff = True
		self._beingTornOff = True

		if not self._window:
			# fixme: save/restore window position
			pos = self.mapToGlobal(self.pos())
			self._window = TornOffPanelWindow(
				self.parent(), self.objectName(), self.size(), pos
			)
			self._window.signal_closed.connect(self.restore)
		self._is_torn_off = True
		self._window.setCentralWidget(self)
		self._window.show()

		self._beingTornOff = False
		if self._tearOffCallback:
			self._tearOffCallback(self)

	def restore(self):
		self.tabBar()._isTornOff = False
		self._beingTornOff = True
		self._is_torn_off = False
		def afterRestore(*x):
			self._beingTornOff = True
		QtCore.QTimer.singleShot(1000, afterRestore)
		if self._restoreCallback:
			self._restoreCallback(self)

	# ..................................................................................
	# HANDLE EXPAND/COLLAPSE STATE......................................................
	def collapsed(self): # .............................................................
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

	def toggleCollapse(
		     self,
		     index,         # type: int | None
		     expand=None,   # type: bool | None
		     collapse=None, # type: bool | None
		     force=False    # type: bool | None
		):
		if not self._collapseExpandOnClick:
			return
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



if qshot.debug.DEBUGGERI.refactor_tabwidget_collapse:
	from qshot.qt.widgets.tabwidget2 import FunkyTabWidgetNew as FunkyTabWidget
else:
	FunkyTabWidget = FunkyTabWidgetOld


class TabBarWithTearoffButton(QtGui.QTabBar):
	"""seems QTabBar in PyQt4 has no tabBarClicked signal."""
	requestToggleCollapse = QtCore.Signal(int) # _StatefulTabBar
	requestTearOff = QtCore.Signal()

	_icon = qicons.gui.open_in_new_window.QPixmap

	def __init__(self, parent, enableTearoff=True):
		super(TabBarWithTearoffButton, self).__init__(parent)
		self._enableTearoff = enableTearoff
		self._isTornOff = False

	def mouseReleaseEvent(self, event):
		if self._enableTearoff and self._clickAreaRect().contains(event.pos()):
			self.requestTearOff.emit()
		elif not self._isTornOff:
			self.requestToggleCollapse.emit(self.currentIndex())

	def paintEvent( self, event):
		if not self._isTornOff and self._enableTearoff:
			painter = QtGui.QPainter()
			painter.begin(self)

			clickArea = self._clickAreaRect()
			painter.drawPixmap(clickArea.x(), clickArea.y() + 8, self._icon)
			painter.end()

		super(TabBarWithTearoffButton, self).paintEvent(event)

	def _clickAreaRect(self):
		rect = self.rect()
		#if self.tabPosition() == QtGui.QTabWidget.East:
		#	return QtCore.QRect(rect.width() - 45, rect.y(), 30, 50)
		return QtCore.QRect(rect.width() - 20, rect.y(), rect.width(), rect.height())


SAVE_TEAROFF_POS = False
class TornOffPanelWindow(QtGui.QMainWindow):
	signal_closed = QtCore.pyqtSignal()
	def __init__(self, parent, name, defaultSize=None, defaultPosition=None):
		super(TornOffPanelWindow, self).__init__(parent)
		self.APP = qshot.get_app(parent)
		self.DICT = self.__dict__
		self._WIDGETNAMEX = name+'/TearOffWindow'
		self._defaultSize = defaultSize
		self._defaultPosition = defaultPosition
		self.setWindowTitle("Isn't this nice?")

	def showEvent(self, event):
		if SAVE_TEAROFF_POS:
			qsettings = QtCore.QSettings(*qshot.__id__)
			settings = qsettings.value('widgets///'+self._WIDGETNAMEX, {})

			size = settings.get('size', self._defaultSize)
			pos  = settings.get('position', self._defaultPosition)
		else:
			size = self._defaultSize
			pos  = self._defaultPosition

		# todo: Assert that saved position won't be outside visible desktop
		self.move(pos)
		self.resize(size)
		super(TornOffPanelWindow, self).showEvent(event)

	def closeEvent(self, event):
		self.hide()
		self.signal_closed.emit()
		if SAVE_TEAROFF_POS:
			self.saveSettings()
		event.ignore()

	if SAVE_TEAROFF_POS:
		def saveSettings(self):
			qsettings = QtCore.QSettings(*qshot.__id__)
			#size, position =
			values = {
				'size': self.size(),
				'position': self.mapToGlobal(self.pos())
			}
			qsettings.setValue('widgets///'+self._WIDGETNAMEX, values)
