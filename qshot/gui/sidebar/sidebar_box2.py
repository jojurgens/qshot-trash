import pprint

from qshot.qt import QtGui, Qt, QtCore
from qshot.qsix import basestring, unicode, range2
q = QtGui

import qshot
from qshot import constants as c
from qshot import loggers
import qshot.config as CONFIG
import qshot.qt.qthelpers as qth
import qshot.qt.widgets.lineEdit as qtline
import qshot.gui.sidebar.sidebar_comborow as comborow
import qshot.gui.sidebar.sidebar_widgets as sbwidgets
import qshot.gui.sidebar.sidebar_filters as sbf
import qshot.qt.style

_PREFSLOG = loggers.getLogger('qshot.SETTINGS_GET.sidebar_box')

if qshot.TYPE_CHECKING:
	from typing import Optional as opt
	from qshot.gui.sidebar import sidebar
	from qshot.gui.pages.page_config import PageConfig

class Box2(q.QFrame):
	""" Base class for Filter Boxes used in sidebars. It includes mechanisms
	for managing its widgets, emitting signals, and applying preferences.

	When the filters in the current box are changed by the user, it emits
	`signal_box_changed_2015` and/or `signal_boxChanged_2018`. There will
	probably be another implementation of this during 2025!
	"""
	# Most of this class is unchanged since 2015/18

	signal_box_changed_2015 = QtCore.Signal(object)
	signal_boxChanged_2018 = QtCore.Signal()
	signal_command_from_box = QtCore.Signal(str, dict)
	_boxType = None

	def __init__(
			self,
			parent, # type: sidebar.SideBarGui | QtGui.QWidget
			boxObjectName, # type: str
			config_page, # type: op[PageConfig]
			appPrefsPassToBox=None, # type: opt[dict]
			height=None, # type: opt[int]
			**swallow
		):
		self._log = loggers.getLogger('qshot.gui.SIDEBAR.Box2.%s' % self.__class__.__name__)
		super(Box2, self).__init__(parent)
		self.DICT = self.__dict__
		self.widgets = []

		qshot.qt.setStrictObjectName(self, boxObjectName)
		self._appPrefsPassToBox = appPrefsPassToBox or {}
		self.config_page = config_page

		if height:
			self.setMinimumHeight(height)
			self.setMaximumHeight(height)

		self.buildBox()
		if not hasattr(self, 'debugWidget'):
			self._buildDebugBar()

		if hasattr(self, 'appPrefs_boxApplyState'):
			self.appPrefs_boxApplyState()
		else:
			self._log.warn('%s has no method named appPrefs_boxApplyState' % self)
		self._log.nag("Box2.__init__ DONE (%s)" % boxObjectName)

	def buildBox(self):
		"""Set up the main layout for the box."""
		if hasattr(self, 'build'):
			qshot.RAISE_HELL('buildBox')
		self.mainLayout = q.QVBoxLayout(self)
		self.mainLayout.setContentsMargins(5, 10, 5, 10) # l t r b
		self.setLayout(self.mainLayout)

	def _buildDebugBar(self):
		"""Add a debug bar to the layout if debugging is enabled."""
		if not CONFIG.debug2.sidebarBoxes_saveRestoreButtons:
			return
		if qshot.DEV2022:
			self.debugWidget = sbwidgets.DebugWidget(self)
			self.debugWidget.setObjectName(self.objectName()+'/DebugWidget-@e9213')
			self.mainLayout.addWidget(self.debugWidget)

	if qshot._NAVIGATION_HELPER:
		def __filters(self): pass

	def getCondition(self, caller=''):
		"""Retrieve the current filtering condition."""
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

	def hasFilters(self):
		"""Check if the box has active filters."""
		return self.getCondition('hasFilters') != {}

	def extraFilterData(self):
		"""Provide additional data for filtering. Only implemented by Box_SeqList"""
		return {}

	def __misc(self): pass

	def onChanged(self, *x):
		"""Emit ``signal_box_changed_2015`` indicating the box state has changed."""
		self._log.debug('')
		self.signal_box_changed_2015.emit('abcde')

	def clearSelection(self, blockSignals=False):
		"""Clear all widget selections and optionally suppress signals."""
		self._log.debug('')
		widgets = (list(self.widgets.values())
				   if isinstance(self.widgets, dict) else self.widgets)
		for widget in widgets: # Gallery sidebar is different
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
		if not blockSignals:
			self.onChanged()

	def _add_label_widget_pair(self, label, widget, clearButton=False):
		"""Deprecated: Add a labeled widget pair to the layout."""
		# Deprecated 2022-04
		qshot.RAISE_HELL('Well, hello there')
		self._log.nag('')
		row = _WidgetRow(self, label, widget, clearButton)
		self.mainLayout.addWidget(row)
		self.widgets.append(widget)
		return row

	def _hackSaveJustThisBox(self):
		"""Trigger saving settings for this box only. Only used by DebugWidget"""
		_PREFSLOG.debug('Save just one box hack')
		self._appPrefsPassToBox = self.getBoxSettings()

	def getBoxSettings(self, updateBoxPrefs=None):
		"""Retrieve and optionally update the current box gui preferences."""
		# The box settings are passed from sidebar to each box when it is built.
		# When settings are saved on the sidebar - or when only the settings for
		# the current box is saved - we need to update this local dict as well.
		#
		# Be careful not to forget updating _appPrefsPassToBox like this when
		# overiding this method!
		_PREFSLOG.nag('Save prefs on %s' % self)
		settings = self._getSettingsData()
		assert updateBoxPrefs in (None, False, True)
		if self._appPrefsPassToBox != settings:
			self._log.notice('BOX HAS CHANGED, MAN!')
			self._appPrefsPassToBox.clear()
			self._appPrefsPassToBox.update(settings)

		_PREFSLOG.nag(unicode(settings))
		return settings

	def _getSettingsData(self):
		"""Gather GUI-related values for saving settings."""
		values = self.getGuiValues()
		values['-hello/Box2._getSettingsData'] = self.objectName()
		return values



class _WidgetRow(q.QFrame):
	"""`
	Only used by Box.2_WidgetRow` (seprecated 2022-04). Pairs a
	label with a widget, optionally adding a clear button. It simplifies
	adding labeled inputs to a filter box.
	"""
	def __init__(self, parent, text, widget, clearButton=False):
		super(_WidgetRow, self).__init__(parent)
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


class ComboFilterBox(Box2):
	"""
	Box with rows of label, combo and clear/negate buttons.
	Extends `qshot.gui.sidebar.sidebar_box2.Box2`.
	"""
	_boxType = 'ComboRows'
	# Only used by Box_ShotData - can probably use it for more

	def __init__(self, *args, **kwargs):
		self._filterRowConfigs = None
		super(ComboFilterBox, self).__init__(*args, **kwargs)
		self.setContentsMargins(0,0,0,0) # l t r b
		self.mainLayout.setContentsMargins(5,10,0,10) # l t r b

	def filterRowConfigs(self):
		if not self._filterRowConfigs:
			self._filterRowConfigs = self._getFilterRowConfigs()
		return self._filterRowConfigs

	def _applyRowDefaults(self, filterRowConfigs):
		if isinstance(filterRowConfigs, dict):
			filterRowConfigs = [filterRowConfigs]
		defaults = {
			'widgetType': 'combo',
			'checkableCombo': True,
			'editableCombo': False,
			'anyNoneClauses': False,
			'showClearButton': True,
			'operator': ['is','is_not'],
			'showOperatorButton': True
		}
		for entry in filterRowConfigs:
			for k, v in defaults.items():
				if k not in entry:
					entry[k] = v

			if entry['widgetType'] == 'combo':
				entry['width'] = 135
				if entry['anyNoneClauses']:
					entry['values'] = [c.FILTER_NONE, c.FILTER_ANY] + entry['values']

			elif entry['widgetType'] == 'date':
				entry['operator'] = ['startswith','not_startswith']
				for k in ('checkableCombo','anyNoneClauses'):
					entry.pop(k, '')

			else:
				for k in ('checkableCombo','anyNoneClauses','operator'):
					entry.pop(k, '')

	def buildBox(self):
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
		self._log.nag('ComboFilterBox.build()')
		super(ComboFilterBox, self).buildBox()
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
		self._log.nag('ComboFilterBox.build DONE')
		self._buildDebugBar()

	def getWidget(self, key):
		if hasattr(self, 'f_'+key):
			return getattr(self, 'f_'+key)
		return getattr(self, key, None)

	def getGuiValues(self):
		"""Gathers up all data from gui that is needed in order to save/restore
		settings and build filters"""
		self._log.nag('')

		values = {}
		for entry in self.filterRowConfigs():
			k = entry['code']
			widget = getattr(self, 'f_'+k)
			# deprecating this
			if hasattr(widget, 'getFiltersYeah'):
				widgetValue = widget.getFiltersYeah() # DateFilter
				if widgetValue:
					k, operator, value = widgetValue
				else:
					k, operator, value = k, None, None
				values[k] = {
					'code': k,
					'enabled': True,
					#'negate': False,
					'operator': operator,
					'value': value
				}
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
				values[k] = {
					'code': k,
					'enabled': True,
					#'negate': False,
					'operator': operator,
					'value': value
				}
		return values

	def getCondition(self, caller='?', ignore=None, returnEmpty=False):
		import qshot.gui.sidebar.sidebar_filters as sbf
		return sbf.ComboFilterBox__getCondition(self, caller,
		                                        ignore=ignore, returnEmpty=returnEmpty)

	def _buildComboWidget(self, entry):
		"""Build a ``sidebar_comborow.ClearableComboWidget()``"""
		self._log.nag2("_buildComboWidget '%s' '%s'" % (entry['code'], entry['label']))
		comboWidget = comborow.ClearableComboWidget(
			self,
			labelText = entry['label'],
			comboValues = entry['values'],
			comboWidth = entry['width'],
			showClearButton = entry['showClearButton'],
			showOperatorButton = entry['showOperatorButton'],
			operator = entry['operator'],
			parentName = self.objectName(),
			checkableCombo = entry['checkableCombo'],
			editableCombo = entry['editableCombo']
		)
		comboWidget.currentIndexChanged.connect(
		    lambda *x: self.onChanged())

		self.mainLayout.addWidget(comboWidget)
		self.widgets.append(comboWidget)
		setattr(self, 'f_'+entry['code'], comboWidget)
		if entry.get('tip'):
			self.setToolTip(entry['tip'])
		else:
			self.setToolTip(pprint.pformat(entry)[:200])

		self._log.nag2("_buildNewStyleWidget '%s' '%s' DONE" % (entry['code'], entry['label']))
		return comboWidget

	def _buildComboBox(self, values):
		"""Build a normal combo, rather than a ``ClearableComboWidget``. Used by Tagstr"""
		qshot.RAISE_HELL('Well, hello there')
		self._log.nag('')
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

	@qshot.catch_errors
	def appPrefs_boxApplyState(self, settings=None, blockSignals=True, caller=''):  # ComboFilterBox
		if qshot.debug.PRINTING.applyPrefs:
			if self._appPrefsPassToBox:
				print('-'*100)
				print('\nApply preferences to ComboFilterBox <%s> # 3fc32a' % self.objectName())
				for k, v in self._appPrefsPassToBox.items():
					if isinstance(v, dict):
						if 'value' in v:
							#print('appPrefs_boxApplyState: Missing value key')
							#else:
							print('   {:.<15}{}'.format(k, v['value']))
						else:
							print('   {:.<15} NO VALUE ENTRY'.format(k))
				print('.'*100)
			else:
				print('\nNo preferences for ComboFilterBox <%s> # 3fc32a' % self.objectName())
		# ..............................................................................

		# fixme: settings argument redundant?
		assert isinstance(settings, (type(None), dict))
		if settings:
			qshot.RAISE_HELL('settings passed')
		assert isinstance(blockSignals, bool)
		assert isinstance(caller, basestring)
		self._log.nag('')
		for key, entry in self._appPrefsPassToBox.items():
			widget = self.getWidget(key)
			# Settings may contain widgets that have been removed since last time,
			# so check that `widget` isn't None
			if widget and entry.get('value'):
				if hasattr(widget, 'setValue'):
					widget.setValue(entry['value'], blockSignals=True)
				elif isinstance(widget, QtGui.QComboBox):
					qth.setComboValue(widget, entry['value'],
					                  blockSignals=True, addMissing=False)
				else:
					qth.setValue(widget, entry['value'], True)

				if hasattr(widget, 'setOperator'):
					widget.setOperator('not' in entry['operator'],
						               blockSignals=True,
						               setChecked=True)
		if not blockSignals:
			qshot.RAISE_HELL('Well, hello there')
			self.onChanged()

	def _getSettingsData(self):
		# breakpoint helper
		return super(ComboFilterBox, self)._getSettingsData()

'''
class ListFilterBox(Box2):
	"""
	A QFrame with a listwidget. The box class itself has only a few some
	standard methods. Subclasof Box2"""
	# used by Version step, Project page boxes
	signal_boxfilters_changed = QtCore.pyqtSignal()

	def __init__(self, parent,
	             what = '',
	             values = None,
	             height = None,
	             boxObjectName = '',
	             setHeightFromItemCount = True,
	             setHeightFromItemCount_heightFactorDamnit = 16,
	             maximumHeight = None,
	             appPrefsPassToBox = None,
	             config_page = None,
	             **kwargs):
		if not boxObjectName:
			qshot.RAISE_HELL('not boxObjectName %s' % self)
		if 'objectName' in kwargs:
			print('objectName/boxObjectName')
		self.DICT = self.__dict__
		#TODO: The `what` argument decides which db column to populate list with
		assert parent is not None
		for k in ('what','boxObjectName'):
			assert isinstance(locals()[k], basestring), TypeError(k)

		if not what:
			if 'code' in kwargs:
				what = kwargs.pop('code')
			else:
				raise qshot.exc.ArgumentError('what')

		self.values = values
		self.dirty = False
		self.what = what
		self.unknownArgs = kwargs

		Box2.__init__(self,
		              parent = parent, # super
		              config_page = config_page,
		              boxObjectName = boxObjectName,
		              appPrefsPassToBox = appPrefsPassToBox)

		self._log = loggers.getLogger('qshot.gui.SIDEBAR.ListFilterBox.%s' % self.__class__.__name__)
		self._log.debug('ListFilterBox/%s.__init__' % self.__class__.__name__)

		if setHeightFromItemCount:
			height = len(values) * 17
			if maximumHeight and height>maximumHeight:
				height = maximumHeight
		elif maximumHeight:
			if height is None:
				height = maximumHeight
			else:
				qshot.RAISE_HELL('Only use maximumHeight when setHeightFromItemCount is True')
		if height:
			if height < 70:
				height = 70
			self.listWidget.setMinimumHeight(height)
			self.listWidget.setMaximumHeight(height)

	# same as Box2
	def getCondition(self, caller='?', ignore=None, returnEmpty=False):
		#self._log.nag2('')
		return sbf.ComboFilterBox__getCondition(self, caller, ignore=ignore,
		                                        returnEmpty=returnEmpty)

	def getGuiValues(self):
		#self._log.nag2('')
		if not self.what:
			raise RuntimeError('self.what not set on '+str(self))
		filter_operator = getattr(self, '_filter_operator', 'is')

		if hasattr(self, 'getSelected_2019'):
			# Refactor so that getGuiValues uses get_selected() instead of
			# selectedText(), since the latter just returns the gui display value,
			# which may be wrong - for example for status
			values = self.getSelected_2019()
		else:
			values = self.selectedText()

		return {self.what: {'code': self.what,
		                    'enabled': True,
		                    'negate': False,
		                    'operator': filter_operator,
		                    'value': values}}

	def set_box_dirty(self, state=None):
		self._log.debug('')
		if state is None:
			self.dirty = len(self.listWidget.selectedItems())>0
		else:
			self.dirty = state

	def hasFilters(self):
		self._log.nag('')
		return len(self.listWidget.selectedItems())>0

	def selectedText(self):
		return [x.text() for x in self.listWidget.selectedItems()]

	def buildBox(self):
		super(ListFilterBox, self).buildBox()
		self._log.debug('')
		self.listWidget = _ListFilterWidget(self, self.what, self.values)
		self.listWidget.signal_selectionChanged.connect(
		                            lambda: self.signal_boxChanged_2018.emit())

		self.mainLayout.addWidget(self.listWidget)
		self.mainLayout.setContentsMargins(5,15,5,5)

	def loadListFilterBox(self, values):
		#qshot.RAISE_HELL('Well, hello there')
		self._log.debug('')
		self.listWidget.loadListFilterWidget(values)

	def clearSelection(self, blockSignals):
		self._log.debug('')
		self.listWidget.blockSignals(blockSignals)
		self.listWidget.clearSelection()
		self.listWidget.blockSignals(False)
		self.set_box_dirty(False)

	def _getSettingsData(self):
		_PREFSLOG.nag('Get prefs on %s' % self)
		selected = [x.data(0) for x in self.listWidget.selectedItems()]
		settings = {'listWidgetSelection': selected}
		return settings

	def appPrefs_boxApplyState(self, settings=None, blockSignals=True, caller=''): # Box_SeqList
		_PREFSLOG.nag2('')
		settings = settings or self._appPrefsPassToBox
		assert isinstance(settings, (type(None), dict))
		assert isinstance(blockSignals, bool)
		assert isinstance(caller, basestring)
		if not settings:
			_PREFSLOG.nag2('No settings saved')
			return
		try:
			_PREFSLOG.nag2(unicode(settings))
			if settings['listWidgetSelection']:
				self.listWidget.selectByValue(0, settings['listWidgetSelection'],
					                          blockSignals=True)
				self.set_box_dirty(True)
			else:
				self.listWidget.clearSelection(blockSignals=True)
		except Exception as err:
			_PREFSLOG.exception(err)
			if qshot.DEV2022:
				self.app18.raise_exception(err)

		if not blockSignals:
			self.signal_boxfilters_changed.emit()


class _ListFilterWidget(QtGui.QListWidget):
	"""This class is just total shit. It is used for the list display in ListFilterBox"""
	signal_selectionChanged = QtCore.pyqtSignal(str)
	_log = loggers.getLogger('qshot.gui.SIDEBAR._ListFilterWidget')

	def __init__(self, parent, what, values):
		super(_ListFilterWidget, self).__init__(parent)
		self._log.debug('')
		assert isinstance(what, basestring)
		self.DICT = self.__dict__
		self.what = what
		self.scrollBarWidgets
		self.setMovement(QtGui.QListWidget.Static);
		self.setResizeMode(QtGui.QListWidget.Adjust)
		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
		self.setFocusPolicy(Qt.NoFocus)
		self.previous_selection = []
		self.BLOCK_YOU_FUCKER = False

		self.loadListFilterWidget(values)

	def loadListFilterWidget(self, values):
		self._log.debug('loadListFilterWidget %i values' % len(values))
		self.clear()
		self.values = values
		if not values:
			return
		for entry in values:
			if entry in (None, ''):
				name = 'unknown'
				iconpath = None
			elif isinstance(entry, basestring):
				name = entry
				iconpath = None
			elif isinstance(entry, dict):
				name = entry.get('name', entry.get('code'))
				iconpath = entry.get('icon')
			else:
				name, iconpath = entry

			item = QtGui.QListWidgetItem(self)
			item.setText(name)
			if isinstance(entry,dict):
				item.DADADATA = entry

			if iconpath:
				icon = QtGui.QIcon()
				icon.addPixmap(QtGui.QPixmap(iconpath))
				item.setIcon(icon)

	def load(self, values):
		qshot.RAISE_HELL('Well, hello there')
		self.loadListFilterWidget(values)

	def selectedShitBang(self):
		if 'render' not in str(self.parent()):
			qshot.RAISE_HELL('Well, hello there')
		self._log.nag('')
		return [x.DADADATA for x in self.selectedItems()]

	def clearSelection(self, blockSignals=False):
		blocked = self.signalsBlocked()
		if blockSignals:
			self.blockSignals(True)
		super(_ListFilterWidget, self).clearSelection()
		self.blockSignals(blocked)

	def selectionChanged(self, selected, deselected):
		"""
		void QAbstractItemView::selectionChanged ( const QItemSelection & selected,
		                                           const QItemSelection & deselected ) [virtual protected slot]

		This slot is called when the selection is changed. The previous selection
		(which may be empty), is specified by deselected, and the new selection by
		selected.
		"""
		self._log.nag('')
		modifiers = QtGui.QApplication.keyboardModifiers()
		if modifiers == QtCore.Qt.ShiftModifier:
			# qt4/5 - Shift selection caused crashing in PySide at some point.
			self.model().layoutChanged.emit()
			self.signal_selectionChanged.emit(self.what)
			return
		else:
			if self.BLOCK_YOU_FUCKER:
				return
			self.blockSignals(True)
			self.BLOCK_YOU_FUCKER = True
			shitBang = self.selectedIndexes()
			current_selection = sorted([x.text() for x in self.selectedItems()])

			if len(current_selection)==1 and current_selection!=self.previous_selection:
				self.clearSelection()
				self.selectionModel().select(shitBang[0], QtGui.QItemSelectionModel.Select)

		# qt4/5 - Emitting layoutChanged caused crashing in PySide at some point.
		self.model().layoutChanged.emit()

		self.blockSignals(False)
		self.BLOCK_YOU_FUCKER = False
		self.previous_selection = sorted([x.text() for x in self.selectedItems()])
		self.signal_selectionChanged.emit(self.what)

	def selectByValue(self, column, values,
					  blockSignals=True, emitSignals=False, clearSelection=False):
		if clearSelection:
			self.clearSelection(blockSignals=True)
		indexes = []
		model = self.model()
		for rownum in range2(model.rowCount()):
			index = model.index(rownum, 0)
			if index.data() in values:
				indexes.append(index)
		self._log.debug(u'%i indexes - values=%s' % (len(indexes), unicode(values)))

		qgrid_methods.selectIndexes(self, indexes, blockSignals=True)
		if emitSignals:
			self.signal_selectionChanged.emit(self.what)
'''

class TaskFilterBox(Box2):
	_log = loggers.getLogger('qshot.gui.SIDEBAR.TaskFilterBox')

	def __init__(self, *args, **kwargs):
		self.entity_type = kwargs.get('entity_type') or kwargs['config_page']['page_type']
		super(TaskFilterBox, self).__init__(*args, **kwargs)
		self.setToolTip('%s (Box2) - %s' % (self, __file__))

	def buildBox(self):
		import qshot.gui.sidebar.sidebar_taskfilters as taskfilters
		super(TaskFilterBox, self).buildBox()
		self._log.debug('')
		self.content = \
		    taskfilters.TaskFilters(self,
		                            entity_type = self.entity_type,
		                            steps = None,
		                            project = self.config_page['project'],
		                            objectName = self.objectName()+'/taskfilters',
		                            appPrefsPassToBox = self._appPrefsPassToBox)
		self.mainLayout.addWidget(self.content)
		self.content.taskFiltersChanged.connect(lambda: self.signal_boxChanged_2018.emit())

	def hasFilters(self):
		return self.content.hasFilters()

	def setValues(self, step, user, status):
		# qshot.RAISE_HELL('Well, hello there') used by TaskStatusWindow
		self.content.setValues(step, user, status)

	def clearSelection(self, blockSignals=False):
		self.content._clearTaskFiltersCollection(blockSignals)

	def _getSettingsData(self):
		_PREFSLOG.nag('Get prefs on %s' % self)
		settings = self.content._getSettingsData()
		return settings

	def appPrefs_boxApplyState(self):
		#self._HACKFUCK_appPrefs_boxApplyState_getsCalledByShowEvent = True
		result = self.content.appPrefs_boxApplyState(self._appPrefsPassToBox)
		return result

	def getCondition(self, caller=''):
		filters = self.content.getCondition()
		return filters

	def getGuiValues(self): # eh? w
		qshot.RAISE_HELL('Well, hello there')
		qshot.RAISE_HELL('TaskBox getGuiValues')

'''
class TagFilterBox(ListFilterBox):
	# Deleted failed attempt at using XMultiTagDelegate in TagFilterBox, 2018-04-05
	def __init__(self, *args, **kwargs):
		super(TagFilterBox, self).__init__(*args, **kwargs)

	def buildBox(self):
		self._log.debug('')
		super(TagFilterBox, self).buildBox()
		self.listWidget.setStyleSheet(qshot.qt.style.STYLESHEET.tagListWidget)
		self.listWidget.setViewMode(QtGui.QListWidget.IconMode)
		self.listWidget.setSpacing(4)
		with qtw.VBoxLayout(parentLayout=self.mainLayout):
			with qtw.HBoxLayout():
				self.nadaCheckBox = qtw.CheckBox(
					self, 'Show Untagged',
					objectName='noTagsCheckbox',
					clicked=lambda *x: self.signal_boxChanged_2018.emit()
				)

				with qtw.HBoxLayout(spacing=0, margin=0):
					self.equalNotEqualButton = qtw.PushButton(
						self, 'Show Selected', flat=True,
						width=100, height=20,
						icon=qicons.view.equal.QIcon,
						clicked=self._toggleOperation
					)
					self.equalNotEqualButton._equal = True
				if self.unknownArgs.get('showNadaBox') is False:
					self.nadaCheckBox.hide()

			with qtw.HBoxLayout() as lay:
				qtw.Label("Match:")
				self.operatorAll = qtw.RadioButton(
					self, 'All',
					objectName='operatorAll',
					checked=True,
					clicked=lambda *x: self.signal_boxChanged_2018.emit()
				)
				self.operatorAny = qtw.RadioButton(
					self, 'Any',
					objectName='operatorAll',
					clicked=lambda *x: self.signal_boxChanged_2018.emit()
				)
				spacer = QtGui.QSpacerItem(
					1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum
				)
				lay.addItem(spacer)



	def _toggleOperation(self):
		state = not self.equalNotEqualButton._equal
		self.equalNotEqualButton._equal = state
		if state:
			self.equalNotEqualButton.setIcon(qicons.view.equal.QIcon)
			self.equalNotEqualButton.setText('Show Selected')
		else:
			self.equalNotEqualButton.setIcon(qicons.view.equal_not.QIcon)
			self.equalNotEqualButton.setText('Hide Selected')
		self.signal_boxChanged_2018.emit()

	def getCondition(self, caller='?', ignore=None, returnEmpty=False):
		eq = 'is' if  self.equalNotEqualButton._equal else 'is_not'
		operator = 'all' if self.operatorAll.isChecked() else 'any'

		if self.operatorAll.isChecked():
			if self.equalNotEqualButton._equal:
				# Searching for shots with ALL selected tags
				eq = api.Operators.IS
			else:
				# Searching for shots with NONE of the selected tags
				eq = api.Operators.IS_NOT
		else:
			if self.equalNotEqualButton._equal:
				# Searching for shots with ALL selected tags
				eq = api.Operators._IN
			else:
				# Searching for shots with none of the selected tags
				# Actually the same as IS_NOT, but whatev, anywho
				eq = api.Operators._NOT_IN

		if self.nadaCheckBox.isChecked():
			return {
	            'operator': 'all',
	            '_hello': '3w9u3e8u3e',
	            'conditions': [[self.what, eq, '']]
	        }
		else:
			tags = [x.text() for x in self.listWidget.selectedItems()]
			if tags:
				return {
					'operator': operator,
					'_hello': '302ui202',
					'conditions': [[self.what, eq, tags]]
				}
			return {}

	def getGuiValues(self):
		return super(TagFilterBox, self).getGuiValues

	def appPrefs_boxApplyState(self, *args, **kwargs):  # breakpoint
		ListFilterBox.appPrefs_boxApplyState(self, *args, **kwargs)
'''
def _demos():
	from qshot.gui.sidebar import sidebar_boxes
	qapp = None
	if not QtGui.QApplication.instance():
		qapp = QtGui.QApplication([])

	import qshot.icons2 as qicons
	import qshot.core
	from qshot.lib.qdebug.testdata import ANIMALS
	import qshot.qt.qtwidgets2 as qtw
	app = qshot.core.DemoApplication(id_2018=[qshot.__id2__, 'demo'])
	mainWidget = QtGui.QWidget()
	mainWidget.app = app

	with qtw.VBoxLayout(mainWidget) as mainLayout:
		stepArgs = {
			'appPrefsPassToBox': {},
			'height': None,
			'maximumHeight': None,
			'boxObjectName': u'bx/asd5as4d8a78d748q7d',
			'setHeightFromItemCount': True,
			'values': [('Animatic', qicons.Icon(qshot.PACKAGE_ROOT+'/icons/qshot/step/cut.png')),
					   ('Layout', qicons.Icon(qshot.PACKAGE_ROOT+'/icons/icons/tasks/layout_12.png')),
					   ('Block', qicons.Icon(qshot.PACKAGE_ROOT+'/icons/icons/tasks/block_12.png')),
					   ('Anim', qicons.Icon(qshot.PACKAGE_ROOT+'/icons/icons/tasks/anim_12.png')),
					   ('Water', qicons.Icon(qshot.PACKAGE_ROOT+'/icons/qshot/step/water.png')),
					   ('Cache_anim', qicons.Icon(qshot.PACKAGE_ROOT+'/icons/fileicons/ext/document_12.png')),
					   ('Vfx', qicons.Icon(qshot.PACKAGE_ROOT+'/icons/icons/tasks/fx_12.png')),
					   ('Light', qicons.Icon(qshot.PACKAGE_ROOT+'/icons/icons/tasks/light_12.png')),
					   ('Render', qicons.Icon(qshot.PACKAGE_ROOT+'/icons/icons/tasks/render_12.png')),
					   ('Comp', qicons.Icon(qshot.PACKAGE_ROOT+'/icons/icons/tasks/comp_12.png'))],
			'what': 'step'}


		widget = sidebar_boxes.TagFilterBox(
			mainWidget, boxObjectName='bx/skdoi0id',
			values = [(x, None) for x in ANIMALS[:10]],
			what = 'fuck',
			appPrefsPassToBox = {},
			setHeightFromItemCount= True
		)
		mainLayout.addWidget(QtGui.QLabel('TagFilterBox'))
		mainLayout.addWidget(widget)

		widget = sidebar_boxes.ListFilterBox(mainWidget, **stepArgs)
		mainLayout.addWidget(QtGui.QLabel('ListFilterBox'))
		mainLayout.addWidget(widget)

	from qshot.qt.darkscheme import applyScheme
	applyScheme(mainWidget)
	mainWidget.show()
	qapp.exec_()

if __name__=='__main__':
	_demos()
