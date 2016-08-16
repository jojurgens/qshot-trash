import sys
EDIT = True
import qshot
import qshot.config as CONFIG
import qshot.config_tasks as config_tasks
import qshot.entities.qgrid_entities as qgrid_entities
import qshot.entities.task.page.task_summary as task_summary
from qshot.gui.datatypes.thumbnail import ThumbnailColumn
if qshot.QGRID1:
	import qshot.qgrid.columns as qgrid_columns
else:
	import qshot.qgrid2.columns as qgrid_columns


import qshot.icons2 as qicons
class ColumnConfig(qgrid_columns.ColumnConfig2):
	_insert_tasks_after_column = 'location'

	def getColumnsData(self):
		projectname, gridConfig = self.projectname, self.gridConfig
		SOLAN = 'solan2' in projectname
		KNUTSEN = projectname == 'knutsen'
		columns = [
			('hack',          '.',         'str',  False,   {'width':15, 'hidden':True, 'private':True}),
			ThumbnailColumn(gridConfig=gridConfig),
			('id',            '',          'id',   False,   {'hidden': True}),
		    qgrid_entities.StatusColumn(width=20, gridConfig = gridConfig),

			('code',          'Name',      'str',  EDIT,   {'wordwrap': True,
		                                                    'delegate': 'shot'}),

			('old_name',     ['Old Name','Sec per Day'][projectname=='knutsen'],
		     'str',  True, {'visible': projectname=='solan2',
		                     'private': projectname not in ('solan2','knutsen')}),

		    #('old_code',      'Old Name','str',    True   , {'private': projectname not in ('solan2','solan2_animatic2','knutsen')}),
			('title',         '',          'str',  EDIT,   {'wordwrap': True,
		                                                    'delegate': 'shot'}),

		    qgrid_entities.CurrentStepColumn(width=100, gridConfig=gridConfig),

			('cut_duration',   'Frames',    'int',  False, {}),
			('seconds',        '',          'int',  False, {}),
			('audio',          '',          'str',  True,  {'wordwrap': True, 'hidden': True}),
			('seq_grouping',   '',          'str',  True,  {'hidden': True}),

##			('movie_date',     '',          'int',  False, {'wordwrap': True,
##		                                                    'hidden': 'solan2_animatic' not in projectname}),
##			('asset_count',    '',          'int',  False, {'hidden': True}),
			('shot_count',     '',          'int',  False, {}),

			('location',       '',         'str',      True   , {'wordwrap': True, 'hidden': KNUTSEN}),
##		    ('int_ext',        'Int/Ext',  'str',      True   , {}),
		    ('time_of_day',    '',         'str',      True   , {'hidden': KNUTSEN}),
		    ('water',          '',         'str',      True   , {'hidden': 'elias' not in projectname,
		                                                         'private':'elias' not in projectname,}),
		    ('mood',           '',         'str',      True   , {'hidden': 'elias' not in projectname}),
		    ('char_names',    ['Chars','Puppets'][projectname=='solan2'],
		                                   'str',      False  , {'hidden': 'solan2' not in projectname}),

			('description',   '',          'str',  EDIT,   {'wordwrap': True,
		                                                    'lineBreaks': True,
		                                                    'showTooltip': True}),

##			('path_root',      '',          'str',  True,  {'wordwrap': True,
##		                                                    'hidden': False}),
		]
		return columns

	def getSettingsData(self):
		settings = {
		    'defaultColumnWidths': {' ': 0,
		                            'asset_count': 50,
		                            'char_names': 228,
		                            'code': 68,
		                            'cut_duration': 48,
		                            'description': 222,
		                            'hack': 0,
		                            'id': 31,
		                            'location': 123,
		                            'movie_date': 71,
		                            'old_name': 50,
		                            'seconds': 36,
		                            'shot_count': 49,
		                            'status': 80,
		                            'task:cleanup': 27,
		                            'task:comp': 27,
		                            'task:shoot': 27,
		                            'task:vfx': 27,
		                            'thumbnail': 50,
		                            'time_of_day': 75,
		                            'title': 173}
		    }
		return settings

	def insert_task_columns(self, insert_after): # move to super- same as shotcols
		steps = config_tasks.get_steps('Sequence', self.projectname)
		#i = len(_columns_config)
		# insert after, INDCEX
		# find index of column after which we'll insert the task columns
		i = [i for i,x in enumerate(self._columns_config) \
		    if isinstance(x, (list, tuple)) and x[0]=='location'][0]

		for y, step in enumerate(steps):
			headerIcon = config_tasks.get_step_icon(step)
			#if headerIcon:
			#	headerIcon = headerIcon.getQPixmap()
			task_column = task_summary.TaskSummaryColumn(step,
			                                            hidden = step in ['Setup', 'Editorial', 'Render', 'Vfx', 'Comp'],
			                                            #headerIcon = headerIcon.QPixmap,
			                                            width = 66,
			                                            editable = False)
			self._columns_config.insert(i+y, task_column)

	def fistfuck(self):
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
		                 'movie_date': 71,
		                 'old_name': 50,
		                 'seconds': 36,
		                 'shot_count': 49,
		                 'status': 80,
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
				if not isinstance(entry, qgrid_columns.Column):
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