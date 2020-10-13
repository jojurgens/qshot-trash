from qshot.entities.shot.page.shot_columns import *
import qshot.entities.slate.page.slate_cell as slate_cell


class ColumnConfig(ColumnConfig):
	_insert_tasks_after_column = 'takecount'
	entity_type = 'Slate'

	def __init__(self, project, gridConfig=None, **swallow):
		self.project = project

		self._columns_config = [
			('hack',          '.',           'str',       False, {'width':15, 'hidden':True, 'private':True}),
		    ('thumbnail',      '',           'filmstrip', False, {}),
			('id',            'id',          'int',       False, {'hidden': True}),
			qshot.gui.columns.status.StatusColumn(gridConfig=gridConfig),
			('shotcount',     'ShotCount',   'int',       False, {'cellDelegateClass': slate_cell.CountDelegate}),
		    slate_cell.SlateCodeColumn(),
			('shortname',     'ShortName',   'str',       False, {'hidden': True}),
		    tagEditor.TagColumn(),

			('moco',          '',            'bool',      False, {}),
			('focal_length',  '',            'float',       False, {}),

			('assetnames',    'Sets',        'str',       False, {}),
			('seqcount',      'SeqCount',    'int',       False, {'cellDelegateClass': slate_cell.CountDelegate}),
			('takecount',     'TakeCount',   'int',       False, {}),
			('seqnames',      'Sequences',   'str',       False, {'hidden': True}),
			('shotnames',     'Shots',       'str',       False, {'hidden': True}),

			('shoot_start',   'Shoot Start', 'date',      True,  {'hidden': True}),
			('shoot_end',     'Shoot End',   'date',      True,  {'hidden': True}),
			('unit',          '',            'int',       True,  {'hidden': True}),
			('setup',         '',            'str',       True,  {'hidden': True}),
			('optitrack',     '',            'bool',      True,  {'hidden': True}),

		    #('path_root',      'Root Folder',   'str',      False, {}),
		]


		self.args = {
			'gridConfig': gridConfig or {},
			'no_grouping': [],
			'defaultColumnWidths': {
				'assetnames': 88,
				'code': 128,
				'created_at': 77,
				'created_by_str': 83,
				'focal_length': 50,
				'id': 50,
				'moco': 50,
				'optitrack': 50,
				'seqcount': 50,
				'seqnames': 50,
				'setup': 50,
				'shoot_end': 78,
				'shoot_start': 78,
				'shortname': 68,
				'shotcount': 35,
				'shotnames': 271,
				'status': 25,
				'tagstr': 80,
				'takecount': 35,
				'thumbnail': 50,
				'unit': 50,
				'updated_at': 78,
				'updated_by_str': 50
				},
			'columns_hide': {},
			'tooltips': {}
		}
		self.insert_task_columns(insert_after=self._insert_tasks_after_column)
		self.do_that_thing()