import warnings
import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.color import Color2
import qshot.icons2 as qicons
from qshot.qt.projexui.xlistwidget import XListWidget, XListWidgetItem
from qshot.qt.widgets.lineEdit import ClearableLineEdit
import qshot.qt.qtwidgets2 as qtw

class ColumnListWidget(XListWidget):
	changedSelection = QtCore.Signal(list)
	excludeColumns = {
	    'default': ['version_latest'],
	    'Note': ['project_entity','Auth/Date',
	             'project_entity', 'summary'],
	    }
	forceColumns = {
	    'default': ['id'],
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
	             'code',
	             'usernames',
	             'status',
	             'bid_days',
	             'worked',
	             'days_adjust',
	             'remaining',
	             'projectname',
	             'link_type']
	    }

	def __init__(self, parent, view, entity_type, project_id):
		super(ColumnListWidget, self).__init__(parent)
		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
		self.items = []
		widget = self

		columnList = view.columns()
		visibleColumns = [x.code for x in view.columns().getVisible()]
		force = self.forceColumns.get(entity_type, {}) + self.forceColumns['default']
		exclude = self.excludeColumns.get(entity_type, {}) + self.excludeColumns['default']

		for i, c in enumerate(view.columns().getColumns(hidden=True)):
			if c.datatype in ('thummail', 'filmstrip','task')\
			   or c.code in ('version_latest','Summary','Project/Entity','Auth/Date')\
			   or '_html_summary_' in c.code:
				continue

			item = XListWidgetItem(c.nicename)
			item.setData(1, c)
			widget.addItem(item)
			self.items.append(item)
			if (c.code in visibleColumns and c.code not in exclude) or c.code in force:
				item.setSelected(True)
		self.changedSelection.emit(self.selectedData())


	def selectionChanged(self, *selection):
		self.changedSelection.emit(self.selectedData())

	def selectedData(self):
		return [x.data(1) for x in self.selectedItems()]


class ColumnsDialog(QtGui.QDialog):
	goForItBaby = QtCore.Signal(list)
	changedSelection = QtCore.Signal(bool, list)

	def __init__(self, parent, entity_type, project_id, **kwargs):
		super(ColumnsDialog, self).__init__(parent)
		#self.view = view
		self.build(entity_type, project_id)

	def build(self, entity_type, project_id):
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

					self.listWidget = ColumnListWidget(self, self.parent(),
						                               entity_type, project_id)
					self.listWidget.changedSelection.connect(self._emitChangedSelection)
					lay.addWidget(self.listWidget)

			with qtw.VBoxLayout(self) as lay2:
				self.preview = qtw.TextBrowser(self,
				                               styleSheet='font: 9pt "courier";',
				                               wordWrapMode = QtGui.QTextOption.NoWrap)
				#self.preview.setWordWrapMode(QtGui.QTextOption.NoWrap)
				#mainLayout.addWidget(self.preview)

				with qtw.HBoxLayout() as bottomLay:
					self.selectedRows = qtw.RadioButton(self,
					                                    text='Selected Rows Only',
					                                    clicked = lambda x: self._emitChangedSelection())
					self.allRows = qtw.RadioButton(self,
					                               text='All Rows',
					                               clicked = lambda x: self._emitChangedSelection())

					self.buttonBox = qtw.DialogButtonBox(self,
					                                     orientation = Qt.Horizontal,
					                                     accepted = self.accept,
					                                     rejected = self.close)
					#self.buttonBox.accepted.connect(self.accept)
					#self.buttonBox.rejected.connect(self.close)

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
		self.goForItBaby.emit(items)
		QtGui.QMessageBox.information(self, 'Yep yep yep',
		                              'Copied data to clipboard',
		                              QtGui.QMessageBox.Ok)
		#self.close()


def exportGridData(grid, copyColumns=None, visibleOnly=True, selectedOnly=False,
                 setClipboard=True, selectColumns=True):
	view = grid.VIEW

	columnList = view.columns()
	if visibleOnly:
		columnConfigs = columnList.getVisible()
	else:
		columnConfigs = columnList.getColumns(hidden=True)

	if selectedOnly:
		sourceData = [x.sourcedata for x in view.getSelected()]
	else:
		sourceData = grid.sourceData()

	if selectColumns and not copyColumns:

		dialog = ColumnsDialog(grid.VIEW, sourceData[0]['entity_type'],
		                       sourceData[0]['project_id'])
		dialog.goForItBaby.connect(
		    lambda columns: doCopyBaboom(columns, sourceData))

		def showPreview(selectedOnly, columns):
			text = doCopyBaboom(columns, sourceData, setClipboard=False)
			dialog.preview.setPlainText(text)
		dialog.changedSelection.connect(lambda *x: showPreview(*x))
		showPreview(selectedOnly, dialog.listWidget.selectedData())
		dialog.exec_()

def doCopyBaboom(columns, sourceData, setClipboard=True):
	headers = [c.nicename for c in columns]
	rows = []
	for row in sourceData:
		data = []
		for colConfig in columns:
			c = colConfig.code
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
	print text

	if setClipboard:
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(text)
	return text