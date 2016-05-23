import qshot
if qshot.QGRID1:
	import qshot.qgrid.columns as qgrid_columns
else:
	import qshot.qgrid2.columns as qgrid_columns

class ColumnConfig(qgrid_columns.ColumnConfig):

	def __init__(self, projectname='', gridConfig=None, **swallow):

		#defaultWidths = self.args['defaultColumnWidths']
		#isSubTab = self.gridConfig['config_page']['is_subtab']
		('name','device_type','owner',
		 'ip_address','last_boot_up_time','location','manufacturer',
		 'number_of_processors','processor_type','raw_model',
		 'human_readable_memory',)
		EDIT = True
		self._columns_config = [
			('hack',                   '.',             'str',      False,  {'hidden':True, 'private':True}),
			('id',                    'Qshot id',             'int',      False,  {'hidden':True}),
			('spiceworks_id',         'SpiceWorks id',             'int',      False,  {'hidden':True}),
			#('production',            '',              'bool',     True,   {}),
			('site',                  '',              'str',      True,   {}),
			('category',              '',              'str',      True,   {}),
			('code',                  '',              'str',      EDIT,   {'hidden':True}),
			('name',                  '',              'str',      EDIT,   {}),
			('primary_owner_name',    'Owner',         'str',      EDIT,   {}),
			('comments',              '',              'str',      True,   {}),

			('qshot',                  '',              'str',      True,   {}),
			('qshot_beta',             'Qshot\nBeta',   'str',      True,   {}),
			('qshot_64',               '',              'str',      True,   {}),

##			('qload',                  'qLoad',          'str',     False,   {'hidden':True}),
##
##			('qcache',                 'qCache',         'str',     False,   {'hidden':True}),
##			('qrender',                'qRender',        'str',     True,   {'hidden':True}),
##			('python',                 '',               'str',     True,   {'hidden':True}),

			('device_type',           'Type',          'str',      EDIT,   {}),
			('ip_address',             '',               'str',     EDIT,   {}),
			('last_boot_up_time',      'Last Boot',      'str',     False,   {'hidden':True}),
			('location',               '',               'str',     EDIT,    {}),
			('manufacturer',           '',               'str',     EDIT,   {}),
			('number_of_processors',   'CPUs',           'int',     EDIT,   {}),
			('processor_type',         'CPU type',       'str',     EDIT,   {}),
			('raw_model',              '',               'str',     EDIT,   {}),
			('human_readable_memory',  'RAM',            'int',     EDIT,   {}),
		]
		self.args = {
			'gridConfig': gridConfig or {},
			'no_grouping':  [],
			'defaultColumnWidths': {' ': 0,
		                            'category': 105,
		                            'code': 90,
		                            'created_at': 64,
		                            'created_by_str': 51,
		                            'device_type': 65,
		                            'hack': 0,
		                            'human_readable_memory': 54,
		                            'id': 50,
		                            'ip_address': 65,
		                            'last_boot_up_time': 116,
		                            'location': 135,
		                            'manufacturer': 103,
		                            'name': 85,
		                            'number_of_processors': 33,
		                            'primary_owner_name': 137,
		                            'processor_type': 170,
		                            'python': 50,
		                            'qrender': 50,
		                            'qshot': 71,
		                            'qshot_64': 71,
		                            'qshot_beta': 71,
		                            'raw_model': 122,
		                            'spiceworks_id': 50,
		                            'updated_at': 143,
		                            'updated_by_str': 33}}
		return self.do_that_thing()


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