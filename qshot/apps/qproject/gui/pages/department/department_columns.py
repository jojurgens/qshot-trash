import qshot
from qshot import qgrid
from qshot.sql.model import Department

class ColumnConfig(qgrid.columns.ColumnConfig2):
	table = Department
	_autoSchema = qshot.constants.QGRID_AUTO_SCHEMA

	_default_columns_settings = {
		'width': {
			'code': 61,
			'created_at': 84,
			'created_by_str': 70,
			'fm': 60,
			'id': 60,
			'order': 60,
			'retired': 60,
			'sync_date': 60,
			'updated_at': 76,
			'updated_by_str': 70
		},
		'hidden': [

		],
	    'order': [

		],
	    'labels': {

	    },
		'delegates': {

		},
		'audit': [

		],
		'editable': [
		]
	}