"""
A collection of Qt widgets that save and restore their state automatically.
"""
from __future__ import print_function as _print_function
import sys, time
import qshot
from qshot.qt import QtCore, QtGui, Qt
from qshot.config._stupid_gui_config import look
from qshot.loggers2 import getLogger, getLogName
_LOGNAME = getLogName(__file__)

class StatefulWidget(object):
	_objectNames = []
	_lazyInit = False
	__debug   = qshot.loggers2.getLogger(_LOGNAME+'.StatefulWidget').debug

	def __init__(self, parent, app, objectName2018):
		self.__debug(objectName2018)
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

		#self.preferences2018 = self.app18.preferences2018.get_widget_pref(self)

		self._settingsApplied = False

	def __enter__(self):
		return self

	def __exit__(self, *x):
		pass

	def statefulWidgetState(self):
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
		return self.app18.preferences2018.get(self.objectName(), None)

##	def __qsettings(self):
##		try:
##			return QtCore.QSettings(*qshot.__id__)\
##			       .value('widgets', {}).get(self.objectName2018)
##		except AttributeError:
##			return QtCore.QSettings(*qshot.__id__)\
##			       .value('widgets', {}).get(self.objectName())
##	get_qsettings = qsettings

	def applyPreferences(self):
		self.__debug('')
		if self._settingsApplied:
			# Dont apply settings over and over again -it resets the layout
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
		#self.setFrameShape(QtGui.QFrame.StyledPanel)
		#self.setFrameShadow(QtGui.QFrame.Plain)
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
		base = look.colors.base[0]
		wind = look.colors.window[0]

		if self._mouseState=='over':
			dotColor = QtGui.QColor(240,240,240)
			bgColor = QtGui.QColor(wind+20,wind+20,wind+20)
		elif self._mouseState=='mouseDown':
			dotColor = QtGui.QColor(255,255,255)
			bgColor = QtGui.QColor(wind+40,wind+40,wind+40)
		else:
			dotColor = QtGui.QColor(160,160,160)
			bgColor = QtGui.QColor(*look.colors.window)

		r = self.rect()
		w2 = r.width() / 2
		h2 = r.height() / 2

		painter.fillRect(r, bgColor)

		pen = QtGui.QPen(dotColor, 1, Qt.DotLine)
		painter.setPen(pen)
		if self.orientation()==Qt.Horizontal:
			painter.drawLine(2, h2-40, 2, h2+40)
		else:
			painter.drawLine(w2-40, 2, w2+40, 2)

class StatefulSplitter(QtGui.QSplitter, StatefulWidget):
	# tabpanel.PagePanel is stateful2.StatefulSplitter
	# everyhthing else uses stateful1
	# Looks like difference is mainly in how prefs are saved
	splitterHandleClicked = QtCore.Signal(int, int)
	splitterHandleDoubleClicked = QtCore.Signal(int, int)

	__debug   = qshot.loggers2.getLogger(_LOGNAME+'.SplitterHandle').debug
	_lazyInit = True

	def __init__(self, parent, app, objectName2018, stretchFactor=None,
                 initialSize=None, collapse=False):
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
		self._strethFactor = stretchFactor
		self._initialSize = initialSize
		self._collapse = collapse
		QtGui.QSplitter.__init__(self, parent)
		StatefulWidget.__init__(self, parent, app, objectName2018)

	def createHandle(self):
		handle = SplitterHandle(self.orientation(), self)
		handle.splitterHandleClicked.connect(self.splitterHandleClicked)
		handle.splitterHandleDoubleClicked.connect(self.splitterHandleDoubleClicked)
		return handle

##	def enterEvent(self, event):
##		print( 'enter', self.objectName())
##		for spl in self._instances:
##			spl.setStyleSheet('border: 1px solid transparent;')
##
##		self.setStyleSheet('border: 1px solid yellow;')
##		for c in self.children():
##			if hasattr(c, 'setStyleSheet'):
##				c.setStyleSheet('border: transparent;')
##		super(StatefulSplitter, self).enterEvent(event)
##		QtGui.QApplication.processEvents()
##
##	def leaveEvent(self, event):
##		print( 'leave', self.objectName())
##		self.setStyleSheet('border: 1px solid transparent;')
##		super(StatefulSplitter, self).leaveEvent(event)
##		QtGui.QApplication.processEvents()

	def showEvent(self, event):
		# Only apply settings once gui has been built and we actually need to show
		# this widget, since we will need to know the size of the widget
		if not self._settingsApplied:
			if self._strethFactor:
				for factor in self._strethFactor:
					self.setStretchFactor(*factor)

			if self.hasState():
				self.applyPreferences()
			elif self._initialSize:
				# We've *probably* never shown this widget before, so set to default size
				self.setDefaultSize()
		super(StatefulSplitter, self).showEvent(event)

	def setDefaultSize(self):
		NAME = self.objectName()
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
		self.setSizes([a, b]) # QtGui.QApplication.processEvents()

	def _settings_get(self):
		return super(StatefulSplitter, self)._settings_get()


# Used by movie_widgets, buit doesnt work properly:
##class StatefulSplitter2(StatefulSplitter):
##	"""Trying to improve setting initial size"""
##	#__debug   = qshot.loggers2.getLogger(_LOGNAME+'.SplitterHandle').debug
##	_lazyInit = True
##
##	def __init__(self, parent, objectName2018='', stretchFactor=None,
##                 initialSize=None, collapse=False):
##		self._strethFactor = stretchFactor
##		self._initialSize = initialSize
##		self._collapse = collapse
##		QtGui.QSplitter.__init__(self, parent)
##		StatefulWidget.__init__(self, parent, objectName2018)
##
##	def createHandle(self):
##		return SplitterHandle(self.orientation(), self)
##
##	def showEvent(self, event):
##		# FixMe: restoring state is problematic if window was larger at the time
##		# state was saved than it is now.
##		if not self._settingsApplied and not self.hasState() and self._initialSize:
##			# this currently only works with 2 splitter children
##			a, b = self._initialSize
##			if a and not b:
##				b = self.height()-a
##			elif b and not a:
##				a = self.height()-b
##			if a > self.height()-50:
##				a = self.height() - 100
##			self.setSizes([a, b])
##		elif self._strethFactor:
##			for factor in self._strethFactor:
##				self.setStretchFactor(*factor)
##		use_saved_settings = self._settings_apply()
##		super(StatefulSplitter, self).showEvent(event)
##
##	##	if self._collapse and not use_saved_settings:
##	##		if self.orientation()==Qt.Horizontal:
##	##			try:
##	##				state_horizontal = QtCore.QByteArray('\x00\x00\x00\xff\x00\x00\x00\x00\x00\x00\x00\x02\x00\x00\x00\xe6\x00\x00\x01\x14\x01\x00\x00\x00\x06\x01\x00\x00\x00\x02')
##	##				self.restoreState(state_horizontal)
##	##			except:
##	##				prinxt 'StatefulSplitter: collapse failed'
##
##	def _settings_get(self):
##		return super(StatefulSplitter, self)._settings_get()



##class StatefulFrame(QtGui.QFrame, StatefulWidget):
##	__debug   = qshot.loggers2.getLogger(_LOGNAME+'.SplitterHandle').debug
##
##	def __init__(self, parent, app, objectName2018):
##		QtGui.QFrame.__init__(self, parent)
##		StatefulWidget.__init__(self, parent, parent, app, objectName2018)
##
##	def showEvent(self, event):
##		self.__debug('SHOWEVENT '+str(self))
##		self._settings_apply()
##		super(StatefulFrame, self).showEvent(event)
##
##
##class StatefulScrollArea(QtGui.QScrollArea, StatefulWidget):
##	__debug   = qshot.loggers2.getLogger(_LOGNAME+'.SplitterHandle').debug
##
##	def __init__(self, parent, app, objectName2018):
##		QtGui.QScrollArea.__init__(self, parent)
##		StatefulWidget.__init__(self, parent, app, objectName2018)
##
##	def showEvent(self, event):
##		self.__debug('SHOWEVENT '+str(self))
##		#self._settings_apply()
##		super(StatefulScrollArea, self).showEvent(event)

import qshot.core
class StatefulTabWidget(QtGui.QTabWidget, StatefulWidget):
	__debug = qshot.loggers2.getLogger(_LOGNAME+'.SplitterHandle').debug
	tabBarClicked = QtCore.Signal(int)
	def __init__(self, parent, app, objectName2018):
		QtGui.QTabWidget.__init__(self, parent)
		StatefulWidget.__init__(self, parent, app, objectName2018)
		self.setDocumentMode(look['documentMode'])
		self._beingTornOff = False
		self.setTabBar(_StatefulTabBar(self))
		self.tabBar().mousePressed.connect(self._tabBarClicked)
		self._tabBarMinimumSize = 20
		isinstance(self.app18, qshot.core.Application) # WingIde

	def applyPreferences2018(self):
		prefs = self.app18.preferences2018.get(self.objectName(), '')
		if not self._beingTornOff and prefs:
			self.setCurrentIndex(prefs['currentIndex'])
			self._settingsApplied = True

	def showEvent(self, event):
		self.__debug('SHOWEVENT '+str(self))
		if not self._settingsApplied:
			self.applyPreferences2018()
		super(StatefulTabWidget, self).showEvent(event)

	def statefulWidgetState(self):
		return {'currentIndex': self.currentIndex() }

	def isCollapsed(self):
		if self.tabPosition() in (QtGui.QTabWidget.West, QtGui.QTabWidget.East):
			return self.width() <= self._tabBarMinimumSize+5
		else:
			return self.height() <= self._tabBarMinimumSize

	def _tabBarClicked(self, index):
		"""Emits tabBarClicked if user clicked the tab header for the currently selected tab"""
		self.tabBarClicked.emit(index)

class _StatefulTabBar(QtGui.QTabBar):
	"""Emits mousePressed when, you know, someone does that."""
	mousePressed = QtCore.Signal(int)
	def __init__(self, parent):
		super(_StatefulTabBar, self).__init__(parent)
		self._previousClick = None

	def mouseReleaseEvent(self, e):
		"""
		Emit mousePressed when user clicks the currently active tab, so that we can
		toggle tabWidget visibility upstairs. This doesn't catch the FIRST click properly, but will deal with that later"""
##		print( """_StatefulTabBar.mouseReleaseEvent
##_previousClick: %s
##parentCollapsed: %s""" % (self._previousClick, self.parent().isCollapsed()))
		#if self._previousClick==-666:
		#	self.mousePressed.emit(self.currentIndex())
		if self.parent().isCollapsed(): # access parent, bah
			self.mousePressed.emit(self.currentIndex())
		elif (not self._previousClick is None
			and self.currentIndex() == self._previousClick):
			self.mousePressed.emit(self.currentIndex())
		self._previousClick = self.currentIndex()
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
##		return stateful
##
##	def is_stateful(w):
##		return isinstance(w, qshot.gui.widgets.StatefulWidget)

	recurse_children(topWidget)#, is_stateful)
	return stateful


def getStates(topWidget):
	widgets = getStatefulWidgets(topWidget)
	savedata = {}
	for widget in widgets:
		name = widget.objectName()
		if name:
			savedata[name] = widget._settings_get()
	return savedata

##class SplitterWithTabWidget(QtCore.QObject):
##	def __init__(self, parent, splitter, tabWidget, lazy=False):
##		self


def _togglePanelTest(splitter, tabw, defaultTabSize=400, forceInitialCollapse=False, forceExpand=False):
	import qshot.qt.widgets.stateful2 as stateful2
	reload(stateful2)
	stateful2._doToggle(splitter, tabw, defaultTabSize, forceInitialCollapse, forceExpand)

def _doToggle(splitter, tabw, defaultTabSize=400, forceInitialCollapse=False, forceExpand=False):
	isinstance(splitter, QtGui.QSplitter)
	isinstance(tabw, QtGui.QTabWidget)

	if tabw.tabPosition() in (QtGui.QTabWidget.West, QtGui.QTabWidget.East):
		if forceInitialCollapse:
			# Do this when building guis, in which case Splitter may not be visible yet
			tabw.setFixedWidth(20)
			splitter.setSizes([splitter.width()-20, 0])
			tabw.tabBar()._previousClick = -666
		else:
			tabwCollapsedSize = tabw.tabBar().width() + 0
			tabwExpandedSize = getattr(tabw, '_expandedSize', defaultTabSize)
			if tabwExpandedSize > splitter.width() - 200:
				tabwExpandedSize = splitter.width() - 200
			if forceExpand or tabw.width() < tabwCollapsedSize+10:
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
		##print(('tabwCollapsedSize: {tabwCollapsedSize}\n'
		##	  'tabwExpandedSize:  {tabwExpandedSize}\n'
		##	  ).format(**locals()))

	elif tabw.height() < 40:
		#tabw._log.debug('expand subTabs')
		#splitter = tabw.parent().parent()
		splitter.setSizes([splitter.height()-size, size])
		#if not qshot.qt._QT5:
		#	tabw._log.debug('processEvents')
		#	QtGui.QApplication.processEvents()


def _splitterDemo(tabPosition):
	import qshot.qt.style
	import qshot.core.application
	import qshot.qt.qtwidgets2 as qtw
	class _FakeApp(qshot.core.application.Application):
		pass

	class _Window(QtGui.QMainWindow):
		pass
		##def __init__(self, parent, app):
		##	super(_Window, self).__init__(parent)
		##	self.app = app
		##def closeEvent(self, e):
		##	self.app.savePrefs()
		##	super(_Window, self).closeEvent(e)


	##def tabBarCurrentChanged(splitter, tabWidget):
	##	if tabWidget.isCollapsed():
	##		print( 'Expand this sucker'
	def splitterHandleClicked(splitter, tabWidget):
		print( 'splitterHandleClicked')
		tabWidget.setMaximumWidth(12345)
		tabWidget.setMaximumHeight(12345)
	##def tabBarClicked(*x):
	##	print( 'tabBarClicked', x

	def setupFunkyTabSplitter(splitter, tabw):
		tabw.tabBarClicked.connect(lambda x: _togglePanelTest(splitter,  tabw))
		splitter.splitterHandleClicked.connect(
			lambda: splitterHandleClicked(splitter,  tabw))
		##tabw.tabBarClicked.connect(tabBarClicked)
		##tabBar = tabw.tabBar()
		##tabw.currentChanged.connect(lambda *x: tabBarCurrentChanged(splitter, tabw))
##		tabBar.mousePressed.connect(tabBarClicked)

	def _splitterDemoWindow(tabPosition):
		app = _FakeApp(id_2018=['qshot', 'ActivityTabDemo'])
		window = _Window(None, app)

		splitter = StatefulSplitter(window, app, 'demoSplitter/%s' % tabPosition,
									stretchFactor = [(0,1),(1,0)],
									initialSize = (None, 20),
									collapse=True)
		window.setCentralWidget(splitter)

		#with qtw.Widget():
		#	with qtw.HBoxLayout():
		#		butt = qtw.PushButton('Toggle', clicked=lambda *x: _togglePanelTest(splitter,  tabw))
		#buttWidget = QtGui.QWidget()
		butt = QtGui.QPushButton('Toggle')
		splitter.addWidget(butt)

		tabw = StatefulTabWidget(window, app, 'demoTabs/%s' % tabPosition)
		tabw.setTabPosition(tabPosition)
		splitter.addWidget(tabw)

		tabw.addTab(QtGui.QPushButton('ONE'), 'Tab 1')
		tabw.addTab(QtGui.QPushButton('TWO'), 'Tab 2')
		tabw.addTab(QtGui.QPushButton('THREE'), 'Tab 3')

		butt.clicked.connect(lambda *x: _togglePanelTest(splitter,  tabw))
		window.resize(600, 300)
		setupFunkyTabSplitter(splitter, tabw)
		_togglePanelTest(splitter, tabw, forceInitialCollapse=True)

		qshot.qt.style.applyQshotStyle(window)
		window.show()
		return window

	return _splitterDemoWindow(tabPosition)

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	w = _splitterDemo(QtGui.QTabWidget.East)
	#w2 = _splitterDemo(QtGui.QTabWidget.South)
	qapp.exec_()


