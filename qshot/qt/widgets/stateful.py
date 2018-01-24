"""A collection of Qt widgets that save and restore their state automatically.
The saving is done by qshot.gui.main_config, while the settings are applied
when the widgets are built *or is it shown_ dont remember)

3.0:

from qshot.configg.gui import look, SCHEME

if SCHEME=='light':
	import qshot.configg.colors.light_stylesheet as stylesheet
else:
	import qshot.configg.colors.dark_stylesheet as stylesheet
"""
import sys, time
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.config as CONFIG
from qshot.configg.gui import look
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)

class StatefulWidget(object):
	__debug   = qshot.loggers.register_logger(_LOGNAME+'.StatefulWidget').debug
	_STATEFUL_WIDGETS = []
	_lazyInit = False

	def __init__(self, parent, _WIDGETNAMEX='', config_page=None):
		self.__debug(_WIDGETNAMEX)
		self.DICT = self.__dict__

		if not hasattr(self, 'config_page'):
			# already setting this on subclasses - refactor
			self.config_page = config_page

		self._setWidgetName(_WIDGETNAMEX)
		self._settingsApplied = False


	def _setWidgetName(self, _WIDGETNAMEX):
		if not getattr(self, '_WIDGETNAMEX', None):
			if not _WIDGETNAMEX:
				if self._lazyInit:
					return
				raise ValueError('widget name not specified')

			self._WIDGETNAMEX = _WIDGETNAMEX
			self._NAME = _WIDGETNAMEX
			self.setObjectName(_WIDGETNAMEX)

			if _WIDGETNAMEX in self._STATEFUL_WIDGETS:
				print "WARNING: A widget named '%s' already exists" % _WIDGETNAMEX

			self._STATEFUL_WIDGETS.append(_WIDGETNAMEX)


	def settings(self):
		data =  {'geometry': self.saveGeometry()}
		if hasattr(self, 'saveState'):
			data['state'] = self.saveState()
		if isinstance(self, QtGui.QTabWidget):
			data['currentIndex'] = self.currentIndex()
		return data
	_settings_get = settings


	def hasState(self):
		"""
		Returns True if settings have been saved for this widget. If not, you can
		chose to apply default settings that will subsequently be saved and used
		the next time the widgets is built."""
		return self.qsettings() is not None


	def qsettings(self):
		try:
			return QtCore.QSettings(*qshot.__id__)\
			       .value('widgets', {}).get(self._WIDGETNAMEX)
		except AttributeError:
			return QtCore.QSettings(*qshot.__id__)\
			       .value('widgets', {}).get(self.objectName())
	get_qsettings = qsettings


	def applySettings(self):
		self.__debug('')
		if self._settingsApplied:
			# Dont apply settings over and over again -it resets the layout
			# when going back to a previously shown page
			return None
		self._settingsApplied = True

		try:
			settings = self.get_qsettings()
			if not settings:
				return False
			self.restoreGeometry(settings['geometry'])
			if 'state' in settings:
				self.restoreState(settings['state'])
				return True
		except Exception as err:
			return False
	_settings_apply = applySettings

class __SplitterHandle_3_0(QtGui.QSplitterHandle):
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
		if not qshot._QT5:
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



class SplitterHandle(QtGui.QSplitterHandle):
	def __init__(self, orientation,  parent):
		super(SplitterHandle, self).__init__(orientation, parent)
		self._paintaDoodle = False

		palette = self.palette()
		self._defaultBrush = palette.window()
		self.setPaintaDoodle()

	def mouseDoubleClickEvent(self, event):
		super(SplitterHandle, self).mouseDoubleClickEvent(event)
		splitter = self.splitter()
		index = splitter.indexOf(self)
		splitter.doubleClicked.emit(SIGNAL('doubleClicked(int,int)'), index, int(event.buttons()))

	def setPaintaDoodle(self, color=None, default=False):
		palette = self.palette()
		if default:
			palette.setBrush(QtGui.QPalette.Window,
		                     self._defaultBrush)
		else:
			color = color or (180,180,180)
			palette.setBrush(QtGui.QPalette.Window,
		                     QtGui.QBrush(QtGui.QColor(*color)))
		self.setPalette(palette)


# Alternative splitter that gives us extra arrows one each side of the
# handle to collapse or maximize the pane. Loosk ugly and we don't need
# those arrows, but might be useful in the future
##import qshot.qt.projexui
##from projexui.widgets.xsplitter import XSplitter, XSplitter

class _SplitterWithCustomHandle(QtGui.QSplitter):
	def createHandle(self):
		return SplitterHandle(self.orientation(), self)

class StatefulSplitter(_SplitterWithCustomHandle, StatefulWidget):
##	_instances = []
	__debug   = qshot.loggers.register_logger(_LOGNAME+'.SplitterHandle').debug
	_lazyInit = True

	def __init__(self, parent, _WIDGETNAMEX='', stretchFactor=None,
                 initialSize=None, config_page=None, collapse=False):
		# STRETCHFACTOR:
		# stretch is not the effective stretch factor; the effective stretch factor
		# is calculated by taking the initial size of the widget and multiplying it
		# with stretch.

		# SIZES
		# Sets the child widgets respective sizes to the values given in the list.

		# If the splitter is horizontal, the values set the widths of each widget
		# in pixels, from left to right. If the splitter is vertical, the heights
		# of each widget is set, from top to bottom.

		# Extra values in the list are ignored. If list contains too few values,
		# the result is undefined but the program will still be well-behaved.

		# The overall size of the splitter widget is not affected. Instead, any
		# additional/missing space is distributed amongst the widgets according to
		# the relative weight of the sizes.

		# If you specify a size of 0, the widget will be invisible. The size
		# policies of the widgets are preserved. That is, a value smaller then the
		# minimal size hint of the respective widget will be replaced by the value
		# of the hint.
		self._strethFactor = stretchFactor
		self._initialSize = initialSize
		self._collapse = collapse
		QtGui.QSplitter.__init__(self, parent)
		StatefulWidget.__init__(self, parent, _WIDGETNAMEX, config_page)
##		self._instances.append(self)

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
				self.applySettings()
			elif self._initialSize:
				# We've *probably* never shown this widget before,
				# so set the initial size
				self.setDefaultSize()

		super(StatefulSplitter, self).showEvent(event)

##		if self._collapse and not use_saved_settings:
##			if self.orientation()==Qt.Horizontal:
##				try:
##					state_horizontal = QtCore.QByteArray('\x00\x00\x00\xff\x00\x00\x00\x00\x00\x00\x00\x02\x00\x00\x00\xe6\x00\x00\x01\x14\x01\x00\x00\x00\x06\x01\x00\x00\x00\x02')
##					self.restoreState(state_horizontal)
##				except:
##					prinxt 'StatefulSplitter: collapse failed'

	def setDefaultSize(self):
		NAME = self._WIDGETNAMEX
		a, b = self._initialSize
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
##	#__debug   = qshot.loggers.register_logger(_LOGNAME+'.SplitterHandle').debug
##	_lazyInit = True
##
##	def __init__(self, parent, _WIDGETNAMEX='', stretchFactor=None,
##                 initialSize=None, config_page=None, collapse=False):
##		self._strethFactor = stretchFactor
##		self._initialSize = initialSize
##		self._collapse = collapse
##		QtGui.QSplitter.__init__(self, parent)
##		StatefulWidget.__init__(self, parent, _WIDGETNAMEX, config_page)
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



class StatefulFrame(QtGui.QFrame, StatefulWidget):
	__debug   = qshot.loggers.register_logger(_LOGNAME+'.SplitterHandle').debug

	def __init__(self, parent, _WIDGETNAMEX='', config_page=None):
		QtGui.QFrame.__init__(self, parent)
		StatefulWidget.__init__(self, parent, _WIDGETNAMEX, config_page)

	def showEvent(self, event):
		self.__debug('SHOWEVENT '+str(self))
		self._settings_apply()
		super(StatefulFrame, self).showEvent(event)


class StatefulScrollArea(QtGui.QScrollArea, StatefulWidget):
	__debug   = qshot.loggers.register_logger(_LOGNAME+'.SplitterHandle').debug

	def __init__(self, parent, _WIDGETNAMEX='', config_page=None):
		QtGui.QScrollArea.__init__(self, parent)
		StatefulWidget.__init__(self, parent, _WIDGETNAMEX, config_page)

	def showEvent(self, event):
		self.__debug('SHOWEVENT '+str(self))
		#self._settings_apply()
		super(StatefulScrollArea, self).showEvent(event)


import qshot.core
class StatefulTabWidget(QtGui.QTabWidget, StatefulWidget):
	__debug   = qshot.loggers.register_logger(_LOGNAME+'.SplitterHandle').debug

	def __init__(self, parent, _WIDGETNAMEX='', config_page=None):
		QtGui.QTabWidget.__init__(self, parent)
		StatefulWidget.__init__(self, parent, _WIDGETNAMEX, config_page)
		self.setDocumentMode(look['documentMode'])
		self._beingTornOff = False
		self.app2018 = qshot.connect_app2018(self)
		self.preferences2018 = self.app2018.preferences2018.get_widget_pref(self)
		self.currentChanged.connect(self._currentChanged)

		isinstance(self.app2018, qshot.core.Application) # WingIde

	def applySettings2018(self):
		if not self._beingTornOff and self.preferences2018:
			self.setCurrentIndex(self.preferences2018['currentIndex'])
			self.setToolTip('Applied settings: currentIndex %i'
			                % self.preferences2018['currentIndex'])
			self._settingsApplied = True

	def _currentChanged(self, index):
		if self.isVisible():
			self.preferences2018['currentIndex'] = index

	def showEvent(self, event):
		self.__debug('SHOWEVENT '+str(self))
		if not self._settingsApplied:
			self.applySettings2018()
		super(StatefulTabWidget, self).showEvent(event)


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