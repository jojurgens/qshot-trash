import qshot
from qshot import constants as c
import qshot.qgrid2.columns as qgrid_columns
from qshot.qt.color import Color2
import qshot.config as CONFIG
from qshot.config import dbconfig as dconf
import qshot.config.tasks as config_tasks
import qshot.entities.version.page.version_cell as version_columns
import qshot.entities.task.page.task_summary as task_summary
import qshot.gui.tagEditor2 as tagEditor
import qshot.gui.columns.status
import qshot.gui.columns.path_columns as path_columns
import qshot.gui.columns.editorial_columns as editorial_columns
import qshot.gui.columns.misc_columns as misc_columns
from qshot.config._stupid_gui_config import look
import qshot.gui.columns.entity_columns as entity_columns
from qshot.api import ColumnSchemaCache

_EDIT = qshot.USERNAME.lower() in ('carl','arnfinn','jo')
_MAYA = False#'maya' in sys.executable


WORDWRAP = True

class ColumnConfig(qgrid_columns.ColumnConfig2):
	_insert_tasks_after_column = 'audio_offset'

	def getColumnsData(self):
		projectname, gridConfig = self.PROJECTNAME_SERIOUSLY, self.gridConfig
		SM = 'solan' in projectname or 'hakkebakke' in projectname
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
		                                                         'private': SM,
		                                                         'columnGroup': 'Main'}),
		    ('code',            'Name',     'str',      True,  	{'wordwrap': False,
		                                                        'cellDelegateClass': entity_columns.ShotNameDelegate,
		                                                         'multiEdit': False}),
		    ('title',          '',         'str',      True,    {'hidden': dconf.grid_shot__show_title.getbool(projectname),
		                                                         'wordwrap': WORDWRAP,
		                                                         'multiEdit': True,
		                                                         'columnGroup': 'Main'}),

		    qshot.gui.columns.status.StatusColumn(gridConfig=gridConfig, hidden=True),
		    tagEditor.TagColumn(),
		    tagEditor.TagColumn('vfx_tags', nicename='Vfx Tags',
		                        hidden=True, private=not SM,
		                        editable=False),
		    tagEditor.AssetColumn(editable=False),

			('set',         'Set',          'str',  False,      {'private': not dconf.grid_shot__show_set.getbool(projectname),
		                                                         'textColor': Color2(look.colors.asset.set2) if SM else None}),
			('location',    'Location',     'str',  True,       {'hidden': not SM,
		                                                         'private': SM,
		                                                         'multiEdit': True}),

		    # Editorial columns will be inserted here
		    ##('rotate', '', 'int', True, {'hidden': True, 'private': not SM, 'hideZero': True, 'columnGroup': 'Editorial'}),

		    ('description',     '',          'str', True,   {'hidden': not dconf.grid_shot__show_description.getbool(projectname),
		                                                     'wordwrap': True,
		                                                     'showCellTooltip': True}),
		    ('sm_notes',     'Comments',    'str',  True,   {'hidden': not showComments,
		                                                     'private': not showComments,
		                                                     'wordwrap': True,
		                                                     'showCellTooltip': True}),
		    ('sm_anim',     'Anim Comments','str',  True,   {'hidden': not showComments,
		                                                     'private': not showComments,
		                                                     'wordwrap':  False,
		                                                     'wordwrap': True,
		                                                     'showCellTooltip': True}),
		    ('time_of_day',      'Time of Day','str',True,  {'hidden': not dconf.grid_shot__show_time_of_day.getbool(projectname),
		                                                     'cellDelegateClass': misc_columns.TimeOfDayDelegate,
		                                                     'wordwrap':  False,
		                                                     'multiEdit': True}),
		    version_columns.VersionColumn('version_latest',
		                                  'Latest Version',
		                                  gridConfig=gridConfig),

			('projectname',    'Project',   'str',      _EDIT,  _audit_column),
			('sequence_id',    '',          'int',      _EDIT,  _audit_column),
			('project_id',     '',          'int',      _EDIT,  _audit_column),
		    ('_thumbnail',     'Thumbnail Text','str',  True,   _audit_column),
			]

		# Insert editorial columns. For now, Review inherits this class and uses those columns as well
		self._addEditorialColumns(insertAfter='location')

		if CONFIG.VERSIONS_IN_SHOTLIST:
			grey = Color2('#BAA793')
			xversion_columns = [
			    ('Version>id',             'Ver Id',                'int',    False,    {'textColor':grey}),
			    ('Version>code',           'Ver Name',              'int',    False,    {'textColor':grey}),
			    ('Version>source_in',      'Ver In',                'int',    False,    {'textColor':grey}),
			    ('Version>source_out',     'Ver Out',               'int',    False,    {'textColor':grey}),
			    ('Version>step',           'Ver Step',              'str',    False,    {'textColor':grey}),
			    ('Version>length',         'Ver Length',            'int',    False,    {'textColor':grey}),

			    ('Version>oldest',         'Ver Oldest Frame',      'datetime', False, {'textColor':grey}),
			    ('Version>newest',         'Ver Newest Frame',      'datetime', False, {'textColor':grey}),
			    #('Version>age',            'Ver Age',              'str',      False, {'textColor':grey}),
			    #('Version>size',           'Ver Size',             'int',      False, {'cellClass': }),
			    #('Version>audio_offset',   'Ver Audio Offset',     'int',      False, {'textColor':grey}),
			    #('Version>audio',          'Ver Audio',            'str',      False, {'wordwrap': True}),
			    #('Version>path_root',      'Ver Path Root',        'str',      False, {'wordwrap': True}),
			    ('Version>path_base',      'Ver Path',             'str',      False, {'textColor':grey,
			                                                                           'showCellTooltip': True}),
			    #('Version>path_proxy',      'Ver Path Proxy',             'str',      False, {'textColor':grey,
			    #                                                                              'wordwrap': True,
			    #                                                                              'showCellTooltip': True}),
			    #('Version>movie_path',     'Ver Movie',            'str',     False, {'textColor':grey,
			    #                                                                      'hidden': False})
			]
			for col in xversion_columns:
				col[4]['hidden'] = True
				col[4]['columnGroup'] = 'Version'
			self._columns_config.extend(xversion_columns)

		if SM:
			# Add a whole lot of stop motion specific columns
			from qshot.sm.gui.extend import columns_shot
			columns_shot.addSmColumns(self)
		else:
			index = [i for i,x in enumerate(self._columns_config)
				     if isinstance(x, (list, tuple)) and x[0] == 'time_of_day']
			index = index[0] + 1
			self._columns_config.insert(index, ('sec_per_day', 'Anim Sec/Day', 'float', True,
				                                {'hidden': False, 'columnGroup': 'Schedule'}))

			self._columns_config.insert(index, ('priority', '', 'int', True,
				                                {'hidden': False, 'columnGroup': 'Schedule',
			                                     'cellDelegateClass': entity_columns.PriorityDelegate}))

			self._columns_config.insert(index+1, ('anim_days', '', 'float', False,
				                                  {'hidden': False,
	                                               'dataSetter': self.dataSetter_anim_days,
				                                   'columnGroup': 'Schedule'}))

			# sm_anim is used for Rv comment, which ended up never being used
			## index = [i for i,x in enumerate(self._columns_config)
			## 	     if isinstance(x, (list, tuple)) and x[0] == 'description']
			## index = index[0] + 1
			## self._columns_config.insert(index, ('sm_anim', 'Rv Comment', 'str', True, {'hidden': True}))

		assert c.CUSTOM_COLUMNS # ide helper
		self._addCustomColumns()
		return self._columns_config

	def _addCustomColumns(self):
		from qshot.api import ColumnSchemaCache
		schema = ColumnSchemaCache.get('Shot', self.PROJECTNAME_SERIOUSLY)

		insertIndex = [i for i,x in enumerate(self._columns_config)
		               if isinstance(x, version_columns.VersionColumn)][0]

		for prop in schema:
			code = prop.code.split('/')[-1]
			##if code not in columnNames:
			entry = [code, prop.name, prop.datatype, True,
		             {'hidden': True,# not prop.default_visible,
			          'private': False, #not prop.gui_visible,
			          'columnGroup': prop.category or 'Custom Columns'
			          }]
			if prop.datatype=='assetlist':
				c.CUSTCOL_CLOTHSIM
				clothInsertIndex = [i for i, x in enumerate(self._columns_config)
				                    if isinstance(x, tagEditor.AssetColumn)][0]
				col = tagEditor.AssetColumn(code=code,
				                            editable=False,
				                            nicename=prop.name,
				                            **entry[-1])
				self._columns_config.insert(clothInsertIndex, col)
			else:
				self._columns_config.insert(insertIndex, entry)
			insertIndex += 1

	def _addEditorialColumns(self, insertAfter='', insertBefore='',
	                         cut=True, edit=True, play=False, source=False, audio=True,
	                         visible=None):
		SM = 'solan' in self.PROJECTNAME_SERIOUSLY or 'hakkebakke' in self.PROJECTNAME_SERIOUSLY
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

		if play:
			columns.extend([
			    ('play_in',     'Play In',      'int',   True,  {'align': 'right',
			                                                     'hideZero': True,
			                                                     'private': not SM}),
			    ('play_out',      'Play Out',   'int',  True,   {'align': 'right',
			                                                     'hideZero': True,
			                                                     'private': not SM})
			    ])
		if audio:
			columns.extend([
			    path_columns.PathColumn('audio',  hidden='audio' not in visible),
			    ('audio_offset',      '',       'int',  True,    {'hidden': True})
			])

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
	def _addStuffLast(self):
		if self.PROJECTNAME_SERIOUSLY == 'elias':
			# woohoo, just trying this new way out
			import qshot.projects.elias.elias_gui_extras as extras
			extra = extras.ShotColumns().shot(self.columns)

		if ('solan' in self.PROJECTNAME_SERIOUSLY
		    or 'hakkebakke' in self.PROJECTNAME_SERIOUSLY):
			from qshot.sm.gui.extend import columns_shot
			columns_shot.addSmStuff(self)

	def getSettingsData(self):
		# This includes the sm columns, which are defined in qshot.sm.gui.extend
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
		                             'cut_out': 50, 'audio': 125, 'rotate': 50},

		    'columns_hide': {},
		    'tooltips': {
		        'priority': 'Change severity:  0=same, 1=dialogue, 2=actions, 3=sets or larger',
		    }
		}
		return settings
	"""
	def addContextMenus(self):
		import qshot.sm.gui.shotform_widgets as det
		if 'solan' in self.projectname or 'hakkebakke' in self.projectname: # SM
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
			##from qshot.qt.color import Color2
			##self.columns_by_name['dialogue']['textColor'] = Color2((245,240,197))
			##self.columns_by_name['dialogue_english']['textColor'] = Color2((245,240,197))

			if self.gridConfig.get('thisIsGoddamnFormGrid'):
				from qshot.sm.gui.shotform_config import GRID_VISIBLE_COLUMNS
				for x in self.columns:
					x['hidden'] = x['code'] not in GRID_VISIBLE_COLUMNS

		elif 'knutsen' in self.projectname:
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
		steps = config_tasks.get_steps('Shot', projectname)
		for i, x in enumerate(self._columns_config):
			if isinstance(x, (list, tuple)):
				if x[0]==insert_after:
					break
			elif x.code==insert_after:
				break

		for y, step in enumerate(steps):
			if step in ('animatic','resize','denoise','offline'):
				continue
			i += 1
			width = 66
			if (projectname=='knutsen' and step=='block')\
			   or (projectname.startswith('knerten') and step in ['animatic', 'editorial', 'shoot',])\
			   or step in ('xsheet','convert','editorial'):
				width = 25

			task_column = task_summary.TaskSummaryColumn(step)

			if projectname=='hakkebakke' \
			   and step not in ('shoot','editorial','comp','cleanup'):
				# todo: dbconfig for which task steps to show/hide by default:
				task_column.hidden = True
			if projectname=='solan3':
				task_column.hidden = True
			if (self.projectname=='sabeltann'
			    and step in ('assetsim', 'vfx', 'clothsim', 'hairsim', 'preview')):
				task_column.hidden = True
			self._columns_config.insert(i, task_column)

			if self.projectname=='elias':
				#and step in ('block','anim','water','cache_anim','light','render','comp'):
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

	def setColumnColors(self):
		setColumnColors(self)

	# -------------------------------------------------------------------------

	def setHeaderToolTips(self):
		columns = self.columns_by_name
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

		for code, coldata in columns.items():
			if code in TIPS.keys():
				columns[code]['headerToolTip'] = TIPS[code]

		# Editorial columns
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
			self.columns_by_name['cut_in']['headerToolTip'] = _tip
			self.columns_by_name['cut_out']['headerToolTip'] = _tip

		if 'edit_in' in self.columns_by_name:
			_tip = '''\
The shot's in/out in the sequence. These numbers
are used in the Maya Camera Sequencer.'''
			self.columns_by_name['edit_in']['headerToolTip'] = _tip
			self.columns_by_name['edit_out']['headerToolTip'] = _tip

		if 'scenename' in self.columns_by_name:
			self.columns_by_name['scenename']['headerToolTip'] = 'The Maya scene file that contains this shot'

		if 'solan' in self.PROJECTNAME_SERIOUSLY or 'hakkebakke' in self.PROJECTNAME_SERIOUSLY:
			from qshot.sm.gui.extend import columns_shot
			columns_shot.setHeaderToolTips(self)


	def dataSetter_anim_days(self, item, rowObject, colConfig, rowData):
		fps = rowData['project'].get('fps') or qshot.constants.FPS_DEFAULT
		if rowData['cut_duration'] and rowData['sec_per_day']:
			value = (rowData['cut_duration'] / fps) / rowData['sec_per_day']
		else:
			return qgrid_columns.EMPTY_CELL

		return {'value':   value,
	            'display': '%s d' % round(value, 1),
	            'group':   '%s d' % round(value, 1),
	            'sort':    value}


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
