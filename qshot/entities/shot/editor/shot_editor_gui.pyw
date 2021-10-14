"""
Demonstrates use of ``dataSetter`` methods to control how data is displayed in the grid.
"""
import os, sys, time
import imp
import datetime as dt
import uuid
from random import randint

tm = time.time()

if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()


import qshot.lib.debug
import qshot.icons2 as qicons
from qshot import constants as c
from qshot.qt import QtGui, Qt, QtCore
import qshot.core
from qshot.qgrid3.controller import Controller
import qshot.qt.qtwidgets2 as qtw
from qshot.gui.widgets.projectmenu import ProjectMenuButton2
from qshot.qt.widgets.separator import Separator
from qshot.entities.shot.editor import shot_editor

class ShotEditorGui(QtGui.QDialog):

	def __init__(self, parent=None, project=None, sequence=None):
		super(ShotEditorGui, self).__init__(parent)
		self.setWindowTitle('Shot Editor')
		#self.project = api.resolve_entity('Project', project)
		self.app = qshot.core.Application(id_2018=['QgridDemos','Demo/demo_create_shots'])
		self.app.window = self
		self.shots = None
		isinstance(self.shots, shot_editor.ShotList)
		with qtw.VBoxLayout(self) as layout:
			self.toolBar = ToolBar(self, project, sequence)
			self.toolBar.selectedSequence.connect(self.setSequence)
			layout.addWidget(self.toolBar)
			with qtw.HBoxLayout() as hlayout:
				self.grid = self._buildGrid()
				hlayout.addWidget(self.grid.gridView)
				self.commandPanel = self._buildCommandPanel()
				hlayout.addWidget(self.commandPanel)
			self.submitButton = qtw.PushButton('Submit to Qshot', height=30, enabled=True)
		for k, w in self.__dict__.items():
			if hasattr(w, 'setObjectName'):
				w.setObjectName(k)

		self.refresh()
		return

	def _buildGrid(self):
		grid = Controller(None,
                          APPX = self.app,
                          objectName2018 = 'qgrid_datasetters',
                          thumbnailRatio = 1.77777777,
                          columnConfig = [
                              {'code': ' ', 'nicename': ' ', 'width':15, 'hidden':True, 'private':True},
                              #{'code': 'thumbnail',    'datatype': 'filmstrip', 'editable': False, 'width':40},
                              {'code': 'id',           'datatype': 'int',       'editable': False, 'width': 60, 'hidden': True},
                              {'code': 'code',         'datatype': 'str',       'editable': False, 'nicename': 'Name','width': 80},
                              {'code': 'cut_duration', 'datatype': 'int',       'editable': True,  'nicename': 'Frames', 'singleClick': True},
                              {'code': 'cut_in',       'datatype': 'int',       'editable': False, 'width': 50},
                              {'code': 'cut_out',      'datatype': 'int',       'editable': False, 'width': 50},
                              {'code': '..', 'nicename': ' ', 'width': 20},
                              {'code': 'status',        'datatype': 'str', 'editable': False, }
                          ])
		grid.signal_modelDataEdited.connect(self.dataUpdated)
		grid.signal_afterGridSelectionChanged.connect(self.refresh)
		return grid

	def _buildCommandPanel(self):
		panel = CommandPanel(self)
		panel.addShot.connect(self.addShot)
		panel.removeShot.connect(self.removeShots)
		panel.updateCuts.connect(self.updateCuts)
		return panel

	def addShot(self):
		self.shots.add_shots()
		self.setShots(self.shots)

	def removeShots(self):
		slected = self.grid.selectedData()
		self.shots.remove_shots(slected)
		self.setShots(self.shots)

	def updateCuts(self, startFrame):
		if startFrame == -1:
			QtGui.QMessageBox.warning(self, 'Start Frame', 'Please set Start Frame', QtGui.QMessageBox.Ok)
			return
		slected = self.grid.selectedData()
		if any([ s['cut_duration'] < 1 for s in slected ]):
			QtGui.QMessageBox.warning(self, 'Cuts a bit short maybe?', 'Some of the selected shots are 0 frames', QtGui.QMessageBox.Ok)
			return
		self.shots.apply_shot_lengths(startFrame, slected)
		self.setShots(self.shots)

	def setStatus(self, status):
		slected = self.grid.selectedData()
		self.shots.set_status(slected, status)
		self.setShots(self.shots)

	def dataUpdated(self, args):
		self.shots.update(args['rows'], args['column'], args['value'])
		self.setShots(self.shots)

	def setSequence(self, seq):
		self

	def setShots(self, shots):
		for s in shots:
			s['created'] = s['id'] > -1

		self.shots = shots
		self.grid._loadGrid(shots)
		self.refresh()

	def refresh(self):
		self.commandPanel.refresh(self.shots, self.grid.selectedData())


class ToolBar(QtGui.QWidget):
	selectedSequence = QtCore.Signal(object)

	def __init__(self, parent, project = None, sequence = None):
		super(ToolBar, self).__init__(parent)
		with qtw.VBoxLayout(self) as layout:
			with qtw.HBoxLayout() as toolBarLayout:
				self.projectButton = ProjectMenuButton2(self)
				self.projectButton.changed.connect(self.changedProject)
				toolBarLayout.addWidget(self.projectButton)

				self.seqLabel = qtw.Label('Sequence', enabled=False)
				self.seqCombo = QtGui.QComboBox(self)#, enabled=False)
				self.seqCombo.currentIndexChanged.connect(self._changedSequence)
				self.seqCombo.setMaximumWidth(100)
				self.seqCombo.view().setMinimumWidth(250)
				self.seqCombo.view().setMinimumHeight(200)
				toolBarLayout.addWidget(self.seqCombo)

				self.createLabel = qtw.PushButton('Create New Sequence', icon=qicons.shotgun.Shot.QIcon, enabled=False)
				toolBarLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum))
				qshot.lib.debug.build_reload_button(self, parentLayout=toolBarLayout)
		if project:
			self.projectButton.setProject(project)

	def changedProject(self, project):
		for w in (self.seqLabel, self.seqCombo, self.createLabel):
			w.setEnabled(False)

		from qshot import api
		seqs = api.find('Sequence', project_id=project['id'])

		self.seqCombo.model().blockSignals(True)
		self.seqCombo.clear()

		for q in sorted(seqs, key=lambda x: x['code']):
			if '-----' in q['code']:
				continue
			text = u'{code} - {title}'.format(**q) if q['title'] else q['code']
			#it = QtGui.QStandardItem(text)
			#it.setText(text)
			#it.setData(q, Qt.UserRole)
			#self.seqCombo.model().appendRow(it)
			self.seqCombo.addItem(qicons.shotgun.Sequence.QIcon, text, q)

		for w in (self.seqLabel, self.seqCombo, self.createLabel):
			w.setEnabled(True)
		self.seqCombo.model().blockSignals(False)
		self.seqCombo.model().layoutChanged.emit()

	def _changedSequence(self, rowNum):
		m = self.seqCombo.model()
		index = m.index(rowNum, 0)
		seq = self.seqCombo.model().data(index, Qt.UserRole)
		self.selectedSequence.emit(seq)


class CommandPanel(QtGui.QWidget):
	addShot = QtCore.Signal()
	removeShot = QtCore.Signal()
	updateCuts = QtCore.Signal(int)

	def __init__(self, parent):
		super(CommandPanel, self).__init__(parent)
		self.setMinimumWidth(260)
		with qtw.VBoxLayout(self) as self.mainLayout:
			self.buildPanel()
		self.setContentsMargins(9, 0, 9, 0)
		self.mainLayout.setContentsMargins(0, 0, 0, 0)

	def buildPanel(self):
		self.addShotButton = qtw.PushButton(self, 'Add Shot', clicked=self.addShot, extra={'_enableWhenNoSelection': True})
		self.removeShotButton = qtw.PushButton(self, 'Remove Shot', clicked=self.removeShot, extra={'_labelTemplate': 'Remove {count} Shot{s}'})
		self.mainLayout.addWidget(Separator(self))
		labelText = 'Update Cut In/Out on {count} shot{s}:'
		self.updateCutsLabel = qtw.Label(self, labelText, extra={'_labelTemplate': labelText})
		with qtw.HBoxLayout() as lay:
			self.startFrameLabel = qtw.Label(self, 'Start on frame')
			self.startFrame = qtw.SpinBox(self, minimum=0, maximum=999999, value=0)
		self.applySYSYSY = qtw.PushButton(self, 'Apply In/Out Changes', clicked=lambda : self.updateCuts.emit(self.startFrame.value()))
		self.mainLayout.addWidget(Separator(self))
		self.mainLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Expanding))
		qtw.PushButton('Create Maya Anim File', icon=qicons.qshot.maya_create_plus.QIcon, enabled=1)
		qtw.PushButton('Create Maya Light File', icon=qicons.qshot.maya_create_plus.QIcon, enabled=1)

	def refresh(self, shots, selectedShots):
		count = len(selectedShots)
		s = '' if count == 1 else 's'
		for w in self.__dict__.values():
			if isinstance(w, (QtGui.QPushButton, QtGui.QLabel, QtGui.QSpinBox)) and not hasattr(w, '_enableWhenNoSelection'):
				w.setEnabled(count > 0)
			if hasattr(w, '_labelTemplate'):
				w.setText(w._labelTemplate.format(**locals()))

		if selectedShots:
			selectedExistingShots = any([ s['created'] for s in selectedShots ])
			self.removeShotButton.setEnabled(not selectedExistingShots)


def run(parent = None):
	if not parent:
		qapp = QtGui.QApplication([])
	dialog = ShotEditorGui(parent)
	dialog.show()

	data = [{'code': u'q666.0_s001.0', 'status': 'Exists', '_thumbnail': u"{'filmstrip_sizes': '320', 't-rev': '3.4.4-beta4', 'f-rev': '3.4.4-beta4', 'thumbnail_sizes': '64,128,240,320,512,720', 'thumbnail_created_at': u'2021-09-14 03:42:09.044000', 'filmstrip_path': u'S:/pipeline/qshot_storage2/thumbnails/jul21/Version/192000/192135/q666.0_s001.0_filmstrip_%i.jpg', 'source_in': 1042L, 'filmstrip_framenums': [1042, 1044, 1046, 1048, 1050, 1052], 'source': u'Q:/cubus/2021_jul21/output/render/q666.0/shots/q666.0_s001.0/main-v008/q666.0_s001.0-main-v008.%05d.exr', 'ext': u'exr', 'filmstrip_gapsize': 2, 'thumbnail_sourceframe': 1048, 'filmstrip_created_at': u'2021-09-14 03:42:09.044000', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/jul21/Version/192000/192135/q666.0_s001.0_thumbnail_%i.jpg', 'source_out': 1052L, 'filmstrip_frames': 6}",
             'cut_in': 666, 'cut_out': 1011L, 'cut_duration': 11L, 'id': 51058L},
            {'code': u'q666.0_s002.0', 'status': 'Exists', '_thumbnail': u"{'filmstrip_sizes': '320', 't-rev': '3.4.5g', 'f-rev': '3.4.5g', 'thumbnail_sizes': '64,128,240,320,512,720', 'thumbnail_created_at': u'2021-09-14 03:40:08.471000', 'filmstrip_path': u'S:/pipeline/qshot_storage2/thumbnails/jul21/Version/192000/192141/q666.0_s002.0_filmstrip_%i.jpg', 'source_in': 1145L, 'filmstrip_framenums': [1145, 1147, 1149, 1151, 1153, 1155], 'source': u'Q:/cubus/2021_jul21/output/render/q666.0/shots/q666.0_s002.0/main-v009/q666.0_s002.0-main-v009.%05d.exr', 'ext': u'exr', 'filmstrip_gapsize': 2, 'thumbnail_sourceframe': 1151, 'filmstrip_created_at': u'2021-09-14 03:40:08.471000', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/jul21/Version/192000/192141/q666.0_s002.0_thumbnail_%i.jpg', 'source_out': 1156L, 'filmstrip_frames': 6}", 'cut_in': 2001L, 'cut_out': 2012L, 'cut_duration': 12L, 'id': 51059L},
            {'code': u'q666.0_s003.0', 'status': 'Exists', '_thumbnail': u"{'filmstrip_sizes': '320', 't-rev': '3.4.5f', 'f-rev': '3.4.5f', 'thumbnail_sizes': '64,128,240,320,512,720', 'thumbnail_created_at': u'2021-09-14 03:39:36.663000', 'filmstrip_path': u'S:/pipeline/qshot_storage2/thumbnails/jul21/Version/192000/192136/q666.0_s003.0_filmstrip_%i.jpg', 'source_in': 1250L, 'filmstrip_framenums': [1250, 1252, 1254, 1256, 1258, 1260], 'source': u'Q:/cubus/2021_jul21/output/render/q666.0/shots/q666.0_s003.0/main-v008/q666.0_s003.0-main-v008.%05d.exr', 'ext': u'exr', 'filmstrip_gapsize': 2, 'thumbnail_sourceframe': 1256, 'filmstrip_created_at': u'2021-09-14 03:39:36.663000', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/jul21/Version/192000/192136/q666.0_s003.0_thumbnail_%i.jpg', 'source_out': 1260L, 'filmstrip_frames': 6}", 'cut_in': 3001L, 'cut_out': 3011L, 'cut_duration': 11L, 'id': 51060L},
            {'code': u'q666.0_s004.0', 'status': 'Exists', '_thumbnail': u"{'filmstrip_sizes': '320', 't-rev': '3.4.5f', 'f-rev': '3.4.5f', 'thumbnail_sizes': '64,128,240,320,512,720', 'thumbnail_created_at': u'2021-09-14 03:39:38.268000', 'filmstrip_path': u'S:/pipeline/qshot_storage2/thumbnails/jul21/Version/192000/192142/q666.0_s004.0_filmstrip_%i.jpg', 'source_in': 1354L, 'filmstrip_framenums': [1354, 1356, 1358, 1360, 1362, 1364], 'source': u'Q:/cubus/2021_jul21/output/render/q666.0/shots/q666.0_s004.0/main-v007/q666.0_s004.0-main-v007.%05d.exr', 'ext': u'exr', 'filmstrip_gapsize': 2, 'thumbnail_sourceframe': 1360, 'filmstrip_created_at': u'2021-09-14 03:39:38.268000', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/jul21/Version/192000/192142/q666.0_s004.0_thumbnail_%i.jpg', 'source_out': 1364L, 'filmstrip_frames': 6}", 'cut_in': 4001L, 'cut_out': 4011L, 'cut_duration': 11L, 'id': 51061L},
            {'code': u'q666.0_s005.0', 'status': 'Exists', '_thumbnail': u"{'filmstrip_sizes': '320', 't-rev': '3.4.4-beta4', 'f-rev': '3.4.4-beta4', 'thumbnail_sizes': '64,128,240,320,512,720', 'thumbnail_created_at': u'2021-09-14 03:42:14.545000', 'filmstrip_path': u'S:/pipeline/qshot_storage2/thumbnails/jul21/Version/192000/192140/q666.0_s005.0_filmstrip_%i.jpg', 'source_in': 1458L, 'filmstrip_framenums': [1458, 1460, 1462, 1464, 1466, 1468], 'source': u'Q:/cubus/2021_jul21/output/render/q666.0/shots/q666.0_s005.0/main-v007/q666.0_s005.0-main-v007.%05d.exr', 'ext': u'exr', 'filmstrip_gapsize': 2, 'thumbnail_sourceframe': 1464, 'filmstrip_created_at': u'2021-09-14 03:42:14.545000', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/jul21/Version/192000/192140/q666.0_s005.0_thumbnail_%i.jpg', 'source_out': 1468L, 'filmstrip_frames': 6}", 'cut_in': 5001L, 'cut_out': 5011L, 'cut_duration': 11L, 'id': 51062L},
            {'code': u'q666.0_s006.0', 'status': 'Exists', '_thumbnail': u"{'filmstrip_sizes': '320', 't-rev': '3.4.5g', 'f-rev': '3.4.5g', 'thumbnail_sizes': '64,128,240,320,512,720', 'thumbnail_created_at': u'2021-09-14 03:40:24.836000', 'filmstrip_path': u'S:/pipeline/qshot_storage2/thumbnails/jul21/Version/192000/192143/q666.0_s006.0_filmstrip_%i.jpg', 'source_in': 1556L, 'filmstrip_framenums': [1556, 1558, 1560, 1562, 1564, 1566, 1568, 1570, 1572], 'source': u'Q:/cubus/2021_jul21/output/render/q666.0/shots/q666.0_s006.0/main-v009/q666.0_s006.0-main-v009.%05d.exr', 'ext': u'exr', 'filmstrip_gapsize': 2, 'thumbnail_sourceframe': 1564, 'filmstrip_created_at': u'2021-09-14 03:40:24.836000', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/jul21/Version/192000/192143/q666.0_s006.0_thumbnail_%i.jpg', 'source_out': 1572L, 'filmstrip_frames': 9}", 'cut_in': 6001L, 'cut_out': 6017L, 'cut_duration': 17L, 'id': 51063L}
            ]

	data = map(shot_editor.ShotRow, data)
	data = shot_editor.ShotList(data)
	dialog.setShots(data)
	dialog.grid._loadGrid(data)
	dialog.move(1000, 100)
	dialog.resize(700, 500)
	dialog.app.gui.apply_dark_scheme()
	dialog.show()
	print 'Show window in {0:.2f} sec'.format(time.time() - tm)
	if not parent:
		qapp.exec_()
if __name__=='__main__':
	run()