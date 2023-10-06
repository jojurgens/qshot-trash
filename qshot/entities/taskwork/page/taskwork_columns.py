import json, pprint
import qshot
from qshot.qsix import unicode
from qshot import qgrid
from qshot.entities.task.page import task_columns
from qshot.entities.qclock.page.qclock_delegates import HoursDelegate
from qshot.entities.taskwork.page import taskwork_cell
import qshot.entities.project.page.project_columns as projcol
from qshot.qt.color import Color2

class ColumnConfig(qgrid.columns.ColumnConfig):
    def __init__(self, project, gridConfig):

        self._columns_config = [
            ('task.thumbnail',      '',                     'filmstrip',False,  {'width':32}),
            ('id',                  '',                     'id',       False,  {'hidden': True}),

            task_columns.TaskProjectColumn(
                code='project.name', nicename='Project\nName',
                wordwrap=True, columnGroup='Project', editable=False
            ),

		    CompareColumn(
		        code = 'match_project_id',
		        nicename = 'Project\nid',
		        hidden = True,
		        columns = [
		            'project.id',
		            'taskgroup.project_id',
		            'task.project_id'

		        ]
		    ),

		    CompareColumn(
		        code = 'match_nfi_category',
		        nicename = 'Category Number',
		        hidden = True,
		        columns = [
		            'taskgroup.taskgroup_default.category_number',
		            'task.taskgroup_default.category_number'

		        ]
		    ),

		    CompareColumn(
		        code = 'match_number',
		        nicename = 'Number',
		        columns = [
		            'taskgroup.number',
		            'task.number' # task.taskgroup.taskgroup_default.number
		        ]
		    ),

		    CompareColumn(
		        code = 'match_taskgroup_id',
		        nicename = 'Activity\nid',
		        hidden = True,
		        columns = [
		            'taskgroup_id',
		            'task.taskgroup_id'
		        ]
		    ),

		    CompareColumn(
		        code = 'match_taskgroupdefault_id',
		        nicename = 'Nfi\nid',
		        hidden = True,
		        columns = [
		            'taskgroup.taskgroupdefault_id',
		            'task.taskgroupdefault_id'
		        ]
		    ),

            ('project.department',  'Project\nDepartment','int',        False,  {'hidden': True,
                                                                                 'dataSetter': projcol.departmentDataSetter,
                                                                                 #'cellContextMenu': departmentMenuFactory,
                                                                                 'columnGroup': 'Project',
                                                                                 'showMenuOnDoubleClick': True,}),

			('project.brand',       'Project\nBrand',       'str',      False,  {'columnGroup': 'Project', 'wordwrap': False,  'hidden': True}),

			projcol.ProjectTypeColumn(
                code='project.type',   nicename='Project\nType',
                columnGroup='Project', editable=False, hidden=True
            ),
			projcol.ProjectStatusColumn(
                code='project.status', nicename='Project\nStatus',
                columnGroup='Project', editable=False, hidden=True
            ),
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
            ('date',                '',                     'date',     False,  {'html': True,
		                                                                         'dataSetter': taskwork_cell.dateCellData}),
            ('year',                '',                     'int',      False,  {'hidden': True}),
            ('month',               '',                     'int',      False,  {'hidden': True}),
            ('week',                '',                     'int',      False,  {}),
            ('username',            '',                     'str',      False,  {'textColor': Color2('#FED8B1')}),
            ('hours',               '',                     'float',    True,   {'singleClick': True,
                                                                                 'textColor': Color2('#FFFFE0')}),
            task_columns.TaskStepColumn(gridConfig=gridConfig),
            #('status',              'Sync Status',          'str',      True,   {'hidden': True}),
            ('sync_status',              'Sync\nStatus',     'str',      True,   {'hidden': True}),
            ('sync_errors',              'Sync\nErrors',     'str',      True,   {'hidden': True}),
            ('stupidError',         'Stupid\nErrors',        'str',      False,  {'columnGroup': 'Auditing', 'hidden': True, 'textColor': Color2('pink')}),

            ('taskgroup.category',  'Activity\nCategory',    'str',      False,  self._activityGroup(wordwrap=True)),
            #('taskgroup.category_number',
            #                        'Tg Category\nNumber',   'int',      False,  self._activityGroup()),
            ('taskgroup.label',     'Activity\nLabel',       'str',     False,  self._activityGroup(wordwrap=True)),
            ('taskgroup.ended',     'Activity\nEnded',       'bool',    False,   self._activityGroup()),
            ('taskgroup.number',    'Activity\nNumber',      'int',      False,  self._activityGroup()),

            ('asset.code',          'Asset\nName',           'str',      False,  {'columnGroup': 'Asset', 'hidden': True}),
            ('asset.id',            'Asset\nid',             'int',      False,  {'columnGroup': 'Asset', 'hidden': True}),
            ('asset.type',          'Asset\nType',           'str',      False,  {'columnGroup': 'Asset', 'hidden': False, 'alwaysVisible': True}),

            ('sequence.code',       'Sequence\nName',        'str',      False,  {'columnGroup': 'Sequence', 'hidden': True}),
            ('sequence.id',         'Sequence\nid',          'int',      False,  {'columnGroup': 'Sequence', 'hidden': True}),
            ('sequence.title',      'Sequence\nTitle',       'str',      False,  {'columnGroup': 'Sequence', 'hidden': True, 'wordwrap': True}),

            ('task.code',           'Task\nCode',            'str',      False,  self._taskGroup()),
            ('task.id',             'Task\nid',              'int',      False,  self._taskGroup()),
            ('task.status',         'Task\nStatus',          'str',      False,  self._taskGroup(hidden=False, alwaysVisible=True)),
            ('task.step',           'Task\nStep',            'str',      False,  self._taskGroup(hidden=True)),
            ('task.retired',        'Task\nRetired',         'int',      False,  self._taskGroup(hidden=True)),
            ('task.link_type',      'Task\nLinkType',        'str',      False,  self._taskGroup(hidden=False)),
            ('task.usernames',      'Task\nUsers',           'str',      False,  self._taskGroup()),

            ('comment',             '',                           'str',      True,    {}),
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
		        'tw_cached_tg_name': 204,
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



##import qshot.qgrid.delegates as qgrid_delegates
##from qshot.qt import QtGui
##class TgNumberDelegate(qgrid.delegates.BaseDelegate):
##	def __init__(self, *args, **kwargs):
##		super(TgNumberDelegate, self).__init__(*args, **kwargs)
##
##		self._colors = {
##		    'darkGrey': QtGui.QColor('darkgrey'),
##		    'black': QtGui.QColor('black'),
##		    'green': QtGui.QColor('green'),
##		    'orange':   QtGui.QColor('orange'),
##		    'black':    QtGui.QColor(1,1,1),
##		    'darkgreen':   QtGui.QColor(40, 100, 40),
##		    'orange':   QtGui.QColor('orange'),
##		    'orangeBrush':   QtGui.QBrush(QtGui.QColor('orange')),
##		    'yellow':   QtGui.QColor('yellow'),
##		    'grey200':  QtGui.QColor(200,200,200),
##		    'grey150':  QtGui.QColor(150,150,150),
##		    'darkGrey': QtGui.QColor('darkgrey')
##		}
##
##	def getColors2019(self, painter, option, index, columnConfig,
##                     itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
##		args = {k: v for k, v in locals().copy().items() if k!='self'}
##		fontColor, bgColor = qgrid.delegates.BaseDelegate.getColors2019(self, **args)
##		if rowDataX.get('taskgroup.taskgroup_default.number') != rowDataX.get('task.number'):
##			fontColor = self._colors['orange']
##		return fontColor, bgColor
##
##
##
##class TaskGroupIdDelegate(TgNumberDelegate):
##	def getColors2019(self, painter, option, index, columnConfig,
##                     itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
##		args = {k: v for k, v in locals().copy().items() if k!='self'}
##		fontColor, bgColor = qgrid.delegates.BaseDelegate.getColors2019(self, **args)
##		if rowDataX.get('taskgroup_id') != rowDataX.get('task.taskgroup_id'):
##			fontColor = self._colors['yellow']
##		return fontColor, bgColor


from qshot import qgrid

class CompareColumn(qgrid.columns.Column):
	_defaults = {
	    'datatype':   'str',
	    'name':       'PISS',
	    'nicename':   'Number\nnMisMatch',
	    'hidden':     True,
	    'separator': '<br>',
	    'html':       True,
	    'wordwrap':   False,
	    'color':      'yellow',
	    'editable':   1,
	    'copyText':   False,
	    'width':      100,
	    'showCellTooltip':True,
	    'columnGroup': 'Compare',
	    #'cellDelegateClass': TgNumberDelegate,
		#'backgroundColor': qtstyle.colors.versionSummary.gridBackground,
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
			    'groupValue': 'Ok',
			}
		else:
			return {
			    'value': values,
			    'tooltip': u'<br>'.join(u'%s: <b>%s</b>' % (col, rowDataX[col]) for col in self._columns),
			    'groupValue': 'Fail',
			    'display':   u'<font color=%s>%s</font>' % (
			        self._color, self._separator.join(map(unicode, values))
			    )
			}