import time
import qshot
from qshot.qt import QtCore, QtGui
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)

class StatefulWidget(object):
	__debug   = qshot.loggers.register_logger(_LOGNAME+'.StatefulWidget').debug

	def __init__(self, parent, _WIDGETNAMEX='', config_page=None):
		self.__debug('%s(%s, %s)'%(self, parent, _WIDGETNAMEX))
		#print('%s(%s, %s)'%(self, parent, _WIDGETNAMEX))
		self.DICT = self.__dict__
		if not hasattr(self, 'config_page'):
			# already setting this on subclasses. refactor schmaxctor
			self.config_page = config_page

		if not hasattr(self, '_WIDGETNAMEX'):
			if not _WIDGETNAMEX:
				raise ValueError('widget name not specified')
			self._WIDGETNAMEX = _WIDGETNAMEX

##		if _WIDGETNAMEX:
##			self._WIDGETNAMEX = _WIDGETNAMEX
##		elif hasattr(parent, '_WIDGETNAMEX'):
##			class_name = getattr(self.__class__, '_name_', self.__class__.__name__)
##			self._WIDGETNAMEX = '%s/%s' % (parent._WIDGETNAMEX, class_name)
##		else:
##			self._WIDGETNAMEX = ''



##	def _settings_read(self):
##		self.__debug('')
##		if not self._WIDGETNAMEX:
##			return
##		tm = time.time()
##		settings = QtCore.QSettings(*qshot.__id__)
##		settings = settings.value('widgets')/'+self._WIDGETNAMEX)
##		read = dict((k, settings.value(k)) for k in settings.allKeys())
##		#print 'READ', time.time()-tm
##		return read#[self._WIDGETNAMEX]



	def _settings_get(self):
		data =  {'geometry': self.saveGeometry()}
		if hasattr(self, 'saveState'):
			data['state'] = self.saveState()
		if isinstance(self, QtGui.QTabWidget):
			data['currentIndex'] = self.currentIndex()
		return data


	def _settings_apply(self):
		self.__debug('')
		try:
			settings = QtCore.QSettings(*qshot.__id__).value('widgets').get(self._WIDGETNAMEX)
			if not settings:
				return None
			self.restoreGeometry(settings['geometry'])
			if 'state' in settings:
				self.restoreState(settings['state'])
				return True
		except Exception as err:
			print err
			return False

##from qshot.qt.QtGui import *
##from qshot.qt.QtCore import *

class SplitterHandle(QtGui.QSplitterHandle):
	def __init__(self, orientation,  parent):
		super(SplitterHandle, self).__init__(orientation, parent)

		palette = self.palette()
		palette.setBrush(QtGui.QPalette.Window, QtGui.QBrush(QtGui.QColor(199,199,199)))
		self.setPalette(palette)

	def mouseDoubleClickEvent(self, event):
		super(SplitterHandle, self).mouseDoubleClickEvent(event)
		splitter = self.splitter()
		index = splitter.indexOf(self)
		splitter.emit(QtCore.SIGNAL('doubleClicked(int,int)'), index, int(event.buttons()))


class StatefulSplitter(QtGui.QSplitter, StatefulWidget):
	__debug   = qshot.loggers.register_logger(_LOGNAME+'.SplitterHandle').debug

	def __init__(self, parent, _WIDGETNAMEX='', stretchFactor=None,
	             initialSize=None, config_page=None):
		self._strethFactor = stretchFactor
		self._initialSize = initialSize
		QtGui.QSplitter.__init__(self, parent)
		StatefulWidget.__init__(self, parent, _WIDGETNAMEX, config_page)

	def createHandle(self):
		return SplitterHandle(self.orientation(), self)

	def showEvent(self, event):
		super(StatefulSplitter, self).showEvent(event)
##		if self._initialSize:
##			widgetSize = self.width() if self.orientation==Qt.Vertical else self.height()
##			if self._initialSize[0]:
##				print 'INITIALSIZE',(self._initialSize[0],
##				                     widgetSize-self._initialSize[0])
##				self.setFixedSize(QtCore.QSize(self._initialSize[0],
##				                               widgetSize-self._initialSize[0]))
##			else:
##				print 'INITIALSIZE',(widgetSize-self._initialSize[1],
##				                     self._initialSize[1])
##				self.setFixedSize(QtCore.QSize(widgetSize-self._initialSize[1],
##				                               self._initialSize[1]))
		if self._strethFactor:
			for factor in self._strethFactor:
				self.setStretchFactor(*factor)

	def _settings_apply(self):
		applied = super(StatefulSplitter, self)._settings_apply()
		if not applied:
			# hacky schmacky haha
			self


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
		self._settings_apply()
		super(StatefulScrollArea, self).showEvent(event)


class StatefulTabWidget(QtGui.QTabWidget, StatefulWidget):
	__debug   = qshot.loggers.register_logger(_LOGNAME+'.SplitterHandle').debug

	def __init__(self, parent, _WIDGETNAMEX='', config_page=None):
		QtGui.QTabWidget.__init__(self, parent)
		StatefulWidget.__init__(self, parent, _WIDGETNAMEX, config_page)

	def _settings_apply(self):
		settings = StatefulWidget._settings_apply(self)
		if settings:
			self.setCurrentIndex(settings['currentIndex'])

	def showEvent(self, event):
		self.__debug('SHOWEVENT '+str(self))
		self._settings_apply()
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
		#return stateful

	#def is_stateful(w):
	#	return isinstance(w, qshot.gui.widgets.StatefulWidget)

	recurse_children(topWidget)#, is_stateful)
	return stateful


def getStates(topWidget):
	widgets = getStatefulWidgets(topWidget)
	savedata = {}
	for widget in widgets:
		name = widget._WIDGETNAMEX
		savedata[name] = widget._settings_get()

	return savedata