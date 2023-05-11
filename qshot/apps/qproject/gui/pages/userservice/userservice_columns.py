import qshot
from qshot import qgrid
from qshot.sql.model import UserService

class ColumnConfig(qgrid.columns.ColumnConfig2):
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