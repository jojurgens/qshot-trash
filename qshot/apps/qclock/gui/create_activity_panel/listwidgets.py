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
from qshot.gui.widgets.projectmenu import ProjectMenuButton

if qshot.TYPE_CHECKING:
	from .create_activity_panel import CreateActivityApp
	from ...datatypes import ActivityPanelProject, ActivityPanelTask, ActivityPanelTaskGroup, TaskGroupDefaultCategory

SHOW_DEBUG_LABEL = 'dev' in __file__.lower()

try:
	from ...config import constants as const
except:
	# This error usually occurs when running app directly, rather than from QClock
	from qshot.apps.qclock.config import constants as const # type: ignore

class ItemList(QtGui.QWidget):
	_checkBoxConfigs = []
	_defaultValues = {}
	_singleSelect = True
	_columns = ['', 'Name']

	def __init__(self, parent, what, columnName, guiState=None):
		super(ItemList, self).__init__(parent)
		self.setObjectName('ItemList-%s' % what)
		self.guiState = guiState or {}
		self.checkBoxes = {}

		from .create_activity_panel import get_app
		self.app = get_app(self) # type: ActivityApp
		self.app.subscribe(self, what)

		self._what = what
		self._columnName = columnName
		self.props = None

	def __repr__(self):
		return ('<%s %s at %s>'
				% (self.__class__.__name__, self.objectName(),
				   hex(int(id(self)))))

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
		Normally list of projects,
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

			self.app.message_from_child(
				const.ITEM_CLICKED,
				{
					'what': self._what,
					'value': data,
					'called_from': self.__class__.__name__ + '.restoreSelection()'
				})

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

	def _getIcon(self, data, column='icon'):
		icon = data[column]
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

		self.app.message_from_child(
			const.ITEM_CLICKED,
			{
				'what': self._what,
				'value': data,
				'called_from': self.__class__.__name__ + '._selectionChanged()'
			})

	def _itemsExpandedCollapsed(self, indexes):
		self.guiState['expanded'], self.guiState['collapsed'] = \
			self.listWidget.expandedCollapsedItems(textOnly=True)


class CategoryList(ItemList):
	_columns = ['Name']
	#_checkBoxConfigs = [
	#	('activeOnly', 'Foo'),
	#	('qshotOnly', 'Bar'),
	#]
	#_defaultValues = {
	#	'activeOnly': True,
	#	'qshotOnly': False
	#}
	def __init__(self, *args, **kwargs):
		super(CategoryList, self).__init__(*args, **kwargs)
		self._rootItems = {}

##	def _buildListWidget(self):
##		super(CategoryList, self)._buildListWidget()
##
##		#def showContextMenu()
##		self.listWidget.setContextMenuPolicy(Qt.CustomContextMenu)
##		self.listWidget._contextMenu = ProjectListButton(self)
##		self.listWidget.customContextMenuRequested.connect(self.listWidget.contextMenu)

##	def contextMenu(self, position):
##		self._log.debug('')
##		globalPosition = self.viewport().mapToGlobal(position)
##		self._contextMenu.exec_(globalPosition)

	def addItem(self,
				entry # type: TaskGroupDefaultCategory
				):
		projectType = '%s - %s' % (entry.category_number, entry.category_label)
		if projectType not in self._rootItems:
			item = xtreewidget.XTreeWidgetItem(self.listWidget, [projectType])
			item.setData(0, Qt.UserRole, entry)
			item.setData(1, Qt.EditRole, projectType)
			self._rootItems[projectType] = item
##			self.listWidget.setFirstItemColumnSpanned(item, True)
##			item.setExpanded(True)
##
##		item = xtreewidget.XTreeWidgetItem(
##			self._rootItems[projectType],
##			[self._displayValue(entry)]
##		)
##		item.setData(0, Qt.UserRole, entry) # used when emitting selection
##		item.setData(1, Qt.EditRole, projectType) # used for filtering text
##
##		icon = self._getIcon(entry)
##		if icon:
##			item.setIcon(0, icon)
##		self.listWidget.setFirstItemColumnSpanned(item, True)
		return item

	def refreshList(self,
					rows # type list[ActivityPanelProject]
					):
		self._rootItems = {}
		super(CategoryList, self).refreshList(rows)

	def _applyFilters(self,
					  rows # type list[ActivityPanelProject]
					  ):
		rows = super(CategoryList, self)._applyFilters(rows)
		return rows
		#rows2 = []
		#for row in rows:
		#	if self.guiState.get('activeOnly') and row.pp_status.lower()!='active':
		#		continue
		#	if self.guiState.get('qshotOnly') and not row.pp_is_qshot:
		#		continue
		#	rows2.append(row)
		#return rows2

	def _displayValue(self,
					  data # type: ActivityPanelProject
					  ):
		return data.pp_name

	def _getIcon(self,
				 data # type: ActivityPanelProject
				):
		return super(CategoryList, self)._getIcon(data, 'pp_icon')


##class ProjectListButton(QtGui.QMenu):
##	def __init__(self, parent):
##		super(ProjectListButton, self).__init__(parent)
##		qth.makeAction(self, 'QPiss')
##
##	def showEvent(self, event):
##		app = qshot.get_app(self)
##		self.clear()
##		# ugly hack, life's too short
##		selection = self.parent().listWidget.selectedData()
##		is_qshot = selection[0].pp_is_qshot
##		qth.makeAction(
##			self, 'Qshot Project',
##			lambda *x: app.message_from_child('set_project_is_qshot',
##											  {'yeah': not is_qshot,
##											   'project': selection[0]}),
##			checkable=True,
##			checked=is_qshot
##		)


class TaskGroupDefaultList(CategoryList):
	#_checkBoxConfigs = [
	#	('activeOnly', 'a'),
	#	('qshotOnly', 'b'),
	#	('qshotNada', 'c'),
	#]
	#_defaultValues = {
	#	'activeOnly': True
	#}
	_singleSelect = False

	def __init__(self, parent, what, columnName, guiState):
		super(TaskGroupDefaultList, self).__init__(parent, what, columnName, guiState)
		self._rootItems = {}

	def _applyFilters(self,
					  rows # type: list[ActivityPanelTaskGroup]
					  ):
		return rows
		#rows = super(TaskGroupDefaultList, self)._applyFilters(rows)
		rows2 = []
		for row in rows:
			#if self.guiState['qshotOnly'] and not row.tgrp_is_qshot:
			#	continue
			#if self.guiState['qshotNada'] and row.tgrp_is_qshot:
			#	continue
			#if self.guiState['activeOnly'] and row.tgrp_ended:
			#	continue
			rows2.append(row)
		return rows2

	def addItem(self,
				entry # type: ActivityPanelTaskGroup
				):
		parent = self.listWidget # self._getRootItem(entry.tgrp_listwidget_group)

		text = self._displayValue(entry)
		item = xtreewidget.XTreeWidgetItem(parent, [text])
		item.setData(0, Qt.UserRole, entry) # used when emitting selection
		item.setData(1, Qt.EditRole, text) # used for filtering text
		#if not entry.tgrp_is_active:
		#	item.setData(0, Qt.ForegroundRole, QtGui.QBrush(QtGui.QColor('grey'))) # used for filtering text
		#	item.setDisabled(True)
		#	item.setFlags(Qt.NoItemFlags)
		#icon = self._getIcon(entry)
		#if icon:
		#	item.setIcon(0, icon)
		self.listWidget.setFirstItemColumnSpanned(item, True) # meh
		return item

	def clear(self):
		super(TaskGroupDefaultList, self).clear()
		self._rootItems = {}

	def _getRootItem(self, what):
		asdadfadfadf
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

	# debugga

	def _displayValue(self,
					  data # type: ActivityPanelTaskGroup
					  ):
		return '%s (%s)' % (data.label, data.number)

	def _getIcon(self,
				 data # type: ActivityPanelTaskGroup
				):
		asdadfadfadf
		return ItemList._getIcon(self, data, 'tgrp_icon')


class TaskList(ItemList):
	_checkBoxConfigs = []
	#	('activeTasksOnly', 'Active tasks only'),
	#	('hideFinal', 'Hide final'),
	#]
	#_defaultValues = {
	#	'hideFinal': True
	#}
	#_singleSelect = False

	##def __init__(self, *args, **kwargs):
	##	super(TaskList, self).__init__(*args, **kwargs)
	##	from qshot.icons2 import shotgun
	##	from qshot.config.tasks import get_all_statuses
    ##
	##	#statuses = get_all_statuses()
	##	#self._iconCache = {x.code: x.icon.QIcon for x in statuses}
	##	#self._iconCache['default'] = shotgun.Task.QIcon

	def build(self):
		super(TaskList, self).build()
		self.searchLine.hide()
		self.projectButton = ProjectMenuButton(self)
		self.projectButton.changed.connect(self._projectSelected)
		self.mainLayout.insertWidget(1, self.projectButton)

	##def setGuiState(self, *args, **kwargs):
	##	super(TaskList, self).setGuiState(*args, **kwargs)
	##	#enableHideFinal = not self.guiState.get('activeTasksOnly')
	##	#self.checkBoxes['hideFinal'].setEnabled(enableHideFinal)
	##	#self.refreshGui()

	def _displayValue(self,
					  task # type: ActivityPanelTask
					  ):
		return task.tgrp_label # type: str

	def _getIcon(self,
				 task # type: ActivityPanelTaskGroup
				 ):
		if task.tgrp_icon:
			if isinstance(task.tgrp_icon, basestring):
				return  qicons.Icon(task.tgrp_icon).QIcon
			else:
				return task.tgrp_icon
		##return self._iconCache.get(task.tgrp_icon)\
		##	   or self._iconCache['default']

	def _applyFilters(self,
					  rows # type: list[ActivityPanelTask]
					  ):
		return rows
		##rows = super(TaskList, self)._applyFilters(rows)
		##if self.guiState.get('hideFinal'):
		##	rows2 = []
		##	for row in rows:
		##		if row.tgrp_is_active:
		##			rows2.append(row)
		##	rows = rows2
        ##
		##if self.guiState.get('activeTasksOnly'):
		##	rows2 = []
		##	for row in rows:
		##		if row.tt_status not in ('wtg', 'apr', 'wish', 'fin'):
		##			rows2.append(row)
		##	rows = rows2
		##self.refreshGui()
		##return rows

	##def refreshGui(self):
	##	pass
	##	#self.checkBoxes['hideFinal'].setEnabled(
	##	#	not self.guiState.get('activeTasksOnly'))

	def _projectSelected(self, project):
		app = qshot.get_app(self) # type: CreateActivityApp
		app.message_from_child('projectSelEcTed', {'project': project})



