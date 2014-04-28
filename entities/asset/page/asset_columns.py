import sys
edit = True#'jj' in __file__
_MAYA = False#'maya' in sys.executable
import qshot.config_tasks as config_tasks
import qshot.sql.helpers as sqh
from qshot.qgrid.columns import Column
from qshot.entities.task.page.task_cell import TaskSummaryColumn
from qshot.gui.datatypes.thumbnail import ThumbnailColumn
from qshot.qgrid.delegates import CompleterDelegate

import qshot.qt.icons as qicons
IS_DEV = False#'jj' in __file__


class CachedQueries(object):
	__shared_state__ = {'_subtypes': None,
	                    '_techniques': None,
	                    '_projects_with_subtypes': None,
	                    '_projects_with_descriptions': None}
	def __init__(self):
		self.__dict__ = self.__shared_state__
		#if not self.__shared_state__:
		#	self._subtypes = None

	def get_projects_with_subtypes(self, refresh=False):
		if not self._projects_with_subtypes or refresh:
			import qshot.sql.helpers as sqh
			result = sqh.execute(
			    ('SELECT projectname FROM Asset WHERE subtype IS NOT NULL '
			     'GROUP BY projectname'''))
			self._projects_with_subtypes = [x['projectname'] for x in result]
		return self._projects_with_subtypes

	def get_projects_with_descriptions(self, refresh=False):
		if not self._projects_with_descriptions or refresh:
			result = sqh.execute(
			    ('SELECT projectname FROM Asset WHERE description IS NOT NULL AND projectname!="knutsen" '
			     'GROUP BY projectname'''))
			self._projects_with_descriptions = [x['projectname'] for x in result]
		return self._projects_with_descriptions

	def get_subtypes(self, refresh=False):
		if not self._subtypes or refresh:
			import qshot.sql.helpers as sqh
			result = sqh.execute('''SELECT subtype FROM Asset
			        WHERE subtype NOT IN ('Background Characters', 'LAUSUNGER',
			           'Object Characters', 'Old School Characters', 'Character', 'Stationary')
			        GROUP BY subtype ORDER BY subtype''')
			self.subtypes = [x['subtype'] for x in result]
		return self.subtypes

	def get_techniques(self, refresh=False):
		if not self._techniques or refresh:
			import qshot.sql.helpers as sqh
			result = sqh.execute(('SELECT technique FROM asset '
			                      'WHERE technique IS NOT NULL AND technique!="" '
			                      'GROUP BY technique ORDER BY technique'))
			self._techniques = [x['technique'] for x in result]
		return self._techniques



def get_types(parent, option, index):
	return ['char','prop','set','setdress']

def get_subtypes(parent, option, index):
	return CachedQueries().get_subtypes()

def get_techniques(parent, option, index):
	return CachedQueries().get_techniques()

def after_subtypes_add_new(value):
	cc = CachedQueries()
	if cc._subtypes and value not in cc._subtypes:
		CachedQueries()._subtypes = None

def after_technique_add_new(value):
	cc = CachedQueries()
	if cc._techniques and value not in cc._techniques:
		CachedQueries()._techniques = None


class ColumnConfig(object):

	def __init__(self, projectname='', **swallow):

		_columns_config = [
			('hack',          '.',         'str',      False,   {'width':15, 'hidden':True, 'private':True}),
			ThumbnailColumn(),
			('id',            '',          'id',       False,   {'hidden': not IS_DEV}),
			('projectname',   'Project',   'str',      edit , {'wordwrap': True, 'hidden': projectname != 'All'}),

			('code',          'Name',      'str',      True  , {'wordwrap': 1}),
			('status',        '',          'str',      True  , {'wordwrap': True, 'hidden': projectname!='knutsen'}),

		    ('type', 'Type', 'str',  True, {
		        'cellDelegateClass': CompleterDelegate,
		        'listGetter': get_types,
		        'allow_custom': False,
		        'whatsThisThing': 'Asset Type',
		        'after_delegate_setvalue': after_subtypes_add_new,
		        'listWidth': 80
		    }),

		    ('subtype', 'SubType', 'str',  True, {
		        'cellDelegateClass': CompleterDelegate,
		        'listGetter': get_subtypes,
		        'allow_custom': True,
		        'whatsThisThing': 'Asset SubType',
		        'listWidth': 200,
		        'hidden': projectname not in CachedQueries().get_projects_with_subtypes()
		    }),

		    ('technique', 'Technique', 'str',  True, {
		        'cellDelegateClass': CompleterDelegate,
		        'listGetter': get_techniques,
		        'allow_custom': True,
		        'whatsThisThing': 'Asset Technique',
		        'after_delegate_setvalue': after_technique_add_new,
		        'listWidth': 300,
		        'hidden': True
		    }),

			('tag_str',       'Tags',        'str',        edit , {'wordwrap': True, 'hidden': not IS_DEV}),
			('sequences',     '',            'entitylist', edit , {'wordwrap': True, 'hidden': not IS_DEV}),
		    ('scenes',        '',            'entitylist', edit , {'wordwrap': True, 'hidden': not IS_DEV}),
			('shots',         '',            'entitylist', edit , {'wordwrap': True, 'hidden': not IS_DEV}),
			('path_root',     'Root Folder', 'str',        True,  {'wordwrap': True, 'hidden': False}),
			('path_ref',      'Master File', 'str',        True,  {'wordwrap': True, 'hidden': False}),
			('parents',       'Parent Asset','str',        True,  {'wordwrap': True, 'hidden': not IS_DEV}),
			('sub_assets',    'Child Assets','str',        True,  {'wordwrap': True, 'hidden': not IS_DEV}),
			('created_by_str','Created By',  'str',        True,  {'wordwrap': True, 'hidden': not IS_DEV}),
			('created_at',    'Created Date','str',        True,  {'wordwrap': True, 'hidden': not IS_DEV}),
			('updated_by_str','Updated By',  'str',        True,  {'wordwrap': True, 'hidden': not IS_DEV}),
			('updated_at',    'Updated Date','str',        True,  {'wordwrap': True, 'hidden': not IS_DEV}),

			#('default_sort',  '',          'str',        False, {'wordwrap': True, 'hidden': not IS_DEV}),
		]
		steps = config_tasks.get_steps('Asset', projectname)
		steps2 = config_tasks.get_steps2('Asset', projectname)
		steps3 = config_tasks.get_steps3('Asset', projectname)

		# find index of column after which we'll insert the task columns
		insert = [i for i,x in enumerate(_columns_config) \
		     if isinstance(x, (list, tuple)) and x[0]=='tag_str'][0]

		for y, step in enumerate(steps3):
			if step.icon:
				headerIcon = step.icon.getQPixmap()
			task_column = TaskSummaryColumn('task:'+step.code,
			                                step.name,
			                                editable = False,
			                                width = 70,
			                                step = step.code,
			                                headerIcon = headerIcon)
			_columns_config.insert(insert+y, task_column)


		tooltips = {}
		no_grouping = ['code', 'thumbnail','id','hack','path_ref','path_thumbnail','path_thumbnail_source',]
		columns_width = {'code': 126,
				         'description': 196,
				         'hack': 0,
				         'id': 30,
				         'path_ref': 184,
				         'path_root': 165,
				         'path_thumbnail': 132,
				         'path_thumbnail_source': 110,
				         'scenes': 70,
				         'scenes': 50,
				         'sequences': 56,
				         'shots': 50,
				         'subtype': 50,
				         'tag_str': 72,
				         'technique': 50,
				         'thumbnail': 49,
				         'type': 50}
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
				    'width':    config.get('width', columns_width.get(code, 50)),
					'hidden':   config.get('hidden', False),
					'tooltip':  config.get('tooltip', tooltips.get(code, ''))
				}
				self.columns.append(col)
			else:
				if not isinstance(entry, Column):
					raise TypeError(str(entry))
				self.columns.append(entry)

		self.columns_by_name = dict([(c['name'], c) for c in self.columns])

	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])