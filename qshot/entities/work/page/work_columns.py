import json, pprint
from datetime import date, timedelta
import qshot
from qshot.entities.task.page import task_columns
import qshot.qgrid2.columns as qgrid_columns
import qshot.qgrid2.formatters as frm

class ColumnConfig(qgrid_columns.ColumnConfig):

	def __init__(self, project, gridConfig):
		auditing = {'hidden': True, 'columnGroup': 'Auditing'}
		qclock = gridConfig.get('showingInQClock', False)
		self._columns_config = [
			# code               name                 dtype       editable hidden/config
			('id',               '',                  'id',       False,   qclock),
			('fm',               '',                  'id',       False,   qclock),
			('code',               '',                'str',      False,   True),
			('fm_project_name',   'Project',          'str',      False,   False),
			('fm_category_label', 'Category',         'str',      False,   {'hidden': qclock,
																			'dataSetter': self.dataSetter_capitalize}),
			('fm_activity_label', 'Activity',         'str',      False,   {'dataSetter': self.dataSetter_capitalize}),
			('fm_username',       'User',             'str',      False,   qclock),
			('year',               '',                'int',      False,   qclock),
			('month',              '',                'int',      False,   qclock),
			('day',                '',                'int',      False,   qclock),
			('date',               '',                'date',     False,   {'hidden': qclock,
																		   'dataSetter': self.dataSetter_date}),
			('hours',              '',                'float',    True,    {'singleClick': True, 'multiEdit':False}),
			('comment',            '',                'str',      True,    {'singleClick': True, 'multiEdit':False}),
			('status',             '',                'str',      False,   qclock),
			('fm_project_id',      '',                'int',      False,   auditing),
			('fm_employee_id',     '',                'int',      False,   auditing),
			('fm_activity_id',     '',                'int',      False,   auditing),
			('user_id',            '',                'int',      False,   auditing),
		    ('task_id',            '',                'int',      False,   auditing),
		    ('qs_meta',            'Metadata',        'str',      False,  {'hidden': True,
																		   'columnGroup': 'Auditing',
																		   'showCellTooltip': True,
																		   'dataSetter': self.metadata_dataSetter})
		]

		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {' ': 30,
									'code': 381,
									'comment': 175,
									'created_at': 86,
									'fm_activity_id': 62,
									'fm_activity_label': 199,
									'fm_employee_id': 59,
									'fm_project_name': 150,
									'fm_username': 70,
									'date': 80,
									'hours': 49},
		    'columns_hide': {},
		    'tooltips': {}
		}
		self.do_that_thing()

	def dataSetter_date(self, itemX, rowObjectX, colConfigX, rowDataX):
		value = date(rowDataX['year'], rowDataX['month'], rowDataX['day'])
		today = date.today()
		if value == date.today():
			datestr = 'Today'
		elif value == today-timedelta(days=1):
			datestr = 'Yesterday'
		elif value.month==rowDataX['month']:
			datestr = value.strftime('%a, %b %d')
		elif value.year==today.year:
			datestr = value.strftime('%b %d')
		elif value.year==today.year:
			datestr = value.strftime('%b %d, %Y')

		return {
			'value': value,
			'display': datestr,
			'cellData-hello':   'weow313e1',
			'sort': date.strftime(value, '%Y-%m-%d')
		}

	def dataSetter_capitalize(self, itemX, rowObjectX, colConfigX, rowDataX):
		value = rowDataX[colConfigX.code] or ''
		return {
			'value': value,
			'display': value.capitalize()
		}

	def metadata_dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		if rowDataX['_metadata']:
			meta = json.loads(rowDataX['_metadata'])
			text = '<pre>%s</pre>' % pprint.pformat(meta)
			return {
			     'value': text,
			     'display': text
		}
		else:
			return qgrid_columns.EMPTY_CELL

