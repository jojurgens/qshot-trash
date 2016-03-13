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

        self._columns_config = [
            ('hack',                   '.',             'str',      False,  {'hidden':True, 'private':True}),
            ('id',                    'Qshot id',             'int',      False,  {'hidden':True}),
            ('spiceworks_id',         'SpiceWorks id',             'int',      False,  {'hidden':True}),
             #('production',            '',              'bool',     True,   {}),
             ('device_type',           'Type',          'str',      False,   {}),
             ('code',                  '',              'str',      False,   {'hidden':True}),
             ('name',                  '',              'str',      False,   {}),
             ('category',              '',              'str',      True,   {}),
             ('primary_owner_name',    'Owner',         'str',      False,   {}),

            ('qshot',                  '',              'str',      True,   {}),
            ('qshot_beta',             'Qshot\nBeta',   'str',      True,   {}),
            ('qshot_alpha',            'Qshot\nAlpha',  'str',      True,   {}),

            ('qload',                  'qLoad',          'str',     False,   {'hidden':True}),

            ('qcache',                 'qCache',         'str',     False,   {'hidden':True}),
            ('qrender',                'qRender',        'str',     False,   {'hidden':True}),
            ('python',                 '',               'str',     False,   {'hidden':True}),

            ('ip_address',             '',               'str',     False,   {}),
            ('last_boot_up_time',      'Last Boot',      'str',     False,   {}),
            ('location',               '',               'str',     False,   {}),
            ('manufacturer',           '',               'str',     False,   {}),
            ('number_of_processors',   'CPUs',           'int',     False,   {}),
            ('processor_type',         'CPU type',       'str',     False,   {}),
            ('raw_model',              '',               'str',     False,   {}),
            ('human_readable_memory',  '',               'int',     False,   {}),
        ]
        self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping':  [],
		    'defaultColumnWidths': {' ': 0,
                                    'created_at': 50,
                                    'created_by_str': 51,
                                    'hack': 0,
                                    'human_readable_memory': 237,
                                    'ip_address': 65,
                                    'last_boot_up_time': 72,
                                    'location': 50,
                                    'manufacturer': 103,
                                    'code': 77,
                                    'number_of_processors': 33,
                                    'primary_owner_name': 137,
                                    'processor_type': 170,
                                    'python': 50,
                                    'qcache': 50,
                                    'qload': 50,
                                    'qrender': 50,
                                    'qshot': 71,
                                    'qshot_alpha': 71,
                                    'qshot_beta': 71,
                                    'raw_model': 167,
                                    'updated_at': 50,
                                    'updated_by_str': 53}}
        return self.do_that_thing()