import sys, time
import qshot
from qshot.qt import QtCore, QtGui
import qshot.config as CONFIG
from qshot.configg.gui import look
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)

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

	def _settings_apply(*x):
		print '_settings_apply', x
	self._settings_apply = _settings_apply

##		if _WIDGETNAMEX in self._STATEFUL_WIDGETS:
##			print "WARNING: A widget named '%s' already exists" % _WIDGETNAMEX
##			self._STATEFUL_WIDGETS.append(_WIDGETNAMEX)

class StatefulWidget(object):
	__debug   = qshot.loggers.register_logger(_LOGNAME+'.StatefulWidget').debug
	_STATEFUL_WIDGETS = []
	_lazyInit = False

	def __init__(self, parent, _WIDGETNAMEX='', config_page=None):
		self.__debug(_WIDGETNAMEX)
		#prinxt('%s(%s, %s)'%(self, parent, _WIDGETNAMEX))
		self.DICT = self.__dict__

		if not hasattr(self, 'config_page'):
			# already setting this on subclasses - refactor
			self.config_page = config_page

		self._setWidgetName(_WIDGETNAMEX)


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


if not QtGui.qt5:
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
			splitter.emit(QtCore.SIGNAL('doubleClicked(int,int)'), index, int(event.buttons()))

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


	##class StatefulSplitter(xsplitter.XSplitter, StatefulWidget):

	class StatefulSplitter(QtGui.QSplitter, StatefulWidget):
		__debug   = qshot.loggers.register_logger(_LOGNAME+'.SplitterHandle').debug
		_lazyInit = True

		def __init__(self, parent, _WIDGETNAMEX='', stretchFactor=None,
			         initialSize=None, config_page=None, collapse=False):
			self._strethFactor = stretchFactor
			self._initialSize = initialSize
			self._collapse = collapse
			QtGui.QSplitter.__init__(self, parent)
			StatefulWidget.__init__(self, parent, _WIDGETNAMEX, config_page)

		def createHandle(self):
			return SplitterHandle(self.orientation(), self)

		def showEvent(self, event):
			if self._strethFactor:
				for factor in self._strethFactor:
					self.setStretchFactor(*factor)
			use_saved_settings = self._settings_apply()
			super(StatefulSplitter, self).showEvent(event)

	##		if self._collapse and not use_saved_settings:
	##			if self.orientation()==QtCore.Qt.Horizontal:
	##				try:
	##					state_horizontal = QtCore.QByteArray('\x00\x00\x00\xff\x00\x00\x00\x00\x00\x00\x00\x02\x00\x00\x00\xe6\x00\x00\x01\x14\x01\x00\x00\x00\x06\x01\x00\x00\x00\x02')
	##					self.restoreState(state_horizontal)
	##				except:
	##					prinxt 'StatefulSplitter: collapse failed'
	def _settings_get(self):
		return super(StatefulSplitter, self)._settings_get()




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


	class StatefulTabWidget(QtGui.QTabWidget, StatefulWidget):
		__debug   = qshot.loggers.register_logger(_LOGNAME+'.SplitterHandle').debug

		def __init__(self, parent, _WIDGETNAMEX='', config_page=None):
			QtGui.QTabWidget.__init__(self, parent)
			StatefulWidget.__init__(self, parent, _WIDGETNAMEX, config_page)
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
else:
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

		def _settings_apply(*x):
			print '_settings_apply', x
		self._settings_apply = _settings_apply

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
			use_saved_settings = self._settings_apply()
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
			self._settings_apply()
			super(StatefulFrame, self).showEvent(event)


	class StatefulScrollArea(QtGui.QScrollArea):
		__debug   = qshot.loggers.register_logger(_LOGNAME+'.SplitterHandle').debug

		def __init__(self, parent, _WIDGETNAMEX='', config_page=None):
			super(StatefulScrollArea, self).__init__(parent)
			qt5InitStatefulWidget(self, parent, _WIDGETNAMEX, config_page)

		def showEvent(self, event):
			self.__debug('SHOWEVENT '+str(self))
			#self._settings_apply()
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



def getStatefulWidgets(topWidget):
	from qshot.qt.widgets.splitTabWidget import SplitTabWidget
	stateful = []
	def recurse_children(widget):
		if isinstance(widget, StatefulWidget):
			stateful.append(widget)
		if isinstance(widget, SplitTabWidget):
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
			savedata[name] = widget._settings_get()
	return savedata