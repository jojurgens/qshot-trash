import sys
EDIT = True
import qshot.config as CONFIG
import qshot.config_tasks as config_tasks
from qshot.qgrid.columns import Column
import qshot.entities.qgrid as qgrid
from qshot.entities.task.page.task_cell import TaskSummaryColumn
from qshot.gui.datatypes.thumbnail import ThumbnailColumn


import qshot.icons2 as qicons
IS_DEV = False
class ColumnConfig(object):#import qshot.qgrid.grid_delegate as delegate

	def __init__(self, projectname='', gridConfig=None, **swallow):
		SOLAN = 'solan2' in projectname
		_columns_config = [
			('hack',          '.',         'str',  False,   {'width':15, 'hidden':True, 'private':True}),
			ThumbnailColumn(gridConfig=gridConfig),
			('id',            '',          'id',   False,   {'hidden': not IS_DEV}),

			('code',          'Name',      'str',  EDIT,   {'wordwrap': True,
		                                                    'delegate': 'shot'}),

			('old_name',     ['Old Name','Sec per Day'][projectname=='knutsen'],
		     'str',  True, {'visible': projectname=='solan2',
		                                                   'private': projectname!='solan2'}),

		    #('old_code',      'Old Name','str',    True   , {'private': projectname not in ('solan2','solan2_animatic2','knutsen')}),
			('title',         '',          'str',  EDIT,   {'wordwrap': True,
		                                                    'delegate': 'shot'}),

		#    qgrid.StatusColumn(gridConfig = gridConfig,
		#                       hidden = (not CONFIG.NEW_STYLE_STATUSES or projectname!='solan2'),
		#                       private= (not CONFIG.NEW_STYLE_STATUSES or projectname!='solan2')),

			('location',       '',         'str',      True   , {'wordwrap': True, }),
##		    ('int_ext',        'Int/Ext',  'str',      True   , {}),
		    ('time_of_day',    '',         'str',      True   , {}),
		    ('char_names',    ['Chars','Puppets'][projectname=='solan2'],
		                                   'str',      False  , {'hidden': 'solan2' not in projectname}),


##		    ('animatic_2',     'Anmtc 2',  'str',      True   , {'wordwrap': True,
##		                                                         'lineBreaks': True,
##		                                                         'showTooltip': True,
##				                                                 'hidden': not SOLAN}),
##
##		    ('animatic_3',     'Anmtc 3',  'str',      True   , {'wordwrap': True,
##		                                                         'lineBreaks': True,
##		                                                         'showTooltip': True,
##				                                                 'hidden': not SOLAN}),

	    	#('description',    '',         'str',      EDIT,  {'showTooltip': True}),

			('cut_duration',   'Frames',    'int',  False, {}),
			('seconds',        '',          'int',  False, {}),
			('movie_date',     '',          'int',  False, {'wordwrap': True,
		                                                    'hidden': 'solan2_animatic' not in projectname}),
			('asset_count',    '',          'int',  False, {'hidden': True}),
			('shot_count',     '',          'int',  False, {}),

			('description',   '',          'str',  EDIT,   {'wordwrap': True,
		                                                    'lineBreaks': True,
		                                                    'showTooltip': True}),

##			('path_root',      '',          'str',  True,  {'wordwrap': True,
##		                                                    'hidden': False}),
##			('screenplay',     '',          'str',  True,  {'hidden': False,
##		                                                    'showTooltip':True,
##		                                                    'lineBreaks': True}),
			#('path_thumbnail','',          'str',  False, {'wordwrap': True, 'hidden': not IS_DEV, 'private':True}),
			#('path_thumbnail_source','',   'str',  False, {'wordwrap': True, 'hidden': not IS_DEV, 'private':True}),
		]
		steps = config_tasks.get_steps('Sequence', projectname)
		#i = len(_columns_config)
		# insert after, INDCEX
		# find index of column after which we'll insert the task columns
		[i for i,x in enumerate(_columns_config) \
			 if isinstance(x, (list, tuple)) and x[0]=='description'][0]

		for y, step in enumerate(steps):
			headerIcon = config_tasks.get_step_icon(step)
			if headerIcon:
				headerIcon = headerIcon.getQPixmap()
			task_column = TaskSummaryColumn('task:'+step,
			                         step.capitalize(),
			                         editable = False,
			                         width = 66,
			                         step = step,
			                         hidden = step in ['Setup', 'Editorial', 'Render', 'Vfx', 'Comp'],
			                         headerIcon = headerIcon)
			_columns_config.insert(i+y, task_column)


		tooltips = {}
		no_grouping = ['code', 'thumbnail','id','hack','path_ref','path_thumbnail','path_thumbnail_source',]
		columns_width = {'code': 68,
		                 'comment': 50,
		                 'description': 206,
		                 'frames': 47,
		                 'hack': 0,
		                 'id': 31,
		                 'path_root': 165,
		                 'path_thumbnail': 50,
		                 'path_thumbnail_source': 50,
		                 'seconds': 50,
		                 'shots': 50,
		                 'tag_str': 96,
		                 'thumbnail': 90,
		                 'time_of_day': 36,
		                 'title': 112}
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

		self.columns_by_name = dict([(c['name'], c) for c in self.columns])
		#self.set_colors()
		#self.set_tool_tip()
		1

	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])

	#def set_colors(self, *x, **xx):
	#	pass