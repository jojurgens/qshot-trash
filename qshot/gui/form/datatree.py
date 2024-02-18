import qshot
import qshot.constants as c
from qshot.qsix import unicode
from qshot.lib import qdebug
from qshot import loggers#, Path as QPath
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt import qthelpers as qth
from qshot.qt.widgets import lineEdit
from qshot.qt.projexui.widgets.xtreewidget import xtreewidget
##from qshot.entities.taskwork.page import taskwork_columns as columns

if qshot.TYPE_CHECKING:
	from qshot import qgrid

if 0:#qshot.constants._nav.NOGO:
	# ToDo; A lot of overlap here:
	from qshot.gui.form.datatree import DataTreeWidget, DataListWIdget # type: ignore
	from qshot.gui.sidebar.sidebar_box_projex3 import XTreeFilterBox3, XTreeFilterWidget3 # type: ignore

_LOG = loggers.getLogger(__name__)
class DataTreeWidget(QtGui.QWidget):
	_taskgroups = {}

	def __init__(self, parent, app, config_page, *x, **xx):
		super(DataTreeWidget, self).__init__(parent)
		self._entity_type = config_page.page_type
		self._columns = self.gridColumns()

		self.setContentsMargins(0,0,0,0)
		lay = QtGui.QVBoxLayout(self)

		self.searchLine = lineEdit.ClearableLineEdit(self)
		self.searchLine.setPlaceholderText('Filter Items')

		widget = DataListWIdget(self, None, self._columns)
		isinstance(widget, xtreewidget.XTreeWidget)
		self.listWidget = widget

		self.searchLine.textChanged.connect(self._onTextChanged)
		lay.addWidget(self.searchLine)
		lay.addWidget(self.listWidget)

	def _onTextChanged(self, text):
		text = text.split(',')
		text = ', '.join(x.strip() for x in text)
		_LOG.nag('_onTextChanged > listWidget.filterItems')
		self.listWidget.filterItems(text, filterColumnsHack=[0])

	def loadPanel(self, parentPageData):
		data = parentPageData[0].copy()
		"""
		if data['entity_type'] == 'TaskWork':
			data['task'] = '{id}: {code} (projectname)'.format(**data['task'])
			if data['asset.code']:
				data['entity'] = 'Asset: %s/%s' % (data['asset.code'], data['asset.id'])
			elif data['sequence.code']:
				data['entity'] = 'Seq: %s/%s' % (data['sequence.code'], data['sequence.id'])
			else:
				data['entity'] = ''
			taskgroup = self.taskgroup(data['task.taskgroup_id'])
			if taskgroup:
				data['task.taskgroup.project'] = taskgroup['projectname']
			else:
				data['task.taskgroup.project'] = ''
			"""
		self.listWidget.load(data)

	def taskgroup(self, id):
		if not self._taskgroups:
			taskgroups  = qshot.api.execute_query('SELECT id, projectname FROM TaskGroup')
			self._taskgroups = {tg['id']: tg for tg in taskgroups}
		return self._taskgroups.get(id)

	def clear(self):
		self.listWidget.clear()

	def gridColumns(self):
		from qshot.gui.pages import get_page_module
		module = get_page_module(self._entity_type.lower(), 'NO_PROJECT', 'columns')
		return module.ColumnConfig(project=None, gridConfig=None) # type: qgrid.ColumnConfig | qgrid.ColumnConfig2 | qgrid.ColumnConfig3 # type: ignore

	clearForm = clear
_SHOW_CODE_COLUMN = False # qshot.DEBUGMODE
_VALUE_COLUMN = 2 if _SHOW_CODE_COLUMN else 1

class DataListWIdget(xtreewidget.XTreeWidget):
	def __init__(self, parent, APPX, gridColumns):
		super(DataListWIdget, self).__init__(parent)
		if _SHOW_CODE_COLUMN:
			headerItem = QtGui.QTreeWidgetItem(['Name', 'Code', 'Value'])
		else:
			headerItem = QtGui.QTreeWidgetItem(['Property','Value'])
		self.setHeaderItem(headerItem)

		self.setMouseTracking(True)
		if _SHOW_CODE_COLUMN:
			self.setColumnEditingEnabled(0, True)
			self.setColumnEditingEnabled(1, True)
			self.setColumnEditingEnabled(2, True)
			self.setFilteredColumns([0, 1, 2])
		else:
			self.setColumnEditingEnabled(1, True)
			self.setFilteredColumns([0, 1])

		self.setHoverMode(xtreewidget.XTreeWidget.HoverMode.HoverRows)
		self.setHoverBackground(QtGui.QBrush(QtGui.QColor('darkgreen')))
		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
		self.setShowGrid(True)
		self.setColumnWidth(0, 135)
		self.setMouseTracking(True)
		self._defaultItemHeight = 23

		#self.setContextMenuPolicy(Qt.CustomContextMenu)
		#self.customContextMenuRequested.connect(self.contextMenu)
		#self._contextMenu = JobContextMenu(self)
		#self._contextMenu.copySelection.connect(self.copySelection)

		self.gridColumns = gridColumns


	def load(self, data):
		if isinstance(data, (tuple, list)):
			data = data[0]
		self.clear()
		groups = {}
		nameColumn = 'code' if _SHOW_CODE_COLUMN else 'nicename'
		columnsByLabel = {col[nameColumn]: col for col in self.gridColumns.columns}
		columns = self.gridColumns.columns[:]

		if data['entity_type'] == 'TaskWork':
			for i, debugCol in enumerate([
					'project.code',
					'task.project',

					'taskgroup.category_number',
					'task.category_number',

					'taskgroup.id',
					'task.taskgroup_id',

					'taskgroup.code2',
					'task.taskgroup.code2',

					#'task.taskgroup_id',
					#'task.taskgroup.project',
					#'taskgroup.id',
					#'taskgroup.label',
					#'taskgroup.project',
					#'taskgroup.project_id',
					#'taskgroup_name',
					#'task.usernames',
				]):
				columns.insert(i, {
					'code': debugCol,
					'columnGroup': '_DEBUG',
					'datatype': 'str',
					'private': False,
					'nicename': debugCol#.replace('.', ' ').replace('_', ' ').replace('taskgroup', 'tg').capitalize(),
				})

		for col in columns:
			code, name, private, columnGroup = (
				col['code'],
				col['nicename'],
				col['private'],
				(col.get('treeGroup') or col.get('columnGroup')),
			)
			#if private:
			#	continue
			if columnGroup:
				if columnGroup in groups:
					parentItem = groups[columnGroup]
				else:
					parentItem = QtGui.QTreeWidgetItem(self)
					parentItem.setText(0, columnGroup)
					#if columnGroup in ('Auditing', 'Debug'):

					# Hard coded folding - gonna make it dynamic and nice, promise
					if columnGroup in ('_DEBUG', 'Task') and data['entity_type'] == 'TaskWork':
						#parentItem.setText(_VALUE_COLUMN, data['project.name'] or '')
						parentItem.setExpanded(True)
					elif columnGroup=='Project':
						parentItem.setText(
							_VALUE_COLUMN, data.get('project.name', data.get('projectname')) or ''
						)
					elif columnGroup == 'Activity':
						qshot._MEGA_TW_REFACTOR
						parentItem.setText(
							_VALUE_COLUMN, '%s %s: %s (%s)' % (
								data['taskgroup'].category_number,
								data['taskgroup'].category,
								data['taskgroup'].label,
								data['taskgroup'].number,
							)
						)
					elif columnGroup in ('Asset', 'Sequence', 'Task'):
						try:
							parentItem.setText(_VALUE_COLUMN, data[columnGroup.lower()+'.code'] or '')
						except:
							parentItem.setText(_VALUE_COLUMN, "data[columnGroup.lower()+'.code']")

					elif columnGroup == 'Auditing':
						parentItem.setText(
							_VALUE_COLUMN, 'Last update: {updated_by_str}, {updated_at}'.format(**data)
						)
					#parentItem.setExpanded(True) # expand all for now
					if columnGroup in columnsByLabel:
						# Column with same name as group exists. Show it as value on group item
						code = columnsByLabel[columnGroup]['code']
						parentItem.setText(1, unicode(data[code]))
					groups[columnGroup] = parentItem
			else:
				parentItem = self

			name = name.replace('\n', ' ')
			if name==columnGroup:
				continue
			if columnGroup:
				name = name.replace(columnGroup, '').strip()

			item = QtGui.QTreeWidgetItem(parentItem)
			item.setText(0, name)
			if _SHOW_CODE_COLUMN:
				item.setText(1, code)
				valueColumn = 2
			else:
				valueColumn = 1

			value = qdebug.dot_dict(code, data, '?')
			item.setText(_VALUE_COLUMN, unicode(value))

			if data['entity_type'] == 'TaskWork':
				pairs = (
					('task.taskgroup_id',         'taskgroup.id',         'yellow'),
					('taskgroup.category_number', 'task.category_number', 'pink'),
					('project.id',                'taskgroup.project_id', 'orange'),
					('taskgroup.code2',           'task.taskgroup.code2', 'lightgreen')
				)
				if not qshot._MEGA_TW_REFACTOR:
					for first, second, color in pairs:
						try:
							if code in first and data[first] != data[second]:
								item.setForeground(1, QtGui.QColor(color))
								item.setForeground(2, QtGui.QColor(color))
						except:
							pass
				else:
					for first, second, color in pairs:
						first_value = qdebug.dot_dict(first, data)
						second_value = qdebug.dot_dict(second, data)
						if code in first and first_value != second_value:
							item.setForeground(1, QtGui.QColor(color))
							item.setForeground(2, QtGui.QColor(color))

##		#for i, (label, values) in enumerate(data):
##		for label in sorted(data[0].keys()):
##			values = data[0][label]
##			if label=='_HASH':
##				continue
##			if isinstance(values, list):
##				topItem = QtGui.QTreeWidgetItem(self)
##				topItem.setText(0, label)
##				self.setFirstItemColumnSpanned(topItem, True)
##				for subLabel, subValue in values:
##					item = QtGui.QTreeWidgetItem(topItem)
##					item.setText(0, subLabel)
##					item.setText(1, str(subValue))
##			else:
##				item = QtGui.QTreeWidgetItem(self)
##				item.setText(0, label)
##				item.setText(1, str(values))

	def copySelection(self):
		data = [it.data(1, Qt.EditRole) for it in self.selectedItems()]
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText('\n'.join(data))

	def contextMenu(self, position):
		globalPosition = self.viewport().mapToGlobal(position)
		self._contextMenu.exec_(globalPosition)