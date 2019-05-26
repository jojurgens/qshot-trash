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
	goForItBaby = QtCore.Signal(str, bool, list)
	changedSelection = QtCore.Signal(bool, list)

	def __init__(self, parent, deleteLater=False):
		super(ColumnsDialog, self).__init__(parent)
		self._deleteLater = deleteLater

	def build(self, columns, selectedOnly=True):
		self.setWindowTitle("Select Columns")
		self.setWindowIcon(qicons.icons.very_happy.QIcon)
		self.resize(900, 700)
		with qtw.HBoxLayout(self) as mainLayout:
			#lab = qtw.Label(self, 'This is broken, will be fixed next weeek. Sorry',
			#                styleSheet='color:yellow; font-size:16px')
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

				self.hideColumnsWarning = qtw.Label(self, 'Showing a limited amount of rows/columns',
				                                    styleSheet='color:yellow')

				with qtw.HBoxLayout() as bottomLay:
					with qtw.HBoxLayout():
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
						    1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Fixed))

					with qtw.HBoxLayout():
						qtw.PushButton(' Copy ',
						               clicked=lambda: self.save('clipboard'),
						               icon=qicons.actions.paste.QIcon)
						qtw.PushButton(' Save as CSV ',
						               clicked=lambda: self.save('csv'),
						               icon=qicons.filetypes.csv.QIcon)
						qtw.PushButton(' Save as Excel ',
						               enabled=True,
						               clicked=lambda: self.save('excel'),
						               icon=qicons.filetypes.excel.QIcon)
				lay2.addItem(QtGui.QSpacerItem(1, 1,
			                                   QtGui.QSizePolicy.Expanding,
			                                   QtGui.QSizePolicy.Fixed))
	def _emitChangedSelection(self, *x):
		columns = sorted(self.listWidget.selectedData(), key=lambda x: x['order'])
		self.changedSelection.emit(self.selectedRows.isChecked(),
		                           self.listWidget.selectedData())

	def _onTextChanged(self, text):
		text = text.split(',')
		text = ', '.join(x.strip() for x in text)
		self.listWidget.filterItems(text)

	def save(self, saveFormat):
		items = self.listWidget.selectedData()
		self.goForItBaby.emit(saveFormat, self.selectedRows.isChecked(), items)
		QtGui.QMessageBox.information(self, 'Yep yep yep',
		                              'Copied data to clipboard',
		                              QtGui.QMessageBox.Ok)
		#self.close()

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
		columns.append({'code': 'id', 'name': 'Id'})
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
			                    'tasks': [] })

			for task_attr in ('id', 'step', 'usernames', 'status', 'bid_days',
			                  'worked', 'days_adjust', 'remaining'):
				taskColCode = '%s/%s' % (c.step, task_attr)
				taskColumns[-1]['tasks'].append({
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
	for i, c in enumerate(columns):
		c['name'] = c['name'].strip().replace('\n', ' ')
		c['order'] = i

	return columns


def exportGridData(grid, copyColumns=None, visibleOnly=True, selectedOnly=False,
                 setClipboard=True, selectColumns=True, deleteLater=True):
	view = grid.viewManager.gridView
	columnEntries = getColumns(view)
	selectedRows = [x.sourcedata for x in view.getSelected()]
	allRows = grid.sourceData()

	def saveCallback(saveFormat, selectedOnly, columnEntries):
		sourceData = selectedRows if selectedOnly else allRows
		save(allRows[0].get('projectname', 'unknown_project'),
	         allRows[0]['entity_type'],
	         saveFormat, selectedOnly, columnEntries,
	         sourceData)

	def showPreview(selectedOnly, columnEntries):
		sourceData = selectedRows if selectedOnly else allRows
		text = doCopy(columnEntries, sourceData, limitColumns=15, limitRows=100)
		dialog.preview.setPlainText(text)
		dialog.hideColumnsWarning.setVisible(len(columnEntries)>15 or len(sourceData)>100)

	if selectColumns and not copyColumns:
		dialog = ColumnsDialog(grid.VIEW)
		dialog.build(columnEntries, selectedOnly=selectedOnly)
		dialog.goForItBaby.connect(saveCallback)

		dialog.changedSelection.connect(lambda *x: showPreview(*x))
		showPreview(selectedOnly, dialog.listWidget.selectedData())
		dialog.setModal(True)
		dialog.show()
		return dialog


def save(projectname, entity_type, saveFormat, selectedOnly, columnEntries, sourceData):
	if saveFormat=='clipboard':
		text = doCopy(columnEntries, sourceData, encode=True)
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(text)
	else:
		import qshot.apps.export_data.export_tasks.writers as writers

		if saveFormat=='excel':
			headers, data = doCopy(columnEntries, sourceData, encode=False)
			headerCodes = [x[0] for x in headers]

			dictlist = [dict(zip(headerCodes, row)) for row in data]
			write = writers.ExcelWriter(projectname, entity_type,
			                            headers, dictlist)
			boffen = write.save('C:/qvisten_pipeline/qshot_dump', 'fukybanana', True)
			#boffen = write.save('C:/qvisten_pipeline/qshot_dump', 'fukybanana', True)
			#qshot.Path(boffen).selectfile()
		else:
			text = doCopy(columnEntries, sourceData, encode=True)
			write = writers.CsvWriter(projectname, entity_type, None, None)
			boffen = write.write_text(text, 'C:/qvisten_pipeline/qshot_dump', 'fukybanana', True)
		qshot.Path(boffen).selectfile()


def doCopy(columnEntries, sourceData, encode=True, limitRows=0, limitColumns=0):
	headers, taskHeaders, rows = [], [], []

	for colConfig in columnEntries:
		if colConfig.get('tasks'):
			for taskCol in colConfig['tasks']:
				taskHeaders.append([taskCol['code'], taskCol['name']])
		else:
			headers.append([colConfig['code'], colConfig['name']])
	headers.extend(taskHeaders)

	for i, row in enumerate(sourceData):
		if limitRows and i==limitRows:
			break
		data, taskData, debuggy = [], [], {}
		for colConfig in args['columnEntries']:
			if colConfig.get('taskAttrs'):
				step = colConfig['taskAttrs'][0]['step']
				task = [t for t in row[qshot.RELX+'tasks'] if t['step']==step]
				_serializeTask(task, debuggy, colConfig, args, taskData, step)
				del task, step
			else:
				if colConfig['code'] not in row:
					value = ''
				else:
					value = serialize(row[colConfig['code']])

			#if encode:
			value = _toText(value)
			data.append(value)

		data.extend(taskData)
		rows.append(data)

	if encode:
		if limitColumns:
			headers = headers[:limitColumns]
			for i, row in enumerate(rows):
				rows[i] = row[:limitRows]

		text = ['\t'.join([c[1] for c in headers])]
		text.extend(['\t'.join(row) for row in rows])
		text = '\n'.join(text)

	if encode:
		return text
	else:
		return headers, rows

def _serializeTask(task, debuggy, colConfig, args, taskData, step):
	if task:
		task = task[0]
		debuggy[task['code']] = {}
		#for child in colConfig['taskAttrs']:
		for taskCol in colConfig['taskAttrs']:
			def fuckSmack(taskCol, task):
				step2, attr = taskCol['code'].split('/')
				value = task[attr]
				if attr=='step':
					if step2!=value:
						print('fuck')
				if args['encode']:
					value = _toText(value)
				taskData.append(value)
				debuggy[task['code']] = value
				##print task['code'], step2, attr, value, ('****' if attr=='step' else '')
			fuckSmack(taskCol, task)
	else:
		for taskCol in TASK_COLUMNS:
			taskData.append('%s/%s' % (step, taskCol))

def serialize(value):
	if value is None:#, {}, [], [[]], [{}]
		value = '#none'
	elif value in (None, {}, [], [[]], [{}]):
		value = '#list'
	elif value is True:
		value = 'yes'
	elif value is False:
		value = 'no'
	elif isinstance(value, (list, tuple)):
		if not value:
			value = ''
		elif isinstance(value[0], dict):
			try:
				value = '%s' % ','.join([x['code'] for x in value])
			except:
				value = 'Error'
		else:
			value = str(value)
	return value

_QUOTES = False
_DIGITS = list('0123456789.')
def _toText(value, quotes=_QUOTES):
	#if value in (None, {}, [], [[]], [{}]):
	#	value = '#none'
	#elif value is True:
	#	value = 'yes'
	#elif value is False:
	#	value = 'no'
   #
	#elif isinstance(value, (list, tuple)):
	#	if not value:
	#		value = ''
	#	elif isinstance(value[0], dict):
	#		try:
	#			value = '%s' % ','.join([x['code'] for x in value])
	#		except:
	#			value = 'Error'
	#	else:
	#		value = str(value)
	#
	if isinstance(value, basestring):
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

