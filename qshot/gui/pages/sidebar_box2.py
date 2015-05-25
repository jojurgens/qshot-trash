import datetime as dt
from qshot.qt import QtGui, Qt, QtCore
q = QtGui
import qshot.loggers as loggers
import qshot.icons2 as qicons2
import qshot.qt.qthelpers as qth
import qshot.qt.widgets.lineEdit as qtline

LABEL_WIDTH = 65
COMBO_WIDTH = 1

class Box(q.QFrame):
##    signal_box2_changed = QtCore.pyqtSignal(object)
	signal_box_changed_2015 = QtCore.Signal(object)

	def __init__(self, parent=None, what='', values=None, height=None,
	             show_count=False, lazy=False, **swallow):
		super(Box, self).__init__(parent)
		self.logname = "Box <%s> '%s'" % (self.__class__.__name__, what)
		self._debug("INIT %s" % (self.logname))
		assert isinstance(what, basestring)
		self.DICT = self.__dict__
##        self.current_filters = []
		self.values = values
		self.dirty = False
		self.what = what
		self.widgets = []

		if height:
			self.setMinimumHeight(height)
			self.setMaximumHeight(height)

		self.mainLayout = q.QVBoxLayout(self)
		self.mainLayout.setContentsMargins(5,10,5,10) # l t r b
		self.setLayout(self.mainLayout)

		if not lazy:
			self.build()
		self._debug2('Box.__init__ DONE')


	def build(self):
		#raise Exception('The build method must be implemented on the subclass')
		pass


##    def load(self, gui_values):
##        raise Exception('The load method must be implemented on the subclass')
##    def getFilters(self, called_from='?'):
##        raise Exception('The get_filters method must be implemented on the subclass')
##    def has_filters(self):
##        raise Exception('The has_filters method must be implemented on the subclass')


	def onChanged(self, *x):
		self._debug('')
		self.signal_box_changed_2015.emit('abcde')


	def clear_selection(self, blockSignals=False):
		self._debug('')
		#print 'clear_selection', self
		for widget in self.widgets:
			if isinstance(widget, qtline.ClearableLineEdit):
				widget.clear(blockSignals=True)
			elif isinstance(widget, q.QComboBox):
				widget.blockSignals(True)
				widget.setCurrentIndex(0)
				widget.blockSignals(False)
			elif hasattr(widget, 'setValue'):
				widget.setValue(None, blockSignals=True)
			else:
				qth.setValue(widget, None, blockSignals=True)
##        self.set_dirty(False)
		if not blockSignals:
			self.onChanged()


	def _add_label_widget_pair(self, label, widget, clearButton=False):
		self._debug2('')
##        label = q.QLabel(text+' ')
##        label.setMinimumWidth(66)
##        label.setMaximumWidth(66)
##        label.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignRight|QtCore.Qt.AlignVCenter)
##
##        layout = q.QHBoxLayout()
##        layout.addWidget(label)
##        layout.addWidget(widget)
##
##        if clearButton:
##            butt = q.QPushButton
		row = WidgetRow(self, label, widget, clearButton)
		self.mainLayout.addWidget(row)
		self.widgets.append(widget)
		return row


class Box_FilterRows(Box):
	"""oogga boogaa"""

	def __init__(self, *args, **kwargs):
		self._debug2("Box_FilterRows <%s>'" % (self.__class__.__name__))
		self._entries = None
		super(Box_FilterRows, self).__init__(*args, **kwargs)
		self.setContentsMargins(0,0,0,0) # l t r b
		self.mainLayout.setContentsMargins(5,10,0,10) # l t r b
		self._debug2('Box_FilterRows.__init__ DONE')

	def rows(self):	
		if not self._entries:
			self._entries = self._setRows()
		return self._entries

	def build(self):
		self._debug2('Box_FilterRows.build()')
		for entry in self.rows():
			if isinstance(entry, dict):
				if entry['guiType'] == 'date':
					#self._debug('_buildNewStyleWidget')
					self._buildNewStyleWidget(entry)
				else:
					#self._debug('_buildComboWidget')
					self._buildComboWidget(entry['code'], entry['label'],
					                       entry['operator'], entry['values'])                    
			else:
				if isinstance(entry, list):
					self._buildComboWidget(*entry)
				else:
					self._buildComboWidget_REFACTOR(entry)
		self._debug2('Box_FilterRows.build DONE')


	def _addRow(self, code, label, values=None, operator=None, widgetType='combo', 
	                any_none=None, **kwargs):
		self._debug2('%s/%s' % (code, label))
		if not operator:
			if widgetType == 'date':
				operator = ['before', 'on', 'after']
			else:
				operator = ['is','is_not']

		if widgetType == 'combo':
			values = values or []
			#values = ['- None','- Any'] + values
			import sidebar
			return sidebar.RowConfig('combo', code, label, operator, values)
		
		kwargs.update({'code':  code,   
		               'label': label,  
		               'values': values, 
		               'operator': operator, 
		               'guiType':  widgetType})
		return kwargs


	def getValues(self):
		self._debug2('')
		from qshot.qt.qthelpers import getValue

		values = {}
		for entry in self.rows():
			if isinstance(entry, (list,tuple)):
				k = entry[0]
			else:
				k = entry['code']

			widget = getattr(self, 'f_'+k)

			if hasattr(widget, 'getFiltersYeah'):
				widgetValue = widget.getFiltersYeah()
				if widgetValue:
					k, operator, value = widgetValue
				else:
					k, operator, value = k, None, None                    
				values[k] = {'code': k,
				             'enabled': True,
				             'negate': False,
				             'operator': operator, 
				             'value': value}
			else:
				if hasattr(widget, 'operator'):
					operator = widget.operator
				else:
					operator = 'is'
				value = widget.getValue()
				if value=='yes':
					value = True
				elif value == 'no':
					value = False
				values[k] = {'code': k,
				             'enabled': True,
				             'negate': False,
				             'operator': operator, 
				             'value': value}
		return values


	def getFilters(self, called_from='?'):
		self._debug('')
		values = self.getValues()
		entries = []
		url = []
		for k, entry in values.items():
			if entry['value'] not in ('',None):
				entries.append([k, entry['operator'], entry['value']])

		if entries:
			filters = {
			    'operator': 'all',
			    'hello': 'shot_solan_filters',
			    'conditions': entries
			}
		else:
			filters = {}
		#import     pprint
		#print 'Box_FilterRows.get_filters():'
		#pprint.pprint(filters)
		return filters


	def has_filters(self):
		self._debug2('')
		#self._debug('')
		filters = self.getFilters('has_filters')
		if not filters:
			return False
		return True

	def _build_comboBox(self, values):
		self._debug2('')
		# only used by tagstr combo
		combo = q.QComboBox(self)
		combo.setFocusPolicy(Qt.NoFocus)
		combo.addItem('')
		for v in values:
			combo.addItem(v)
		combo.sizePolicy().setHorizontalPolicy(q.QSizePolicy.Expanding)
		height = len(values)*14
		if height > 666:
			height = 666
		combo.view().setMinimumHeight(height)
		combo.currentIndexChanged.connect(lambda *x: self.onChanged())
		return combo

	def _buildNewStyleWidget(self, config):
		self._debug3("_buildNewStyleWidget '%s'" % config['code'])
		dateFilter = DateFilter(self, config)
		self.mainLayout.addWidget(dateFilter)
		dateFilter.signal_changed.connect(
		    lambda *x: self.onChanged())
		setattr(self, 'f_'+config['code'], dateFilter)
		return dateFilter


	def _buildComboWidget(self, code, label, operator, data):
		self._debug3("_buildNewStyleWidget '%s' '%s'" % (code,label))    
		comboWidget = ClearableComboWidget(
		    self, label, data, comboWidth=135, operator=operator)
		comboWidget.currentIndexChanged.connect(
		    lambda *x: self.onChanged())
		self.mainLayout.addWidget(comboWidget)
		self.widgets.append(comboWidget)
		setattr(self, 'f_'+code, comboWidget)
		self._debug3("_buildNewStyleWidget '%s' '%s' DONE" % (code,label))   


	def _buildComboWidget_REFACTOR(self, entry):
		self._debug3("_buildNewStyleWidget '%s' '%s'" % (entry.code,entry.label))    
		comboWidget = ClearableComboWidget(self, entry.label, 
		                                   entry.values,
		                                   comboWidth=entry.width, 
		                                   operator=entry.operator)
		comboWidget.currentIndexChanged.connect(
		    lambda *x: self.onChanged())
		self.mainLayout.addWidget(comboWidget)
		self.widgets.append(comboWidget)
		setattr(self, 'f_'+entry.code, comboWidget)
		self.setToolTip(entry.html())
		self._debug3("_buildNewStyleWidget '%s' '%s' DONE" % (entry.code,entry.label))    

	def _add_any_none_to_entries(self, entries):
		self._debug2('')
		"""Adds 'none 'and 'all' to combos. entries - if the combo values are given
        as a old style list)"""
		# MOVE THIS TO COMBO OR SOMETHING
		for i, x in enumerate(entries):
			if not isinstance(x, dict):
				entries[i][3] = ['- None','- Any'] + entries[i][3]
		return entries


	#@qshot.catch_errors
	def save_settings(self):
		self._debug2('')
		data = {}
		for entry in self.rows():
			widget = getattr(self, 'f_'+entry['code'])
			value = widget.getValue()
			data[entry['code']] = [value, widget.operatorButton.isChecked()]

		qsettings = QtCore.QSettings(*qshot.__id__)
		qsettings.setValue('widgets///'+self._settings_name, data)

		import pprint
		self.setToolTip('<pre>%s\n\n%s</pre>' % (pprint.pformat(self.get_filters()),
		                                         pprint.pformat(data)))
		return qsettings, data


	#@qshot.catch_errors
	def apply_settings(self):
		self._debug2('')
		settings = QtCore.QSettings(*qshot.__id__)\
		    .value('widgets///'+self._settings_name, {})
		for key, (value, operatorButtonChecked) in settings.items():
			#settings.pop(key)
			widget = getattr(self, 'f_'+key, None)
			if not widget:
				widget = getattr(self, key, None)
			if not widget:
				continue
			if hasattr(widget, 'setValue'):
				widget.setValue(value, True)
			else:
				qth.setValue(widget, value, True)
			if operatorButtonChecked:
				widget.setOperator(operatorButtonChecked,
				                   blockSignals=True, setChecked=True)
		return settings




class WidgetRow(q.QFrame):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.WidgetRow')

	def __init__(self, parent, text, widget, clearButton=False):
		self._debug2('WidgetRow %s' % text)
		super(WidgetRow, self).__init__(parent)
		self._initialWidgetWidth = 0
		self.widget = widget
		layout = q.QHBoxLayout(self)
		self.setLayout(layout)
		self.setContentsMargins(0,0,0,0)
		layout.setContentsMargins(0,0,0,0)
		layout.setSpacing(0)

		label = q.QLabel(text+'  ')
		label.setMinimumWidth(66)
		label.setMaximumWidth(66)
		label.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignRight|QtCore.Qt.AlignVCenter)

		layout.addWidget(label)
		layout.addWidget(widget)
		self.label = label
##        if clearButton:
##            self.clearButton = q.QPushButton('')
##            #self.clearButton.setMi
##            self.clearButton.setFlat(True)
##            self.clearButton.setFixedSize(20,20)
##            self.clearButton.clicked.connect(self._on_button_clicked)
##            #self.clearButton.hide()
##            layout.addWidget(self.clearButton)
##
##        self.widget.currentIndexChanged.connect(self._on_widget_changed)
##
##    def _on_widget_changed(self, index):
##        #self._initialWidgetWidth = self.widget.width()
##        #self.widget.setMinimumWidth(self._initialWidgetWidth-20)
##        #self.widget.setMaximumWidth(self._initialWidgetWidth-20)
##        self.clearButton.setText(['','x'][index>0])
##        #self.clearButton.setText('x')#setVisible(index!=0)
##
##    def _on_button_clicked(self, *x):
##        #self.widget.setMinimumWidth(self._initialWidgetWidth)
##        #print self._initialWidgetWidth
##        #self.widget.setMaximumWidth(656565)
##        self.clearButton.setText('')
##        self.widget.setCurrentIndex(0)


class OperatorButton(QtGui.QPushButton):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.OperatorButton')

	def mouseReleaseEvent(self, event):
		self._debug('')
		super(OperatorButton, self).mouseReleaseEvent(event)
		self.setShit()

	def setShit(self, force=False):
		self._debug3('')
		if self.isChecked():
			self.setIcon(qicons2.view.equal_not.QIcon)
		elif force:
			self.setIcon(qicons2.view.equal.QIcon)
		else:
			self.setIcon(qicons2.gui.transparent.QIcon)


class _SecretClickLabel(QtGui.QLabel):
	"""Label with mouseover. Not in use"""
	pass
##    checkStateChanged = QtCore.pyqtSignal(bool)
##    def __init__(self, parent):
##        super(_SecretClickLabel, self).__init__(parent)
##        self.setMouseTracking(True)
##        self.checkState = False
##
##    def mouseReleaseEvent(self, event):
##        super(_SecretClickLabel, self).mouseReleaseEvent(event)
##        if self.checkState:
##            self.setStyleSheet('color:orange')
##        else:
##            self.setStyleSheet('color:yellow')
##        self.checkState = not self.checkState
##        self.checkStateChanged.emit(self.checkState)
##
##    def mousePressEvent(self, event):
##        super(_SecretClickLabel, self).mousePressEvent(event)
##        self.setStyleSheet('color:%s' % ['yellow','orange'][self.checkState])
##
##    def enterEvent(self, event):
##        if not self.checkState:
##            self.setStyleSheet('color:orange')
##
##    def leaveEvent(self, event):
##        if not self.checkState:
##            self.setStyleSheet('')


class ClearableComboWidget(QtGui.QWidget):
	currentIndexChanged = QtCore.Signal(int)
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.ClearableComboWidget')

	def __init__(self, parent,
	             labelText = '',
	             comboValues=None,
	             labelWidth = LABEL_WIDTH,
	             comboWidth = None,
	             showClearButton=True,
	             showOperatorButton=True,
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
		self.combo = self._build_comboBox(comboValues, comboWidth, firstEmpty)
		self.combo.WIDTH = comboWidth
		layout.addWidget(self.combo)

		self.clearButton = QtGui.QPushButton(self)
		self.clearButton_ID = id(self.clearButton)
		self.clearButton.setText('x')
		#self.clearButton.hide()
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


	def _build_comboBox(self, comboValues, comboWidth, firstEmpty):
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
		self._debug2('')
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
		self._debug2('')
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
		               icon=qicons2.arrow.thin_left_8)
		qth.makeAction(self, 'On', lambda *x: self.on_changed('is'), 
		               icon=qicons2.view.equal)
		qth.makeAction(self, 'After', lambda *x: self.on_changed('after'), 
		               icon=qicons2.arrow.thin_right_8)

	def on_changed(self, when, *x):
		if not x:
			self._debug('') # avoid anoying logging while building
		if when == 'before':
			self.parent().setIcon(qicons2.arrow.thin_left_8.QIcon)
		if when == 'is':
			self.parent().setIcon(qicons2.view.equal.QIcon)
		if when == 'after':
			self.parent().setIcon(qicons2.arrow.thin_right_8.QIcon)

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
		#widget.setStyleSheet('background-color:orange')
		layout = q.QHBoxLayout(self)

		from qshot.gui.widgets import FlatHoverButt
		from qshot.qt.qtwidgets import DateEdit
		butt = FlatHoverButt(self)
		butt.setMaximumWidth(20)
		self.menu = _DateOperatorMenu(butt)
		butt.setMenu(self.menu)
		butt.setIcon(qicons2.arrow.thin_right_8.QIcon)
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