import qshot
from qshot import qgrid
import qshot.icons2 as qicons
from qshot import loggers
from qshot.qt import QtCore, QtGui, color
from qshot.gui.columns.path_columns import PathColumn
import qshot.gui.columns.icon_columns as icon_columns
import qshot.gui.widgets.tagEditor as tagEditor
from qshot.gui.widgets import value_widgets
import qshot.api.config as api_config
##DBCONFIG = api_config.Config2()
import qshot.config.projects as projconfig
##import qshot.entities.project.page.project_sidebar as sb # obviously we will move config when we can be bothered


class ColumnConfig(qgrid.columns.ColumnConfig2):
	_insertCustomColumnsAfter = 'year'

	_log = loggers.getLogger(__name__ + '.ColumnConfig')
	def getColumnsData(self):
##		self._log.debug('')
		cellValueMenu = {
		    'alwaysVisible': True,
			'cellContextMenu': value_widgets.CellValueMenu,
			'cellContextMenuArgs': {
				'showAddAction': False
			}
		}
		columns = [
		    # code                name            type         editable  config
		    ('hack',              '  .',          'str',       False,    {'width':15, 'hidden':True, 'private':True}),
		    ('thumbnail',         '',             'thumbnail', False,    {'width':30}),
		    ('id',                'Database id',  'id',        False,    {'columnGroup': 'Auditing', 'hidden': True}),
		    ('fm',                'Filemaker id', 'int',       True,     {'columnGroup': 'Auditing', 'hidden': True}),
		    ('tb',                '24/7 id',      'int',       True,     {'columnGroup': 'Auditing', 'hidden': True}),
		    #('retired',           '',             'bool',      True,     {'hidden': True, 'private': False}),

		    ProjectTypeColumn(gridConfig=self.gridConfig),
		    ('brand',            '',               'str',      True,     cellValueMenu),
		    #('campaign',          'Campaign (old)','str',      True,     {'hidden': True, 'private': True}),
		    #('client',            'Client (old)',  'str',      True,     {'hidden': True, 'private': True}),
		    ('agency',            '',              'str',      True,     cellValueMenu),
		    ('name',              'Name',          'str',      True,     {'textColor': color.Color2('lightblue')}),
		    ('code',              'Code',          'str',      True,     {'alwaysVisible': True}),
		    ProjectTechniqueColumn(gridConfig=self.gridConfig),
		    ProjectStatusColumn(gridConfig=self.gridConfig),
		    ('year',              '',              'int',      True,     None),

		    ('pitch',             '',              'bool',     True,     {'hidden': True}),
		    ('qshot',             '',              'bool',     True,     {'hidden': True}),
		    ('department',        '',              'int',      False,     {'hidden': True,
		                                                                   'dataSetter': departmentDataSetter,
		                                                                   'cellContextMenu': departmentMenuFactory,
																		   'alwaysVisible': True,
																		   'showMenuOnDoubleClick': True,}),

		    ('resolution',        '',              'str',      True,     cellValueMenu),
		    ('fps',               '',              'int',      True,     {'hidden': False}),


		    ('properties',        '',              'str',      True,     {'wordwrap':True}),
		    ('description',       '',              'str',      True,     {'wordwrap':True,
		                                                                  'lineBreaks': False}),
		    tagEditor.TagColumn1(code='tag_str'),
		    ('start_date',        '',              'date',     False,    {'hidden': True}),
		    ('due_date',          '',              'date',     False,    {'hidden': True}),
		    ('path_template',     '',              'float',    True,     {'hidden': True, 'columnGroup': 'Paths'}),
		    ('storage_tb',        '',              'float',    True,     {'hidden': True}),
		    ('ik_cost',           '',              'int',      True,     {'hidden': True}),

		    PathColumn(code='path_root',  nicename='ProjectDir', wordwrap=True),
		    PathColumn(code='path_unc',   nicename='ProjectUnc', wordwrap=True),
		    PathColumn(code='path_movie', nicename='Movie',      wordwrap=True, hidden=True, columnGroup='Paths'),
		    #PathColumn(code='path_online', nicename='Online', wordwrap=True, hidden=True, columnGroup='Paths'),
		    #PathColumn(code='path_offline', nicename='Offline', wordwrap=True, hidden=True, columnGroup='Paths'),

		    ('path_root_exists',  '',            'bool',     False, {'hidden': True, 'private': True, 'columnGroup': 'Paths'}),
		    ('path_movie_exists', '',            'bool',     False, {'hidden': True, 'private': True, 'columnGroup': 'Paths'}),
		    ('url',               '',            'url',      True,  {}),

		]
		return columns

	def getSettingsData(self):
		return {
		    'no_grouping': ['description', 'hack', 'id',
		                    'path_movie', 'path_online', 'path_root',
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


##	def addContextMenus(self):
##		from qshot.gui.widgets.value_widgets import CellValueMenu
##		contextmenus = {
##			' ':      CellValueMenu,
##		}
##
##		for code, col in columns_by_name.items():
##			if not columns_by_name[code].get('cellContextMenu')\
##			   and contextmenus.get(code):
##				columns_by_name[code]['cellContextMenu'] = contextmenus[code]
##				columns_by_name[code]['showMenuOnDoubleClick'] = True
##
##		if self.gridConfig.get('thisIsGoddamnFormGrid'):
##			for c in self.columns:
##				c['hidden'] = c['code'] not in GRID_VISIBLE_COLUMNS



class ProjectStatusColumn(qgrid.columns.Column):
	_icons = {}
	_defaults = {
	    'datatype':              'str',
	        'code':              'status',
	            'width':              69,
	            'cellDelegateClass':  icon_columns.IconTextDelegate,
	            'listValues':         projconfig.project_statuses(as_dict=True),
	            'cellContextMenu':    value_widgets.SimpleCellValueMenu,
	            'cellContextMenuArgs': {
	                'addNew': False,
	                'addNewLabel': 'Add new type...',
	                    'values':  projconfig.project_statuses(as_dict=False)
	                    },
	            'showMenuOnDoubleClick': True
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

		gegg = self.listValues.get(rowData[self.code])
		if gegg:
			data = {
			    'value': gegg,
			    'edit': gegg['code'],
			    'display': gegg['code'],
			    'sort': gegg['weight'],
			    'pixmap': self.getIcon(gegg['code'], gegg['icon'])
			}
		else:
			gagg = rowData[self.code]
			data = {'value': gagg, 'edit': gagg, 'display': gagg,
			        'sort': 666, 'pixmap': None}
		return data


class ProjectTechniqueColumn(ProjectStatusColumn):
	_defaults = ProjectStatusColumn._defaults.copy()
	_defaults.update({
	    'code':              'technique',
	    'listValues':         projconfig.techniques(as_dict=True),
	    'cellContextMenu':    value_widgets.SimpleCellValueMenu,
	    'cellContextMenuArgs': {
	        'addNew': False,
	        'addNewLabel': 'Add new type...',
	            'values':  projconfig.techniques(as_dict=False)
	            },
	})

class ProjectTypeColumn(ProjectStatusColumn):
	_icon_class = qicons.ProjectTypeIcons
	_defaults = ProjectStatusColumn._defaults.copy()
	_defaults.update({
	    'code':              'project_type',
	    'listValues':         projconfig.project_types(as_dict=True),
	    'cellContextMenu':    value_widgets.SimpleCellValueMenu,
	    'cellContextMenuArgs': {
	        'addNew': False,
	        'addNewLabel': 'Add new type...',
	            'values':  projconfig.project_types(as_dict=False)
	            },
	    'showMenuOnDoubleClick': True
	})

from qshot.gui.widgets import value_widgets


from qshot.config.projects import project_departments
_DEPARTMENTS = project_departments()
_DEPARTMENTS_DICT = {x['value']: x['label'] for x in _DEPARTMENTS}

def departmentMenuFactory(view):
	menu = value_widgets.CellValueMenu(view,
	                                   dataFormat = 'dict',
	                                   displayKey = 'label',
	                                   saveKey = 'value',
	                                   showAddAction = False,
	                                   data = _DEPARTMENTS)
	return menu


def departmentDataSetter(_, __, colConfig, rowData):
	value = rowData[colConfig.code]
	return {
	    'value':   value,
		'display': _DEPARTMENTS_DICT.get(value, ''),
		'group':   _DEPARTMENTS_DICT.get(value, 'None'),
		'sort':    value
	}
