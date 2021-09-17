"""
Demonstrates use of ``dataSetter`` methods to control how data is displayed in the grid.
"""
import time
import datetime as dt
import uuid
from random import randint

tm = time.time()

import _bootstrap
##from qshot import api
import qshot.lib.debug
from qshot import constants as c
from qshot.qt import QtGui, Qt, QtCore
import qshot.core
from qshot.qgrid3.controller import Controller
from qshot.qgrid3.model import TreeModel
from qshot.qgrid3.columns import Column
import qshot.qt.qtwidgets2 as qtw

def _now():
	return dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S')

from UserList import UserList
class ShotList(UserList):
	pass

class ShotRow(object):
	def __init__(self, data):
		self.__dict__ = data
	def __getitem__(self, key):
		return self.__dict__[key]

class ShotEditorModel(TreeModel):
	"""Custom version of qgrid model, to hadk into the save system"""
	def setData(self, index, newValue, role):
		self._log.debug('')

##		if self.DESTROYED:
##			qshot.RAISE_HELL('object is destroyed')

		item = index.internalPointer()
		if item.isGroupingRow:
			return

		rowObjectX = item.rowObject
		rowDataX = rowObjectX._rowSourceData18
		colConfigX = self.COLUMNS.get(index.column())

		if rowDataX[colConfigX.code] == newValue:
			self._log.debug('Data not changed. Abort setting model data')
			return

		if hasattr(colConfigX, 'validateColumn'):
			success, newValue, msg = colConfigX.validateColumn(self._controller.parent(),
			                                                   rowDataX, newValue)
			if not success:
				self._log.debug('Column validation failed')
				return

		"""
		The model is NOT updated here, as would be the usual Qt workflow.
		Instead, the model.modelDataEdited signal is picked up by
		entity_grid.Grid._onDataChanged(), which calls App.set_column_value().
		The result is passed on to GridUpdater.updateChangedColumn().

		In the future we should reimplement normal updating of the model here,
		to make it work outside Qshot
		"""
		self.modelDataEdited.emit({'column': colConfigX.code,
		                           'rows':   [rowDataX],
		                           'value':  newValue,
		                           'caller': 'Model.setData'})



class ShotEditor(QtGui.QDialog):
	def __init__(self, parent=None):
		super(ShotEditor, self).__init__(parent)
		#self.project = api.resolve_entity('Project', project)
		self.app = qshot.core.Application(id_2018=['QgridDemos','Demo/demo_create_shots'])
		self.app.window = self

		self.grid = Controller(None,
							   APPX = self.app,
							   objectName2018 = 'qgrid_datasetters',
							   #sort2016 = 'c',
							   thumbnailRatio = 1.77777777,
							   classes = {'Model': ShotEditorModel},
							   columnConfig = [
								   {'code': ' ', 'nicename': ' ', 'width':15, 'hidden':True, 'private':True},
								   {'code': 'thumbnail',    'datatype': 'filmstrip', 'editable': False, 'width':40},
								   {'code': 'id',           'datatype': 'int',       'editable': False, 'width': 60},
								   {'code': 'code',         'datatype': 'str',       'editable': False, 'nicename': 'Name','width': 80},
								   {'code': 'cut_duration', 'datatype': 'int',       'editable': True,  'nicename': 'Frames', 'singleClick': True},
								   {'code': 'cut_in',       'datatype': 'int',       'editable': False, 'width': 50},
								   {'code': 'cut_out',      'datatype': 'int',       'editable': False, 'width': 50},
								   {'code': '..', 'nicename': ' ', 'width': 20},
								   {'code': 'status',        'datatype': 'str', 'editable': False, }
							   ])
		self.grid.signal_modelDataEdited.connect(self.dataUpdated)

		with qtw.VBoxLayout(self) as layout:
			layout.addWidget(self.grid.gridView)
			with qtw.HBoxLayout() as layout2:
				updateRows1 = qtw.PushButton(self, 'Update Rows 1',
											 clicked=self.updateRows)
				qtw.Label('Row 2 text:')
				text = qtw.LineEdit(self, text='Hello',
									textChanged = self.updateRows2,
									placeholderText='Row 2 value')
			with qtw.HBoxLayout() as layout2:
				addRow = qtw.PushButton(self, 'Add Row',
										clicked=self.addRow)
				removeRow = qtw.PushButton(self, 'Remove Row',
										   clicked=self.removeRow)
			qshot.lib.debug.build_reload_button(self, parentLayout=layout )

	def dataUpdated(self, *args):
		self

	def updateRows(self):
		rows = []
		for row in (grid.selectedData() or DATA):
			rows.append({'id': row['id'], 'a': _now()})
		grid._gridUpdateRows(rows)

	def updateRows2(self, value):
		rows = []
		for row in (grid.selectedData() or DATA):
			rows.append({'id': row['id'], 'b': value})
		grid._gridUpdateRows(rows)

	def addRow(self):
		# find currently highest shot number
		rows = self.grid.sourceData()
		names = [s['code'] for s in self.grid.sourceData()]
		highest = sorted(names)[-1]
		next_num = int(highest[8:11]) + 1
		#from qshot.config import naming
		#from qshot.api.shot import get_next_shotnumber
		#naming.shotnum(next_num)
		seq = self.grid.sourceData()[0]['code'].split('_')[0]
		new = '%s_s%03d.0' % (seq, next_num)

		id = min([x['id'] for x in rows])
		if id > 0:
			id = -1
		else:
			id -= 1
		#global COUNT
		row = {'id': id, 'code': new, 'status': 'NOT Created',
			   'cut_in': 0, 'cut_out': 0, 'cut_duration': 0, '_thumbnail': ''}
		#COUNT += 1
		self.grid._gridUpdateRows([row], insertNew=True)

	def removeRow(self):
		# Todo: Implement this as a method on qgrid
		selectedRows = [idx.row() for idx in self.selectedIndexes()]
		for row in sorted(set(selectedRows), reverse=True):
			self.grid.DATA.gridRows18.pop(selectedRows[0])
			self.grid._onDisplayDataBuilt(self.grid.DATA)
			QtGui.QApplication.processEvents()
			time.sleep(0.01)

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	dialog = ShotEditor()
	dialog.show()

	#shots = api.find('Shot', projectname='jul21', seqname='q666.0')
	#data = []
	#for s in shots:
	#	data.append({k: s[k] for k in ('id', 'code', '_thumbnail',
	#								   'cut_in', 'cut_out', 'cut_duration')})

	data = [{'code': u'q666.0_s001.0', 'status': 'Created', '_thumbnail': u"{'filmstrip_sizes': '320', 't-rev': '3.4.4-beta4', 'f-rev': '3.4.4-beta4', 'thumbnail_sizes': '64,128,240,320,512,720', 'thumbnail_created_at': u'2021-09-14 03:42:09.044000', 'filmstrip_path': u'S:/pipeline/qshot_storage2/thumbnails/jul21/Version/192000/192135/q666.0_s001.0_filmstrip_%i.jpg', 'source_in': 1042L, 'filmstrip_framenums': [1042, 1044, 1046, 1048, 1050, 1052], 'source': u'Q:/cubus/2021_jul21/output/render/q666.0/shots/q666.0_s001.0/main-v008/q666.0_s001.0-main-v008.%05d.exr', 'ext': u'exr', 'filmstrip_gapsize': 2, 'thumbnail_sourceframe': 1048, 'filmstrip_created_at': u'2021-09-14 03:42:09.044000', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/jul21/Version/192000/192135/q666.0_s001.0_thumbnail_%i.jpg', 'source_out': 1052L, 'filmstrip_frames': 6}",
			 'cut_in': 1001L, 'cut_out': 1011L, 'cut_duration': 11L, 'id': 51058L},
			{'code': u'q666.0_s002.0', 'status': 'Created', '_thumbnail': u"{'filmstrip_sizes': '320', 't-rev': '3.4.5g', 'f-rev': '3.4.5g', 'thumbnail_sizes': '64,128,240,320,512,720', 'thumbnail_created_at': u'2021-09-14 03:40:08.471000', 'filmstrip_path': u'S:/pipeline/qshot_storage2/thumbnails/jul21/Version/192000/192141/q666.0_s002.0_filmstrip_%i.jpg', 'source_in': 1145L, 'filmstrip_framenums': [1145, 1147, 1149, 1151, 1153, 1155], 'source': u'Q:/cubus/2021_jul21/output/render/q666.0/shots/q666.0_s002.0/main-v009/q666.0_s002.0-main-v009.%05d.exr', 'ext': u'exr', 'filmstrip_gapsize': 2, 'thumbnail_sourceframe': 1151, 'filmstrip_created_at': u'2021-09-14 03:40:08.471000', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/jul21/Version/192000/192141/q666.0_s002.0_thumbnail_%i.jpg', 'source_out': 1156L, 'filmstrip_frames': 6}", 'cut_in': 2001L, 'cut_out': 2012L, 'cut_duration': 12L, 'id': 51059L},
			{'code': u'q666.0_s003.0', 'status': 'Created', '_thumbnail': u"{'filmstrip_sizes': '320', 't-rev': '3.4.5f', 'f-rev': '3.4.5f', 'thumbnail_sizes': '64,128,240,320,512,720', 'thumbnail_created_at': u'2021-09-14 03:39:36.663000', 'filmstrip_path': u'S:/pipeline/qshot_storage2/thumbnails/jul21/Version/192000/192136/q666.0_s003.0_filmstrip_%i.jpg', 'source_in': 1250L, 'filmstrip_framenums': [1250, 1252, 1254, 1256, 1258, 1260], 'source': u'Q:/cubus/2021_jul21/output/render/q666.0/shots/q666.0_s003.0/main-v008/q666.0_s003.0-main-v008.%05d.exr', 'ext': u'exr', 'filmstrip_gapsize': 2, 'thumbnail_sourceframe': 1256, 'filmstrip_created_at': u'2021-09-14 03:39:36.663000', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/jul21/Version/192000/192136/q666.0_s003.0_thumbnail_%i.jpg', 'source_out': 1260L, 'filmstrip_frames': 6}", 'cut_in': 3001L, 'cut_out': 3011L, 'cut_duration': 11L, 'id': 51060L},
			{'code': u'q666.0_s004.0', 'status': 'Created', '_thumbnail': u"{'filmstrip_sizes': '320', 't-rev': '3.4.5f', 'f-rev': '3.4.5f', 'thumbnail_sizes': '64,128,240,320,512,720', 'thumbnail_created_at': u'2021-09-14 03:39:38.268000', 'filmstrip_path': u'S:/pipeline/qshot_storage2/thumbnails/jul21/Version/192000/192142/q666.0_s004.0_filmstrip_%i.jpg', 'source_in': 1354L, 'filmstrip_framenums': [1354, 1356, 1358, 1360, 1362, 1364], 'source': u'Q:/cubus/2021_jul21/output/render/q666.0/shots/q666.0_s004.0/main-v007/q666.0_s004.0-main-v007.%05d.exr', 'ext': u'exr', 'filmstrip_gapsize': 2, 'thumbnail_sourceframe': 1360, 'filmstrip_created_at': u'2021-09-14 03:39:38.268000', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/jul21/Version/192000/192142/q666.0_s004.0_thumbnail_%i.jpg', 'source_out': 1364L, 'filmstrip_frames': 6}", 'cut_in': 4001L, 'cut_out': 4011L, 'cut_duration': 11L, 'id': 51061L},
			{'code': u'q666.0_s005.0', 'status': 'Created', '_thumbnail': u"{'filmstrip_sizes': '320', 't-rev': '3.4.4-beta4', 'f-rev': '3.4.4-beta4', 'thumbnail_sizes': '64,128,240,320,512,720', 'thumbnail_created_at': u'2021-09-14 03:42:14.545000', 'filmstrip_path': u'S:/pipeline/qshot_storage2/thumbnails/jul21/Version/192000/192140/q666.0_s005.0_filmstrip_%i.jpg', 'source_in': 1458L, 'filmstrip_framenums': [1458, 1460, 1462, 1464, 1466, 1468], 'source': u'Q:/cubus/2021_jul21/output/render/q666.0/shots/q666.0_s005.0/main-v007/q666.0_s005.0-main-v007.%05d.exr', 'ext': u'exr', 'filmstrip_gapsize': 2, 'thumbnail_sourceframe': 1464, 'filmstrip_created_at': u'2021-09-14 03:42:14.545000', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/jul21/Version/192000/192140/q666.0_s005.0_thumbnail_%i.jpg', 'source_out': 1468L, 'filmstrip_frames': 6}", 'cut_in': 5001L, 'cut_out': 5011L, 'cut_duration': 11L, 'id': 51062L},
			{'code': u'q666.0_s006.0', 'status': 'Created', '_thumbnail': u"{'filmstrip_sizes': '320', 't-rev': '3.4.5g', 'f-rev': '3.4.5g', 'thumbnail_sizes': '64,128,240,320,512,720', 'thumbnail_created_at': u'2021-09-14 03:40:24.836000', 'filmstrip_path': u'S:/pipeline/qshot_storage2/thumbnails/jul21/Version/192000/192143/q666.0_s006.0_filmstrip_%i.jpg', 'source_in': 1556L, 'filmstrip_framenums': [1556, 1558, 1560, 1562, 1564, 1566, 1568, 1570, 1572], 'source': u'Q:/cubus/2021_jul21/output/render/q666.0/shots/q666.0_s006.0/main-v009/q666.0_s006.0-main-v009.%05d.exr', 'ext': u'exr', 'filmstrip_gapsize': 2, 'thumbnail_sourceframe': 1564, 'filmstrip_created_at': u'2021-09-14 03:40:24.836000', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/jul21/Version/192000/192143/q666.0_s006.0_thumbnail_%i.jpg', 'source_out': 1572L, 'filmstrip_frames': 9}", 'cut_in': 6001L, 'cut_out': 6017L, 'cut_duration': 17L, 'id': 51063L}
			]
	data = map(ShotRow, data)
	data = ShotList(data)

	dialog.grid._loadGrid(data)

	dialog.move(1000,100)
	dialog.resize(600,600)
	dialog.app.gui.apply_dark_scheme()
	dialog.show()

	print 'Show window in {0:.2f} sec'.format(time.time()-tm)

	qapp.exec_()
