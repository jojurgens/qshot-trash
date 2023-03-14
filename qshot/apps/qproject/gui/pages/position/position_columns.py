import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.color import Color2
from qshot import qgrid
import qshot.config.tasks as config_tasks
import qshot.gui.columns.icon_columns as icon_columns
from qshot.entities.task.page.task_columns import TaskProjectColumn

class ColumnConfig(qgrid.columns.ColumnConfig):
	def __init__(self, project, gridConfig):
		grey = Color2('#BAA793')
		departmentGroup = {'columnGroup': 'Department', 'textColor':  Color2('pink')}
		projectGroup    = {'columnGroup': 'Project', 'textColor':  Color2('yellow')}
		userGroup       = {'columnGroup': 'User', 'textColor':  Color2('lightblue')}
		baseRoleGroup   = {'columnGroup': 'BaseRole', 'textColor':  Color2('#BAA793')}

		phld = '\nPl.hldr'
		self._columns_config = [
			# code,                  name               datatype editable, hidden config
			('id',                   '',                'int',      False,  True,  {}),
			('fm',                   '',                'int',      False,  True,  {}),
			('order',                '',                'int',      False,  True, {}),

			('code',               '',                  'str',      False,  True,  {}),
			#('name_cached',        '',                  'str',      True,   False, {}),
			#('name_override',      'Name\nOverride',    'bool',False,  True,  {}),

			# baserole
			('rolename',          'Role',           'str',      False,  True,  baseRoleGroup),
			('role_id',            'Role\nId',       'int',      False,  True,  baseRoleGroup),
			('role_placeholder',  'Role'+phld,      'bool',     False,  True,  baseRoleGroup),

			# project
			TaskProjectColumn(name='projectname', editable=False, columnGroup='Project'),
			#('_projectname_override', ('ProjectName'
			#						  '\nOverride'),    'bool',     False,  True,  projectGroup),
			('project_id',            'Project\nId',    'int',      False,  True,  projectGroup),
			#('project_fm',            'Project\nFm',    'int',      False,  True,  projectGroup),
			('project_placeholder',   'Project'+phld, 'bool', False, True,  projectGroup),

			# department
			('departmentname',     'Department',        'str',      False,  False, departmentGroup),
			('department_id',      'Dept\nId',    'int',      False,  True,  departmentGroup),
			('department_placeholder','Dept'+phld,'bool',     False,  True,  departmentGroup),


			('username',           'User',              'str',      False,  False, userGroup),
			('user_id',            'Usr\nId',             'int',      False,  True,  userGroup),
			('user_placeholder',  'Usr'+phld,          'bool',     False,  True,  userGroup),

			('start_date',        'Start',              'date',     True,   False,  {}),
			('end_date',          'End',                'date',     True,   False,  {}),
			('status',            '',                   'str',      True,   False,  {}),
			('location',          '',                   'str',      True,   False,  {}),
			('tagstr',            '',                   'str',      True,   False,  {}),
			('workload',          'Work\nLoad',                   'int',      True,   False,  {}),
			('primary_position',  'Primary\nPosition',  'bool',     True,   False,  {}),
			('employment_type',   'Employment\nType',   'str',      True,   False,  {}),
			('comment',           'Cmt',                   'str',      True,   False,  {}),
			('sync_status',       'Sync\nStatus',       'str',      False,  True, {}),
			('sync_date',         'Sync\nDate',         'datetime', False,  True, {}),


		]
		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {
				'departmentname': 76,
				'project_placeholder': 48,
				'projectname': 84,
				'rolename': 110,
				'user_placeholder': 35,
				'code': 324,
				'comment': 35,
				'created_by_str': 52,
				'end_date': 91,
				'id': 35,
				'name_cached': 55,
				'name_override': 44,
				'primary_position': 49,
				'start_date': 83,
				'workload': 35
			},
		    'columns_hide': [],
		    'tooltips': {}
		}
		self.do_that_thing()

	def setHeaderToolTips(self):
		import pprint
		from qshot.sql.model import Position
		columns = Position.columns(relationships=False)
		schemas = Position._get_column_info(detailed=True)
		for name, col in Position.columns().items():
			if name in self.columns_by_name:
				text = ''
				doc = col.columns[0].doc
				if doc:
					text = self.columns_by_name['headerToolTip'] = doc
					text += '<br>'
				col_schema = {}
				for k, v in schemas[name].items():
					if v not in (None, '', [], {}) and k not in ('doc', 'nullable'):
						col_schema[k] = v
					if name.endswith('_id') or name.endswith('name'):
						relation_column = name.replace('_id', '').replace('name', '')
						relationship = schemas.get(relation_column, {}).get('relationship')
						if relationship:
							col_schema['relationship'] = relationship
				text += '<pre> %s</pre>' % pprint.pformat(col_schema)
				self.columns_by_name[name]['headerToolTip'] = text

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