import logging
from functools import partial
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qtwidgets2 as qtw
import qshot.config.tasks.status as cnf_status
import qshot.qt.projexui
import projexui.widgets.xtreewidget.xtreewidget as xtree

LOG = logging.getLogger(__name__)
_MOCK_DB = True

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
	createTakeSignal = QtCore.Signal(list)
	openDirSignal = QtCore.Signal(list)

	def __init__(self, parent):
		QtGui.QGroupBox.__init__(self, parent)
		import qshot.sm.qtake.ui.takebox_ui as takebox_ui
		self.ui = takebox_ui.Ui_GroupBox()
		self.ui.setupUi(self)

		self.treeWidget = self.ui.treeWidget
		self.treeWidget.stuffSelected.connect(self.setButtonState)

		self.ui.b_add.clicked.connect(self._showAddTakesDialog)
		self.ui.b_create.clicked.connect(self.createTakeCommand)
		self.ui.b_open_dir.clicked.connect(self.openDirCommand)
		for b in ('rej', 'omt', 'apr'):
			self.ui.__dict__['b_'+b].clicked.connect(partial(self.setTakeStatus, b))
		self.setButtonState()

	def _selectedTakes(self):
		selected = self.treeWidget.selectedData()
		return [(sl['layer'], sl['takenum']) for sl in selected]

	def createTakeCommand(self):
		LOG.info('User pushed Create button')
		selected = self.treeWidget.selectedData()
		self.createTakeSignal.emit(self._selectedTakes())

	def openDirCommand(self):
		self.openDirSignal.emit(self._selectedTakes())

	def setTakes(self, takes):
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
		slected = self.treeWidget.selectedData()
		self.setTakeStatusSignal.emit(status, slected)

	def _showAddTakesDialog(self):
		dlg = AddTakeDialog(self)
		dlg.addLayers.connect(self.addTakes)
		dlg.exec_()

	def setButtonState(self, *x):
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
		self.ui.b_launch.setEnabled(False)

	def dragon_launch(self, what, kill_dragon=None):
		if not what:
			if not self.current_take:
				what = 'Shot'

		if what=='Shot':
			path = self.DADDY.get_paths()['scene_dir']
		else:
			path = self.DADDY.get_paths()['take_dir']

		if not path.exists():
			QtGui.QMessageBox.warning(self.gui.centralwidget, 'Error',
									  'Cannot find %s.\nMaybe the take hasnt been created yet?'%path,
									  QtGui.QMessageBox.Ok)
		else:
			if kill_dragon is None:
				kill_dragon = self.gui.cb_force_launch.isChecked()

			dragon_running = 'Dragonframe.exe' in subprocess.check_output('TASKLIST')
			if dragon_running:
				if kill_dragon:
					shot_actions.kill_dragonframe()
				else:
					QtGui.QMessageBox.warning(self.gui.centralwidget, 'DragonFrame already running',
											  ("Cannot launch a take in DragonFrame as long as it is already running."
											   " You can choose to kill it before launching the next take by enabling 'Force Launch'."),
											  QtGui.QMessageBox.Ok)
					return

			version = self.form.gui.combo_dragonframe_version.currentText()
			if version=='DragonFrame 4':
				subprocess.Popen(r'"C:\Program Files\DZED\Dragonframe 4\Dragonframe.exe" "%s"' % path)
			else:
				subprocess.Popen(r'"C:\Program Files (x86)\DZED\Dragonframe\Dragonframe.exe" "%s"' % path)


class ListWidget(xtree.XTreeWidget):
	stuffSelected = QtCore.Signal(list)

	def selectedData(self):
		return [it.data(0, Qt.EditRole) for it in self.selectedItems()]

	def selectionChanged(self, *itemSelection):
		self.stuffSelected.emit(self.selectedData())

class TakeList(ListWidget):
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
				[item.setForeground(i, QtGui.QColor('grey')) for i in range(3)]
			item.setSelected(t['code'] in currentSelection)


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


class wsldkskjdkjskdjksjdjskdjks:

	def set_force_launch(self, state):
		if state:
			reply = QtGui.QMessageBox.question(self.gui.centralwidget,
											   'DragonSlayer',
											   ('Are you sure you want to enable killing DragonFrame in order to launch takes more quickly?'
												' DragomnFrame auto saves every minute, so this is usually safe'),
											   QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
											   QtGui.QMessageBox.No)
			if reply==QtGui.QMessageBox.No:
				self.gui.cb_force_launch.blockSignals(True)
				self.gui.cb_force_launch.setChecked(False)
				return


	def _validate_xsheet(self, xsheet_path):
		if not self._showDialogs:
			return True
		self._log.debug('')
		# todo: also check audio
		if not xsheet_path.exists():
			message =(
				"Could not find any X-Sheet take in the expected location:\n%s"
				"\n\nIf you create the take, you'll have to create any required "
				"X-Sheet data in the actual animation take."
				"\n\nAre you sure you want to continue?") % xsheet_path

			ask = QtGui.QMessageBox.question(self, 'Missing Xsheet',
											 message,
											 QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
											 QtGui.QMessageBox.Yes)
			if ask == QtGui.QMessageBox.No:
				return False
		return True

	def set_status(self, status):
		if status in ('omt','rej'):
			import qshot.api.take as api_take
			take = self.form.current_take
			if not take:
				QtGui.QMessageBox.information(self, 'Error',
											  'Please select a take first',
											  QtGui.QMessageBox.Ok)
				return
			api.update_take(take, status = status)
			self.take_saved.emit(take)
		elif status=='apr':
			take_commands.ApproveShoot(self.CURRENT_SHOT, widget=self)
			self.shoot_approved.emit()
		elif status=='fin':
			take_commands.FinishShoot(self.CURRENT_SHOT, widget=self)
			self.shoot_finished.emit()

	def dragon_launch(self, what, kill_dragon=None):
		if not what:
			if not self.current_take:
				what = 'Shot'

		if what=='Shot':
			path = self.DADDY.get_paths()['scene_dir']
		else:
			path = self.DADDY.get_paths()['take_dir']

		if not path.exists():
			QtGui.QMessageBox.warning(self.gui.centralwidget, 'Error',
									  'Cannot find %s.\nMaybe the take hasnt been created yet?'%path,
									  QtGui.QMessageBox.Ok)
		else:
			if kill_dragon is None:
				kill_dragon = self.gui.cb_force_launch.isChecked()

			dragon_running = 'Dragonframe.exe' in subprocess.check_output('TASKLIST')
			if dragon_running:
				if kill_dragon:
					shot_actions.kill_dragonframe()
				else:
					QtGui.QMessageBox.warning(self.gui.centralwidget, 'DragonFrame already running',
											  ("Cannot launch a take in DragonFrame as long as it is already running."
											   " You can choose to kill it before launching the next take by enabling 'Force Launch'."),
											  QtGui.QMessageBox.Ok)
					return

			version = self.form.gui.combo_dragonframe_version.currentText()
			if version=='DragonFrame 4':
				subprocess.Popen(r'"C:\Program Files\DZED\Dragonframe 4\Dragonframe.exe" "%s"' % path)
			else:
				subprocess.Popen(r'"C:\Program Files (x86)\DZED\Dragonframe\Dragonframe.exe" "%s"' % path)

	def set_force_launch(self, state):
		if state:
			reply = QtGui.QMessageBox.question(self.gui.centralwidget,
											   'DragonSlayer',
											   ('Are you sure you want to enable killing DragonFrame in order to launch takes more quickly?'
												' DragomnFrame auto saves every minute, so this is usually safe'),
											   QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
											   QtGui.QMessageBox.No)
			if reply==QtGui.QMessageBox.No:
				self.gui.cb_force_launch.blockSignals(True)
				self.gui.cb_force_launch.setChecked(False)
				return

##		def _statusButton_setChecked(self, what, state):
##			self.statusButtons[what].blockSignals(True)
##			self.statusButtons[what].setChecked(state)
##			self.statusButtons[what].blockSignals(False)
##
##		def _on_statusButton_clicked(self, what):
##			if not self.current_take and what in ('apr','rej'):
##				self._statusButton_setChecked(what, False)
##				QtGui.QMessageBox.information(self.gui.centralwidget, 'Error',
##											  'Please select a take first',
##											  QtGui.QMessageBox.Ok)
##				return
##			self._on_statusButton_clicked.emit(what)
##
##		def set_status_buttons(self, what):
##			shot, take, shoot_task = self.DADDY.CURRENT_SHOT, self.current_take
##			shoot_task = [t for t in shot.tasks if t.step=='shoot']
##
##			self._statusButton_setChecked('omt', take and take.status=='omt')
##			self._statusButton_setChecked('rej', take and take.status=='rej')
##			self._statusButton_setChecked('apr', shoot_task and shoot_task[0].status=='apr')
##			self._statusButton_setChecked('fin', shoot_task and shoot_task[0].status=='fin')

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