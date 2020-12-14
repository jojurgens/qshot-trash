from qshot.entities.shot.page.shot_columns import *
import qshot.entities.slate.page.slate_cell as slate_cell


class ColumnConfig(ColumnConfig):
	_insert_tasks_after_column = 'takecount'
	entity_type = 'Slate'

	def __init__(self, project, gridConfig=None, **swallow):
		self.project = project
		editCode = qshot.LoggedInUser.shortname in ('Angel','Jo','Lars-Petter')
		self._columns_config = [
			('hack',          '.',           'str',       False, {'width':15, 'hidden':True, 'private':True}),
		    ('thumbnail',      '',           'filmstrip', False, {}),
			('id',            'id',          'int',       False, {'hidden': True}),
			qshot.gui.columns.status.StatusColumn(gridConfig=gridConfig),
			('shotcount',     'ShotCount',   'int',       False, {'cellDelegateClass': slate_cell.CountDelegate}),
			('code',          '',            'str',       editCode, {'cellDelegateClass': slate_cell.CountDelegate}),
		    slate_cell.SlateNameColumn(),
			#('shortname',     'ShortName',   'str',       False, {'hidden': True}),
		    tagEditor.TagColumn(),
		    tagEditor.TagColumn(code='shot_tags', nicename='Shot Tags', editable=False),
			('time_of_day',     '',          'str',       False, {'hidden': False}),
			('moco',          '',            'bool',      False, {}),
			('comment',         '',          'str',       True,  {'wordwrap': True}),


			('animator',      '',            'str',       True, {'hidden': True}),
			('lighting_camera', '',          'str',       True, {'hidden': True}),
			('camera_assistant', '',         'str',       True, {'hidden': True}),

			('assetnames',    'Sets',        'str',       False, {}),
			('seqcount',      'SeqCount',    'int',       False, {'cellDelegateClass': slate_cell.CountDelegate}),
			('takenames',     'Takes',       'str',       False, {'hidden': True, 'wordwrap': True}),
			('takecount',     'TakeCount',   'int',       False, {}),
			('seqnames',      'Sequences',   'str',       False, {'hidden': True}),
			('shotnames',     'Shot Names',       'str',       False, {'hidden': True}),

			('shoot_start',   'Shoot Start', 'date',      True,  {'hidden': True, 'columnGroup': 'Shoot'}),
			('shoot_end',     'Shoot End',   'date',      True,  {'hidden': True, 'columnGroup': 'Shoot'}),
			('unit',          '',            'int',       True,  {'hidden': True, 'columnGroup': 'Shoot'}),
			#('optitrack',     '',            'bool',      True,  {'hidden': True, 'columnGroup': 'Shoot'}),
			('setup',        'Unit Setup',   'str',       editCode,  {'hidden': True,'columnGroup': 'Shoot'}),
			('hdri',         '',             'str',       editCode,  {'columnGroup': 'Shoot'}),

			('camera',     '',               'str',      True,  {'hidden': True, 'columnGroup': 'Camera'}),
			('lens',       '',               'str',      True,  {'columnGroup': 'Camera'}),
			('aperture',   '',               'float',    True,  {'columnGroup': 'Camera', 'hidden': True}),
			('focal_length', 'Previz Lens',  'float',    True,  {'columnGroup': 'Camera'}),
			('focus_dist',   'Focus Distance','float',   True,  {'columnGroup': 'Camera', 'hidden': True}),
			('focus_pull',   '',              'bool',   True,  {'columnGroup': 'Camera', 'hidden': True}),
			('aperture',     '',             'float',     True,  {'columnGroup': 'Camera', 'hidden': True}),
			('rotate',       '',             'bool',     True,  {'columnGroup': 'Camera', 'hidden': True}),

			#('local_shoot',   '',            'bool',     True,  {'hidden': True, 'columnGroup': 'Files'}),
			#('local_purged',  '',            'bool',     True,  {'hidden': True, 'columnGroup': 'Files'}),
			#('moved',         '',            'bool',     True,  {'hidden': True, 'columnGroup': 'Files'}),
			('machine',       '',            'str',      True,  {'hidden': True, 'columnGroup': 'Files'})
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
				'hdri': 68,
				'setup': 68,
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
		##self.insert_task_columns(insert_after=self._insert_tasks_after_column)
		self.do_that_thing()


##def addSmContextMenus(self):
##	#return
##	columns_by_name  = self.columns_by_name
##	import qshot.entities.shot.form.shotform_widgets as formwidgets
##	from qshot.gui.widgets.value_widgets import CellValueMenu
##	contextmenus = {
##        'animator':   CellValueMenu,
##        'lighting_camera':     CellValueMenu,
##        'camera_assistant':         CellValueMenu,
##        'setup':      CellValueMenu,
##        'hdri':      CellValueMenu,
##        'camera':      CellValueMenu,
##        'lens':      CellValueMenu,
##        'aperture':      CellValueMenu,
##        'machine':      CellValueMenu,
##    }
##
##	for code, col in columns_by_name.items():
##		if not columns_by_name[code].get('cellContextMenu')\
##	       and contextmenus.get(code):
##			columns_by_name[code]['cellContextMenu'] = contextmenus[code]
##			columns_by_name[code]['showMenuOnDoubleClick'] = True
##
##	if self.gridConfig.get('thisIsGoddamnFormGrid'):
##		for c in self.columns:
##			c['hidden'] = c['code'] not in GRID_VISIBLE_COLUMNS