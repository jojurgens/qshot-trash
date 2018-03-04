import sys
import qshot
import qshot.config as CONFIG
import qshot.config_tasks as config_tasks
import qshot.gui.columns.icon_columns as icon_columns
import qshot.gui.columns.current_step as current_step
import qshot.gui.columns.entity_columns as entity_columns
import qshot.entities.task.page.task_summary as task_summary
import qshot.gui.columns.status

if qshot.QGRID1:
	import qshot.qgrid.columns as qgrid_columns
else:
	import qshot.qgrid2.columns as qgrid_columns


import qshot.icons2 as qicons
DEV = qshot.USERNAME=='jo'

class ColumnConfig(qgrid_columns.ColumnConfig2):
	_insert_tasks_after_column = 'location'

	def getColumnsData(self):
		projectname, gridConfig = self.projectname, self.gridConfig
		SM = projectname.startswith('solan') or projectname=='hakkebakke'
		KNUTSEN = projectname == 'knutsen'
		columns = [
			('hack',          '.',         'str',  False,   {'width':15, 'hidden':True, 'private':True}),
			('thumbnail',     '',   'filmstrip',   False,   {'hidden': True}),
			('id',            '',          'id',   False,   {'hidden': True}),
		    qshot.gui.columns.status.StatusColumn(width=20, gridConfig = gridConfig),

			('code',          'Name',      'str',  True,   {'wordwrap': False}),

			('title',         '',          'str',  True,   {}),

		    current_step.CurrentStepColumn(width=100, gridConfig=gridConfig),

			('production_order','Order',   'int',  True, {'cellDelegateClass': entity_columns.PriorityDelegate,
		                                                  'visible': not SM}),
			('cut_duration',   'Frames',    'int',  DEV, {}),
			('seconds',        '',          'int',  DEV, {}),
			('audio',          '',          'str',  True,  {'wordwrap': True, 'hidden': True}),
			('seq_grouping',   '',          'str',  True,  {'hidden': True}),

##			('asset_count',    '',          'int',  False, {'hidden': True}),
			('shot_count',     '',          'int',  DEV, {}),

			('location',       '',         'str',      True   , {'wordwrap': True, 'hidden': KNUTSEN}),
##		    ('int_ext',        'Int/Ext',  'str',      True   , {}),
		    ('time_of_day',    '',         'str',      True   , {'hidden': KNUTSEN}),
		    ('char_names',    ['Chars','Puppets'][SM],
		                                   'str',      False  , {'hidden': 'solan2' not in projectname}),

			('description',   '',          'str',  True,   {'wordwrap': True,
		                                                    'lineBreaks': True,
		                                                    'showCellTooltip': True}),
			#('color1',          '',      'str',  False,   {'cellDelegateClass': entity_columns._SeqColorDelegate,}),
			#('color2',          '',      'str',  False,   {'cellDelegateClass': entity_columns._SeqColorDelegate_BoldAgainstWhite,}),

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


		self._add_auditing_columns()
		self.columns_by_name = dict([(c['name'], c) for c in self.columns])
		#self.set_colors()
		#self.set_tool_tip()
		1

	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])

	#def set_colors(self, *x, **xx):
	#	pass
