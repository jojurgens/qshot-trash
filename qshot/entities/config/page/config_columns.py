import qshot
if qshot.QGRID1:
	import qshot.qgrid.columns as qgrid_columns
else:
	import qshot.qgrid2.columns as qgrid_columns


class ColumnConfig(qgrid_columns.ColumnConfig):

	def __init__(self, gridConfig=None, **swallow):
		self._columns_config = [
			('hack',          '.',               'str',       False,  {'width':15, 'hidden':True, 'private':True}),
			('id',            'id',              'id',        False,  {}),
		    ('protected',     '\nProtected',      'bool',     True,   {}),
		    ('qshot',         'Qshot\nConfig',    'bool',     True,   {}),
		    ('project_config','Project\nConfig',  'bool',     True,   {}),
		    ('environment',   '\nEnvironment',    'bool',     True,   {}),
		    ('type',          '\nType',           'str',      True,   {}),
		    ('projectname',   'Project\nName',    'str',      True,   {}),
		    ('username',      '\nUser',           'str',      True,   {}),
			('category',      '\nCategory',       'str',      True,   {}),
			('code',          '\nCode',           'str',      True,   {'showCellTooltip':True}),
			('value',         '\nValue',          'str',      True,   {'showCellTooltip':True}),
			('datatype',      'Data\nType',       'str',      True,   {}),
			('description',   '\nDescription',    'str',      True,   {'showCellTooltip':True})
		]
		#('entity_type',   'Entity\nType',          'str',      False,  {'hidden':True}),
		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {' ': 0,
		                            'category': 85,
		                            'code': 105,
		                            'created_at': 0,
		                            'created_by_str': 0,
		                            'datatype': 50,
		                            'description': 207,
		                            'entity_type': 68,
		                            'hack': 0,
		                            'id': 31,
		                            'projectname': 103,
		                            'updated_at': 0,
		                            'updated_by_str': 0,
		                            'value': 709},
		    'columns_hide': {},
		    'tooltips': {
		        'priority': 'Change severity:  0=same, 1=dialogue, 2=actions, 3=sets or larger',
		    }
		}
		self.do_that_thing()