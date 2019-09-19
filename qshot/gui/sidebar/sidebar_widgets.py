import datetime as dt
import qshot
from qshot.qt import QtGui, Qt, QtCore
q = QtGui
import qshot.loggers2 as loggers
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.qt.qthelpers as qth
import qshot.gui.widgets as widgets
from qshot.qt.widgets.misc import FlatHoverButt
from qshot.qt.qtwidgets import DateEdit
LABEL_WIDTH = 65 # move to config

import qshot.loggers2 as lg
_LOG = lg.getLogger(lg.getLogName(__file__))




class _DateOperatorMenu(q.QMenu):
	signal_changed = QtCore.Signal()
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar._DateOperatorMenu')

	def __init__(self, parent, defaultValue='DATE_ON'):
		self._debug3('')
		super(_DateOperatorMenu, self).__init__(parent)
		self.DICT = self.__dict__
		self.value = defaultValue
		if defaultValue:
			self.on_changed(defaultValue, False)

		qth.makeAction(self, 'Before', lambda *x: self.on_changed('DATE_BEFORE'),
		               icon=qicons.arrow.thin_left_8)
		qth.makeAction(self, 'On', lambda *x: self.on_changed('DATE_ON'),
		               icon=qicons.view.equal)
		qth.makeAction(self, 'After', lambda *x: self.on_changed('DATE_AFTER'),
		               icon=qicons.arrow.thin_right_8)

	def on_changed(self, when, *x):
		if not x:
			self._debug('') # avoid anoying logging while building
		if when == 'smaller':
			self.parent().setIcon(qicons.arrow.thin_left_8.QIcon)
		if when == 'contains':
			self.parent().setIcon(qicons.view.equal.QIcon)
		if when == 'larger':
			self.parent().setIcon(qicons.arrow.thin_right_8.QIcon)

		if when != self.value:
			self.value = when
			self.signal_changed.emit()


class DateFilter(q.QWidget):
	signal_changed = QtCore.Signal()
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.DateFilter')

	def __init__(self, parent, config):
		self._debug2('')
		super(DateFilter, self).__init__(parent)
		self._config = config
		layout = q.QHBoxLayout(self)

		butt = FlatHoverButt(self)
		butt.setMaximumWidth(20)
		self.menu = _DateOperatorMenu(butt)
		butt.setMenu(self.menu)
		butt.setIcon(qicons.arrow.thin_right_8.QIcon)
		butt.setStyleSheet("""QPushButton::menu-indicator {
                    image: url(iconarchive-Aqua-Ball-Green-icon.png);
                    subcontrol-origin: padding;
                    subcontrol-position: bottom right;
                }""")
		self.setLayout(layout)
		self.setFixedWidth(201)
		self.setContentsMargins(0,0,0,0)
		layout.setContentsMargins(0,0,0,0)
		layout.setSpacing(4)

		LABEL = q.QLabel(config['label'])
		LABEL.setFixedSize(LABEL_WIDTH, 15)
		LABEL.setAlignment(Qt.AlignRight|Qt.AlignBottom)

		self.dateEdit = DateEdit(calendarPopup=True, clearable=True)
		self.dateEdit.setValue(dt.date.today(), True)

		self.dateEdit.dateChanged.connect(lambda x: self.signal_changed.emit())
		self.menu.signal_changed.connect(lambda: self.signal_changed.emit())

		layout.addWidget(LABEL)
		layout.addWidget(butt)
		layout.addWidget(self.dateEdit)

	def getFiltersYeah(self):
		self._debug2('')
		qshot.RAISE_HELL('getFiltersYeah')
		if self.dateEdit.active:
			key = self._config['code']
			return [key, self.menu.value, self.dateEdit.date().toPyDate()]
		else:
			return []

	def getValue(self):
		return self.dateEdit.date().toPyDate()

	def setValue(self, *x):
		pass



class PlainTextEdit(QtGui.QPlainTextEdit):
	'''LineEdit with key events'''
	# todo: fix unicode - scandinavian chars etc
	plainTextEdit_changed = QtCore.pyqtSignal(unicode)
	def __init__(self, parent):
		assert parent is not None
		super(PlainTextEdit, self).__init__(parent)
		self.setTabChangesFocus(True)
		CONFIG._set_tooltip(self, '7862 - PlainTextEdit')

	def event(self, event):
		# The Tab and Shift+Tab keys are only passed to the widget if they are
		# not used by the focus-change mechanisms.
		if event.type() == QtCore.QEvent.KeyPress:
			if event.key() in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Backtab, Qt.Key_Tab):
				self.plainTextEdit_changed.emit(self.toPlainText())
				return super(PlainTextEdit, self).event(event)
			elif event.key() == Qt.Key_Escape:
				self.setPlainText('')
				self.plainTextEdit_changed.emit('')
				return True
			else:
				return super(PlainTextEdit, self).event(event)
		else:
			return super(PlainTextEdit, self).event(event)


class DebugWidget(q.QWidget):
	def __init__(self, parent):
		super(DebugWidget, self).__init__(parent)
		lay = q.QHBoxLayout(self)
		self.setContentsMargins(0,0,0,0)
		lay.setContentsMargins(0,0,0,0)
		lay.setSpacing(0)

		butt1 = FlatHoverButt(self, tip='Save Settings b579',
		                      icon=qicons.actions.save_grey.QIcon)
		butt1.clicked.connect(self.DEBUGWIDGET__hackSaveJustThisBox)

		butt2 = FlatHoverButt(self, tip='Restore Settings b579',
		                      icon=qicons.actions.undo_grey_16.QIcon)
		butt2.clicked.connect(self.DEBUGWIDGET_appPrefs_boxApplyState)

		butt3 = FlatHoverButt(self, tip='Show Filters b579',
		                      icon=qicons.icons.info_12.QIcon)
		butt3.clicked.connect(self.showDebugDialog)

		lay.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Fixed))
		lay.addWidget(butt3)
		lay.addWidget(butt2)
		lay.addWidget(butt1)
		lay.addItem(QtGui.QSpacerItem(20, 1, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Fixed))

	def DEBUGWIDGET_appPrefs_boxApplyState(self):
		_LOG.debug('Call %s.appPrefs_boxApplyState()' % self.parent())
		self.parent().appPrefs_boxApplyState(blockSignals=False)

	def DEBUGWIDGET__hackSaveJustThisBox(self):
		_LOG.debug('Call %s._hackSaveJustThisBox()' % self.parent())
		self.parent()._hackSaveJustThisBox()

	def showDebugDialog(self, *x):
		box = self.parent()
		if hasattr(box, 'getCondition'):
			filters = self.parent().getCondition()
		else:
			filters = self.parent().getFiltersNEW()

		try:
			guiValues = self.parent().getGuiValues()
		except Exception as err:
			guiValues = repr(err)
		import pprint

		text = [str(box),
		        '\n', '-' * 100, '\n',
		        'FILTERS:\n',
		        pprint.pformat(filters),
		        '\n', '-' * 100, '\n',
		        'GUI VALUES:\n',
		        pprint.pformat(guiValues),
		        'SAVED PREFS:',
		        pprint.pformat(box._appPrefsPassToBox),
		        '\n\n#sdlskldk2',
		        ]
		text = '\n'.join(text)
		from qshot.gui.misc import Message
		dialog = Message(self, 'Environment', text)
		dialog.resize(1000, 800)
		dialog.move(200, 100)
		dialog.gui.plainTextEdit.setStyleSheet('font: 9pt "courier";')
		dialog.show()


if __name__=='__main__':
	qapp = QtGui.QApplication([])
	widget = DateFilter(None, config={
	                           'code':  'comp_week',
	                           'label': 'Shoot Date',
	                           'operator': ['before', 'on', 'after'],
	                           'type':  'date',
	                           'start':  dt.date(2014,8,1),
	                           'end':    dt.date(2015,7,1)})
	widget.show()
	qapp.exec_()