from qshot.qsix import basestring

import qshot
from qshot.qt import QtGui, QtCore, Qt, BlockAppSignals
import qshot.qt.qtwidgets2 as qtw
import qshot.qt.qthelpers as qth
from qshot.qt.projexui.widgets import xtreewidget
from qshot.qt.widgets import lineEdit
from qshot import icons2 as qicons
from qshot.gui.widgets.projectmenu import ProjectMenuButton

if qshot.TYPE_CHECKING:
	from qshot.qt import QtGui
	from .create_activity_panel import CreateActivityApp
	from qshot.qt.projexui.widgets.xtreewidget.xtreewidgetitem import XTreeWidgetItem
	from ...datatypes import TaskGroupDefault, TaskGroupDefaultCategory

SHOW_DEBUG_LABEL = 'dev' in __file__.lower()

try:
	from ...config import constants as const
	from ..activity_panel import listwidgets as actvpanel_listwidgets
except:
	# This error usually occurs when running app directly, rather than from QClock
	from qshot.apps.qclock.config import constants as const # type: ignore
	import qshot.apps.qclock.gui.activity_panel.listwidgets as actvpanel_listwidgets # type: ignore


class CategoryList(actvpanel_listwidgets.ItemList):
	_columns = ['Name']

	def __init__(self, *args, **kwargs):
		super(CategoryList, self).__init__(*args, **kwargs)
		self._rootItems = {}

	def addItem(self, entry):
		# type: (TaskGroupDefaultCategory) -> xtreewidget.XTreeWidgetItem
		projectType = '%s - %s' % (entry.category_number, entry.category_label)
		if projectType not in self._rootItems:
			item = xtreewidget.XTreeWidgetItem(self.listWidget, [projectType])
			item.setData(0, Qt.UserRole, entry)
			item.setData(1, Qt.EditRole, projectType)
			self._rootItems[projectType] = item

		if entry.category_number==46:
			item.setData(0, Qt.ForegroundRole, QtGui.QBrush(QtGui.QColor('yellow')))
		return item

	def refreshList(self, rows):
		# type: (list[TaskGroupDefaultCategory]) -> None
		self._rootItems = {}
		super(CategoryList, self).refreshList(rows)

	def _displayValue(self, data):
		# type: (TaskGroupDefaultCategory) -> str
		return data.pp_name # type: ignore

	def _getIcon(self, data):
		# type: (TaskGroupDefaultCategory) -> QtGui.QIcon | None
		return super(CategoryList, self)._getIcon(data, 'pp_icon') # type: ignore


class TaskGroupDefaultList(CategoryList):
	_singleSelect = False
	_checkBoxConfigs = [
		('hidden', 'Show Hidden')
	]

	def __init__(self, parent, what, columnName, guiState):
		super(TaskGroupDefaultList, self).__init__(parent, what, columnName, guiState)
		self._rootItems = {}

	def _applyFilters(self, rows, callback=None):
		# type: (list[TaskGroupDefault], callable) -> list[TaskGroupDefault]
		rows2 = []
		for row in rows:
			if not self.guiState['hidden'] and row.hidden:
				continue
			else:
				rows2.append(row)
		if callback:
			callback(rows2)
		return rows2

	def addItem(self, entry):
		# type: (TaskGroupDefault) -> XTreeWidgetItem
		parent = self.listWidget

		text = self._displayValue(entry)
		item = xtreewidget.XTreeWidgetItem(parent, [text])
		item.setData(0, Qt.UserRole, entry) # used when emitting selection
		item.setData(1, Qt.EditRole, text) # used for filtering text
		if entry.hidden:
			item.setData(0, Qt.ForegroundRole, QtGui.QBrush(QtGui.QColor('grey')))
		self.listWidget.setFirstItemColumnSpanned(item, True) # meh
		return item

	def clear(self):
		super(TaskGroupDefaultList, self).clear()
		self._rootItems = {}

	def _getRootItem(self, what):
		qshot.RAISE_HELL('heheh')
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

	def _displayValue(self, data):
		# type: (TaskGroupDefault) -> str
		return '%s - %s' % (data.number, data.label)

	def _getIcon(self, data):
		qshot.RAISE_HELL('my pet banana')
		return actvpanel_listwidgets.ItemList._getIcon(self, data, 'tgrp_icon')
