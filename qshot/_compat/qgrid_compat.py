import warnings
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.color import Color2


def setColumnColors(self):
	named = self.columns_by_name

	# Editorial colors
	##for colData in self.columns:
	##	if colData.get('columnGroup') == 'Editorial':
	##		colData['backgroundColor2016'] = {'dark': (72,63,77)}

	##	if colData.get('columnGroup') == 'Shoot Data': # knerten hack
	##		colData['backgroundColor2016'] = {'dark': (64,59,51)}

	# Should have some way to distinguish frame numbers from timecode, but never mind
	for cn in ('edit_in edit_out edit_in_tc edit_out_tc'
	           ' edit_in edit_out edit_in_tc edit_out_tc').split(' '):
		if cn in named:
			named[cn]['textColor'] = Color2('lightBlue')

	for cn in ('cut_in cut_out source_in source_out'
	           ' cut_in_tc cut_out_tc source_in_tc source_out_tc').split(' '):
		if cn in named:
			named[cn]['textColor'] = Color2('#99ff99')

	for cn in ('cut_duration seconds length_xsheet length_real').split(' '):
		if cn in named:
			named[cn]['textColor'] = Color2('orange')


# Starting column select gui for copying/exporting data, but that has to wait
def copyData(self, copyColumns=None, visibleOnly=True, selectedOnly=False,
             setClipboard=False, selectColumns=True):
	view = self.VIEW
	columnList = view.columns()
	if visibleOnly:
		columnConfigs = columnList.getVisible()
	else:
		columnConfigs = columnList.getColumns(hidden=True)

	if selectColumns and not copyColumns:
		copyColumns = showSelectColumns(self)
		return

	if selectedOnly:
		sourceData = [x.sourcedata for x in view.getSelected()]
	else:
		sourceData = self.sourceData()
	entity_type = sourceData[0]['entity_type']


	##for c in columnConfigs:
	##	print c.datatype.ljust(10), c.nicename.ljust(10), c.code
	columns = []
	for c in columnConfigs:
		if c.datatype in ('filmstrip','task')\
		   or c.code in ('version_latest','Summary','Project/Entity','Auth/Date')\
		   or '_html_summary_' in c.code:
			continue
		else:
			columns.append(c)

	headers = [c.nicename for c in columns]
	codes = [c.code for c in columns]


	if entity_type=='Note':
		headers, codes = [], []
		force_columns = [('id','id'),
		                 ('linked_entity_type', 'Ent.Type'),
		                 ('link_code', 'Entity'),
		                 ('author','Author'),
		                 ('created_at', 'Date'),
		                 ('step','Step'),
		                 ('type','Type'),
		                 ('subject','Subject'),
		                 ('content', 'Content'),
		                 ('closed', 'Closed')]
		for c, h in force_columns:
			codes.append(c)
			headers.append(h)

	elif entity_type=='Task':
		headers, codes = [], []
		force_columns = [('id','id'),
		                 #('link_code', 'Entity'),
		                 ('step', 'Step'),
		                 ('code', 'Name'),
		                 ('usernames', 'Artist'),
		                 ('status', 'Status'),
		                 ('bid_days','Default Days'),
		                 #('duration','Estimated Days'),
		                 ('worked', 'Worked Days'),
		                 ('remaining', 'Remaining Days'),
		                 ('start_date', 'Start Date'),
		                 ('due_date', 'Deadline'),
		                 ('projectname', 'Project'),
		                 ('link_type', 'Ent.Type'),]
		for c, h in force_columns:
			codes.append(c)
			headers.append(h)

	elif 'id' not in codes:
		headers = ['id'] + headers
		codes = ['id'] + codes

	rows = []
	for row in sourceData:
		data = []
		for c in codes:
			if c not in row:
				value = '?'
			else:
				value = row[c]

				if value is None:
					value = '""'
				elif value is True:
					value = '"yes"'
				elif value is False:
					value = '"no"'

				elif isinstance(value, list) and value and isinstance(value[0], dict):
					try:
						value = '"%s"' % ', '.join([x['code'] for x in value])
					except:
						value = '"Error"'

				elif isinstance(value, basestring):
					value = value.replace('"',r'\"')
					try:
						value = u'"%s"' % value
					except:
						from qshot.lib.helpers import unicode_hack
						value = u'"DECODE ERROR %s"' % unicode_hack(value)
					#value = unicode(value, 'utf8', "strict")
				else:
					value = '"%s"' % value
			data.append(value)
		rows.append(data)

##		import qshot.lib.prettytable
##		table = qshot.lib.prettytable.PrettyTable(headers)
##		for row in rows:
##			table.add_row(row)

	text = ['\t'.join(headers)]
	text.extend(['\t'.join(row) for row in rows])
	text = '\n'.join(text)

	if setClipboard:
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(text)

	return headers, rows, text

def showSelectColumns(controller):
	import qshot.icons2 as qicons
	from qshot.qt.projexui.xlistwidget import XListWidget, XListWidgetItem

	class ColumnListWidget(XListWidget):
		def __init__(self, parent, columns):
			super(ColumnListWidget, self).__init__(parent)
			self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
			self.items = []
			widget = self
			view = controller.VIEW

			columnList = view.columns()
			columnNames = [(x.code,x.nicename.replace('\n',' '))
			               for x in columnList.getColumns(hidden=True)]
			visibleColumns = [x.code for x in columnList.getVisible()]

			for i, (code, name) in enumerate(columnNames):
				item = XListWidgetItem(name)
				widget.addItem(item)
				self.items.append(item)
				if code in visibleColumns:
					item.setSelected(True)


	class Dialog(QtGui.QDialog):
		def __init__(self, parent):
			super(Dialog, self).__init__(parent)
			self.setWindowTitle("Select Columns")
			self.setWindowIcon(qicons.icons.very_happy.QIcon)
			self.resize(200,700)

			lay = QtGui.QVBoxLayout(self)
			self.setLayout(lay)
			self.listWidget = ColumnListWidget(self, controller.VIEW)
			lay.addWidget(self.listWidget)

	dialog = Dialog(controller.VIEW)
	dialog.exec_()

###def _selectChildrenById(
##def selectColumnsById(self, ids, emit_selection_changed=False,
##                      highlight=0, highlightColor=None, limit=666):
##	# this doesnt work when grouping!
##	#self.__debug('maintain selection: %s'%ids)
##	view = self.currentView
##	if not ids:
##		view.clearSelection(blockSignals=not emit_selection_changed)
##		return
##
##	if not isinstance(ids[0], (int,long)):
##		raise TypeError('ids')
##
##	model = view.model()
##	indexes, items = [], []
##
##	for index in view.getIndexes():
##		item = index.internalPointer()
##		if item.isGroupingRow:
##			_selectChildrenById(view, item, index, indexes)
##			continue
##
##			#print childRowNum, colNum, index.child(childRowNum,colNum).internalPointer()
##		#	continue
##		#id = item.getCell('id')['value']
##		#if id in ids:
##		#	indexes.append(index)
##		#	items.append(item)
##
##	# Disabled for now
##	highlight = 0
##	if highlight:
##		for it in items:
##			for cell in it.itemData:
##				cell.highlightCell(self.model(), color=highlightColor,
##				                   duration=highlight)
##
##	view.clearSelection(blockSignals=True)
##	if limit is None or len(indexes) <= limit:
##		view.selectRows(indexes, blockSignals=not emit_selection_changed)

def _selectChildrenById(view, item, index, indexes, ids):
	m = view.model()
	for childRowNum in range(item.childCount()):
		child = m.index(childRowNum, 0, index)
		#if child.isValid():
		#	child_isValid
		item = child.internalPointer()
		if item:
			rowValueNew = item.rowObject.getRowDataX(index=None, item=item, colConfigX='id')
			if rowValueNew[3]['value'] in ids:
				indexes.append(child)
		#child = index.child(childRowNum,colNum)
		#print childRowNum, colNum, child.isValid(), child.data(), child.internalPointer()
		#indexes.append(child)
		##if 0:
		##	QtGui.QApplication.processEvents()
		##	persistentIndexes = model.persistentIndexList()
		##	for index in persistentIndexes:
		##		item = index.internalPointer()
		##		if not item.isGroupingRow:
		##			if item.getCell('id')['value'] in ids:
		##				indexes.append(index)
		##				items.append(item)
		##

def selectRowsByKey(self, key, values, blockSignals=False,
                    highlight=0, highlightColor=None):
	"""Select rows by index or row number"""
	warnings.warn('selectRowsByKey doesnt work')
	
	view = self.currentView
	if not values:
		view.clearSelection(blockSignals=blockSignals)
		return
	if not isinstance(values, (list, tuple)):
		raise TypeError('values must be list')

	if any([x is None for x in values]):
		# We can't reselect rows if id isnt set on all rows
		raise qshot.ArgumentError('Some values are None')

	indexes = []
	for index in view.getRows(indexes=True):
		item = index.internalPointer()
		if item.isGroupingRow:
			# selecting children REALLY doesnt work
			#if key=='id':
			#	_selectChildrenById(view, item, index, indexes, values)
			continue
		rowValueNew = item.rowObject.getRowDataX(index=None, item=item, colConfigX=key)
		rowValue = item.rowObject.rowGetCellValue_DEPRECATED(key)
		import qshot.qgrid2.data as qg_data
		# DEPRECATE CELL
		qg_data.refactor_compareDisplayValue('', rowValue, rowValueNew[3]['value'])
		assert rowValue == rowValueNew[3]['value']

		if rowValue in values:
			indexes.append(index)
##			items.append(item)

##		# OFF FOR NOW
##		if highlight:
##			for it in items:
##				for cell in it.itemData:
##					cell.highlightCell(self.model(), color=highlightColor,
##					                   duration=highlight, blockSignals=True)

	view.clearSelection(blockSignals=True)
