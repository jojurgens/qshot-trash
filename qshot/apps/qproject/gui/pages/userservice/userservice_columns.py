import qshot
from qshot import qgrid
from qshot.sql.model import UserService

class ColumnConfig(qgrid.columns.ColumnConfig):
	def __init__(self, project, gridConfig):
		#grey = Color2('#BAA793')
		#departmentGroup = {'columnGroup': 'Department', 'textColor':  Color2('pink')}
		#projectGroup    = {'columnGroup': 'Project', 'textColor':  Color2('yellow')}
		#userGroup       = {'columnGroup': 'User', 'textColor':  Color2('lightblue')}
		#baseRoleGroup   = {'columnGroup': 'BaseRole', 'textColor':  Color2('#BAA793')}
        #
		#phld = '\nPl.hldr'
		audit = {'treeGroup': 'Service', 'columnGroup': 'Audtiting'}
		self._columns_config = [
			# code,                  name               datatype editable, hidden config
			('id',                   '',                'int',      False,  True,  {}),
			('fm',                   '',                'int',      False,  True,  {}),

			('code',                '',                  'str',     False,  True,  {}),

			('_username',           '',                 'str',      False,  False, {'treeGroup': 'User'}),
			('user.shortname',      'user\nshortname',  'str',      False,  True,  {'treeGroup': 'User'}),
			('user_fm',             'User\nFM',         'int',      False,  True,  {'treeGroup': 'User'}),
			('user_fm_name',        'User\nFM Name',    'str',      False,  True,  {'treeGroup': 'User'}),

			('_servicename',        'Service',          'str',      False,  False,  {'treeGroup': 'Service'}),
			('service_id',          'Service\nId',      'int',      False,  True,  {'treeGroup': 'Service'}),
			('service_fm',          'Service\nFm',      'int',      False,  True,  {'treeGroup': 'Service'}),
			('service.code',        'Service',          'str',      False,  True,  {'treeGroup': 'Service'}),


		    ('created_by_str',     'Created\nBy',      'str',      False, True, audit),
		    ('created_at',         'Created\nOn',      'date',     False, True, audit),
		    ('updated_by_str',     'Updated\nBy',      'str',      False, True, audit),
		    ('updated_at',         'Updated\nOn',      'date',     False, True, audit),
		    ('status',             '',                 'str',      False, False, {}),
		    ('note',               '',                 'str',      False, False, {}),
		    ('start_date',         'Start\nDate',      'date',     False, False, {}),
		    ('end_date',           'End\nDate',        'date',     False, False, {}),
		    ('mail_support',       'Mail\nSupport',    'str',      False, False, {}),
		    ('mail_cc',            'Mail\nCC',         'str',      False, False, {}),
		    ('mail_subject',       'Mail\nSubject',    'str',      False, False, {}),
		    ('mail_body',          'Mail\nBody',       'str',      False, False, {}),
		    ('meta',               '',                 'str',      False, False, {}),
		    ('sync_date',          'Sync\nDate',       'date',     False, True, {}),
		    ('sync_status',        'Sync\nStatus',     'str',      False, True, {}),
		]
		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {
		        '_servicename': 118,
		        '_username': 160,
		        'code': 243,
		        'created_at': 89,
		        'created_by_str': 77,
		        'mail_body': 74,
		        'mail_cc': 68,
		        'mail_subject': 71,
		        'note': 142,
		        'service.code': 113,
		        'start_date': 86,
		        'status': 64,
		        'sync_date': 87,
		        'sync_status': 172,
		        'updated_at': 86,
		        'updated_by_str': 35,
		        'user.shortname': 79,
		        'user_fm': 57,
		        'user_fm_name': 127
		        },
		    'columns_hide': [],
		    'tooltips': {}
		}
		self.do_that_thing()
"""


class ColumnConfigNONO(qgrid.columns.ColumnConfig2):
	_autoSchema = qshot.constants.QGRID_AUTO_SCHEMA
	table = UserService

	_default_columns_settings = {
		'width': {
			'code': 243,
			'created_at': 84,
			'created_by_id': 60,
			'created_by_str': 60,
			'data': 35,
			'end_date': 35,
			'fm': 35,
			'id': 60,
			'mail_body': 92,
			'mail_cc': 94,
			'mail_subject': 127,
			'mail_support': 90,
			'meta': 44,
			'note': 142,
			'retired': 60,
			'service_id': 60,
			'servicename': 145,
			'start_date': 86,
			'status': 64,
			'sync_date': 86,
			'sync_status': 172,
			'updated_at': 86,
			'updated_by_id': 60,
			'updated_by_str': 10,
			'user_id': 60,
			'username': 144
		},
	'hidden': [
		'data',
		'meta',
		'end_date',
		'mail_body',
		'mail_cc',
		'mail_subject',
		'mail_support',
		'sync_date',
		'user_id',
		'service_id'
		],
	'order': [
		],
	'labels': {
			#'important':       'Main',
	    },
	'delegates': {
			#'code': CodeDelegate
		},
	'audit': ['id', 'fm', ''],
	'editable': [] #['description']
	}
"""