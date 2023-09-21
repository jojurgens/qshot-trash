import json, pprint
import qshot
from qshot import qgrid
from qshot.entities.task.page import task_columns
from qshot.entities.qclock.page.qclock_delegates import HoursDelegate
from qshot.entities.taskwork.page import taskwork_cell
import qshot.entities.project.page.project_columns as projcol
from qshot.qt.color import Color2

class ColumnConfig(qgrid.columns.ColumnConfig):
    def __init__(self, project, gridConfig):
        self._columns_config = [
            # code                  name                    dtype      editable  config
            ('thumbnail',           '',                     'filmstrip',False,  {'width':32}),
            ('id',                  '',                     'id',       False,  {'hidden': True}),

            task_columns.TaskProjectColumn(code='project.name', nicename='Project\nName',
                                           wordwrap=True, columnGroup='Project', editable=False),

            ('project.id',          'Project\nid',       'int',         False,  {'columnGroup': 'Project', 'hidden': True}),
            ('project.code',        'Project\nCode',     'str',         False,  {'columnGroup': 'Project', 'wordwrap': False,  'hidden': True}),
            ('project.department',  'Project\nDepartment','int',        False,  {'hidden': True,
                                                                                 'dataSetter': projcol.departmentDataSetter,
                                                                                 #'cellContextMenu': departmentMenuFactory,
                                                                                 'columnGroup': 'Project',
                                                                                 'showMenuOnDoubleClick': True,}),

			('project.brand',       'Project\nBrand',       'str',      False,  {'columnGroup': 'Project', 'wordwrap': False,  'hidden': True}),

			projcol.ProjectTypeColumn(     code='project.type',   nicename='Project\nType',
                                           columnGroup='Project', editable=False, hidden=True),
			projcol.ProjectStatusColumn(   code='project.status', nicename='Project\nStatus',
                                           columnGroup='Project', editable=False, hidden=True),

            ('code',               'Activity',              'str',      False,  {'wordwrap': True,
		                                                                         'listValues': taskwork_cell.getFuckadoodle,
		                                                                         'cellContextMenu': taskwork_cell.ActivityMenu,
		                                                                         'dataSetter': taskwork_cell.activityCellData,
		                                                                         'html': True,
		                                                                         'cellContextMenuArgs': {
		                                                                             'addNew': False,
		                                                                             'addNewLabel': 'Add new type...',
		                                                                            'values':  []
		                                                                        }}),
            ('task',                'Seq/Asset',            'str',      False,  {'wordwrap': True,
		                                                                         'dataSetter': taskwork_cell.taskCellData,
		                                                                         'html': True
		                                                                         }),
            #('code',               '',                     'str',      False,  {'wordwrap': True}),
            #('name',               '',                     'str',      False,  {'wordwrap': True, 'hidden': True}),
            ('date',                '',                     'date',     False,  {'html': True,
		                                                                         'dataSetter': taskwork_cell.dateCellData}),
            ('year',                '',                     'int',      False,  {'hidden': True}),
            ('month',               '',                     'int',      False,  {'hidden': True}),
            ('week',                '',                     'int',      False,  {}),
            ('username',            '',                     'str',      False,  {'textColor': Color2('#FED8B1')}),
            ('hours',               '',                     'float',    True,   {'singleClick': True,
                                                                                 'textColor': Color2('#FFFFE0')}),
            #('fm',                  '',                     'int',      False,  {'hidden': True}),
            task_columns.TaskStepColumn(gridConfig=gridConfig),
            #('status',              'Sync Status',          'str',      True,   {'hidden': True}),
            ('sync_status',              'Sync\nStatus',     'str',      True,   {'hidden': True}),
            ('sync_errors',              'Sync\nErrors',     'str',      True,   {'hidden': True}),


            ('taskgroup.category',  'Activity\nCategory',   'str',      False,  self._activityGroup(wordwrap=True)),
            ('taskgroup.category_number',
                                    'Ac Category\nNumber',  'int',      False,  self._activityGroup()),
            ('taskgroup.label',     'Activity\nLabel',      'str',      False,  self._activityGroup(wordwrap=True)),
            ('taskgroup_name',      'Ac Cached\nName',      'str',      False,  self._activityGroup(wordwrap=True)),
            ('taskgroup_id',        'Activity\nid',         'int',      False,  self._activityGroup()), # hacky use of old column names - taskgroup_id, not taskgroup.id
            ('taskgroup.ended',     'Activity\nEnded',      'bool',     False,  self._activityGroup(wordwrap=True)),
            ('taskgroup.number',    'Nfi\nNumber',          'int',      False,  self._activityGroup()),
            ('taskgroup.project',   'Activity\nProject',    'str',      False,  self._activityGroup()),
            ('taskgroup.project_id','Activity\nProject Id', 'id',       False,  self._activityGroup()),

            ('asset.code',          'Asset\nName',          'str',      False,  {'columnGroup': 'Asset', 'hidden': True}),
            ('asset.id',            'Asset\nid',            'int',      False,  {'columnGroup': 'Asset', 'hidden': True}),
            ('asset.type',          'Asset\nType',          'str',      False,  {'columnGroup': 'Asset', 'hidden': False, 'alwaysVisible': True}),

            ('sequence.code',       'Sequence\nName',       'str',      False,  {'columnGroup': 'Sequence', 'hidden': True}),
            ('sequence.id',         'Sequence\nid',         'int',      False,  {'columnGroup': 'Sequence', 'hidden': True}),
            ('sequence.title',      'Sequence\nTitle',      'str',      False,  {'columnGroup': 'Sequence', 'hidden': True, 'wordwrap': True}),

            ('task.code',           'Task\nCode',           'str',      False,  self._taskGroup()),
            ('task.id',             'Task\nid',             'int',      False,  self._taskGroup()),
            ('task.status',         'Task\nStatus',         'str',      False,  self._taskGroup(hidden=False, alwaysVisible=True)),
            ('task.step',           'Task\nStep',           'str',      False,  self._taskGroup(hidden=False, alwaysVisible=True)),
            ('task.retired',        'Task\nRetired',        'int',      False,  self._taskGroup(hidden=False, alwaysVisible=True)),
            ('task.link_type',       'Task\nLinkType',      'str',      False,  self._taskGroup(hidden=False, alwaysVisible=True)),
            ('task.usernames',      'Task\nUsers',          'str',      False,  self._taskGroup()),
            ('task.project',        'Task\nProject',        'str',      False,  self._taskGroup()),
            ('task.project_id',     'Task\nProject Id',     'int',       False,  self._taskGroup()),
            ('task.taskgroup_id',     'Task\nActv Id',      'int',       False,  self._taskGroup()),


            ('tw_project',          '',                     'str',      False,   {'columnGroup': 'Auditing', 'hidden': True, 'textColor': Color2('#BAA793')}),
            ('tw_project_id',       '',                     'int',      False,   {'columnGroup': 'Auditing', 'hidden': True, 'textColor': Color2('#BAA793')}),
            ('stupidError',         'Stupid\nErrors',       'str',      False,   {'columnGroup': 'Auditing', 'hidden': True, 'textColor': Color2('pink')}),
            ('comment',             '',                     'str',      True,    {}),
        ]

        self.args = {
            'gridConfig': gridConfig or {},
            'no_grouping': [],
            'defaultColumnWidths': {
		        'code': 150,
		        'comment': 122,
		        'created_by_str': 56,
		        'date': 89,
		        'hours': 57,
		        'name': 184,
		        'task': 120,
				'project.code': 100,
				'project.brand': 86,
				'project.department': 73,
				'project.name': 126,
				'project.status': 69,
				'project.type': 117,
		        'sequence.title': 126,
		        'step': 71,
		        'task.code': 175,
		        'task.usernames': 49,
		        'taskgroup.category': 80,
		        'taskgroup.category_number': 35,
		        'taskgroup.label': 87,
		        'taskgroup_name': 204,
		        'thumbnail': 35,
		        'username': 68
		        },
            'columns_hide': {},
            'tooltips': {}
        }
        self.do_that_thing()

    def _activityGroup(self, **kwargs):
        conf = {
            'columnGroup': 'Activity',
            'wordwrap': False,
            'hidden': True,
            'textColor': Color2('lightBlue')
        }
        conf.update(kwargs)
        return conf

    def _taskGroup(self, **kwargs):
        conf = {
            'columnGroup': 'Task',
            'wordwrap': False,
            'hidden': True,
            'textColor': Color2('#C1E1C1')
        }
        conf.update(kwargs)
        return conf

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