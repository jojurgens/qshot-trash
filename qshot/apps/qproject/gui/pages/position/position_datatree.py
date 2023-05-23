from qshot.qsix import unicode
from qshot import loggers, Path as QPath
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt import qthelpers as qth
from qshot.qt.widgets import lineEdit
from qshot.qt.projexui.widgets.xtreewidget import xtreewidget
from qshot.apps.qproject.gui.pages.position import position_columns

_LOG = loggers.getLogger(__name__)

class SearchListWidget(QtGui.QWidget):
	def __init__(self, parent, *x, **xx):
		super(SearchListWidget, self).__init__(parent)
		self.setContentsMargins(0,0,0,0)
		lay = QtGui.QVBoxLayout(self)

		self.searchLine = lineEdit.ClearableLineEdit(self)
		self.searchLine.setPlaceholderText('Filter Items')

		widget = JobListWidget(self, None)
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

	def loadPanel(self, parentPageData, secretArg):
		assert secretArg=='strutsetryne'
		self.listWidget.load(parentPageData)

	def clear(self):
		self.listWidget.clear()
	clearForm = clear


class JobListWidget(xtreewidget.XTreeWidget):
	def __init__(self, parent, APPX):
		super(JobListWidget, self).__init__(parent)
		header = self.header()

		headerItem = QtGui.QTreeWidgetItem(['Property','Value'])
		self.setHeaderItem(headerItem)

		self.setMouseTracking(True)
		self.setColumnEditingEnabled(1, True)
		self.setFilteredColumns([0, 1])
		self.setHoverMode(xtreewidget.XTreeWidget.HoverMode.HoverRows)
		self.setHoverBackground(QtGui.QBrush(QtGui.QColor('darkgreen')))
		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
		self.setShowGrid(True)
		self.setColumnWidth(0, 135)
		self.setMouseTracking(True)

		self.setContextMenuPolicy(Qt.CustomContextMenu)
		self.customContextMenuRequested.connect(self.contextMenu)
		self._contextMenu = JobContextMenu(self)
		self._contextMenu.copySelection.connect(self.copySelection)

		self.gridColumns = position_columns.ColumnConfig(None, None)


	def load(self, data):
		data = data[0]
		self.clear()
		groups = {}
		columnsByLabel = {c['nicename']: c for c in self.gridColumns.columns}
		for col in self.gridColumns.columns:
			code, name, private, columnGroup = \
			    (col['code'], col['nicename'], col['private'], col.get('columnGroup'))
			if private:
				continue
			if columnGroup:
				if columnGroup in groups:
					parentItem = groups[columnGroup]
				else:
					parentItem = QtGui.QTreeWidgetItem(self)
					parentItem.setText(0, columnGroup)
					if columnGroup=='Auditing':
						parentItem.setExpanded(True)
					#parentItem.setExpanded(True) # expand all for now
					if columnGroup in columnsByLabel:
						# Column with same name as group exists. Show it as value on group item
						code = columnsByLabel[columnGroup]['code']
						parentItem.setText(1, unicode(data[code]))
					groups[columnGroup] = parentItem
			else:
				parentItem = self

			name = name.replace('\n', ' ')
			print(name)
			if name==columnGroup:
				continue
			if columnGroup:
				name = name.replace(columnGroup, '').strip()

			item = QtGui.QTreeWidgetItem(parentItem)
			item.setText(0, name)
			if code in data:
				value = data[code]
				if value is None:
					value = ''
				item.setText(1, unicode(value))
			else:
				item.setText(1, 'Fuck no')
##
##
##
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



class JobContextMenu(QtGui.QMenu):
	copySelection = QtCore.Signal()
	def showEvent(self, event):
		self.clear()
		qth.makeAction(self, 'Copy', lambda: self.copySelection.emit())

		data = [it.data(1, Qt.EditRole) for it in self.parent().selectedItems()]
		paths = []
		for entry in data:
			if any([entry.startswith('/'),
			        entry.startswith('\\'),
			        ':/' in entry,
			        ':\\' in entry]):
				paths.append(entry)
		if paths:
			qth.makeAction(self, 'Open',
			               lambda: self.openFolders(paths))
		super(JobContextMenu, self).showEvent(event)


	def openFolders(self, paths):
		for p in paths:
			p = QPath(p)
			if p.exists():
				if p.isfile():
					p.selectfile()
				else:
					p.startfile()

def cleanup_ugly_deadline_dict(job):
	# query.deadline_connect().Jobs.GetJobDetails('6343da1edc914e01a9bd9229')

	data = {}
	props = job['Props'].copy()
	data['MAIN'] = {label: job.pop(key) for label, key in [
	    ('Date Submit', 'Date'), ('Date Completed', 'DateComp'),
	    ('Date Started', 'DateStart'), ('Submit Machine', 'Mach'), ('Plugin', 'Plug'),
	    ('ID', '_id')]}
	data['MAIN']['OutDir'] = ', '.join(job.pop('OutDir'))
	data['MAIN']['OutFile'] = ', '.join(job.pop('OutFile'))
	data['MAIN'].update({label: props.pop(key) for label, key in [
	    ('Batch Name', 'Batch'), ('Chunks', 'Chunk'), ('Department', 'Dept'),
	    ('Name', 'Name'), ('Pool', 'Pool'), ('Priority', 'Pri'), ('User', 'User'),
	    ('Group', 'Grp')]})

	for k in list(job.keys()): # py3 must be list
		if k in ('Props', 'OutDir', 'OutFile', 'Aux', 'Bad', 'ComFra', 'DataSize', 'IsSub',
				 'Main', 'TotRenT'):
			job.pop(k)
		if k.startswith('Tile'):
			job.pop(k)

	data['Job'] = job
	data['Properties'] = props

	data['Task States'] = {k.replace('Chunks', ''): job.pop(k)
						   for k in ['SuspendedChunks','QueuedChunks',
									  'RenderingChunks','FailedChunks',
									  'CompletedChunks','PendingChunks']}
	for k in list(props.keys()): # py3 must be list
		if any([k.startswith(x) for x in ('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun')]):
			   props.pop(k)
		if k.startswith('TaskEx'):
			props.pop(k)
	data['Extra Info'] = {k: props.pop(k) for k in ('Ex0', 'Ex1', 'Ex2', 'Ex3', 'Ex4', 'Ex5', 'Ex6', 'Ex7', 'Ex8', 'Ex9')}
	data['Environment'] = {k: v for k, v in props.pop('Env')}
	data['Plugin Info'] = {k: v for k, v in props.pop('PlugInfo')}
	data['Pre/Post Scripts Info'] = {k: props.pop(k) for k in ('PoJobScrp', 'PoTskScrp',
	                                                           'PrJobScrp', 'PrTskScrp')}
	dependencies = props.pop('Dep')
	data['Dependencies'] = {}
	for i, dep in enumerate(dependencies):
		data['Dependencies'][str(i)] = dep['JobID']

	for env_key in ('PXR_AR_DEFAULT_SEARCH_PATH', 'PYTHONPATH', 'PATH', 'Path'):
		if env_key in data['Environment']:
			values = data['Environment'].pop(env_key).split(';')
			data['Env.'+env_key] = {i: x for i, x in enumerate(values)}

	datalist = []
	for k in ('Name', 'Batch Name', 'ID'):#, 'Group', 'Pool', 'Priority')
		datalist.append([k, data['MAIN'].pop(k)])
	for k in sorted(data['MAIN']):
		datalist.append([k, data['MAIN'][k]])
	data.pop('MAIN')
	for k in sorted(data):
		subentry = []
		datalist.append([k, subentry])
		for k2 in sorted(data[k]):
			label = '' if isinstance(k2, int) else k2
			subentry.append([label, data[k].pop(k2)])
	return datalist



if __name__=='__main__':
	qapp = QtGui.QApplication([])
	widget = SearchListWidget(None)
	widget.show()
	from qshot.lib.qdead.api import find_jobs
	jobs = find_jobs(_id='6343e723dc914e01a9bd953c', as_dict=True)
	job = cleanup_ugly_deadline_dict(jobs[0])
	widget.load(job)
	qapp.exec_()