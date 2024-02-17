import pprint

import qshot
from qshot.qsix import unicode
from qshot.qt import QtGui, QtCore, Qt # type: ignore
from qshot import qgrid
from qshot.entities.qclock.page.qclock_delegates import DayDelegate, IconDelegate
from qshot.entities.task.page.task_columns import TaskStepColumn
import qshot.config.tasks as config_tasks
import qshot.apps.qclock.config as clockconfig
from qshot.apps.qclock.config import columnkeys as _
import qshot.gui.columns.status
from qshot.entities.qclock.page.hour_column import DayColumn
from qshot.entities.qclock.page.activity_column import ProjectActivityColumn
qshot.entities.qclock.page.activity_column

if qshot.TYPE_CHECKING:
	from qshot.apps.qclock.datatypes import TaskWorkEntry

class ColumnConfig(qgrid.columns.ColumnConfig):
	def __init__(self, project, gridConfig):
		debug = {'columnGroup': 'Debug', 'hidden': 'dev' not in __file__}
		audit = {'columnGroup': 'Auditing', 'hidden': True}
		self._columns_config = [
            ('thumbnail',      '',  'filmstrip', False,  {'width': 42, 'hidden': False}),

		    #IconColumn('qr_icon', nicename='Icon'),

		    ProjectActivityColumn(),
		    #StepColumn('shittBallZ', nicename='Task\nStep', gridConfig=gridConfig),
		    StepColumn(_.qr_step, nicename='Task\nStep', gridConfig=gridConfig),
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
		    (_.qr_project+'.name',          'Project',            'str',      False,   {'hidden': True}),
			(_.qr_taskgroup+'.code2',       'Task\nGroup',        'str',      False,   {'hidden': True}),
		    (_.qr_week,                     'Week',               'int',      False,   {'hidden': True}),
		    (_.qr_asset+'.type',               'Asset Type',         'str',      False,   {'hidden': True}),


		    (_.qr_data_type,                'Type',               'str',      False,   {'columnGroup': 'Auditing', 'hidden': True}),
		    ('code',                        'SortColumn',         'str',      False,   {'columnGroup': 'Auditing', 'hidden': True, 'dataSetter': self._sortColumnSetter}),

		    (_.qr_taskgroup+'.category',       'Activity\nCategory', 'int',      False,   {'columnGroup': 'Activity', 'hidden': True}),
		    (_.qr_taskgroup+'.ended',          'Activity\nEnded',    'bool',     False,   {'columnGroup': 'Activity', 'hidden': True}),
		    (_.qr_taskgroup+'.id',             'Activity\nId',       'int',      False,   {'columnGroup': 'Activity', 'hidden': True}),
		    (_.qr_taskgroup+'.number',         'Activity\nNumber',   'int',      False,   {'columnGroup': 'Activity', 'hidden': True}),
		    (_.qr_taskgroup+'_project',        'Activity\nProject',  'str',      False,   {}), #{'columnGroup': 'Activity', 'hidden': False}),
		    (_.qr_taskgroup+'.project_id',     'Activity\nProject Id','int',      False,   {'columnGroup': 'Activity', 'hidden': True}),

		    (_.qr_task+'.status',              'Task\nStatus',       'str',      False,   {'columnGroup': 'Task', 'hidden': True}),
		    (_.qr_task+'.usernames',           'Task\nUser',         'str',      False,   {'columnGroup': 'Task', 'hidden': True}),
		    (_.qr_task+'.code',                'Task\nCode',         'str',      False,   {'columnGroup': 'Task', 'hidden': True}),
		    (_.qr_task+'.retired',             'Task\nRetired',      'bool',     False,   {'columnGroup': 'Task', 'hidden': True}),
		    (_.qr_task+'.step',                'Task\nStep',         'str',      False,   {'columnGroup': 'Task', 'hidden': True}),
		    (_.qr_task+'.id',                  'Task\nId',           'int',      False,   {'columnGroup': 'Task', 'hidden': True}),
		    (_.qr_task+'.link_type',           'Task\nLinkType',     'str',      False,   {'columnGroup': 'Task', 'hidden': True}),
		    (_.qr_task+'.project',             'Task\nProject',      'str',      False,   {}), #{'columnGroup': 'Activity', 'hidden': False}),
		    (_.qr_task+'.project_id',          'Task\nProject Id',   'id',       False,   {'columnGroup': 'Activity', 'hidden': True}),
			StatusColumn(_.qr_workstatus, width=20, nicename='Hours\nApproval', gridConfig=gridConfig),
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
					'title', 'total', 'thumbnail',
					'mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'
					)):
				col[-1]['hidden'] = True

			if isinstance(col, tuple) and '.' in col[0]:
				col[-1]['dataSetter'] = dotNotationColumnTempHack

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
		total = sum([day[_.tw_hours] for day in rowDataX[_.qr_days].values()])
		return {
		    'value': total,
		    'display': _formatFloat(total, '0')
		}

	def _sortColumnSetter(self, x, xx, xxx, data):
		return {
		    'value':   data[_.qr_code],
		    'display': data[_.qr_code],
		    'sort':    data[_.qr_code],
		    'group':   data[_.qr_code],
		}

	def _relationColumn(self, x, xx, colConfig, data):
		data = data[colConfig.code]
		return {
		    'value': pprint.pformat(data),
			'display': unicode(data),
			'hello':'4jr03h'
		}

def dotNotationColumnTempHack(x, xx, colConfig, data):
	tokens = colConfig.code.split('.')
	value = data[tokens[0]][tokens[1]]
	return {
		'value': value,
		'display': unicode(value),
		'hello':'3ed02j'
	}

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
		    'sort': rowDataX[_.qr_code], # qr_code
		    'pixmap':  pixmap,
		    'hello':   '1s2qs2eed'
		}
		return entry

##	def toolTipSetter2019(self, _, colConfigX, rowDataX, cellDataX):
##		if clockconfig.QCLOCK_DEV:
##			return qclock_columns_scratch.toolTipSetter(
##				self, _, colConfigX, rowDataX, cellDataX
##			)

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
		if col.code=='qr_task_status':
			# We actually have two status columns - one for task status and one for hours approval
			# For the task column, we'll only show task status on seq/asset tasks
			dataType = clockrow[_.qr_data_type].split(' ')[0]
			if dataType not in clockconfig.TASK_TYPES['qshot']:
				return self._empty
		return super(StatusColumn, self).dataSetter(x, xx, col, clockrow)

	def statusStepThings(self, clockrow):
		key = (clockrow.entity_type, clockrow[_.qr_project]['name'])
		if key not in self._statuses:
			self._statuses[key] = config_tasks.get_statuses(*key)
		return self._statuses[key]

##	def toolTipSetter2019(self, _, colConfigX, rowDataX, cellDataX):
##		if clockconfig.QCLOCK_DEV:
##			return qclock_columns_scratch.toolTipSetter(
##				self, _, colConfigX, rowDataX, cellDataX
##			)


class StatusContextMenu(status_columns.StatusContextMenu):
	def statusStepThings(self):
		dataType = self.firstEntity[_.qr_data_type].split(' ')[0]
		if dataType in clockconfig.TASK_TYPES['qshot']:
			return config_tasks.get_statuses(
			    'Task',
			    self.firstEntity[_.qr_project]['name']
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
	def toolTipSetter2019(self, _x, colConfigX, rowDataX, cellDataX):
		if qshot.DEBUGMODE:
			data = rowDataX.__dict__.copy()
			for col in (_.qr_project, _.qr_asset, _.qr_sequence, _.qr_user, _.qr_task):
				try:
					data[col][col] = '{code}/{id}'.format(**data[col])
				except:
					data[col] = 'xxxxx'
			return '<pre>%s</pre> <font color=grey> # 93hdqa</font>' % pprint.pformat(data)
		return ''
