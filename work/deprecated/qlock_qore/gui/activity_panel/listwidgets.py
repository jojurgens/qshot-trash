# pyright: reportGeneralTypeIssues=false
from  __future__ import absolute_import

import pprint
import qshot
from qshot.qt import QtGui, QtCore, Qt, BlockAppSignals
import qshot.qt.qtwidgets2 as qtw
import qshot.qt.qthelpers as qth
from qshot.qt.projexui.widgets import xtreewidget
from qshot.qt.widgets import lineEdit
from qshot.api.project import guess_project_icon, get_project_icon
from qshot import icons2 as qicons
from qshot.qt import qtawesome

SHOW_DEBUG_LABEL = 'dev' in __file__.lower()

try:
	from ...config import constants as const
except ValueError:
	# This error usually occurs when running app directly, rather than from QClock
	from qshot.apps.qclock_qore.config import constants as const # type: ignore

if 0:# type checking helper hack
	from. import ActivityApp

class ItemList(QtGui.QWidget):
	_checkBoxConfigs = []
	_defaultValues = {}
	_singleSelect = True

	def __init__(self, parent, what, columnName, guiState=None):
		super(ItemList, self).__init__(parent)
		self.setObjectName('ItemList-%s' % what)
		self.guiState = guiState or {}
		self.checkBoxes = {}

		from .activity_panel import get_app
		self.app = get_app(self) # type: ActivityApp
		self.app.subscribe(self, what)

		self._what = what
		self._columnName = columnName
		self.props = None

	def __repr__(self):
		return '<%s %s at %s>' % (self.__class__.__name__, self.objectName(),
								  hex(int(id(self))))

	def build(self):
		self._buildWidgets()
		self._buildLayout()
		self.setGuiState()
		self._connectSignals()

	def _buildWidgets(self):
		self.searchLine = lineEdit.ClearableLineEdit(self)
		self.searchLine.setPlaceholderText('Filter %s' % self._what)
		self._buildListWidget()

		if self._checkBoxConfigs:
			for prop, label in self._checkBoxConfigs:
				box = qtw.CheckBox(self, label)
				self.checkBoxes[prop] = box

		if SHOW_DEBUG_LABEL:
			self.debugLabel = QtGui.QLabel()
			self.debugLabel.setStyleSheet('color:grey')

	def _buildListWidget(self):
		self.listWidget = xtreewidget.XTreeWidget2(self)
		header = xtreewidget.XTreeWidgetItem(['',"Name"])
		self.listWidget.setHeaderItem(header)

		self.listWidget.setColumnWidth(0, 40)
		self.listWidget.header().hide()
		self.listWidget.setMouseTracking(True)
		self.listWidget._hoverHack = True
		self.listWidget.setHoverMode(xtreewidget.XTreeWidget.HoverMode.HoverItems)
		self.listWidget.setHoverBackground(QtGui.QBrush(QtGui.QColor('darkgreen')))
		self.listWidget.setFilteredColumns([0])
		self.listWidget.setDefaultItemHeight(20)
		if not self._singleSelect:
			self.listWidget.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)

	def _buildLayout(self):
		self.mainLayout = QtGui.QVBoxLayout(self)
		self.mainLayout.addWidget(self.searchLine)
		self.mainLayout.addWidget(self.listWidget)
		if self.checkBoxes:
			for prop, label in self._checkBoxConfigs:
				self.mainLayout.addWidget(self.checkBoxes[prop])
		if SHOW_DEBUG_LABEL:
			self.mainLayout.addWidget(self.debugLabel)

	def setGuiState(self, blockSignals=None):
		state = self.guiState

		if state.get('searchText'):
			qth.setValue(self.searchLine, state['searchText'], blockSignals)

		for propt, checkBox in self.checkBoxes.items():
			value = state.get(propt, self._defaultValues.get(propt, 0))
			qth.setValue(checkBox, value, blockSignals)
			state[propt] = value

	def _connectSignals(self):
		self.searchLine.textChanged.connect(self._searchTextChanged)
		self.listWidget.selectionChangedData.connect(self._selectionChanged)
		self.listWidget.collapsed.connect(self._itemsExpandedCollapsed)
		self.listWidget.expanded.connect(self._itemsExpandedCollapsed)

		if self.checkBoxes:
			for propt, box in self.checkBoxes.items():
				box.clicked[bool].connect(
					lambda checkState, prp=propt: self._filtersChanged(prp, checkState))

	def propsChanged(self, props):
		"""
		Nornally list of projects,
		"""
		self.props = props # type: dict
		rows = self._applyFilters(self.props[self._what])
		self.refreshList(rows)
		if SHOW_DEBUG_LABEL:
			self.debugLabel.setText(str(props['_pushed']))

	def _applyFilters(self, rows):
		return rows

	def refreshList(self, rows):
		collapsed = self.guiState.get('collapsed')
		with BlockAppSignals():
			self.clear()
			for i, entry in enumerate(rows): ## (enumerate is just for debug here)
				# Filter what rows will be displayed so that we hide inactive or
				# none-qshot items where applicable. This ought to be done inside
				# the listWidget, but I'm to lazy to figure out how
				self.addItem(entry)
			if self.guiState.get('searchText'):
				self.listWidget.filterItems(self.guiState['searchText'])
			self.restoreSelection()
			if collapsed:
				self.listWidget.collapseItems(collapsed, expandOthers=True)

	def restoreSelection(self):
		if self.listWidget._previousSelectionForReal:
			self.listWidget.selectByValue(
				self.listWidget._previousSelectionForReal_text)
			data = self.listWidget.selectedData()
			if data and self._singleSelect:
				data = data[0]
			self.app.message_from_child(const.ITEM_CLICKED,
										{'what': self._what, 'value': data})

	def addItem(self, entry):
		tree = self.listWidget
		text = self._displayValue(entry)
		item = xtreewidget.XTreeWidgetItem(tree, [text])
		item.setData(tree._dataColumn, Qt.UserRole, entry) # used when emitting selection
		icon = self._getIcon(entry)
		if icon:
			item.setIcon(0, icon)
		self.listWidget.setFirstItemColumnSpanned(item, True) # meh
		return item

	def clear(self):
		self.listWidget._clearXTreeWidget()

	def _displayValue(self, data):
		return data[self._columnName]

	def _getIcon(self, data):
		icon = data['icon']
		if isinstance(icon, QtGui.QIcon):
			return icon
		elif isinstance(icon, qicons.Icon):
			return icon.QIcon
		elif icon:
			icon = qicons.Icon(icon).QIcon

	def _filtersChanged(self, what, state):
		self.guiState[what] = state
		rows = self._applyFilters(self.props[self._what])
		self.refreshList(rows)
		#self.setToolTip(pprint.pformat(self.guiState))

	def _searchTextChanged(self, text):
		self.guiState['searchText'] = text
		self.listWidget.filterItems(text)
		#self.setToolTip(pprint.pformat(self.guiState))

	def _selectionChanged(self, data):
		self.guiState['selected'] = self.listWidget._previousSelectionForReal_text

		if data:
			data = data[0] if self._singleSelect else data

		self.app.message_from_child(const.ITEM_CLICKED,
									{'what': self._what,
									 'value': data})
		#self.setToolTip(pprint.pformat(self.guiState))

	def _itemsExpandedCollapsed(self, indexes):
		self.guiState['expanded'], self.guiState['collapsed'] = \
			self.listWidget.expandedCollapsedItems(textOnly=True)


class ProjectList(ItemList):
	_checkBoxConfigs = [
		('qshotOnly', 'Qshot Projects Only'),
	]

	def _applyFilters(self, rows):
		rows = super(ProjectList, self)._applyFilters(rows)
		rows2 = []
		for row in rows:
			if self.guiState.get('qshotOnly') and not row['_is_qshot']:
				continue
			rows2.append(row)
		return rows2


class ActivityList(ProjectList):
	_checkBoxConfigs = [
		('activeOnly', 'Hide Finished'),
		('qshotOnly', 'Qshot Activities Only'),
	]
	_defaultValues = {
		'activeOnly': True
	}

	def __init__(self, parent, what, columnName, guiState):
		super(ActivityList, self).__init__(parent, what, columnName, guiState)
		self._rootItems = {}

	def _applyFilters(self, rows):
		rows = super(ActivityList, self)._applyFilters(rows)
		rows2 = []
		for row in rows:
			if self.guiState['activeOnly'] and not row['_is_active']:
				continue
			rows2.append(row)
		return rows2

	def addItem(self, entry):
		parent = self._getRootItem(entry['listwidget_group'])

		text = self._displayValue(entry)
		item = xtreewidget.XTreeWidgetItem(parent, [self._displayValue(entry)])
		item.setData(0, Qt.UserRole, entry) # used when emitting selection
		item.setData(1, Qt.EditRole, text) # used for filtering text
		#if entry['_is_added'] or
		if not entry['_is_active']:
			item.setData(0, Qt.ForegroundRole, QtGui.QBrush(QtGui.QColor('grey'))) # used for filtering text
			item.setDisabled(True)
			item.setFlags(Qt.NoItemFlags)
		icon = self._getIcon(entry)
		if icon:
			item.setIcon(0, icon)
		self.listWidget.setFirstItemColumnSpanned(item, True) # meh
		return item

	def clear(self):
		super(ActivityList, self).clear()
		self._rootItems = {}

	def _getRootItem(self, what):
		rootItems = {
			'sequence': 'Qshot Seq Tasks',
			'asset': 'Qshot Asset Tasks',
			'qore': 'Qore Activities'
		}
		if what not in self._rootItems:
			item = xtreewidget.XTreeWidgetItem(self.listWidget,
											   [rootItems[what]])
			self.listWidget.setFirstItemColumnSpanned(item, True) # meh
			self._rootItems[what] = item
			item.setExpanded(True)
		return self._rootItems[what]

class TaskList(ItemList):
	_checkBoxConfigs = [
		('activeTasksOnly', 'Active tasks only'),
		('hideFinal', 'Hide final'),
	]
	_defaultValues = {
		'hideFinal': True
	}
	_singleSelect = False

	def __init__(self, *args, **kwargs):
		super(TaskList, self).__init__(*args, **kwargs)
		from qshot.icons2 import shotgun
		from qshot.config.tasks import get_all_statuses

		statuses = get_all_statuses()
		self._iconCache = {x.code: x.icon.QIcon for x in statuses}
		self._iconCache['default'] = shotgun.Task.QIcon

	def setGuiState(self, *args, **kwargs):
		super(TaskList, self).setGuiState(*args, **kwargs)
		enableHideFinal = not self.guiState.get('activeTasksOnly')
		self.checkBoxes['hideFinal'].setEnabled(enableHideFinal)
		self.refreshGui()

	def _displayValue(self, task):
		if task['link_type']=='Asset':
			return task['asset']['code']
		elif task and task['sequence']:
			return task['sequence']['code']
		else:
			return 'NO TASK'

	def _getIcon(self, data):
		return self._iconCache.get(data['status'])\
			   or self._iconCache['default']

	def _applyFilters(self, rows):
		rows = super(TaskList, self)._applyFilters(rows)
		if self.guiState.get('hideFinal'):
			rows2 = []
			for row in rows:
				if row['status'] not in ('apr', 'wish', 'fin'):
					rows2.append(row)
			rows = rows2

		if self.guiState.get('activeTasksOnly'):
			rows2 = []
			for row in rows:
				if row['status'] not in ('wtg', 'apr', 'wish', 'fin'):
					rows2.append(row)
			rows = rows2
		self.refreshGui()
		return rows

	def refreshGui(self):
		self.checkBoxes['hideFinal'].setEnabled(
			not self.guiState.get('activeTasksOnly'))



