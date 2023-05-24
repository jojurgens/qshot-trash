import qshot
from qshot import qgrid
##from qshot.sql.schema import SCHEMA
##from qshot.sql.model import TaskGroup
##import qshot.apps.qproject.gui.pages.taskgroupdefault.taskgroupdefault_columns as taskgroupdefault_columns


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

class ColumnConfig(qgrid.columns.ColumnConfig2):
	def getColumnsData(self):
		hidden = {'hidden': True}
		auditing = {'columnGroup': 'Auditing', 'hidden': True}
		DEV = qshot.USERNAME == 'jo.jurgens!'
		EDIT = True # qshot.USERNAME in ('jo.jurgens', 'EDITinn.moseng')
		columns = [
		    # code                name                         type    editable  config
			('project_name',      'Project Name',             'str',   False,   {}),
			('project_code',      'Project Code',             'str',   False,   hidden),
			('version',           'NFI Acccounts\nVersion',   'int',   False,   hidden),
			('number',            'NFI\nNumber',              'int',   False,   {}),
			('id',                'Database\nId',             'int',   False,   hidden),
			#('fm',                'FileMaker\nId',            'int',   False,   auditing),
			('tb',                'TidsBanken\nId',           'int',   False,   auditing),
			('code',              'Qshot\nCode',              'str',   False,   auditing),

			('default_category',  'NFI\nCategory',            'str',   False,  {'treeGroup': 'Category', 'hidden': True}),
			('default_category_label','NFI Category\nLabel',  'str',   False,  {'treeGroup': 'Category', 'hidden': True}),
			('category',           'OVERRIDE\nCATEGORY',      'str',   False,  {'treeGroup': 'Category', 'hidden': True, 'private': not DEV}),
			('merged_category',    '\nCategory',              'str',   EDIT,   {'treeGroup': 'Category', 'hidden': False}),
			#MergedLabelColumn(code='merged_category_label',
			#				  nicename='Category\nLabel',
			#				  datatype='str', editable=True,
			#				  treeGroup='Category'),
			#('category_override',  'Category\nOverriden',     'bool',  False,   {'treeGroup': 'Category', 'hidden': True, 'private': not DEV}),
			#('custom1',            'Category\nSync',          'str',   EDIT,    {'treeGroup': 'Category', 'hidden': True, 'private': not DEV}),

			('default_name',      'NFI\nName',                'str',   False,   {'treeGroup': 'Label', 'hidden': True}),
			('default_label',     'NFI\nLabel',               'str',   False,   {'treeGroup': 'Label', 'hidden': True}),
			('label',             'OVERRIDE\nNAME',           'str',   False,   {'treeGroup': 'Label', 'hidden': True, 'private': not DEV}),
			('merged_label',      'Name',                     'str',   EDIT,    {'treeGroup': 'Label', 'hidden': False}),
			#('label_override',    'Name\nOverriden',          'bool',  False,   {'treeGroup': 'Label', 'hidden': True, 'private': not DEV}),
			#('custom2',           'Name\nSync',               'str',   EDIT,    {'treeGroup': 'Label', 'hidden': True, 'private': not DEV}),

			('default_qshot_type', 'Default\nQShot Type',     'str',   False,   {'treeGroup': 'Qshot Types', 'hidden': True}),
			('qshot_type',         'Qshot\nType',             'str',   EDIT,    {'treeGroup': 'Qshot Types', 'hidden': True}),

			('default_asset_type', 'Default\nAsset Type',     'str',   False,   {'treeGroup': 'Qshot Types', 'hidden': True}),
			('asset_type',         'Asset\nType',             'str',   EDIT,    {'treeGroup': 'Qshot Types', 'hidden': False}),

			('default_step',       'Default\nStep',           'str',   False,   {'treeGroup': 'Qshot Types', 'hidden': True}),
			('step',               '\nStep',                  'str',   EDIT,    {'treeGroup': 'Qshot Types', 'hidden': False}),


			('billable',           '\nBillable',              'bool',  EDIT,    {}),
			('ended',              '\nEnded',                 'bool',  EDIT,    {}),
			('start_date',         'Start\nDate',             'date',  EDIT,    {}),
			('end_date',           'End\nDate',               'date',  EDIT,    {}),
			('taskwork_count',     'Qclock\nEntries',         'int',   False,    {}),
			('taskwork_total',     'Total\nHours',            'float', False,    {}),

			('project_id',        'Project\nId',              'int',   EDIT,   auditing),
			('errors',             '\nComment',               'str',   EDIT,    {}),

		]
		return columns

	def getSettingsData(self):
		return {
		    'no_grouping': [],
		    'defaultColumnWidths':  {
				'_thumbnail': 10,
				'asset_type': 75,
				'category': 104,
				'code': 198,
				'created_at': 82,
				'created_by_str': 67,
				'default_asset_type': 65,
				'default_category': 180,
				'default_category_label': 160,
				'default_label': 195,
				'default_name': 221,
				'default_qshot_type': 87,
				'default_step': 55,
				'end_date': 87,
				'ended': 60,
				'errors': 268,
				'fm': 55,
				'id': 61,
				'label': 203,
				'merged_category': 184,
				'merged_label': 211,
				'number': 74,
				'project_code': 153,
				'project_id': 52,
				'project_name': 194,
				'qshot_type': 75,
				'start_date': 87,
				'tb': 57,
				'updated_at': 85,
				'updated_by_str': 72,
				'version': 53
			},
		    'columns_hide': {},
		    'tooltips': {}
		}