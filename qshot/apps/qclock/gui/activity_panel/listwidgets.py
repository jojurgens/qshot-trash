# pyright: reportGeneralTypeIssues=true
from  __future__ import absolute_import
import pprint
import logging

import qshot
import qshot.config
from qshot.qt import QtGui, QtCore, Qt, BlockAppSignals
import qshot.qt.qtwidgets2 as qtw
import qshot.qt.qthelpers as qth
from qshot.qt.projexui.widgets import xtreewidget
from qshot.qt.widgets import lineEdit
from qshot import icons2 as qicons

try:
	from ...config import constants as const
	from ...config import columnkeys as _
except ValueError:
	# This error usually occurs when running app directly, rather than from QClock
	from qshot.apps.qclock.config import constants as const # type: ignore
	from qshot.apps.qclock.config import columnkeys as _ # type: ignore

if qshot.TYPE_CHECKING:
	from typing import Callable, Union
	from ...datatypes import ActivityPanelProject, ActivityPanelTask, ActivityPanelTaskGroup
	Project_TaskGroup_Task = Union[ActivityPanelProject, ActivityPanelTask, ActivityPanelTaskGroup]
	from . import activity_panel
	from qshot import sdict
	import qshot.icons2 as qicon

LOG = logging.getLogger(__name__)

SHOW_DEBUG_LABEL = False
SHOW_DEBUG_TOOLTIP = qshot.DEBUGMODE
SHOW_DEBUG_PROJECT = False # show project prefix, for debug

class ItemList(QtGui.QWidget):
	_checkBoxConfigs = []
	_defaultValues = {}
	_singleSelect = True
	_columns = ['', 'Name']

	def __init__(
		self,
		parent, # type: QtGui.QWidget
		what, # type: str
		columnName, # type: str
		guiState # type: dict
	):
		super(ItemList, self).__init__(parent)
		self.setObjectName('ItemList-%s' % what)
		self.guiState = guiState or {}
		self.checkBoxes = {}
		self._rootItems = {}

		from .activity_panel import get_app
		self.app = get_app(self) # type: activity_panel.ActivityApp
		self.app.subscribe(self, what)

		self._what = what
		self._columnName = columnName
		self.props = {}

	def __repr__(self):
		return '<%s %s at %s>' % (
			self.__class__.__name__, self.objectName(), hex(int(id(self))),
		)

	def build(self):
		LOG.debug('Build stuff')
		self._buildWidgets()
		self._buildLayout()
		self.setGuiState()
		self._connectSignals()
		LOG.debug('Build stuff done')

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
		header = xtreewidget.XTreeWidgetItem(self._columns)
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
			if getattr(self, '_checkBoxDirection', '')=='horizontal':
				layout = QtGui.QHBoxLayout()
				self.mainLayout.addLayout(layout)
				layout.setContentsMargins(0,0,0,0)
			else:
				layout = self.mainLayout
			for prop, label in self._checkBoxConfigs:
				layout.addWidget(self.checkBoxes[prop])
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

		# CheckBoxes are added as simple configs, eg
		#
		#    _checkBoxConfigs = [
		#         ('activeOnly', 'Active Projects Only'),
		#         ('qshotOnly', 'Qshot Projects Only'),
		#    ]
		# When a checkBox is toggled, filetrsChanged is emitted with
		if self.checkBoxes:
			for propt, box in self.checkBoxes.items():
				box.clicked[bool].connect(
					lambda checkState, prp=propt: self._filtersChanged(prp, checkState))

	def propsChanged(self, props):
		# type: (dict) -> None
		"""Normally list of projects,"""
		LOG.debug('propsChanged %s' % props)
		self.props = props
		self._applyFilters(
			self.props[self._what],
			callback=self.refreshList
		)
		if SHOW_DEBUG_LABEL:
			self.debugLabel.setText(str(props['_pushed']))
		if SHOW_DEBUG_TOOLTIP:
			self.setToolTip(pprint.pformat(self.guiState) + ' # 98eb38')

	def _applyFilters(self, rows, callback=None):
		# type: (list[Project_TaskGroup_Task], Callable|None) -> list[sdict]
		if callback:
			callback(rows)
		return rows

	def refreshList(self, rows):
		# type: (list[Project_TaskGroup_Task]) -> None
		LOG.debug('Refresh list (%i rows)' % len(rows))
		collapsed = self.guiState.get('collapsed')
		with BlockAppSignals(caller='ItemList.refreshList %s' % self._what):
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

	def restoreSelection(self, message_app=True):
		if self.listWidget._previousSelectionForReal:
			self.listWidget.selectByValue(
				self.listWidget._previousSelectionForReal_text
			)
			data = self.listWidget.selectedData()
			if self._singleSelect:
				if data:
					data = data[0]
				else:
					data = None

			if message_app:
				self.app.message_from_child(
						const.ITEM_CLICKED, {
						_.args_refreshWhat: self._what,
						'value': data,
						'called_from': self.__class__.__name__ + '.restoreSelection()'
					})

	def addItem(self, entry):
		# type: (Project_TaskGroup_Task) -> xtreewidget.XTreeWidgetItem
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
		# type: (Project_TaskGroup_Task) -> str
		return data[self._columnName]

	def _getIcon(self, data, column='icon'):
		# type: (Project_TaskGroup_Task, str) -> QtGui.QIcon | None
		icon = data[column]
		return qicons.resolveQIcon(icon)

	def _filtersChanged(self, what, state):
		self.guiState[what] = state
		self._applyFilters(
			self.props[self._what],
			callback=self.refreshList
		)
		if qshot.DEBUGMODE:
			self.setToolTip(pprint.pformat(self.guiState) + ' # 98eb38')

	def _searchTextChanged(self, text):
		self.guiState['searchText'] = text
		self.listWidget.filterItems(text)
		#self.setToolTip(pprint.pformat(self.guiState))

	def _selectionChanged(self, data):
		# type: (Project_TaskGroup_Task) -> None
		self.guiState['selected'] = self.listWidget._previousSelectionForReal_text
		if not data:
			return

		if data:
			data = data[0] if self._singleSelect else data

		if (isinstance(data, (list, tuple))
			and data[0] in ('Qshot Asset Tasks', 'Qshot Seq Tasks', 'Qore Activities')):
			return

		# ugly hack, something wrong when selecting top items - child lists should be cleared
		firstItem = self.listWidget.selectedItems()[0]
		text = firstItem.text(0)
		if text in (
			'Commercial', 'Admin', 'Design', 'Feature Film',  'Illustration',
			'Short Film', 'Qvisten', 'Promotion', 'Pitch/Development'
		):
			self.app.message_from_child(
				const.CLEAR_CONTEXT, {},
				called_from = self.__class__.__name__ + '._selectionChanged()'
			)
		else:
			self.app.message_from_child(
				const.ITEM_CLICKED,
				{_.args_refreshWhat: self._what, 'value': data},
				called_from = self.__class__.__name__ + '._selectionChanged()'
			)

	def _itemsExpandedCollapsed(self, index):
		# type: (QtCore.QModelIndex) -> None
		self.guiState['expanded'], self.guiState['collapsed'] = \
			self.listWidget.expandedCollapsedItems(textOnly=True)


class ProjectList(ItemList):
	_checkBoxConfigs = [
		('activeOnly', 'Active Projects Only'),
		('qshotOnly', 'Qshot Projects Only'),
	]
	_defaultValues = {
		'activeOnly': True,
		'qshotOnly': False
	}
	_hideCheckBoxes = True

	def __init__(
		self,
		parent, # type: QtGui.QWidget
		what, # type: str
		columnName, # type: str
		guiState # type: dict
	):
		if self._hideCheckBoxes:
			guiState = guiState or {}
			# Hiding the checkBoxes cause they really don't work all that great
			guiState.update({
				u'activeOnly': True,
				u'qshotOnly': False
			})
		super(ProjectList, self).__init__(parent, what, columnName, guiState)

	def build(self):
		super(ProjectList, self).build()
		if self._hideCheckBoxes:
			# Arnfinn didn't want this, but just leaving it hidden for now
			self.checkBoxes['activeOnly'].hide()
			self.checkBoxes['qshotOnly'].hide()

	def _buildListWidget(self):
		super(ProjectList, self)._buildListWidget()
		self.listWidget.setContextMenuPolicy(Qt.CustomContextMenu)
		self.listWidget._contextMenu = ProjectListMenu(self)
		self.listWidget.customContextMenuRequested.connect(self.listWidget.contextMenu)

	def addItem(self, entry): # : ActivityPanelProject): -> xtreewidget.XTreeWidgetItem
		# type: (ActivityPanelProject) -> xtreewidget.XTreeWidgetItem
		projectType = entry.pp_project_type
		if projectType not in self._rootItems:
			item = xtreewidget.XTreeWidgetItem(self.listWidget, [projectType])
			item.setData(0, Qt.UserRole, entry)
			item.setData(1, Qt.EditRole, projectType)
			self._rootItems[projectType] = item
			self.listWidget.setFirstItemColumnSpanned(item, True)
			item.setExpanded(True)

		item = xtreewidget.XTreeWidgetItem(
			self._rootItems[projectType],
			[self._displayValue(entry)]
		)
		item.setData(0, Qt.UserRole, entry) # used when emitting selection
		item.setData(1, Qt.EditRole, projectType) # used for filtering text

		icon = self._getIcon(entry)
		if icon:
			item.setIcon(0, icon)
		self.listWidget.setFirstItemColumnSpanned(item, True)
		return item

	def refreshList(self, rows):
		# type: (list[ActivityPanelProject|ActivityPanelTaskGroup]) -> None
		self._rootItems = {}
		super(ProjectList, self).refreshList(rows)

	def _applyFilters(self, rows, callback):
		# type: (list[ActivityPanelProject], Callable) -> list[ActivityPanelProject]
		rows = super(ProjectList, self)._applyFilters(rows, callback)
		rows_active_only = [row for row in rows if row.pp_status.lower()=='active']
		rows2 = []
		for row in rows:
			if self.guiState.get('activeOnly') and row.pp_status.lower()!='active':
				continue
			if self.guiState.get('qshotOnly') and not row.pp_is_qshot:
				continue
			rows2.append(row)
		LOG.debug('Showing %i of %i rows' % (len(rows2), len(rows_active_only)))
		if callback:
			callback(rows2)
		return rows2

	def _displayValue(self, data):
		# type: (ActivityPanelProject) -> str
		return data.pp_name or data.pp_code

	def _getIcon(self, data):
		# type: (ActivityPanelProject) -> QtGui.QIcon
		return super(ProjectList, self)._getIcon(data, 'pp_icon')


class ProjectListMenu(QtGui.QMenu):
	def __init__(self, parent):
		super(ProjectListMenu, self).__init__(parent)
		qth.makeAction(self, 'Stuff')

	"""
	def showEvent(self, event):
		app = qshot.get_app(self)
		self.clear()
		# ugly hack, life's too short
		selection = self.parent().listWidget.selectedData()
		is_qshot = selection[0].pp_is_qshot
		qth.makeAction(
			self, 'Qshot Project',
			lambda *x: app.message_from_child('set_project_is_qshot',
											  {'yeah': not is_qshot,
											   'project': selection[0]}),
			checkable=True,
			checked=is_qshot
		)
	"""

class ActivityList(ProjectList):
	_checkBoxConfigs = [
		('activeOnly', 'Hide Finished'),
		('qshotOnly', 'Qshot Tasks Only'),
		('qshotNada', 'Hide Qshot Tasks'),
	]
	_defaultValues = {
		'activeOnly': True
	}

	def _applyFilters(self, rows, callback=None):
		# type: (list[ActivityPanelTaskGroup], Callable|None) -> list[ActivityPanelTaskGroup]
		rows2 = []
		for row in rows:
			if self.guiState['qshotOnly'] and not row[_.is_qshot]:
				continue
			if self.guiState['qshotNada'] and row[_.is_qshot]:
				continue
			if self.guiState['activeOnly'] and row.tgrp_ended:
				continue
			rows2.append(row)

		if rows2 and rows2[0].tgrp_project_code == 'ferie_fravaer':
			order = [
				(1679, u'11 Off Work (freelancer)'),
				#(1673, u'5 Ferie (Freelancers)'),

				(1669, u'1 Egen sykdom (egenmelding) (hele dager)'),
				(1670, u'2 Egen sykdom (sykemelding)'),
				(1671, u'3 Sykt barn'),
				(1672, u'4 Ferie (Permanent employees only)'),
				(1674, u'6 Godkjent avspasering (hele dager)'),
				(1675, u'7 Godkjent permisjon (uten l\xf8nn)'),
				(1676, u'8 Godkjent permisjon m/l\xf8nn'),
				(1677, u'9 Ammefri'),
				(1678, u'10 Ikke godkjent frav\xe6r (trekk i l\xf8nn)'),
			]
			rows_by_id = {x.tgrp_id: x for x in rows2}
			order = [x[0] for x in order]
			resorted_rows = [rows_by_id[id] for id in order if id in rows_by_id]
			rows2 = resorted_rows
		if callback:
			callback(rows2)
		return rows2

	def addItem(self, entry):
		# type: (ActivityPanelTaskGroup) -> xtreewidget.XTreeWidgetItem
		if entry.tgrp_project_code=='ferie_fravaer':
			parent = self.listWidget
		else:
			parent = self._getRootItem(entry.tgrp_listwidget_group)
		text = self._displayValue(entry)
		item = xtreewidget.XTreeWidgetItem(parent, [text])
		item.setData(0, Qt.UserRole, entry) # used when emitting selection
		item.setData(1, Qt.EditRole, text) # used for filtering text
		if not entry.tgrp_is_active:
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
		# type: (str) -> XTreeWidgetItem
		rootItems = {
			'sequence': 'Qshot Seq Tasks',
			'asset': 'Qshot Asset Tasks',
			'qore': 'Qore Activities'
		}
		if what not in self._rootItems:
			item = xtreewidget.XTreeWidgetItem(
				self.listWidget, [rootItems[what]]
			)
			self.listWidget.setFirstItemColumnSpanned(item, True) # meh
			self._rootItems[what] = item
			item.setExpanded(True)
		return self._rootItems[what]

	def _displayValue(self, data):
		# type: (ActivityPanelTaskGroup) -> str
		if qshot.LoggedInUser._userdata['login'] in qshot.config.SUPERUSERS:
			return u'{prj}{label} ({number})'.format(
				label = data.tgrp_label,
				number = data.tgrp_number,
				prj = '%s:' % data.tgrp_project_code[:3].upper() if SHOW_DEBUG_PROJECT else ''
			)
		else:
			return data.tgrp_label

	def _getIcon(self, data):
		# type: (ActivityPanelTaskGroup) -> qicon.Icon
		return ItemList._getIcon(self, data, 'tgrp_icon')


class TaskList(ItemList):
	_checkBoxConfigs = [
		('activeTasksOnly', 'Active tasks only'),
		('hideFinal', 'Hide final'),
	]
	_defaultValues = {
		'hideFinal': True
	}
	_singleSelect = False

	def __init__(self,
		parent, # type: QtGui.QWidget
		what, # type: str
		columnName, # type: str
		guiState # type: dict
	):
		super(TaskList, self).__init__(parent, what, columnName, guiState)
		from qshot.icons2 import shotgun
		from qshot.config.tasks import get_all_statuses

		statuses = get_all_statuses()
		self._iconCache = {x.code: x.icon.QIcon for x in statuses}
		self._iconCache['default'] = shotgun.Task.QIcon

		# Super already set up subscription to `app.context.tasks`, but for this
		# widget, we also want to receive propsChanged when `active_project` is
		# changed. This is so we can hide/unhide this depending on which
		# project is selcted *currently only affects the ferie_fravaer project)
		self.app._connect_child(self)

	def setGuiState(self, *args, **kwargs):
		super(TaskList, self).setGuiState(*args, **kwargs)
		enableHideFinal = not self.guiState.get('activeTasksOnly')
		self.checkBoxes['hideFinal'].setEnabled(enableHideFinal)
		self.refreshGui()

	def _displayValue(self, task):
		# type: (ActivityPanelTask) -> str
		if SHOW_DEBUG_PROJECT:
			return task.tt_project_code[:3].upper() +':' + task.tt_link_name
		return task.tt_link_name

	def _getIcon(self, task):
		# type: (ActivityPanelTask) -> QtGui.QIcon
		return self._iconCache.get(task.tt_status)\
			   or self._iconCache['default']

	def _applyFilters(self, rows, callback=None):
		# type: (list[ActivityPanelTask], Callable|None) -> list[ActivityPanelTask]
		rows = super(TaskList, self)._applyFilters(rows)
		if self.guiState.get('hideFinal'):
			rows2 = []
			for row in rows:
				if row.tt_status not in ('apr', 'wish', 'fin'):
					rows2.append(row)
			rows = rows2

		if self.guiState.get('activeTasksOnly'):
			rows2 = []
			for row in rows:
				if row.tt_status not in ('wtg', 'apr', 'wish', 'fin'):
					rows2.append(row)
			rows = rows2
		if callback:
			callback(rows)
		else:
			self.refreshGui()
		return rows

	def refreshGui(self):
		self.checkBoxes['hideFinal'].setEnabled(
			not self.guiState.get('activeTasksOnly')
		)

	def restoreSelection(self, *x):
		# Avoids forcing app.refreshContext() a second time during context
		# refresh, as this will set app._previous_context to the CURRENT context
		# and parts of load may fail
		super(TaskList, self).restoreSelection(message_app=False)

	def contextChanged(self, context):
		# type: (activity_panel.Context) -> None
		if context.active_project:
			self.setVisible(context.active_project['code']!='ferie_fravaer')
		else:
			self.show()
