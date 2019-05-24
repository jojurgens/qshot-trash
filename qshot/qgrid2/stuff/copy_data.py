import warnings
import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.color import Color2

import qshot.icons2 as qicons
from qshot.qt.projexui.xtreewidget import XTreeWidget, XTreeWidgetItem
from qshot.qt.widgets.lineEdit import ClearableLineEdit
import qshot.qt.qtwidgets2 as qtw

COLUMN_SETTINGS = {
	'excludeColumns': {
	    'default': ['version_latest'],
	    'Note': ['project_entity','Auth/Date',
	             'project_entity', 'summary'],
	    'Version': ['_html_summary_dates','_html_summary_frames',
	                'path_root', 'path_base', 'path_fullres', 'path_2']
	    },
	'forceColumns': {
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
	 }

class ColumnListWidget(XTreeWidget):
	changedSelection = QtCore.Signal(list)

	def __init__(self, parent):
		super(ColumnListWidget, self).__init__(parent)
		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
		self.header().hide()
		self.items = []
		widget = self
		self._root = self

	def populate(self, columns):
		self.clear()
		self.items = []
		columnGroups = {}

		for i, c in enumerate(columns):
			columnGroup = c.get('columnGroup')
			if columnGroup and columnGroup != 'Main':
				if columnGroup not in columnGroups:
					columnGroups[columnGroup] =  XTreeWidgetItem(self, [columnGroup])
				parent = columnGroups[columnGroup]
			else:
				parent = self

			item = XTreeWidgetItem(parent, [c['name']])
			item._DATA = c
			self.items.append([item, c])

			if c.get('select', True):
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

	def __init__(self, parent, deleteLater=False):
		super(ColumnsDialog, self).__init__(parent)
		self._deleteLater = deleteLater

	def build(self, columns, selectedOnly=True):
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

					self.listWidget = ColumnListWidget(self)
					self.listWidget.populate(columns)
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

def getColumns(view, visibleOnly=True, exclude=None):
	exclude = exclude or []
	columnConfigs = view.columns().getColumns(hidden=visibleOnly is not True)
	columnCodes = [c.code for c in view.columns().getColumns(hidden=False)]
	codeRow, nameRow = [{'code': 'code', 'name': 'Code'},
	                    {'code': 'name', 'name': 'Name'}]
	if 'code' in columnCodes and 'name' in columnCodes:
		columns = [nameRow, codeRow]
	elif 'code' in columnCodes:
		columns = [codeRow]
	elif 'name' in columnCodes:
		columns = [nameRow]
	if 'id' in columnCodes:
		columns = [{'code': 'id', 'name': 'Id'}]
	taskColumns = []

	for c in columnConfigs:
		code = c.code
		if code.startswith('task:'):  # qshot specific
			taskColumns.append({'code': code,
			                    'name': c.nicename,
			                    'export': False,
			                    'columnGroup': 'Tasks',
			                    'select': True,
			                    'showInGuiList': True,
			                    'children': [] })

			for task_attr in ('id', 'step', 'usernames', 'status', 'bid_days',
			                  'worked', 'days_adjust', 'remaining'):
				taskColCode = '%s/%s' % (c.step, task_attr)
				taskColumns[-1]['children'].append({
				                             'code': taskColCode, 'name': taskColCode,
				                             'showInGuiList': False,
				                             'task_code': task_attr,
				                             'step': c.step
				})

		elif not any([ # qshot specific
		    c.datatype in ('thumbnail', 'filmstrip'),
		    code in (' ', 'code', 'name', 'id',
		             'version_latest', 'Summary',
		             'Project/Entity', 'Auth/Date',
		             'edit_summary'),
		    code.startswith('Version>', ),
		    (code.endswith('_in_tc') or code.endswith('_out_tc')),
		    c.private,
		    code in exclude,
		    (c.columnGroup=='Auditing'
		     and code not in ('created_at', 'updated_at', 'created_by_str', 'updated_by_str')),
		   '_html_summary_' in code]):
			columns.append({'code': code, 'name': c.nicename})
			if c.columnGroup:
				columns[-1]['columnGroup'] = c.columnGroup
	columns.extend(taskColumns)
	return columns


def exportGridData(grid, copyColumns=None, visibleOnly=True, selectedOnly=False,
                 setClipboard=True, selectColumns=True, deleteLater=True):
	view = grid.viewManager.gridView
	columnEntries = getColumns(view)
	selectedRows = [x.sourcedata for x in view.getSelected()]
	allRows = grid.sourceData()

	if selectColumns and not copyColumns:
		dialog = ColumnsDialog(grid.VIEW)
		dialog.build(columnEntries, selectedOnly=selectedOnly)

		def callback(selectedOnly, columnEntries):
			# refactor mess
			sourceData = selectedRows if selectedOnly else allRows
			headers, data = doCopy(columnEntries, sourceData, encode=False)

			import qshot.apps.export_data.export_tasks.writers as writers
			#xdata = doCopy(columnEntries, data, encode=False)
			#xcolumns =  [(c['code'], c['nicename']) for c in columnEntries]
			##xcolumns.insert(0, ('code', 'name'))
			#xcolumnscodesfuck = [c[0] for c in xcolumns]
			#xdicts = [dict(zip(xcolumnscodesfuck, row)) for row in xdata]
			excelwrite = writers.ExcelWriter(sourceData[0].get('projectname', 'unknown_project'),
			                                 sourceData[0]['entity_type'],
			                                 headers, data)
			boffen = excelwrite.save('C:/qvisten_pipeline/qshot_dump', 'fukybanana', True)
			import os
			os.startfile(boffen)

		dialog.goForItBaby.connect(callback)

		def showPreview(selectedOnly, columnEntries):
			data = selectedRows if selectedOnly else allRows
			text = doCopy(columnEntries, data, setClipboard=False)
			dialog.preview.setPlainText(text)

		dialog.changedSelection.connect(lambda *x: showPreview(*x))
		showPreview(selectedOnly, dialog.listWidget.selectedData())
		dialog.setModal(True)
		dialog.show()
		return dialog

def doCopy(columnEntries, sourceData, setClipboard=qshot.DEV, encode=True):
	headers, taskHeaders, rows = [], [], []

	for colConfig in columnEntries:
		if colConfig.get('children'):
			for child in colConfig['children']:
				taskHeaders.append(child['name'])
				#for taskCol in ('id', 'step', 'usernames', 'status', 'bid_days',
				#                'worked', 'days_adjust', 'remaining'):
				#				taskHeaders.append('%s/%s' % (c['step'], taskCol))
				#
				#step = child['step']
				#task = [t for t in row[qshot.RELX+'tasks']]
				#if task:
				#	task = task[0]
				#	for taskCol in ('id', 'step', 'usernames', 'status', 'bid_days',
				#                    'worked', 'days_adjust', 'remaining'):
				#		value = _toText(task[taskCol])
				#		taskData.append(value)

		#if c['code'].startswith('task:'):
		#	for taskCol in ('id', 'step', 'usernames', 'status', 'bid_days',
		#	                'worked', 'days_adjust', 'remaining'):
		#		taskHeaders.append('%s/%s' % (c['step'], taskCol))
		#else:
		else:
			headers.append(colConfig['name'])
	headers.extend(taskHeaders)

	for row in sourceData:
		data, taskData = [], []
		for colConfig in columnEntries:
			code = colConfig['code']
			if colConfig.get('children'):
				for child in colConfig['children']:
					step = child['step']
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

	if encode or setClipboard:
		text = ['\t'.join(headers)]
		text.extend(['\t'.join(row) for row in rows])
		text = '\n'.join(text)

	if setClipboard:
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(text)

	if encode:
		return text
	else:
		return headers, rows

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