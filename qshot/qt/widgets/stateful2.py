"""
A collection of Qt widgets that save and restore their state automatically.
"""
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
		self.repaint()
		super(SplitterHandle, self).leaveEvent(event)

	def mouseReleaseEvent(self, event):
		self._mouseState = 'over' if self.underMouse() else ''
		self.repaint()
		super(SplitterHandle, self).leaveEvent(event)

	def mouseDoubleClickEvent(self, event):
		super(SplitterHandle, self).mouseDoubleClickEvent(event)
		splitter = self.splitter()
		index = splitter.indexOf(self)
		if not qshot.qt._QT5:
			splitter.doubleClicked.emit(index, int(event.buttons()))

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


# Alternative splitter that gives us extra arrows one each side of the
# handle to collapse or maximize the pane. Loosk ugly and we don't need
# those arrows, but might be useful in the future
##import qshot.qt.projexui
##from projexui.widgets.xsplitter import XSplitter, XSplitter

class _SplitterWithCustomHandle(QtGui.QSplitter):
	def createHandle(self):
		return SplitterHandle(self.orientation(), self)

class StatefulSplitter(QtGui.QSplitter, StatefulWidget):
	# tabpanel.PagePanel is stateful2.StatefulSplitter
	# everyhthing else uses stateful1
	# Looks like difference is mainly in how prefs are saved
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
		return SplitterHandle(self.orientation(), self)

##	def enterEvent(self, event):
##		print 'enter', self.objectName()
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
##		print 'leave', self.objectName()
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

	def __init__(self, parent, app, objectName2018):
		QtGui.QTabWidget.__init__(self, parent)
		StatefulWidget.__init__(self, parent, app, objectName2018)
		self.setDocumentMode(look['documentMode'])
		self._beingTornOff = False
##		self.currentChanged.connect(self._currentChanged)
		isinstance(self.app18, qshot.core.Application) # WingIde

	def applyPreferences2018(self):
		prefs = self.app18.preferences2018.get(self.objectName(), '')
		if not self._beingTornOff and prefs:
			self.setCurrentIndex(prefs['currentIndex'])
			self._settingsApplied = True

##	def _currentChanged(self, index):
##		if self.isVisible():
##			self.preferences2018['currentIndex'] = index

	def showEvent(self, event):
		self.__debug('SHOWEVENT '+str(self))
		if not self._settingsApplied:
			self.applyPreferences2018()
		super(StatefulTabWidget, self).showEvent(event)

	def statefulWidgetState(self):
		return {'currentIndex': self.currentIndex() }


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