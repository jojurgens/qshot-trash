"""
Not sure if we need this, but had some issues with splitters in Qt5 at some point
"""
from qshot.qt.widgets.stateful import *

def qt5InitStatefulWidget(self, parent, _WIDGETNAMEX, config_page):
	self.DICT = self.__dict__
	##		if not config_page:
	##			print 'StatefulWidget WARNING: config_page not passed'

	if not hasattr(self, 'config_page'):
		# already setting this on subclasses. refactor schmaxctor
		self.config_page = config_page

	if not hasattr(self, '_WIDGETNAMEX'):
		if not _WIDGETNAMEX:
			raise ValueError('widget name not specified')
		self._WIDGETNAMEX = _WIDGETNAMEX
		self._NAME = _WIDGETNAMEX
		self.setObjectName(_WIDGETNAMEX)

	def applygetPreferences(*x):
		print '_settings_apply', x
	self.applygetPreferences = applygetPreferences

class SplitterHandle(QtGui.QSplitterHandle):
	def __init__(self, orientation,  parent):
		super(SplitterHandle, self).__init__(orientation, parent)
		#qt5InitStatefulWidget(self, parent, _WIDGETNAMEX, config_page)
		palette = self.palette()
		palette.setBrush(QtGui.QPalette.Window, QtGui.QBrush(QtGui.QColor(255,255,255)))
		self.setPalette(palette)

	def mouseDoubleClickEvent(self, event):
		super(SplitterHandle, self).mouseDoubleClickEvent(event)
		splitter = self.splitter()
		index = splitter.indexOf(self)
		splitter.emit(QtCore.SIGNAL('doubleClicked(int,int)'), index, int(event.buttons()))

##class StatefulSplitter(xsplitter.XSplitter, StatefulWidget):

class StatefulSplitter(QtGui.QSplitter):
	__debug   = qshot.loggers.register_logger(_LOGNAME+'.SplitterHandle').debug
	_lazyInit = True

	def __init__(self, parent, _WIDGETNAMEX='', stretchFactor=None,
                 initialSize=None, config_page=None, collapse=False):
		self._strethFactor = stretchFactor
		self._initialSize = initialSize
		self._collapse = collapse
		super(StatefulSplitter, self).__init__(parent)
		qt5InitStatefulWidget(self, parent, _WIDGETNAMEX, config_page)

	def createHandle(self):
		return SplitterHandle(self.orientation(), self)

	def showEvent(self, event):
		if self._strethFactor:
			for factor in self._strethFactor:
				self.setStretchFactor(*factor)
		use_saved_settings = self.applygetPreferences()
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
		qt5InitStatefulWidget(self, parent, _WIDGETNAMEX, config_page)

	def showEvent(self, event):
		self.__debug('SHOWEVENT '+str(self))
		self.applygetPreferences()
		super(StatefulFrame, self).showEvent(event)


class StatefulScrollArea(QtGui.QScrollArea):
	__debug   = qshot.loggers.register_logger(_LOGNAME+'.SplitterHandle').debug

	def __init__(self, parent, _WIDGETNAMEX='', config_page=None):
		super(StatefulScrollArea, self).__init__(parent)
		qt5InitStatefulWidget(self, parent, _WIDGETNAMEX, config_page)

	def showEvent(self, event):
		self.__debug('SHOWEVENT '+str(self))
		#self.applygetPreferences()
		super(StatefulScrollArea, self).showEvent(event)


class StatefulTabWidget(QtGui.QTabWidget):
	__debug   = qshot.loggers.register_logger(_LOGNAME+'.SplitterHandle').debug

	def __init__(self, parent, _WIDGETNAMEX='', config_page=None):
		super(StatefulTabWidget, self).__init__(parent)
		qt5InitStatefulWidget(self, parent, _WIDGETNAMEX, config_page)
		self.setDocumentMode(look['documentMode'])
		self._beingTornOff = False

	def _settings_apply(self):
		if not self._beingTornOff:
			settings = self.get_qsettings()
			if settings:
				self.setCurrentIndex(settings['currentIndex'])

	def showEvent(self, event):
		self.__debug('SHOWEVENT '+str(self))
		self._settings_apply()
		super(StatefulTabWidget, self).showEvent(event)