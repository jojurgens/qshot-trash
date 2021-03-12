import qshot
import qshot.qgrid2.columns as qgrid_columns
import qshot.icons2 as qicons
from qshot.loggers2 import getLogger
from qshot.gui.columns.path_columns import PathColumn
import qshot.gui.columns.icon_columns as icon_columns
import qshot.gui.tooltips as tooltips
_LOGNAME = 'qshot.entities.project.page.project_page'


class ColumnConfig(qgrid_columns.ColumnConfig):
	__debug = getLogger(_LOGNAME + '.ColumnConfig').debug
	def __init__(self, project, gridConfig):
		self.__debug('')

		_columns_config = [
			# code                name           type         editable  hidden   html   config
			('hack',              '  .',          'str',      False, {'width':15, 'hidden':True, 'private':True}),
			('thumbnail',         '',             'thumbnail',False,  {'width':30}),
			('id',                'Database id',  'id',       False,  {'hidden': True}),

			ProjectTypeColumn(gridConfig=gridConfig), # project_type
			('client',            'Client',     'str',      True,   None),
			('agency',            '',            'str',      True,   None),
			('name',              'Name',        'str',      True,   None),
			('code',              'Code',        'str',      True,   {'hidden': True}),
			ProjectTechniqueColumn(gridConfig=gridConfig), # technique
			ProjectStatusColumn(gridConfig=gridConfig),    # status
			('year',              '',            'int',      True,   None),

			('pitch',             '',            'bool',     False, {'hidden': True, 'private':True}),

			('resolution',       '',            'str',       True,  {'hidden': False}),
			('fps',               '',           'int',       True,  {'hidden': False}),


		    #('tag_str',           'Tags',        'str',      True,  {'wordwrap':True}),
		    ('properties',           '',        'str',      True,  {'wordwrap':True}),
		    #tagEditor.Column('tag_str', nicename='Tags'),
		    #tagEditor.Column('properties', nicename='Properties'),

			('description',       '',            'str',      True,  {'wordwrap':True,
		                                                             'lineBreaks': False}),


			##('crew_director',     'Director',      'str',    True,  {'hidden': True, 'columnGroup': 'Crew'}),
			##('crew_producer',     'Producer',      'str',    True,  {'hidden': True, 'columnGroup': 'Crew'}),
			##('crew_production_manager','Prod Mngr','str',    True,  {'hidden': True, 'columnGroup': 'Crew'}),
			##('crew_art_director', 'Art Director',  'str',    True,  {'hidden': True, 'columnGroup': 'Crew'}),
			##('credits',           'Art Director',  'str',    True,  {'hidden': True,
		    ##                                                         'lineBreaks': True,
		    ##                                                         'columnGroup': 'Crew'}),
            ##
			##('start_date',        '',            'date',      False, {'hidden': True}),
			##('due_date',          'Deadline',    'date',      False, {'hidden': True}),

			##('youtube',           '',            'str',      True,  {'hidden': True}),
			##('vimeo',             '',            'str',      True,  {'hidden': True}),

		    ##('size',              'File Size',   'int',      True,  {'columnGroup': 'Files',
		    ##                                                         'cellClass': ProjectFileSizeCell}),
            ##
		    ##('file_count',        'File Count',  'int',      True,  {'columnGroup': 'Files',
		    ##                                                         'cellClass': ProjectFileCountCell}),
		    ##('tape',              '',            'str',      True,  {'columnGroup': 'Files'}),
		    #('path_root',         'ProjectDir',  'str',      True,  {'wordwrap':True, 'columnGroup': 'Files'}),
		    #('path_unc',          'ProjectUNC',  'str',      True,  {'wordwrap':True, 'columnGroup': 'Files'}),
			PathColumn(code='path_root', nicename='ProjectDir', wordwrap=True),
			PathColumn(code='path_unc',  nicename='ProjectUnc', wordwrap=True),
			PathColumn(code='path_movie', nicename='Movie', wordwrap=True, hidden=True, columnGroup='Paths'),
			PathColumn(code='path_online', nicename='Online', wordwrap=True, hidden=True, columnGroup='Paths'),
			PathColumn(code='path_offline', nicename='Offline', wordwrap=True, hidden=True, columnGroup='Paths'),

			##('path_archive',       '',            'str',      True,  {'wordwrap':True, 'hidden': True, 'columnGroup': 'Files'}),
			##('path_tape',          '',            'str',      True,  {'wordwrap':True, 'hidden': True, 'columnGroup': 'Files'}),

			('path_root_exists',  '',            'bool',     False, {'hidden': True, 'columnGroup': 'Paths'}),
			('path_movie_exists', '',            'bool',     False, {'hidden': True, 'columnGroup': 'Paths'}),


			('maya_version',      '',            'bool',     False, {'hidden': True}),
			('path_movie_exists', '',            'bool',     False, {'hidden': True, 'columnGroup': 'Files'}),
			##('path_online_exists','',            'bool',     False, {'hidden': True, 'columnGroup': 'Files'}),
			##('path_offline_exists','',           'bool',     False, {'hidden': True, 'columnGroup': 'Files'}),
			#('_thumbnail_source_exists','',   'bool',     False,    {'hidden': True, 'private':not IS_DEV}),


			##('online_verified','',               'bool',     True,     {'hidden': True, 'columnGroup': 'Files'}),
			##('count_sequence', 'Sequence Count', 'int',      False,    {'hidden':True, 'width': 30}),
			##('count_shot',     'Shot Count',     'int',      False,    {'hidden':True, 'width': 30}),
			##('count_task',     'Task Count',     'int',      False,    {'width': 30}),
			#('count_user',     'User Count', 'int',      False,    {'hidden':True, 'width': 30}),

			('hack2',          ' ',           'str',      False,   {'width':1})
		]

		columns_width = {'code': 149, 'path_offline_exists': 50, 'project_type': 98, 'pitch': 22,
		                 'count_task': 30, 'path_online_exists': 50, 'technique': 72, 'updated_by_str': 50, 'project_id': 30,
		                 'start_date': 66, 'online_verified': 50, 'due_date': 64, 'created_by_str': 50, 'crew_production_manager': 100,
		                  'path_root_exists': 50, 'timetracker_id': 22, 'path_online': 150, 'name': 180, 'path_root': 108,
		                 'path_movie_exists': 50, 'crew_art_director': 81, 'vimeo': 50, 'hack': 0, 'updated_at': 64,
		                 'count_sequence': 30, 'year': 34, 'id': 27, 'agency': 80, 'client': 107, 'fps': 20, 'path_offline': 50,
		                 'thumbnail': 111, 'status': 68, 'path_thumbnail_source': 50, 'description': 150, 'hack2': 10, 'tag_str': 71,
		                 'resolution': 40, 'created_at': 65, 'youtube': 50, 'crew_director': 101, 'count_shot': 30, 'sg': 22, 'path_movie': 150}


		no_grouping = ['code', 'description', 'hack', 'id',
				       'name', 'path_movie', 'path_online', 'path_root',
		               'sg', 'tag_str', 'thumbnail', 'timetracker_id']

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
					'headerToolTip':  getattr(tooltips.ProjectColumns, code, '')
				}
				if config:
					col.update(config)

				if code in columns_width:
					col['width'] = columns_width[code]

				self.columns.append(col)
			else:
				if not isinstance(entry, qgrid_columns.Column):
					raise TypeError(str(entry))
				if entry.code in columns_width:
					entry.width = columns_width[entry.code]
				self.columns.append(entry)

		self.columns_by_name = dict([(c['name'], c) for c in self.columns])
		self._add_auditing_columns()


import qshot.api.config as api_config
DBCONFIG = api_config.Config2()
import qshot.entities.project.page.project_sidebar as sb # obviously we will move config when we can be bothered

class ProjectStatusColumn(qgrid_columns.Column):
	_icons = {}
	_defaults = {
	    'datatype':          'str',
	    'code':              'status',
	    'name':              'status',
	    'nicename':          'Status',
	    'width':              69, # todo: why not work when setting in columns config
	    'cellDelegateClass':  icon_columns.IconTextDelegate,
	    '_stupidOldConfigFrom2014': sb.STATUS2
	}
	try:
		_defaults['listValues'] = DBCONFIG.get('project_statuses')
	except KeyError:
		# Possily blank database
		_defaults['listValues'] = [x[0] for x in sb.STATUS]

	def getIcon(self, key, path):
		if key not in self._icons:
			if isinstance(path, qicons.Icon):
				self._icons[key] = path.QPixmap
			else:
				self._icons[key] = qicons.Icon(path).QPixmap
		return self._icons[key]

	def dataSetter(self, item, rowObject, colConfig, rowData):
		if not rowData[self.code]:
			return self._empty._shared_state

		gegg = self._stupidOldConfigFrom2014.get(rowData[self.code])
		if gegg:
			data = {
				'value': gegg,
				'edit': gegg['code'],
				'display': gegg['name'],
				'sort': gegg['weight'],
				'pixmap': self.getIcon(gegg['code'], gegg['icon'])
			}
		else:
			gagg = rowData[self.code]
			data = {'value': gagg, 'edit': gagg, 'display': gagg,
			        'sort': 666, 'pixmap': None}
		return data


class ProjectTechniqueColumn(ProjectStatusColumn):
	_defaults = {
	    'datatype':          'str',
	    'code':              'technique',
	    'name':              'technique',
	    'nicename':          'Technique',
	    'width':              69, # todo: why not work when setting in columns config
	    'cellDelegateClass':  icon_columns.IconTextDelegate,
	    '_stupidOldConfigFrom2014': sb.TECHNIQUE2
	}
	try:
		_defaults['listValues'] = DBCONFIG.get('project_techniques')
	except KeyError:
		# Possily blank database
		_defaults['listValues'] = [x[0] for x in sb.TECHNIQUE]


class ProjectTypeColumn(ProjectStatusColumn):
	_icon_class = qicons.ProjectTypeIcons
	_defaults = {
	    'datatype':          'list',
	    'code':              'project_type',
	    'name':              'project_type',
	    'nicename':          'Type',
	    'width':             98,
	    'cellDelegateClass': icon_columns.IconTextDelegate,
	    '_stupidOldConfigFrom2014': sb.TYPE2
	}
	try:
		_defaults['listValues'] = DBCONFIG.get('project_statuses')
	except KeyError:
		# Possily blank database
		_defaults['listValues'] = [x[0] for x in sb.TYPE]
