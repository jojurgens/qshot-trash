import qshot
from qshot import qgrid
from qshot.sql.model import ProjectCost

class ColumnConfig(qgrid.columns.ColumnConfig2):
	table = ProjectCost
	_autoSchema = qshot.constants.QGRID_AUTO_SCHEMA

	_default_columns_settings = {
		'width': {
			'about': 60,
			'address': 169,
			'code': 177,
			'contact': 131,
			'created_at': 95,
			'created_by_str': 60,
			'mail': 201,
			'phone': 62,
			'retired': 60,
			'sync_date': 81,
			'updated_at': 83,
			'updated_by_str': 67,
			'web': 60
		}
	}