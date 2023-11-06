# ToDo: The projects dict is shared between all cache classes,
#       so they can't actually be used at the same time!
#       We'll keep AssetCache, since couple of scripts use them,
#       but this needs to be fixed!
from __future__ import print_function, absolute_import
from qshot.qsix import basestring, long, map2

if __name__=='__main__':
	if 'api2' in __file__:
		import qshot.api2.cache as this
	else:
		import qshot.api.cache as this
	this._test1()
	this._test_thread()
	this._test2()
	import sys
	sys.exit(1)
		
__all__ = ['CachedEntity', 'ProjectCache', 'ProjectCache2',
		   'TagCacheOld', 'TagCacheNew', 'GigaCache']

import time
import datetime as dt
import qshot
import qshot.config as CONFIG
from qshot.lib.dicts import BasicDict
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.thumbnail
from . import _base
from . import db
import qshot.lib.qtemplates as qtp

from qshot import loggers
LOG = loggers.getLogger(__name__)

class CachedEntity(BasicDict):
	def __init__(self, *args, **kwargs):
		super(CachedEntity, self).__init__(*args, **kwargs)
		self._HASH = qshot._entity_hash(self)

	def __repr__(self):
		return "<{cls} ({entity_type}/{code}/{id}) at {address}>".format(
			cls=self.__class__.__name__, address=hex(int(id(self))), **self.__dict__
		)

	def __getitem__(self, key):
		return self.__dict__[key]

class CachedProject(CachedEntity):
	pass

class EntityCache(object):
	entity_type = ''
	columns = ['id', 'code']
	projects = {}
	entities = {}

	@classmethod
	def execute(cls, columns, code='', ids=None, project_id=None):
		querystr = 'SELECT %s FROM %s' % (','.join(columns), cls.entity_type)
		if ids:
			if isinstance(ids, (long,int)):
				querystr += ' WHERE id=%i' % ids
			else:
				querystr += ' WHERE id IN (%s)' % ', '.join(map2(str, ids))
		else:
			if project_id and code:
				querystr += " WHERE project_id=%i and code='%s'" % (project_id, code)
			elif project_id:
				querystr += " WHERE project_id=%i" % project_id

		data = db.execute_query(querystr, query_name='EntityCache.execute')
		return data

	@classmethod
	def _make_nice(cls, data, project_id=None):
		now = dt.datetime.now()

		for x in data:
			x['entity_type'] = cls.entity_type
			x['fetched'] = now
			if '_thumbnail' in x:
				x['thumbnail'] = qshot.thumbnail.extract_thumbnail(x, inject=True)
				x.pop('_thumbnail')

			cls.entities[x['id']] = x
			pid = project_id if project_id else x.get('project_id')
			if pid:
				x['project_id'] = pid
				x['project'] = ProjectCache.get(pid)
				x['projectname'] = x['code']

				cls.projects.setdefault(pid, [])
				cls.projects[pid].append(x)
		return data

	@classmethod
	def get(cls, arg='', project_id=None, columns=None, refresh=False):
		if columns:
			columns = sorted(set(columns + cls.columns))
		else:
			columns = cls.columns

		if isinstance(arg, (long, int)):
			if arg in cls.entities and not refresh:
				return cls.entities[arg]
			else:
				columns.append('project_id')
				data = cls.execute(columns, ids=arg)

		elif arg:
			if isinstance(arg, (list,set,tuple)):
				# User just passed list of entities. Simply return matching
				# results, without adding to project specific list of entities
				if not all([isinstance(x, (int,long)) for x in arg]):
					raise TypeError('All members of list must be int')
				if refresh:
					found, missing = [], arg
				else:
					found = [cls.entities[id] for id in arg if id in cls.entities]
					missing = [id for id in arg if id not in cls.entities]

				missing = cls.execute(columns, ids=missing)
				cls._make_nice(missing, None)

				missing_dict = dict((x['id'], x) for x in missing)
				cls.entities.update(missing_dict)
				return sorted(found + missing, key=lambda x: x['code'])

			else:
				if not project_id:
					raise qshot.exc.ArgumentError('Must specify project when passing code')
				if not refresh:
					data = [x for x in cls.projects.get(project_id) if x['code']==arg]
				if not data:
					data = cls.execute(columns, code=arg, project_id=project_id)

		elif project_id:
			if project_id not in cls.projects or refresh:
				data = cls.execute(columns, project_id=project_id)
				data = cls._make_nice(data, project_id)
			else:
				data = cls.projects[project_id]

		if arg:
			assert len(data)==1
			return data[0]
		else:
			return data

	@classmethod
	def clear(cls):
		cls.projects.clear()
		cls.entities.clear()
	_clear_cache = clear

class AssetCache(EntityCache):
	entity_type = 'Asset'
	columns = ['id', 'code', 'type', 'subtype']


class AssetCache2(AssetCache):
	columns = ['id', 'code', 'type', 'subtype']
	projects = {}
	entities = {}

	@classmethod
	def get(cls, project, refresh=False):
		# Simplified version, with a lot less magic. I really don't remember how the original works
		if isinstance(project, (int, long)):
			project_id = project
		else:
			project = ProjectCache.get(project)
			project_id = project.id
		if project_id not in cls.projects or refresh:
			entities = cls.execute(cls.columns, project_id=project_id)
			if entities:
				cls._make_nice(entities, project_id=project_id)
			else:
				cls.projects[project_id] = []
		return cls.projects[project_id]

class _SeqShotCache(object):
	# Only used by assetfile_scratch, assetfile_toolbar
	_cached_seqs = {}
	@classmethod
	def get(cls, seq_id):
		if seq_id not in cls._cached_seqs:
			querystr = 'SELECT id, code FROM Shot WHERE sequence_id=%i' % seq_id
			shots = db.execute_query(querystr)
			cls._cached_seqs[seq_id] = shots
		return cls._cached_seqs[seq_id]


def __ApiCacheThread(parent, entity_type, project_id):
	# Not in use, though this works
	from qshot.qt import QtCore, NoCrashThread
	class ApiCacheThread(NoCrashThread):
		found_entities = QtCore.pyqtSignal(object)

		def __init__(self, parent, entity_type, project_id):
			super(ApiCacheThread, self).__init__(parent)
			self.entity_type = entity_type
			self.project_id = project_id

		def run(self):
			from .find import _fnd
			if self.entity_type=='Sequence':
				entities = _fnd('Sequence', project_id=self.project_id)
				self.found_entities.emit(entities)
			if self.entity_type=='Shot':
				entities = _fnd('Shot', project_id=self.project_id)
				self.found_entities.emit(entities)

	return ApiCacheThread(parent, entity_type, project_id)


# 2020-07-05 @tags-refactor/cleanup
class TagCacheOld(object):
	_tags = {'all': {}}

	@classmethod
	def get_tags(class_, entity_type, project_id, refresh=False):
		cache = class_._tags.setdefault(project_id, {})
		if entity_type not in cache or refresh:
			cache[entity_type] = class_.get_tags(entity_type, project_id)
		return cache[entity_type]

	@classmethod
	def clear_cache(class_):#, entity_type=Nonproject_id):
		#if project_id and project_id in class_:
		class_._tags.clear()
		class_._tags['all'] = {}

	@classmethod
	def get_tags(class_, entity_type, project_id):
		tm = time.time()
		projectId = ''
		if project_id:
			projectId = 'project_id=%s AND ' % project_id
		querystr = ("SELECT tagstr FROM %s "
		            "WHERE %s retired=0") % (entity_type, projectId)
		_tags_query = db.execute_query(querystr)
		tags = []
		for t in _tags_query:
			if t['tagstr']:
				tags.extend(t['tagstr'].split(qshot.constants.TAG_SEPARATOR))
		return sorted(set(tags), key=lambda x: x.lower())
		#class_._tags.setdefault(entity_type, {})
		#class_._tags[project_id][entity_type] = sorted(set(tags), key=lambda x: x.lower())
		#return class_._tags[project_id][entity_type]

	@classmethod
	def add_tag(class_, entity_type, project_id, tags):
		class_._tags.setdefault(project_id, {})
		cache = class_._tags[project_id]
		cache[entity_type].extend(tags)
		cache[entity_type] = sorted(set(cache[entity_type], key=lambda x: x.lower()))
		return class_._tags[project_id][entity_type]

	@classmethod
	def insert_tags(class_, entity_type, project_id, values): # 2.6.5 tags
		class_._tags.setdefault(project_id, {})
		cache = class_._tags[project_id].setdefault(entity_type, [])
		#class_._tags[entity_type].setdefault(project_id, [])
		#tags = class_._tags[project_id][entity_type]
		inserted = False
		for v in values:
			if v not in cache:
				cache.append(v)
				inserted = True
		if inserted:
			class_._tags[project_id][entity_type] = sorted(set(cache), key=lambda x: x.lower()) # 2.6.5 tags
		return class_._tags[project_id][entity_type]

	@classmethod
	def get(*args, **kwargs):
		qshot.RAISE_HELL('TagCacheOld.get')
		TagCacheOld.get_tags(*args, **kwargs)
	@classmethod
	def clear(*args, **kwargs):
		qshot.RAISE_HELL('TagCacheOld.clear')
		TagCacheOld.clear_cache(*args, **kwargs)
	@classmethod
	def insert(*args, **kwargs):
		qshot.RAISE_HELL('TagCacheOld.insert')
		TagCacheOld.insert_tags(*args, **kwargs)
	@classmethod
	def add(*args, **kwargs):
		qshot.RAISE_HELL('TagCacheOld.add')
		TagCacheOld.add_tag(*args, **kwargs)

class TagCacheNew(TagCacheOld):
	_tags = {'all': {}}

	@classmethod
	def get_tags(class_, entity_type, project_id, column, refresh=False):
		key = (entity_type, project_id)
		if not refresh and column in class_._tags.get(key, {}):
				return class_._tags[key][column]

		project_id_clause = ''
		if project_id:
			project_id_clause = 'project_id=%s AND ' % project_id
		# q = Shot.query(Shot.tagstr).filter(Shot.projectname=='kardemommeby')
		querystr = ("SELECT %s FROM %s "
		            "WHERE %s retired=0") % (column, entity_type, project_id_clause)
		result = db.execute_query(querystr)

		tags = []
		for row in result:
			if row[column]:
				tags.extend(row[column].split(qshot.constants.TAG_SEPARATOR))
		tags = sorted(set(tags), key=lambda x: x.lower())

		class_._tags.setdefault(key, {})
		class_._tags[key][column] = tags
		return tags

	@classmethod
	def clear_tags(class_, entity_type, project_id, column, refresh=False):
		key = (entity_type, project_id)
		class_._tags.pop(key, None)


_PRINT_QUERY_TIMING = True
whore = str.capitalize
class ProjectCache(object):
	__shared_state__ = {}
	_columns = _base.DEFAULT_PROJECT_COLUMNS

	projects            = {}
	projects_by_id      = {}
	active_projects     = None
	_more_projects_hack = None
	_more_projects_from_lastyear = None
	_testprojects       = None
	_project_config     = None
	_active_projects_with_tasks = None
	_show_first         = None

	def __init__(self):
		self.__dict__ = self.__shared_state__
		tm = time.time()

		self.get_active_projects()
		self.project_dict = {}
		self._count_users = None
##		self.count('Sequence')
##		self.count('Shot')
##		self.count('Task')
##		self.count('User')

		tmm = time.time()-tm
		msg = 'CACHED QUERIES: %s sec' % round(tmm, 3)
		if tmm > 1: LOG.info(msg)
		elif tmm > 0.5: LOG.debug(msg)
		elif tmm > 0.1: LOG.nag(msg)
		else: pass

	@classmethod
	def clear(cls):
		cls.projects.clear()
		cls.projects_by_id.clear()
		cls.active_projects     = None
		cls._more_projects_hack = None
		cls._more_projects_from_lastyear = None
		cls._testprojects       = None
		cls._project_config     = None
		cls._active_projects_with_tasks = None
		cls._show_first         = None
	_clear_projectcache = clear

	@property
	def project_config(self):
		if not self._project_config:
			from . import project as api_project
			self.__class__._project_config = api_project.ProjectConfig()
		return self._project_config

	def __getitem__(self, key):
		return self.__dict__[key]

	@classmethod
	def _execute_query(cls, querystr, query_name = ''):
		return db.execute_query(querystr,
		                        query_name = query_name,
		                        record_class = CachedProject,
		                        inject = {'entity_type': 'Project'})

	@classmethod
	def _do_things(cls, projects):
		# cls._project_config uses old db Config table. This is waiting for a refactor,
		# and shouldn't really be used at this point
		if not cls._project_config:
			from . import project as api_project
			cls._project_config = api_project.ProjectConfig()
		from .project import ProjectProperties
		for p in projects:
			cnf = cls._project_config.projects
			p['config'] = cnf.get(p['code'], cnf.get('default',{}))

			# Temp hack until we get a new config system in place
			p['project_properties'] = ProjectProperties(p['properties'])

			cls.projects[p['code']] = p
			cls.projects_by_id[p['id']] = p

	_memo = object()
	@classmethod
	def get(cls, code_or_id, default=_memo):
		if isinstance(code_or_id, (int, long)) and code_or_id in cls.projects_by_id:
			return cls.projects_by_id[code_or_id]
		if isinstance(code_or_id, CachedEntity):
			if code_or_id.entity_type=='Project':
				return code_or_id
			else:
				raise TypeError('code_or_id is CachedEntity, but not Project')

		from ._all import Entity
		# hmm, so should we actually return Entity, or CachedEntity
		if isinstance(code_or_id, Entity):
			if code_or_id.entity_type=='Project':
				pass
			else:
				raise TypeError('code_or_id is Entity, but not Project')

		if not code_or_id:
			raise qshot.exc.ArgumentError('No project code or id specified')

		if isinstance(code_or_id, (dict, m.Project)):
			code_or_id = code_or_id['id']

		if code_or_id == 'Qvisten':
			# cheap hack: This project is used for displaying *all* assets that exist in Qshot
			return CONFIG.default_projects['qvisten_assets']

		id, code = ((code_or_id, None) \
					if isinstance(code_or_id, (int,long))
					else (None, code_or_id))

		if id:
			if id not in cls.projects_by_id:
				result = cls._execute_query(
				                  ('SELECT %s FROM Project WHERE id=%i') \
				                  % (', '.join(cls._columns), id),
				                  query_name = 'q::ProjectCache.get')
				if result:
					cls._do_things(result)
				elif default is not cls._memo:
					return default
				else:
					raise qshot.exc.FindOneError('No project found')

			return cls.projects_by_id[id]

		elif code:
			if not isinstance(code, basestring):
				# Lets' just assume this is a record or entity
				code = code['code']
			if code in (CONFIG.default_projects['qvisten_assets']['code'],
			            CONFIG.default_projects['qvisten_characters']['code']):
				return CONFIG.default_projects[code]

			if code not in cls.projects:
				result = cls._execute_query(
					"SELECT %s FROM Project WHERE code='%s'" % (
						', '.join(cls._columns), code
						),
					query_name = 'q::ProjectCache.get'
				)
				if result:
					cls._do_things(result)
				elif default is not cls._memo:
					return default
				else:
					raise qshot.exc.FindOneError('No project found')
			return cls.projects[code]
		raise ArithmeticError('Failed to figure out project')

	_SHOW_MORE_PROJECTS_FOR_DEBUG_HACK = ()#('solan','solan2','solan3','hakkebakke','odd','sabeltann','kutoppen','qshot_test_project', 'big_buck_bunny')
	@classmethod
	def get_active_projects(cls, refresh=False):
		"""Returns main data for projects projects with status *active*"""
		assert refresh in (True, False, None)
		if not cls.active_projects or refresh:
			if 'dev' in __file__ and cls._SHOW_MORE_PROJECTS_FOR_DEBUG_HACK:
				showOldProjeCtsHAclk = " OR code IN %s" % str(cls._SHOW_MORE_PROJECTS_FOR_DEBUG_HACK)
			else:
				showOldProjeCtsHAclk = ''
			query = ("SELECT %s FROM Project"
			         " WHERE (status='Active' AND retired=0)"
					 "%s"
					 "       OR properties LIKE '%%show_in_projectmenu%%'"
			         " ORDER BY name") % (', '.join(cls._columns), showOldProjeCtsHAclk)

			result = cls._execute_query(query,
			                            query_name = 'q::ProjectCache.get_active_projects')
			#cls.projects.update(dict((p['code'],p) for p in result))
			cls._do_things(result)
			cls.active_projects = result
		return cls.active_projects

	@classmethod
	def get_active_projects_with_tasks(cls, refresh=False):
		"""Returns main columns for active projects that have tasks"""
		assert refresh in (True,False,None)
		_INCLUDE_BUNNY=("AND Project.code!='big_buck_bunny'",
						"OR Project.code='big_buck_bunny'")[qshot.DEV2022]
		if not cls._active_projects_with_tasks or refresh:
			query = """SELECT %s
			    FROM project
			    INNER JOIN Task
			    ON Task.status NOT IN ('omt', 'fin')
			       AND Task.retired=0
			       AND Task.project_id=Project.id
			       AND (Project.status='active' %s)
			    GROUP BY Project.id
			    ORDER BY Project.name"""% (', '.join(cls._columns), _INCLUDE_BUNNY)
			cls._active_projects_with_tasks = cls._execute_query(query,
			                                                     query_name = 'q::ProjectCache.get_active_projects_with_tasks')

		for p in cls._active_projects_with_tasks:
			if p['id'] not in cls.projects:
				cls.projects[p['id']] = p
		return cls._active_projects_with_tasks

	def _get_more_projects_hack(self, refresh=False):
		qshot.RAISE_HELL('deprecated: ProjectCache._get_more_projects_hack')
		if not self._more_projects_hack or refresh:
			query =  ("SELECT {columns},year FROM Project"
					  " WHERE properties LIKE '%show_in_old_projects_menu%'"
					  " AND retired=0"
					  " ORDER BY name").format(columns=', '.join(self._columns),
											   year=dt.datetime.now().year-1)
			result = self._execute_query(query)
			self.__class__._more_projects_hack = result
			self.projects.update(dict((p['code'],p) for p in result))
		return self._more_projects_hack

	def _get_projects_from_lastyear(self, refresh=False):
		qshot.RAISE_HELL('deprecated: ProjectCache._get_projects_from_lastyear')
		if not self._more_projects_from_lastyear or refresh:
			query =  ("SELECT {columns} FROM Project"
					  " WHERE year>{year} AND status!='active'"
					  " AND retired=0"
					  " ORDER BY name").format(columns=', '.join(self._columns),
											   year=dt.datetime.now().year-2)
			self.__class__._more_projects_from_lastyear = self._execute_query(query)
			self.projects.update(dict((p['code'],p) for p in self._more_projects_from_lastyear))
		return self._more_projects_from_lastyear

	def _get_testprojects(self, refresh=False):
		qshot.RAISE_HELL('deprecated: ProjectCache._get_testprojects')
		if not self._testprojects or refresh:
			query = ("SELECT {} FROM Project WHERE properties LIKE '%test_project%' "
			         "AND retired!=1  ORDER BY name ") \
			         .format(', '.join(self._columns))
			self.__class__._testprojects =\
			    self._execute_query(query,
			                       query_name = 'q::ProjectCache._get_testprojects')
			self.projects.update(dict((p['code'],p) for p in self._testprojects))
		return self._testprojects

	def _get_first_projects(self, refresh=False):
		qshot.RAISE_HELL('deprecated: ProjectCache._get_first_projects')
		if not self._show_first or refresh:
			query = "SELECT code FROM Project WHERE properties LIKE '%show_first_in_projectmenu%' AND retired!=1"
			self.__class__._show_first = [x['code'] for x in db.execute_query(query)]
			if 'dev' in __file__:
				self.__class__._show_first.extend(self._SHOW_MORE_PROJECTS_FOR_DEBUG_HACK)
		return self._show_first

	def count(self, entity_type, refresh=False):
		if entity_type=='User':
			return self._count_users()
		query = '''
		SELECT  prj.id, COUNT(e.id) AS entity_count FROM {0} AS prj
		   LEFT JOIN %s AS e ON e.project_id = prj.id
		   WHERE e.status != 'omt'
		   GROUP BY  prj.id ORDER BY entity_count DESC'''.format('Project')
		key = 'count_' + entity_type.lower()
		if key not in self.__dict__ or refresh:
			result = db.execute_query(query % entity_type.lower(),
			                        query_name = 'q::ProjectCache.count')
			self.__dict__[key] = dict((e['id'], e['entity_count']) for e in result)
		return self.__dict__[key]

	def count_users(self, refresh=False):
		qshot.RAISE_HELL('deprecated: ProjectCache.count_users')
		if not self._count_users:
			result = self._execute_query(('SELECT Project_id AS id, COUNT(User_id) AS entity_count '
			                             'FROM `x_project_user` GROUP BY Project_id'),
			                            query_name = 'q::ProjectCache.count_users')
			self._count_users = dict((e['id'], e['entity_count']) for e in result)
		return self._count_users



class ProjectCache2(object):
	"""New cleaned up version of ProjectCache with several improvements:

	* Fetches data for ALL projects EVER
	* No funky helper methods
	* Fairly smart
	* Fetches ALL project data AND custom columns
	"""
	_columns = _base.DEFAULT_PROJECT_COLUMNS
	_all = []
	_by_code = {}
	_by_id = {}
	_by_fm = {}
	_by_projectdir = {}
	_by_pathunc = {}
	active_projects = []

	def __init__(self):
		if not self._all:
			self._fetch()

	@classmethod
	def clear(cls):
		cls._all = []
		del cls.active_projects[:]
		cls._by_code.clear()
		cls._by_id.clear()
		cls._by_fm.clear()
		cls._by_projectdir.clear()
		cls._by_pathunc.clear()
	_clear_projectcache = clear

	@classmethod
	def _fetch(cls):
		from .find import _fnd
		tm = time.time()
		projects = _fnd(
			'Project', add_custom_columns=False, map_entity=True,
			query_name='ProjectCache2._fetch'
		)
		projects.execute()
		tm = time.time()
		projects.fetch_custom_columns(all_entities=True)
		LOG.debug('Fetched custom columns in {:1f} seconds'.format(time.time()-tm))
		cls._all = projects
		cls._by_code = {pr.code: pr for pr in projects}
		cls._by_id = {pr.id: pr for pr in projects}
		cls._by_fm = {pr.fm: pr for pr in projects if pr.fm}
		cls._by_projectdir = {
			qtp._normpath(pr.path_root): pr
			for pr in projects if pr.path_root
		}
		cls._by_pathunc = {
			qtp._normpath(pr.path_unc): pr
			for pr in projects if pr.path_unc
		}
		cls.active_projects = [
			pr for pr in projects
			if ((pr.status or '').lower() == 'active'
				and pr.code
				and 'delete' not in pr['code']
				and pr.qshot
			)]

		print('ProjectCache2: fetched {} projects in {:.2f} seconds'
			  .format(len(cls._all), time.time()-tm))

	_memo = object()
	@classmethod
	def get(cls, arg, default=_memo):
		# type: (int | str, memo)
		"""Get a single project using its id or code as argument"""
		# ToDo: Avoid hammering db with requests for deleted projects that still
		# have orphaned project-less children here and there
		if not cls._all:
			cls._fetch()

		if isinstance(arg, dict):
			arg = arg['id']

		if isinstance(arg, (int, long)):
			if arg not in cls._by_id:
				# Refetch, in case project has just been created
				# FixMe: Fetch only missing project. Improve cache update when creating actual projects
				cls._fetch()
			if arg in cls._by_id:
				return cls._by_id[arg]
			elif default is not cls._memo:
				return default
			else:
				raise qshot.exc.NothingFoundError('No project with id %s' % arg)

		elif not isinstance(arg, basestring):
			try:
				if arg not in cls._by_id:
					cls._fetch()
				return cls._by_id[arg['id']]
			except:
				raise TypeError('Expected int or str, got %s' % type(arg))

		if arg in cls._by_code:
			return cls._by_code[arg]
		elif default is not cls._memo:
			return default
		else:
			raise qshot.exc.NothingFoundError(
				"Could not find any project  with code '%s'" % arg
			)

	@classmethod
	def filter(cls, key, value):
		if not cls._all:
			cls._fetch()
		if isinstance(value, basestring):
			return [pr for pr in cls._all
					if (pr.get(key, default='') or '').lower()==value]
		else:
			return [pr for pr in cls._all
					if pr.get(key, default=None)==value]

	@classmethod
	def all(cls):
		if not cls._all: cls._fetch()
		return cls._all

	@classmethod
	def by_code(cls):
		if not cls._all: cls._fetch()
		return cls._by_code

	@classmethod
	def by_id(cls):
		if not cls._all: cls._fetch()
		return cls._by_id

	@classmethod
	def by_fm(cls):
		if not cls._all: cls._fetch()
		return cls._by_fm

	@classmethod
	def by_projectdir(cls):
		if not cls._all: cls._fetch()
		return cls._by_projectdir

	@classmethod
	def by_pathunc(cls):
		if not cls._all: cls._fetch()
		return cls._by_pathunc


class GigaCache(object):
	_data = {}
	_column_defaults = {}

	@classmethod
	def get_column_defaults(cls, project_id, entity_type, column_name, refresh=False, get_values=True):
		key = (entity_type, column_name, project_id)
		if key not in cls._column_defaults or refresh:
			project_clause = 'AND project_id=%s' % project_id if project_id else ''
			querystr = (
			    "SELECT * FROM SchemaColumnDefault WHERE retired!=1 {project_clause}"
				" AND entity_type='{entity_type}' AND column_name='{column_name}'"
				).format(**locals())
			result = db.execute_query(querystr) # SQLite dies with sql.execute_query() (?)
			##result = sqh._sq_exe(querystr)

			if result:
				if result[0]['datatype']=='json':
					import json
					result[0]['values'] = json.loads(result[0]['values'])
				##elif result[0]['datatype']=='int': and so on
				##	result[0]['values'] = json.loads(result[0]['values'])
				cls._column_defaults[key] = result[0]
			else:
				cls._column_defaults[key] = None
		if not cls._column_defaults[key]:
			return None
		if get_values:
			return cls._column_defaults[key]['values']
		else:
			return cls._column_defaults[key]


	@classmethod
	def get_columnvalues(cls, entity_type, column, project_id=None,
	                     extra_key=None, key=None,
	                     case_sensitive=False, refresh=False, scoped_session=False):
		"""
		Get a list of all values on given column in given project. ::

		  >>> GigaCache.get_columnvalues('Asset', 'type', 1000)
		  [Char', Prop', Set', Vehicle']
		"""
		if not key:
			if extra_key:
				key = (entity_type, column, project_id, extra_key)
			else:
				key = (entity_type, column, project_id)

		if key not in cls._data or refresh:
			tm = time.time()
			if project_id:
				project_clause = ' AND project_id=%i' % project_id
			else:
				project_clause = ''
			querystr = (
				"SELECT {c} FROM {table} WHERE retired=0 AND {c}!=''"
				" AND {c} IS NOT NULL"
				"{project_clause}"
				" GROUP BY {c} ORDER BY {c} "
				).format(c=column, table=entity_type, project_clause=project_clause)

			result = sqh._sq_exe(querystr)

			if column=='tagstr':
				# Quick hack. The tag class above is more detailed, but maybe this is all we need
				tags = []
				for t in result:
					if t['tagstr']:
						tags.extend(t['tagstr'].split(qshot.constants.TAG_SEPARATOR))
				result = set(tags)
			else:
				result = sorted(set([x[column] for x in result]))

			if column=='sm_moco' and 'missing' in result:
				result.pop(result.index('missing'))

			# Should check schema if result is strings
			if all([isinstance(x, basestring) for x in result]):
				result = [x for x in result if x.istitle() or x.title() not in result]
				result = sorted(result, key=lambda x: x.lower())

			cls._data[key] = {
				'data': result,
				'querystr': querystr,
				'time_query': round(time.time()-tm, 3)
			}
		return cls._data[key]['data']

	@classmethod
	def clear(cls, entity_type):
		if entity_type:
			for key in cls._data.keys():
				if key[0] == entity_type:
					cls._data.pop(key)
		else:
			del cls._data[:]


def _test1():
	from .find import _fnd

	p = ProjectCache()
	active_projects = _fnd('Project', status='Active')
	for prj in active_projects:
		assert prj.code in p.projects
		assert prj.id in p.projects_by_id


	assert 'big_buck_bunny' not in ProjectCache.projects
	bunny = p.get('big_buck_bunny')
	assert 'big_buck_bunny' in ProjectCache.projects

	##print 'SEQS'
	##seqs = SequenceCache.get(project_id=bunny.id)
	##assert sorted([q['code'] for q in seqs]) == ['08_a-team', '09_tree_trunk']

	##print 'SHOTS'
	##shots = ShotCache.get(project_id=bunny.id)
	##assert len(shots)==1
	##shotnames  = sorted([q['c1ode'] for q in seqs]) == ['08_a-team', '09_tree_trunk']
	##print shots

	##print 'TAGS'
	##assert TagCacheOld.get('Shot', project_id=bunny.id) == ['More Things', 'Stuff', 'stuff']
	##print


def _test_thread():
	tm = time.time()
	from qshot.qt import QtGui
	qapp = QtGui.QApplication([])

	def doodah(entities):
		print('got it %s' % round(time.time()-tm, 3))
		qapp.quit()
	shotthread = __ApiCacheThread(None, 'Shot', 409)
	shotthread.found_entities.connect(doodah)
	shotthread.start(secretArgument=939202)
	qapp.exec_()

def _test2():
	poof = {
	    'position': GigaCache.get_columnvalues('Candidate', 'position'),
	    'tags': {
	        'elias_assets':  GigaCache.get_columnvalues('Asset', 'tagstr', 1001),
	        'elias_shots':   GigaCache.get_columnvalues('Shot', 'tagstr', 1001),
	        'candidate':     GigaCache.get_columnvalues('Candidate', 'tagstr'),
	    },
	    'asset_types': {
	        'solan3':   GigaCache.get_columnvalues('Asset', 'type', 1000),
	        'all':      GigaCache.get_columnvalues('Asset', 'type'),
	        'kutoppen': GigaCache.get_columnvalues('Asset', 'type', 999)}
	    }
	data = GigaCache._data

	assert data[('Asset', 'tagstr', 1001)]['data'] == ['DJK1', 'NEW', 'OLD', 'OMIT',
	                                                   'PED1', 'REF', 'teaser1']

	expect = [
		('Asset', 'tagstr', 1001),
		('Asset', 'type', None),
		('Asset', 'type', 999),
		('Asset', 'type', 1000),
		('Candidate', 'position', None),
		('Candidate', 'tagstr', None),
		('Shot', 'tagstr', 1001)
	]
	wrongnesses = []
	for i, entry in enumerate(sorted(data.keys())):
		if entry != expect[i]:
			print([i, entry, expect[i]])
			wrongnesses.append([i, entry, expect[i]])
	if wrongnesses:
		raise AssertionError('This is such a shit test')
