import os, sys, time
edit = True#'jj' in __file__
_MAYA = False#'maya' in sys.executable
from qshot.qt import QtCore, QtGui, Qt
import qshot.config as CONFIG
import qshot.config_tasks as config_tasks
import qshot.qgrid.columns
import qshot.entities.version.column as version_columns
import qshot.entities.task.page.task_cell as task_cell
import qshot.entities.task.page.task_summary as task_summary
import qshot.entities.shot.page.shot_cell as shot_cell
import qshot.entities.qgrid as qgrid
import qshot.entities.prettydate as prdate
import qshot.gui.tagEditor2 as tagEditor
import qshot.sm.gui.shotform_assetboxes as shotform_assetboxes
from qshot.gui.datatypes.thumbnail import FilmStripColumn
import qshot.gui.columns.editorial_columns as editorial_columns
import qshot.gui.columns.path_columns as path_columns
from qshot.qt.color import Color2
from qshot.configg.gui import look
import qshot.gui.columns.misc_columns as misc_columns
import qshot.gui.columns.entity_columns as entity_columns

DEV = os.getenv('USERNAME', os.getenv('USER')).lower() in ('carl','hugo','jo','joju')

import qshot.icons2 as qicons
#from qshot.sql.model import Shot
WORDWRAP = True

class ColumnConfig(qshot.qgrid.columns.ColumnConfig):
	def __init__(self, projectname='', gridConfig=None, **swallow):
		self.projectname = projectname
		SOLAN2  = projectname == 'solan2'
		SM = 'solan' in projectname or 'hakkebakke' in projectname
		K4 = projectname == 'knerten4'

		options = {
		    'show_title': not SM and projectname not in ('kongsberg_uae','odd',
		                                                 'dbconfig','knerten4'),
		    'show_set': not SM and projectname not in ('elias','dbconfig'),
		    'show_description': projectname not in ('bug_buck_bunny','sintel',
		                                            'knerten_02','dmt','elias','dbconfig')
		}
		_audit_column = {'hidden': True,
		                 'textColor': Color2('grey'),
		                 'columnGroup': 'Auditing'}

		self._columns_config = [
		    ('hack',          '.',         'str',      False,   {'width':15, 'hidden':True, 'private':True}),
		    FilmStripColumn(gridConfig=gridConfig, width=128),

		    ('id',            '',           'int',       False,   {'hidden': True,
		                                                           'columnGroup': 'Main',
		                                                           'textColor': Color2('grey'),
		                                                           'columnGroup': 'Auditing'}),


		    ('projectname',    'Project',   'str',      DEV,    _audit_column),
		    ('sequence_id',    '',          'int',      DEV,    _audit_column),
		    ('project_id',     '',          'int',      DEV,    _audit_column),
		    ('_thumbnail',     'Thumbnail Text','str',  True,   _audit_column),

		    ('seqname',        'Sequence',  'str',      DEV,    {'hidden': True,
		                                                         'columnGroup': 'Main'}),
		    ('shotgroup_id',   '',          'id',       True,   {'hidden': True}),

		    ('scenename',      'Scene',     'str',      True,   {'hidden': not _MAYA,
		                                                         'wordwrap': WORDWRAP,
		                                                         'private': SM,
		                                                         'columnGroup': 'Main'}),


		    ('code',          'Name',      'str',       SM,    {'wordwrap': False,
		                                                        'cellDelegateClass': entity_columns.ShotNameDelegate,
		                                                        'multiEdit': False,
		                                                        'font': {'bold': True},
		                                                        'columnGroup': 'Main'}),

		    ('title',          '',         'str',      True,    {'hidden': options['show_title'],
		                                                         'wordwrap': WORDWRAP,
		                                                         'multiEdit': True,
		                                                         'columnGroup': 'Main'}),

		    qgrid.StatusColumn(gridConfig = gridConfig, hidden=True),
		    tagEditor.Column(),
		    tagEditor.Column('vfx_tags', nicename='Vfx Tags',
		                     hidden=True, private=not SM,
		                     editable=False),
		    shotform_assetboxes.Column('assets', hidden=K4),

		    ('set',       'Set',       'str',      False,    {'hidden': options['show_set'],
		                                                      'textColor': Color2(look.colors.asset.set2)}),
		    ('location',       'Location',       'str',      True,    {'hidden': SM or K4,
		                                                               'private': SM or K4,
		                                                               'multiEdit': True}),
		    ('cut_duration',  'Frames',    'int',      True,    {'align': 'right',
		                                                         'hidden': True,
		                                                         'columnGroup': 'Editorial'}),
		    ('seconds',       'Seconds',   'str',      False,   {'hidden': True,
		                                                         'align': 'right',
		                                                         'cellClass': editorial_columns.SecondsCell,
		                                                         'columnGroup': 'Editorial'}),
		    ('edit_summary',  'Edit Summary','str',    False,  {'cellClass': editorial_columns.EditSummaryCell,
		                                                        'cellDelegateClass': editorial_columns.EditSummaryDelegate,
		                                                        'hidden': False,
		                                                        'columnGroup': 'Editorial'}),

		    ('cut_in',        '',           'int',     True,    {'hidden': not _MAYA,
		                                                         'cellClass': qgrid.IntCell,
		                                                         'columnGroup': 'Editorial'}),
		    ('cut_out',       '',           'int',     True,    {'hidden': not _MAYA,
		                                                         'cellClass': qgrid.IntCell,
		                                                         'columnGroup': 'Editorial'}),
		    editorial_columns.TimeCodeColumn('cut_in_tc',   editable=False,
		                                     columnGroup='Editorial', hidden=not _MAYA),
		    editorial_columns.TimeCodeColumn('cut_out_tc',  editable=False,
		                                     columnGroup='Editorial', hidden=not _MAYA),

		    ('edit_in',       '',           'int',     True,    {'hidden': not _MAYA,
		                                                         'cellClass': qgrid.IntCell,
		                                                         'columnGroup': 'Editorial'}),
		    ('edit_out',      '',           'int',     True,    {'hidden': not _MAYA,
		                                                         'cellClass': qgrid.IntCell,
		                                                         'columnGroup': 'Editorial'}),
		    editorial_columns.TimeCodeColumn('edit_in_tc',  editable=False,
		                                     columnGroup='Editorial', hidden=not _MAYA),
		    editorial_columns.TimeCodeColumn('edit_out_tc', editable=False,
		                                     columnGroup='Editorial', hidden=not _MAYA),

		    ('play_in',       'Play In',   'int',      True,    {'align': 'right',
		                                                         'cellClass': qgrid.HideZeroCell,
		                                                         ##'cellClass': shot_cell.PlayInOutCell,
		                                                         ##'cellDelegateClass': shot_cell.PlayInOutDelegate,
		                                                         'columnGroup': 'Editorial',
		                                                         'private': not SM}),
		    ('play_out',      'Play Out',  'int',      True,    {'align': 'right',
		                                                         'cellClass': qgrid.HideZeroCell,
		                                                         ##'cellClass': shot_cell.PlayInOutCell,
		                                                         ##'cellDelegateClass': shot_cell.PlayInOutDelegate,
		                                                         'columnGroup': 'Editorial',
		                                                         'private': not SM}),
		    ('rotate',        '',              'int',  True,    {'hidden': True,
		                                                         'private': not SM,
		                                                         'cellClass': qgrid.HideZeroCell,
		                                                         'columnGroup': 'Editorial'}),
		    ('splitscreen',   '',              'str',  True,    {'hidden': True,
		                                                         'private': not SOLAN2,
		                                                         'columnGroup': 'Editorial'}),
		    path_columns.PathColumn('audio', columnGroup='Editorial', hidden=True),
##		    ('audio',         '',         'str',       True,    {'wordwrap': 1,
##		                                                         'hidden':True,
##		                                                         'showTooltip': True,
##		                                                         'columnGroup': 'Editorial'}),
		    ('audio_offset',  '',         'int',       True,    {'hidden':True,
		                                                         'columnGroup': 'Editorial'}),

		    ('description',    '',         'str',      edit   , {'hidden': options['show_description'],
		                                                         'lineBreaks': True,
		                                                         'width':50,
		                                                         'showTooltip': True}),
		    ('time_of_day',    'Time of Day','str',    True   , {'hidden': not SM and projectname not in ('elias','dbconfig'),
		                                                         'cellDelegateClass': misc_columns.TimeOfDayDelegate,
		                                                         'wordwrap':  False,
		                                                         'multiEdit': True}),
		    version_columns.VersionColumn('version_latest',
		                                  'Latest Version',
		                                  gridConfig=gridConfig),
		]
		if CONFIG.VERSIONS_IN_SHOTLIST:
			import qshot.entities.version.page.version_cell as version_cell2
			grey = Color2('#BAA793')
			xversion_columns = [
			    ('Version>id',             'Ver Id',              'int',    False,    {'textColor':grey}),
			    ('Version>name',           'Ver Name',              'int',    False,    {'textColor':grey}),
			    ('Version>source_in',      'Ver In',                'int',    False,    {'textColor':grey}),
			    ('Version>source_out',     'Ver Out',               'int',    False,    {'textColor':grey}),
			    ('Version>step',           'Ver Step',              'str',    False,    {'textColor':grey}),
			    ('Version>length',         'Ver Length',            'int',    False,    {'textColor':grey}),

			    ('Version>oldest',         'Ver Oldest Frame',      'datetime', False, {'textColor':grey}),
			    ('Version>newest',         'Ver Newest Frame',      'datetime', False, {'textColor':grey}),
			    #('Version>age',            'Ver Age',              'str',      False, {'textColor':grey}),
			    #('Version>size',           'Ver Size',             'int',      False, {'cellClass': version_cell2.VersionSizeCell}),
			    #('Version>audio_offset',   'Ver Audio Offset',     'int',      False, {'textColor':grey}),
			    #('Version>audio',          'Ver Audio',            'str',      False, {'wordwrap': True}),
			    #('Version>path_root',      'Ver Path Root',        'str',      False, {'wordwrap': True}),
			    ('Version>path_base',      'Ver Path',             'str',      False, {'textColor':grey,
			                                                                           'showTooltip': True}),
			    #('Version>path_proxy',      'Ver Path Proxy',             'str',      False, {'textColor':grey,
			    #                                                                              'wordwrap': True,
			    #                                                                              'showTooltip': True}),
			    #('Version>movie_path',     'Ver Movie',            'str',     False, {'textColor':grey,
			    #                                                                      'hidden': False})
			]
			for col in xversion_columns:
				col[4]['hidden'] = True
				col[4]['columnGroup'] = 'Version'
			self._columns_config.extend(xversion_columns)

		if SM:
			self.add_sm_columns(SM, SOLAN2, projectname)
		elif projectname == 'odd':
			self.add_odd_columns(SM, SOLAN2)
		elif projectname == 'knerten4':
			self.add_knerten_columns()
		elif 'knutsen' in projectname:
			self._columns_config.insert(12, ('sm_breakdown_status',  'Fix Shots',   'str',      True,
			                                 {'hidden': False,
			                                  'multiEdit': False,
			                                  'cellDelegateClass': shot_cell.FuckYouMaipoDelegate}))

##				('sm_anm_source',   'Animatic Source',  'int',      False,  {'hidden': False,
##				                                                             'cellDelegateClass': shot_cell.FuckYouShortcutDelegate,
##				                                                             'columnGroup': 'Solan Breakdown'})])

		if not SM:
			index = [i for i,x in enumerate(self._columns_config)
				     if isinstance(x, (list, tuple)) and x[0] == 'time_of_day']
			index = index[0] + 1
##			self._columns_config.insert(index, ('sec_per_day_layout', 'Layout Sec/Day', 'float', True,
##				                                {'hidden': True, 'columnGroup': 'Schedule'}))
			self._columns_config.insert(index, ('sec_per_day', 'Anim Sec/Day', 'float', True,
				                                {'hidden': False, 'columnGroup': 'Schedule'}))

			self._columns_config.insert(index, ('priority', '', 'int', True,
				                                {'hidden': False, 'columnGroup': 'Schedule',
			                                     'cellDelegateClass': entity_columns.PriorityDelegate}))

			self._columns_config.insert(index+1, ('anim_days', '', 'float', False,
				                                  {'hidden': False,
				                                   'cellClass': qgrid.AnimDaysCell,
				                                   'columnGroup': 'Schedule'}))
			#self._columns_config.insert(index+2, ('vfx_cg', 'Render Priority', 'bool', True, {}))


			index = [i for i,x in enumerate(self._columns_config)
				     if isinstance(x, (list, tuple)) and x[0] == 'description']
			index = index[0] + 1
			self._columns_config.insert(index, ('sm_anim', 'Rv Comment', 'str', True, {'hidden': True}))



		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': ['id','project_id', 'sequence_id',
		        #'seconds','cut_in', 'cut_out', 'edit_in', 'edit_out',
		        'shortname',
		        #'sm_notes', 'sm_passes', 'sm_anim', 'sm_camera', 'sm_moco', 'sm_notes',
		        # 'sm_rig', 'sm_vfx',
		        'version_latest'],

		    'defaultColumnWidths':  {'code': 88, 'task:cleanup': 27, 'cut_duration': 47, 'sm_prop_anim': 50, 'sched_anim': 50, 'task:convert': 25, 'updated_at': 10, 'version_latest': 206,  'shoot_started': 80,
		                             'task:vfx': 27, 'sm_moco': 50, 'sm_notes': 190, 'id': 51, 'task:comp': 27, 'audio_offset': 27, 'vfx_comp': 50, 'seqname': 50, 'sm_anm_source': 27, 'title': 87, 'projectname': 50, 'sm_anim': 50, 'updated_by_str': 66, 'sm_puppet_count': 27,
		                             'sm_camera': 50, 'vfx_prep': 50, 'vfx_chromakey': 50, 'location': 60, 'shortname': 49, 'vfx_cg': 50, 'thumbnail': 105, 'dialogue': 105, 'tagstr': 100, 'vfx_tracking': 50, 'description': 50, 'task:animatic': 27, 'seconds': 51, 'dialogue_english': 76,
		                             'task:editorial': 25, 'task:xsheet': 24, 'sm_mattepaint': 50,  'comp_week': 49, 'sequence_id': 50, 'sm_set': 104,  'sm_breakdown_status': 37, 'old_name': 85, 'sched_date': 80, 'shoot_week': 47, 'created_by_str': 45,
		                             'project_id': 50, 'shoot_finished': 80, 'sm_passes': 50, 'created_at': 93, 'vfx_rigremoval': 50, 'vfx_roto': 50, 'sm_vfx': 86, 'time_of_day': 40, 'task:shoot': 75, 'vfx_mattepainting': 50, 'sm_rig': 50, 'vfx_setextension': 50, 'sched_unit': 27,
		                             'audio': 125, 'rotate': 50,
		                             'edit_summary': 100,
		                             'cut_in': 50, 'cut_in_tc': 65, 'cut_out': 50, 'cut_out_tc': 65, 'edit_in': 50, 'edit_in_tc': 65, 'edit_out': 50, 'edit_out_tc': 65,},

		'columns_hide': {},
		'tooltips': {
		            'priority': 'Change severity:  0=same, 1=dialogue, 2=actions, 3=sets or larger',
		        }
		}

		self.insert_task_columns(insert_after='audio_offset')
		self.do_that_thing()
		self.setToolTip()

		if projectname == 'elias':
			# woohoo, just trying this new way out
			import qshot.projects.elias.elias_gui_extras as extras
			extra = extras.CustomColumns().shot(self.columns)


		if SM:
			import qshot.sm.gui.shotform_widgets as det
			contextmenus = {
	            'sm_custom_light': det.AssetContextMenu ,
	            'sm_mattepaint':   det.AssetContextMenu ,
	            'sm_passes':       det.AssetContextMenu ,
	            'time_of_day':     det.AssetContextMenu ,
			    #'sm_breakdown_status': det.AssetContextMenu,
			    'lut':             det.AssetContextMenu,
	            #'sm_prop_anim':    det.AssetContextMenu,
	            'location':        det.AssetContextMenu ,
	        }

			for code, col in self.columns_by_name.items():
				if not self.columns_by_name[code].get('cellContextMenu')\
				   and contextmenus.get(code):
					self.columns_by_name[code]['cellContextMenu'] = contextmenus[code]
##			from qshot.qt.color import Color2
##			self.columns_by_name['dialogue']['textColor'] = Color2((245,240,197))
##			self.columns_by_name['dialogue_english']['textColor'] = Color2((245,240,197))

			if gridConfig.get('thisIsGoddamnFormGrid'):
				from qshot.sm.gui.shotform_config import GRID_VISIBLE_COLUMNS
				for c in self.columns:
					c['hidden'] = c['code'] not in GRID_VISIBLE_COLUMNS

		elif 'knutsen' in projectname:
			import qshot.sm.gui.shotform_widgets as det
			contextmenus = {
			    'sm_breakdown_status': det.AssetContextMenu
	        }

			for code, col in self.columns_by_name.items():
				if not self.columns_by_name[code].get('cellContextMenu')\
				   and contextmenus.get(code):
					self.columns_by_name[code]['cellContextMenu'] = contextmenus[code]

	def add_odd_columns(self, SM, SOLAN):
		for code in (
		    #'sm_puppet_count',
		    'sm_anim',
		    'sm_set',
		    #'sm_prop_anim',
		    'sm_rig',
		    'sm_camera',
		    'sm_moco',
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
		    'vfx_5k',
		    'vfx_comp'):
			name = code.replace('sm_', '').replace('vfx_', '').replace('_', ' ').capitalize()
			name = {
			    'sm_rig': '2d Animation',
			    'sm_set': 'Set Comments',
			    'sm_passes': 'Extra Layers'}.get(code, name)

			datatype = ['str','bool'][code.startswith('vfx_')]
			if code=='sm_puppet_count':
				datatype = 'int'
			self._columns_config.append([code, name, datatype, True,
			                             {'hidden': True,
			                              'wordwrap': False,
			                              'columnGroup': ['Breakdown', 'Vfx']['vfx' in code],
			                              'lineBreaks': code.startswith('sm_'),
			                              'width': 50}])



	def add_knerten_columns(self):
		widths = {'sm_moco': 44,
		          'sm_notes': 391,
		          'sm_passes': 138,
		          'sm_rig': 106,
		          'sm_vfx': 30,}
		for code in (
		    #'sm_puppet_count',
		    #'sm_set',
		    #'sm_prop_anim',
		    'sm_anim',
		    'sm_moco',
		    'sm_rig',
		    'sm_notes',
		    'sm_mattepaint',
		    'sm_passes',
		    'vfx_mattepainting',
		    'sm_camera',
		    'sm_vfx',
		    ):
			name = code.replace('sm_', '').replace('vfx_', '').replace('_', ' ').capitalize()
			name = {
			    'sm_rig':    'Take Name',
			    'sm_moco':   'Lens',
			    'vfx_mattepainting': 'ALE Match',
			    'sm_mattepaint': 'Take Tags',
			    'sm_notes':  'Shoot Shot Comments',
			    'sm_passes': 'Shoot Take Comments',
			    }.get(code, name)

			datatype = ['str','bool'][code=='vfx_mattepainting']
			config = {'hidden':      code not in ('sm_rig','sm_notes','sm_passes','sm_moco','sm_mattepaint'),
			          'wordwrap':    code in ('sm_anim', 'sm_rig', 'sm_passes',
			                                  'sm_notes', 'sm_moco', 'sm_moco', 'sm_mattepaint'),
			          'lineBreaks':  code in ('sm_anim', 'sm_rig', 'sm_passes',
			                                  'sm_notes', 'sm_moco', 'sm_mattepaint'),
			          'columnGroup': 'Shoot Data',
			          'width':       widths.get(code, 50),
			          'headerIcon': config_tasks.get_step_icon('shoot').getQPixmap()}
			self._columns_config.append([code, name, datatype, False, config])


	def add_sm_columns(self, SM, SOLAN2, projectname): #
		for char in CONFIG.SOLAN3_PUPPET_COUNT:
			self._columns_config.append([char, char, 'bool', False,
			                             {'columnGroup': 'Puppets',
			                              'cellDelegateClass': misc_columns.AssetCheckBoxDelegate,
			                              'width': 30}])
		S12H = projectname in ('solan','solan2','hakkebakke')
		for code in (
		    'sm_puppet_count',
		    'sm_shoot_comment',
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
			cellClass = [None, ListOfThings][code in
			                                 ['sm_prop_anim', 'sm_puppet']]

			self._columns_config.append([code, name, datatype, True,
			                             {'private': not SM,
			                              'hidden': True,
			                              'wordwrap': False,
			                              'columnGroup': ['Breakdown', 'Vfx']['vfx' in code],
			                              #'cellContextMenu': contextmenus.get(code),
			                              'lineBreaks': code.startswith('sm_'),
			                              'showTooltip': code.startswith('sm_'),
			                              'cellClass': cellClass,
			                              'width': 50}])
			if code=='sm_puppet_count':
				self._columns_config[-1][3] = 'int'
				self._columns_config[-1][-1]['columnGroup'] \
				    = 'Puppets' if projectname!='hakkebakke' else ''
##		self._columns_config.extend([
##	        ('sm_breakdown_status',  'BD Status',   'str',      True,   {'hidden': True,
##	                                                                     'private': not SM,
##	                                                                     'multiEdit': False,
##	                                                                     'cellDelegateClass': shot_cell.FuckYouMaipoDelegate,
##	                                                                     'columnGroup': 'Solan Breakdown'}),
##	        ('sm_anm_source',   'Animatic Source',  'int',      False,  {'hidden': True,
##	                                                                     'private': not SM,
##	                                                                     'cellDelegateClass': shot_cell.FuckYouShortcutDelegate,
##	                                                                     'columnGroup': 'Solan Breakdown'})])
		SCHEDULE_COLS = [

			('dialogue',       'Dialogue Norwegian',
		                                   'str',       True,   {'hidden': not SM,
		                                                         'private': not SM,
		                                                         'tooltip': "The shot's dialogue. This is extracted from the Dragon xsheet",
		                                                         #'html': True,
		                                                         #'htmlPrepend': '<font-color=red>',
		                                                         #'htmlAppend': '<font-color=red>',
		                                                         'wordwrap': True}),

			('dialogue_english','Dialogue English',
		                                   'str',       True,   {'hidden': not SM,
		                                                         'private': not SM,
		                                                         'tooltip': "The shot's dialogue. This is extracted from the Dragon xsheet",
		                                                         'wordwrap': True}),
		    ('has_dialogue',  'Dialogue',   'bool',     True,   {'hidden': True,
		                                                         'private': not SM,
		                                                         'columnGroup': 'Editorial'}),

		    ##('sec_per_day',      'Sec/Day', 'float',    True,   {'hidden': True,
		    ##                                                     'columnGroup': 'Schedule'}),
            ##
		    ##('anim_days',        '',        'float',    False,  {'hidden': False,
		    ##                                                     'cellClass': qgrid.AnimDaysCell,
		    ##                                                     'columnGroup': 'Schedule'}),
            ##
		    ('sched_setup_time', 'Setup Time','float',  True,   {'private': not SM,
		                                                         'hidden': True,
		                                                         'columnGroup': 'Schedule'}),

		    ('sched_light_time', 'Light Time','float',  True,   {'private': not SM,
		                                                         'hidden': True,
		                                                         'columnGroup': 'Schedule'}),

		    ('sched_unit',      'Unit',     'int',      True,    {'private': not S12H,
		                                                          'hidden': True,
		                                                          'tooltip': ('The unit that the shot is supposed to be shot in. This is set '
		                                                                      'by Hugo in the TinyBoard Schedule editor'),
		                                                          'columnGroup': 'Schedule'}),

		    ('sched_date',    'Sceduled Start', 'datetime', True,    {'wordwrap': False,
		                                                              'cellClass':prdate.TaskDateCell2,
		                                                              'tooltip': ('The date that the shot is supposed to start shooting. '
		                                                                          'This is set by Hugo in the Schedule editor. '
		                                                                          "This may be different from the <i>Shoot Started</i>, "
		                                                                          'which is set automatically when the first frame is taken'),
		                                                              'hidden': not S12H,
		                                                              'private': not S12H,
		                                                              'columnGroup': 'Schedule',
		                                                              'width':80}),
		    ('shoot_week',      'Week Shoot',     'int',      True, {'hidden': not SM,
		                                                             'private': not SM,
		                                                             'tooltip': ('The week that the shoot was finished. This is used to '
		                                                                         'figure out the weekly output, so it is very important '
		                                                                         'that this value is correct. The week number is set '
		                                                                         'automatically when the first frame is taken, so when a '
		                                                                         'shoot continues over the weekend, it may be necessary to '
		                                                                         'edit it manually.'),
		                                                             'cellClass': qgrid.HideZeroCell,
		                                                             'columnGroup': 'Shooting'}),
		    # temp disable
		    ##('comp_week',       'Week Comp',     'int',      True, {'hidden': True,
		    ##                                                        'private': not SM,
		    ##                                                        'tooltip': ('The week that the comp was finished. This must be set manually'),
		    ##                                                        'cellClass': qgrid.HideZeroCell,
		    ##                                                        'columnGroup': 'Schedule'}),
		    ('shoot_started',   '',              'datetime', True, {'wordwrap': True,
		                                                            'tooltip': ('The time the <b>first</b> frame was taken on the shot (including deleted frames). This is set '
		                                                                        'automatically by Qshot'),
		                                                            'cellClass':prdate.TaskDateCell2,
		                                                            'hidden': True, 'private': not SM,
		                                                            'columnGroup': 'Shooting',
		                                                            'width':80}),
		    ##('shoot_approved',  '',  'datetime',  True,    {'wordwrap': True,
		    ##                                                'cellClass':prdate.TaskDateCell2,
		    ##                                                'hidden': True, 'private': not SM,
		    ##                                                'columnGroup': 'Shooting',
		    ##                                                'width':80}),
		    ('shoot_finished',  '',              'datetime', True, {'wordwrap': True,
		                                                            'tooltip': ('The time the <b>last</b> frame was taken the shot.'),
		                                                            'cellClass':prdate.TaskDateCell2,
		                                                            'hidden': True,
		                                                            'private': not SM,
		                                                            'columnGroup': 'Shooting',
		                                                            'width':80}),
		    ('sched_anim',  'Animator',     'str',      False,    {'hidden': True,
		                                                          'private': not SM,
		                                                          'columnGroup': 'Shooting'}),
		    ('sched_dop',   'D.O.P.',       'str',      False,    {'hidden': True,
		                                                          'private': not SM,
		                                                          'columnGroup': 'Shooting'}),

		    ('sm_notes',    'Breakdown Notes','str',   True,    {'private': not SM,
		                                                         'hidden': not SM,
		                                                         'showTooltip': True,
		                                                         'wordwrap': True,
		                                                         'lineBreaks': True})]
		start_at = 0
		for i, col in enumerate(self._columns_config):
			if isinstance(col, (list,tuple)) and col[0]=='audio_offset':
				start_at = i+1
		for i, col in enumerate(SCHEDULE_COLS):
			self._columns_config.insert(start_at+i, col)


	def insert_task_columns(self, insert_after): # move to super
		steps = config_tasks.get_steps('Shot', self.projectname)
		i = [i for i,x in enumerate(self._columns_config) \
		     if isinstance(x, (list, tuple)) and x[0]==insert_after][0]

		for y, step in enumerate(steps):
			if step in ('animatic','resize','denoise','offline'):
				continue
			i += 1
			width = 66
			if (self.projectname=='knutsen' and step=='block')\
			   or (self.projectname=='knerten4' and step in ['animatic', 'editorial', 'shoot',])\
			   or step in ('xsheet','convert','editorial'):
				width = 25

			task_column = task_summary.TaskSummaryColumn('task:'+step,
			                                             step.capitalize(),
			                                             editable = False,
			                                             width = width,
			                                             columnGroup = 'Tasks',
			                                             step = step,
			                                             headerIcon = config_tasks.get_step_icon(step).getQPixmap())
			#if self.projectname=='knutsen' and step not in ('layout','block','anim', 'light'):
			#	task_column.hidden = True
			if self.projectname=='hakkebakke' and step not in ('shoot','editorial','comp','cleanup'):
				task_column.hidden = True
			if self.projectname=='solan3':
				task_column.hidden = True
			#if self.projectname in ('STOPMOTION_animatic35', ':# and step not in ('anim', 'light'):
			#	task_column.hidden = True
			self._columns_config.insert(i, task_column)

			# 'cellClass':prdate.TaskDateCell2,
			if self.projectname=='elias'\
			   and step in ('block','anim','water','cache_anim','light','render','comp'):
				i += 1
				self._columns_config.insert(i, ('task:%s.status_changed'%step,
				                                '%s Status Changed' % step.capitalize(),
				                                'str', True, {'hidden': True,
				                                              'columnGroup': 'Task Details',
				                                              'width':80,
				                                              'cellClass': task_summary.TaskDetailsCell,
				                                              'headerIcon': config_tasks.get_step_icon(step).getQPixmap(),
				                                              'textColor': Color2('#B38481')}))
				i += 1
				self._columns_config.insert(i, ('task:%s.status_changed_by'%step,
				                                '%s Status Changed By' % step.capitalize(),
				                                'str', True, {'hidden': True,
				                                              'step': step,
				                                              'columnGroup': 'Task Details',
				                                              'width':80,
				                                              'cellClass': task_summary.TaskDetailsCell,
				                                              'headerIcon': config_tasks.get_step_icon(step).getQPixmap(),
				                                              'textColor': Color2('#B38481')}))


	def set_colors(self):
		import qshot._compat.qgrid_compat as compat
		compat.setColumnColors(self)

##		colors = {
##			'layout': (84, 123, 100),
##			'block':  (76, 106, 73),
##			'anim':   (62, 98, 59),
##			'light':  (110, 80, 107),
##			'cleanup':(110, 80, 107),
##			'clean':(110, 80, 107),
##			'render': (110, 80, 107),
##			'vfx':    (53, 67, 95),
##			'fx':     (53, 67, 95),
##			'comp':   (81, 75, 107)
##		}
##
##		for c in self.columns:
##			if c.get('step') in colors:
##				color = colors[c['step']]
##				c['backgroundColor'] =  ([color,color],[color,color])


		# ------------------------------------------------------------------------------

	def setToolTip(self):
		TIPS = {
		    'version_latest': ('The most recent playblast/render of the shot, depending on what '
		                       'is set in the Playback Step menu. This decides which version is loaded in Rv.'
		                       'If a specific step is selected, this column will display the newest version '
		                       'for that step.  If playback is set to Date, Qshot will simply load the '
		                       'most recent version, no matter which step. If it is set to Step, Qshot will '
		                       'use the highest step for which a version exists, even if newer version exist for lower steps'),

		    'cut_duration': ('The length of the shot in frames, excluding handles. '
		                     'This is set automatically whenever Cut In/Out is changed'),

		    'seconds':     ('The length of the shot in seconds (at 24 fps), excluding handles. '
		                    'This is set automatically whenever Cut In/Out is changed'),

		    'cut_in':  ('The in point of the shot. On 3d productions that use the Camera Sequencer in Maya, '
		                'this is the same as the frame numbers in the Maya timeline. The first shot in each '
		                'sequence will have usually have <i>Cut In</i> 1001 and <i>Edit In</i> 0'),

		    'cut_out':  ('The out point of the shot. On 3d productions that use the Camera Sequencer in Maya, '
		                'this is the same as the frame numbers in the Maya timeline.'),

		    'edit_in':  ('The in point of the shot, relative to the whole sequence. '
		                 'On 3d productions that use the Camera Sequencer in Maya, '
		                 'this is the same as the frame numbers in the Sequencer timeline. The first shot in each '
		                 'sequence will have usually have <i>Cut In</i> 1001 and <i>Edit In</i> 0'),

		    'edit_out':  ('The out point of the shot, relative to the whole sequence. '
		                  'On 3d productions that use the Camera Sequencer in Maya, '
		                  'this is the same as the frame numbers in the Sequencer timeline.')}

		for code, coldata in self.columns_by_name.items():
			if code in TIPS.keys():
				self.columns_by_name[code]['tooltip'] = TIPS[code]

		if 'solan' in self.projectname:
			from qshot.sm.gui.shotform_config import CONFIG as sm
			for code, coldata in self.columns_by_name.items():
				tip = ''
				entry = sm.get(code, sm.get('f_'+code))
				if isinstance(entry, dict):
					tip = entry.get('help')
				elif isinstance(entry, basestring):
					tip = entry
				if tip:
					self.columns_by_name[code]['tooltip'] = tip



	def set_tooltip(self):
		_tip = '''\
	    The in/out point of the shot in the Maya timeline.

	    The Maya frame numbers will (normally) correspond with
	    the frame numbering when rendering.

	    source_in | <-------------------------------------------------------------------------------> | source_out
	      head_in |----> <-------cut_in  --------------------------------------  cut_out-----> | <----| tail_out
	              |      <-------edit_in --------------------------------------  edit_out----->|
	                           |--------------|------------------------------------------------|-------------|
	                           |--------------|------------------------------------------------|-------------|
	    '''

		if 'cut_in' in self.columns_by_name:
			_tip = '''\
The in/out point of the shot in the Maya timeline. These are usually
different than the frame numbers in the final edit (Premiere/FinalCut)
and Maya's Camera Sequencer. They are usually the same as the frame
numbers that are used when rendering.'''
			self.columns_by_name['cut_in']['tooltip'] = _tip
			self.columns_by_name['cut_out']['tooltip'] = _tip

		if 'edit_in' in self.columns_by_name:
			_tip = '''\
The shot's in/out in the sequence. These numbers
are used in the Maya Camera Sequencer.'''
			self.columns_by_name['edit_in']['tooltip'] = _tip
			self.columns_by_name['edit_out']['tooltip'] = _tip

		if 'scenename' in self.columns_by_name:
			self.columns_by_name['scenename']['tooltip'] = 'The Maya scene file that contains this shot'


		if 'solan' in self.projectname:
			import qshot.sm.gui.shotform_config as cnf
			for code, col in self.columns_by_name.items():
				if 'f_'+code in cnf.CONFIG:
					col['tooltip'] = cnf.CONFIG['f_'+code].get('help', '')






class ListOfThings(qshot.qgrid.data.Cell):

	def setCellData(self):
		tm = time.time()
		super(ListOfThings, self).setCellData()

		#self.value = self._rowSourceData.get(self._columnConfig.code)
		#self.value = sourcedata
		if self.value:
			#self.value_sort = str(self.value)
			self.value_display = ', '.join([x.strip() for x in self.value.split('\n') if x])
			self.value_edit = self.value_display +', '
		else:
			#self.value_sort = 'zzzzzz'
			self.value_edit = self.value_display = ''

		self.value_edit = self.value_display
		self._cellTime = time.time()-tm

	def validate(self, value):
		if value:
			value = '\n'.join([x.strip() for x in value.split(',') if x])
		return True, value, ''

if __name__=='__main__':
	from qshot.qt import QtGui
	app = QtGui.QApplication([])
	cols = ColumnConfig()
	print [c['code'] for c in cols.columns_by_name]


##			('priority',       '',         'int',      edit   , {'hidden': projectname!='STOPMOTION_animatic2',
##				                                                 'cellDelegateClass': PriorityColorDelegate}),
##			('fps',           '',          'int',      False,   {'align': 'right',
##		                                                         'hidden': True,
##		                                                         'columnGroup': 'Editorial'}),
##		    ('int_ext',        'Int Ext',  'str',      True,    {'hidden': True}),

##			('cut_order',     '',           'int',     True   , {'hidden': True,
##		                                                         'columnGroup': 'Editorial'}),

# Only used on Solan 2, probably deprecate
##			('cut_data',       '',          'str',     True,    {'hidden': True,
##		                                                         'private': not SOLAN2,
##		                                                         'html': True,
##		                                                         'wordwrap': True,
##		                                                         'cellClass': shot_cell.CutDataCell,
##		                                                         'columnGroup': 'Editorial'}),

# Only used on Solan 2, probably deprecate
##		    ('xsheet_audio_offset','',    'int',       True,    {'hidden':True,
##		                                                         'columnGroup': 'Editorial'}),
##
##		    ('xsheet_created', '',        'datetime',  True,    {'wordwrap': False,
##		                                                         #'cellClass':prdate.TaskDateCell2,
##		                                                         'tooltip': ('Goddamn cocksucker'),
##		                                                         'hidden': True,
##		                                                         'private': not SM,
##		                                                         'columnGroup': 'Editorial',
##		                                                         'width':80}),
##		    ('audio_created',  '',        'datetime', True,     {'wordwrap': False,
##		                                                         #'cellClass':prdate.TaskDateCell2,
##		                                                         'tooltip': ('Goddamn cocksucker'),
##		                                                         'hidden': True,
##		                                                         'private': not SM,
##		                                                         'columnGroup': 'Editorial',
##		                                                         'width':80}),

##			('screenplay',      '',         'str',     edit,    {'private': projectname != 'elias',
##		                                                         'width':250,
##		                                                         'lineBreaks': True,
##		                                                         'showTooltip': True}),

##		    ('lut',           '',              'str',   True,   {'hidden':  not SM,
##		                                                         'private': not SM,
##		                                                         'columnGroup': 'Vfx'}),
##		    ('sm_take_count','Take Count',     'int',   True,   {'hidden':  True,
##		                                                         'private': not SOLAN2,
##		                                                         'columnGroup': 'Offline'}),
##		    ('sm_exposures',  'Exposures',     'int',  True,    {'hidden':  True,
##		                                                         'private': not SOLAN2,
##		                                                         'columnGroup': 'Offline'}),


			#('Version>movie_path',  'Movie',   'bool', False, {'hidden': True,
			#                                                   'columnGroup': 'Ver data'}),


			#('ignore',  '',  'bool',  True,    {'hidden':True,
			#                                   'columnGroup': 'Editorial'}),
##		    version_columns.VersionErrorsColumn('version_errors',  'Render Errors', hidden=True, gridConfig=gridConfig),


##			('shotgroup_id',              'Group Id',        'str',       False,   {'columnGroup': 'Schedule',
##		                                                                            'hidden': True,'private': not SM}),

##			('sched_animator',  'Animator',  'str',    True,    {'hidden': not SM, 'private': not SM,
##		                                                         'columnGroup': 'Schedule'}),
##
##			('sched_dop',       'Dop',       'str',    True,    {'hidden': not SM, 'private': not SM,
##		                                                        'columnGroup': 'Schedule'}),



#VersionInfoColumn('image_sequence_info', 'Ver Info', hidden=True),
#version_columns.VersionCountColumn('version_count', 'Count'),