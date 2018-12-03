import warnings
import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.color import Color2


def copyData(self, visibleOnly=True, selectedOnly=False, setClipboard=False):
	view = self.VIEW
	if selectedOnly:
		sourceData = [x.sourcedata for x in view.getSelected()]
	else:
		sourceData = self.sourceData()
	entity_type = sourceData[0]['entity_type']

	columnList = view.columns()
	if visibleOnly:
		columnConfigs = columnList.getVisible()
	else:
		columnConfigs = columnList.getColumns(hidden=True)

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

				elif isinstance(value, list) and isinstance(value[0], dict):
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


# Starting column select gui for copying/exporting data, but that has to wait
def copyDataBeta(self, copyColumns=None, visibleOnly=True, selectedOnly=False,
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