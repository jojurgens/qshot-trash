from qshot.qt import QtGui, Qt, QtCore
import qshot.qt.qthelpers as qth
import qshot.qt.widgets.lineEdit as qtline

import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)

class Box(QtGui.QFrame):
##	signal_box2_changed = QtCore.pyqtSignal(object)
	signal_box_changed_2015 = QtCore.Signal(object)
	_debug = loggers.register_logger(_LOGNAME+'SideBar').debug

	def __init__(self, parent=None, what='', values=None, height=None,
	             show_count=False, lazy=False, **swallow):
		self._debug('')
		super(Box, self).__init__(parent)
		assert isinstance(what, basestring)
		self.DICT = self.__dict__
##		self.current_filters = []
		self.config_page = parent.config_page
		self.values = values
		self.dirty = False
		self.what = what
		self.widgets = []
		self._noLeaks = []

		if height:
			self.setMinimumHeight(height)
			self.setMaximumHeight(height)

		self.mainLayout = QtGui.QVBoxLayout(self)
		self.mainLayout.setContentsMargins(5,10,5,10) # l t r b
		self.setLayout(self.mainLayout)

		if not lazy:
			self.build()

	def build(self):
		#raise Exception('The build method must be implemented on the subclass')
		pass

	def load(self, gui_values):
		raise Exception('The load method must be implemented on the subclass')

	def onChanged(self, *x):
		self._debug('')
		self.signal_box_changed_2015.emit('abcde')

	def clear_selection(self, blockSignals=False):
		self._debug('')
		#print 'clear_selection', self
		for widget in self.widgets:
			if isinstance(widget, qtline.ClearableLineEdit):
				widget.clear(blockSignals=True)
			elif isinstance(widget, QtGui.QComboBox):
				widget.blockSignals(True)
				widget.setCurrentIndex(0)
				widget.blockSignals(False)
			elif hasattr(widget, 'clearSelection'):
				widget.clearSelection(blockSignals=True)
			elif hasattr(widget, 'setValue'):
				widget.setValue(None, blockSignals=True)
			else:
				qth.setValue(widget, None, blockSignals=True)
##		self.set_dirty(False)
		if not blockSignals:
			self.onChanged()

	def get_filters(self, caller='?'):
		raise Exception('The get_filters method must be implemented on the subclass')

	def has_filters(self):
		raise Exception('The has_filters method must be implemented on the subclass')

	def _add_label_widget_pair(self, label, widget, clearButton=False):
##		label = QtGui.QLabel(text+' ')
##		label.setMinimumWidth(66)
##		label.setMaximumWidth(66)
##		label.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignRight|QtCore.Qt.AlignVCenter)
##
##		layout = QtGui.QHBoxLayout()
##		layout.addWidget(label)
##		layout.addWidget(widget)
##
##		if clearButton:
##			butt = QtGui.QPushButton
		row = WidgetRow(self, label, widget, clearButton)
		self.mainLayout.addWidget(row)
		self.widgets.append(widget)
		return row



class WidgetRow(QtGui.QFrame):
	def __init__(self, parent, text, widget, clearButton=False):
		super(WidgetRow, self).__init__(parent)
		self._initialWidgetWidth = 0
		self.widget = widget
		layout = QtGui.QHBoxLayout(self)
		self.setLayout(layout)
		self.setContentsMargins(0,0,0,0)
		layout.setContentsMargins(0,0,0,0)
		layout.setSpacing(0)

		label = QtGui.QLabel(text+'  ')
		label.setMinimumWidth(66)
		label.setMaximumWidth(66)
		label.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignRight|QtCore.Qt.AlignVCenter)

		layout.addWidget(label)
		layout.addWidget(widget)
		self.label = label
##		if clearButton:
##			self.clearButton = QtGui.QPushButton('')
##			#self.clearButton.setMi
##			self.clearButton.setFlat(True)
##			self.clearButton.setFixedSize(20,20)
##			self.clearButton.clicked.connect(self._on_button_clicked)
##			#self.clearButton.hide()
##			layout.addWidget(self.clearButton)
##
##		self.widget.currentIndexChanged.connect(self._on_widget_changed)
##
##	def _on_widget_changed(self, index):
##		#self._initialWidgetWidth = self.widget.width()
##		#self.widget.setMinimumWidth(self._initialWidgetWidth-20)
##		#self.widget.setMaximumWidth(self._initialWidgetWidth-20)
##		self.clearButton.setText(['','x'][index>0])
##		#self.clearButton.setText('x')#setVisible(index!=0)
##
##	def _on_button_clicked(self, *x):
##		#self.widget.setMinimumWidth(self._initialWidgetWidth)
##		#print self._initialWidgetWidth
##		#self.widget.setMaximumWidth(656565)
##		self.clearButton.setText('')
##		self.widget.setCurrentIndex(0)



