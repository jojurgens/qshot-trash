import sys
edit = True#'jj' in __file__
_MAYA = False#'maya' in sys.executable
import qshot.config_tasks as config_tasks
from qshot.qgrid.columns import Column
import qshot.entities.task.page.task_cell as task_cell #import task_cell.TaskCodeColumn, task_cell.TaskStatusColumn, task_cell.TaskStepColumn, task_cell.TaskUserColumn
from qshot.gui.datatypes.thumbnail import ThumbnailColumn
from qshot.entities.version.column import VersionColumn, VersionErrorsColumn, VersionCountColumn
import qshot.qgrid.delegates
import qshot.qt.icons as qicons
IS_DEV = False
class ColumnConfig(object):#import qshot.qgrid.grid_delegate as delegate

	def __init__(self, projectname='', **swallow):
		

		_widths = {'code': 160,
		           'comment': 155,
		           'created_at': 0,
		           'created_by_str': 0,
		           'due_date': 134,
		           'hack': 0,
		           'id': 30,
		           'projectname': 64,
		           'sg': 0,
		           'start_date': 124,
		           'status': 28,
		           'step': 70,
		           'technique': 0,
		           'thumbnail': 72,
		           'updated_at': 0,
		           'updated_by_str': 0,
		           'usernames': 75}
		
		
		_columns_config = [
			('hack',          '.',         'str',      False,   {'width':15, 'hidden':True, 'private':True}),
			task_cell.TaskThumbnailColumn(width=_widths['thumbnail']),
			('id',            '',          'id',       False,   {'hidden': 'jj' not in __file__}),

		    ('projectname',   'Project',   'str',      False  , {}),
		    task_cell.TaskStepColumn(width=_widths['step']),
		    task_cell.TaskCodeColumn(width=_widths['code']),
		    task_cell.TaskStatusColumn(width=_widths['status']),
		    task_cell.TaskUserColumn(width=_widths['usernames']),
			('technique',     '',          'str',      edit   , {'hidden': not IS_DEV}),
		    

			('start_date',    '',          'str',        edit ,
		            {'wordwrap': True, 
		             'cellClass':task_cell.TaskDateCell,
		             'cellDelegateClass': task_cell.IconTextDelegate}),
		    
			('due_date',      '',          'entitylist', edit  ,
		            {'wordwrap': True, 
		             'cellClass':task_cell.TaskDateCell,
		             'cellDelegateClass': task_cell.IconTextDelegate}),
		    
			('created_by_str','',          'entitylist', edit , {'wordwrap': True, 'hidden': not IS_DEV}),
			('created_at',    '',          'entitylist', edit , {'wordwrap': True, 'hidden': not IS_DEV}),
			('updated_by_str','',          'str',        False, {'wordwrap': True, 'hidden': True}),
			('updated_at',      '',        'str',        False, {'wordwrap': True, 'hidden': not IS_DEV}),
			('sg',            'Shotgun Id','int',        False, {'hidden': not IS_DEV}),
			('comment',       '',          'str',        edit , {'wordwrap': True})
		]
##		steps = config_tasks.get_steps('Asset', projectname)
##		#i = len(_columns_config)
##		# insert after, INDCEX
##		# find index of column after which we'll insert the task columns
##		[i for i,x in enumerate(_columns_config) \
##			 if isinstance(x, (list, tuple)) and x[0]=='tag_str'][0]

##		for y, step in enumerate(steps):
##			headerIcon = config_tasks.get_step_icon(step)
##			if headerIcon:
##				headerIcon = headerIcon.getQPixmap()
##			task_column = TaskSummaryColumn('task:'+step,
##			                         step.capitalize(),
##			                         editable = False,
##			                         width = 66,
##			                         step = step,
##			                         headerIcon = headerIcon)
##			_columns_config.insert(i+y, task_column)


##		tooltips = {}
		no_grouping = ['code', 'thumbnail','id','hack', 'path_thumbnail','path_thumbnail_source',]
		columns_width = {'code': 126,
		                 'comment': 196}
		columns_hide = {}

		self.columns = []
		columnconfig = []
		for entry in _columns_config:
			if isinstance(entry, (list,tuple)):
				code, name, datatype, editable, config = entry
				config = config or {}

				col = {
					'code':     code,
					'name':     code,
					'grouping': code not in  no_grouping,
					'nicename': name or self.get_nicename(code),
					'datatype': datatype,
					'editable': editable,
					'hidden':   config.get('hidden', False),
				    'width':    _widths.get(code, 50)
					#'tooltip':  config.get('tooltip', tooltips.get(code, ''))
				}
				if config:
					col.update(config)

				if code in columns_width:
					col['width'] = columns_width[code]

				self.columns.append(col)
			else:
				if not isinstance(entry, Column):
					raise TypeError(str(entry))
				self.columns.append(entry)
				#entry.width = _widths.get(code, 50)

		self.columns_by_name = dict([(c['name'], c) for c in self.columns])
		self.set_colors()
		self.set_tool_tip()
		1

	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])

	def set_colors(self):
		return
		# background colors
		named = self.columns_by_name
		for cn in 'cut_in cut_out audio audio_offset_frames audio_in audio_out'.split(' '):
			if cn in named:
				named[cn]['backgroundColor'] =  (
						             [(228, 228, 240), (36,42,51)],
						             # dark row > windows theme / maya theme
						             [(222, 222, 240), (31,37,44)])

		if 'edit_in' in named:
			for cn in ('edit_in', 'edit_out'):
				named[cn]['backgroundColor'] = (
					                     [(242, 227, 225), (36,50,38)],
					                     [(237, 219, 216), (33,45,32)])

		for cn in ('cut_duration', 'seconds'):
			named[cn]['backgroundColor'] = (
					                 [(228,242,225), (50,36,48)],
					                 [(219,237,216), (44,32,45)])

		colors = {
		    'layout': (84, 123, 100),
		    'block':  (76, 106, 73),
		    'anim':   (62, 98, 59),
		    'light':  (110, 80, 107),
		    'cleanup':(110, 80, 107),
		    'clean':(110, 80, 107),
		    'render': (110, 80, 107),
		    'vfx':    (53, 67, 95),
		    'fx':     (53, 67, 95),
		    'comp':   (81, 75, 107)
		}

		for c in self.columns:
			if c.get('step') in colors:
				color = colors[c['step']]
				c['backgroundColor'] =  ([color,color],[color,color])


		# ------------------------------------------------------------------------------

	def set_tool_tip(self):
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

		if 'scene' in self.columns_by_name:
			self.columns_by_name['scene']['tooltip'] = 'The Maya scene file that contains this shot'

