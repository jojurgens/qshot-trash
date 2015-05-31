import datetime as dt
from qshot.qt import QtGui, Qt, QtCore
q = QtGui
import qshot.loggers as loggers
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.qt.qthelpers as qth
import qshot.gui.widgets as widgets
from qshot.qt.widgets.misc import FlatHoverButt
from qshot.qt.qtwidgets import DateEdit
LABEL_WIDTH = 65 # move to config

class ClearableComboWidget(QtGui.QWidget):
	currentIndexChanged = QtCore.Signal(int)
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.ClearableComboWidget')

	def __init__(self, parent,
	             labelText = '',
	             comboValues=None,
	             labelWidth = LABEL_WIDTH,
	             comboWidth = None,
	             showClearButton=True,
	             show_OperatorButton=True,
	             firstEmpty = True,
	             operator = None):
		super(ClearableComboWidget, self).__init__(parent)
		self._debug2("ClearableComboWidget '%s'" % labelText)
		self.is_not = False
		self._operators = operator or ['is','is_not']
		self.operator = self._operators[0]

		layout = QtGui.QHBoxLayout(self)
		self.setContentsMargins(0,0,0,0)
		layout.setMargin(0)
		layout.setSpacing(0)
		self.setLayout(layout)

		self.label = _SecretClickLabel(self)
		self.label.setText(labelText+'  ')

		self.label.setFixedSize(labelWidth, 15)
		self.label.setAlignment(Qt.AlignRight|Qt.AlignBottom)
		layout.addWidget(self.label)

		# task assignee combo
		self.combo = self._buildComboBox(comboValues, comboWidth, firstEmpty)
		self.combo.WIDTH = comboWidth
		layout.addWidget(self.combo)

		self.clearButton = QtGui.QPushButton(self)
		self.clearButton_ID = id(self.clearButton)
		self.clearButton.setText('x')
		self.clearButton.hide()
		self.clearButton.clicked.connect(self.clearSelection)

		# operator button ( is / is_not )
		self.operatorButton = OperatorButton(self)
		self.operatorButton.setCheckable(True)
		self.operatorButton.clicked.connect(self.setOperator)
		self.operatorButton.setStyleSheet('QPushButton:checked{background-color:transparent}')

		for but in (self.clearButton, self.operatorButton):
			but.setFixedSize(15, 20)
			but.setFlat(True)
			layout.addWidget(but)


	def _buildComboBox(self, comboValues, comboWidth, firstEmpty):
		self._debug3('')
		combo = QtGui.QComboBox(self)
		combo.setFocusPolicy(Qt.NoFocus)
		count = 0
		if comboValues:
			if comboValues[0]!='' and firstEmpty:
				combo.addItem('')
				count += 1
			for v in comboValues:
				if v not in (None,''):
					combo.addItem(v)
					count += 1
			height = count * 13
			if height > 666:
				height = 666
			combo.view().setMinimumHeight(height)
		if comboWidth:
			combo.setMinimumWidth(comboWidth)
			combo.setMaximumWidth(comboWidth)
		combo.sizePolicy().setHorizontalPolicy(QtGui.QSizePolicy.Expanding)

		combo.currentIndexChanged.connect(self.onChanged)
		combo.currentIndexChanged.connect(self.setClearButtonVisibility)
		return combo

	def setValue(self, value, blockSignals=False, setClearButton=True):
		try: self._debug2(str(value))
		except: pass
		qth.setValue(self.combo, value, blockSignals)
		if setClearButton and blockSignals:
			self.setClearButtonVisibility()

	def getValue(self):
		self._debug2('')
		return self.combo.currentText()

	def isActive(self):
		self._debug2('')
		value = qth.getComboValue(self.combo)
		return value not in (None, [], '')

	def onChanged(self, i=None):
		self._debug2('')
		if i is None:
			i = self.combo.currentIndex()
		self.setClearButtonVisibility()
		self.currentIndexChanged.emit(i)

	def clearSelection(self, *x):
		self._debug2('')
		self.combo.blockSignals(True)
		self.combo.setCurrentIndex(0)
		self.combo.blockSignals(False)
		self.setClearButtonVisibility()
		self.onChanged()

	def setOperator(self, state, blockSignals=False, setChecked=False):
		self._debug2('')
		if setChecked:
			self.operatorButton.blockSignals(True)
			self.operatorButton.setChecked(state)
			self.operatorButton.blockSignals(False)
		self.operator = self._operators[state]
		self.operatorButton.setShit()
		self.operatorButton.repaint()
		if not blockSignals:
			self.onChanged()

	def setClearButtonVisibility(self, *x):
		self._debug3('')
		if self.isActive():
			if not self.combo.WIDTH:
				self.combo.WIDTH = self.combo.width()
			self.combo.setMinimumWidth(self.combo.WIDTH-17)
			self.combo.setMaximumWidth(self.combo.WIDTH-17)
			self.clearButton.show()
		else:
			self.combo.setMinimumWidth(self.combo.WIDTH)
			self.combo.setMaximumWidth(self.combo.WIDTH)
			self.clearButton.hide()

	def enterEvent(self, event):
		self._debug3('')
		self.operatorButton.setShit(True)

	def leaveEvent(self, event):
		self._debug3('')
		self.operatorButton.setShit()


class OperatorButton(QtGui.QPushButton):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.OperatorButton')

	def mouseReleaseEvent(self, event):
		self._debug('')
		super(OperatorButton, self).mouseReleaseEvent(event)
		self.setShit()

	def setShit(self, force=False):
		self._debug3('')
		if self.isChecked():
			self.setIcon(qicons.view.equal_not.QIcon)
		elif force:
			self.setIcon(qicons.view.equal.QIcon)
		else:
			self.setIcon(qicons.gui.transparent.QIcon)


class _DateOperatorMenu(q.QMenu):
	signal_changed = QtCore.Signal()
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar._DateOperatorMenu')

	def __init__(self, parent, defaultValue='is'):
		self._debug3('')
		super(_DateOperatorMenu, self).__init__(parent)
		self.DICT = self.__dict__
		self.value = defaultValue
		if defaultValue:
			self.on_changed(defaultValue, False)

		qth.makeAction(self, 'Before', lambda *x: self.on_changed('before'),
		               icon=qicons.arrow.thin_left_8)
		qth.makeAction(self, 'On', lambda *x: self.on_changed('is'),
		               icon=qicons.view.equal)
		qth.makeAction(self, 'After', lambda *x: self.on_changed('after'),
		               icon=qicons.arrow.thin_right_8)

	def on_changed(self, when, *x):
		if not x:
			self._debug('') # avoid anoying logging while building
		if when == 'before':
			self.parent().setIcon(qicons.arrow.thin_left_8.QIcon)
		if when == 'is':
			self.parent().setIcon(qicons.view.equal.QIcon)
		if when == 'after':
			self.parent().setIcon(qicons.arrow.thin_right_8.QIcon)

		if when != self.value:
			self.value = when
			self.signal_changed.emit()



##class DateEdit(q.QDateEdit):
##	clicked = QtCore.pyqtSignal()
##	def __init__(self, parent):
##		super(DateEdit, self).__init__(parent)
##		self.setMinimumSize(QtCore.QSize(88, 0))
##		self.setMaximumSize(QtCore.QSize(88, 16777215))
##		self.setCalendarPopup(True)
##		import datetime as dt
##		self.setDate(dt.datetime.now())
##		self.setDisplayFormat('MMM d')
##		self._isEnabled = False
##		#self.lineEdit.mousePressEvent = lambda
##
##		class LineEdit(q.QLineEdit):
##			clicked = QtCore.Signal()
##			def mousePressEvent(self, event):
##				super(LineEdit, self).mousePressEvent(event)
##				self.clicked.emit()
##		self.setLineEdit(LineEdit())
##
##		self.lineEdit().clicked.connect(lambda: self.setEnabled(True))
##
##	def mousePressEvent(self, event):
##		super(DateEdit, self).mousePressEvent(event)
##		self.setEnabled(True)
##
##
##	def setEnabled(self, state):
##		if label.today:
##			self.setStyleSheet(['color:grey;font-weight:bold',''][state])
##		self._isEnabled = state



class DateFilter(q.QWidget):
	signal_changed = QtCore.Signal()
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.DateFilter')

	def __init__(self, parent, config):
		self._debug2('')
		super(DateFilter, self).__init__(parent)
		self._config = config
		#widget.setStyleSheet('background-color:orange')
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
		#LABEL.setStyleSheet('background-color:orange')
		LABEL.setFixedSize(LABEL_WIDTH, 15)
		LABEL.setAlignment(Qt.AlignRight|Qt.AlignBottom)

		self.dateEdit = DateEdit(calendarPopup=True, clearable=True)
		self.dateEdit.setValue(dt.date(2015,03,01), True)

		self.dateEdit.dateChanged.connect(lambda x: self.signal_changed.emit())
		self.menu.signal_changed.connect(lambda: self.signal_changed.emit())

		layout.addWidget(LABEL)
		layout.addWidget(butt)
		layout.addWidget(self.dateEdit)

	def getFiltersYeah(self):
		self._debug2('')
		if self.dateEdit.active:
			key = self._config['code']
			return [key, self.menu.value, self.dateEdit.date().toPyDate()]
		else:
			return []

	def getValue(self):
		return self.dateEdit.date().toPyDate()



class PlainTextEdit(QtGui.QPlainTextEdit):
	'''LineEdit with key events'''
	# todo: fix unicode - scandinavian chars etc
	plainTextEdit_changed = QtCore.pyqtSignal(unicode)
	def __init__(self, parent=None):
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


class _SecretClickLabel(QtGui.QLabel):
	"""Label with mouseover. Not in use"""
	checkStateChanged = QtCore.pyqtSignal(bool)
	def __init__(self, parent):
		super(_SecretClickLabel, self).__init__(parent)
		self.setMouseTracking(True)
		self.checkState = False

	def mouseReleaseEvent(self, event):
		super(_SecretClickLabel, self).mouseReleaseEvent(event)
		if self.checkState:
			self.setStyleSheet('color:orange')
		else:
			self.setStyleSheet('color:yellow')
		self.checkState = not self.checkState
		self.checkStateChanged.emit(self.checkState)

	def mousePressEvent(self, event):
		super(_SecretClickLabel, self).mousePressEvent(event)
		self.setStyleSheet('color:%s' % ['yellow','orange'][self.checkState])

	def enterEvent(self, event):
		if not self.checkState:
			self.setStyleSheet('color:orange')

	def leaveEvent(self, event):
		if not self.checkState:
			self.setStyleSheet('')



class QuickFilterButton(q.QPushButton):
	signal_clicked = QtCore.Signal()
	signal_toggle = QtCore.Signal(str)

	def __init__(self, parent, what, label, icon):
		super(QuickFilterButton, self).__init__(parent)
		self.what = what
		self.setStyleSheet("""QPushButton {
				                    padding-top: 4px;
				                    padding-bottom: 4px;
				                    padding-left: 5px;
				                    /*padding-right: 1px;*/
				                    background: rgb(85,85,85);
				                    color: #FFF;
				                    border: solid 1px #20538D;
				                    border-radius: 4px;
				                 }
				                QPushButton::hover {
				                    background: rgb(99,99,99);
				                 }
				                QPushButton::checked {
				                    background: green;
				                    color: white;
				                 }""")
		self.setIcon(icon)
		self.setCheckable(True)
		self.setText(label)
		self.clicked.connect(self.onClicked)
		self.setFocusPolicy(Qt.NoFocus)

	def onClicked(self, *x):
		if q.QApplication.keyboardModifiers() in (Qt.AltModifier, Qt.ControlModifier):
			print 'ALT KEY DOWN'
			self.signal_toggle.emit(self.what)
		else:
			self.signal_clicked.emit()


class LinkLabel(q.QLabel):
	linkColor = 'rgb(200,200,200)'
	def __init__(self, parent, url, text, width):
		super(LinkLabel, self).__init__(parent)
		self._selected = False
		#self.setAttribute(Qt.WA_Hover)
		self.setMouseTracking(True)
		#self.linkActivated.connect(self.magickLINKSclickeddd)
		self._url = url
		self._text = text
		self._currentColor = None
		self.setText()
		self.setMaximumWidth(width)
		#self.setFlat(True)

	def setText(self, color=None):
		if self._url == 'clear':
			color = 'yellow'
		elif self._currentColor:
			color = self._currentColor
		else:
			color = color or self.linkColor
		#decoration = ('decoration:none','')[color=='lightBlue']
		super(LinkLabel, self).setText('<a href="%s" style="color:%s;">%s</a>' \
		                               % (self._url,color,self._text))# background-color:blue

	def mousePressEvent(self,event):
		super(LinkLabel, self).mousePressEvent(event)
		self._currentColor = 'orange'
		self.setText()

	def enterEvent(self,event):
		super(LinkLabel, self).enterEvent(event)
		self.setText('lightBlue')

	def leaveEvent(self,event):
		super(LinkLabel, self).enterEvent(event)
		self.setText()

	def setActive(self, state):
		self._currentColor = 'orange'
		self.setText()


class DebugWidget(q.QWidget):
	def __init__(self, parent):
		super(DebugWidget, self).__init__(parent)
		lay = q.QHBoxLayout(self)
		self.setContentsMargins(0,0,0,0)
		lay.setContentsMargins(0,0,0,0)
		lay.setSpacing(0)

		butt1 = FlatHoverButt(self, tip='Save Settings b579',
		                      icon=qicons.actions.save_grey.QIcon)
		butt1.clicked.connect(lambda *x: parent.saveSettings(called_from='DebugWidget'))

		butt2 = FlatHoverButt(self, tip='Restore Settings b579',
		                              icon=qicons.actions.undo_grey_16.QIcon)
		butt2.clicked.connect(lambda *x: parent.applySettings())

		butt3 = FlatHoverButt(self, tip='Show Filters b579',
		                      icon=qicons.icons.info_12.QIcon)
		butt3.clicked.connect(self.showDebugDialog)

		lay.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Fixed))
		lay.addWidget(butt3)
		lay.addWidget(butt2)
		lay.addWidget(butt1)
		lay.addItem(QtGui.QSpacerItem(20, 1, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Fixed))

	def showDebugDialog(self, *x):
		box = self.parent()
		if hasattr(box, 'getCondition'):
			filters = self.parent().getCondition()
		else:
			filters = self.parent().getFiltersNEW()

		try:
			values = self.parent().getValues()
		except:
			try:
				values = self.parent().getGuiValues('showDebugDialog')
			except:
				values = 'fuck no'
		import pprint

		text = [str(self.parent()),
		        '\n', '-' * 100, '\n',
		        pprint.pformat(filters),
		        '\n', '-' * 100, '\n',
		        pprint.pformat(values),
		        '\n\nsdlskldk2',
		        ]
		text = '\n'.join(text)
		from qshot.gui.misc import Message
		dialog = Message(self, 'Environment', text)
		dialog.resize(1000, 900)
		dialog.gui.plainTextEdit.setStyleSheet('font: 9pt "courier";')
		dialog.show()
		#self.gsggsgsgs = dialog


##if __name__=='__main__':
##	app = QtGui.QApplication([])
##	widget = DateFilter(None, config={
##	                           'code':  'comp_week',
##	                           'label': 'Shoot Date',
##	                           'operator': ['before', 'on', 'after'],
##	                           'type':  'date',
##	                           'start':  dt.date(2014,8,1),
##	                           'end':    dt.date(2015,7,1)})
##	widget.show()
##	app.exec_()