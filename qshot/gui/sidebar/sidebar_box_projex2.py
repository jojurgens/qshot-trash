import sys
from qshot.qsix import basestring, unicode
from qshot.qt import QtGui, Qt, QtCore

if __name__=='__main__':
	import qshot.gui.sidebar.sidebar_box_projex2 as _this
	_qapp = QtGui.QApplication([])
	def dataGetter(*x):
		return [
			{'name':'AAA', 'code': 'a', 'id': 1},
			{'name':'BBB', 'code': 'b', 'id': 1},
			{'name':'CCC', 'code': 'c', 'id': 1}
		]
	_args = {
		#'appPrefsPassToBox': {},
		'boxObjectName': 'dingDangDong',
		#'config_page': None,
		'dataGetter': dataGetter,
		#'height': 175,
		#'kwargs': {'boxHeight': None,
		#		   'boxSuper': 'ListFilterBox',
		#		   'hello': 'fqw3ry3245'},
		#'maximumHeight': None,
		#'parent': <qshot.gui.sidebar.sidebar.SideBarGui object at 0x000001E6A6DF5208>,
		#'self': <qshot.entities.taskwork.page.taskwork_sidebar_boxes.UserBox 'user_id' at 0x000001E6A6DC6DC8>,
		#'setHeightFromItemCount': True,
		#'showFilterBar': True,
		'values': None,
		'what': 'user_id'
	}
	_box = _this.XTreeFilterBox2(-1, **_args)
	_box.populate()
	_box.show()
	def filtersChanged(*x):
		print(x)
	_box.signal_boxfilters_changed.connect(filtersChanged)
	sys.exit(_qapp.exec_())


import qshot
import qshot.icons2 as qicons
from qshot import loggers
import qshot.qt.projexui.widgets.xtreewidget as xtree
from . import sidebar_box2

MAIN_COLUMN = 1
_PREFSLOG = loggers.getLogger('qshot.PREFS.sidebar_box')

if qshot.TYPE_CHECKING:
	import qshot._typing as t
	from typing import Callable
	from qshot._typing import *
	import qshot.gui.sidebar.sidebar
	import PySide2.QtCore
	from PySide2.QtCore import Qt
	Qt = Qt # type: PySide2.QtCore.Qt

if qshot._NAVIGATION_HELPER:
	# Classes with similar/overlapping functionality
	from .sidebar_box_projex import XTreeFilterBox, XTreeFilterWidget # type:ignore
	from .sidebar_box_projex2 import XTreeFilterBox2, XTreeFilterWidget2 # type:ignore
	from .sidebar_box2 import ListFilterBox, _ListFilterWidget # type:ignore
	from qshot.entities.task.page.task_sidebar_box import TaskFilterBox # type:ignore

class XTreeFilterBox2(sidebar_box2.Box2):
	"""
	Copy of ListFilterBox. Cleaning out various trash, then we'll make it
	more standalone. This is used for filter widgets in some sidebars. It is
	similar to `qshot.gui.sidebar.sidebar_boxes.ListFilterBox`, which is being
	phased out. The box widget has a listWIdget, usually
	`XTreeFilterWidget2`,and may contain exctra widgets in addition to that.

	Version 1 was written for the Skattefunn page, and is now used in
	multiple places. This is a happy, nice\n clean refactor that will
	gradually replace the older version.
	"""

	signal_boxfilters_changed = QtCore.pyqtSignal()

	def __init__(
		    self,
		    parent, # type: QtGui.QWidget | qshot.gui.sidebar.sidebar.SideBarGui
		    what = '', # usually column that is used when returning condition, I think
		    values = None, # type: list | None # deprecated?
		    dataGetter = None, # type: Callable | None
		    height = None, # type: int | None
		    boxObjectName = '',
		    setHeightFromItemCount = True,
		    maximumHeight = None, # type: int | None
		    appPrefsPassToBox = None, # type: dict | None
		    config_page = None, # type: t.PageConfig | None
		    showFilterBar = True,
		    **kwargs
		):
		if qshot.DEBUGMODE:
			self.DICT = self.__dict__

		if parent==-1:
			# debug hack
			parent = None
		else:
			assert parent is not None

		# TODO: The `what` argument decides which db column to populate list with.
		# NO what data to identify rows by, Oh what the WHAT
		self.values = values # type: list[dict] | list[dict] | None
		self.what = what
		self.dataGetter = dataGetter
		self.showFilterBar = showFilterBar
		self._populated = False

		for k in ('what', 'boxObjectName'):
			assert isinstance(locals()[k], basestring), TypeError(k)
		if not what:
			# Not actually wrong - just being a bit stricter while devving this
			qshot.RAISE_HELL('what the what')
			if 'code' in kwargs:
				what = kwargs.pop('code')
			else:
				raise qshot.exc.ArgumentError('what')
		if values:
			# Again, not actually wrong
			qshot.RAISE_HELL('values have value')

		sidebar_box2.Box2.__init__(
		    self,
		    parent = parent,
		    config_page = config_page,
		    boxObjectName = boxObjectName,
		    appPrefsPassToBox = appPrefsPassToBox,
		)
		self._log = loggers.getLogger('qshot.gui.SIDEBAR.XTreeFilterBox.%s' % self.__class__.__name__)
		self._log.debug('XTreeFilterBox/%s.__init__' % self.__class__.__name__)
		self.setHeight(height, setHeightFromItemCount, maximumHeight, values)

	def __repr__(self):
		text = super(XTreeFilterBox2, self).__repr__()
		return text.replace('object', "'%s'" % self.__dict__.get('what', 'what'))

	def setHeight(self, height, setHeightFromItemCount, maximumHeight, values):
		if setHeightFromItemCount and values:
			height = len(values) * 17
			if maximumHeight and height > maximumHeight:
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

	def _fetchData(self, dataGetter=None, **dataGetterKwargs):
		# type: (callable | None, dict) -> list[dict]
		if dataGetter:
			return dataGetter(**dataGetterKwargs)
		elif self.dataGetter:
			return self.dataGetter(**dataGetterKwargs)
		return []

	def populate(
		    self,
		    values = None, # type: list[dict] | None
		    dataGetter = None, # type: callable | None
		    groupBy = '',
		    **dataGetterKwargs
		):
		"""
		Populates the widget with data - usually by taking a list of dicts or
		strings and loading them in the listWidget.

		If no values are provided, the method uses the `dataGetter` function (if
		available) to fetch the data. If the widget is being populated for the
		first time, it applies any saved settings.
		"""
		values2 = values or self._fetchData()
		if values2:
			self.listWidget._populateXListFilterWidget2(values2, groupBy=groupBy)
		else:
			self.listWidget.clear()

		if not self._populated and self._appPrefsPassToBox:
			# _appPrefsPassToBox will apply saved settings, BUT it's only called
			# by SideBar BEFORE this widget is populated. So we need to do it now
			self.appPrefs_boxApplyState()
			self._populated = True

	_populateXListFilterBox = lambda slf, *x, **xx: slf.populate(*x, **xx)

	def getCondition(self, caller='?', ignore=None, returnEmpty=False):
		# type: (str, str, bool) -> dict | None
		# FixMe: Filter key, for example user_id in qshot.entities.taskwork.page.taskwork_sidebar.UserBox
		selectedData = self.getGuiValues()
		if all([isinstance(x, basestring) for x in selectedData]):
			ids = selectedData
		else:
			ids = [x['id'] for x in selectedData]
		if ids:
			return {
			    'operator': 'all',
			    'conditions': [['id', 'is', ids]],
			    '_hello': self.objectName() + '/1d13d1',
			}

	def getGuiValues(self):
		return self.listWidget.selectedData(stripIcons=True)

	def set_box_dirty(self, state=None):
		##if qshot.DEV2022:
		##	return # Cant remember what this is for
		self._log.debug('')
		if state is None:
			self.dirty = len(self.listWidget.selectedItems()) > 0
		else:
			self.dirty = state

	def hasFilters(self):
		# type: () -> bool
		self._log.debug('')
		return len(self.listWidget.selectedItems()) > 0

	def selectedText(self):
		# type: () -> list[str]
		qshot.RAISE_HELL('Okay, so I guess this IS used')
		return [x.text(MAIN_COLUMN) for x in self.listWidget.selectedItems()]

	def onSelectionChanged(self, data):
		self.signal_boxChanged_2018.emit()

	def buildBox(self):
		super(XTreeFilterBox2, self).buildBox()
		self._log.debug('')
		self.mainLayout.setContentsMargins(5, 15, 5, 5)

		from qshot.qt.widgets.lineEdit import ClearableLineEdit

		if self.showFilterBar:
			self.searchLine = ClearableLineEdit(self)
			self.searchLine.setPlaceholderText('Filter Items')
			self.mainLayout.addWidget(self.searchLine)

		self.listWidget = XTreeFilterWidget2(self, self.what, self.values)
		self.listWidget._selectionChanged.connect(self.onSelectionChanged)

		self.mainLayout.addWidget(self.listWidget)

		if self.showFilterBar:
			self.searchLine.textChanged.connect(
			    lambda x: self.listWidget.filterItems(x)
			)

	def clearSelection(self, blockSignals):
		self._log.debug('')
		self.listWidget.blockSignals(blockSignals)
		self.listWidget.clearSelection()
		self.listWidget.blockSignals(False)
		self.set_box_dirty(False)

	def _getSettingsData(self):
		# type: () -> dict
		"""Get data that will be saved to preferences, in order to restore widget state next time"""
		#qshot.RAISE_HELL('Okay, so I guess this IS used')
		_PREFSLOG.debug('Get prefs on %s' % self)
		selected = [
		    x.data(self.listWidget._dataColumn, Qt.UserRole)
		    for x in self.listWidget.selectedItems()
		]
		selected2 = []
		for entry in selected:
			if isinstance(entry, basestring):
				selected2.append(entry)
			else:
				# fixme: Stupid to insist on code and id to be present
				# Like with qshot.entities.taskwork.page.taskwork_sidebar.UserBox
				selected2.append({
				    'code': entry['code'],
				    'id': entry.get('id'),
				    'entity_type': entry.get('entity_type')
				})

		settings = {'listWidgetSelection': selected2}
		return settings

	def appPrefs_boxApplyState(self, settings=None, blockSignals=True, caller=''): # Box_SeqList
		_PREFSLOG.debug('')
		settings = settings or self._appPrefsPassToBox
		assert isinstance(settings, (type(None), dict))
		assert isinstance(blockSignals, bool)
		assert isinstance(caller, basestring)
		if not settings:
			_PREFSLOG.debug('No settings saved')
			return
		if 1:
			_PREFSLOG.debug(unicode(settings))
			if settings['listWidgetSelection']:
				self.listWidget.selectByValue2023(
					settings['listWidgetSelection'], #, blockSignals=True
				)
				self.set_box_dirty(True)
			else:
				self.listWidget.clearSelection(blockSignals=True)
		#except Exception as err:
		#	_PREFSLOG.exception(err)
		#	if qshot.DEV2022:
		#		self.app18.raise_exception(err)

		if not blockSignals:
			self.signal_boxfilters_changed.emit()


class XTreeFilterWidget2(xtree.XTreeWidget2):
	# signal_selectionChanged = QtCore.Signal(str)
	_log = loggers.getLogger('qshot.gui.SIDEBAR.XTreeFilterWidget2')

	def __init__(self, parent, what, values):
		# type: (QtGui.QWidget, str, list[dict]) -> None
		super(XTreeFilterWidget2, self).__init__(parent)
		self._log.debug('')
		assert isinstance(what, basestring)
		self.DICT = self.__dict__
		self.what = what
		self.header().hide()

		self.setMouseTracking(True)
		self._hoverHack = True
		self.setHoverMode(xtree.XTreeWidget.HoverMode.HoverItems)
		self.setHoverBackground(QtGui.QBrush(QtGui.QColor('darkgreen')))

		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
		self.setFocusPolicy(Qt.NoFocus)
		self.previous_selection = []
		self.BLOCK_YOU_FUCKER = False
		if values:
			qshot.RAISE_HELL('call populate separarately')

	def __repr__(self):
		text = super(XTreeFilterWidget2, self)
		return text.replace('object', "'%s'" % self.__dict__.get('what', 'what'))

	def _populateXListFilterWidget2(self, values, groupBy=''):
		self._rootItems = {}
		self.clear()
		if not values:
			return

		for entry in values:
			if entry in (None, ''):
				continue

			if groupBy:
				# Group items by a column in data. For example, `project_type` in a list of projects
				# if groupBy not in self._rootItems:
				groupValue = entry[groupBy]
				if groupValue not in self._rootItems:
					item = xtree.XTreeWidgetItem(self, [groupValue])
					item.setData(0, Qt.UserRole, entry)
					item.setData(1, Qt.EditRole, groupValue)
					self.setFirstItemColumnSpanned(item, True)
					item.setExpanded(True)
					self._rootItems[groupValue] = item
				parent = self._rootItems[groupValue]
			else:
				# All items at top level
				parent = self

			item = xtree.XTreeWidgetItem(parent)
			item.setData(0, Qt.UserRole, entry)
			if isinstance(entry, basestring):
				item.setData(0, Qt.DisplayRole, entry)  # used for filtering text
			else:
				item.setData(0, Qt.DisplayRole, entry['name'])  # used for filtering text
				#item.setData(1, Qt.EditRole, entry['name']+'-col_1')  # used for filtering text
				if entry.get('icon'):
					item.setIcon(0, qicons.resolveQIcon(entry['icon']))

	def load(self, values):
		self.loadListFilterWidget(values)

	def selectedData(self, stripIcons=True):
		# type: (bool) -> list[dict] | list[str]
		data = [x.data(self._dataColumn, Qt.UserRole) for x in self.selectedItems()]
		if stripIcons:
			data2 = []
			for i, x in enumerate(data):
				if x:
					if not isinstance(x, basestring):
						x = x.copy()
						if stripIcons:
							x.pop('icon', None)
					data2.append(x)
			return data2
		return data

	def clearSelection(self, blockSignals=False):
		blocked = self.signalsBlocked()
		if blockSignals:
			self.blockSignals(True)
		super(XTreeFilterWidget2, self).clearSelection()
		self.blockSignals(blocked)

	def selectionChanged(self, selected, deselected):
		"""
		This slot is called when the selection is changed. The previous selection
		(which may be empty), is specified by ``deselected``, and the new selection by
		``selected``.
		"""
		self._log.nag('')
		modifiers = QtGui.QApplication.keyboardModifiers()
		if modifiers == Qt.ShiftModifier:
			# qt4/5 - Shift selection caused crashing in PySide at some point.
			self.model().layoutChanged.emit()
			qshot._PY3_ERRORS.append('projexBox sorting') # if value is None
			# TypeError '<' not supported between instances of 'NoneType' and 'NoneType'
			selectedData = sorted(
				[x.data(MAIN_COLUMN, Qt.UserRole) for x in self.selectedItems()]
			)
			self._selectionChanged.emit(selectedData)
			return
		else:
			if self.signalsBlocked():
				return
			if self.BLOCK_YOU_FUCKER:
				return

			self.blockSignals(True)
			self.BLOCK_YOU_FUCKER = True

			selectedIndexes = self.selectedIndexes()
			selectedText = sorted([x.text(MAIN_COLUMN) for x in self.selectedItems()])
			selectedData = [x.data(self._dataColumn, Qt.UserRole) for x in self.selectedItems()]

			if len(selectedText) == 1 and selectedText != self.previous_selection:
				self.clearSelection()
				self.selectionModel().select(
				    selectedIndexes[0], QtGui.QItemSelectionModel.Select
				)

		# qt4/5 - Emitting layoutChanged caused crashing in PySide at some point.
		self.model().layoutChanged.emit()

		self.blockSignals(False)
		self.BLOCK_YOU_FUCKER = False
		self.previous_selection = selectedText
		self._selectionChanged.emit(selectedData)

	"""
	def selectByValue(self, values):  # , emitSignals=True):
		indexes = []
		model = self.model()
		# Row data will always be dicts, but whether these include an `id` entry
		# or just `code` may vary. For now, we'll just match on code
		codes = [x['code'] for x in values]
		self.selectedItems
		for rownum in range2(model.rowCount()):
			item = model.index(rownum, MAIN_COLUMN).internalPointer()
			data = item.data(Qt.UserRole)
			if rowData['code'] in codes:
				indexes.append(index)
		# self._log.debug(u'%i indexes - values=%s' % (len(indexes), unicode(values)))

		qgrid_methods.selectIndexes(self, indexes, blockSignals=True)
	"""
