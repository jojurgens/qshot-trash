import qshot
import qshot.qgrid.columns as qgrid_columns
import qshot.icons2 as qicons
from qshot import loggers
from qshot.gui.columns.path_columns import PathColumn
import qshot.gui.columns.icon_columns as icon_columns
import qshot.gui.tooltips as tooltips


class ColumnConfig(qgrid_columns.ColumnConfig2):
	_insertCustomColumnsAfter = 'year'

	_log = loggers.getLogger(__name__ + '.ColumnConfig')
	def getColumnsData(self):
##		self._log.debug('')

		columns = [
			# code                name           type         editable  hidden   html   config
			('hack',              '  .',          'str',      False,  {'width':15, 'hidden':True, 'private':True}),
			('thumbnail',         '',             'thumbnail',False,  {'width':30}),
			('id',                'Database id',  'id',       False,  {'hidden': True}),
			('fm',                'Filemaker id', 'int',      True,   {'hidden': True}),

			ProjectTypeColumn(gridConfig=self.gridConfig), # project_type
			('client',            'Client',     'str',      True,   None),
			('agency',            '',            'str',      True,   None),
			('name',              'Name',        'str',      True,   None),
			('code',              'Code',        'str',      True,   {'hidden': True}),
			ProjectTechniqueColumn(gridConfig=self.gridConfig), # technique
			ProjectStatusColumn(gridConfig=self.gridConfig),    # status
			('year',              '',            'int',      True,   None),

			('pitch',             '',            'bool',     False, {'hidden': True, 'private':True}),

			('resolution',       '',            'str',       True,  {'hidden': False}),
			('fps',               '',           'int',       True,  {'hidden': False}),


		    ('properties',           '',        'str',      True,  {'wordwrap':True}),
			('description',       '',            'str',      True,  {'wordwrap':True,
		                                                             'lineBreaks': False}),
			##('start_date',        '',            'date',      False, {'hidden': True}),
			##('due_date',          'Deadline',    'date',      False, {'hidden': True}),
			PathColumn(code='path_root', nicename='ProjectDir', wordwrap=True),
			PathColumn(code='path_unc',  nicename='ProjectUnc', wordwrap=True),
			PathColumn(code='path_movie', nicename='Movie', wordwrap=True, hidden=True, columnGroup='Paths'),
			PathColumn(code='path_online', nicename='Online', wordwrap=True, hidden=True, columnGroup='Paths'),
			PathColumn(code='path_offline', nicename='Offline', wordwrap=True, hidden=True, columnGroup='Paths'),

			('path_root_exists',  '',            'bool',     False, {'hidden': True, 'columnGroup': 'Paths'}),
			('path_movie_exists', '',            'bool',     False, {'hidden': True, 'columnGroup': 'Paths'}),

		]
		return columns

	def getSettingsData(self):
		return {
		    'no_grouping': ['code', 'description', 'hack', 'id',
							'name', 'path_movie', 'path_online', 'path_root',
							'sg', 'tag_str', 'thumbnail', 'timetracker_id'],

		    'defaultColumnWidths':  {'code': 149, 'project_type': 98, 'pitch': 22,
		                 'count_task': 30,'technique': 72, 'updated_by_str': 50, 'project_id': 30,
		                 'start_date': 66, 'due_date': 64, 'created_by_str': 50, 'crew_production_manager': 100,
		                  'path_root_exists': 50, 'timetracker_id': 22, 'path_online': 150, 'name': 180, 'path_root': 108,
		                 'path_movie_exists': 50, 'crew_art_director': 81, 'vimeo': 50, 'hack': 0, 'updated_at': 64,
		                 'count_sequence': 30, 'year': 34, 'id': 27, 'agency': 80, 'client': 107, 'fps': 20, 'path_offline': 50,
		                 'thumbnail': 111, 'status': 68, 'path_thumbnail_source': 50, 'description': 150, 'hack2': 10, 'tag_str': 71,
		                 'resolution': 40, 'created_at': 65, 'youtube': 50, 'crew_director': 101, 'count_shot': 30, 'sg': 22, 'path_movie': 150},

		    'columns_hide': {},
		    'tooltips': {
		        'priority': 'Change severity:  0=same, 1=dialogue, 2=actions, 3=sets or larger',
		    }
		}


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
	    'listValues':         DBCONFIG.get('project_statuses'),
	    '_stupidOldConfigFrom2014': sb.STATUS2
	}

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
	    'listValues':         DBCONFIG.get('project_techniques'),
	    '_stupidOldConfigFrom2014': sb.TECHNIQUE2
	}


class ProjectTypeColumn(ProjectStatusColumn):
	_icon_class = qicons.ProjectTypeIcons
	_defaults = {
	    'datatype':          'list',
	    'code':              'project_type',
	    'name':              'project_type',
	    'nicename':          'Type',
	    'width':             98,
	    'cellDelegateClass': icon_columns.IconTextDelegate,
	    'listValues':        DBCONFIG.get('project_types'),
	    '_stupidOldConfigFrom2014': sb.TYPE2
	}
