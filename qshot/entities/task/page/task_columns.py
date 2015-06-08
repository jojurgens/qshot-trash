import sys
edit = True
import qshot.config_tasks as config_tasks
import qshot.qgrid.columns as qgrid_columns
import qshot.entities.qgrid
import qshot.qgrid.data
import qshot.entities.task.page.task_cell as task_cell #import task_cell.TaskCodeColumn, task_cell.TaskStatusColumn, task_cell.TaskStepColumn, task_cell.TaskUserColumn
import qshot.entities.task.page.task_menu as task_menu
from qshot.gui.datatypes.thumbnail import ThumbnailColumn
from qshot.entities.version.column import VersionColumn, VersionErrorsColumn, VersionCountColumn
import qshot.qgrid.delegates
import qshot.configg.gui as QCONFIG2
import qshot.icons2 as qicons

IS_DEV = False
TIP = """<hr><b>Default Days:</b>
The default estimate of how long each step on each sequence
should take. This is calculated automatically by Qshot based
on various mathematical rules.

<b>Estimated Days:</b>
The actual amount of time a sequence step has been given by the
scheduling monkey (usually done in Microsoft Project). This will
decrease as less and less time remains. The number is updated
irregularly, so the column is hidden by default.

<b>Worked Days:</b>
The number of days that has been spent on a task step on <i>all</i>
 shots in a sequence. These numbers are extracted from Tripletex,
and so may not be available on older tasks.

<b>Remaining Days:</b>
The number of days that remain on a task step on <i>all</i> shots in a
sequence. This is calculated by subtracting the number of <i>Worked</i>
days from the <i>Default</i> Days.
"""

class ColumnConfig(qgrid_columns.ColumnConfig):#import qshot.qgrid.grid_delegate as delegate

	def __init__(self, projectname='', gridConfig=None, **swallow):
		self.projectname = projectname
		self.gridConfig = gridConfig or {}
		self.whateverArgs = swallow

		self.args =  self.getArgs()
		self._columns_config = self.getColumns()
		self.do_that_thing()

	def getArgs(self):
		args = {
		    'gridConfig': self.gridConfig,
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
		return args

	def getColumns(self):
		gridConfig = self.gridConfig
		defaultWidths = self.args['defaultColumnWidths']
		isSubTab = self.gridConfig['config_page']['is_subtab']
##		show_extra_columns = (projectname == 'hakkebakke' and isSubTab)

		columnConfig = [
			('hack',          '.',         'str',      False,  {'hidden':True, 'private':True}),
		    ('SORT_FIELD',   '',          'int',      False,   {'hidden':True, 'private':True}),
			TaskThumbnailColumn(width=defaultWidths['thumbnail'],
		                        gridConfig=gridConfig),
			('id',            '',          'id',       False,   {'hidden': True}),

		    ('projectname',   'Project',   'str',      False  , {'hidden': isSubTab, 'private': isSubTab}),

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

		    ('bid_days',   'Default Days',    'float',   True  , {'hidden':False, 'tip': TIP}),

		    ('duration',   'Estimated Days',   'float',      True,
		     {'cellContextMenu': task_menu.TaskDateMenu,
		      'showMenuOnDoubleClick': False,
		      'hidden': True,
		      'tooltip': TIP}),

##		    ('duration_str',   'Assigned Time',   'str',      False,
##		     {'cellContextMenu': task_menu.TaskDateMenu,
##		      'showMenuOnDoubleClick': True,
##		      'align': 'right'}),

		    #('progress',   '',   'int',      True  , {}),
		    ('worked',     'Worked Days',     'float',   True  , {'tip': TIP}),
		    ('remaining',  'Remaining Days',  'float',   True  , {'tip': TIP}),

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

			#('sg',            'Shotgun Id',  'int',        False, {'hidden': not IS_DEV}),
			('note_count',    '',  'str',        False, {'hidden': not IS_DEV}),
			#('comment',       '',          'str',        edit , {'wordwrap': True})
		]

		"""if show_extra_columns:
			#self._columns_config.insert(insert_after,
			self._columns_config.insert(7, TaskStepColumn(code='parent_step',
			                                              nicename='Main Step',
			                                              gridConfig=gridConfig))
			extra_columns = [
			    TaskStatusColumn(code='str1',  nicename='Apr\nRasmus',      gridConfig=gridConfig, private=False),
			    (                     'text1',          'Comment\nRasmus',  'str',  True , {'wordwrap': True, 'private': False}),
			    (                     'date1',          'Date\nRasmus',     'date', True , {'private': False}),
			    TaskStatusColumn(code='str2',  nicename='Apr\nLiliana',     gridConfig=gridConfig, private=False),
			    (                     'text2',          'Comment\nLiliana', 'str',  True , {'wordwrap': True, 'private': False}),
			    (                     'date2',          'Date\nLiliana',    'date', True , {'private': False}),
			    TaskStatusColumn(code='str3',  nicename='Apr\nAn.Sup',      gridConfig=gridConfig, private=False),
			    (                     'text3',          'Comment\nAn.Sup',  'str',  True , {'wordwrap': True, 'private': False}),
			    (                     'date3',          'Date An.Sup',      'date', True , {'private': False}),
			    TaskStatusColumn(code='str4',  nicename='Apr\nPedri',       gridConfig=gridConfig, private=False),
			    (                     'text4',          'Comment\nPedri',   'str',  True , {'wordwrap': True, 'private': False}),
			    (                     'date4',          'Date\nPedri',      'date', True , {'private': False})]
			insert_after = [i for i,x in enumerate(self._columns_config) if isinstance(x, TaskUserColumn)][0]
			chunks = self._columns_config[:insert_after], self._columns_config[insert_after:]
			self._columns_config = chunks[0] + extra_columns + chunks[1]
		"""
		return columnConfig




class TaskCodeColumn(qgrid_columns.Column):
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


class TaskSummaryColumn(qgrid_columns.Column):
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

class TaskThumbnailColumn(qgrid_columns.Column):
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
class TaskStepColumn(qgrid_columns.Column):
	_statuses = qshot.config_tasks.get_statuses('Task', '',  '')
	_defaults = {
        'datatype': 'str',
        'code': 'step',
        'width': 74,
        'name': 'step',
        'nicename': 'Step', # clean up this mess, Name is Name, not NiceName BABABABAHWSHSD
        #'listValues': [st.name for st in _statuses],
        'cellClass': task_cell.StepCell3,
        'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate,
        'cellContextMenu': None,
        'tooltip': 'Pipeline Step'
    }
	def __init__(self, *args, **kwargs):
		super(TaskStepColumn, self).__init__(*args, **kwargs)


class TaskStepColumn3(qgrid_columns.Column):
	'''only used by TaskStatus. Doing refactory to replace steps1 w steps3'''
	_statuses = qshot.config_tasks.get_statuses('Task', '',  '')
	_defaults = {
        'datatype': 'str',
        'code': 'step',
        'width': 74,
        'name': 'step',
        'nicename': 'Step', # clean up this mess, Name is Name, not NiceName BABABABAHWSHSD
        #'listValues': [st.name for st in _statuses],
        'cellClass': task_cell.StepCell3,
        'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate,
        'cellContextMenu': None,
        'tooltip': 'Pipeline Step'
    }

##	def __init__(self, *args, **kwargs):
##		super(TaskStepColumn, self).__init__(*args, **kwargs)


# merge this w ProjectStatus and shit
class TaskStatusColumn(qgrid_columns.Column):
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
class TaskUserColumn(qgrid_columns.Column):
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