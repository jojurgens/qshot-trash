import qshot
from qshot import qgrid
##from qshot.sql.model import ProjectService

class ColumnConfig(qgrid.columns.ColumnConfig2):
	#table = ProjectService
	#_autoSchema = qshot.constants.QGRID_AUTO_SCHEMA

	_default_columns_settings = {
		'widths': {
			'_projectname': 156,
			'_servicename': 107,
			'code': 252,
			'created_at': 86,
			'created_by_id': 69,
			'created_by_str': 67,
			'fm': 38,
			'groupname': 122,
			'id': 60,
			'mail_body': 163,
			'mail_cc': 145,
			'mail_subject': 110,
			'mail_support': 181,
			'meta': 60,
			'note': 118,
			'project_fm': 71,
			'project_id': 60,
			'retired': 60,
			'service_id': 69,
			'status': 66,
			'sync_date': 81,
			'sync_status': 35,
			'updated_at': 80,
			'updated_by_id': 60,
			'updated_by_str': 10
		}
	}

	def __init__(self, project, gridConfig):
		audit = {'treeGroup': 'Service', 'columnGroup': 'Audtiting'}
		self._columns_config = [
			# code,                  name                      datatype editable, hidden config
			('id',                   '',                       'int',      False,  True,  {}),
			('fm',                   '',                       'int',      False,  True,  {}),

			('code',                 '',                       'str',      False,  True,  {}),

			('_projectname',        'Project',                 'str',      False,  False, {'treeGroup': 'Project'}),
			('project.code',        'Project\nCode',           'str',      False,  True, {'treeGroup': 'Project'}),
			('project.name',        'Project\nName',           'str',      False,  True, {'treeGroup': 'Project'}),
			('project.type',        'Project\nType',           'str',      False,  False, {'treeGroup': 'Project'}),
			('project.status',      'Project\nStatus',         'str',      False,  False, {'treeGroup': 'Project'}),
			('project.department',  'Project\nDepartment',     'int',      False,  False, {'treeGroup': 'Project'}),

			('project_fm',          'Project\nFM',             'int',      False,  True,  {'treeGroup': 'Project'}),
			('project.fm',          'project.fm',              'int',      False,  True,  {'treeGroup': 'Project'}),
			('project_id',          'Project\nID',             'int',      False,  True,  {'treeGroup': 'Project'}),

			('_servicename',        'Service',                 'str',      False,  False,  {'treeGroup': 'Service'}),
			('service.code',        'Service',                 'str',      False,  True,   {'treeGroup': 'Service'}),
			('service_id',          'Service\nId',             'int',      False,  True,   {'treeGroup': 'Service'}),
			('service_fm',          'Service\nFm',             'int',      False,  True,   {'treeGroup': 'Service'}),
			('service.fm',          'service.fm',              'int',      False,  True,   {'treeGroup': 'Service'}),

		    ('created_by_str',      'Created\nBy',             'str',      False, True, audit),
		    ('created_at',          'Created\nOn',             'date',     False, True, audit),
		    ('updated_by_str',      'Updated\nBy',             'str',      False, True, audit),
		    ('updated_at',          'Updated\nOn',             'date',     False, True, audit),
		    ('status',              '',                        'str',      False, False, {}),
		    ('note',                '',                        'str',      False, False, {}),
		    ('mail_support',        'Mail\nSupport',           'str',      False, False, {}),
		    ('mail_cc',             'Mail\nCC',                'str',      False, False, {}),
		    ('mail_subject',        'Mail\nSubject',           'str',      False, False, {}),
		    ('mail_body',           'Mail\nBody',              'str',      False, False, {}),
		    ('sync_date',           'Sync\nDate',              'date',     False, False, {}),
		    ('sync_status',         'Sync\nStatus',            'str',      False, False, {}),
		]
		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {
				 '_projectname': 209,
				 '_servicename': 107,
				 'code': 252,
				 'created_at': 86,
				 'created_by_str': 67,
				 'fm': 38,
				 'id': 60,
				 'mail_body': 218,
				 'mail_cc': 145,
				 'mail_subject': 118,
				 'mail_support': 195,
				 'note': 222,
				 'project.code': 152,
				 'project.name': 238,
				 'project.status': 86,
				 'project.type': 133,
				 'project_fm': 59,
				 'project_id': 60,
				 'service.code': 87,
				 'service_id': 69,
				 'status': 66,
				 'sync_date': 81,
				 'sync_status': 35,
				 'updated_at': 84,
				 'updated_by_str': 10
		        },
		    'columns_hide': [],
		    'tooltips': {}
		}
		self.do_that_thing()