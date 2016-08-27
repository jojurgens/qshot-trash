import time
import qshot
from qshot.qt import QtGui,QtCore,Qt
import qshot.entities.qgrid_entities as qgrid_entities
import qshot.config_tasks as conftasks
import qshot.icons2 as qicons
if qshot.QGRID1:
	import qshot.qgrid.data as qgrid_data
	import qshot.qgrid.delegates as qgrid_delegates
else:
	import qshot.qgrid2.data as qgrid_data
	import qshot.qgrid2.delegates as qgrid_delegates


class ProjectFilesIconCell(qgrid_data.Cell):

	def __init__(self, *args, **kwargs):
		self._steps = conftasks.get_steps_all()
		self.PIXMAP = {}
		super(ProjectFilesIconCell, self).__init__(*args, **kwargs)

	def setCellData(self):
		tm = time.time()

		code = self._columnConfig.code
		data = self._rowSourceData.get(code)
		self.value =  self.value_sort = self.value_display = data or ''

		img = None
		#if code=='status' and self._rowSourceData['closed']:
		#	img = _ICONS['status']['closed']
		if self.value:
			if code in ('code','name') \
			   and self._columnConfig.gridConfig['config_page']['page_type'] == 'PublishEvent':
				img = qicons.qshot.qpublish16
			elif code=='category':
				if data == 'Master':
					img = qicons.gui.checkbox_12_blue
				elif data == 'Public':
					img = qicons.gui.checkbox_12_green
			elif code=='step':
				step = self._steps.get(data)
				if step:
					img = step.icon
			elif code=='code':
				if data.lower().endswith('.ma'):
					img = qicons.filetypes.ma
				elif data.lower().endswith('.mb'):
					img = qicons.filetypes.mb
				elif data.lower().endswith('.abc'):
					img = qicons.filetypes.abc
				elif data.lower().endswith('.xgen'):
					img = qicons.filetypes.txt
				elif data.lower().endswith('.yaml'):
					img = qicons.filetypes.csv
				elif data.lower().endswith('.py'):
					img = qicons.filetypes.py
				elif not data[-3] == '.':
					img = qicons.folders.folder

		if img:
			if img not in self.PIXMAP:
				self.PIXMAP[img] = QtGui.QPixmap(img)
			self.pixmap = self.PIXMAP[img] # do it like other delegates, should be a method

		self._time = time.time()-tm
		return self.value_display


def _delegate_getColors(data, fontColor, backgroundColor):
	return
	rowData = data._rowSourceData
	if rowData['entity_type'] == 'ProjectFile':
		if not rowData['file_exists']:
			fontColor = QtGui.QColor(133,133,133)
		elif rowData['category'] == 'Public':
			fontColor = QtGui.QColor('#75e194') # green
		elif rowData['category'] == 'Master':
			fontColor = QtGui.QColor('#7ab6f4') # blue

	return fontColor, backgroundColor

class ProjectFileDelegate(qgrid_delegates.BaseDelegate):
	def getColors(self, painter, option, index, data, *args, **kwargs):
		fontColor, backgroundColor = \
		    super(ProjectFileDelegate, self).getColors(painter, option, index, data, **kwargs)
		return _delegate_getColors(data, fontColor, backgroundColor)

class ProjectFileIconDelegate(qgrid_entities.IconTextDelegate):
	def getColors(self, painter, option, index, data, *args, **kwargs):
		fontColor, backgroundColor = \
		    super(ProjectFileIconDelegate, self).getColors(painter, option, index, data, **kwargs)
		return _delegate_getColors(data, fontColor, backgroundColor)