import warnings
import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.color import Color2

import qshot.icons2 as qicons
from qshot.qt.projexui.xtreewidget import XTreeWidget, XTreeWidgetItem
from qshot.qt.widgets.lineEdit import ClearableLineEdit
import qshot.qt.qtwidgets2 as qtw

class ColumnListWidget(XTreeWidget):
	changedSelection = QtCore.Signal(list)
	excludeColumns = {
	    'default': ['version_latest'],
	    'Note': ['project_entity','Auth/Date',
	             'project_entity', 'summary'],
	    'Version': ['_html_summary_dates','_html_summary_frames',
	                'path_root', 'path_base', 'path_fullres', 'path_2']
	    }
	forceColumns = {
	    'default': ['code','id'],
	    'Note': ['linked_entity_type',
	             'link_code',
	             'author',
	             'created_at',
	             'step',
	             'type',
	             'subject',
	             'content',
	             'closed'],
	    'Task': ['step',
	             'usernames',
	             'status',
	             'bid_days',
	             'worked',
	             'days_adjust',
	             'remaining',
	             'projectname',
	             'link_type'],
	    'Shot': ['cut_duration']
	    }

	def __init__(self, parent, view, entity_type):
		super(ColumnListWidget, self).__init__(parent)
		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
		self.header().hide()
		self.items = []
		widget = self
		self._root = self

		columnList = view.columns()
		visibleColumns = [x.code for x in view.columns().getVisible()]
		force = self.forceColumns.get(entity_type, []) + self.forceColumns['default']
		exclude = self.excludeColumns.get(entity_type, []) + self.excludeColumns['default']

		columnGroups = {}
		gridColumns = view.columns().getColumns(hidden=True)
		for required in ('id', 'code'):
			# ensure code column goes first, then id
			reqColumn = [i for i, x in enumerate(gridColumns) if x.code==required]
			reqColumn = gridColumns.pop(reqColumn[0])
			gridColumns.insert(0, reqColumn)

		for i, c in enumerate(gridColumns):
			code = c.code
			if any([
			    c.datatype in ('thumbnail', 'filmstrip'),
			    code in (' ', 'version_latest', 'Summary',
			             'Project/Entity', 'Auth/Date', 'edit_summary'),
			    (code.endswith('_in_tc') or code.endswith('_out_tc')),
			    c.private,
			    code in exclude,
			    (c.columnGroup=='Auditing'
			     and code not in ('created_at', 'updated_at', 'created_by_str', 'updated_by_str')),
			   '_html_summary_' in code]):
				continue

			if c.columnGroup and c.columnGroup!='Main':
				if c.columnGroup not in columnGroups:
					columnGroups[c.columnGroup] =  XTreeWidgetItem(self, [c.columnGroup])
				parent = columnGroups[c.columnGroup]
			else:
				parent = self

			item = XTreeWidgetItem(parent, [c.nicename])

			# Setting ColumnConfig instances as XListWidgetItem's data causes
			# instant crashing in Maya, so use dict only
			columnData = c.__dict__.copy()
			columnData.pop('gridConfig')
			item._DATA = columnData
			self.items.append([item, columnData])

			if code in visibleColumns or code in force:
				item.setSelected(True)

		self.changedSelection.emit(self.selectedData())
		self.expandToDepth(3)

	def selectionChanged(self, *selection):
		self.changedSelection.emit(self.selectedData())

	def selectedData(self):
		return [x._DATA for x in self.selectedItems() if hasattr(x, '_DATA')]


class ColumnsDialog(QtGui.QDialog):
	goForItBaby = QtCore.Signal(bool, list)
	changedSelection = QtCore.Signal(bool, list)

	def __init__(self, parent, entity_type, selectedOnly=False, deleteLater=False):
		super(ColumnsDialog, self).__init__(parent)
		self.build(entity_type, selectedOnly)
		self._deleteLater = deleteLater

	def build(self, entity_type, selectedOnly):
		self.setWindowTitle("Select Columns")
		self.setWindowIcon(qicons.icons.very_happy.QIcon)
		self.resize(900, 700)
		with qtw.HBoxLayout(self) as mainLayout:
			with qtw.Widget(self) as widget:
				widget.setFixedWidth(250)
				with qtw.VBoxLayout(widget) as lay:
					self.setLayout(lay)

					self.searchLine = ClearableLineEdit(self)
					self.searchLine.setPlaceholderText('Filter Items')
					self.searchLine.textChanged.connect(self._onTextChanged)
					lay.addWidget(self.searchLine)

					self.listWidget = ColumnListWidget(self, self.parent(), entity_type)
					self.listWidget.changedSelection.connect(self._emitChangedSelection)
					lay.addWidget(self.listWidget)

			with qtw.VBoxLayout(self) as lay2:
				self.preview = qtw.TextBrowser(self,
				                               styleSheet='font: 9pt "courier";',
				                               wordWrapMode = QtGui.QTextOption.NoWrap)

				with qtw.HBoxLayout() as bottomLay:
					bottomLay.addItem(QtGui.QSpacerItem(
						    1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Fixed))
					with qtw.VBoxLayout():

						lab = qtw.Label(self, 'Use Grid Rows')
						self.allRows = qtw.RadioButton(self, text='All',
							                           clicked = lambda x: self._emitChangedSelection())
						self.selectedRows = qtw.RadioButton(self, text='Selected',
							                                clicked = lambda x: self._emitChangedSelection())
						buttonGroup = QtGui.QButtonGroup(self)
						buttonGroup.addButton(self.selectedRows)
						buttonGroup.addButton(self.allRows)
						if selectedOnly:
							self.selectedRows.setChecked(True)
						else:
							self.allRows.setChecked(True) # damnit

					bottomLay.addItem(QtGui.QSpacerItem(
						    40, 1, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Fixed))

					with qtw.VBoxLayout():
						self.saveCsv   = qtw.RadioButton(self, text='Save as CSV')
						self.saveExcel = qtw.RadioButton(self, text='Save as Excel')
						self.copyData  = qtw.RadioButton(self, text='Copy to clipboard')
						buttonGroup = QtGui.QButtonGroup(self)
						[buttonGroup.addButton(b) for b in (self.saveCsv, self.saveExcel, self.copyData)]

					self.buttonBox = qtw.DialogButtonBox(self,
					                                     maximumHeight = 80,
					                                     orientation = Qt.Vertical,
					                                     accepted = self.accept,
					                                     rejected = self.close)
				lay2.addItem(QtGui.QSpacerItem(1, 1,
			                                   QtGui.QSizePolicy.Expanding,
			                                   QtGui.QSizePolicy.Fixed))
	def _emitChangedSelection(self, *x):
		self.changedSelection.emit(self.selectedRows.isChecked(),
		                           self.listWidget.selectedData())

	def _onTextChanged(self, text):
		text = text.split(',')
		text = ', '.join(x.strip() for x in text)
		self.listWidget.filterItems(text)

	def accept(self):
		items = self.listWidget.selectedData()
		self.goForItBaby.emit(self.selectedRows.isChecked(), items)
		QtGui.QMessageBox.information(self, 'Yep yep yep',
		                              'Copied data to clipboard',
		                              QtGui.QMessageBox.Ok)
		self.close()

	def close(self):
		if self._deleteLater:
			super(ColumnsDialog, self).close()
			self.deleteLater()
		else:
			super(ColumnsDialog, self).close()

def exportGridData(grid, copyColumns=None, visibleOnly=True, selectedOnly=False,
                 setClipboard=True, selectColumns=True, deleteLater=True):
	view = grid.viewManager.gridView

	columnList = view.columns()
	if visibleOnly:
		columnConfigs = columnList.getVisible()
	else:
		columnConfigs = columnList.getColumns(hidden=True)

	selectedRows = [x.sourcedata for x in view.getSelected()]
	allRows = grid.sourceData()

	if selectColumns and not copyColumns:
		dialog = ColumnsDialog(grid.VIEW, allRows[0]['entity_type'],
		                       selectedOnly, deleteLater)

		def callback(selectedOnly, columns):
			# refactor mess
			data = selectedRows if selectedOnly else allRows
			doCopy(columns, data, setClipboard=True)

			import qshot.apps.export_data.export_tasks.writers as writers
			xdata = doCopy(columns, data, encode=False)
			xcolumns =  [(c['code'], c['nicename']) for c in columns]
			#xcolumns.insert(0, ('code', 'name'))
			xcolumnscodesfuck = [c[0] for c in xcolumns]
			xdicts = [dict(zip(xcolumnscodesfuck, row)) for row in xdata]
			excelwrite = writers.ExcelWriter(data[0].get('projectname', 'unknown_project'),
			                                 data[0]['entity_type'],
			                                 xcolumns, xdicts)
			boffen = excelwrite.save('C:/qvisten_pipeline/qshot_dump', 'fukybanana', True)
			import os
			os.startfile(boffen)

		dialog.goForItBaby.connect(callback)

		def showPreview(selectedOnly, columns):
			data = selectedRows if selectedOnly else allRows
			text = doCopy(columns, data, setClipboard=False)
			dialog.preview.setPlainText(text)

		dialog.changedSelection.connect(lambda *x: showPreview(*x))
		showPreview(selectedOnly, dialog.listWidget.selectedData())
		dialog.setModal(True)
		dialog.show()
		return dialog

def doCopy(columns, sourceData, setClipboard=True, encode=True):
	headers, taskHeaders, rows = [], [], []

	for c in columns:
		if c['code'].startswith('task:'):
			for taskCol in ('id', 'step', 'usernames', 'status', 'bid_days',
			                'worked', 'days_adjust', 'remaining'):
				taskHeaders.append('%s/%s' % (c['step'], taskCol))
		else:
			headers.append(c['nicename'])
	headers.extend(taskHeaders)

	for row in sourceData:
		data, taskData = [], []
		for colConfig in columns:
			code = colConfig['code']
			if code.startswith('task:'):
				step = colConfig['step']
				task = [t for t in row[qshot.RELX+'tasks']]
				if task:
					task = task[0]
					for taskCol in ('id', 'step', 'usernames', 'status', 'bid_days',
					                'worked', 'days_adjust', 'remaining'):
						value = _toText(task[taskCol])
						taskData.append(value)
			elif code not in row:
				value = ''
			else:
				value = row[code]

			#if encode:
			value = _toText(value)
			data.append(value)

		data.extend(taskData)
		rows.append(data)

	if encode:
		text = ['\t'.join(headers)]
		text.extend(['\t'.join(row) for row in rows])
		text = '\n'.join(text)

		if setClipboard:
			clipboard = QtGui.QApplication.clipboard()
			clipboard.setText(text)
		return text
	else:
		return rows

_QUOTES = False
_DIGITS = list('0123456789.')
def _toText(value, quotes=_QUOTES):

	if value is None:
		value = ''
	elif value is True:
		value = 'yes'
	elif value is False:
		value = 'no'

	elif isinstance(value, (list, tuple)) and value and isinstance(value[0], dict):
		try:
			value = '%s' % ','.join([x['code'] for x in value])
		except:
			value = 'Error'

	elif isinstance(value, basestring):
		if all([x in _DIGITS for x in list(value.strip())]):
			value = str(value)
		else:
			try:
				value = u'%s' % value
			except:
				from qshot.lib.helpers import unicode_hack
				value = u'DECODE ERROR %s' % unicode_hack(value)
	elif isinstance(value, (long, int)):
		value = str(value)
	elif isinstance(value, float):
		value = str(round(value, 3))
	elif value:
		value = '"%s"' % value
	else:
		value = ''

	if isinstance(value, basestring):# and '\n' not in value and '\t' not in value and '\r' not in value:
		fucky = ' - '
		value = value.replace('\n', fucky).replace('\r', fucky).replace('\t', fucky)
		return u'"%s"' if quotes else value
	else:
		return value