import qshot
from qshot import qgrid
from qshot.sql.model import Role

class ColumnConfig(qgrid.columns.ColumnConfig2):
	table = Role
	_autoSchema = qshot.constants.QGRID_AUTO_SCHEMA

	_default_columns_settings = {
		'width': {
			'bonus': 213,
			'category': 60,
			'code': 60,
			'cost_day': 61,
			'created_at': 81,
			'created_by_str': 60,
			'description': 60,
			'fm': 60,
			'id': 60,
			'label_en': 125,
			'location': 123,
			'order': 60,
			'requirements': 98,
			'responsibility': 181,
			'retired': 60,
			'sync_date': 60,
			'sync_status': 60,
			'updated_at': 82,
			'updated_by_str': 35
		}
	}