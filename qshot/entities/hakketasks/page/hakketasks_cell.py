import time
import qshot.config_tasks
import qshot.icons2 as qicons
import qshot.entities.task.page.task_cell as task_cell
import qshot.entities.task.page.task_menu as task_menu
import qshot.qgrid.data as qgrid_cell
import qshot.qgrid.columns as qgrid_columns


class StatusCell(qshot.qgrid.data.Cell):
	_NOT_LAZY = True

	_listOfShit = dict((st.code, st) \
	                 for st in qshot.config_tasks.get_statuses('Task', '',  ''))
	_pixmaps = {}

	def set_data(self):
		tm = time.time()

		data = self._rowSourceData.get(self._columnConfig.code)
		if not data:
			self.value = {}
			self.value_display = ''
			self.value_sort = 9999
			return

		self.value = data
		self.value_display = self.value_sort = data['status']
		if data['status'] in self._listOfShit:
			self.value_display = self._listOfShit[data['status']].name
			self.value_sort = self._listOfShit[data['status']].weight

		status = self._listOfShit.get(data['status'])
		#entity = self._listOfShit.get(self.value)
		if status:
			self.pixmap = self.PIXMAP(status['icon'])
		else:
			self.pixmap = ''

##		self._time = time.time()-tm
		return self.value_display
	#setGridDatax = set_data

	def PIXMAP(self, icon):
		if str(icon) not in self._pixmaps:
			self._pixmaps[str(icon)] = icon.getQPixmap()
		return self._pixmaps[str(icon)]



class TaskStatusColumn(qshot.qgrid.columns.Column):
	_statuses = qshot.config_tasks.get_statuses('Task', '',  '')
	_defaults = {
        'datatype': 'str',
        'code': 'status',
        'width': 69,
        'name': 'status',
        'nicename': 'Status',
        'listValues': [st.name for st in _statuses],
        'cellClass': StatusCell,
        'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate,
        'cellContextMenu': task_menu.TaskStatusMenu,
        'showMenuOnDoubleClick': True
        #'cellContextMenu': TaskStatusMenu
    }
##	def __init__(self, *args, **kwargs):
##		self

task_cell