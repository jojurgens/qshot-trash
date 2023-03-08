import json, pprint
import qshot
from qshot import qgrid
from qshot.entities.task.page import task_columns
import qshot.qgrid.columns as qgrid_columns
import qshot.qgrid.formatters as frm
from qshot.entities.qclock.page.qclock_delegates import HoursDelegate

class ColumnConfig(qgrid.columns.ColumnConfig):

	def __init__(self, project, gridConfig):
		qclock = gridConfig.get('showingInQClock', False)
		self._columns_config = [
			# code           name    dtype       editable  hidden/config
			('thumbnail',    '',     'filmstrip',False,   {'width':32}),
			('id',           '',     'id',       False,   {'hidden': True}),
			task_columns.TaskProjectColumn(),
			task_columns.TaskStepColumn(gridConfig=gridConfig),
			#task_columns.TaskLinkColumn('link', ),
			('groupname','Group',    'str',      False,   {'hidden': True}),
			('code',         '',     'str',      False,   {'wordwrap': True}),
			('name',         '',     'str',      False,   {'wordwrap': True, 'hidden': True}),
		    ('date',         '',     'date',     False,    {'dataSetter': self.date_dataSetter}),
		    ('username',     '',     'str',      False,   qclock),
		    ('hours',        '',     'float',    True,    {'singleClick': True,
														   'cellDelegateClass': HoursDelegate}),
		    ('project_id',   '',     'int',      False,   {'hidden': True}),
		    ('task_id',      '',     'int',      False,   {'hidden': True}),
		    ('fm',           '',     'int',      False,   {'hidden': True}),
			('asset_id',     '',     'int',      False,   {'hidden': True}),
			('asset_type',   '',     'str',      False,   {'hidden': True}),
			('task_status',  '',     'str',      False,   {'hidden': True}),
		    ('status', 'Sync Status','str',      True,    qclock),
		    ('comment',      'Comment (optional)',
									 'str',      True,    {'singleClick': True}),
		    ('_metadata',    '',     'str',      False,   {'hidden': True,
														   'html': True,
														   'showCellTooltip': True, # broken?
														   'dataSetter': self.metadata_dataSetter}),
		]

		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {'code': 150,
									'name': 150,
									'date': 89,
									'hours': 57,
									'id': 50,
									'project_id': 52,
									'projectname': 35,
									'step': 71,
									'username': 50},
		    'columns_hide': {},
		    'tooltips': {}
		}
		self.do_that_thing()

	def date_dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		cellData = frm.date_dataSetter(itemX, rowObjectX, colConfigX, rowDataX)
		cellData['display'] = cellData['display'].replace(', 00:00', '')
		return cellData

	def metadata_dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		if rowDataX['_metadata']: # TaskWork._metadata
			meta = json.loads(rowDataX['_metadata'])  # TaskWork._metadata
			text = '<pre>%s</pre>' % pprint.pformat(meta) # TaskWork._metadata
			return {
			     'value': text,
			     'display': text
		}
		else:
			return qgrid.columns.EMPTY_CELL