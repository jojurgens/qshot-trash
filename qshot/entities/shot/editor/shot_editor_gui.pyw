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
from qshot.entities.shot.editor import shot_editor

class ShotEditorGui(QtGui.QDialog):
	def __init__(self, parent=None):
		super(ShotEditorGui, self).__init__(parent)
		self.setWindowTitle('Shot Editor')
		#self.project = api.resolve_entity('Project', project)
		self.app = qshot.core.Application(id_2018=['QgridDemos','Demo/demo_create_shots'])
		self.app.window = self
		self.shots = None
		isinstance(self.shots, shot_editor.ShotList)

		self.grid = Controller(None,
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
		self.grid.signal_modelDataEdited.connect(self.dataUpdated)
		self.grid.signal_afterGridSelectionChanged.connect(self.refresh)

		with qtw.VBoxLayout(self) as layout:
			with qtw.HBoxLayout() as lay:
				qtw.PushButton('Create Sequence', icon=qicons.shotgun.Shot.QIcon, enabled=False)
				lay.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum))
				qtw.PushButton('Create Maya Anim File', icon=qicons.qshot.maya_create_plus.QIcon, enabled=False)
				qtw.PushButton('Create Maya Light File', icon=qicons.qshot.maya_create_plus.QIcon, enabled=False)
			layout.addWidget(self.grid.gridView)

			with qtw.HBoxLayout():
				self.removeShotButton = \
					qtw.PushButton(self, clicked=self.removeShots,
								   extra = {'_enableWhenSelection': True,
											'_labelTemplate': 'Remove {count} Shot{s}'})

				self.addRowButton = qtw.PushButton(self, 'Add Shot', clicked=self.addShot)

			widgetsBefore = self.__dict__.values()

			##with qtw.HBoxLayout() as lay:
			##	self.autoSetLabel = \
			##		qtw.Label(self, extra = {'_labelTemplate': 'Auto set length on {count} selected shot{s} to'})
            ##
			##	self.autoSetSpin = qtw.SpinBox(self, minimum=0, maximum=999999, value=24)
			##	self.autoSetLabel2 = qtw.Label(self, 'frames')
			##	self.autoSetButton = qtw.PushButton('Apply')
			##	lay.addItem(QtGui.QSpacerItem(1,1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum))

			##with qtw.HBoxLayout() as lay:
			##	self.updateCuts = qtw.PushButton('',
			##									 clicked = self.updateInOut,
			##									 extra = {'_labelTemplate': '  Update Cut In/Out on {count} selected shot{s}  '})
			##	self.startUpdateLabel = qtw.Label('Starting on frame')
			##	self.startUpdateSPin = qtw.SpinBox(self, minimum=0, maximum=999999, value=24)

			with qtw.HBoxLayout() as lay:
				labelText = '  Update Cut In/Out on {count} selected shot{s}, starting on frame  '
				self.updateCuts = qtw.Label(self, extra = {'_labelTemplate': labelText})
				self.startUpdateSPin = qtw.SpinBox(self, minimum=0, maximum=999999, value=24)
				self.applySYSYSY = qtw.PushButton(self, 'Apply', clicked = self.updateInOut)

			for w in self.__dict__.values():
				if isinstance(w, QtGui.QWidget) and w not in widgetsBefore:
					w._enableWhenSelection = True

			self.submitButton = qtw.PushButton('Submit to Qshot', height=30, enabled=False)

			qshot.lib.debug.build_reload_button(self, parentLayout=layout)

		for k, w in self.__dict__.items():
			if hasattr(w, 'setObjectName'):
				w.setObjectName(k)

		self.refresh()

	def refresh(self, *swallow):
		slected = self.grid.selectedData()
		count = len(self.grid.selectedData())
		s = '' if count==1 else 's'

		for w in self.__dict__.values():
			if hasattr(w, '_enableWhenSelection'):
				w.setEnabled(count > 0)
				print '_enableWhenSelection', w.objectName()
			if hasattr(w, '_labelTemplate'):
				w.setText(w._labelTemplate.format(**locals()))

		if count:
			lastUnselectedFrame = min([s['cut_in'] for s in self.shots])
			slected = [x['id'] for x in slected]

			for row in self.grid.sourceData():
				if row['id'] in slected:
					break
				else:
					lastUnselectedFrame = row['cut_out'] + 1
			self.startUpdateSPin.setValue(lastUnselectedFrame)

	def setShots(self, shots):
		self.shots = shots
		self.grid._loadGrid(shots)

	def addShot(self):
		self.shots.add_shots()
		self.setShots(self.shots)

	def removeShots(self):
		slected = self.grid.selectedData()
		self.shots.remove_shots(slected)
		self.setShots(self.shots)

	def updateInOut(self):
		slected = self.grid.selectedData()
		startFrame = self.startUpdateSPin.value()
		self.shots.apply_shot_lengths(startFrame, slected)
		self.setShots(self.shots)

	def setStatus(self, status):
		slected = self.grid.selectedData()
		self.shots.set_status(slected, status)
		self.setShots(self.shots)

	def dataUpdated(self, args):
		self.shots.update(args['rows'], args['column'], args['value'])
		self.setShots(self.shots)

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	dialog = ShotEditorGui()
	dialog.show()

	#shots = api.find('Shot', projectname='jul21', seqname='q666.0')
	#data = []
	#for s in shots:
	#	data.append({k: s[k] for k in ('id', 'code', '_thumbnail',
	#								   'cut_in', 'cut_out', 'cut_duration')})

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

	dialog.move(1000,100)
	dialog.resize(430,500)
	dialog.app.gui.apply_dark_scheme()
	dialog.show()

	print 'Show window in {0:.2f} sec'.format(time.time()-tm)

	qapp.exec_()
