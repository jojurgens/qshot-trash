import qshot
from qshot import qgrid
from qshot.sql.model import Software

class ColumnConfig(qgrid.columns.ColumnConfig2):
	table = Software
	_autoSchema = qshot.constants.QGRID_AUTO_SCHEMA

	_default_columns_settings = {
	    'order': [
			'code',
			'type',
			'cost_nok',
			'description',
			'url'
		],
	    'labels': {},
		'hidden': [
			'created_by_id',
			'updated_by_id',
			'sync_status',
		],
		'width': {
			'code': 135,
			'cost_nok': 60,
			'cost_per_tb': 73,
			'created_at': 85,
			'created_by_id': 79,
			'created_by_str': 86,
			'description': 337,
			'fm': 60,
			'id': 60,
			'retired': 60,
			'sync_date': 82,
			'sync_status': 73,
			'type': 125,
			'updated_at': 86,
			'updated_by_id': 69,
			'updated_by_str': 35,
			'url': 202
		},
		'delegates': {},
		'audit': [],
		'editable': [] #['description']
	}