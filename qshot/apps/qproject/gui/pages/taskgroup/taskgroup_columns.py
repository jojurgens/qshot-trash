import qshot
from qshot import qgrid
from qshot.entities.taskwork.page.taskwork_columns import CompareColumn
##from qshot.sql.schema import SCHEMA
##from qshot.sql.model import TaskGroup
##import qshot.apps.qproject.gui.pages.taskgroupdefault.taskgroupdefault_columns as taskgroupdefault_columns


from qshot.qt import QtGui


class ColumnConfig(qgrid.columns.ColumnConfig2):
	def getColumnsData(self):
		hidden = {'hidden': True}
		auditing = {'columnGroup': 'Auditing', 'hidden': True}
		DEV = qshot.USERNAME == '!jo.jurgens!'
		EDIT = True # qshot.USERNAME in ('jo.jurgens', 'EDITinn.moseng')
		columns = [
		    # code                name                         type    editable  config
            ('thumbnail',      '',  'filmstrip', False,  {'width':32}),
			('project_name',      'Project Name',             'str',   False,   {}),
			('project_code',      'Project Code',             'str',   False,   hidden),
			('version',           'NFI Acccounts\nVersion',   'int',   False,   hidden),
			('id',                'Database\nId',             'int',   False,   hidden),
			('tb',                'TidsBanken\nId',           'int',   False,   auditing),
			('taskgroupdefault_id', 'NFI\nId',                'int',   False,   auditing),
			('code',              'Qshot\nCode',              'str',   False,   auditing),
			('category_number',   '',      'int',    False,   {'alwaysVisible': True}),
			('category',           '',      'str',   EDIT,    {'alwaysVisible': True}),
            #
			('label',             '',                          'str',   EDIT,   {'alwaysVisible': True}),
			('number',            'NFI\nNumber',              'int',   EDIT,   {}),
			('qshot_type',         'Qshot\nType',             'str',   EDIT,    {'treeGroup': 'Qshot Types', 'hidden': True}),
			('asset_type',         'Asset\nType',             'str',   EDIT,    {'treeGroup': 'Qshot Types', 'hidden': False}),
			('step',               '\nStep',                  'str',   EDIT,    {'treeGroup': 'Qshot Types', 'hidden': False}),


			('billable',           '\nBillable',              'bool',  EDIT,    {}),
			('ended',              '\nEnded',                 'bool',  EDIT,    {}),
			#('start_date',         'Start\nDate',             'date',  EDIT,    {}),
			#('end_date',           'End\nDate',               'date',  EDIT,    {}),
			('taskwork_count',     'Qclock\nEntries',         'int',   False,    {}),
			('taskwork_total',     'Total\nHours',            'float', False,    {}),

			('project_id',        'Project\nId',              'int',   EDIT,   auditing),

			('tgdef.code',            'NFI\ncode',              'str', False, {'columnGroup': 'NFI Defaults', 'hidden': True}),
			('tgdef.label',           'NFI\nlabel',             'str', False, {'columnGroup': 'NFI Defaults', 'hidden': True}),
			('tgdef.category',        'NFI\ncategory',          'str', False, {'columnGroup': 'NFI Defaults', 'hidden': True}),
			('tgdef.category_number', 'NFI\ncategory_number',   'int', False, {'columnGroup': 'NFI Defaults', 'hidden': True}),
			('tgdef.category_label',  'NFI\ncategory_label',    'str', False, {'columnGroup': 'NFI Defaults', 'hidden': True}),
			('tgdef.number',          'NFI\nnumber',            'int', False, {'columnGroup': 'NFI Defaults', 'hidden': True}),
			('tgdef.version',         'NFI\nversion',           'int', False, {'columnGroup': 'NFI Defaults', 'hidden': True}),
			('tgdef.fm',              'NFI\nfm',                'int', False, {'columnGroup': 'NFI Defaults', 'hidden': True}),
			('tgdef.qvisten_custom',  'NFI\nqvisten_custom',   'bool', False, {'columnGroup': 'NFI Defaults', 'hidden': True}),
			('tgdef.description',     'NFI\ndescription',       'str', False, {'columnGroup': 'NFI Defaults', 'hidden': True}),
			('tgdef.qshot_type',      'NFI\nqshot_type',        'str', False, {'columnGroup': 'NFI Defaults', 'hidden': True}),
			('tgdef.asset_type',      'NFI\nasset_type',        'str', False, {'columnGroup': 'NFI Defaults', 'hidden': True}),
			('tgdef.step',            'NFI\nstep',              'str', False, {'columnGroup': 'NFI Defaults', 'hidden': True}),
			('tgdef.taskgroup_count', 'NFI\ntaskgroup_count',   'int', False, {'columnGroup': 'NFI Defaults', 'hidden': True}),
			('tgdef.id',              'NFI\nid',                'int', False, {'columnGroup': 'NFI Defaults', 'hidden': True}),



		    CompareColumn(
		        code = 'match_category',
		        nicename = 'Match\nCategory',
		        columns = ['category', 'tgdef.category_label'],
				hidden = True,
				separator = ' / '
		    ),

		    CompareColumn(
		        code = 'match_label',
		        nicename = 'Match\nLabel',
		        columns = ['label', 'tgdef.label'],
				hidden = True,
				separator = ' / '
		    ),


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