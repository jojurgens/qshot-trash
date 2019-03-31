import sys
EDIT = True
import qshot.config as CONFIG
import qshot.config_tasks as config_tasks
from qshot.qgrid.columns import Column, ColumnConfig
import qshot.entities.qgrid as qgrid
from qshot.entities.task.page.task_summary import TaskSummaryColumn
from qshot.gui.datatypes.thumbnail import ThumbnailColumn
from qshot.gui.columns.entity_columns import PriorityDelegate
from  qshot.entities.task.page.task_columns import TaskNoteCountColumn


IS_DEV = False
class ColumnConfig(ColumnConfig):#import qshot.qgrid.grid_delegate as delegate

	def __init__(self, projectname='', gridConfig=None, **swallow):
		SM = projectname.startswith('solan') or projectname=='hakkebakke'
		KNUTSEN = projectname == 'knutsen'
		_columns_config = [
			('hack',          '.',         'str',  False,   {'width':15, 'hidden':True, 'private':True}),
			ThumbnailColumn(gridConfig=gridConfig),
			('id',            '',          'id',   False,   {'hidden': not IS_DEV}),

		    qgrid.StatusColumn(gridConfig = gridConfig),
			('code',          'Name',      'str',  EDIT,   {'wordwrap': False,
		                                                    #'delegate': 'shot',
		                                                    #'cellDelegateClass': entity_columns._SeqColorDelegate,
															}),

			('title',         '',          'str',  EDIT,   {'wordwrap': True,
		                                                    #'delegate': 'shot'
															}),

		    ('production_order','Priority',  'int',  True, {'cellDelegateClass': PriorityDelegate,
		                                                  'visible': not SM}),
			('sequence_type',   'Type',      'str',  True, {}),
			('cut_duration',   'Frames',    'int',  False, {}),
			('seconds',        '',          'int',  False, {}),
			('audio',          '',          'str',  True,  {'wordwrap': True, 'hidden': True}),
			('seq_grouping',   '',          'str',  True,  {'hidden': True}),

##			('asset_count',    '',          'int',  False, {'hidden': True}),
			('shot_count',     '',          'int',  False, {}),
		    TaskNoteCountColumn(gridConfig=gridConfig),

			('location',       '',         'str',      True   , {'wordwrap': True, 'hidden': KNUTSEN}),
##		    ('int_ext',        'Int/Ext',  'str',      True   , {}),
		    ('time_of_day',    '',         'str',      True   , {'hidden': KNUTSEN}),
		    ('char_names',    ['Chars','Puppets'][SM],
		                                   'str',      False  , {'hidden': 'solan2' not in projectname}),

			('description',   '',          'str',  EDIT,   {'wordwrap': True,
		                                                    'lineBreaks': True,
		                                                    'showTooltip': True}),
			#('color1',          '',      'str',  False,   {'cellDelegateClass': entity_columns._SeqColorDelegate,}),
			#('color2',          '',      'str',  False,   {'cellDelegateClass': entity_columns._SeqColorDelegate_BoldAgainstWhite,}),

##			('path_root',      '',          'str',  True,  {'wordwrap': True,
##		                                                    'hidden': False}),
		]
		steps = config_tasks.get_steps('Sequence', projectname)
		#i = len(_columns_config)
		# insert after, INDCEX
		# find index of column after which we'll insert the task columns
		i = [i for i,x in enumerate(_columns_config) \
		    if isinstance(x, (list, tuple)) and x[0]=='location'][0]

		for y, step in enumerate(steps):
			headerIcon = config_tasks.get_step_icon(step)
			if headerIcon:
				headerIcon = headerIcon.getQPixmap()
			task_column = TaskSummaryColumn('task:'+step,
			                         step.capitalize(),
			                         editable = False,
			                         width = [66,30][SM],
			                         step = step,
			                         hidden = step in ['Setup', 'Editorial', 'Render', 'Vfx', 'Comp'],
			                         headerIcon = headerIcon)
			_columns_config.insert(i+y, task_column)

		tooltips = {}
		no_grouping = ['code', 'thumbnail','id','hack','path_ref','path_thumbnail','path_thumbnail_source',]
		columns_width = {' ': 0,
		                 'asset_count': 50,
		                 'char_names': 228,
		                 'code': 68,
		                 'cut_duration': 48,
		                 'description': 222,
		                 'hack': 0,
		                 'id': 31,
		                 'location': 123,
		                 'old_name': 50,
		                 'seconds': 36,
		                 'shot_count': 49,
		                 'task:cleanup': 27,
		                 'task:comp': 27,
		                 'task:shoot': 27,
		                 'task:vfx': 27,
		                 'thumbnail': 50,
		                 'time_of_day': 75,
		                 'title': 173}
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
					'tooltip':  config.get('tooltip', tooltips.get(code, ''))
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

		self._add_auditing_columns()
		self.columns_by_name = dict([(c['name'], c) for c in self.columns])

	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])