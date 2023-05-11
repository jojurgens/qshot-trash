import qshot
from qshot import qgrid
from qshot.sql.model import ProjectService

class ColumnConfig(qgrid.columns.ColumnConfig2):
	table = ProjectService
	_autoSchema = qshot.constants.QGRID_AUTO_SCHEMA

	_default_columns_settings = {
		'widths': {
			'code': 90,
			'fm': 38,
			'groupname': 121,
			'id': 60,
			'mail_body': 114,
			'mail_subject': 110,
			'mail_support': 173,
			'note': 118,
			'project_id': 60,
			'projectname': 147,
			'retired': 60,
			'service_id': 60,
			'servicename': 125,
			'status': 66,
			'sync_date': 60,
			'sync_status': 35}
		}