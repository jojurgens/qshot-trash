import sys
edit = True#'jj' in __file__
_MAYA = False#'maya' in sys.executable
import qshot.config_tasks as config_tasks
from qshot.qgrid.columns import Column, ColumnConfig
import qshot.entities.task.page.task_cell as task_cell #import task_cell.TaskCodeColumn, task_cell.TaskStatusColumn, task_cell.TaskStepColumn, task_cell.TaskUserColumn
from qshot.gui.datatypes.thumbnail import ThumbnailColumn
from qshot.entities.version.column import VersionColumn, VersionErrorsColumn, VersionCountColumn
import qshot.qgrid.delegates
import qshot.qt.icons as qicons
IS_DEV = False
class ColumnConfig(ColumnConfig):#import qshot.qgrid.grid_delegate as delegate

	def __init__(self, projectname='', gridConfig=None, **swallow):

		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': ['code', 'thumbnail','id','hack',  'created_by_str',
		                    'created_at', 'updated_by_str', 'updated_at', 'sg'],
		    'defaultColumnWidths': {
		        'code': 133,
		        'created_at': 50,
		        'created_by_str': 50,
		        'due_date': 79,
		        'duration_str': 38,
		        'hack': 0,
		        'SORT_FIELD': 15,
		        'steps_sorted': 30,
		        'id': 30,
		        'projectname': 64,
		        'sg': 423,
		        'start_date': 71,
		        'status': 28,
		        'step': 62,
		        'thumbnail': 91,
		        'updated_at': 50,
		        'updated_by_str': 50,
		        'usernames': 57,
		        'worked': 35},
		'columns_hide': {}
		}
		defaultWidths = self.args['defaultColumnWidths']

		self._columns_config = [
			('hack',          '.',         'str',      False,   {'hidden':True, 'private':True}),
			('SORT_FIELD',   '',          'int',      False,   {'hidden':True, 'private':True}),
			task_cell.TaskThumbnailColumn(width=defaultWidths['thumbnail']),
			('id',            '',          'id',       False,   {'hidden': True}),

		    ('projectname',   'Project',   'str',      False  , {}),
		    task_cell.TaskStepColumn(width=defaultWidths['step']),
		    task_cell.TaskCodeColumn(width=defaultWidths['code']),
		    task_cell.TaskStatusColumn(width=defaultWidths['status']),
		    task_cell.TaskUserColumn(width=defaultWidths['usernames']),
		    ('duration_str',   'Duration',   'int',      True  , {}),
		    ('progress',   '',   'int',      True  , {}),
		    ('worked',     '',     'int',      True  , {}),

			('start_date',    '',          'str',        edit ,
		            {'wordwrap': True,
		             'cellClass':task_cell.TaskDateCell,
		             'hidden': True,
		             'cellDelegateClass': task_cell.IconTextDelegate}),

			('due_date',      'Deadline',          'entitylist', edit  ,
		            {'wordwrap': True,
		             'cellClass':task_cell.TaskDateCell,
		             'cellDelegateClass': task_cell.IconTextDelegate}),

			('created_by_str','',          'entitylist', edit , {'wordwrap': True, 'hidden': not IS_DEV}),
			('created_at',    '',          'entitylist', edit , {'wordwrap': True, 'hidden': not IS_DEV}),
			('updated_by_str','',          'str',        False, {'wordwrap': True, 'hidden': True}),
			('updated_at',      '',        'str',        False, {'wordwrap': True, 'hidden': not IS_DEV}),
			('sg',            'Shotgun Id','int',        False, {'hidden': not IS_DEV}),
			#('comment',       '',          'str',        edit , {'wordwrap': True})
		]

		self.do_that_thing()