import qshot.qgrid.columns as qgrid_columns

class ColumnConfig(qgrid_columns.ColumnConfig):

    def __init__(self, projectname='', gridConfig=None, **swallow):

        #defaultWidths = self.args['defaultColumnWidths']
        #isSubTab = self.gridConfig['config_page']['is_subtab']
        ('name','device_type','owner',
			        'ip_address','last_boot_up_time','location','manufacturer',
			        'number_of_processors','processor_type','raw_model',
			        'human_readable_memory',)

        self._columns_config = [
            ('hack',                  '.',         'str',      False,  {'hidden':True, 'private':True}),
            ('name',                  '',          'str',      False,   {}),
            ('primary_owner_name',    'Owner',     'str',      False,   {}),
            ('ip_address',            '',          'str',      False,   {}),
            ('last_boot_up_time',     'Last Boot', 'str',      False,   {}),
            ('location',              '',          'str',      False,   {}),
            ('manufacturer',          '',          'str',      False,   {}),
            ('number_of_processors',  'CPUs',      'str',      False,   {}),
            ('processor_type',        'CPU type',  'int',      False,   {}),
            ('raw_model',             '',          'int',      False,   {}),
            ('human_readable_memory', '',          'int',      False,   {}),
        ]
        self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping':  [],
		    'defaultColumnWidths': {'name': 126}}
        return self.do_that_thing()