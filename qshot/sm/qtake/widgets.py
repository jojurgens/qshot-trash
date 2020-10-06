from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qtwidgets2 as qtw
import qshot.config.tasks.status as cnf_status
import qshot.qt.projexui
import projexui.widgets.xtreewidget.xtreewidget as xtree


class TakeListController(object):

	def __init__(self, parent):

		self.parent = parent
		self.widget = TakeWidget(parent)
		self.active_take = None

	def setSlate(self, slate):
		self.slate = slate
		self.takes = [
			{'layer': 'bg', 'takenum': 1, 'status': 'omt', 'id': 3110, 'frames': 12},
			{'layer': 'bg', 'takenum': 2, 'status': 'fin', 'id': 3111, 'frames': 12},
			{'layer': 'bg', 'takenum': 2, 'status': 'ip', 'id': 3111, 'frames': 12},
			#{'layer': 'fg', 'takenum': 1, 'status': 'ip', 'id': 3112},
			{'layer': 'hdri',   'takenum': 1, 'status': 'fin', 'id': 3109, 'frames': 1}]
		self.widget.setTakes(self.takes)


class TakeWidget(QtGui.QGroupBox):
	_default_layers = ['beauty', 'hdri', 'black']

	def __init__(self, parent):
		QtGui.QGroupBox.__init__(self, parent)
		import qshot.programs.dragon.ui.takebox_ui as takebox_ui
		self.ui = takebox_ui.Ui_GroupBox()
		self.ui.setupUi(self)

		self.treeWidget = self.ui.treeWidget
		self.treeWidget.stuffSelected.connect(self.setButtonState)

		self.ui.b_add.clicked.connect(self._showAddTakesDialog)
		self.setButtonState()

	def setTakes(self, takes):
		self.takes = takes
		layernames = [t['layer'] for t in self.takes]
		for default in self._default_layers:
			if default not in layernames:
				self.takes.append({'layer': default, 'takenum': 1, 'status': 'wtg', 'id': None})
		for t in self.takes:
			t['required'] = t['layer'] in self._default_layers and t['status'] != 'omt'
			t['code'] = '{layer}-t{takenum}'.format(**t)#t['layer'] in self._default_layers and t['status'] != 'omt'
		self.takes = sorted(self.takes, key=lambda x: x['layer'])
		self.treeWidget.setTakes(self.takes)

	def addTakes(self, layerNames):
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

		self.takes = sorted(self.takes, key=lambda x: x['layer'])
		self.setTakes(self.takes)

	def _showAddTakesDialog(self):
		dlg = AddTakeDialog(self)
		dlg.addLayers.connect(self.addTakes)
		dlg.exec_()

	def setButtonState(self, *x):
		enable = len(self.treeWidget.selectedItems()) > 0
		for b in ('create', 'reject', 'omit', 'approve', 'open_dir', 'launch'):
			butt = getattr(self.ui, 'b_'+b)
			butt.setEnabled(enable)

class ListWidget(xtree.XTreeWidget):
	stuffSelected = QtCore.Signal(list)

	def selectionChanged(self, *itemSelection):
		data = []
		for it in self.selectedItems():
			data.append(it.data(0, Qt.EditRole))
		self.stuffSelected.emit(data)

class TakeList(ListWidget):
	#takesSelected = QtCore.Signal(list)

	def __init__(self, parent):
		xtree.XTreeWidget.__init__(self, parent)
		self._icons = dict((x.code, x.icon.QIcon) for x in cnf_status.get_statuses('Task',''))

		headerItem = QtGui.QTreeWidgetItem(['Status', 'Layer', 'Frames'])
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
		self.clear()
		for t in takes:
			data = [t['status'], t['code'], str(t.get('frames', 0))]
			item = QtGui.QTreeWidgetItem(self, data)
			item.setIcon(0, self._icons[t['status']])
			item.setTextAlignment(2, Qt.AlignRight)
			if not t['id']:
				[item.setForeground(i, QtGui.QColor('grey')) for i in range(3)]

class AddTakeDialog(QtGui.QDialog):
	addLayers = QtCore.Signal(list)

	def __init__(self, parent):
		QtGui.QDialog.__init__(self, parent)

		tree = self.layerTree = ListWidget(self)
		tree.stuffSelected.connect(self.stuffSelected)
		tree.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)

		headerItem = QtGui.QTreeWidgetItem(['layer'])
		tree.setHeaderItem(headerItem)
		tree.header().hide()

		for lay in ('beauty', 'bg', 'clean', 'fg', 'hdri', 'black',
					'block', 'mockup', 'shadow', 'anim1', 'anim2', 'test'):
			item = QtGui.QTreeWidgetItem(tree, [lay])
			item.setData(0, Qt.EditRole, lay)

		with qtw.VBoxLayout(self) as lay:
			self.setLayout(lay)
			lay.addWidget(tree)

			self.lineEdit = qtw.LineEdit(self)
			self.butt = qtw.PushButton('Add take', disabled=True)
			self.butt.clicked.connect(self.accept)

	def stuffSelected(self, stuff):
		self.lineEdit.setText(' '.join(stuff))
		self.butt.setEnabled(len(stuff)>0)
		self.butt.setText('Add Take%s' % ('' if len(stuff)<2 else 's'))

	def accept(self):
		values = self.lineEdit.text().split(' ')
		self.addLayers.emit(values)
		self.close()





if __name__=='__main__':
	from qshot.qt.style import applyQshotStyle
	qapp = QtGui.QApplication([])
	takeBox = TakeListController(None)
	takeBox.setSlate(30)
	takeBox.widget.show()
	takeBox.widget.show()
	applyQshotStyle(takeBox.widget)
	qapp.exec_()