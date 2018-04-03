import datetime as dt
import pprint
from qshot.qt import QtGui, Qt, QtCore
q = QtGui
import qshot
import qshot.loggers as loggers
import qshot.config as CONFIG
import qshot.icons2 as qicons2
import qshot.qt.qthelpers as qth
import qshot.qt.widgets.lineEdit as qtline
import qshot.lib.debug
import sidebar_widgets as sbwidgets
import filterwidgets
import sidebar_filters_compat

_LOGNAME = loggers.get_logname(__file__)

class Box2(q.QFrame):
##    signal_box2_changed = QtCore.pyqtSignal(object)
	_refactorStuff_sep2017 = False
	signal_box_changed_2015 = QtCore.Signal(object)
	_debug = loggers.register_logger(_LOGNAME+'SideBar').debug
	_boxType = None


	def __init__(self, parent, name, config_page, height=None, **swallow):
		self._debug('')
		super(Box2, self).__init__(parent)
		##assert isinstance(parent, QtGui.QWidget), str(parent)
		assert isinstance(name, basestring)
		##assert isinstance(config_page, dict)

		self._name = '%s/%s/%s' % (config_page['page_type'],
		                           config_page['projectname'], name)
		self.setObjectName(self._name)
		self.app18 = qshot.connect_app2018(self)

		logname = "Box2 <%s> '%s'" % (self.__class__.__name__, self._name)
		self._debug("INIT %s" % (logname))
		self.DICT = self.__dict__
##		self.values = values
##		self.dirty = False
##		#self.name = name
		self.widgets = []
		self.dwidgets = {}
		self._noLeaks = [] # 2.6.5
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
		if not CONFIG.debug2.sidebarBoxes_saveRestoreButtons:
			return
		self.debugWidget = sbwidgets.DebugWidget(self)
		self.mainLayout.addWidget(self.debugWidget)


	def __filters(): pass


	def getCondition(self, caller=''):
		if self._refactorStuff_sep2017:
			return sidebar_filters_compat.Box_SmShotData__getCondition(self, caller)
		else:
			filters = self.getBoxFilters()
			if not filters:
				return {}
			condition = {
				    'operator': 'all',
				    '_hello': self.objectName()+'/e891',
				    'conditions': filters
				}
			condition.update(self.extraFilterData())
			return condition

	def hasFilters(self): # Box2
		return self.getCondition('hasFilters') != {}

	def extraFilterData(self):
		return {}

	def __misc(): pass

	def onChanged(self, *x):
		self._debug('')
		self.signal_box_changed_2015.emit('abcde')

	def clearSelection(self, blockSignals=False):
		self._debug('')
		#print 'clear_selection', self
		for widget in self.widgets:
			if isinstance(widget, qtline.ClearableLineEdit):
				widget.clear(blockSignals=True)
			elif isinstance(widget, q.QComboBox):
				widget.blockSignals(True)
				widget.setCurrentIndex(0)
				widget.blockSignals(False)
			elif hasattr(widget, 'clearSelection'):
				widget.clearSelection(blockSignals=True)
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

	def boxSettings(self): # rename
		prefs = self.app18.preferences2018.get(self.objectName(), {})
		return prefs
		#try:
		#	return self.qsettings().value('box2:'+self.objectName(), {})
		#except TypeError:
		#	# Probably QVariant or PyQt/PySide error
		#	return {}

	def saveBoxSettings(self, caller=''): # Box2
		return self.getGuiValues()
		#guiValues = self.getGuiValues()
		#qsettings = self.qsettings()
		#qsettings.setValue('box2:'+self.objectName(), guiValues)
		#qshot.lib.debug.pprintTooltip(self, guiValues, 's203')
		#return qsettings, guiValues




class Box_FilterRows(Box2):
	_boxType = 'FilterRows'

	def __init__(self, *args, **kwargs):
		self._debug2("Box_FilterRows <%s>'" % (self.__class__.__name__))
		self._filterRowConfigs = None
		super(Box_FilterRows, self).__init__(*args, **kwargs)
		self.setContentsMargins(0,0,0,0) # l t r b
		self.mainLayout.setContentsMargins(5,10,0,10) # l t r b
		self._debug2('Box_FilterRows.__init__ DONE')

	def filterRowConfigs(self):
		if not self._filterRowConfigs:
			self._filterRowConfigs = self._getFilterRowConfigs()
		return self._filterRowConfigs

	def _applyRowDefaults(self, filterRowConfigs):##, defaults=None, **default_overrides):
		##if defaults:
		##	qshot.RAISE_HELL('defaults')
		##if default_overrides:
		##	qshot.RAISE_HELL('default_overrides')
		if isinstance(filterRowConfigs, dict):
			filterRowConfigs = [filterRowConfigs]
		##if not defaults:
		defaults = {'widgetType': 'combo',
	                'checkableCombo': True,
	                'anyNoneClauses': True,
	                'showClearButton': True,
	                'operator': ['is','is_not'],
	                'showOperatorButton': True}
		for entry in filterRowConfigs:
			##for k, v in default_overrides.items():
			##	if k not in entry:
			##		entry[k] = v
			for k, v in defaults.items():
				if k not in entry:
					entry[k] = v

			if entry['widgetType'] == 'combo':
				entry['width'] = 135
				if entry['anyNoneClauses']:
					entry['values'] = ['- None','- Any'] + entry['values']

			elif entry['widgetType'] == 'date':
				entry['operator'] = ['startswith','not_startswith']
				for k in ('checkableCombo','anyNoneClauses'):
					entry.pop(k, '')

			else:
				for k in ('checkableCombo','anyNoneClauses','operator'):
					entry.pop(k, '')

	def build(self):
		"""
        Config example: ::

		  {'anyNoneClauses': True,
		  'checkableCombo': True,
		  'code': 'stuff',
		  'label': 'Stuff',
		  'operator': ['contains', 'not_contains'],
		  'showClearButton': True,
		  'showOperatorButton': True,
		  'values': ['- None', '- Any', 'This', 'That', 'andthen some'],
		  'widgetType': 'combo',
		  'width': 135}

        """
		self._debug2('Box_FilterRows.build()')
		filterRowConfigs = self.filterRowConfigs()
		for entry in filterRowConfigs:
			if isinstance(entry, dict) and entry['widgetType'] == 'date':
				dateFilter = sbwidgets.DateFilter(self, entry)
				self.mainLayout.addWidget(dateFilter)
				dateFilter.signal_changed.connect(
			            lambda *x: self.onChanged())
				setattr(self, 'f_'+entry['code'], dateFilter)
			else:
				self._buildComboWidget(entry)
		self._debug2('Box_FilterRows.build DONE')
		self._buildDebugBar()


	def __addRow(self, code, label,
	            values=None, operator=None, widgetType='combo',
	            anyNoneClauses=None, viewWidth=None,
	            checkableCombo=False, negate=True, **kwargs):
		self._debug2('%s/%s' % (code, label))
		if not operator:
			if widgetType == 'date':
				operator = ['before', 'on', 'after']
			else:
				operator = ['is','is_not']

		if widgetType == 'combo':
			values = values or []
			#values = ['$NULL','$ALL'] + values
			import sidebar
			return sidebar.RowConfig('combo', code, label, operator, values,
			                         anyNoneClauses=anyNoneClauses, negate=negate,
			                         viewWidth=viewWidth, checkableCombo=checkableCombo)

		kwargs.update({'code':  code,
		               'label': label,
		               'values': values,
		               'operator': operator,
		               'guiType':  widgetType})
		return kwargs

	def getWidget(self, key):
		if hasattr(self, 'f_'+key):
			return getattr(self, 'f_'+key)
		return getattr(self, key, None)


	def getGuiValues(self):
		"""Gathers up all data from gui that is needed in order to save/restore
		settings and build filters"""
		self._debug2('')
		from qshot.qt.qthelpers import getValue

		values = {}
		for entry in self.filterRowConfigs():
			k = entry['code']
			widget = getattr(self, 'f_'+k)
			# deprecating this
			if hasattr(widget, 'getFiltersYeah'):
				widgetValue = widget.getFiltersYeah()
				if widgetValue:
					k, operator, value = widgetValue
				else:
					k, operator, value = k, None, None
				values[k] = {'code': k,
				             'enabled': True,
				             #'negate': False,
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
				             #'negate': False,
				             'operator': operator,
				             'value': value}
		return values

	def getCondition(self, caller='?', ignore=None, returnEmpty=False):
		import qshot.gui.pages.sidebar_filters as sbf
		return sbf.Box_FilterRows__getCondition(self, caller,
		                                        ignore=ignore, returnEmpty=returnEmpty)




	def _buildComboWidget(self, entry):
		"""Build a ``filterwidgets.ClearableComboWidget()``"""
		self._debug3("_buildComboWidget '%s' '%s'" % (entry['code'], entry['label']))
		comboWidget = filterwidgets.ClearableComboWidget(self,
		                                                 labelText = entry['label'],
		                                                 comboValues = entry['values'],
		                                                 comboWidth = entry['width'],
		                                                 showClearButton = entry['showClearButton'],
		                                                 showOperatorButton = entry['showOperatorButton'],
		                                                 operator = entry['operator'],
		                                                 checkableCombo = entry['checkableCombo'])
		comboWidget.currentIndexChanged.connect(
		    lambda *x: self.onChanged())

		self.mainLayout.addWidget(comboWidget)
		self.widgets.append(comboWidget)
		setattr(self, 'f_'+entry['code'], comboWidget)
		if entry.get('tip'):
			self.setToolTip(entry['tip'])
		else:
			self.setToolTip(pprint.pformat(entry)[:200])

		self._debug3("_buildNewStyleWidget '%s' '%s' DONE" % (entry['code'], entry['label']))
		return comboWidget

	def _buildComboBox(self, values):
		"""Build a normal combo, rather than a ``ClearableComboWidget``. Used by Tagstr"""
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
##	def saveBoxSettings(self, caller=''): # Box_FilterRows
##		self._debug2('')
##		data = {}
##		for entry in self.rows():
##			widget = getattr(self, 'f_'+entry['code'])
##			value = widget.getValue()
##			if hasattr(widget, 'operatorButton'):
##				data[entry['code']] = [value, widget.operatorButton.isChecked(), True]
##			else:
##				print 'widget %s has no operatorButton' % widget
##		return super(Box_FilterRows, self).saveBoxSettings(data)


	#@qshot.swallow
	def applyBoxSettings(self, caller=''): # Box_FilterRows
		self._debug2('')
		settings = self.boxSettings()
		#try:
		for key, entry in settings.items():
			widget = self.getWidget(key)
			# Settings may contain widgets that have been removed since last time, so check that `widget` isn't None
			if widget:
				if hasattr(widget, 'setValue'):
					widget.setValue(entry['value'], True)
				elif isinstance(widget, QtGui.QComboBox):
					qth.setComboValue(widget, entry, blockSignals=True, addMissing=False)
				else:
					qth.setValue(widget, entry['value'], True)

				if hasattr(widget, 'setOperator'):
					widget.setOperator('not' in entry['operator'],
						               blockSignals=True,
						               setChecked=True)
##		except:
##			print 'applySettings FAIL', self.objectName()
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
