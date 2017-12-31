"""A collection of Qt widgets that save and restore their state automatically.
The saving is done by qshot.gui.main_config, while the settings are applied
when the widgets are built *or is it shown_ dont remember)
"""
import sys, time
import warnings
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.config as CONFIG
from qshot.configg.gui import look, SCHEME

if SCHEME=='light':
	import qshot.configg.colors.light_stylesheet as stylesheet
else:
	import qshot.configg.colors.dark_stylesheet as stylesheet

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)

STATEFUL_WIDGETS = []

# ------------------------------------------------------------------------------

# Tried having a base class, and then have the widgets inherit the
# corresponding QtGui widget *and* the base class. But couldn't get that to
# work in PyQt5, so just gluing the following methods to each stateful class

def _statefulWidget_init(self, parent, _WIDGETNAMEX='', config_page=None):
	self.DICT = self.__dict__

	if not hasattr(self, 'config_page'):
		# already setting this on subclasses - refactor
		self.config_page = config_page

	self._setWidgetName(_WIDGETNAMEX)
	self._settingsApplied = False


def _statefulWidget_setWidgetName(self, _WIDGETNAMEX):
	if not getattr(self, '_WIDGETNAMEX', None):
		if not _WIDGETNAMEX:
			if self._lazyInit:
				return
			raise ValueError('widget name not specified')

		self._WIDGETNAMEX = _WIDGETNAMEX
		self._NAME = _WIDGETNAMEX
		self.setObjectName(_WIDGETNAMEX)

		if _WIDGETNAMEX in STATEFUL_WIDGETS:
			print "WARNING: A widget named '%s' already exists" % _WIDGETNAMEX

		STATEFUL_WIDGETS.append(_WIDGETNAMEX)


def _statefulWidget_settings(self):
	data =  {'geometry': self.saveGeometry()}
	if hasattr(self, 'saveState'):
		data['state'] = self.saveState()
	if isinstance(self, QtGui.QTabWidget):
		data['currentIndex'] = self.currentIndex()
	return data


def _statefulWidget_hasState(self):
	return self.qsettings() is not None


def _statefulWidget_qsettings(self):
	try:
		return QtCore.QSettings(*qshot.__id__)\
	           .value('widgets', {}).get(self._WIDGETNAMEX)
	except AttributeError:
		return QtCore.QSettings(*qshot.__id__)\
	           .value('widgets', {}).get(self.objectName())


def _statefulWidget_applySettings(self):
	if self._settingsApplied:
		# Dont apply settings over and over again -it resets the layout
		# when going back to a previously shown page
		return
	self._settingsApplied = True
	try:
		if not hasattr(self, 'settings'):
			warnings.warn('Stateful widget has no settings method: %s' % self)
			return False
		settings = self.settings()
		if not settings:
			return False
		self.restoreGeometry(settings['geometry'])
		if 'state' in settings:
			self.restoreState(settings['state'])
			return True
	except Exception as err:
		return False

# ------------------------------------------------------------------------------



if 1:#not QtGui.qt5:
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


	class StatefulSplitter(QtGui.QSplitter):
		__debug   = qshot.loggers.register_logger(_LOGNAME+'.SplitterHandle').debug
		_lazyInit = True

		def __init__(self, parent, _WIDGETNAMEX='', stretchFactor=None,
			         initialSize=None, config_page=None, collapse=False):
			self._strethFactor = stretchFactor
			self._initialSize = initialSize
			self._collapse = collapse

			super(StatefulSplitter, self).__init__(parent)
			_statefulWidget_init(self, parent, _WIDGETNAMEX, config_page)


		def createHandle(self):
			return SplitterHandle(self.orientation(), self)

		def showEvent(self, event):
			if self._strethFactor:
				for factor in self._strethFactor:
					self.setStretchFactor(*factor)
			use_saved_settings = self.applySettings()
			super(StatefulSplitter, self).showEvent(event)

	##		if self._collapse and not use_saved_settings:
	##			if self.orientation()==QtCore.Qt.Horizontal:
	##				try:
	##					state_horizontal = QtCore.QByteArray('\x00\x00\x00\xff\x00\x00\x00\x00\x00\x00\x00\x02\x00\x00\x00\xe6\x00\x00\x01\x14\x01\x00\x00\x00\x06\x01\x00\x00\x00\x02')
	##					self.restoreState(state_horizontal)
	##				except:
	##					prinxt 'StatefulSplitter: collapse failed'


	class StatefulFrame(QtGui.QFrame):
		__debug   = qshot.loggers.register_logger(_LOGNAME+'.SplitterHandle').debug

		def __init__(self, parent, _WIDGETNAMEX='', config_page=None):
			super(StatefulFrame, self).__init__(parent)
			_statefulWidget_init(self, parent, _WIDGETNAMEX, config_page)

		def showEvent(self, event):
			self.__debug('SHOWEVENT '+str(self))
			self.applySettings()
			super(StatefulFrame, self).showEvent(event)


	class StatefulScrollArea(QtGui.QScrollArea):
		__debug   = qshot.loggers.register_logger(_LOGNAME+'.SplitterHandle').debug

		def __init__(self, parent, _WIDGETNAMEX='', config_page=None):
			super(StatefulScrollArea, self).__init__(parent)
			_statefulWidget_init(self, parent, _WIDGETNAMEX, config_page)

			self.setVerticalScrollBar(stylesheet.ScrollBar(self))
			self.setHorizontalScrollBar(stylesheet.ScrollBar(self))

		def showEvent(self, event):
			self.__debug('SHOWEVENT '+str(self))
			#self.applySettings()
			super(StatefulScrollArea, self).showEvent(event)


	class StatefulTabWidget(QtGui.QTabWidget):
		__debug   = qshot.loggers.register_logger(_LOGNAME+'.SplitterHandle').debug

		def __init__(self, parent, objectName='', config_page=None):
			super(StatefulTabWidget, self).__init__(parent)
			_statefulWidget_init(self, parent, objectName, config_page)

			self.setDocumentMode(look['documentMode'])
			self._beingTornOff = False

		def applySettings(self):
			if not self._beingTornOff:
				settings = self.get_qsettings()
				if settings:
					self.setCurrentIndex(settings['currentIndex'])

		def showEvent(self, event):
			self.__debug('SHOWEVENT '+str(self))
			self.applySettings()
			super(StatefulTabWidget, self).showEvent(event)

# Attach various methods - see explanation of PyQt5 probolems above
for klass in (StatefulFrame, StatefulFrame, StatefulScrollArea,
              StatefulSplitter, StatefulTabWidget):

		klass._setWidgetName = _statefulWidget_setWidgetName
		klass.settings       = _statefulWidget_settings
		klass.qsettings      = _statefulWidget_qsettings
		klass.hasState       = _statefulWidget_hasState
		klass.applySettings  = _statefulWidget_applySettings
		klass._statefulWidget= True



def getStatefulWidgets(topWidget):
	from qshot.qt.widgets.splitTabWidget import SplitTabWidget
	stateful = []
	def recurse_children(widget):
		if hasattr(widget, '_statefulWidget'):
			stateful.append(widget)

		try:
			for c in widget.children():
				recurse_children(c)
		except:
			pass
		#return stateful

	#def is_stateful(w):
	#	return isinstance(w, qshot.gui.widgets.StatefulWidget)

	recurse_children(topWidget)#, is_stateful)
	return stateful


def getStates(topWidget):
	from qshot.qt.widgets.splitTabWidget import SplitTabWidget
	widgets = getStatefulWidgets(topWidget)
	savedata = {}
	for widget in widgets:
		name = widget.objectName()
		if not name:
			raise Exception('objectname')
		if isinstance(widget, SplitTabWidget):
			continue
			#print name, widget
			#savedata[name] = widget.saveState()
		else:
			savedata[name] = widget.settings()
	return savedata