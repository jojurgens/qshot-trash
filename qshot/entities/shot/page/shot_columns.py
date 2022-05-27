import qshot
from qshot import qgrid
from qshot import constants as c
from qshot.qt.color import Color2
import qshot.config as CONFIG
from qshot.config import dbconfig as dconf
import qshot.config.tasks as config_tasks
import qshot.entities.version.page.version_cell as version_cell
import qshot.entities.task.page.task_summary as task_summary
import qshot.gui.widgets.tagEditor as tagEditor
import qshot.gui.columns.status
import qshot.gui.columns.path_columns as path_columns
import qshot.gui.columns.editorial_columns as editorial_columns
import qshot.gui.columns.misc_columns as misc_columns
import qshot.gui.tooltips as tooltips
from qshot.config._stupid_gui_config import look
import qshot.gui.columns.entity_columns as entity_columns
from qshot.api import ColumnSchemaCache

_EDIT = qshot.USERNAME.lower() in ('arnfinn.moseng','jo.jurgens')
_MAYA = False#'maya' in sys.executable


WORDWRAP = True

class ColumnConfig(qgrid.columns.ColumnConfig2):
	_insert_tasks_after_column = 'audio_offset'
	_insertCustomColumnsAfter = 'tagstr'
	entity_type = 'Shot'

	def getColumnsData(self):
		projectname, gridConfig = self.project['code'], self.gridConfig
		SM = self.project['technique'] == 'Stop Motion'
		K5 = projectname=='knerten5'
		showComments = dconf.grid_shot__show_sm_notes.getbool(projectname)

		_audit_column = {'hidden': True,
		                 'textColor': Color2('grey'),
		                 'columnGroup': 'Auditing'}

		self._columns_config = [
		    (' ',              '.',         'str',      False,  {'width':15, 'hidden':True, 'private':True}),
		    ('thumbnail',      '',          'filmstrip',False,  {'width':128}),
			('id',             '',          'int',      False,  {'hidden': True,
		                                                         'textColor': Color2('grey')}),

		    ('seqname',        'Sequence',  'str',      _EDIT,  {'hidden': True,
		                                                         'columnGroup': 'Main'}),
		    ('shotgroup_id',    '',         'int',      True,   {'hidden': True,
		                                                         'multiEdit': True,
		                                                         'private': not SM,}),
			('scenename',      'Scene',     'str',      True,   {'hidden': not _MAYA,
		                                                         'wordwrap': WORDWRAP,
																 'columnGroup': 'Main'}),
		    ('code',            'Name',     'str',      True,   {'wordwrap': False,
		                                                        'cellDelegateClass': entity_columns.ShotNameDelegate,
		                                                         'multiEdit': False}),
		    ('title',          '',         'str',      True,    {'hidden': dconf.grid_shot__show_title.getbool(projectname),
		                                                         'wordwrap': WORDWRAP,
		                                                         'multiEdit': True,
		                                                         'columnGroup': 'Main'}),

		    qshot.gui.columns.status.StatusColumn(gridConfig=gridConfig, hidden=True),
		    #tagColumnClass('tagstr'),
			tagEditor.TagColumn1('tagstr'),
		    tagEditor.AssetColumn(editable=qshot.DEBUGMODE),
			tagEditor.AssetColumn(editable=False, hidden=True, columnGroup='Asset Types', code='asset:char', nicename='Chars'),
			tagEditor.AssetColumn(editable=False, hidden=True, columnGroup='Asset Types', code='asset:prop', nicename='Props'),
			tagEditor.AssetColumn(editable=False, hidden=True, columnGroup='Asset Types', code='asset:set', nicename='Sets'),
			tagEditor.AssetColumn(editable=False, hidden=True, columnGroup='Asset Types', code='asset:setext', nicename='SetExts'),
			tagEditor.AssetColumn(editable=False, hidden=True, columnGroup='Asset Types', code='asset:setprop', nicename='SetProps'),
			tagEditor.AssetColumn(editable=False, hidden=True, columnGroup='Asset Types', code='asset:vehicle', nicename='Vehicles'),
			tagEditor.AssetColumn(editable=False, hidden=True, columnGroup='Asset Types', code='asset:vfx', nicename='Vfx'),
		    tagEditor.TagColumn4('var_groom', nicename='Var Groom', hidden=True),
		    tagEditor.TagColumn4('var_look',  nicename='Var Look', hidden=True),

			('set',         'Set',          'str',  False,      {'private': not dconf.grid_shot__show_set.getbool(projectname),
		                                                         'textColor': Color2(look.colors.asset.set2) if SM else None}),

			('location',    ('Location' if SM else 'Cut Name'),
		     'str',  True,
		     {'hidden': not SM and not K5,
		      'private': not SM and not K5,
		      'multiEdit': True}),
		    ('slatenames',     'Slates',        'str',  False,  {'private': projectname!='kardemommeby',
		                                                         'columnGroup': 'Main',
		                                                         'wordwrap': True,
		                                                         'yet_another_color_config': Color2((49,55,58)),
		                                                         #'dataSetter': self.dataSetter_slatenames}
		                                                        }),
		    ('slate_count',    '',              'int',  False,  {'private': projectname!='kardemommeby',
		                                                         'yet_another_color_config': Color2((49,55,58)),
		                                                         'columnGroup': 'Main'}),

		    ('description',     '',             'str',  True,   {'hidden': not dconf.grid_shot__show_description.getbool(projectname),
		                                                         'private': not dconf.grid_shot__show_description.getbool(projectname),
		                                                         'wordwrap': True,
		                                                         'showCellTooltip': True}),
		    ('sm_notes',        'Comments',    'str',  True,   {'hidden': not showComments,
		                                                        'private': not showComments,
		                                                        'wordwrap': True,
		                                                        'showCellTooltip': True,
		                                                        'columnGroup': 'Stop Motion'}),
		    ('sm_anim',         'Anim Comments','str',  True,  {'hidden': not showComments,
		                                                        'private': not showComments,
		                                                        'wordwrap':  False,
		                                                        'wordwrap': True,
		                                                        'showCellTooltip': True,
		                                                        'columnGroup': 'Stop Motion'}),
		    ('time_of_day',     'Time of Day',  'str', True,  {'hidden': not dconf.grid_shot__show_time_of_day.getbool(projectname),
		                                                       #'cellDelegateClass': misc_columns.TimeOfDayDelegate,
		                                                       'wordwrap':  True,
		                                                       'multiEdit': True}),

		    ('sec_per_day',     'Anim Sec/Day', 'float', True, {'hidden': True,
		                                                        'headerToolTip': tooltips.ColumnTips.Shot.sec_per_day,
																'columnGroup': 'Schedule'}),
			('priority',        '',             'int', False,  {'cellDelegateClass': entity_columns.PriorityDelegate,
																'columnGroup': 'Schedule'}),
			('anim_days',       '',             'float', False,  {'hidden': True,
		                                                          'dataSetter': self.dataSetter_anim_days,
																  'columnGroup': 'Schedule'}),

		    version_cell.VersionColumn('version_latest',
		                               'Latest Version',
		                               gridConfig=gridConfig),

			('projectname',    'Project',   'str',      _EDIT,  _audit_column),
			('sequence_id',    '',          'int',      _EDIT,  _audit_column),
			('project_id',     '',          'int',      _EDIT,  _audit_column),
			]



		if CONFIG.VERSIONS_IN_SHOTLIST:
			grey = Color2('#BAA793')

			versionColumns = [
			    ('Version>id',              'v Id',               'int',     False,   {'textColor': grey, 'grouping': False}),
			    ('Version>code',            'v Name',             'int',     False,   {'textColor': grey, 'grouping': False}),
			    ('Version>step',            'v Step',             'str',     False,   {'textColor': grey}),
			    ('Version>layer',           'v Layer',            'str',     False,   {'textColor': grey}),
			    ('Version>status',          'v Status',           'str',     False,   {'textColor': grey}),
			    #('Version>version_number', 'v Number',           'int',     False,   {'textColor': grey}),
			    ('Version>source_in',       'v In',               'int',     False,   {'textColor': grey, 'grouping': False}),
			    ('Version>source_out',      'v Out',              'int',     False,   {'textColor': grey, 'grouping': False}),
			    ('Version>head',            'v Head',             'int',     False,   {'textColor': grey, 'grouping': False}),
			    ('Version>tail',            'v Tail',             'int',     False,   {'textColor': grey, 'grouping': False}),
			    ('Version>length',          'v Length',           'int',     False,   {'textColor': grey}),
			    ('Version>rotate',          'v Rotate',           'int',     False,   {'textColor': grey}),
			    ('Version>blast_version',   'v BlastVersion',     'int',     False,   {'textColor': grey}),
			    ('Version>_metadata',       'v MetaData',         'int',     False,   {'textColor': grey,
																					   'html': True,
																					   'dataSetter': version_cell.dataSetter_versionMetaData,
																					   'showCellTooltip': True,
																					   'grouping': False}),
			    ('Version>width',           'v Width',            'int',     False,   {'textColor': grey}),
			    ('Version>height',          'v Height',           'int',     False,   {'textColor': grey}),
			    ('Version>oldest',          'v Oldest Frame',     'datetime',False,   {'textColor': grey}),
			    ('Version>newest',          'v Newest Frame',     'datetime',False,   {'textColor': grey}),
			    ('Version>_filetypes',      'v FileTypes',        'str',     False,   {'textColor': grey}),
			    ('Version>size',            'v Size',             'int',     False,   {'textColor': grey, 'grouping': False}),
			    ('Version>path_root',       'v Path Root',        'str',     False,   {'textColor': grey,
																					   'showCellTooltip': True,
																					   'grouping': False}),
			    ('Version>path_base',       'v Path',             'str',     False,   {'textColor': grey,
																					   'wordwrap': True,
																					   'showCellTooltip': True,
																					   'grouping': False}),
			    ('Version>path_movie',      'v Movie',            'str',     False,   {'textColor': grey,
																					   'wordwrap': True,
																					   'showCellTooltip': True,
																					   'grouping': False}),
			    ('Version>movie_date',      'v Movie Date',       'datetime',False,   {'textColor': grey,
																					   'wordwrap': True,
																					   'showCellTooltip': True}),
			    ('Version>date_proxy',      'v Jpg Date',         'datetime',False,   {'textColor': grey,
																					   'wordwrap': True,
																					   'showCellTooltip': True}),
			    ('Version>date_dnxhd',      'v DNxHD Date',       'datetime',False,   {'textColor': grey,
																					   'wordwrap': True,
																					   'showCellTooltip': True}),
			    ('Version>movie_outdated',  'v Movie Outdated',   'bool',    False,   {'textColor': grey,
																					   'wordwrap': True,
																					   'showCellTooltip': True}),
			    ('Version>path_proxy',      'v Path Proxy',       'str',     False,   {'textColor':grey,
																					   'wordwrap': True,
																					   'showCellTooltip': True,
																					   'grouping': False}),
			    ('Version>audio',          'v Audio',             'str',     False,   {'textColor':grey,
																					   'wordwrap': True,
																					   'showCellTooltip': True,
																					   'grouping': False}),
			    ('Version>audio_offset',    'v Audio Offset',     'int',     False,   {'textColor':grey,
																					   'wordwrap': True})
				]
			for col in versionColumns:
				col[4]['hidden'] = True
				col[4]['columnGroup'] = 'Version'
			self._columns_config.extend(versionColumns)

		if SM:
			# Add a whole lot of stop motion specific columns
			import qshot.entities.shot.page.shot_columns_sm as shot_columns_sm
			shot_columns_sm.addSmColumns(self)

		# from api branch. Guess this is done elsewhere...
		"""
		else:
			index = [i for i,x in enumerate(self._columns_config)
				     if isinstance(x, (list, tuple)) and x[0] == 'time_of_day']
			index = index[0] + 1
			self._columns_config.insert(index, ('sec_per_day', 'Anim Sec/Day', 'float', True, {})) # 'columnGroup': 'Schedule',

			self._columns_config.insert(index, ('priority', '', 'int', True,
				                                {'cellDelegateClass': entity_columns.PriorityDelegate})) # 'columnGroup': 'Schedule',

			self._columns_config.insert(index+1, ('anim_days', '', 'float', False,
				                                  {'dataSetter': self.dataSetter_anim_days})) # 'columnGroup': 'Schedule',
		"""

		# Insert editorial columns. For now, Review inherits this class and uses those columns as well
		self._addEditorialColumns(insertAfter='slate_count')

		# sm_anim is used for Rv comment, which ended up never being used
		## index = [i for i,x in enumerate(self._columns_config)
		## 	     if isinstance(x, (list, tuple)) and x[0] == 'description']
		## index = index[0] + 1
		## self._columns_config.insert(index, ('sm_anim', 'Rv Comment', 'str', True, {'hidden': True}))

		return self._columns_config

	def _addEditorialColumns(self, insertAfter='', insertBefore='',
	                         cut=True, edit=True, play=False, source=False, audio=True,
	                         visible=None):
		SM = self.project['technique']=='Stop Motion'
		visible = visible or []
		columns = [
		    ('cut_duration',  'Frames',    'int',      True,    {'align': 'right',
		                                                         'hidden': True}),
		    ('seconds',     'Seconds',      'str',  False,      {'hidden': True,
		                                                         'align': 'right',
		                                                         'dataSetter': editorial_columns.dataSetter_seconds}),

		    editorial_columns.EditSummaryColumn()
		]

		if cut:
			columns.extend([
			    ('cut_in',      '',             'int',  True,   {'hidden': not _MAYA,
			                                                     ##'cellClass': qgrid_entities.IntCell
			                                                     }),
			    ('cut_out',     '',             'int',  True,   {'hidden': not _MAYA,
			                                                     ##'cellClass': qgrid_entities.IntCell
			                                                     }),
			    editorial_columns.TimeCodeColumn('cut_in_tc',   editable=False,
			                                     hidden='cut_in_tc' not in visible),
			    editorial_columns.TimeCodeColumn('cut_out_tc',  editable=False,
			                                     hidden='cut_out_tc' not in visible),
			])

		if edit:
			columns.extend([
			    ('edit_in',     '',             'int',  True,   {'hidden': not _MAYA,
			                                                     ##'cellClass': qgrid_entities.IntCell
			                                                     }),
			    ('edit_out',    '',             'int',  True,   {'hidden': not _MAYA,
			                                                     ##'cellClass': qgrid_entities.IntCell
			                                                     }),
			    editorial_columns.TimeCodeColumn('edit_in_tc',  editable=False,
			                                     hidden='edit_in_tc'  not in visible),
			    editorial_columns.TimeCodeColumn('edit_out_tc', editable=False,
			                                     hidden='edit_out_tc' not in visible),
			])

		if source:
			columns.extend([
			    ('source_in',     '',             'int',  True,   {'hidden': True,
			                                                     ##'cellClass': qgrid_entities.IntCell
			                                                     }),
			    ('source_out',    '',             'int',  True,   {'hidden': True,
			                                                     ##'cellClass': qgrid_entities.IntCell
			                                                     }),
			    editorial_columns.TimeCodeColumn(code='source_in_tc',
			                                     hidden='source_in_tc'  not in visible),
			    editorial_columns.TimeCodeColumn('source_out_tc',
			                                     hidden='source_out_tc' not in visible),
			])

		##if play:
		##	columns.extend([
		##	    ('play_in',     'Play In',      'int',   True,  {'align': 'right',
		##	                                                     'hideZero': True,
		##	                                                     'private': not SM}),
		##	    ('play_out',      'Play Out',   'int',  True,   {'align': 'right',
		##	                                                     'hideZero': True,
		##	                                                     'private': not SM})
		##	    ])
		if audio:
			columns.extend([
			    path_columns.PathColumn('audio',  hidden='audio' not in visible),
			    ('audio_offset',      '',       'int',  True,    {'hidden': True})
			])
		#if not dconf.grid_shot__show_description.getbool(self.project['code']):
		#	columns.append(('description', 'Edl', 'str', False, {'hidden': True}))

		for c in columns:
			if isinstance(c, (list, tuple)):
				if c[0] in visible:
					c[-1]['hidden'] = False
				c[-1]['columnGroup'] = 'Editorial'
			else:
				c.columnGroup = 'Editorial'

		if insertBefore or insertAfter:
			self.insertColumns(columns, insertBefore, insertAfter)
		return columns

	def addExtraStuff(self):
		if self.project['code'] == 'elias':
			# woohoo, just trying this new way out
			import qshot.projects.elias.elias_gui_extras as extras
			extra = extras.ShotColumns().shot(self.columns)

		if self.project['technique']=='Stop Motion':
			import qshot.entities.shot.page.shot_columns_sm as shot_columns_sm
			shot_columns_sm.addSmContextMenus(self)

	def getSettingsData(self):
		settings = {
		    'no_grouping': ['id','project_id', 'sequence_id',
		                    #'seconds','cut_in', 'cut_out', 'edit_in', 'edit_out',
		                    'shortname', 'version_latest',
		                    'sm_notes', 'sm_passes', 'sm_anim', 'sm_camera', 'sm_moco', 'sm_notes',
		                    'sm_rig', 'sm_vfx',
		                    ],

		    'defaultColumnWidths':  {'edit_in': 42, 'code': 88, 'task:cleanup': 27, 'cut_duration': 47, 'sm_prop_anim': 50, 'sched_anim': 50, 'task:convert': 25, 'updated_at': 10, 'version_latest': 206, 'edit_out': 50, 'shoot_started': 80,
		                             'task:vfx': 27, 'sm_moco': 50, 'sm_notes': 80, 'sm_anim': 80, 'comments': 80, 'id': 51, 'task:comp': 27, 'audio_offset': 27, 'vfx_comp': 50, 'seqname': 50, 'sm_anm_source': 27, 'title': 87, 'projectname': 50, 'sm_anim': 50, 'updated_by_str': 66, 'sm_puppet_count': 27,
		                             'sm_camera': 50, 'vfx_prep': 50, 'vfx_chromakey': 50, 'location': 60, 'shortname': 49, 'vfx_cg': 50, 'thumbnail': 105, 'dialogue': 105, 'tagstr': 100, 'vfx_tracking': 50, 'description': 50, 'task:animatic': 27, 'seconds': 51, 'dialogue_english': 76,
		                             'task:editorial': 25, 'task:xsheet': 24, 'sm_mattepaint': 50, 'sm_puppet': 95, 'comp_week': 49, 'sequence_id': 50, 'sm_set': 104, 'cut_in': 41, 'sm_breakdown_status': 37, 'sched_date': 80, 'shoot_week': 47, 'created_by_str': 45,
		                             'project_id': 50, 'shoot_finished': 80, 'sm_passes': 50, 'created_at': 93, 'vfx_rigremoval': 50, 'vfx_roto': 50, 'sm_vfx': 86, 'time_of_day': 40, 'task:shoot': 75, 'vfx_mattepainting': 50, 'sm_rig': 50, 'vfx_setextension': 50, 'sched_unit': 27,
		                             'cut_out': 50, 'audio': 125, 'rotate': 50,
									 'slate_count': 35, 'slate_lens': 94, 'slate_moco': 50, 'slate_shots': 89,
									 'slate_status': 49, 'slate_takes': 170, 'slatenames': 92, 'shoot_start': 101, 'shoot_end': 101},

		    'columns_hide': {},
		    'tooltips': {
		        'priority': 'Change severity:  0=same, 1=dialogue, 2=actions, 3=sets or larger',
		    }
		}
		return settings
	"""
	def addContextMenus(self):
		import qshot.entities.shot.form_ old.shitform_widgets as det
		if 'solan' in self.project['code'] or 'hakkebakke' in self.project['code']: # SM
			import qshot.entities.shot.form_ old.shitform_widgets as det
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
			##from qshot.qt.color import Color2
			##self.columns_by_name['dialogue']['textColor'] = Color2((245,240,197))
			##self.columns_by_name['dialogue_english']['textColor'] = Color2((245,240,197))

			if self.gridConfig.get('thisIsGoddamnFormGrid'):
				from qshot.entities.shot.form.config.old import GRID_VISIBLE_COLUMNS
				for x in self.columns:
					x['hidden'] = x['code'] not in GRID_VISIBLE_COLUMNS

		elif 'knutsen' in self.project['code']:
			contextmenus = {
			    'sm_breakdown_status': det.AssetContextMenu
	        }
		else:
			contextmenus = {
	            'time_of_day':     det.AssetContextMenu,
	        }

		for code, col in self.columns_by_name.items():
			if not self.columns_by_name[code].get('cellContextMenu')\
		       and contextmenus.get(code):
				self.columns_by_name[code]['cellContextMenu'] = contextmenus[code]
	"""

	def insert_task_columns(self, insert_after): # move to super
		projectname = self.project['code']
		steps = config_tasks.get_steps(self.entity_type, projectname)
		for i, x in enumerate(self._columns_config):
			if isinstance(x, (list, tuple)):
				if x[0]==insert_after:
					break
			elif x.code==insert_after:
				break

		for y, step in enumerate(steps):
			if step in ('cache_previz','resize','denoise','offline','slap') or step.startswith('animatic'): # dbconfig - hide steps
				continue
			if 'knerten' in projectname and step in ('editorial','shoot','layout'):
				continue
			i += 1
			width = 66
			if (projectname=='knutsen' and step=='block')\
			   or (projectname.startswith('knerten') and step in ['animatic', 'editorial', 'shoot',])\
			   or step in ('xsheet','convert','editorial'):
				width = 25

			task_column = task_summary.TaskSummaryColumn(step)

			if projectname=='kardemommeby' \
			   and step in ('animatic','cache_previz','previz','plate'):
				# todo: dbconfig for which task steps to show/hide by default:
				task_column.hidden = True
			elif (self.project['code']=='sabeltann'
			    and step in ('assetsim', 'vfx', 'clothsim', 'hairsim', 'preview')):
				task_column.hidden = True
			self._columns_config.insert(i, task_column)

			if step not in ('animatic','resize','denoise','offline','slap',):
				i += 1
				self._columns_config.insert(i, ('task:%s.status_changed'%step,
				                                '%s Status Changed' % step.capitalize(),
				                                'str', True, {'hidden': True,
				                                              'columnGroup': 'Task Details',
				                                              'width':80,
				                                              'headerIcon': config_tasks.get_step_icon(step).getQPixmap(),
				                                              'textColor': Color2('#B38481')}))
				i += 1
				self._columns_config.insert(i, ('task:%s.status_changed_by'%step,
				                                '%s Status Changed By' % step.capitalize(),
				                                'str', True, {'hidden': True,
				                                              'step': step,
				                                              'columnGroup': 'Task Details',
				                                              'width':80,
				                                              'headerIcon': config_tasks.get_step_icon(step).getQPixmap(),
				                                              'textColor': Color2('#B38481')}))

				##if step in ('layout', 'anim', 'light', 'render', 'comp'):
				##	i += 1
				##	self._columns_config.insert(i, ('task:%s.bid_days'%step,
				##                               '%s Bid Days' % step.capitalize(),
				##							   'float', True, {'hidden': True,
				##                                             'step': step,
				##                                             'columnGroup': 'Task Details',
				##                                             'width':80,
				##                                             'headerIcon': config_tasks.get_step_icon(step).getQPixmap(),
				##                                             'textColor': Color2('#B38481')}))
				##	i += 1
				##	self._columns_config.insert(i, ('task:%s.worked'%step,
				##                               '%s Worked' % step.capitalize(),
				##							   'float', True, {'hidden': True,
				##											   'step': step,
				##											   'columnGroup': 'Task Details',
				##											   'width':80,
				##											   'headerIcon': config_tasks.get_step_icon(step).getQPixmap(),
				##											   'textColor': Color2('#B38481')}))


	def setColumnColors(self):
		setColumnColors(self)

	def dataSetter_anim_days(self, item, rowObject, colConfig, rowData):
		fps = rowData['project'].get('fps') or qshot.constants.FPS_DEFAULT
		if rowData['cut_duration'] and rowData['sec_per_day']:
			value = (rowData['cut_duration'] / fps) / rowData['sec_per_day']
		else:
			return qgrid.columns.EMPTY_CELL

		return {'value':   value,
	            'display': '%s d' % round(value, 1),
	            'group':   '%s d' % round(value, 1),
	            'sort':    value}

	def dataSetter_slatenames(self, item, rowObject, colConfig, rowData):
		value = rowData['slatenames'] or ''
		return {'value':   value,
	            'display': ', '.join(value.split(' '))}


def setColumnColors(self):
	named = self.columns_by_name

	# Editorial colors
	##for colData in self.columns:
	##	if colData.get('columnGroup') == 'Editorial':
	##		colData['backgroundColor2016'] = {'dark': (72,63,77)}

	##	if colData.get('columnGroup') == 'Shoot Data': # knerten hack
	##		colData['backgroundColor2016'] = {'dark': (64,59,51)}

	# Should have some way to distinguish frame numbers from timecode, but never mind
	for cn in ('edit_in edit_out edit_in_tc edit_out_tc'
	           ' edit_in edit_out edit_in_tc edit_out_tc').split(' '):
		if cn in named:
			named[cn]['textColor'] = Color2('lightBlue')

	for cn in ('cut_in cut_out source_in source_out'
	           ' cut_in_tc cut_out_tc source_in_tc source_out_tc').split(' '):
		if cn in named:
			named[cn]['textColor'] = Color2('#99ff99')

	for cn in ('cut_duration seconds length_xsheet length_real').split(' '):
		if cn in named:
			named[cn]['textColor'] = Color2('orange')

##if __name__=='__main__':
##	cols = ColumnConfig()
##	print [x['code'] for x in cols.columns_by_name.values()]
