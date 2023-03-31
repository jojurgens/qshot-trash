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
			'projectname', 'code', '_qore_activity_name',
			'id', 'fm', 'tb',
			'_nfi_number', '_nfi_category', '_nfi_name',
			'start_date', 'end_date', 'ended',
			'qshot_type', 'asset_type', 'step',
		],
		'labels': {
			'_qore_activity_name': 'Qore Label',
			'projectname': 'Project'
		},
		'widths': {
			'_qore_activity_name': 99,
			'asset_type': 53,
			'code': 124,
			'created_at': 86,
			'end_date': 87,
			'entity_type': 70,
			'projectname': 95,
			'start_date': 87,
			'step': 60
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