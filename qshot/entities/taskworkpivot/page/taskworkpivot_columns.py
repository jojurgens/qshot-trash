import json, pprint
import qshot
from qshot import qgrid
from qshot.entities.task.page import task_columns
import qshot.qgrid.formatters as frm
from qshot.entities.taskworkpivot.page import activity_column
from  qshot.qt.color import Color2
from qshot.entities.taskworkpivot.page import hour_column, activity_column
import qshot.gui.columns.status as status_columns
import qshot.apps.qclock.config as clockconfig
from qshot.apps.qclock.config import columnkeys as _
import qshot.config.tasks as config_tasks
from qshot.gui.widgets import value_widgets
from qshot.qgrid2.delegates.delegates import FunkyFloatDelegate
import qshot.gui.columns.status as stepstatus_columns



import qshot.entities.project.page.project_columns as projcol

"""
import qshot.api.project.icons as picons

class ProjectColumn(qgrid.columns.Column):
	def dataSetter(self, x, xx, xxx, data):
		icon = picons.get_project_logo(data.qr _project['code'])
		if not icon:
			icon = picons.get_project_icon(data.qr _project)
		if icon:
			icon = icon.resource()
		else:
			icon = qicons.gui.transparent.resource()

		html = html_tpl.format(
			icon = icon,
			transparent = qicons.gui.transparent.resource(),
			iconSize = 16,
		    prname = data[_.qr_project]['name'],
		    taskgroup_label = data[_.qr_taskgroup_label],
		    messages = messages,
		    headingColor = 'lightblue' if qshot._GUI_STYLE=='dark' else 'blue',
		    textColor = 'lightgrey' if qshot._GUI_STYLE=='dark' else 'grey',
		    **data
		)

		return {
		    'value': data[_.qr _taskgroup_label],
		    'display': html,
		    'sort': data.code, # qr_code
		    'group': data[_.qr _project]['name']
		}
"""

class ColumnConfig(qgrid.columns.ColumnConfig):
	_columnsVersion = '3.14.0-beta1x3s2'
	_restorePrefs = {
		'all': False, 'order': True, 'visible': True, 'hidden': True, 'widths': True
	}

	def __init__(self, project, gridConfig):
		if gridConfig:
			hoursPage = gridConfig.get('yippeti-yappeti-boom-boom-boom') is None
		else:
			hoursPage = False

		self._columns_config = [
			# code                        name                      dtype   editable  config
            ('thumbnail',                 '',                       'filmstrip', False, {'width': 40}),

            ('id',                        'Task\nId',               'int',   False,  {'columnGroup': 'Auditing', 'hidden': True}),
            ('task.sequence_id',          'Task\nSeq Id',           'int',   False,  {'columnGroup': 'Auditing', 'hidden': True}),
            ('task.asset_id',             'Task\nAsset Id',         'int',   False,  {'columnGroup': 'Auditing', 'hidden': True}),
            ('taskgroup.id',               'Activity\nid',          'int',   False,  {'columnGroup': 'Auditing', 'hidden': True}), # hacky use of old column names - taskgroup_id, not taskgroup.id
            ('user.id',                   'User\nid',               'int',   False,  {'columnGroup': 'Auditing', 'hidden': True}), # hacky use of old column names - taskgroup_id, not taskgroup.id

		    stepstatus_columns.StatusColumn(editable=False),

            task_columns.TaskProjectColumn(
                code='project.name',      nicename='Project\nName',
                wordwrap=True,            editable=False
            ),

            ('project.code',              'Project\nCode',          'str',   False,   {'wordwrap': False,
                                                                                       'hidden': True}),
            ('project.department',        'Project\nDepartment',    'int',   False,   {'hidden': True,
                                                                                       'dataSetter': projcol.departmentDataSetter,
                                                                                       'columnGroup': 'Project'}),

            projcol.ProjectTypeColumn(
                code='project.type',      nicename='Project\nType', editable=False, hidden=True, columnGroup='Project'
            ),
            projcol.ProjectStatusColumn(
                code='project.status',    nicename='Project\nStatus', editable=False, hidden=True, columnGroup='Project'
            ),
            activity_column.ActivityColumn(),

            ('username',                  'User',                   'str',   False,  {'hidden': hoursPage}),
            ('total',                     'Total\nHours',           'str',   False,  {'align': 'right',
                                                                                       'textColor': Color2('lightblue')}),
            #('status',                  'Sync Status',            'str',   True,   {'hidden': True}),
            ('total_days',                'Total\nDays',            'str',   False,  {'align': 'right',
                                                                                       'textColor': Color2('lightblue')}),
            'DAY_COLUMNS_GO_HERE',

            ('taskgroup.category',        'Activity\nCategory',     'str',   False,  {'wordwrap': True,  'hidden': True}),
            ('taskgroup.label',           'Activity\nLabel',        'str',   False,  {'wordwrap': True,  'hidden': True}),
            ('taskgroup.ended',           'Activity\nEnded',        'bool',  False,  {'wordwrap': True,  'hidden': True}),
            ('taskgroup.number',          'Nfi\nNumber',            'int',   False,  {'wordwrap': False, 'hidden': True}),
            ('taskgroup.category_number', 'Activity Category\nNumber',
                                                                     'int',   False,  {'wordwrap': False, 'hidden': True}),

            #('task.code',                 'Task',                   'str',   False,  {'columnGroup': 'Task', 'wordwrap': True, 'hidden': 0}),
            StatusColumn(
				code='task.status', nicename='Task\nStatus',
				columnGroup='Task', editable=False
			),
            task_columns.TaskStepColumn(gridConfig=gridConfig, nicename='Task\nStep'),
			('task.link_type',            'Task\nLink Type',        'str',   False,  {'columnGroup': 'Task', 'hidden': True}),
            ('task.usernames',            'Task\nUser',             'str',   False,  {'columnGroup': 'Task', 'hidden': True}),
		]

		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {
				'9': 30,
				'code': 164,
				'created_at': 79,
				'created_by_str': 74,
				'id': 30,
				'project.code': 96,
				'project.department': 63,
				'project.name': 126,
				'project.status': 69,
				'project.type': 117,
				'step': 44,
				'task.code': 80,
				'task.status': 30,
				'task.step': 30,
				'task.usernames': 76,
				'taskgroup.category': 96,
				'taskgroup.category_number': 48,
				'taskgroup.ended': 30,
				'taskgroup.label': 159,
				'taskgroup.number': 57,
				'thumbnail': 40,
				'total_days': 46,
				'updated_at': 40,
				'updated_by_str': 126,
				'username': 65
			},
		    'columns_hide': {},
		    'tooltips': {}
		}
		idx = self._columns_config.index('DAY_COLUMNS_GO_HERE')
		self._columns_config.pop(idx)
		for i in range(1, 32):
			self._columns_config.insert(idx, hour_column.DayColumn(str(i)))
			idx += 1
		self.do_that_thing()

	def date_dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		cellData = frm.date_dataSetter(itemX, rowObjectX, colConfigX, rowDataX)
		cellData['display'] = cellData['display'].replace(', 00:00', '')
		cellData['group'] = cellData['display'].split('\n')[0]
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


class StatusColumn(status_columns.StatusColumn):
	def __init__(self, *args, **kwargs):
		self._defaults = self.statusStepThingsDefaults()
		self._statuses = {}
		super(StatusColumn, self).__init__(*args, **kwargs)

	def statusStepThingsDefaults(self):
		defaults = super(StatusColumn, self).statusStepThingsDefaults()
		defaults['cellContextMenu'] = None # StatusContextMenu
		return defaults

	def dataSetter(self, x, xx, col, rowData):
		linkType = rowData['task.link_type']
		if linkType in clockconfig.TASK_TYPES['qshot']:
			return super(StatusColumn, self).dataSetter(x, xx, col, rowData)
		else:
			return self._empty

	def statusStepThings(self, clockrow):
		key = (clockrow[_.qr_entity_type], clockrow[_.qr_project]['name'])
		if key not in self._statuses:
			self._statuses[key] = config_tasks.get_statuses(*key)
		return self._statuses[key]

	def toolTipSetter2019(self, _, colConfigX, rowDataX, cellDataX):
		pass
		#if clockconfig.QCLOCK_DEV:
		#	return qclock_columns_scratch.toolTipSetter(
		#		self, _, colConfigX, rowDataX, cellDataX
		#	)
"""
class StatusContextMenu(status_columns.StatusContextMenu):
	def statusStepThings(self):
		linkType = self.firstEntity['task.link_type']
		if linkType in clockconfig.TASK_TYPES['qshot']:
			return config_tasks.get_statuses(
			    'Task',
			    self.firstEntity['project.code']
			)
		return []

	def _emit(self, status_code):
		self._log.debug('Emit status: %s' % status_code)
		args = {
		    'taskworks': self.selectedEntities(),
		    'status': status_code
		}
		app = qshot.get_app(self)
		app.message_from_child(clockconfig.constants.SET_TASK_STATUS, args)
"""