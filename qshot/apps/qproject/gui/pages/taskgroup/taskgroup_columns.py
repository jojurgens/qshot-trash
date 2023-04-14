from qshot import qgrid
from qshot.sql.schema import SCHEMA
from qshot.sql.model import TaskGroup
import qshot.apps.qproject.gui.pages.taskgroupdefault.taskgroupdefault_columns as taskgroupdefault_columns


from qshot.qt import QtGui
class CodeDelegate(qgrid.delegates.BaseDelegate):
	errorColor = QtGui.QColor('yellow')
	warnColor = QtGui.QColor('orange')

##	def getColors2019(self, painter, option, index, columnConfig,
##                     itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
##
##		args = {k: v for k, v in locals().items() if k!='self'}
##		fontColor, bgColor = super(CodeDelegate, self).getColors2019(**args)
##
##		if not rowDataX['taskgroupdefault_name']:
##			return self.warnColor, bgColor
##
####		elif rowDataX['_qore_activity_name'] != rowDataX['code'] \
####		   or rowDataX['taskgroupdefault_name'] != rowDataX['code']:
####			return self.errorColor, bgColor
####		else:
##		return fontColor, bgColor

class ColumnConfig(taskgroupdefault_columns.ColumnConfig):
	table = TaskGroup

	_default_columns_settings = {
		'order': [
			'projectname',
			'_nfi_category', '_nfi_name', '_nfi_number', 'label',
			'start_date', 'end_date', 'ended',
			'qshot_type', 'asset_type', 'step',
			'billable',
		],
		'labels': {
			'_qore_activity_name': 'Qore Label',
			'projectname': 'Project'
		},
		'widths': {
			'_fm_number': 61,
			'_nfi_category': 148,
			'_nfi_name': 94,
			'_nfi_number': 64,
			'asset_type': 53,
			'billable': 60,
			'category': 63,
			'code': 124,
			'created_at': 86,
			'created_by_id': 81,
			'created_by_str': 84,
			'end_date': 87,
			'ended': 60,
			'errors': 196,
			'fm': 35,
			'id': 35,
			'label': 93,
			'order': 60,
			'project_id': 61,
			'projectname': 96,
			'qshot_type': 75,
			'start_date': 87,
			'step': 49,
			'sync_date': 75,
			'sync_status': 89,
			'taskgroupdefault_id': 116,
			'tb': 35,
			'updated_at': 103,
			'updated_by_id': 90,
			'updated_by_str': 103
			},
		'delegates': {
			'code': CodeDelegate
		},
		'audit': (
			'project_id',
			'id', 'fm', 'tb',
			'sync_date',
			'sync_status',
			'taskgroupdefault_id'
		)
	}