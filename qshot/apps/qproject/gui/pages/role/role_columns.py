import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot import qgrid
import qshot.config.tasks as config_tasks
import qshot.gui.columns.icon_columns as icon_columns
from qshot.entities.task.page.task_columns import TaskProjectColumn

class ColumnConfig(qgrid.columns.ColumnConfig):
	def __init__(self, project, gridConfig):

		self._columns_config = [
			# code,                 name         datatype editable, hidden config
			('id',                 '',          'int',       False,  True,  {}),
			('order',             '',           'int',      False,  True, {}),
			TaskProjectColumn(editable=False),
			('projectname_override', 'ProjectName\nOverride',
			                                    'bool',     False,  True,  {'columnGroup': 'Debug'}),
			('project_id',            'Project\nId',       'int',      False,  True,  {'columnGroup': 'Database Ids'}),
			('project_fm',            'Project\nFm',       'int',      False,  True,  {'columnGroup': 'Database Ids'}),

			('departmentname',     'Department','str',      False,  False,  {'columnGroup': 'Debug'}),
			('department_id',      'Department\nId',          'int',      False,  True,  {'columnGroup': 'Database Ids'}),
			('department_fm',      'Department\nFm',          'int',      False,  True,  {'columnGroup': 'Database Ids'}),

			('code',               '',          'str',      False,  True,  {'columnGroup': 'Debug'}),
			('name',               '',          'str',      True,   False, {}),
			('name_override',      'Name\nOverride',          'bool',     False,  True,  {'columnGroup': 'Debug'}),
			('baserole_id',       'BaseRole\nId',          'int',      False,  True,  {'columnGroup': 'Database Ids'}),

			('username',           'User',      'str',      False,  False, {}),
			('user_id',            '',          'int',      False,  True,  {'columnGroup': 'Database Ids'}),
			('user_fm',            '',          'int',      False,  True,  {'columnGroup': 'Database Ids'}),

			('start_date',        'Start',      'date',     True,   False,  {}),
			('end_date',          'End',        'date',     True,   False,  {}),
			('status',            '',           'str',      True,   False,  {}),
			('location',          '',           'str',      True,   False,  {}),
			('tagstr',            '',           'str',      True,   False,  {}),
			('workload',          '',           'int',      True,   False,  {}),
			('primary_position',  'Primary\nPosition',           'bool',     True,   False,  {}),
			('employment_type',   'Employment\nType',           'str',      True,   False,  {}),
			('comment',           '',           'str',      True,   False,  {}),
			('sync_status',       'Sync\nStatus',           'str',      False,  True, {'columnGroup': 'Debug'}),
			('sync_date',         'Sync\nDate',           'datetime', False,  True, {'columnGroup': 'Debug'})
		]

		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {
				'code': 214,
				'comment': 35,
				'created_by_str': 52,
				'department_fm': 48,
				'departmentname': 88,
				'end_date': 91,
				'id': 35,
				'name': 133,
				'name_override': 36,
				'primary_position': 49,
				'projectname': 176,
				'start_date': 83,
				'username': 99,
				'workload': 60},
		    'columns_hide': [],
		    'tooltips': {}
		}
		self.do_that_thing()

class StepColumn(qgrid.columns.Column):
	_defaults = {
		'datatype': 'str',
		'name': 'step',
		'editable': qshot.DEBUGMODE,
		'hidden': False,
		'nicename': 'Step',
		'cellDelegateClass': icon_columns.IconTextDelegate,
	}
	_steps_by_entity_type = {}
	_steps = {}
	def __init__(self, *args, **kwargs):
		super(StepColumn, self).__init__(*args, **kwargs)
		self._stepConfig = config_tasks.get_steps_all()
		self._steps = {}

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):

		step = rowDataX['step']
		if step not in self._steps:
			self._getStep(step)
		return self._steps[step]

	def _getStep(self, step):
		if step not in self._steps:
			stepConfig = self._stepConfig.get(step)
			if stepConfig:
				self._steps[step] = {
					'value': stepConfig,
					'display': stepConfig.name,
					'sort': stepConfig.weight,
					'pixmap': stepConfig.icon.QPixmap,
					'hello': 'd2d2q'
				}
			else:
				self._steps[step] = {
					'value': step,
					'display': step.capitalize(),
					'sort': step,
					'hello': 'dqdq2d2q'
				}
		return self._steps[step]