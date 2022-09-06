from  __future__ import absolute_import

import pprint
from qshot.qt import QtGui, QtCore, Qt, BlockAppSignals
import qshot.qt.qtwidgets2 as qtw
from qshot.qt.projexui.widgets.xtreewidget import xtreewidget
from qshot.qt.widgets import lineEdit
from qshot import icons2 as qicons
from qshot.qt import qtawesome
SHOW_DEBUG_LABEL = False

try:
	from ...config import constants as const
except ValueError:
	# This error usually occurs when running app directly, rather than from QClock
	from qshot.apps.qclock.config import constants as const

class ItemList(QtGui.QWidget):
	"""Trying out a bunch of things witt this widget..."""
	def __init__(self, parent, what, columnName):
		super(ItemList, self).__init__(parent)
		self.setObjectName('ItemList-%s' % what)
		self.state = {
			'selected': None,
			'searchText': ''
		}

		from .activity_panel import get_app # py3 absolute imports can go to hell
		self.app = get_app(self)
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
		self._connectSignals()

	def _buildWidgets(self):
		self.searchLine = lineEdit.ClearableLineEdit(self)
		self.searchLine.setPlaceholderText('Filter %s' % self._what)
		self._buildListWidget()
		if SHOW_DEBUG_LABEL:
			self.debugLabel = QtGui.QLabel()
			self.debugLabel.setStyleSheet('color:grey')

	def _buildListWidget(self):
		self.listWidget = xtreewidget.XTreeWidget(self)
		header = xtreewidget.XTreeWidgetItem(['',"Name"])
		self.listWidget.setHeaderItem(header)

		self.listWidget.setColumnWidth(0, 40)
		self.listWidget.header().hide()
		self.listWidget.setMouseTracking(True)
		self.listWidget._hoverHack = True
		self.listWidget.setHoverMode(xtreewidget.XTreeWidget.HoverMode.HoverItems)
		self.listWidget.setHoverBackground(QtGui.QBrush(QtGui.QColor('darkgreen')))
		self.listWidget.setFilteredColumns([0])

	def _buildLayout(self):
		self.mainLayout = QtGui.QVBoxLayout(self)
		self.mainLayout.addWidget(self.searchLine)
		self.mainLayout.addWidget(self.listWidget)
		if SHOW_DEBUG_LABEL:
			self.mainLayout.addWidget(self.debugLabel)

	def _connectSignals(self):
		self.searchLine.textChanged.connect(self._searchTextChanged)
		self.listWidget.itemClicked.connect(self.itemClicked)

	def _propsChanged(self, props):
		self.props = props
		self.listWidget.clear()
		rows = self._applyFilters(self.props[self._what])
		self.refreshList(rows)
		if SHOW_DEBUG_LABEL:
			self.debugLabel.setText(str(props['_updated']))

	def _applyFilters(self, rows):
		return rows

	def refreshList(self, rows):
		with BlockAppSignals():
			self.listWidget.clear()
			for entry in rows:
				# Filter what rows will be displayed so that we hide inactive or
				# none-qshot items where applicable. This ought to be done inside
				# the listWidget, but I'm to lazy to figure out how
				self.addItem(entry)

	def addItem(self, entry):
		text = self._displayValue(entry)
		item = xtreewidget.XTreeWidgetItem(self.listWidget, [self._displayValue(entry)])
		item.setData(1, Qt.UserRole, entry) # used when emitting selection
		item.setData(1, Qt.EditRole, text) # used for filtering text
		icon = self._getIcon(entry)
		if icon:
			item.setIcon(0, icon)
		self.listWidget.setFirstItemColumnSpanned(item, True) # meh
		return item

	def _displayValue(self, data):
		return data[self._columnName]

	def _getIcon(self, data):
		pass

	def _changedFilters(self, what, state):
		self.state[what] = state
		rows = self._applyFilters(self.props[self._what])
		self.refreshList(rows)
		self.setToolTip(pprint.pformat(self.state))

	def _searchTextChanged(self, text):
		self.state['searchText'] = text
		self.listWidget.filterItems(self.state['searchText'])
		self.setToolTip(pprint.pformat(self.state))

	def itemClicked(self, item):
		self.state['selected'] = item.data(1, Qt.UserRole)
		self.app.message_from_child(const.ITEM_CLICKED, {'what': self._what,
														 'value': item.data(1, Qt.UserRole)})


class ProjectList(ItemList):
	def __init__(self, parent, what, columnName):
		super(ProjectList, self).__init__(parent, what, columnName)
		self.state['qshotOnly'] = False

	def build(self):
		super(ProjectList, self).build()
		self.qshotOnlyCheckbox = QtGui.QCheckBox('Qshot %s Only' % self._what.capitalize())
		self.qshotOnlyCheckbox.setChecked(self.state['qshotOnly'])
		self.mainLayout.addWidget(self.qshotOnlyCheckbox)
		self.qshotOnlyCheckbox.clicked.connect(
			lambda x: self._changedFilters('qshotOnly', x))
		if 'ProjectList' in str(self):
			self.mainLayout.addWidget(qtw.Label(''))

	def _applyFilters(self, rows):
		rows = super(ProjectList, self)._applyFilters(rows)
		rows2 = []
		for row in rows:
			if self.state['qshotOnly'] and not row['_is_qshot']:
				continue
			rows2.append(row)
		return rows2


class ActivityList(ProjectList):
	def __init__(self, parent, what, columnName):
		super(ActivityList, self).__init__(parent, what, columnName)
		self.state['activeOnly'] = True
		self._rootItems = {}

	def build(self):
		super(ActivityList, self).build()
		self.activeOnlyCheckbox = QtGui.QCheckBox('HIde Finished')
		self.activeOnlyCheckbox.setChecked(self.state['activeOnly'])

		self.mainLayout.addWidget(self.activeOnlyCheckbox)
		self.activeOnlyCheckbox.clicked.connect(
			lambda x: self._changedFilters('activeOnly', x))

	def _applyFilters(self, rows):
		rows = super(ActivityList, self)._applyFilters(rows)
		rows2 = []
		for row in rows:
			if self.state['activeOnly'] and not row['_is_active']:
				continue
			rows2.append(row)
		return rows2

	def _getIcon(self, entry):
		qshot_enity_type = (entry['qs_entity_type'] or '').lower()
		if qshot_enity_type.lower()=='asset':
			asset_type = (entry['qs_asset_type'] or '').lower()
			if asset_type == 'char':
				return qicons.qshot.action_pose.QIcon
			elif asset_type=='set':
				return qtawesome.icon('ph.house', color='white', opacity=0.7)
			return qicons.shotgun.Asset.QIcon
		elif qshot_enity_type.lower()=='sequence':
			return qicons.shotgun.Shot.QIcon
		else:
			return qicons.shotgun.Task.QIcon

	def refreshList(self, rows):
		with BlockAppSignals():
			self.listWidget.clear()
			self._rootItems = {}
			for entry in rows:
				# Filter what rows will be displayed so that we hide inactive or
				# none-qshot items where applicable. This ought to be done inside
				# the listWidget, but I'm to lazy to figure out how
				self.addItem(entry)

	def addItem(self, entry):
		if entry['qs_entity_type'] and entry['qs_asset_type']:
			parent = self._getRootItem('qshot_asset')
		elif entry['qs_entity_type']:
			parent = self._getRootItem('qshot_shot')
		else:
			parent = self._getRootItem('qore_activity')

		text = self._displayValue(entry)
		item = xtreewidget.XTreeWidgetItem(parent, [self._displayValue(entry)])
		item.setData(1, Qt.UserRole, entry) # used when emitting selection
		item.setData(1, Qt.EditRole, text) # used for filtering text
		if entry['_is_added'] or not entry['_is_active']:
			item.setData(0, Qt.ForegroundRole, QtGui.QBrush(QtGui.QColor('grey'))) # used for filtering text
			item.setDisabled(True)
			item.setFlags(Qt.NoItemFlags)
		icon = self._getIcon(entry)
		if icon:
			item.setIcon(0, icon)
		self.listWidget.setFirstItemColumnSpanned(item, True) # meh
		return item

	def _getRootItem(self, what):
		rootItems = {
			'qshot_shot': 'Qshot Shot Tasks',
			'qshot_asset': 'Qshot Asset Tasks',
			'qore_activity': 'Qore Activities'
		}
		if what not in self._rootItems:
			item = xtreewidget.XTreeWidgetItem(self.listWidget, [rootItems[what]])
			self.listWidget.setFirstItemColumnSpanned(item, True) # meh
			self._rootItems[what] = item
			item.setExpanded(True)
		return self._rootItems[what]

	def itemClicked(self, item):
		if item.data(1, Qt.UserRole):
			super(ActivityList, self).itemClicked(item)



class TaskList(ItemList):
	def __init__(self, *args, **kwargs):
		super(TaskList, self).__init__(*args, **kwargs)
		self.state.update({
			'hideFinal': False,
			'activeTasksOnly': True,
			'userTasksOnly': False,
		})
		from qshot.icons2 import shotgun
		from qshot.config.tasks import get_all_statuses

		statuses = get_all_statuses()
		self._iconCache = {x.code: x.icon.QIcon for x in statuses}
		self._iconCache['default'] = shotgun.Task.QIcon

	def _buildWidgets(self):
		super(TaskList, self)._buildWidgets()
		self.hideFinalCheckBox = QtGui.QCheckBox('Hide Final')
		self.hideFinalCheckBox.setChecked(self.state['hideFinal'])

		self.activeOnlyCheckBox = QtGui.QCheckBox('Active tasks only')
		self.activeOnlyCheckBox.setChecked(self.state['activeTasksOnly'])

		self.userTasksCheckBox = QtGui.QCheckBox('My Tasks Only')
		#self.userTasksCheckBox.setChecked(self.state['userTasksOnly'])
		#self.userTasksCheckBox.setEnabled(False)
		self.userTasksCheckBox.hide()

	def _buildLayout(self):
		super(TaskList, self)._buildLayout()
		self.mainLayout.addWidget(self.activeOnlyCheckBox)
		self.mainLayout.addWidget(self.hideFinalCheckBox)
		self.mainLayout.addWidget(self.userTasksCheckBox)

	def _connectSignals(self):
		super(TaskList, self)._connectSignals()
		self.hideFinalCheckBox.clicked.connect(
			lambda x: self._changedFilters('hideFinal', x))
		self.activeOnlyCheckBox.clicked.connect(
			lambda x: self._changedFilters('activeTasksOnly', x))
		self.userTasksCheckBox.clicked.connect(
			lambda x: self._changedFilters('userTasksOnly', x))

	def _displayValue(self, task):
		if task['link_type']=='Asset':
			return task['asset']['code']
		else:
			return task['sequence']['code']

	def _getIcon(self, data):
		return self._iconCache.get(data['status'])\
			   or self._iconCache['default']

	def _applyFilters(self, rows):
		rows = super(TaskList, self)._applyFilters(rows)
		if self.state['hideFinal']:
			rows2 = []
			for row in rows:
				if row['status'] not in ('apr', 'wish', 'fin'):
					rows2.append(row)
			rows = rows2

		if self.state['activeTasksOnly']:
			rows2 = []
			for row in rows:
				if row['status'] not in ('wtg', 'apr', 'wish', 'fin'):
					rows2.append(row)
			rows = rows2

		if self.state['userTasksOnly']:
			raise NotImplementedError('userTasksOnly')
		self.hideFinalCheckBox.setEnabled(not self.state['activeTasksOnly'])
		return rows

