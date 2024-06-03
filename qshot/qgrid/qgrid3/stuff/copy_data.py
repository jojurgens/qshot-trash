from __future__ import print_function, absolute_import
from qshot.qsix import basestring, unicode, long, map2
import sys
import datetime as dt
import qshot
from qshot import constants
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.color import Color2

import qshot.icons2 as qicons
from qshot.qt.projexui.widgets.xtreewidget import XTreeWidget, XTreeWidgetItem
from qshot.qt.widgets.lineEdit import ClearableLineEdit
import qshot.qt.qtwidgets2 as qtw

TASK_COLUMNS = ('id', 'step', 'usernames', 'status', 'bid_days',
                constants.TASK_WORKED, 'days_adjust', constants.TASK_REMAIN)
LIMIT_COLUMNS = 20
LIMIT_ROWS = 100

class ColumnListWidget(XTreeWidget):
	changedSelection = QtCore.Signal(list)

	def __init__(self, parent):
		super(ColumnListWidget, self).__init__(parent)
		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
		self.header().hide()
		self.items = []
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
		selectedItems = [x._DATA['code'] for x in self.selectedItems() if hasattr(x, '_DATA')]
		entries = []
		for item, config in self.items:
			if config['code'] in selectedItems or config.get('required'):
				entries.append(config)
		# Always return initial order - not selection order
		return sorted(entries, key=lambda x: x['order'])


class ColumnsDialog(QtGui.QDialog):
	goForItBaby = QtCore.Signal(str, bool, list, object) # saveFormat, selectedOnly, columnEntries, callback
	changedSelection = QtCore.Signal(bool, list)

	def __init__(self, parent, deleteLater=False):
		super(ColumnsDialog, self).__init__(parent)
		self._deleteLater = deleteLater

	def build(self, columns, selectedOnly=True, allColumns=None):
		self.setWindowTitle("Select Columns")
		self.setWindowIcon(qicons.icons.very_happy.QIcon)
		self.resize(900, 700)
		with qtw.HBoxLayout(self):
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

				self.hideColumnsWarning = qtw.Label(self, 'Showing a limited amount of rows/columns. All data will be exported',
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
						##qtw.PushButton(' Save as CSV ',
						##               clicked=lambda: self.save('csv'),
						##               icon=qicons.filetypes.csv.QIcon)
						qtw.PushButton(' Save as Excel ',
						               enabled=True,
						               clicked=lambda: self.save('excel'),
						               icon=qicons.filetypes.excel.QIcon)
				lay2.addItem(QtGui.QSpacerItem(1, 1,
			                                   QtGui.QSizePolicy.Expanding,
			                                   QtGui.QSizePolicy.Fixed))

	def _emitChangedSelection(self, columnEntries=None):
		self.changedSelection.emit(self.selectedRows.isChecked(),
								   columnEntries or self.listWidget.selectedData())

	def _onTextChanged(self, text):
		text = text.split(',')
		text = ', '.join(x.strip() for x in text)
		self.listWidget.filterItems(text)
		
	def save(self, saveFormat):
		from qshot import Path
		items = self.listWidget.selectedData()
		def callback(filepath):
			if filepath=='clipboard':				
				QtGui.QMessageBox.information(
					self, 'Yep yep yep', 'Copied data')
			else:
				msg_box = QtGui.QMessageBox()
				msg_box.setText('Saved file to %s' % filepath)
				
				if sys.platform != 'darwin':	
					 # defaultButton to the left on Windows/Linux, or Randi will be angry
					msg_box.addButton("Ok", QtGui.QMessageBox.AcceptRole)
					
				show_file_button = msg_box.addButton("Show File", QtGui.QMessageBox.ActionRole)
				open_file_button = msg_box.addButton("Open File", QtGui.QMessageBox.ActionRole)
				show_file_button.clicked.connect(lambda: Path(filepath).selectfile())
				open_file_button.clicked.connect(lambda: Path(filepath).startfile())
				
				if sys.platform == 'darwin':	
					 # defaultButton to the right on Mac				
					msg_box.addButton("Ok", QtGui.QMessageBox.AcceptRole)
				msg_box.exec_()
		self.goForItBaby.emit(saveFormat, self.selectedRows.isChecked(), items, callback)

	def close(self):
		if self._deleteLater:
			super(ColumnsDialog, self).close()
			self.deleteLater()
		else:
			super(ColumnsDialog, self).close()

def getColumns(view, visibleOnly=True, exclude=None):
	columnCodes = [c.code for c in view.columns().getColumns(hidden=True)]
	codeRow, nameRow = [{'code': 'code', 'name': 'Code', 'required': True},
	                    {'code': 'name', 'name': 'Name'}]
	if 'code' in columnCodes and 'name' in columnCodes:
		columns = [nameRow, codeRow]
	elif 'code' in columnCodes:
		columns = [codeRow]
	elif 'name' in columnCodes:
		columns = [nameRow]
		nameRow['required'] = True
	elif 'subject' in columnCodes: # notes
		columns = [{'code': 'subject',    'name': 'Subject', 'required': True},
		           {'code': 'content',    'name': 'Content', 'required': True},
		           {'code': 'author',     'name': 'Author',  'required': True},
		           {'code': 'created_at', 'name': 'Date',    'required': True}]
	if 'id' in columnCodes:
		columns.append({'code': 'id', 'name': 'Id', 'required': True})

	taskColumns = []
	for c in view.columns().getColumns(hidden=visibleOnly is not True):
		if c.includeInExport is False:
			c
			continue
		code = c.code
		if c.code in [x['code'] for x in columns]:
			continue # already added above
		if code.startswith('task:'): # qshot specific
			taskEntry = {
			    'code': code,
			    'name': c.nicename,
			    'export': False,
			    'columnGroup': 'Tasks',
			    'select': True,
			    'showInGuiList': True,
			    'taskAttrs': [] }
			taskColumns.append(taskEntry)

			for task_attr in TASK_COLUMNS:
				taskColCode = '%s/%s' % (c.step, task_attr)
				taskEntry['taskAttrs'].append({
				    'code': taskColCode, 'name': taskColCode,
				    'showInGuiList': False,
				    'task_code': task_attr,
				    'step': c.step
				})
		elif not excludeColumn(c, exclude):
			columns.append({
			    'code': code,
			    'name': c.nicename
			})
			if  hasattr(c, 'serializeColumnValue'):
				columns[-1]['serializeColumnValue'] = c.serializeColumnValue
			if c.columnGroup:
				columns[-1]['columnGroup'] = c.columnGroup
	columns.extend(taskColumns)

	for i, c in enumerate(columns):
		c['name'] = c['name'].strip().replace('\n', ' ')
		c['order'] = i

	return columns

def excludeColumn(c, exclude=None):
	exclude = exclude or []
	code = c.code
	return any([c.includeInExport is False,
	           c.datatype in ('thumbnail', 'filmstrip'),
	            code in (' ', 'code', 'name', 'id', '_thumbnail'
	                     'Summary', 'Project/Entity', 'Auth/Date',
	                     'edit_summary'),
	            code.startswith('Version>', ),
	            (code.endswith('_in_tc') or code.endswith('_out_tc')),
	            c.private,
	            code in exclude,
	           '_html_summary_' in code,])


def exportGridData(grid, copyColumns=None, visibleOnly=True, selectedOnly=False,
                 setClipboard=True, selectColumns=True, deleteLater=True):
	view = grid.viewManager.gridView
	selectedRows = [x.sourcedata for x in view.getSelected()]
	allRows = grid.sourceData()

	def saveCallback(saveFormat, selectedOnly, columnEntries, callback):
		sourceData = selectedRows if selectedOnly else allRows
		filepath = save(allRows[0].get('projectname', 'unknown_project'),
		               allRows[0]['entity_type'],
		               saveFormat, selectedOnly, columnEntries,
		               sourceData)
		callback(filepath)

	def showPreview(selectedOnly, columnEntries):
		sourceData = selectedRows if selectedOnly else allRows
		text = doCopy(columnEntries, sourceData, limitColumns=LIMIT_COLUMNS, limitRows=LIMIT_ROWS)
		dialog.preview.setPlainText(text)
		dialog.hideColumnsWarning.setVisible(len(columnEntries)>LIMIT_COLUMNS or len(sourceData)>LIMIT_ROWS)

	if selectColumns and not copyColumns:
		# WHat's copyColumns for? Don't remember...
		dialog = ColumnsDialog(grid.VIEW)
		dialog.build(
			columns = getColumns(view, visibleOnly=True), 
			selectedOnly = selectedOnly,
			allColumns = getColumns(view, visibleOnly=False)
		)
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
		return 'clipboard'
	else:
		import qshot.apps.export_data.export_tasks.writers as writers

		if saveFormat=='excel':
			headers, data = doCopy(columnEntries, sourceData, encode=False)
			headerCodes = [x[0] for x in headers]

			dictlist = [dict(zip(headerCodes, row)) for row in data]
			# Some incompatibility with export_tasks.writers has crept in
			# The OmhiPlan exporter is passing sicts for columns, so just hack that here
			columndict = [{'qshot': x[0],
						   #'name': x[1],
						   'link_type': 'all'} for x in headers]
			write = writers.ExcelWriter(projectname, entity_type,
			                            columns=columndict, rows=dictlist)
			if sourceData[0].get('projectname'):
				filename = '{projectname}-{entity_type}s'.format(**sourceData[0]).lower()
			else:
				filename = sourceData[0]['entity_type'].lower()+'s'
			filepath = write.save('C:/qvisten_pipeline/qshot_dump', filename, True)
		##else:
		##	text = doCopy(columnEntries, sourceData, encode=True)
		##	write = writers.CsvWriter(projectname, entity_type, None, None)
		##	boffen = write.write_text(text, 'C:/qvisten_pipeline/qshot_dump', 'fukybanana', True)
		#qshot.Path(filepath).selectfile()
		return filepath


def doCopy(columnEntries, sourceData, encode=True, limitRows=0, limitColumns=0):
	args = locals().copy()
	del columnEntries, sourceData, encode, limitRows, limitColumns
	headers, taskHeaders, rows, taskCol = [], [], [], None

	for colConfig in args['columnEntries']:
		if colConfig.get('taskAttrs'):
			for taskCol in colConfig['taskAttrs']:
				taskHeaders.append([taskCol['code'], taskCol['name']])
		else:
			headers.append([colConfig['code'], colConfig['name']])
	headers.extend(taskHeaders)
	del taskHeaders, colConfig, taskCol

	for i, row in enumerate(args['sourceData']):
		if args['limitRows'] and i==args['limitRows']:
			break
		data, taskData = [], []
		for colConfig in args['columnEntries']:
			if colConfig.get('taskAttrs'):
				step = colConfig['taskAttrs'][0]['step']
				task = [t for t in row[qshot.RELX+'tasks'] if t['step']==step]
				_serializeTask(task, colConfig, args, taskData, step)
				del task, step
			else:
				if colConfig['code'] not in row:
					value = ''
				else:
					if 'serializeColumnValue' in colConfig:
						value = colConfig['serializeColumnValue'](row)
					else:
						value = serialize(row[colConfig['code']])

				if args['encode']:
					value = _toText(value)
				data.append(value)
			del colConfig

		data.extend(taskData)
		rows.append(data)
		del data, taskData, i

	if args['encode']:
		if args['limitColumns']:
			headers = headers[:args['limitColumns']]
			for i, row in enumerate(rows):
				rows[i] = row[:args['limitRows']]

		text = ['\t'.join([c[1] for c in headers])]
		text.extend(['\t'.join(row) for row in rows])
		text = '\n'.join(text)

	if args['encode']:
		return text
	else:
		return headers, rows


def _serializeTask(task, colConfig, args, taskData, step):
	if task:
		task = task[0].copy()
		if task['status'] in ('apr', 'fin', 'wish'):
			# Tiny hack for Kenneth - set remaining to 0 when task is done
			task[constants.TASK_REMAIN] = 0

		for taskCol in colConfig['taskAttrs']:
			def fuckSmack(taskCol, task):
				step2, attr = taskCol['code'].split('/')
				value = task[attr]
				if attr=='step':
					if step2 != value:
						qshot.RAISE_HELL('fuck')
				if args['encode']:
					value = _toText(value)
				taskData.append(value)
			fuckSmack(taskCol, task)
	else:
		for taskCol in TASK_COLUMNS:
			taskData.append('')

def serialize(value):
	if isinstance(value, (basestring, float, int, long, dt.datetime, dt.date)):
		return value

	elif value in (None, {}, [], [[]], [{}]):
		value = ''

	elif value is True:
		value = 'yes'

	elif value is False:
		value = 'no'

	elif isinstance(value, (list, tuple)):
		if not value:
			value = ''
		elif all([isinstance(v, dict) and 'code' in v for v in value]):
			value = ','.join([v['code'] for v in value])
		elif all([isinstance(v, (float, int, long, basestring, bool)) for v in value]):
			value = ','.join(map2(unicode, value))
		else:
			value = '#error'

	elif isinstance(value, dict):
		try:
			value = '%s' % ','.join([x['code'] for x in value])
		except:
			value = 'Error'
	return value

_QUOTES = False
_DIGITS = list('0123456789.')
def _toText(value, quotes=_QUOTES):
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
	elif isinstance(value, (dt.datetime, dt.date)):
		value = '"%s"' % value
	elif value:
		value = '"%s"' % value
	elif isinstance(value, dict):
		value = value.get('code', value.get('name')) or ''
	elif isinstance(value, list):
		if all([isinstance(v, dict) and 'code' in v for v in value]):
			value = ','.join([v['code'] for v in value])
		elif all([isinstance(v (float, int, long, basestring, bool)) for v in value]):
			value = ','.join(map2(unicode, v))
		else:
			value = '#error'
	else:
		value = '#error'

	if isinstance(value, basestring):# and '\n' not in value and '\t' not in value and '\r' not in value:
		fucky = ' - '
		value = value.replace('\n', fucky).replace('\r', fucky).replace('\t', fucky)
		return u'"%s"' if quotes else value
	else:
		return value