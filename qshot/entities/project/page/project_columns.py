
from qshot.qgrid.columns import Column
from qshot.loggers import register_logger
from qshot.gui.datatypes.thumbnail import ThumbnailColumn
from qshot.gui.datatypes.project import ProjectTypeColumn, ProjectTechniqueColumn, \
     ProjectStatusColumn, ProjectFileSizeCell, ProjectFileCountCell

_LOGNAME = 'qshot.entities.project.page.project_page'


IS_DEV = False

class ColumnConfig(object):#import qshot.qgrid.grid_delegate as delegate
	__debug = register_logger(_LOGNAME + '.ColumnConfig').debug
	def __init__(self, projectname='', gridConfig=None, **swallow):
		self.__debug('')
		_columns_config = [
			# code                name           type         editable  hidden   html   config
			('hack',              '  .',           'str',    False, {'width':15, 'hidden':True, 'private':True}),
			ThumbnailColumn(gridConfig=gridConfig, width=30),
			('id',                'Database id',  'id',      False,  {'hidden': not IS_DEV}),
			('sg',                'Shotgun id',   'int',     False,  {'hidden': not IS_DEV, 'private':not IS_DEV}),
			('project_id',        'Project id',   'int',     True,   None),

			ProjectTypeColumn(gridConfig=gridConfig), # project_type
			('client',            'Product',     'str',      True,   None),
			('agency',            '',            'str',      True,   None),
			('name',              'Name',        'str',      True,   None),
			('code',              'Code',        'str',      True,   None),
			ProjectTechniqueColumn(gridConfig=gridConfig), # technique
			ProjectStatusColumn(gridConfig=gridConfig),    # status
			('year',              '',            'str',      True,   None),

			('pitch',             '',            'bool',     False, {'hidden': True, 'private':not IS_DEV}),

			#('resolution',       '',            'str',      True,  {'hidden': not IS_DEV}),
			('fps',               '',            'int',      True,  {'hidden': True}),


			('tag_str',           'Tags',        'str',      True,  {'wordwrap':True}),
			('description',       '',            'str',      True,  {'wordwrap':True,
		                                                             'lineBreaks': False}),


			('crew_director',     'Director',      'str',    True,  {'hidden': True, 'columnGroup': 'Crew'}),
			('crew_producer',     'Producer',      'str',    True,  {'hidden': True, 'columnGroup': 'Crew'}),
			('crew_production_manager','Prod Mngr','str',    True,  {'hidden': True, 'columnGroup': 'Crew'}),
			('crew_art_director', 'Art Director',  'str',    True,  {'hidden': True, 'columnGroup': 'Crew'}),
			('credits',           'Art Director',  'str',    True,  {'hidden': True,
		                                                             'lineBreaks': True,
		                                                             'columnGroup': 'Crew'}),

			('start_date',        '',            'str',      False, {'hidden': True}),
			('due_date',          'Deadline',    'str',      False, {'hidden': True}),

		    ('created_by_str',    'Created by',  'str',      False, {'hidden': True, 'auditing':True, 'columnGroup': 'Auditing'}),
			('created_at',        'Created on',  'str',      False, {'hidden': True, 'auditing':True, 'columnGroup': 'Auditing'}),
			('updated_by_str',    'Updated by',  'str',      False, {'hidden': True, 'auditing':True, 'columnGroup': 'Auditing'}),
			('updated_at',        'Updated on',  'str',      False, {'hidden': True, 'auditing':True, 'columnGroup': 'Auditing'}),

			('youtube',           '',            'str',      True,  {'hidden': True}),
			('vimeo',             '',            'str',      True,  {'hidden': True}),

		    ('size',              'File Size',   'int',      True,  {'columnGroup': 'Files',
		                                                             'cellClass': ProjectFileSizeCell}),

		    ('file_count',        'File Count',  'int',      True,  {'columnGroup': 'Files',
		                                                             'cellClass': ProjectFileCountCell}),
		    ('path_root',         '',            'str',      True,  {'wordwrap':True, 'columnGroup': 'Files'}),
			('path_movie',        '',            'str',      True,  {'wordwrap':True, 'hidden': True, 'columnGroup': 'Files'}),
			('path_online',       '',            'str',      True,  {'wordwrap':True, 'hidden': True, 'columnGroup': 'Files'}),
			('path_offline',      '',            'str',      True,  {'wordwrap':True, 'hidden': True, 'columnGroup': 'Files'}),
			('path_root_exists',  '',            'bool',     False, {'hidden': True, 'columnGroup': 'Files'}),
			('path_movie_exists', '',            'bool',     False, {'hidden': True, 'columnGroup': 'Files'}),
			('path_online_exists','',            'bool',     False, {'hidden': True, 'columnGroup': 'Files'}),
			('path_offline_exists','',           'bool',     False, {'hidden': True, 'columnGroup': 'Files'}),
			#('_thumbnail_source_exists','',   'bool',     False,    {'hidden': True, 'private':not IS_DEV}),


			('online_verified','',            'bool',    True,     {'hidden': True, 'columnGroup': 'Files'}),
			('count_sequence', 'Sequence Count','int',   False,    {'hidden':True, 'width': 30}),
			('count_shot',     'Shot Count', 'int',      False,    {'hidden':True, 'width': 30}),
			('count_task',     'Task Count', 'int',      False,    {'width': 30}),
			#('count_user',     'User Count', 'int',      False,    {'hidden':True, 'width': 30}),
			('path_thumbnail_source', 'Thumbnail Source', 'str', False, {'hidden': True, 'private':not IS_DEV, }),

			('hack2',          '  .',           'str',      False,   {'width':1})
		]

		columns_width = {'agency': 80,
				         'client': 107,
				         'code': 149,
				         'count_sequence': 30,
				         'count_shot': 30,
				         'count_task': 30,
				         'created_at': 65,
				         'created_by_str': 50,
				         'crew_art_director': 81,
				         'crew_director': 101,
				         'crew_production_manager': 100,
				         'description': 150,
				         'due_date': 64,
				         'fps': 20,
				         'hack': 0,
				         'hack2': 10,
				         'id': 27,
				         'name': 180,
				         'online_verified': 50,
				         'path_movie': 150,
				         'path_movie_exists': 50,
				         'path_offline': 50,
				         'path_offline_exists': 50,
				         'path_online': 150,
				         'path_online_exists': 50,
				         'path_root': 108,
				         'path_root_exists': 50,
				         'path_thumbnail_source': 50,
				         'pitch': 22,
				         'project_id': 30,
				         'project_type': 98,
				         'resolution': 40,
				         'sg': 22,
				         'start_date': 66,
				         'status': 68,
				         'tag_str': 71,
				         'technique': 72,
				         'thumbnail': 111,
				         'timetracker_id': 22,
				         'updated_at': 64,
				         'updated_by_str': 50,
				         'vimeo': 50,
				         'year': 34,
				         'youtube': 50}

		no_grouping = {'code': 80,
				       'description': 150,
				       'hack': 0,
				       'id': 27,
				       'name': 180,
				       'path_movie': 150,
				       'path_online': 150,
				       'path_root': 200,
				       'project_id': 30,
				       'sg': 50,
				       'tag_str': 71,
				       'thumbnail': 111,
				       'timetracker_id': 50}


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
				if entry.code in columns_width:
					entry.width = columns_width[entry.code]
				self.columns.append(entry)

		self.columns_by_name = dict([(c['name'], c) for c in self.columns])
		#self.set_colors()
		#self.set_tool_tip()
		1
	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])

##		self.columns = []
##		columnconfig = []
##		#steps = config_tasks.get_steps('Shot', projectname)
##		i = [i for i,x in enumerate(_columns_config) \
##			 if isinstance(x, (list, tuple)) and x[0]=='scene'][0]
##		for y, step in enumerate(steps):
##			task_column = TaskSummaryColumn('task:'+step,
##			                         step.capitalize(),
##			                         editable = False,
##			                         width = 66,
##			                         step = step,
##			                         hidden = step in ('block','layout'),
##			                         headerIcon = config_tasks.get_step_icon(step).getQPixmap())
##			_columns_config.insert(i+y, task_column)
##
####		for code, name, datatype, editable, config in _columns_config:
####				col = {
####					'code':     code,
####					'name':     code,
####					'nicename': name or ' '.join([x.capitalize() for x in name.split('_')]),
####				    'width':    _columnWidths.get(code, 50),
####					'datatype': datatype,
####					'editable': editable
####				}
####				if config:
####					col.update(config)
####				self.columns.append(Column(**col))
##
##		self.columns_by_name = dict([(c['name'], c) for c in self.columns])