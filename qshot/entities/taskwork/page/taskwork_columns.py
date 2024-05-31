import json, pprint
from qshot.qsix import unicode
from qshot import qgrid
from qshot.entities.task.page import task_columns
from qshot.entities.taskwork.page import activity_column
import qshot.entities.project.page.project_columns as projcol
from qshot.qt.color import Color2
import qshot.gui.columns.status as stepstatus_columns
from qshot.apps.qclock.config import columnkeys as _


class ColumnConfig(qgrid.columns.ColumnConfig3):
	#def getColumnsData(self):
	#
	#    return [
	def __init__(self, project, gridConfig):
		if gridConfig:
			hoursPage = gridConfig.get('hoursPage')
		else:
			hoursPage = False

		self._columns_config = [
            ('thumbnail',      '',  'filmstrip', False,  {'width':32}),
            ('id',              '', 'id',        False,  {'hidden': True}),
		    stepstatus_columns.StatusColumn(hidden=hoursPage),


            task_columns.TaskProjectColumn(
                code='project.name', nicename='Project\nName',
                wordwrap=True, columnGroup='Project', editable=False
                ),

            CompareColumn(
                code = 'match_project_id',
                nicename = 'Project\nid',
                hidden = True,
				columnGroup = 'Project',
                columns = [
                    'project.id',
                    'taskgroup.project_id',
                    'task.project_id'
			]),

            CompareColumn(
                code = 'match_nfi_category',
                nicename = 'NFI Category\nNumber',
				columnGroup = 'Activity',
                hidden = True,
                columns = [
                    'taskgroup.category_number',
                    'task.category_number'
			]),

            CompareColumn(
                code = 'match_number',
                nicename = 'Number',
				columnGroup = 'Activity',
				hidden = hoursPage,
                columns = [
                    'taskgroup.number',
                    'task.number' # task.taskgroup.taskgroup_default.number
			]),

            CompareColumn(
                code = 'match_taskgroup_id',
                nicename = 'Activity\nid',
                hidden = True,
                columns = [
                    'taskgroup.id',
                    'task.taskgroup_id'
			]),

            CompareColumn(
                code = 'match_taskgroupdefault_id',
                nicename = 'Nfi\nid',
                hidden = True,
                columns = [
                    'taskgroup.taskgroupdefault_id',
                    'task.taskgroupdefault_id'
			]),

            CompareColumn(
                code = 'match_taskgroup_code',
                nicename = 'Activity\nCode',
                hidden = True,
                columns = [
                    'taskgroup.code2',
                    'task_taskgroup.code2'
			]),
            (
				'project.department', 'Project\nDepartment', 'int', False,  {
				'hidden': True,
				'dataSetter': projcol.departmentDataSetter,
				'columnGroup': 'Project',
				'showMenuOnDoubleClick': True,
			}),

            projcol.ProjectTypeColumn(
                code='project.type',   nicename='Project\nType',
                columnGroup='Project', editable=False, hidden=True
			),
            projcol.ProjectStatusColumn(
                code='project.status', nicename='Project\nStatus',
                columnGroup='Project', editable=False, hidden=True
			),

            ('code',  'Activity', 'str', False,  {
				'wordwrap': True,
				'listValues': activity_column.getFuckadoodle,
				'cellContextMenu': activity_column.ActivityMenu,
				'dataSetter': (
					lambda *x: activity_column.activityCellData(hoursPage=hoursPage, *x)
				),
				'html': True,
				'cellContextMenuArgs': {
					'addNew': False,
					'addNewLabel': 'Add new type...',
					'values':  []
			}}),

            ('entity_name',         'Seq/Asset',            'str',      False,  {'wordwrap': True,
                                                                                 'dataSetter': activity_column.taskCellData,
                                                                                 'html': True
                                                                                 }),
            ('date',                '',                     'date',     False,  {'html': True,
                                                                                 'dataSetter': activity_column.dateCellData}),
            ('year',                '',                     'int',      False,  {'hidden': True}),
            ('month',               '',                     'int',      False,  {'hidden': True}),
            ('week',                '',                     'int',      False,  {'hidden': hoursPage}),
            ('username',            '',                     'str',      False,  {'textColor': Color2('#FED8B1')}),
            ('hours',               '',                     'float',    True,   {'singleClick': True,
                                                                                 'textColor': Color2('#FFFFE0')}),
            task_columns.TaskStepColumn(hidden=hoursPage),
            ('debug',               'Debug',                'str',      True,   {'hidden': True, 'wordwrap': True}),
            #('status',              'Debug Status',         'str',      True,   {'hidden': True, 'wordwrap': True}),
            ('sync_status',         'Sync\nStatus',         'str',      True,   {'hidden': True, 'private': True}),
            ('sync_errors',         'Sync\nErrors',         'str',      True,   {'hidden': True, 'private': True}),
            ('stupidError',         'Stupid\nErrors',       'str',      False,  {
				'columnGroup': 'Auditing', 'hidden': True, 'textColor': Color2('pink')}),

			#force forget visibility hack boom
            ##('taskgroup.code2',     'Activity\nCode',       'str',      False,  self._activityGroup(wordwrap=True)),
            ##('taskgroup.category',  'Activity\nCategory',   'str',      False,  self._activityGroup(wordwrap=True)),
            ##('taskgroup.label',     'Activity\nLabel',      'str',      False,  self._activityGroup(wordwrap=True)),

            ('taskgroup.ended',     'Activity\nEnded',      'bool',     False,   self._activityGroup(hidden=True)),
			##('taskgroup.number',    'Activity\nNumber',     'int',      False,  self._activityGroup()),
			##('taskgroup.id',        'Activity\nId',         'int',      False,  self._activityGroup()),

            ('asset.code',          'Asset\nName',          'str',      False,  {'columnGroup': 'Asset', 'hidden': True}),
            ('asset.id',            'Asset\nid',            'int',      False,  {'columnGroup': 'Asset', 'hidden': True}),
            ('asset.type',          'Asset\nType',          'str',      False,  {'columnGroup': 'Asset', 'hidden': hoursPage, 'alwaysVisible': True}),

            ('sequence.code',       'Sequence\nName',       'str',      False,  {'columnGroup': 'Sequence', 'hidden': True}),
            ('sequence.id',         'Sequence\nid',         'int',      False,  {'columnGroup': 'Sequence', 'hidden': True, 'private': True}),
            ('sequence.title',      'Sequence\nTitle',      'str',      False,  {'columnGroup': 'Sequence', 'hidden': True, 'wordwrap': True}),

            ('task.code',                'Task\nCode',           'str',      False,  self._taskGroup()),
            ('task.id',                  'Task\nid',             'int',      False,  self._taskGroup(private=True)),
            ('task.status',              'Task\nStatus',         'str',      False,  self._taskGroup(hidden=False, alwaysVisible=True)),
            ('task.step',                'Task\nStep',           'str',      False,  self._taskGroup()),
            ('task.retired',             'Task\nDeleted',        'bool',     False,  self._taskGroup()),
            ('task.link_type',           'Task\nLinkType',       'str',      False,  self._taskGroup()),
            ('task.usernames',           'Task\nUsers',          'str',      False,  self._taskGroup()),
            #('task.project',             'Task\nProject',        'int',      False,  self._taskGroup()),
            #('task.project_id',          'Task\nProject Id',     'int',      False,  self._taskGroup(private=True)),
            #('task_taskgroup.id',        'Task Activity\nId',       'str', False, self._taskGroup(wordwrap=True, private=True)),
            #('task_taskgroup.code',      'Task Activity\nCode',     'str', False, self._taskGroup(wordwrap=True, private=True)),
            #('task.category_number',     'Task Activity\nNumber',   'int', False, self._taskGroup(private=True, private=True)),
            #('task.taskgroupdefault_id', 'Task Activity\nTgDef id', 'int', False, self._taskGroup(private=True, private=True))),

            #('comment_missing',     '',                         'bool',     False,   {'hidden': True}),
            #('comment_required',    '',                         'bool',     False,   {'hidden': True}),

			(_.tw_comment_missing,        'Comment\nMissing',      'bool', False, {'hidden': True}),
			(_.tw_comment_missing_auto,   'auto comment\nmissing', 'bool', False, {'hidden': True, 'private': True, 'tooltip': 'Calculated by gui'}),
			(_.tw_comment_required,       'Comment\nRequired',     'bool', False, {'hidden': True}),
			('comment',                   '',                      'str',  True,  {'wordwrap': True}),
        ]
		self.args = {
            'gridConfig': gridConfig or {},
            'no_grouping': [],
            'defaultColumnWidths': {
				'asset.code': 89,
				'asset.type': 62,
				'comment': 346,
				'created_at': 89,
				'created_by_str': 48,
				'date': 89,
				'hours': 41,
				'match_nfi_category': 44,
				'match_number': 61,
				'match_project_id': 45,
				'match_taskgroup_code': 262,
				'match_taskgroup_id': 47,
				'match_taskgroupdefault_id': 35,
				'month': 49,
				'project.department': 52,
				'project.name': 101,
				'project.status': 69,
				'project.type': 117,
				'sequence.code': 69,
				'sequence.title': 126,
				'status': 25,
				'step': 68,
				'stupidError': 176,
				'task.code': 175,
				'task.link_type': 65,
				'task.usernames': 63,
				'thumbnail': 32,
				'updated_at': 115,
				'updated_by_str': 63,
				'username': 71,
				'week': 40
			},
            'columns_hide': {},
            'tooltips': {}
        }
		self.do_that_thing()

	def _activityGroup(self, **kwargs):
		conf = {
            'columnGroup': 'Activity',
            'wordwrap': False,
            'textColor': Color2('lightBlue')
        }
		conf.update(kwargs)
		return conf

	def _debugGroup(self, dlg=None, **kwargs):
		conf = {
            'columnGroup': 'Debug',
            'wordwrap': False,
            'hidden': True,
            'cellDelegateClass': dlg,
            'textColor': Color2('#BAA793')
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



class CompareColumn(qgrid.columns.Column):
	_defaults = {
        'datatype':   'str',
        'html':       True,
        'wordwrap':   False,
        'editable':   1,
        'copyText':   False,
        'width':      100,
        'showCellTooltip':True,
        'columnGroup': 'Compare',
        'colorRefactor2023': True
    }

	def __init__(self, *args, **kwargs):
		self._separator = unicode(kwargs.pop('separator', '') or '<br>')
		self._columns = kwargs.pop('columns')
		self._color = kwargs.pop('color', 'yellow')
		super(CompareColumn, self).__init__(*args, **kwargs)

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		values = [rowDataX[col] for col in self._columns]
		if all([v==values[0] for v in values[1:]]):
			return {
                'display':     unicode(values[0]) if values else '',
                'value':      ', '.join('%s: %s' % (col, rowDataX[col]) for col in self._columns),
                'tooltip': u'<br>'.join(self._columns),
                'groupValue': 'Ok',
            }
		else:
			if colConfigX.datatype=='int':
				values = map(int, values)
			return {
                'value': tuple(values),
                'tooltip': u'<br>'.join(u'%s: <b>%s</b>' % (col, rowDataX[col]) for col in self._columns),
                'groupValue': 'Fail',
                'display':   u'<font color=%s>%s</font>' % (
                    self._color, self._separator.join(map(unicode, values))
                )
            }