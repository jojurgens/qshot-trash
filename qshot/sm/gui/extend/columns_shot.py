from qshot.qt.color import Color2
import qshot.config as CONFIG
from qshot.sm.gui.shotform_config import GRID_VISIBLE_COLUMNS
import qshot.gui.columns.misc_columns as misc_columns

if 1:
	def addSmColumns(self):
		projectname, gridConfig = self.projectname, self.gridConfig
		SOLAN2  = projectname == 'solan2'
		SM = 'solan' in projectname or 'hakkebakke' in projectname
		S12H = projectname in ('solan','solan2','hakkebakke')

		"""Add columns that are only used on stop motion projects"""
		for char in CONFIG.SOLAN3_PUPPET_COUNT:
			self._columns_config.append([char, char, 'bool', False,
			                             {'columnGroup': 'Puppets',
			                              'cellDelegateClass': misc_columns.AssetCheckBoxDelegate,
			                              'width': 30}])
		for code in ('sm_puppet_count',
		             'sm_anim',
		             'sm_set',
		             'sm_rig',
		             'sm_camera',
		             'sm_moco',
		             'sm_custom_light',
		             'sm_passes',
		             'sm_mattepaint',
		             'sm_vfx',
		             'vfx_chromakey',
		             'vfx_mattepainting',
		             'vfx_backdrop',
		             'vfx_setextension',
		             'vfx_rigremoval',
		             'vfx_tracking',
		             'vfx_cg',
		             'vfx_roto',
		             'vfx_prep',
		             'vfx_deflicker',
		             'vfx_comp'):
			name = code.replace('sm_', '').replace('vfx_', '').replace('_', ' ').capitalize()
			name = {
			    'sm_set': 'Set Comments',
			    'sm_passes': 'Extra Layers'}.get(code, name)

			datatype = ['str','bool'][code.startswith('vfx_')]
			self._columns_config.append([code, name, datatype, True,
			                             {'private': not SM,
			                              'hidden': True,
			                              'wordwrap': False,
			                              'customColumn': True,
			                              'columnGroup': ['Breakdown', 'Vfx']['vfx' in code],
			                              #'cellContextMenu': contextmenus.get(code),
			                              'lineBreaks': code.startswith('sm_'),
			                              'showCellTooltip': code.startswith('sm_'),
			                              ##'cellClass': cellClass,
			                              'width': 50}])

			if code=='sm_puppet_count':
				self._columns_config[-1][3] = 'int'
				self._columns_config[-1][-1]['columnGroup'] \
				        = 'Puppets' if projectname!='hakkebakke' else ''

		schedule_cols = [
		    ('dialogue',        'Dialogue Norwegian',   'str',      True,       {'hidden': not SM,
		                                                         				 'private': not SM,
		                                                                         'tooltip': "The shot's dialogue. This is extracted from the Dragon xsheet",
		                                                                         'wordwrap': True}),
		    ('dialogue_english','Dialogue English',     'str',      True,       {'hidden': not SM,
		                                                         				 'private': not SM,
		                                                                         'tooltip': "The shot's dialogue. This is extracted from the Dragon xsheet",
		                                                                         'wordwrap': True}),
		    ('has_dialogue',  'Dialogue',   'bool',  True,   {'hidden': True,
                                                  'private': not SM,
                                                  'columnGroup': 'Editorial'}),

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

		    ('sched_unit',      'Unit',                 'int',      True,       {'hidden': not S12H,
		                                                                         'private': not S12H,
		                                                                         'tooltip': ('The unit that the shot is supposed to be shot in. This is set '
		                                                                                     'by Hugo in the TinyBoard Schedule editor'),
		                                                                         'columnGroup': 'Schedule'}),
		    ('sched_date',      'Sceduled Start',       'date',     True,       {'wordwrap': False,
		                                                                         'tooltip': ('The date that the shot is supposed to start shooting. '
		                                                                                     'This is set by Hugo in the Schedule editor. '
		                                                                                     "This may be different from the <i>Shoot Started</i>, "
		                                                                                     'which is set automatically when the first frame is taken'),
		                                                                         'hidden': not S12H,
		                                                                         'private': not S12H,
		                                                                         'columnGroup': 'Schedule',
		                                                                         'width':80}),
		    ('shoot_week',      'Week Shoot',           'int',      True,       {'hidden': True,
		                                                                         'private': not SM,
		                                                                         'tooltip': ('By default, the week that the shoot was started. This is used to '
		                                                                                     'figure out the weekly output, so it is very important '
		                                                                                     'that this value is correct. The week number is set '
		                                                                                     'automatically when the first frame is taken, so when a '
		                                                                                     'shoot continues over the weekend, it may be necessary to '
		                                                                                     'edit it manually.'),
		                                                                         'hideZero': True,
		                                                                         'columnGroup': 'Shooting'}),
##		    ('comp_week',       'Week Comp',     'int',      True, {'hidden': True,
##		                                                            'private': not SM,
##		                                                            'tooltip': ('The week that the comp was finished. This must be set manually'),
##		                                                            'hideZero': True,,
##		                                                            'columnGroup': 'Schedule'}),
		    ('shoot_started',   '',                     'date',     True,       {'wordwrap': True,
		                                                                         'tooltip': ('The time the <b>first</b> frame was taken on the shot. This is set '
		                                                                                     'automatically by Qshot, and should not be confused with <i>Scheduled Start</i>, '
		                                                                                     'which is set by the production manager'),
		                                                                         'hidden': True, 'private': not SM,
		                                                                         'columnGroup': 'Shooting',
		                                                                         'width':80}),
##		    ('shoot_approved',  '',  'datetime',  True,    {'wordwrap': True,
##		                                                    'hidden': True, 'private': not SM,
##		                                                    'columnGroup': 'Schedule',
##		                                                    'width':80}),
		    ('shoot_finished',  '',                     'date',     True,       {'wordwrap': True,
		                                                                         'tooltip': ('The time the <b>last</b> frame was taken the shot.'),
		                                                                         'hidden': True, 'private': not SM,
		                                                                         'columnGroup': 'Shooting',
		                                                                         'width':80}),
		    ('sched_anim',      'Animator',             'str',      True,       {'hidden': True,
		                                                                         'private': not SM,
		                                                                         'columnGroup': 'Shooting'}),
			('sched_dop',       'D.O.P.',               'str',      True,       {'hidden': not SM,
		                                                                         'private': not SM,
		                                                                         'columnGroup': 'Shooting'}),

##			('shotgroup_id',              'Group Id',        'str',       False,   {'columnGroup': 'Schedule',
##		                                                                            'hidden': True,'private': not SM}),

##			('sched_animator',  'Animator',  'str',    True,    {'hidden': not SM, 'private': not SM,
##		                                                         'columnGroup': 'Schedule'}),

		    ('sm_notes',    'Breakdown Notes',          'str',      True,    {'private': not S12H,
		                                                                      'hidden': not SM,
		                                                                      'showCellTooltip': True,
		                                                                      'wordwrap': True,
		                                                                      'lineBreaks': True})]
		start_at = 0
		for i, col in enumerate(self._columns_config):
			if isinstance(col, (list,tuple)) and col[0]=='audio_offset':
				start_at = i+1
		for i, col in enumerate(schedule_cols):
			col[-1]['customColumn'] = True
			self._columns_config.insert(start_at+i, col)


def addSmStuff(self):
	columns_by_name  = self.columns_by_name
	import qshot.sm.gui.shotform_widgets as det
	contextmenus = {
	    'sm_custom_light': det.AssetContextMenu ,
        'sm_mattepaint':   det.AssetContextMenu,
	    'sm_passes':       det.AssetContextMenu,
        'time_of_day':     det.AssetContextMenu,
	    'location':        det.AssetContextMenu,
    }

	for code, col in columns_by_name.items():
		if not columns_by_name[code].get('cellContextMenu')\
	       and contextmenus.get(code):
			columns_by_name[code]['cellContextMenu'] = contextmenus[code]

	columns_by_name['dialogue']['textColor'] = Color2((245,240,197))
	columns_by_name['dialogue_english']['textColor'] = Color2((245,240,197))

	if self.gridConfig.get('thisIsGoddamnFormGrid'):
		for c in self.columns:
			c['hidden'] = c['code'] not in GRID_VISIBLE_COLUMNS


def setHeaderToolTips(self):
	columns = self.columns_by_name
	from qshot.sm.gui.shotform_config import CONFIG as sm
	for code, coldata in columns.items():
		tip = ''
		entry = sm.get(code, sm.get('f_'+code))
		if isinstance(entry, dict):
			tip = entry.get('help')
		elif isinstance(entry, basestring):
			tip = entry
		if tip:
			columns[code]['headerToolTip'] = tip

	import qshot.sm.gui.shotform_config as cnf
	for code, col in self.columns_by_name.items():
		if 'f_'+code in cnf.CONFIG:
			col['tooltip'] = cnf.CONFIG['f_'+code].get('help', '')


# ASSET COLUMNS:
# Deprecated asset per count columns for from Solan3
#if CONFIG.solan_asset_shotcount_columns
##		if projectname=='solan3':
##			import qconfig.naming as nam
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
