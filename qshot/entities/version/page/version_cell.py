import time
import qshot.qgrid.data as qgrid_data
import qshot.lib.qpath.pathstr as pathstr

#pathstr.size_pretty('', v['size'])


class VersionSizeCell(qgrid_data.Cell):
	def set_data(self):
		tm = time.time()

		data = self._celldata
		self.value = data and data or ''
		self.value_sort = self.value
		self.value_display = ''
		if self.value:
			self.value_display = pathstr.size_pretty(None, self.value)

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data

class VersionErrorCell(qgrid_data.Cell):
	def set_data(self):
		tm = time.time()

		data = self._celldata
		self.value = data and data or ''
		self.value_display = ''
		if self.value:
			self.value_display = self.value_edit = ', '.join(self.value)
		self.value_sort = self.value_display

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data