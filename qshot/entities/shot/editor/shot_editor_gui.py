"""
Demonstrates use of ``dataSetter`` methods to control how data is displayed in the grid.
"""
from __future__ import print_function
import os, time
import imp

tm = time.time()

if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()

import qshot
from qshot.qsix import reload, basestring

from qshot import api
from qshot.lib.qdebug import widgets as qdebug_widgets
import qshot.icons2 as qicons
from qshot.qt import QtGui, Qt, QtCore, set_windows_app_id
import qshot.core
from qshot.qgrid.controller import Controller
import qshot.qt.qtwidgets2 as qtw
from qshot.gui.widgets.projectmenu import ProjectMenuButton

from qshot.qt.widgets.separator import Separator

from qshot.entities.shot.editor import shot_editor
reload(shot_editor)

# FixMe: ShotController should init gui. not other way around
# This whole thing is completely upside down

def _checkSelected(func):
	def wrapper(shotEditor, *args, **kwargs):
		if shotEditor._checkSeqSelected():
			return func(shotEditor, *args, **kwargs)
	return wrapper

class ShotEditorGui(QtGui.QDialog):
	savedShots = QtCore.Signal(list)
	createdSequence = QtCore.Signal(object)
	selectedSequence = QtCore.Signal(object)


	def __init__(self, parent=None, project=None, sequence=None, showToolBar=True):
		super(ShotEditorGui, self).__init__(parent)
		set_windows_app_id('ShotEditorGui')
		self.setWindowTitle('Shot Editor')
		self.setWindowIcon(qicons.shotgun.Shot.QIcon)
		#self.project = api.resolve_one('Project', project)
		self.app = qshot.core.Application(id_2018=['QgridDemos','Demo/demo_create_shots'])
		self.app.window = self

		self.shotController = None
		self._built = False
		isinstance(self.shotController, shot_editor.ShotList)

		with qtw.VBoxLayout(self) as layout:
			self.toolBar = ToolBar(self)
			self.toolBar.selectedProject.connect(self.setProject)
			self.toolBar.selectedSequence.connect(self.setSequence)
			self.toolBar.setVisible(showToolBar)
			layout.addWidget(self.toolBar)

			with qtw.HBoxLayout() as hlayout:
				self.grid = self._buildGrid()
				hlayout.addWidget(self.grid.gridView)
				self.commandPanel = self._buildCommandPanel()
				hlayout.addWidget(self.commandPanel)

		for k, w in self.__dict__.items():
			if hasattr(w, 'setObjectName'):
				w.setObjectName(k)

		if project:
			self.toolBar.projectButton.setProject(project)
		if sequence:
			self.toolBar.setSequence(sequence)
		self.refresh()
		self._built = True

	def _buildGrid(self):
		dev = 'dev' in __file__
		grid = ShotList(self, self.app)
		grid.signal_modelDataEdited.connect(self.dataUpdated)
		grid.signal_afterGridSelectionChanged.connect(self.refresh)
		return grid

	def _buildCommandPanel(self):
		panel = CommandPanel(self)
		panel.addShot.connect(self.addShot)
		panel.removeShot.connect(self.removeShots)
		panel.updateCuts.connect(self.updateCuts)
		panel.submitToQShot.connect(self.submitToQShot)
		return panel

	def setProject(self, project):
		self.project = project

	def setSequence(self, seq):
		self.sequence = seq
		#self.project = seq.project
		if seq:
			shots = api.find('Shot', project_id=self.project['id'],
			                 sequence_id=seq['id'], map_entity=False)
			self.setShots(shots)
			self.selectedSequence.emit(seq)
		else:
			self.shotController = None
			self.grid._loadGrid([])

	def setShots(self, shots):
		if shots and not isinstance(shots[0], dict):
			raise TypeError('shots not dict')
		#shotdata = [s.__dict__ for s in shots]
		self.shotController = shot_editor.ShotList(shots, self.project, self.sequence)
		self._updateShotListGui()

	@_checkSelected
	def addShot(self):
		self.shotController.add_shots()
		self._updateShotListGui()

	@_checkSelected
	def removeShots(self):
		slected = self.grid.selectedData()
		self.shotController.remove_shots(slected)
		self._updateShotListGui()

	@_checkSelected
	def updateCuts(self, startFrame):
		if startFrame == -1:
			QtGui.QMessageBox.warning(self, 'Start Frame', 'Please set Start Frame')
			return
		slected = self.grid.selectedData()
		if any([ s['cut_duration'] < 1 for s in slected ]):
			QtGui.QMessageBox.warning(
				self, 'Cuts a bit short maybe?',
				'Some of the selected shots are 0 frames'
			)
			return
		self.shotController.apply_shot_lengths(startFrame, slected)
		self._updateShotListGui()

	@_checkSelected
	def submitToQShot(self):
		changed_name = [s.orig_code for s in self.shotController
		                if s.code!=s.orig_code]
		if changed_name:
			msg = (
				"Are you sure that you want to rename %s? If any files exist"
				" on disk for this shot, this may lead to a lot of strange bugs "
				" and some rather annoyed coworkers. If the shot only exists"
				" in Qshot at this point, it's probably okay."
				% ', '.join(changed_name)
			)
			naggyNanny = QtGui.QMessageBox.question(
				self, 'Renaming shots', msg,
				QtGui.QMessageBox.Yes | QtGui.QMessageBox.No
			)
			if naggyNanny==QtGui.QMessageBox.No:
				return

		def error_callback(msg):
			QtGui.QMessageBox.warning(self, 'No No No', msg)

		self.shotController.submit(success_callback=self.reloadShotsHackThisWillHaveToDoDoForNow,
		                           error_callback=error_callback)

	@_checkSelected
	def setStatus(self, status):
		slected = self.grid.selectedData()
		self.shotController.set_status(slected, status)
		self._updateShotListGui()

	@_checkSelected
	def dataUpdated(self, args):
		self.shotController.update(args['rows'], args['column'], args['value'])
		self._updateShotListGui()

	def _updateShotListGui(self):
		self.grid._loadGrid(self.shotController)
		self.refresh()

	def refresh(self):
		self.commandPanel.refresh(self.shotController, self.grid.selectedData())

	@_checkSelected
	def reloadShotsHackThisWillHaveToDoDoForNow(self, *args, **kwargs):
		sequence = qshot.api.find_one('Sequence', id=self.sequence['id'])
		self.setSequence(sequence)
		self.savedShots.emit(self.shotController.data)

	def _checkSeqSelected(self):
		if not self.shotController is not None and self._built:
			QtGui.QMessageBox.warning(self, 'Nope', 'No sequence selected')
			return False
		return True



class ToolBar(QtGui.QWidget):
	selectedProject = QtCore.Signal(object)
	selectedSequence = QtCore.Signal(object)

	def __init__(self, parent):
		super(ToolBar, self).__init__(parent)
		with qtw.VBoxLayout(self) as layout:
			with qtw.HBoxLayout() as toolBarLayout:
				self.projectButton = ProjectMenuButton(self)
				self.projectButton.changed.connect(self._changedProject)
				toolBarLayout.addWidget(self.projectButton)

				self.seqLabel = qtw.Label('Sequence', enabled=False)
				self.seqCombo = QtGui.QComboBox(self)#, enabled=False)
				self.seqCombo.currentIndexChanged.connect(self._changedSequence)
				self.seqCombo.setMaximumWidth(100)
				self.seqCombo.view().setMinimumWidth(250)
				self.seqCombo.view().setMinimumHeight(200)
				toolBarLayout.addWidget(self.seqCombo)

				self.createSeqButt = qtw.PushButton('Create New Sequence',
				                                    clicked = self.createSequence,
				                                    icon=qicons.qshot.Sequence.QIcon, enabled=False)
				toolBarLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum))

				if qshot.database_config().test_db:
					qtw.Label('Test Database', styleSheet='color:red')
				qdebug_widgets.makeReloadButton(self, parentLayout=toolBarLayout)

	def setSequence(self, seq):
		if not isinstance(seq, basestring):
			seq = seq['code']
		model = self.seqCombo.model()
		for i in range(model.rowCount()):
			index = model.index(i, 0)
			seqdata = model.data(index, Qt.UserRole)
			if seqdata['code']==seq:
				self.seqCombo.setCurrentIndex(i)
				break

	def createSequence(self, *x):
		import qshot.gui.create_entities as cr
		dlg = cr.CreateSequence(self, None, project=self.project, closeWhenDone=True)
		dlg.after_save.connect(self._sequenceCreated)
		dlg.show()

	def _changedProject(self, project):
		self.project = project
		for w in (self.seqLabel, self.seqCombo, self.createSeqButt):
			w.setEnabled(False)

		from qshot import api
		seqs = api._gui_find('Sequence', project_id=project['id'], api2=0)

		self.seqCombo.model().blockSignals(True)
		self.seqCombo.clear()

		for q in sorted(seqs, key=lambda x: x['code']):
			if '-----' in q['code']:
				continue
			text = u'{code} - {title}'.format(**q) if q['title'] else q['code']
			it = QtGui.QStandardItem(text)
			it.setText(text)
			it.setData(q, Qt.UserRole)
			it.setIcon(qicons.qshot.Sequence.QIcon)
			self.seqCombo.model().appendRow(it)
			#self.seqCombo.addItem(qicons.qshot.Sequence.QIcon, text, q)

		for w in (self.seqLabel, self.seqCombo, self.createSeqButt):
			w.setEnabled(True)
		self.seqCombo.model().blockSignals(False)
		self.seqCombo.model().layoutChanged.emit()

		self.selectedProject.emit(project)
		self.selectedSequence.emit([])

	def _changedSequence(self, rowNum):
		if rowNum is None:
			rowNum = self.seqCombo.currentIndex()
		m = self.seqCombo.model()
		index = m.index(rowNum, 0)
		seq = self.seqCombo.model().data(index, Qt.UserRole)
		self.selectedSequence.emit(seq)

	def _sequenceCreated(self, seqs):
		if isinstance(seqs[0], qshot.sql.model.Sequence):
			qshot.RAISE_HELL('return type is record')
		# Absolute mess when creating new seqs
		# Hack to force a refresh of seq combo and selecting the new one AND setting shotController
		self._changedProject(self.project)
		self.setSequence(seqs[0])
		self.selectedSequence.emit(seqs[0])

import qshot.qt.style as qtstyle
class CommandPanel(QtGui.QWidget):
	addShot = QtCore.Signal()
	removeShot = QtCore.Signal()
	updateCuts = QtCore.Signal(int)
	submitToQShot = QtCore.Signal()

	def __init__(self, parent):
		super(CommandPanel, self).__init__(parent)
		self.setMinimumWidth(260)
		with qtw.VBoxLayout(self) as self.mainLayout:
			self.buildPanel()
		self.setContentsMargins(9, 0, 9, 0)
		self.mainLayout.setContentsMargins(0, 0, 0, 0)

	def buildPanel(self):
		self.addShotButton = qtw.PushButton(self, 'Add Shot',
											clicked=self.addShot,
											extra={'_enableWhenNoSelection': True},
											styleSheet=qtstyle.STYLESHEET.BUTTON_CSS['grey'])
		self.removeShotButton = qtw.PushButton(self, 'Remove Shot',
											   clicked=self.removeShot,
											   extra={'_labelTemplate': 'Remove {count} Shot{ss}'},
											   styleSheet=qtstyle.STYLESHEET.BUTTON_CSS['grey'])
		self.mainLayout.addWidget(Separator(self))
		labelText = 'Update Cut In/Out on {count} shot{ss}:'
		self.updateCutsLabel = qtw.Label(self, labelText,
										 extra={'_labelTemplate': labelText})
		with qtw.HBoxLayout() as lay:
			self.startFrameLabel = qtw.Label(self, 'Start on frame')
			self.startFrame = qtw.SpinBox(self, minimum=0,
										  maximum=999999, value=0)
		self.applyInOut = qtw.PushButton(self, 'Apply In/Out Changes',
										  clicked=lambda: self.updateCuts.emit(self.startFrame.value()),
										  styleSheet=qtstyle.STYLESHEET.BUTTON_CSS['grey'])
		self.mainLayout.addWidget(Separator(self))


		self.submitButton = qtw.PushButton('Submit to Qshot', height=30, enabled=False,
										   styleSheet=qtstyle.STYLESHEET.BUTTON_CSS['blue'],
		                                   clicked=self.submitToQShot)

		self.mainLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Expanding))
		qtw.PushButton('Create Maya Anim File',
					   icon=qicons.qshot.maya_create_plus.QIcon, enabled=1)
		qtw.PushButton('Create Maya Light File',
					   icon=qicons.qshot.maya_create_plus.QIcon, enabled=1)

	def refresh(self, shots, selectedShots):
		count = len(selectedShots)
		ss = '' if count == 1 else 's'

		for w in self.__dict__.values():
			if isinstance(w, (QtGui.QPushButton, QtGui.QLabel, QtGui.QSpinBox)) and not hasattr(w, '_enableWhenNoSelection'):
				w.setEnabled(count > 0)
			if hasattr(w, '_labelTemplate'):
				w.setText(w._labelTemplate.format(**locals()))

		if selectedShots:
			onlyNewSelected = not any([s['created'] for s in (selectedShots or [])])
		else:
			onlyNewSelected = False
		self.removeShotButton.setEnabled(onlyNewSelected)
		self.removeShotButton.setText('Remove %i shot%s' % (count, ss)
									  if onlyNewSelected else 'Remove 0 shots')

		changed = any([s['status']!='No change' for s in (shots or [])])
		self.submitButton.setEnabled(changed)

class ShotList(Controller):
	def __init__(self, parent, app):
		dev = False #'dev' in __file__
		columnConfig = [
		    {'code': ' ', 'nicename': ' ', 'width':15, 'hidden':True, 'private':True},
		    {'code': 'thumbnail',    'datatype': 'filmstrip', 'editable': False, 'width': 65},
		    {'code': 'id',           'datatype': 'int',       'editable': False, 'hidden': True},
		    {'code': 'code',         'datatype': 'str',       'editable': True,  'width': 95, 'nicename': 'Name'},
		    {'code': 'cut_duration', 'datatype': 'int',       'editable': True,  'nicename': 'Frames', 'singleClick': True},
		    {'code': 'cut_in',       'datatype': 'int',       'editable': False, 'width': 50},
		    {'code': 'cut_out',      'datatype': 'int',       'editable': False, 'width': 50},
		    {'code': '..', 'nicename': ' ', 'width': 20},
		    {'code': 'status',        'datatype': 'str', 'editable': False, },

		    {'code': 'orig_code',         'nicename': 'Orig Code',   'datatype': 'str',   'editable': False,  'width': 95, 'visible': dev, 'nicename': 'Orig Name', 'hidden': True},
		    {'code': 'orig_cut_duration', 'nicename': 'Orig Frames', 'datatype': 'int',   'editable': False,  'width': 50, 'visible': dev, 'nicename': 'Orig Frames', 'hidden': True},
		    {'code': 'orig_cut_in',       'nicename': 'Orig In',     'datatype': 'int',   'editable': False,  'width': 50, 'visible': dev, },
		    {'code': 'orig_cut_out',      'nicename': 'Orig Out',    'datatype': 'int',   'editable': False,  'width': 50, 'visible': dev, }]

		super(ShotList, self).__init__(parent,
		                               APPX = app,
		                               objectName2018 = 'ShotEditorGui',
		                               thumbnailRatio = 1.77777777,
		                               columnConfig = columnConfig)


def run(parent, project, sequence):
	#if not isinstance(sequence, basestring):
	#	sequence =
	if not parent:
		qapp = QtGui.QApplication([])
	dialog = ShotEditorGui(parent, project=project, sequence=sequence)
	dialog.show()


	dialog.move(1000, 100)
	dialog.resize(800, 500)
	if not parent:
		dialog.app.gui.apply_dark_scheme()
	dialog.show()
	print( 'Show window in {0:.2f} sec'.format(time.time() - tm))
	if not parent:
		qapp.exec_()
	else:
		return dialog

if __name__=='__main__':
	import _qshot_bootstrap
	parser = _qshot_bootstrap.global_argparse('database')
	args = parser.parse_args()
	run(None, project={'id': 1008,
	                   'code': 'kardemommeby',
	                   'name': 'Kardemommeby'},
	          sequence='q051.0')