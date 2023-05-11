import qshot
from qshot import qgrid
from qshot.sql.model import Service

class ColumnConfig(qgrid.columns.ColumnConfig2):
	table = Service
	_autoSchema = qshot.constants.QGRID_AUTO_SCHEMA

	_default_columns_settings = {
	    'order': [
			'code',
			'description',
			'type'
		],
	    'labels': {},
		'hidden': [
			'created_by_id',
			'updated_by_id',
			'cost_per_tb',
			'sync_status',
		],
		'width': {
			'code': 121,
			'created_at': 95,
			'created_by_str': 89,
			'description': 193,
			'mail_cc': 167,
			'mail_subject': 120,
			'mail_support': 186,
			'order': 59,
			'retired': 60,
			'sync_date': 86,
			'sync_status': 75,
			'type': 61,
			'updated_at': 93,
			'updated_by_str': 472
		},
		'delegates': {},
		'audit': [],
		'editable': [] #['description']
	}

	{'code': 121,
 'created_at': 95,
 'created_by_str': 89,
 'description': 193,
 'mail_cc': 167,
 'mail_subject': 120,
 'mail_support': 186,
 'order': 59,
 'retired': 60,
 'sync_date': 86,
 'sync_status': 75,
 'type': 61,
 'updated_at': 93,
 'updated_by_str': 472}