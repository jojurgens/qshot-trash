from __future__ import print_function as _print_function
import qshot
import qshot.icons2 as qicons
import qshot.qgrid2.columns as qgrid_columns
import qshot.gui.widgets.tagEditor as tagEditor

class ColumnConfig(qgrid_columns.ColumnConfig2):
	def getColumnsData(self):
		('name','device_type','owner',
		 'ip_address','last_boot_up_time','location','manufacturer',
		 'number_of_processors','processor_type','raw_model',
		 'human_readable_memory',)
		EDIT = True
		HIDDEN = {'hidden':True}

		qubeIcon = qicons.apps.qube_grey
		columns = [
			('hack',                   '.',                'str',    False,    {'hidden':True, 'private':True}),
			('id',                     'Qshot id',          'int',    False,    HIDDEN),
			('spiceworks_id',         'SpiceWorks id',     'int',    False,    HIDDEN),
			#('site',                  '',                  'str',    True,     {}),
			('category',              '',                  'str',    True,     {}),
			('code',                  '',                  'str',    EDIT,     HIDDEN),
			('name',                  '',                  'str',    EDIT,     {}),
		    #tagEditor.TagColumn(nicename='Qube\nGroups', columnGroup='Qube', headerIconPath=qubeIcon),
			('primary_owner_name',    'Owner/Location',    'str',    EDIT,     {}),
			('last_login',            'Last\nLogin',       'str',    EDIT,     {}),
			('location',               '',                 'str',    EDIT,     {}),
			('comments',               '',                 'str',    EDIT,     {}),

			#('comprank',              'Qube\nCompRank',    'str',    False,    {'columnGroup': 'Qube', 'headerIconPath': qubeIcon}),
			#('comprank_group',        'Qube\nRankGroup',   'int',    True,     {'columnGroup': 'Qube', 'hidden': True, 'headerIconPath': qubeIcon}),
			#('gpurank',               'Qube\nGpuRank',     'int',    False,    {'columnGroup': 'Qube', 'hidden': True, 'headerIconPath': qubeIcon}),
			#('qbstate',               'Qube\nState',       'str',    False,   {'columnGroup': 'Qube', 'headerIconPath': qubeIcon}),
			#('qube_description',       'Qube\nDescription', 'str',    False,    {'columnGroup': 'Qube', 'hidden': True, 'headerIconPath': qubeIcon}),
			#('qbresources',           'Qube\nResources',   'str',    False,    {'columnGroup': 'Qube', 'hidden': True, 'headerIconPath': qubeIcon}),
			#('qbproperties_str',      'Qube\nProperties',  'str',    False,    {'columnGroup': 'Qube', 'hidden': True, 'headerIconPath': qubeIcon}),
			('linux',                 '',                  'bool',   True,     {'columnGroup': 'Qube'}),

			('qshot',                  'Qshot\nDeploy',    'str',   EDIT,      {'columnGroup': 'Pipeline'}),
			('qshot_branch',           'Qshot\nBranch',    'str',   True,      {'columnGroup': 'Pipeline'}),
			('qshot_master',           'Qshot\nMaster',    'str',   EDIT,      {'columnGroup': 'Pipeline', 'hidden': False, 'headerIconPath': qicons.film.clapper_blue}),
			('qshot_35',               'Qshot\nAlpha',     'str',   EDIT,      {'columnGroup': 'Pipeline', 'hidden': False, 'headerIconPath': qicons.film.clapper_blue}),
			#('qshot_maya',            'Qshot\nMaya',      'str',   EDIT,       {'columnGroup': 'Pipeline', 'hidden': True}),
			('python',                 'Python\nVersion',  'str',   EDIT,      {'columnGroup': 'Software', 'hidden': True}),# 'headerIconPath': qicons.logos.python}),
			('python_deploy',          'Python\nDeploy',   'str',   EDIT,      {'columnGroup': 'Software', 'hidden': True}),# 'headerIconPath': qicons.logos.python}),
			('rv',                     'Rv\nVersion',      'str',   EDIT,      {'columnGroup': 'Pipeline', 'hidden': True}),#, 'headerIconPath': qicons.logos.rv}),
			#('maya2018',               'Maya\n2018',       'str',   EDIT,      {'columnGroup': 'Software', 'hidden': True}),#, 'headerIconPath': qicons.logos.maya}),
			#('maya2019',               'Maya\n2019',       'str',   EDIT,      {'columnGroup': 'Software', 'hidden': True}),
			#('maya2020',               'Maya\n2020',       'str',   EDIT,      {'columnGroup': 'Software', 'hidden': True}),

			('python_benchmark',       'Python\nBenchmark','int',   EDIT,      {'columnGroup': 'Hardware'}),
			('device_type',           'Type',              'str',    EDIT,     {'columnGroup': 'Hardware', 'hidden': True}),
			('ip_address',             '',                 'str',    EDIT,     {'columnGroup': 'Hardware', 'hidden': True}),
			('last_boot_up_time',      'Last Boot',   'datetime',    False,    {'columnGroup': 'Hardware', 'hidden': True}),
			('manufacturer',           '',                 'str',    False,    {'columnGroup': 'Hardware'}),
			#('number_of_processors',   'CPUs',             'int',    False,    {'columnGroup': 'Hardware'}),
			('processor_type',         'CPU type',         'str',    False,    {'columnGroup': 'Hardware', 'hidden': True}),
			('raw_model',              '',                 'str',    False,    {'columnGroup': 'Hardware', 'hidden': True}),
			('human_readable_memory',  'RAM',              'int',    False,    {'columnGroup': 'Hardware'}),

			('env_paths',              'PATH\nEnv Var',    'str',    EDIT,     {'columnGroup': 'Environment', 'hidden': True}),
			('env_paths_main',         'PATH\nMain',       'str',    EDIT,     {'columnGroup': 'Environment', 'hidden': True}),
			('pythonpath',             'PYTHONPATH',       'str',    EDIT,     {'columnGroup': 'Environment', 'hidden': True}),
		]
		return columns

	def getSettingsData(self):
		args = {
			'defaultColumnWidths': {'category': 95,
									'code': 107,
									'comments': 60,
									'comprank': 62,
									'created_at': 64,
									'created_by_str': 64,
									'device_type': 65,
									'env_paths': 50,
									'env_paths_main': 50,
									'human_readable_memory': 54,
									'id': 50,
									'ip_address': 65,
									'last_boot_up_time': 116,
									'last_login': 38,
									'linux': 50,
									'location': 102,
									'manufacturer': 103,
									'maya2018': 50,
									'maya2019': 50,
									'name': 120,
									'primary_owner_name': 126,
									'processor_type': 170,
									'python': 39,
									'python_benchmark': 50,
									'python_deploy': 64,
									'pythonpath': 50,
									'qshot_3': 63,
									'qube_description': 55,
									'raw_model': 122,
									'rv': 50,
									'spiceworks_id': 57,
									'tagstr': 200,
									'updated_at': 84,
									'updated_by_str': 51}}
		return args


	def _add_auditing_columns(self, DEPRECATE_datatype=None, defaultWidths=None,
	                          widthOverrides=None, auditColumnsVisible=None):#, insertAfter=None):
		colummn_names = [c['code'] for c in self.columns]
		for code, name, datatype in [
	        ('created_by_str',    'Registered by',  'userlist'),
	        ('created_at',        'Registered on',  'date'),
	        ('updated_by_str',    'Updated by',  'userlist'),
	        ('updated_at',        'Updated on',  'date')]:
			if code not in colummn_names:
				entry = self._create_column_entry(code, name, datatype, defaultWidths,
					                              False, widthOverrides,
					                              hidden = code in ('created_by_str','updated_by_str'),
					                              auditing = True,
					                              columnGroup='Auditing')
			self.columns.append(entry)