import sys
edit = True
import qshot.config_tasks as config_tasks
import qshot.qgrid.columns
import qshot.entities.qgrid
import qshot.qgrid.data
import qshot.entities.task.page.task_cell as task_cell #import task_cell.TaskCodeColumn, task_cell.TaskStatusColumn, task_cell.TaskStepColumn, task_cell.TaskUserColumn
import qshot.entities.task.page.task_menu as task_menu
from qshot.gui.datatypes.thumbnail import ThumbnailColumn
from qshot.entities.version.column import VersionColumn, VersionErrorsColumn, VersionCountColumn
import qshot.qgrid.delegates
import qshot.configg.gui as QCONFIG2
import qshot.qt.icons as qicons

IS_DEV = False
class ColumnConfig(qshot.qgrid.columns.ColumnConfig):#import qshot.qgrid.grid_delegate as delegate

	def __init__(self, projectname='', gridConfig=None, **swallow):

		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': ['code', 'thumbnail','id','hack',  'created_by_str',
		                    'created_at', 'updated_by_str', 'updated_at', 'sg'],
		    'defaultColumnWidths': {'SORT_FIELD': 0,
		                            'code': 153,
		                            'link': 140,
		                            'created_at': 50,
		                            'created_by_str': 50,
		                            'due_date': 115,
		                            'duration_str': 72,
		                            'estimate_str': 52,
		                            'hack': 0,
		                            'id': 40,
		                            'projectname': 64,
		                            'sg': 423,
		                            'start_date': 111,
		                            'status': 64,
		                            'step': 74,
		                            'thumbnail': 39,
		                            'updated_at': 120,
		                            'updated_by_str': 75,
		                            'usernames': 64},
		'columns_hide': {}
		}
		defaultWidths = self.args['defaultColumnWidths']

		self._columns_config = [
			('hack',          '.',         'str',      False,   {'hidden':True, 'private':True}),
			('SORT_FIELD',   '',          'int',      False,   {'hidden':True, 'private':True}),
			TaskThumbnailColumn(width=defaultWidths['thumbnail'],
		                        gridConfig=gridConfig),
			('id',            '',          'id',       False,   {'hidden': True}),

		    ('projectname',   'Project',   'str',      False  , {}),

		    ('link',    'Link',          'str',        False,
		            {'cellClass':task_cell.TaskLinkCell,
		             'cellDelegateClass': task_cell.TaskLinkDelegate
		             }),

		    ('seq_asstype',    'Sequence',          'str',        False,
		            {'cellClass':task_cell.TaskLinkSeqAssTypeCell, 'hidden':True}),

		    TaskStepColumn(gridConfig=gridConfig),
		    TaskCodeColumn(gridConfig=gridConfig),
		    TaskStatusColumn(gridConfig=gridConfig),
		    TaskUserColumn(gridConfig=gridConfig),

		    ('duration',   'Estimated Days',   'float',      True,
		     {'cellContextMenu': task_menu.TaskDateMenu,
		      'showMenuOnDoubleClick': False,
		      'hidden': False,
##		      'tooltip': ("The 'Estimated Days' field shows the amount of time that "
##		                  'the production manager has estimated that a task will take.'
##		                  'It is shown in number of days.\n\n'
##		                  "The 'Assigned Time' field shows the actual amount of time a task "
##		                  'has been given in OmniPlan. This may not be the same as the '
##		                  'original estimate for any number of reasons. \n\n'
##		                  "You should  only look at 'Assigned Time' but if there's"
##		                  'a large difference, talk to your manager or Georg, just to '
##		                  'make sure that nothing is wrong with the OmniPlan schedule.')
##		      }
		     }),

##		    ('duration_str',   'Assigned Time',   'str',      False,
##		     {'cellContextMenu': task_menu.TaskDateMenu,
##		      'showMenuOnDoubleClick': True,
##		      'align': 'right'}),

		    #('progress',   '',   'int',      True  , {}),
		    ('bid_days',     'Bid Days',     'float',      True  , {}),
		    ('worked',     'Worked (days)',     'float',      True  , {}),

			('start_date',    '',          'str',        False,
		            {'wordwrap': True,
		             'cellClass':task_cell.TaskDateCell,
		             'hidden': True,
		             'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate,
		             'cellContextMenu': task_menu.TaskDateMenu,
		             'showMenuOnDoubleClick': True
		             }),

			('due_date',      'Deadline',          'entitylist', False,
		            {'wordwrap': True,
		             'cellClass':task_cell.TaskDateCell,
		             'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate,
		             'cellContextMenu': task_menu.TaskDateMenu,
		             'showMenuOnDoubleClick': True}),

			('created_by_str','Created By',  'entitylist', False, {'wordwrap': True, 'hidden': not IS_DEV}),
			('created_at',    'Created On',            'entitylist', False, {'wordwrap': True, 'hidden': not IS_DEV}),
			('updated_by_str','Updated By',  'str',        False, {'wordwrap': True, 'hidden': True}),
			('updated_at',    'Updated On',          'str',        False, {'wordwrap': True, 'hidden': not IS_DEV}),
			('sg',            'Shotgun Id',  'int',        False, {'hidden': not IS_DEV}),
			('note_count',    '',  'str',        False, {'hidden': not IS_DEV}),
			#('comment',       '',          'str',        edit , {'wordwrap': True})
		]

		self.do_that_thing()



class TaskCodeColumn(qshot.qgrid.columns.Column):
	_defaults = {
        'datatype': 'str',
        'name': 'code',
        'editable': QCONFIG2.permissions.edit['Task.code'],
	    'hidden': True,
        'nicename': 'Name',
        'cellClass': task_cell.TaskCodeCell,
        'cellDelegateClass': task_cell.TaskCodeDelegate,
        'cellContextMenu': None
    }


class TaskSummaryColumn(qshot.qgrid.columns.Column):
	_defaults = {
        'datatype': 'task',
        'name': 'task',
        'editable': False,
        'nicename': 'task',
        'cellClass': task_cell.TaskSummaryCell,
        'cellDelegateClass': task_cell.TaskSummaryDelegate,
        'cellContextMenu': task_menu.TaskSummaryMenu,
        'showMenuOnDoubleClick': True
    }

class TaskThumbnailColumn(qshot.qgrid.columns.Column):
	_defaults = {
        'datatype': 'filmstrip',
        'name': 'thumbnail',
        'code': 'thumbnail',
        'editable': False,
        'nicename': 'Thumbnail',
        'cellClass': qshot.gui.datatypes.thumbnail.FilmStripCell,
        'cellContextMenu': None,
        'showMenuOnDoubleClick': False
    }


# merge this w ProjectStatus and shit
class TaskStepColumn(qshot.qgrid.columns.Column):
	_statuses = qshot.config_tasks.get_statuses('Task', '',  '')
	_defaults = {
        'datatype': 'str',
        'code': 'step',
        'width': 74,
        'name': 'step',
        'nicename': 'Step', # clean up this mess, Name is Name, not NiceName BABABABAHWSHSD
        #'listValues': [st.name for st in _statuses],
        'cellClass': task_cell.StepCell,
        'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate,
        'cellContextMenu': None,
        'tooltip': 'Pipeline Step'
    }
	def __init__(self, *args, **kwargs):
		super(TaskStepColumn, self).__init__(*args, **kwargs)


# merge this w ProjectStatus and shit
class TaskStatusColumn(qshot.qgrid.columns.Column):
	_statuses = qshot.config_tasks.get_statuses('Task', '',  '')
	_defaults = {
        'datatype': 'str',
        'code': 'status',
        'width': 69,
        'name': 'status',
        'nicename': 'Status',
        'listValues': [st.name for st in _statuses],
        'cellClass': task_cell.StatusCell,
        'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate,
        'cellContextMenu': task_menu.TaskStatusMenu,
        'showMenuOnDoubleClick': True
        #'cellContextMenu': TaskStatusMenu
    }
##	def __init__(self, *args, **kwargs):
##		super(TaskStatusColumn,  self).__init__(*args, **kwargs)
##		#if self.editable is False:
##		self.cellContextMenu =  None


# merge this w ProjectStatus and shit
class TaskUserColumn(qshot.qgrid.columns.Column):
	_defaults = {
        'datatype': 'str',
        'code': 'usernames',
        'width': 69,
        'name': 'usernames',
        'nicename': 'Artist',
        #'listValues': [st.name for st in _statuses],
        #'cellClass': StatusCell,
        #'cellDelegateClass': IconTextDelegate,
        'cellContextMenu': task_menu.TaskUserMenu,
        'showMenuOnDoubleClick': True
        #'cellContextMenu': TaskStatusMenu
    }