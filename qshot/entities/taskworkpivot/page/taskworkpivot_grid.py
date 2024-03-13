import datetime as dt
import logging

import qshot
from qshot import api
import qshot.gui.pages.entity_grid
from qshot.apps.qclock.config import columnkeys as _
LOAD_LOGGING = False

class PageGrid(qshot.gui.pages.entity_grid.PageGrid):
	_log = logging.getLogger(__name__+'.PageGrid')

	def __init__(self, *args, **kwargs):
		super(PageGrid, self).__init__(*args, **kwargs)

	def _onDataChanged(self, data):
		"""
		data looks like this:
		{'caller': 'Model.setData',
		'column': '2',
		'rows': [{
		    'dates': {
			   '24-01-01': {
			       'comment': u'Did a lot of hours',
				   'date': datetime.date(2024, 1, 1),
				   'hours': 1,
				   'id': 98978,
				   'status': 'rej'
				},
				'24-01-02' ...
			  ]
		    '1': '7.5',
		    '2': '1.1',
			 2-30...
			'31': '7.5',
			'code': 'Foo Baz',
			'entity_type': 'TaskWork',
			'id': 1669,
			'month': 1,
			'project': {'code': 'ferie_fravaer', 'id': 1630},
			'taskgroup': {'category':...'category_number' 'ended' 'entity_type' 'label': ...},
			'user': {'code': 'Julija', 'id': 938},
			'year': 2024}],
		'value': '1'}
		"""
		self._log.info('Save balzz')
		row = data['rows'][0]

		date = dt.date(row['year'], row['month'], int(data['column']))
		datestr = date.strftime("%y-%m-%d")

		taskwork = api.taskwork.find_or_create(
			date = date,
			user = row['user']['id'],
			project = row['project']['id'],
			taskgroup = row['taskgroup.id'],
			task = row['task.id'],
			return_type = 'declarative',
			#commit = False
		)

		self._log.info('Set hours=%s on %s' % (data['value'], taskwork))
		taskwork.hours = data['value']
		taskwork.commit()

		day_entry = row[_.tpiv_dates][datestr]
		day_entry['hours'] = data['value']

		update_data = {
			'id': row['id'],
			data['column']: data['value']
		}
		day_entry.update(update_data)
		self._log.info('Refresh booger')

		self._gridUpdateRows(
			rowData = [{
				'id': row['id'],
				data['column']: data['value']
			}],
	        caller = 'save_refactor.GRID_onDataChanged'
		) # reloadRefactor



	def BATCH_APPROVE_BASJ(self, rows):
		"""
		[{
		    'dates': {
			   '24-01-01': {
			       'comment': u'Did a lot of hours',
				   'date': datetime.date(2024, 1, 1),
				   'hours': 1,
				   'id': 98978,
				   'status': 'rej'
				},
				'24-01-02' ...
			  ]
		    '1': '7.5',
		    '2': '1.1',
			 2-30...
			'31': '7.5',
			'code': 'Foo Baz',
			'entity_type': 'TaskWork',
			'id': 1669,
			'month': 1,
			'project': {'code': 'ferie_fravaer', 'id': 1630},
			'taskgroup': {'category':...'category_number' 'ended' 'entity_type' 'label': ...},
			'user': {'code': 'Julija', 'id': 938},
			'year': 2024}
			]
		"""
		ids = ids