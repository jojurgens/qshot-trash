import qshot
import qshot.qgrid2.columns as qgrid_columns

class ColumnConfig(qgrid_columns.ColumnConfig):

	def __init__(self, gridConfig=None, **swallow):
		self._columns_config = [
			('hack',          '.',               'str',  False,  {'width':15, 'hidden':True, 'private':True}),
			('id',            'id',              'id',   False,  {}),
		    ('code',          '',                'str',  True,   {}),
		    ('name',          '',                'str',  True,   {}),
		    ('link_type',     '',                'str',  True,   {}),
		    ('datatype',      '',                'str',  True,   {}),
		    ('category',      'Tags',            'str',  True,   {}),
		    ('description',   '',                'str',  True,   {}),
		    ('projectname',   'Project\nName',   'str',  True,   {}),
		]
		#('entity_type',   'Entity\nType',          'str',      False,  {'hidden':True}),
		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {
		        'code': 228,
		        'datatype': 50,
		        'description': 208,
		        'link_type': 50,
		        'name': 132,
		        'projectname': 352,
		        'tagstr': 96,
		        'updated_by_str': 0
		        },
		    'columns_hide': {},
		    'tooltips': {
		        'priority': 'Change severity:  0=same, 1=dialogue, 2=actions, 3=sets or larger',
		    }
		}
		self.do_that_thing()