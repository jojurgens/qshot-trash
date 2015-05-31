import datetime as dt
from qshot.qt import QtGui, Qt, QtCore
q = QtGui
import qshot
import qshot.loggers as loggers
import qshot.icons2 as qicons2
import qshot.qt.qthelpers as qth
import qshot.qt.widgets.lineEdit as qtline
import sidebar_widgets as sbwidgets

COMBO_WIDTH = 1

class Box2(q.QFrame):
##    signal_box2_changed = QtCore.pyqtSignal(object)
	signal_box_changed_2015 = QtCore.Signal(object)
	_boxType = None
	

	def __init__(self, parent, name, config_page, height=None, **swallow):
		super(Box2, self).__init__(parent)
		assert isinstance(parent, QtGui.QWidget)
		assert isinstance(name, basestring)
		assert isinstance(config_page, dict)

		self._name = '%s/%s/%s' % (config_page['page_type'],
		                           config_page['projectname'], name)
		self.setObjectName(self._name)
		logname = "Box2 <%s> '%s'" % (self.__class__.__name__, self._name)
		self._debug("INIT %s" % (logname))
		self.DICT = self.__dict__
##		self.values = values
##		self.dirty = False
##		#self.name = name
		self.widgets = []
		self.dwidgets = {}
		self.config_page = config_page

		if height:
			self.setMinimumHeight(height)
			self.setMaximumHeight(height)

		self.mainLayout = q.QVBoxLayout(self)
		self.mainLayout.setContentsMargins(5,10,5,10) # l t r b
		self.setLayout(self.mainLayout)

		self.build()
		self._debug2('Box2.__init__ DONE')

	def __build(): pass

	def build(self):
		#raise Exception('The build method must be implemented on the subclass')
		pass

	def _buildDebugBar(self):
		self.debugWidget = sbwidgets.DebugWidget(self)
		self.mainLayout.addWidget(self.debugWidget)


	def __filters(): pass


	def getCondition(self, called_from=''): # not in use yet
		filters = self.getFiltersSHITBANG()
		if not filters:
			return {}
		condition = {
			    'operator': 'all',
			    'hello': 'Box2.getCondition',
		        'widget': self.objectName(),
		        'join_path': self.join_path(),
			    'called_from': called_from,
			    'conditions': [self.getFiltersSHITBANG()]
			}
		if self.join_path():
			condition['join_path'] = self.join_path()
		return condition


	def join_path(self):
		return ''

	def __misc(): pass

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

	def qsettings(self, values=False):
		return QtCore.QSettings(*qshot.__id__)

	def settings(self): # new qt naming
		return self.qsettings().value('widgets///'+self.objectName(), {})

	def saveSettings(self, data=None, called_from=''):
		data = data or self.getGuiValues('saveSettings')
		qsettings = self.qsettings()
		qsettings.setValue('widgets///'+self.objectName(), data)
		return qsettings, data


class Box_EntityList(Box2):
	_boxType = 'EntityList'

	def selectItems(self, entities, blockSignals=True):
		self._debug('')
		self.content.select_items(entities, blockSignals)
	setValue = selectItems
	set_value = selectItems

	def selectAll(self, blockSignals=False):
		self._debug('')
		self.content.blockSignals(True)
		self.content.selectAll()
		self.content.blockSignals(False)
		if not blockSignals:
			self.onChanged()

	def getGuiValues(self, called_from):
		values = {
		    'selected': [{'id': int(x['id']), 
		                  'code': x['code'], 
		                  'entity_type': 'Sequence'}
		                 for x in self.content.selectedEntities()],
		    'step': self.content.step,
		    'order_by': self.content.order_by
		}
		return values

	def getFilterValues(self, called_from):
		guiValues = self.getGuiValues('getFilterValues')
		#if 'seqlist' in self.objectName(): 
		return [{'id': int(x['id']),'entity_type':'Sequence'} 
	            for x in self.content.selectedEntities()]

	def getFiltersSHITBANG(self): 
		if 'seqlist' in self.objectName(): 
			filterValues = self.getFilterValues('getFiltersNEW')
			if filterValues:
				return ['id', 'is', filterValues]
			return []
		else:
			raise Exception('failwhale')
	
	def hasFilters(self):
		self._debug2('')
		return len(self.getFilterValues('hasFilters'))>0

class Box_FilterRows(Box2):
	_boxType = 'FilterRows'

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
			if isinstance(entry, dict) and entry['guiType'] == 'date':
				self._buildNewStyleWidget(entry)
			else:
				self._buildComboWidget(entry)
		self._debug2('Box_FilterRows.build DONE')

		self._buildDebugBar()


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

	def getWidget(self, key):
		if hasattr(self, 'f_'+key):
			return getattr(self, 'f_'+key)
		return getattr(self, key)


	def getGuiValues(self):
		self._debug2('')
		from qshot.qt.qthelpers import getValue

		values = {}
		for entry in self.rows():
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



	def getFilterValues(self, called_from):
		guiValues = self.getGuiValues('getFilterValues')
		#if 'seqlist' in self.objectName(): 
		return [{'id': int(x['id']),'entity_type':'Sequence'} 
	            for x in self.content.selectedEntities()]

	def getFiltersSHITBANG(self): 
		if 'seqlist' in self.objectName(): 
			filterValues = self.getFilterValues('getFiltersNEW')
			if filterValues:
				return ['id', 'is', filterValues]
			return []
		else:
			raise Exception('failwhale')

	def getCondition(self, called_from='?'):
		import qshot.gui.pages.sidebar_filters as epl; reload(epl)
		return epl.Box_FilterRows__getCondition(self, called_from)


	def hasFilters(self):
		self._debug2('')
		return self.getCondition('hasFilters') != {}


	def _buildNewStyleWidget(self, config):
		self._debug3("_buildNewStyleWidget '%s'" % config['code'])
		dateFilter = sbwidgets.DateFilter(self, config)
		self.mainLayout.addWidget(dateFilter)
		dateFilter.signal_changed.connect(
		    lambda *x: self.onChanged())
		setattr(self, 'f_'+config['code'], dateFilter)
		return dateFilter


	def _buildComboWidget(self, entry):
		self._debug3("_buildNewStyleWidget '%s' '%s'" % (entry.code,entry.label))
		comboWidget = sbwidgets.ClearableComboWidget(self, entry.label,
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


	def _buildComboBox(self, values):
		"""Used by Tagstr"""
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

	#@qshot.catch_errors
	def saveSettings(self, called_from=''): # Box_FilterRows
		self._debug2('')
		data = {}
		for entry in self.rows():
			widget = getattr(self, 'f_'+entry['code'])
			value = widget.getValue()
			if hasattr(widget, 'operatorButton'):
				data[entry['code']] = [value, widget.operatorButton.isChecked(), True]
			else:
				print 'widget %s has no operatorButton' % widget
		return super(Box_FilterRows, self).saveSettings(data)


	#@qshot.catch_errors
	def applySettings(self): # Box_FilterRows
		self._debug2('')
		settings = self.settings()
		for key, entry in settings.items():
			if len(entry)==2:
				value, operatorButtonChecked, active = entry[0], entry[1], True
			else:
				value, operatorButtonChecked, active = entry

			widget = self.getWidget(key)

			if hasattr(widget, 'setValue'):
				widget.setValue(value, True)
			else:
				qth.setValue(widget, value, True)
			if hasattr(widget, 'setOperator'):
				widget.setOperator(operatorButtonChecked,
				                   blockSignals=True,
				                   setChecked=True)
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
