import qshot
from qshot import qgrid
##from qshot.sql.model import ProjectService

class ColumnConfig(qgrid.columns.ColumnConfig2):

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
		audit = {'treeGroup': 'Auditing'}#, 'columnGroup': 'Auditing'}
		self._columns_config = [
			# code,                  name                      datatype editable, hidden config
			('id',                   '',                       'int',      False,  True,  audit),
			('code',                 '',                       'str',      False,  True,  audit),

			('_softwarename',       'Software',                'str',      False,  False,  {'treeGroup': 'Software'}),
			('sw.code.code',        'software.code',           'str',      False,  True,   {'treeGroup': 'Service'}),

			('_username',           '',                        'str',      False,  False, {'treeGroup': 'User'}),
			('user.shortname',      'user\nshortname',         'str',      False,  True,  {'treeGroup': 'User'}),
			('user_id',             'User\nID',                'int',      False,  True,  {'treeGroup': 'User'}),
			('user.tb',             'User\nTB',                'int',      False,  True,  {'treeGroup': 'User'}),
			('active',              '',                        'bool',     True,   False,  {}),
			('status',              'Comment',                 'str',      True,   False,  {}),
			#('User1.active',        'User\nActive',            'bool',     False,  False,  {}),

		    ('created_by_str',      'Created\nBy',             'str',      False, False, {'treeGroup': 'Auditing'}),
		    ('created_at',          'Created\nOn',             'date',     False, False, {'treeGroup': 'Auditing'}),
		    ('updated_by_str',      'Updated\nBy',             'str',      False, False, {'treeGroup': 'Auditing'}),
			('updated_at',          'Updated\nOn',             'date',     False, True, {'treeGroup': 'Auditing', 'alwaysVisible': True}),
		]
		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {
				'_softwarename': 137,
				'_username': 84,
				'code': 252,
				'created_at': 86,
				'created_by_str': 67,
				'id': 35,
				'status': 66,
				'sw.code.code': 51,
				'updated_at': 70,
				'updated_by_str': 55,
				'user.shortname': 70
			},
		    'columns_hide': [],
		    'tooltips': {}
		}
		self.do_that_thing()