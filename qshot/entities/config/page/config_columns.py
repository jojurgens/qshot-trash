import qshot.qgrid.columns


class ColumnConfig(qshot.qgrid.columns.ColumnConfig):

	def __init__(self, gridConfig=None, **swallow):
		self._columns_config = [
			('hack',          '.',         'str',      False,  {'width':15, 'hidden':True, 'private':True}),
			('id',            'id',        'id',       False,  {}),
		    ('entity_type',   '',          'str',      False,  {'hidden':True}),
		    ('type',          '',          'str',      True,   {}),
		    ('projectname',   'Project',   'str',      True,   {}),
		    ('username',      'User',      'str',      True,   {}),
			('category',      '',          'str',      True,   {}),
			('code',          '',          'str',      True,   {}),
			('value',         '',          'str',      True,   {}),
			('datatype',      '',          'str',      True,   {}),
			('description',   '',          'str',      True,   {})
		]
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