import time
import qshot
from qshot.qt import QtCore, QtGui


class Settings(object):
	def __init__(self, widget):
		self.widget = widget

	def save(self):
		settings = QtCore.QSettings(*qshot.__id__)

		widgets = self.get_stateful_widgets()

		for widget in widgets:
			name = widget._WIDGET_NAME
			settings.beginGroup('widgets/'+name)

			settings.setValue('geometry', widget.saveGeometry())

			if hasattr(widget, 'saveState'):
				settings.setValue('state', widget.saveState())

			if isinstance(widget, QtGui.QTabWidget):
				settings.setValue('currentIndex', widget.currentIndex())

			settings.endGroup()

	def read(self):
		tm = time.time()
		settings = QtCore.QSettings(*qshot.__id__)
		settings.beginGroup('widgets')
		read = dict((k, settings.value(k)) for k in settings.allKeys())
		print 'READ', time.time()-tm
		return read

	def get_stateful_widgets(self):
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

		recurse_children(self.widget)#, is_stateful)
		return stateful

##def make_stateful(widget, name):
##	widget._WIDGET_NAME = name
##	widget.showEvent = StatefulWidget.showEvent
##	widget._settings_read = StatefulWidget._settings_read
##	widget._settings_apply = StatefulWidget._settings_apply


class StatefulWidget(object):
	def __init__(self, parent, _WIDGET_NAME=''):
		#super(StatefulWidget, self).__init__(parent)
		#self._widget_name = widget_name
		#class_name = self.__class__.__name__
		if _WIDGET_NAME:
			self._WIDGET_NAME = _WIDGET_NAME
		else:
			class_name = getattr(self.__class__, '_name_', self.__class__.__name__)
			self._WIDGET_NAME = '%s/%s' % (parent._WIDGET_NAME, class_name)

	def showEvent(self, event):
		print 'SHOWEVENT', self, event
		self._settings_apply()

	def _settings_read(self):
		tm = time.time()
		settings = QtCore.QSettings(*qshot.__id__)
		settings.beginGroup('widgets/'+self._WIDGET_NAME)
		read = dict((k, settings.value(k)) for k in settings.allKeys())
		#print 'READ', time.time()-tm
		return read#[self._widget_name]

	def _settings_apply(self):
		settings = self._settings_read()
		if not settings:
			return
		self.restoreGeometry(settings['geometry'])
		if 'state' in settings:
			self.restoreState(settings['state'])
		return settings

class StatefulSplitter(QtGui.QSplitter, StatefulWidget):
	def __init__(self, parent, _WIDGET_NAME=''):
		QtGui.QSplitter.__init__(self, parent)
		StatefulWidget.__init__(self, parent, _WIDGET_NAME)

class StatefulFrame(QtGui.QFrame, StatefulWidget):
	def __init__(self, parent, _WIDGET_NAME=''):
		QtGui.QFrame.__init__(self, parent)
		StatefulWidget.__init__(self, parent, _WIDGET_NAME)

class StatefulTabWidget(QtGui.QTabWidget, StatefulWidget):
	def __init__(self, parent, _WIDGET_NAME=''):
		QtGui.QTabWidget.__init__(self, parent)
		StatefulWidget.__init__(self, parent, _WIDGET_NAME)

	def _settings_apply(self):
		settings = StatefulWidget._settings_apply(self)
		if settings:
			self.setCurrentIndex(settings['currentIndex'])


