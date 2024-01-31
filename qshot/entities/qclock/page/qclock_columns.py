import pprint

import qshot
from qshot.qsix import unicode
from qshot.qt import QtGui, QtCore, Qt # type: ignore
from qshot import qgrid
from qshot.entities.qclock.page.qclock_delegates import DayDelegate, IconDelegate
from qshot.entities.task.page.task_columns import TaskStepColumn
import qshot.config.tasks as config_tasks
import qshot.apps.qclock.config as clockconfig
import qshot.gui.columns.status
from qshot.entities.qclock.page import qclock_columns_scratch


if qshot.TYPE_CHECKING:
	from qshot.apps.qclock.datatypes import TaskWorkEntry


_QCLOCK_3_QSHOT_TASK_TITLE = u"""
<b>
    <font color={headingColor}>
    {qr_task[code]}
    </font>
</b><br>{messages}
<font color={textColor}>
    {prname}
</font><br>
"""


_QCLOCK_3_QORE_TITLE = u"""
<b>
    <font color={headingColor}>
    {qr_taskgroup_label}
    </font>
</b><br>{messages}
<font color={textColor}>
    {prname}
</font><br>
"""

class ColumnConfig(qgrid.columns.ColumnConfig):
	def __init__(self, project, gridConfig):
		debug = {'columnGroup': 'Debug', 'hidden': 'dev' not in __file__}
		audit = {'columnGroup': 'Auditing', 'hidden': True}
		self._columns_config = [
            ('thumbnail',      '',  'filmstrip', False,  {'width': 42, 'hidden': False}),

		    #IconColumn('qr_icon', nicename='Icon'),

		    ('title', 'Project/Activity',  'str',    True, {
				'html': True,
				'dataSetter': self.titleDataSetter,
				'saveWidthMinimum': 211,
				'wordwrap': True
				}),
		    StepColumn('shittBallZ', nicename='Task\nStep', gridConfig=gridConfig),
		    StatusColumn('qr_status', nicename='Task\nStatus', gridConfig=gridConfig),

		    DayColumn('mon'),
		    DayColumn('tue'),
		    DayColumn('wed'),
		    DayColumn('thu'),
		    DayColumn('fri'),
		    DayColumn('sat'),
		    DayColumn('sun'),

		    ('total',                       'Total',           'funkyfloat', False,   {'dataSetter': self._sumRow,
		                                                                               'cellDelegateClass': DayDelegate}),
		    ('id',                          '',                   'id',       False,    audit),
		    ('source',                      ' ',                  'str',      False,   {'hidden': True}),
		    ('qr_project_name',             'FM Project',         'str',      False,   debug),
		    ##('qr_projectname',            'QS Project',         'str',      False,   debug),
			##('qr_taskgroup_category',     'Task\nCategory',     'str',      False,   {'hidden': True}),
			('qr_taskgroup_label',          'Task\nGroup',        'str',      False,   debug),
		    ('qr_name',                     'Name',               'str',      False,   debug),
		    ('qr_week',                     'Week',               'int',      False,   debug),
		    ('qr_fetched',                  'Fetched',            'datetime', False,   debug),
		    ('qr_asset_type',               'Asset Type',         'str',      False,   {'hidden': True}),


		    ('qr_number',                   'Nfi Number',         'int',      False,   {'hidden': True}),
		    ('qr_data_type',                'Type',               'str',      False,   {'columnGroup': 'Auditing', 'hidden': True}),
		    ('code',                        'SortColumn',         'str',      False,   {'columnGroup': 'Auditing', 'hidden': True, 'dataSetter': self._sortColumnSetter}),

		    ('qr_taskgroup_category',       'Activity\nCategory', 'int',      False,   {'columnGroup': 'Activity', 'hidden': True}),
		    ('qr_taskgroup_category_number','Activity\nCat Num',  'str',      False,   {'columnGroup': 'Activity', 'hidden': True}),
		    ('qr_taskgroup_ended',          'Activity\nEnded',    'bool',     False,   {'columnGroup': 'Activity', 'hidden': True}),
		    ('qr_taskgroup_id',             'Activity\nId',       'int',      False,   {'columnGroup': 'Activity', 'hidden': True}),
		    ('qr_taskgroup_label2',         'Activity\nLabel',    'str',      False,   {'columnGroup': 'Activity', 'hidden': True}),
		    ('qr_taskgroup_number',         'Activity\nNumber',   'int',      False,   {'columnGroup': 'Activity', 'hidden': True}),
		    ('qr_taskgroup_project',        'Activity (taskgroup)\nProject',  'str',      False,   {}), #{'columnGroup': 'Activity', 'hidden': False}),
		    ('qr_taskgroup_project_id',     'Activity\nProject Id','id',      False,   {'columnGroup': 'Activity', 'hidden': True}),

		    ('qr_task_status',              'Task\nStatus',       'str',      False,   {'columnGroup': 'Task', 'hidden': True}),
		    ('qr_task_usernames',           'Task\nUser',         'str',      False,   {'columnGroup': 'Task', 'hidden': True}),
		    ('qr_task_code',                'Task\nCode',         'str',      False,   {'columnGroup': 'Task', 'hidden': True}),
		    ('qr_task_retired',             'Task\nRetired',      'bool',     False,   {'columnGroup': 'Task', 'hidden': True}),
		    ('qr_task_step',                'Task\nStep',         'str',      False,   {'columnGroup': 'Task', 'hidden': True}),
		    ('qr_task_id',                  'Task\nId',           'int',      False,   {'columnGroup': 'Task', 'hidden': True}),
		    ('qr_task_link_type',           'Task\nLinkType',     'str',      False,   {'columnGroup': 'Task', 'hidden': True}),
		    ('qr_task_project',             'Task\nProject',      'str',      False,   {}), #{'columnGroup': 'Activity', 'hidden': False}),
		    ('qr_task_project_id',          'Task\nProject Id',   'id',       False,   {'columnGroup': 'Activity', 'hidden': True}),
		    ('qr_projectname',              'TimeLog (taskwork)\nProject', 'str', False,   {}),


		]

		for boogie in ('asset', 'project', 'sequence', 'task', 'taskgroup', 'user'):
			self._columns_config.append({
			    'code': 'qr_'+boogie,
			    'nicename': boogie.capitalize() + '\nData',
			    'datatype': 'str',
			    'editable': False,
			    'columnGroup': 'Debug',
			    'hidden': True,
			     'html': True,
			     'dataSetter': self._relationColumn,
			     'showCellTooltip': True
			})
		for col in self._columns_config:
			if (isinstance(col, tuple)
			    and col[0] not in (
					'title', 'total', 'thumbnail', 'mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'
					)):
				col[-1]['hidden'] = True

		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {
		        'code': 137,
		        'fm_activity_id': 60,
		        'fm_category_label': 51,
		        'hrs_activity_label': 67,
		        'hrs_activity_name': 67,
		        'title': 211,
				'shittBallZ': 30
		        },
		    'columns_hide': [],
		    'tooltips': {}
		}
		self.do_that_thing()

	def _emptySpacerHack(self, x, xx, colConfigX, rowDataX):
		return {'value': '', 'display': ''}

	def _sumRow(self, x, xx, colConfigX, rowDataX):
		total = sum([day.tw_hours for day in rowDataX.qr_days.values()])
		return {
		    'value': total,
		    'display': _formatFloat(total, '0')
		}

	def titleDataSetter(self, x, xx, xxx, data):
		qshot.qsix.reload(qclock_columns_scratch)
		return qclock_columns_scratch.activityProjectSetter(self, x, xx, xxx, data)
		if data.qr_task['link_type'] == 'Qore':
			html_tpl = _QCLOCK_3_QORE_TITLE#\
		else:
			html_tpl = _QCLOCK_3_QSHOT_TASK_TITLE

		if (
		    not qshot.REST
		    and not (
		        data.qr_task_project_id
		        == data.qr_taskgroup_project_id
		        == data.qr_project['id']
		        )):
			messages = '<font color=yellow>ERROR - please tell pipe!</font>'
		else:
			messages = ''

		html = html_tpl.format(
		    prname          = data.qr_project_name,
		    taskgroup_label = data.qr_taskgroup_label,
		    messages        = messages,
		    headingColor    = 'lightblue' if qshot._GUI_STYLE=='dark' else 'blue',
		    textColor       = 'lightgrey' if qshot._GUI_STYLE=='dark' else 'grey',
		    **data
		)

		return {
		    'value': data.qr_taskgroup_label,
		    'display': html,
		    'sort': data.code, # qr_code
		    'group': data.qr_project_name
		}

	def _sortColumnSetter(self, x, xx, xxx, data):
		return {
		    'value': data.code,
		    'display': data.code,
		    'sort': data.code, # qr_code
		    'group': data.code
		}

	def _relationColumn(self, x, xx, colConfig, data):
		data = data[colConfig.code]
		return {
		    'value': pprint.pformat(data),
			'display': unicode(data),
			'hello':'4jr03h'
		}

class DayColumn(qgrid.columns.Column):
	# ToDo: Merge overlapping functionality
	if 0:
		from qshot.entities.qclodk.page.qclock_columns import DayColumn
		from qshot.entities.taskworkpivot.page.taskworkpivot_columns import DayColum
		from qshot.entities.qclock.page.qclock_columns_scratch import dayColumn_dataSetter
		from qshot.entities.taskworkpivot.page.taskworkpivot_columns_scratch import dayColumn_dataSetter


	def __init__(self, code, **kwargs):
		super(DayColumn, self).__init__(
		    code, code.capitalize(),
		    datatype = 'float',
		    editable = True,
		    cellDelegateClass = DayDelegate,
		    singleClick = True,
		    columnGroup = 'Days'
		)

	def dataSetter(self, x, xx, colConfigX, rowDataX):
		return qclock_columns_scratch.dayColumn_dataSetter(self, x, xx, colConfigX, rowDataX)

	def toolTipSetter2019(self, item, colConfigX, rowDataX, cellDataX):
		return qclock_columns_scratch.toolTipSetter(self, item, colConfigX, rowDataX, cellDataX)

class IconColumn(qgrid.columns.Column):
	_pixmaps = {}
	iconSize  = 20

	def __init__(self, *args, **kwargs):
		self._defaults = {
		    'nicename': '',
		    'width': 30,
		    'cellDelegateClass': IconDelegate, #icon_columns.IconTextDelegate_scaleIcon
		}
		super(IconColumn, self).__init__(*args, **kwargs)

	def dataSetter(self, x, xx, colConfigX, rowDataX):
		icon = rowDataX[colConfigX.code]
		if icon:
			if icon not in self._pixmaps:
				pixmap = icon.QPixmap.scaled(self.iconSize , self.iconSize ,
				                             Qt.IgnoreAspectRatio,Qt.SmoothTransformation)
				self._pixmaps[icon] = pixmap
			else:
				pixmap = self._pixmaps[icon]
		else:
			pixmap = None

		entry = {
		    'value':   '',
		    'display':  '',
		    'sort': rowDataX.code, # qr_code
		    'pixmap':  pixmap,
		    'hello':   '1s2qs2eed'
		}
		return entry

	def toolTipSetter2019(self, _, colConfigX, rowDataX, cellDataX):
		if clockconfig.QCLOCK_DEV:
			return qclock_columns_scratch.toolTipSetter(
				self, _, colConfigX, rowDataX, cellDataX
			)

def _formatFloat(value, zero=''):
	if not value:
		return zero
	else:
		decimal = str(value).split('.')[1]
		if len(decimal)==1 and decimal=='0':
			valuestr = str(int(value))
		else:
			valuestr = str(value)
	return valuestr

import qshot.gui.columns.status as status_columns
class StatusColumn(status_columns.StatusColumn):
	def __init__(self, *args, **kwargs):
		self._defaults = self.statusStepThingsDefaults()
		self._statuses = {}
		super(StatusColumn, self).__init__(*args, **kwargs)

	def statusStepThingsDefaults(self):
		defaults = super(StatusColumn, self).statusStepThingsDefaults()
		defaults['cellContextMenu'] = StatusContextMenu
		return defaults

	def dataSetter(self, x, xx, col, clockrow):
		dataType = clockrow.qr_data_type.split(' ')[0]
		if dataType in clockconfig.TASK_TYPES['qshot']:
			return super(StatusColumn, self).dataSetter(x, xx, col, clockrow)
		else:
			return self._empty

	def statusStepThings(self, clockrow):
		key = (clockrow.entity_type, clockrow.qr_project_name)
		if key not in self._statuses:
			self._statuses[key] = config_tasks.get_statuses(*key)
		return self._statuses[key]

	def toolTipSetter2019(self, _, colConfigX, rowDataX, cellDataX):
		if clockconfig.QCLOCK_DEV:
			return qclock_columns_scratch.toolTipSetter(
				self, _, colConfigX, rowDataX, cellDataX
			)


class StatusContextMenu(status_columns.StatusContextMenu):
	def statusStepThings(self):
		dataType = self.firstEntity.qr_data_type.split(' ')[0]
		if dataType in clockconfig.TASK_TYPES['qshot']:
			return config_tasks.get_statuses(
			    'Task',
			    self.firstEntity.qr_project_name
			)
		else:
			#config_tasks.get_statuses('Qore', '')
			return []

	def _emit(self, status_code):
		self._log.debug('Emit status: %s' % status_code)
		args = {
		    'taskworks': self.selectedEntities(),
		    'status': status_code
		}
		app = qshot.get_app(self)
		app.message_from_child(clockconfig.constants.SET_TASK_STATUS, args)

class StepColumn(TaskStepColumn):
	def toolTipSetter2019(self, _, colConfigX, rowDataX, cellDataX):
		if qshot.DEBUGMODE:
			data = rowDataX.__dict__.copy()
			for col in ('qr_project', 'qr_asset', 'qr_sequence', 'qr_user', 'qr_task'):
				try:
					data[col][col] = '{code}/{id}'.format(**data[col])
				except:
					data[col] = 'xxxxx'
			return '<pre>%s</pre> <font color=grey> # 93hdqa</font>' % pprint.pformat(data)
		return ''
