from functools import partial
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qtwidgets2 as qtw
import qshot.config.tasks.status as cnf_status
import qshot.qt.projexui
import qshot.qt.projexui.widgets.xtreewidget.xtreewidget as xtree
from qshot import loggers
from qshot.qsix import range2



class TakeWidget(QtGui.QGroupBox):
	_defaultLayers = [
		'Beauty',
		'Black',
		'DummyRef',
		'LightRef',
		'Shadow',
		'BlueScreen'
	]
	#takesSelected = QtCore.Signal(list)
	setTakeStatusSignal = QtCore.Signal(str, list)
	createTakeSignal = QtCore.Signal(list, int)
	openDirSignal = QtCore.Signal(list)
	launchDragonSignal = QtCore.Signal(list)
	takeSelectedSignal = QtCore.Signal()

	_log = loggers.getLogger(__name__+'.TakeWidget')

	def __init__(self, parent):
		QtGui.QGroupBox.__init__(self, parent)
		import qshot.apps.sm.qtake.ui.takebox_ui as takebox_ui
		self.ui = takebox_ui.Ui_GroupBox()
		self.ui.setupUi(self)
		self.ui.b_new_version.setDisabled(True)

		self.treeWidget = self.ui.treeWidget
		self.treeWidget.stuffSelected.connect(self.setButtonState)

		self.ui.b_launch.setEnabled(False)
		self.ui.b_launch.clicked.connect(lambda x: self.launchDragonSignal.emit(self._selectedTakes()))
		self.ui.b_add.clicked.connect(self._showAddTakesDialog)
		self.ui.b_create.clicked.connect(self.createTakeCommand)
		self.ui.b_open_dir.clicked.connect(self.openDirCommand)
		for b in ('rej', 'omt', 'apr'):
			self.ui.__dict__['b_'+b].clicked.connect(partial(self.setTakeStatus, b))
		self.setButtonState()

	def _selectedTakes(self):
		self._log.debug('')
		selected = self.treeWidget.selectedData()
		return [(sl['layer'], sl['takenum']) for sl in selected]

	def createTakeCommand(self):
		self._log.info('User pushed Create button')
		selected = self.treeWidget.selectedData()
		self.createTakeSignal.emit(self._selectedTakes(),
								   self.ui.takeXmlVersion.currentIndex())

	def openDirCommand(self):
		self._log.debug('')
		self.openDirSignal.emit(self._selectedTakes())

	def setTakes(self, takes):
		self._log.debug('Set %i takes' % len(takes))
		self.takes = takes or []
		layernames = [t['layer'] for t in self.takes]
		for default in self._defaultLayers:
			if default not in layernames:
				self.takes.append({'entity_type': 'take',
								   'layer': default,
								   'takenum': 1,
								   'status': 'wtg',
								   'id': None})
		for t in self.takes:
			t['required'] = t['layer'] in self._defaultLayers and t['status'] != 'omt'
			t['code'] = '{layer}-t{takenum}'.format(**t)#t['layer'] in self._defaultLayers and t['status'] != 'omt'

		self.takes = sorted(self.takes, key=lambda x: x['layer'])
		self.treeWidget.setTakes(self.takes)

		if self.treeWidget.selectedData():
			self.setButtonState()

	def addTakes(self, layerNames):
		self._log.debug('Add takes: %s' % ', '.join(layerNames))
		takesByLayer = {}
		for t in self.takes:
			takesByLayer.setdefault(t['layer'], [])
			takesByLayer[t['layer']].append(t)

		for lay in layerNames:
			entry = {
				'layer': lay,
				'takenum': len(takesByLayer.get(lay, [])) + 1,
				'status': 'wtg',
				'id': None
			}
			self.takes.append(entry)
			takesByLayer.setdefault(lay, [])
			takesByLayer[lay].append(t)

		self.takes = sorted(self.takes, key=lambda x: x['layer'])
		self.setTakes(self.takes)

	def setTakeStatus(self, status):
		self._log.debug('Set take status to %s' % status)
		slected = self.treeWidget.selectedData()
		self.setTakeStatusSignal.emit(status, slected)

	def _showAddTakesDialog(self):
		self._log.debug('')
		dlg = AddTakeDialog(self)
		dlg.addLayers.connect(self.addTakes)
		dlg.exec_()

	def setButtonState(self, *x):
		self._log.debug('')
		self.takeSelectedSignal.emit()
		slected = self.treeWidget.selectedData()
		statusButtons = {
			'rej': self.ui.b_rej,
			'omt': self.ui.b_omt,
			'apr': self.ui.b_apr
		}

		if slected==[None]:
			self.treeWidget.selectedData()
			slected = []
		enable = len(slected) > 0
		# First enable or disable based on whether anything is selected
		for b in ('create', 'rej', 'omt'):
			self.ui.__dict__['b_'+b].setEnabled(enable)

		# Then do the detailed stuff
		#if slected:
		any_exist = any([x['id'] is not None for x in slected])
		all_exist = all([x['id'] is not None for x in slected])

		self.ui.b_create.setEnabled(not all_exist)
		self.ui.b_launch.setEnabled(all_exist and len(slected)==1)
		for b in ('rej', 'omt', 'apr', 'open_dir'):
			self.ui.__dict__['b_'+b].setEnabled(any_exist)
			self.ui.__dict__['b_'+b].setChecked(False)

		for step, button in statusButtons.items():
			button.setChecked(all([x['status']==step for x in slected]))


class ListWidget(xtree.XTreeWidget):
	stuffSelected = QtCore.Signal(list)
	_log = loggers.getLogger(__name__+'.ListWidget')

	def selectedData(self):
		return [it.data(0, Qt.EditRole) for it in self.selectedItems()]

	def selectionChanged(self, *itemSelection):
		self._log.debug('ListWidget selection changed')
		self.stuffSelected.emit(self.selectedData())

class TakeList(ListWidget):
	#_log = loggers.getLogger(__name__+'.TakeList')

	def __init__(self, parent):
		xtree.XTreeWidget.__init__(self, parent)
		self._icons = dict((x.code, x.icon.QIcon) for x in cnf_status.get_statuses('Task',''))
		self._icons.update(
			dict((x.code, x.icon.QIcon) for x in cnf_status.get_statuses('Take','')))
		headerItem = QtGui.QTreeWidgetItem(['', 'Layer', 'Frames'])
		self.setHeaderItem(headerItem)
		self.header().setResizeMode(2, QtGui.QHeaderView.Stretch)
		self.setColumnWidth(0, 45)
		self.setColumnWidth(1, 125)
		self.setColumnWidth(2, 22)

		self.setHoverMode(xtree.XTreeWidget.HoverMode.HoverRows)
		self.setHoverBackground(QtGui.QBrush(QtGui.QColor('darkgreen')))
		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)

	def setTakes(self, takes):
		grey = QtGui.QColor('grey')
		currentSelection = [x['code'] for x in self.selectedData()]
		self.clear()
		for t in takes:
			data = [t['status'], t['code'], str(t.get('frames', 0))]
			item = QtGui.QTreeWidgetItem(self, data)
			icon = self._icons.get(t['status'])
			if icon:
				item.setIcon(0, icon)
			item.setTextAlignment(2, Qt.AlignRight)
			item.setData(0, Qt.EditRole, t)
			if not t['id']:
				[item.setForeground(i, QtGui.QColor('grey')) for i in range2(3)]
			item.setSelected(t['code'] in currentSelection)


class AddTakeDialog(QtGui.QDialog):
	addLayers = QtCore.Signal(list)
	#_log = loggers.getLogger(__name__+'.AddTakeDialog')

	def __init__(self, parent):
		QtGui.QDialog.__init__(self, parent)

		tree = self.layerTree = ListWidget(self)
		tree.stuffSelected.connect(self.stuffSelected)
		tree.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)

		headerItem = QtGui.QTreeWidgetItem(['layer'])
		tree.setHeaderItem(headerItem)
		tree.header().hide()

		for lay in TakeWidget._defaultLayers:
			item = QtGui.QTreeWidgetItem(tree, [lay])
			item.setData(0, Qt.EditRole, lay)

		with qtw.VBoxLayout(self) as lay:
			self.setLayout(lay)
			lay.addWidget(tree)

			self.lineEdit = qtw.LineEdit(self)
			self.lineEdit.textChanged.connect(self.textChanged)
			self.butt = qtw.PushButton('Add take', disabled=True)
			self.butt.clicked.connect(self.accept)

	def stuffSelected(self, stuff):
		self.lineEdit.setText(' '.join(stuff))
		self.butt.setEnabled(len(stuff)>0)
		self.butt.setText('Add Take%s' % ('' if len(stuff)<2 else 's'))

	def textChanged(self, text):
		self.butt.setEnabled(text.strip()!='')
		self.butt.setText('Add Take%s' % ('s' if ' ' in text else ''))

	def accept(self):
		values = self.lineEdit.text().split(' ')
		self.addLayers.emit(values)
		self.close()

if __name__=='__main__':
	takes = [
		{'layer': 'bg', 'takenum': 1, 'status': 'omt', 'id': 3110, 'frames': 12},
		{'layer': 'bg', 'takenum': 2, 'status': 'fin', 'id': 3111, 'frames': 12},
		{'layer': 'bg', 'takenum': 3, 'status': 'ip', 'id': 3112, 'frames': 12},
		#{'layer': 'fg', 'takenum': 1, 'status': 'ip', 'id': 3112},
		{'layer': 'hdri',   'takenum': 1, 'status': 'fin', 'id': 3109, 'frames': 1}]

	from qshot.qt.style import applyQshotStyle
	qapp = QtGui.QApplication([])
	takeBox = TakeWidget(None)
	takeBox.setTakes(takes)
	takeBox.show()
	applyQshotStyle(takeBox)
	qapp.exec_()