##import pprint

from qshot.qt import QtGui, Qt, QtCore
from qshot.qsix import basestring, unicode, range2
q = QtGui

import qshot
from qshot import api
from qshot import icons2 as qicons
##from qshot import constants as c
from qshot import loggers
##import qshot.config as CONFIG
import qshot.qgrid.methods as qgrid_methods
##import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets2 as qtw
##import qshot.qt.widgets.lineEdit as qtline
##import qshot.gui.sidebar.sidebar_comborow as comborow
##import qshot.gui.sidebar.sidebar_widgets as sbwidgets
import qshot.gui.sidebar.sidebar_filters as sbf
import qshot.qt.style

from ..sidebar_box2 import Box2
_PREFSLOG = loggers.getLogger('qshot.SETTINGS_GET.sidebar_box')

# Extracted from qshot.gui.sidebar.sidebar_box2, October 2024
# Mostly  unchanged since 2018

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