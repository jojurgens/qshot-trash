import time
import qshot
import qshot.config_tasks
import qshot.icons2 as qicons
import qshot.entities.qgrid_entities as qgrid_entities
import qshot.entities.task.page.task_cell as task_cell
import qshot.entities.task.page.task_menu as task_menu
if qshot.QGRID1:
	import qshot.qgrid.data as qgrid_data
	import qshot.qgrid.columns as qgrid_columns


class StatusCell(qgrid_data.Cell):
	_setDataForSorting = False

	_listOfShit = dict((st.code, st) \
	                 for st in qshot.config_tasks.get_statuses('Task', '',  ''))

	def setCellData(self):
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
			self.pixmap = self.cachedPixmap(status['icon'])
		else:
			self.pixmap = ''

		self._cellTime = time.time()-tm


class TaskStatusColumn(qgrid_columns.Column):
	_statuses = qshot.config_tasks.get_statuses('Task', '',  '')
	_defaults = {
        'datatype': 'str',
        'code': 'status',
        'width': 69,
        'name': 'status',
        'nicename': 'Status',
        'listValues': [st.name for st in _statuses],
        'cellClass': StatusCell,
        'cellDelegateClass': qgrid_entities.IconTextDelegate,
        'cellContextMenu': task_menu.TaskStatusMenu,
        'showMenuOnDoubleClick': True
    }
##	def __init__(self, *args, **kwargs):
##		self


def updateStatusColumn(page, update_statuses):
	"""Inject the updated status column into entitylist and corresponding grid cell.
	This doesnt really work with normal inject - I think, so we have a custom method or it"""
	sourcedata = page.ENTITY_LIST2
	controller_sourcedata = page.CONTROLLER.sourceData()

	#def dangdiggedy(data_by_entity, key):
	updates = []
	for entry in update_statuses:
		# Find row for each asset. We should expect one row for each approval user,
		# if they all have tasks.
		source_row_id, approved_by, key = \
		    entry['source_row_id'], entry['approved_by'], entry['key']
		gridrows = page.GRID.data().find('id', source_row_id)
		gridrows   = [x for x in gridrows
	                  if x['approved_by'].value==entry['approved_by']]

		gridrows2 = [x for x in page.GRID.data() if x['id'].value==source_row_id]
		gridrows2   = [x for cell in gridrows2
	                  if x['approved_by'].value==approved_by]

		entities = [e for e in sourcedata
	                if e['id']==source_row_id and e['approved_by']==approved_by]

		if gridrows and entities:
			assert len(gridrows)==1 and len(entities)==1
			cell = gridrows[0][key]
			cell.value['status'] = entry['value']
			cell.inject(cell.value, page.model())
			sourcedata_task = entities[0][key]
			sourcedata_task['status'] = entry['value']
	#dangdiggedy(data_by_entity, key)
	page.GRID.model().layoutChanged.emit()

##	task_all_rows = rows = grid.data().find('id', record['id'])
##	# damnit, I already did this somehwre, but forgot where
##	loadedlist = grid.sourceData
##	#step = key
##	#grid._injectTasksAfterSave(tasks, step, 'status', tasks)
##
####	updates = []
####	for id, entry in data_by_entity.items():
####		entry['id'] = id
####		updates.append(entry)
####	data_by_entity
######	parentMenu.signal_command.emit('save_multiple_sep2014',
######		                           {'entities':entities,
######		                            'key':'str%i' % pivotColumn,
######		                            'value':value})