from qshot.entities.shot.page.shot_columns import *

class ColumnConfig(ColumnConfig):
	_insert_tasks_after_column = 'assetnames'
	entity_type = 'Slate'

	def __init__(self, project, gridConfig=None, **swallow):
		self.project = project

		self._columns_config = [
			('hack',          '.',         'str',      False,   {'width':15, 'hidden':True, 'private':True}),
		    ('thumbnail',      '',          'filmstrip',False,    {}),
			('id',            'id',        'id',       False,   {'hidden': True}),

			('code',          '',           'str',      False   , {'wordwrap': True}),
			('shortname',     'Short Name', 'str',      False   , {}),
			('moco',          '',           'bool',     False   , {}),
			('focal_length',  '',           'str',      False   , {}),

			('assetnames',    'Locations', 'str',  False   , {}),
			('seqcount',      'Seq Count', 'int',  False   , {}),
			('shotcount',     'Shot Count','int',  False   , {}),
			('takecount',     'Take Count','int',  False   , {}),
			('seqnames',      'Sequences', 'str',  False   , {}),
			('shotnames',     'Shots',     'str',  False   , {}),

			('shoot_start',   '',      'date',     True   , {'hidden': True}),
			('shoot_end',     '',      'date',     True   , {'hidden': True}),
			('unit',          '',      'int',      True   , {'hidden': True}),
			('setup',         '',      'str',      True   , {'hidden': True}),
			('optitrack',     '',      'bool',      True  , {'hidden': True}),

		    #('path_root',      'Root Folder',   'str',      False, {}),
		]


		self.args = {
			'gridConfig': gridConfig or {},
			'no_grouping': [],
			'defaultColumnWidths': {},
			'columns_hide': {},
			'tooltips': {}
		}
		self.insert_task_columns(insert_after='moco')
		self.do_that_thing()