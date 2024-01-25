import datetime as dt

import qshot
from qshot import Path
import qshot.sql.helpers as sqh
from qshot import api
import qshot.gui.pages.entity_grid

from qshot import loggers
LOAD_LOGGING = False

class PageGrid(qshot.gui.pages.entity_grid.PageGrid):
	_log = loggers.getLogger(__name__+'.PageGrid')

	def __init__(self, *args, **kwargs):
		super(PageGrid, self).__init__(*args, **kwargs)

	def _onDataChanged(self, data):
		"""
		data looks like this:
		{'caller': 'Model.setData',
		'column': '2',
		'rows': [{'1': '',
				  2-30...
				  '31': '7.5',
				  'code': 'Foo Baz',
				  'entity_type': 'TaskWork',
				  'id': 1669L,
				  'month': 1,
				  'project': {'code': 'ferie_fravaer', 'id': 1630},
				  'taskgroup': {'category':...'category_number' 'ended' 'entity_type' 'label': '1 Egen sykdom (egenmelding) (hele dager)',
								'number': 666 'projectname': 'ferie_fravaer'},
				  'taskgroup_id': 1669L,
				  'user': {'code': 'Julija', 'id': 938},
				  'year': 2024}],
		'value': '1'}
		"""
		row = data['rows'][0]
		taskwork = api.taskwork.find_or_create(
			date = dt.date(row['year'], row['month'], int(data['column'])),
			user = row['user']['id'],
			project = row['project']['id'],
			taskgroup = row['taskgroup_id'],
			task = row['task.id'],
			return_type = 'declarative'
		)
		taskwork.hours = data['value']
		taskwork.commit()

		self._gridUpdateRows(
			rowData =[{
				'id': row['id'],
				data['column']: data['value']
			}],
	        caller = 'save_refactor.GRID_onDataChanged'
		) # reloadRefactor
