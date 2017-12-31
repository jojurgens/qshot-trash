__all__ = ['CachedEntity', 'ProjectCache', 'SequenceCache', 'ShotCache',
           'TagCache', 'GigaCache']

import time
import qshot
import qshot.config as CONFIG
from qshot.lib.dicts import BasicDict
import qshot.sql.helpers as sqh
from qshot.api import _base
from qshot.api import db

import qshot.loggers as _loggers
LOG = _loggers.register_logger(_loggers.get_logname(__file__))

class CachedEntity(BasicDict):
	def __init__(self, *args, **kwargs):
		super(CachedEntity, self).__init__(*args, **kwargs)
		self._ID = {'entity_type': self.entity_type,
		            'code': self.code,
		            'id': self.id}

	def __repr__(self):
		address = hex(int(id(self)))
		#return "<CachedEntity {'type': '%s', 'code': '%s', 'id': %s} at %s>" \
		#       % (self.entity_type, self.code, self.id, address)
		return "<CachedEntity (%s/%s/%s) at %s>" \
		       % (self.entity_type, self.code, self.id, address)

def _execute(entity_type, querystr, query_name = ''):
	return db.execute(querystr,
	                  query_name = query_name,
	                  record_class = CachedEntity,
	                  inject = {'entity_type': entity_type})

class SequenceCache(object):
	_projects = {}

	def clear(self):
		self._projects.clear()

	@classmethod
	def in_project(class_, project_id=None, scoped_session=True):
		if project_id not in class_._projects:
			query_str = ('SELECT id, code, title, _thumbnail, status from Sequence '
			             'WHERE project_id=%i AND retired=0 ORDER BY code' % project_id)
			seqs = _execute('Sequence', query_str,
			                query_name = 'q::SequenceCache.in_project')

			for q in seqs:
				q['entity_type'] = 'Sequence'
				q['project_id'] = project_id
			class_._projects[project_id] = seqs
		return class_._projects[project_id]


class ShotCache(object):
	_projects = {}
	_projects_by_sequence = {}

	def clear(self):
		self._projects.clear()

	@classmethod
	def in_project(class_, project_id=None, sequence_id=None, scoped_session=True):
		if project_id not in class_._projects:
			query_str = ('SELECT id, code, title, seqname, sequence_id, status from Shot '
			             'WHERE project_id=%i AND retired=0 '
			             'ORDER BY code') % project_id
			shots = _execute('Shot', query_str,
			                 query_name = 'q::ShotCache.in_project')
			for s in shots:
				s['entity_type'] = 'Shot'
				s['project_id'] = project_id
			class_._projects[project_id] = shots

		return class_._projects[project_id]


def __ApiCacheThread(parent, entity_type, project_id):
	from qshot.qt import QtCore, NoCrashThread
	class ApiCacheThread(NoCrashThread):
		found_entities = QtCore.pyqtSignal(list)

		def __init__(self, parent, entity_type, project_id):
			super(ApiCacheThread, self).__init__(parent)
			self.entity_type = entity_type
			self.project_id = project_id

		def run(self):
			if self.entity_type=='Sequence':
				entities = Sequence.sequences(self.project_id, scoped_session=True)
				self.found_entities.emit(entities)
			if self.entity_type=='Shot':
				entities = Shot.shots(self.project_id, scoped_session=True)
				self.found_entities.emit(entities)

	return ApiCacheThread(parent, entity_type, project_id)

##if __name__=='__main__':
##	tm = time.time()
##	def doodah(entities):
##		print 'got it', round(time.time()-tm, 3)
##	from qshot.qt import QtGui
##	qapp = QtGui.QApplication([])
##	shotthread = __ApiCacheThread(None, 'Shot', 409)
##	shotthread.found_entities.connect(doodah)
##	shotthread.start(secretArgument=939202)
##	qapp.exec_()
##	#ss = ShotCache.shots(409)
##	#ss
####	# todo: move version_latest to queryset
####	shots = find(project='rulletrappen', master_versions='render')
####	for s in shots:
####		print s, s.edit_in, s.edit_out, s.version_latest



class TagCache(object):
	_tags = {}

	@classmethod
	def get(class_, entity_type, project_id, refresh=False):
		class_._tags.setdefault(entity_type, {})
		if 	entity_type not in class_._tags.get(project_id, {}) or refresh:
			class_._tags[project_id] = class_.get_tags(entity_type, project_id)
		return class_._tags[entity_type][project_id]

	@classmethod
	def clear(class_):#, entity_type=Nonproject_id):
		#if project_id and project_id in class_:
		class_._tags.clear()

	@classmethod
	def get_tags(class_, entity_type, project_id):
		tm = time.time()
		projectId = ''
		if project_id:
			projectId = 'project_id=%s AND ' % project_id
		querystr = ("SELECT tagstr FROM %s "
		            "WHERE %s retired=0 "
		            "GROUP BY tagstr") % (entity_type, projectId)
		_tags_query = sqh.execute(querystr)
		tags = []
		for t in _tags_query:
			if t['tagstr']:
				tags.extend(t['tagstr'].split(CONFIG.tag_separator))

		class_._tags.setdefault(entity_type, {})
		class_._tags[entity_type][project_id] = sorted(set(tags), key=lambda x: x.lower())

		return class_._tags[entity_type][project_id]

	@classmethod
	def add(class_, entity_type, project_id, tags):
		class_._tags[entity_type][project_id].extend(tags)
		class_._tags[entity_type][project_id] = sorted(set(class_._tags[project_id]))
		return class_._tags[entity_type][project_id]

	@classmethod
	def insert(class_, entity_type, project_id, values): # 2.6.5 tags
		class_._tags.setdefault(entity_type, {})
		class_._tags[entity_type].setdefault(project_id, [])
		tags = class_._tags[entity_type][project_id]
		inserted = False
		for v in values:
			if v not in tags:
				tags.append(v)
				inserted = True
		if inserted:
			class_._tags[entity_type][project_id] = sorted(set(tags), key=lambda x: x.lower()) # 2.6.5 tags
		return class_._tags[entity_type][project_id]

	@classmethod
	def __qvisten_asset_hack(self):
		if projectname.lower() in ('qvisten','qvisten characters'):
			import qshot.api as api_init
			if projectname.lower() == 'qvisten':
				ignore_projects =  ','.join(['"%s"'%p for p in api_init._ASSETLIB_IGNORE])
				ignore_projects = ' AND projectname NOT IN (%s) ' % ignore_projects
			elif projectname.lower() == 'qvisten characters':
				import qshot.api as api_init
				ignore_projects =  ','.join(['"%s"'%p for p in api_init._ASSETLIB_CHAR_IGNORE])
				ignore_projects = ' AND projectname NOT IN (%s) ' % ignore_projects

		if column == 'tags':
			if projectname.lower() == 'qvisten':
				query = ('SELECT tagstr, id FROM Asset '
					     'WHERE retired = 0 %s'
					     'GROUP BY `tagstr`') % ignore_projects
			elif projectname.lower() == 'qvisten characters':
				query = ('SELECT tagstr, id FROM Asset '
					     'WHERE retired = 0 %s AND type = "char"'
					     'GROUP BY `tagstr`') % ignore_projects
			else:
				query = ('SELECT tagstr, id FROM Asset '
					     'WHERE projectname="%s" AND retired = 0 '
					     'GROUP BY `tagstr`') % projectname
			tagstrs = sqh.execute(query)
			tags = {}
			for entry in tagstrs:
				if entry['tagstr']:
					tgs = entry['tagstr'].split('#')
					#if tgs:
					for t in [x.strip() for x in entry['tagstr'].split('#') if x]:
						tags.setdefault(t, [])
						tags[t].append(entry['id'])
			values = []
			for t, ids in tags.items():
				values.append({'count': len(ids), 'value': t})
			return sorted([x['value'] for x in values], key=lambda x: x.lower())

Tags = TagCache


_PRINT_QUERY_TIMING = True
whore = str.capitalize
class ProjectCache(object):
	__shared_state__ = {}
	_columnsxxxxxxxxx = _base.DEFAULT_PROJECT_COLUMNS

	projects            = {}
	projects_by_id      = {}
	active_projects     = None
	_more_projects_hack = None
	_testprojects       = None
	_project_config     = None
	_active_projects_with_tasks = None

	def __init__(self):
		self.__dict__ = self.__shared_state__
		tm = time.time()

		self.get_active_projects()
		self.project_dict = {}
		self._add_shit(self.active_projects)
		self._count_users = None
##		self.count('Sequence')
##		self.count('Shot')
##		self.count('Task')
##		self.count('User')

		tmm = time.time()-tm
		msg = 'CACHED QUERIES: %s sec' % round(tmm, 3)
		if tmm > 1: LOG.warn(msg)
		elif tmm > 0.5: LOG.important(msg)
		elif tmm > 0.1: LOG.info(msg)
		else: LOG.debug(msg)

	@property
	def project_config(self):
		if not self._project_config:
			import project as api_project
			self.__class__._project_config = api_project.ProjectConfig()
		return self._project_config

	def __getitem__(self, key):
		return self.__dict__[key]

	@classmethod
	def _add_shit(cls, projects):
		if not cls._project_config:
			import project as api_project
			cls._project_config = api_project.ProjectConfig()
		for p in projects:
			cnf = cls._project_config.projects
			if not cnf:
				print 'config empty 837e73'
			p['config'] = cnf.get(p['code'], cnf.get('default',{}))
			cls.projects[p['code']] = p
			cls.projects_by_id[p['id']] = p

	@classmethod
	def get(cls, code_or_id):
		if isinstance(code_or_id, CachedEntity):
			if code_or_id.entity_type=='Project':
				return code_or_id
			else:
				raise TypeError('code_or_id is CachedEntity, but not Project')

		from entitylist import Entity
		# hmm, so should we actually return Entity, or CachedEntity
		if isinstance(code_or_id, Entity):
			if code_or_id.entity_type=='Project':
				pass
			else:
				raise TypeError('code_or_id is Entity, but not Project')

		if not code_or_id:
			raise qshot.ArgumentError('No project code or id specified')

		import qshot.sql.model as m
		if isinstance(code_or_id, (dict, m.Project)):
			code_or_id = code_or_id['id']

		if code_or_id == 'Qvisten':
			# cheap hack: This project is used for displaying *all* assets that exist in Qshot
			return CONFIG.default_projects['qvisten_assets']

		id, code = (code_or_id, None) \
		    if isinstance(code_or_id, (int,long)) else (None, code_or_id)

		if id:
			if id not in cls.projects_by_id:
				result = _execute('Project',
				                  ('SELECT %s FROM Project WHERE id=%i') \
				                  % (', '.join(cls._columnsxxxxxxxxx), id),
				                  query_name = 'q::ProjectCache.get')
				if result:
					cls._add_shit(result)
				else:
					raise qshot.FindOneError('No project found')

			return cls.projects_by_id[id]

		elif code:
			if code in (CONFIG.default_projects['qvisten_assets']['code'],
			            CONFIG.default_projects['qvisten_characters']['code']):
				return CONFIG.default_projects[code]

			if code not in cls.projects:
				result = _execute('Project',
				                  "SELECT %s FROM Project WHERE code='%s'"\
				                  % (', '.join(cls._columnsxxxxxxxxx), code),
				                  query_name = 'q::ProjectCache.get')
				if result:
					cls._add_shit(result)
				else:
					if qshot.database_config.sqlite:
						import project
						return project.create_default_project()
					else:
						raise qshot.FindOneError('No project found')
			return cls.projects[code]
		raise ArithmeticError('Failed to figure out project')

	@classmethod
	def get_active_projects(cls, refresh=False):
		assert refresh in (True,False,None)
		"""Returns main data for projects projects with status *active*"""
		if not cls.active_projects or refresh:
			query = ('SELECT %s FROM Project'
			         ' WHERE  (status="active" OR (year=2017 AND status!="test") OR id=1180) AND retired=0'
			         ' ORDER BY name')% ', '.join(cls._columnsxxxxxxxxx)
			result = _execute('Project',  query,
			                  query_name = 'q::ProjectCache.get_active_projects')
			#cls.projects.update(dict((p['code'],p) for p in result))
			cls._add_shit(result)
			cls.active_projects = result
		return cls.active_projects

	@classmethod
	def get_active_projects_with_tasks(cls, refresh=False):
		"""Returns main columns for active projects that have tasks"""
		assert refresh in (True,False,None)
		_INCLUDE_BUNNY=("AND Project.code!='big_buck_bunny'",
		                "OR Project.code='big_buck_bunny'")[False]
		if not cls._active_projects_with_tasks or refresh:
			query = """SELECT %s
			    FROM project
			    INNER JOIN Task
			    ON Task.status NOT IN ('omt', 'fin')
			       AND Task.retired=0
			       AND Task.project_id=Project.id
			       AND (Project.status='active' %s)
			    GROUP BY Project.id
			    ORDER BY Project.name"""% (', '.join(cls._columnsxxxxxxxxx), _INCLUDE_BUNNY)
			cls._active_projects_with_tasks = _execute('Project', query,
			                                           query_name = 'q::ProjectCache.get_active_projects_with_tasks')


		for p in cls._active_projects_with_tasks:
			if p['id'] not in cls.projects:
				cls.projects[p['id']] = p

		return cls._active_projects_with_tasks


	def _get_more_projects_hack(self, refresh=False):
		if not self._more_projects_hack or refresh:
			query = '''SELECT %s FROM Project
			WHERE code IN ('pelle1','pelle2','solan','solan2','knutsen','kurt',
			              'kutoppen', 'rulletrappen', 'hakkebakke_pilot',
			              'knerten_03', 'hakkebakke','odd')
			ORDER BY name'''% ', '.join(self._columnsxxxxxxxxx)
			self.__class__._more_projects_hack =\
			    _execute('Project', query,
			             query_name = 'q::ProjectCache._get_more_projects_hack')
			self.projects.update(dict((p['code'],p) for p in self._more_projects_hack))
		return self._more_projects_hack


	def _get_testprojects(self, refresh=False):
		if not self._testprojects or refresh:
			query = ("SELECT %s FROM Project WHERE status = 'test' "
			         "AND retired!=1  ORDER BY name ") \
			         % ', '.join(self._columnsxxxxxxxxx)
			self.__class__._testprojects =\
			    _execute('Project', query,
			             query_name = 'q::ProjectCache._get_testprojects')
			self.projects.update(dict((p['code'],p) for p in self._testprojects))
		return self._testprojects


	def count(self, entity_type, refresh=False):
		if entity_type=='User':
			return self._count_users()
		query = '''
		SELECT  prj.id, COUNT(e.id) AS entity_count FROM {0} AS prj
		   LEFT JOIN %s AS e ON e.project_id = prj.id
		   WHERE e.status != 'omt'
		   GROUP BY  prj.id ORDER BY entity_count DESC'''.format(whore('Project'))
		key = 'count_' + entity_type.lower()
		if key not in self.__dict__ or refresh:
			result = db.execute(query % entity_type.lower(),
			                    query_name = 'q::ProjectCache.count')
			self.__dict__[key] = dict((e['id'], e['entity_count']) for e in result)
		return self.__dict__[key]


	def count_users(self, refresh=False):
		if not self._count_users:
			result = _execute(('SELECT Project_id AS id, COUNT(User_id) AS entity_count '
			                   'FROM `x_project_user` GROUP BY Project_id'),
			                  query_name = 'q::ProjectCache.count_users')
			self._count_users = dict((e['id'], e['entity_count']) for e in result)
		return self._count_users


class GigaCache(object):
	_data = {}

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
			querystr = ("SELECT {c} FROM {table} WHERE retired!=1 AND {c}!=''"
			            " AND {c} IS NOT NULL"
			            "{project_clause}"
			            " GROUP BY {c} ORDER BY {c} "
			            ).format(c=column, table=entity_type, project_clause=project_clause)

			result = sqh.execute(querystr)

			if column=='tagstr':
				# Quick hack. The tag class above is more detailed, but maybe this is all we need
				tags = []
				for t in result:
					if t['tagstr']:
						tags.extend(t['tagstr'].split(CONFIG.tag_separator))
				result = set(tags)
			else:
				result = set([x[column] for x in result])

			# Should check schema if result is strings
			if all([isinstance(x, basestring) for x in result]):
				result = [x for x in result if x.istitle() or x.title() not in result]
				result = sorted(result, key=lambda x: x.lower())

			cls._data[key] = {'data': result,
			                  'querystr': querystr,
			                  'time_query': round(time.time()-tm, 3)}
		return cls._data[key]['data']


if __name__=='__main__':
	#ShotCache.shots(409, scoped_session=True)
	shebang = {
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
	data

if __name__=='__main__':
	p = ProjectCache()
	for pp in p.projects.values():
		print pp
	bunny = p.get('big_buck_bunny')
	bunny = p.get('big_buck_bunny')

	print 'SEQS'
	seqs = SequenceCache.in_project(bunny.id)
	print seqs

	print 'SHOTS'
	shots = ShotCache.in_project(bunny.id)
	print shots

	print 'TAGS'
	print TagCache.get('Shot', bunny.id)
