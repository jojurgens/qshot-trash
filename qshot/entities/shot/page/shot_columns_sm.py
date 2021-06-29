from qshot.qt.color import Color2
import qshot.config as CONFIG
import qshot.sql.schema
from qshot.entities.shot.form.config.old import GRID_VISIBLE_COLUMNS
import qshot.gui.columns.misc_columns as misc_columns
from qshot.qt.color import Color2


if 1:
	def addSmColumns(self):
		"""Add columns that are only used on stop motion projects"""
		projectname, gridConfig = self.project['code'], self.gridConfig
		schema = qshot.sql.schema.SCHEMA['Shot']
		SOLAN2  = projectname == 'solan2'
		SM = True
		S12H = projectname in ('solan','solan2','hakkebakke')
		OLD_SM = projectname in ('solan','solan2','solan3','hakkebakke')

		if projectname == qshot.KARDEMOMMEBY:
			slateColumns = []
			for col in ('slate_status', 'slate_shots', 'slate_takes',
						'shoot_start', 'shoot_end',
						'slate_moco', 'slate_lens'):
				#name = col.replace('slate_', 'Sl ').replace('_', ' ')
				slateColumns.append((col, '',
									 'bool' if col=='slate_moco' else 'str',
									 False,   {'hidden': True,
											   'wordwrap':  True,
											   'yet_another_color_config': Color2((49,55,58)),
											   'columnGroup': 'Slate'}))
			self.insertColumns(slateColumns, after='slate_count')

		if projectname=='solan3':
			for char in CONFIG.SOLAN3_PUPPET_COUNT:
				self._columns_config.append([char, char, 'bool', False,
											 {'columnGroup': 'Puppets',
											  'cellDelegateClass': misc_columns.AssetCheckBoxDelegate,
											  'width': 30}])
		start_at = 0
		for i, col in enumerate(self._columns_config):
			if isinstance(col, (list,tuple)) and col[0]=='time_of_day':
				start_at = i+1
				break

##		    ('sm_notes',     'SM Notes',    'str',  True,   {'hidden': not showComments,
##		                                                     'private': not showComments,
##		                                                     'wordwrap': True,
##		                                                     'showCellTooltip': True,
##															 'columnGroup': 'Stop Motion'}),
##		    ('sm_anim',     'SM Anim Notes', 'str',  True,   {'hidden': not showComments,
##		                                                     'private': not showComments,
##		                                                     'wordwrap':  False,
##		                                                     'wordwrap': True,
##		                                                     'showCellTooltip': True,
##															 'columnGroup': 'Stop Motion'}),


		sm_colums = [
			('sm_set',        '', 'Stop Motion'),
			('sm_rig',        '', 'Stop Motion'),
			('sm_passes',     '', 'Stop Motion'),

			('sm_camera',      '', 'Camera'),
			('sm_moco',        '', 'Camera'),
			('sm_framing',     '', 'Camera'),
			('sm_focuspull',   '', 'Camera'),
			('sm_focallength', '', 'Camera'),
			('sm_mattepaint',      'Matte Paint Name', 'Vfx'),
			('sm_vfx',             'Vfx Comments',     'Vfx'),
			('vfx_chromakey',      'Chroma Key',       'Vfx'),
			('vfx_mattepainting',  'Matte Paint',      'Vfx'),
			('vfx_setextension',   'Set Extension',    'Vfx'),
			('vfx_rigremoval',     'Rig Removal',      'Vfx'),
			('vfx_tracking',       'Tracking',         'Vfx'),
			('vfx_roto',           'Roto',             'Vfx'),
			]
		noWordWrap = ('sm_moco', 'sm_framing')
		#'vfx_backdrop',
		#'vfx_rigremoval',
		#'vfx_tracking',
		#'vfx_cg',
		#'vfx_roto',
		#'vfx_prep',
		#'vfx_deflicker',
		#'vfx_comp'
		for i, (code, name, columnGroup) in enumerate(sm_colums):
			name = name or code.replace('sm_', '').replace('_', ' ').capitalize()
			if schema[code].get('column_info'):
				name = schema[code]['column_info'].get('name', name)

			datatype = schema[code]['type']
			if datatype=='Boolean':
				datatype = 'bool'
			elif datatype=='Integer':
				datatype = 'int'
			elif datatype=='Float':
				datatype = 'float'
			else:
				datatype = 'str'

			editable =  columnGroup != 'Camera' and code!='sm_camera'
			self._columns_config.insert(start_at+i, [code, name, datatype, editable,
													 {'hidden': code not in ('sm_notes', 'sm_anim'),
													  'wordwrap': datatype=='str' and code not in noWordWrap,
													  'html': code in  ('sm_notes', 'sm_anim'),
													  'customColumn': True,
													  'columnGroup': columnGroup,
													  #'cellContextMenu': contextmenus.get(code),
													  'lineBreaks': code.startswith('sm_'),
													  'grouping': True,
													  'showCellTooltip': code.startswith('sm_'),
													  #'yet_another_color_config': Color2((34,61,78)),
													  'width': 50}])

			if code=='sm_puppet_count':
				self._columns_config[-1][3] = 'int'
				self._columns_config[-1][-1]['columnGroup'] \
				        = 'Puppets' if projectname!='hakkebakke' else ''

		if projectname!='kardemommeby':
			dlg_1 = 'Dialogue Norwegian' if OLD_SM else 'Dialogue'
			dlg_2 = 'Dialogue English' if OLD_SM else 'Dialogue Data'
			self._columns_config.insert(30,
										('dialogue', dlg_1, 'str',  True,
										 {'hidden': not SM,
										  'private': not OLD_SM,
										  'tooltip': "The shot's dialogue. This is extracted from the Dragon xsheet",
										  'wordwrap': True}))

			self._columns_config.insert(31, ('dialogue_english', dlg_2,  'str', True,
											 {'hidden': not SM,
											  'private': not OLD_SM,
											  'tooltip': "The shot's dialogue. This is extracted from the Dragon xsheet",
											  'wordwrap': True}))

			#columns_by_name['dialogue']['textColor'] = Color2((245,240,197))
			#columns_by_name['dialogue_english']['textColor'] = Color2((245,240,197))
			##('has_dialogue',    'Has Dialogue',         'bool',     True,   {'hidden': True,
			##                                                                 'private': not OLD_SM,
			##                                                                 'columnGroup': 'Editorial'}),
			##
			##('sec_per_day',      'Sec/Day', 'float',    True,   {'hidden': True,
			##                                                     'columnGroup': 'Schedule Estimate'}),
			##
			##('anim_days',        '',        'float',    False,  {'hidden': False,
			##                                                     'cellClass': qgrid.AnimDaysCell,
			##                                                     'columnGroup': 'Schedule Estimate'}),
			##
##		    ('sched_setup_time', 'Setup Time','float',  True,   {'private': True,
##		                                                         'hidden': True,
##		                                                         'columnGroup': 'Schedule Estimate'}),
##
##		    ('sched_light_time', 'Light Time','float',  True,   {'private': not SM,
##		                                                         'hidden': True,
##		                                                         'columnGroup': 'Schedule Estimate'}),

##		    ('sched_unit',      'Unit',                 'int',      True,       {'hidden': not S12H,
##		                                                                         'private': not S12H,
##		                                                                         'columnGroup': 'Schedule'}),
##		    ('sched_date',      'Sceduled Start',       'date',     True,       {'wordwrap': False,
##		                                                                         'hidden': not S12H,
##		                                                                         'private': not S12H,
##		                                                                         'columnGroup': 'Schedule',
##		                                                                         'width':80}),
##		    ('shoot_week',      'Week Shoot',           'int',      True,       {'hidden': True,
##		                                                                         'private': not SM,
##		                                                                         'hideZero': True,
##		                                                                         'columnGroup': 'Shooting'}),
##		    ('comp_week',       'Week Comp',     'int',      True, {'hidden': True,
##		                                                            'private': not SM,
##		                                                            'tooltip': ('The week that the comp was finished. This must be set manually'),
##		                                                            'hideZero': True,,
##		                                                            'columnGroup': 'Schedule'}),
##		    ('shoot_started',   '',                     'date',     True,       {'wordwrap': True,
##		                                                                         'hidden': True, 'private': not SM,
##		                                                                         'columnGroup': 'Shooting',
##		                                                                         'width':80}),
##		    ('shoot_approved',  '',  'datetime',  True,    {'wordwrap': True,
##		                                                    'hidden': True, 'private': not SM,
##		                                                    'columnGroup': 'Schedule',
##		                                                    'width':80}),
##		    ('shoot_finished',  '',                     'date',     True,       {'wordwrap': True,
##		                                                                         'hidden': True, 'private': not SM,
##		                                                                         'columnGroup': 'Shooting',
##		                                                                         'width':80}),
##		    ('sched_anim',      'Animator',             'str',      True,       {'hidden': True,
##		                                                                         'private': not SM,
##		                                                                         'columnGroup': 'Shooting'}),
##			('sched_dop',       'D.O.P.',               'str',      True,       {'hidden': not SM,
##		                                                                         'private': not SM,
##		                                                                         'columnGroup': 'Shooting'}),

##			('shotgroup_id',              'Group Id',        'str',       False,   {'columnGroup': 'Schedule',
##		                                                                            'hidden': True,'private': not SM}),

##			('sched_animator',  'Animator',  'str',    True,    {'hidden': not SM, 'private': not SM,
##		                                                         'columnGroup': 'Schedule'}),

##		for i, col in enumerate(sm_columns):
##			#col[-1]['customColumn'] = True
##			self._columns_config.insert(start_at+i, col)


def addSmContextMenus(self):
	#return
	columns_by_name  = self.columns_by_name
	import qshot.entities.shot.form.shotform_widgets as formwidgets
	from qshot.gui.widgets.value_widgets import CellValueMenu
	contextmenus = {
        'sm_mattepaint':   CellValueMenu,
        'time_of_day':     CellValueMenu,
        'sm_moco':         CellValueMenu,
        'sm_framing':      CellValueMenu,
    }

	for code, col in columns_by_name.items():
		if not columns_by_name[code].get('cellContextMenu')\
	       and contextmenus.get(code):
			columns_by_name[code]['cellContextMenu'] = contextmenus[code]
			columns_by_name[code]['showMenuOnDoubleClick'] = True

	if self.gridConfig.get('thisIsGoddamnFormGrid'):
		for c in self.columns:
			c['hidden'] = c['code'] not in GRID_VISIBLE_COLUMNS


# ASSET COLUMNS:
# Deprecated asset per count columns for from Solan3
#if CONFIG.solan_asset_shotcount_columns
##		if projectname=='solan3':
##			import qshot.config.naming as nam
##			for q in [u'q001.0', u'q003.0', u'q004.0', u'q005.0', u'q006.0', u'q007.0', u'q008.0', u'q009.0', u'q010.0', u'q011.0', u'q012.0', u'q013.0', u'q014.0', u'q015.0', u'q016.0', u'q017.0', u'q018.0', u'q019.0', u'q020.0', u'q021.0', u'q022.0', u'q024.0', u'q025.0', u'q026.0']:
##				seqnum = nam._seqshot_num('Sequence',q, False)
##				from qshot.qt.color import Color2
##				columns.append(('shotcount_seq_'+q, str(seqnum),  'int', False,
##				                {'columnGroup':'Sequences',
##				                 'cellClass':  AssetSeqCountCell,
##				                 'textColor': Color2([160,160,160]),
##				                 'saveWidth': False,
##				                 'hidden': not SHOW_SHOTCOUNT,
##				                 'width':      20}))
