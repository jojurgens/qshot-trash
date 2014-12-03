import qshot.qgrid.columns
class ColumnConfig(qshot.qgrid.columns.ColumnConfig):

	def __init__(self, projectname='', gridConfig=None, **swallow):
		self.projectname = projectname

		self._columns_config = [
			('hack',          '.',         'str',      False,   {'width':15, 'hidden':True, 'private':True}),
			('id',            'id',        'id',       False,   {'hidden': True}),

			('code',          'Name',      'str',      False,   {'wordwrap': True, 'delegate': 'shot'}),

			('projectname',    'Project',   'str',     False,   {'hidden': True}),
		    ('seqname',        'Sequence',  'str',     False,   {}),
		    ('shotname',       'Shot',      'str',     False,   {}),
		    ('link_type',      '',          'str',     False,   {}),
		    ('step',           '',          'str',     False,   {}),
		    ('size',           '',          'str',     False,   {}),
		    ('date',           '',          'str',     False,   {}),

		    ('created_by_str', 'Created by',   'str',      False, {'hidden': True, 'auditing':True}),
			('created_at',     'Created on',   'date',     False, {'hidden': True, 'auditing':True}),
			('updated_by_str', 'Updated by',   'str',      False, {'hidden': True, 'auditing':True}),
			('updated_at',     'Updated on',   'date',     False, {'hidden': True, 'auditing':True}),

		    ('path_root',      'Root Folder',   'str',      False, {'hidden': True}),
		    ('path_base',      'Path',          'str',      False, {})
		]


		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {},
		    'columns_hide': {},
		    'tooltips': {}
		}
		self.do_that_thing()