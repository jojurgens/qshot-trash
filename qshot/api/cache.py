import time
import qshot
import qshot.config as CONFIG
from qshot.loggers import TIMING_QUERY
import qshot.api.db as db


class Sequence(object):
	_projects = {}

	def clear(self):
		self._projects.clear()

	@classmethod
	def sequences(class_, project_id=None, scoped_session=True):
		tm = time.time()
		if project_id not in class_._projects:
			query_str = ('SELECT code, title, _thumbnail, status from Sequence '
			             'WHERE project_id=%i AND retired!=1 ORDER BY code' % project_id)
			seqs = sqh.execute(query_str, scoped_session=scoped_session)
			for q in seqs:
				q['entity_type'] = 'Sequence'
				q['project_id'] = project_id
			class_._projects[project_id] = seqs
		TIMING_QUERY.append('20ak1 sequences %s' % round(time.time()-tm, 3))
		return class_._projects[project_id]


class Shot(object):
	_projects = {}
	_projects_by_sequence = {}

	def clear(self):
		self._projects.clear()

	@classmethod
	def shots(class_, project_id=None, sequence_id=None, scoped_session=True):
		import qshot.sql.helpers as sqh
		tm = time.time()
		if project_id not in class_._projects:
			tm = time.time()
			query_str = ('SELECT code, title, seqname, sequence_id, status from Shot '
			             'WHERE project_id=%i AND retired!=1 '
			             'ORDER BY code') % project_id
			shots = sqh.execute(query_str, scoped_session=scoped_session)
			#print 'SHOT CACHE: %s sec (%i shots)' % (round(time.time()-tm, 3), len(shots))
			for s in shots:
				s['entity_type'] = 'Shot'
				s['project_id'] = project_id
			class_._projects[project_id] = shots
		TIMING_QUERY.append('20ak2 Shot %s' % round(time.time()-tm, 3))

		return class_._projects[project_id]


def ApiCacheThread(parent, entity_type, project_id):
	from qshot.qt import QtCore
	class ApiCacheThread(QtCore.QThread):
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
##	app = QtGui.QApplication([])
##	shotthread = ApiCacheThread(None, 'Shot', 409)
##	shotthread.found_entities.connect(doodah)
##	shotthread.start()
##	app.exec_()
##	#ss = ShotCache.shots(409)
##	#ss
####	# todo: move version_latest to queryset
####	shots = find(project='rulletrappen', master_versions='render')
####	for s in shots:
####		print s, s.edit_in, s.edit_out, s.version_latest



class Tags(object):
	_tags = {}

	@classmethod
	def get(class_, entity_type, project_id, refresh=False):
		class_._tags.setdefault(entity_type, {})
		if 	project_id not in class_._tags or refresh:
			class_._tags[project_id] = class_.get_tags(entity_type, project_id)
		return class_._tags[project_id]

	@classmethod
	def get_tags(class_, entity_type, project_id):
		tm = time.time()
		import qshot.sql.helpers as sqh
		#global TAGS
		#TAGS = TAGS[:]
		tm = time.time()
		_tags_query = sqh.execute(("SELECT tagstr FROM Shot "
	                               "WHERE project_id='%s' AND retired!=1 "
	                               "GROUP BY tagstr") % project_id)
		tags = []
		for t in _tags_query:
			if t['tagstr']:
				tags.extend(t['tagstr'].split(CONFIG.tag_separator))

		class_._tags.setdefault(entity_type, {})
		class_._tags[entity_type][project_id] = sorted(set(tags))

		TIMING_QUERY.append('20ak3 Tags %s' % round(time.time()-tm, 3))
		return class_._tags[entity_type][project_id]

	@classmethod
	def add(class_, entity_type, project_id, tags):
		class_._tags[entity_type][project_id].extend(tags)
		class_._tags[entity_type][project_id] = sorted(set(class_._tags[project_id]))
		return class_._tags[entity_type][project_id]

_PRINT_QUERY_TIMING = True
whore = str.capitalize
class Projects(object):
	__shared_state__ = {}
	columns = 'id, name, code, project_type, status, technique'

	all = {}
	active_projects = None
	more_projects_hack = None

	def __init__(self):
		self.__dict__ = self.__shared_state__
		tm = time.time()
		self.project_config = ProjectConfig()

		self.get_active_projects()
		self.get_more_projects_hack()

		self.project_dict = {}
		cnf = self.project_config.projects
		for p in self.active_projects + self.more_projects_hack:
			self.project_dict[p['code']] = p
			p['config'] = cnf.get(p['code'], cnf['default'])

##		self.count('Sequence')
##		self.count('Shot')
##		self.count('Task')
##		self.count('User')
		print('CACHED PROJECT QUERIES: %s' % (time.time()-tm))


	def __getitem__(self, key):
		return self.__dict__[key]

	def get(self, code):
		#key = 'code' if isinstance(code, basestring) else 'id'
		if code not in self.all:
			query = "SELECT %s FROM Project WHERE %s='%s'" % (self.columns, 'code', code)
			result = db.execute(query,
			                    print_timing=_PRINT_QUERY_TIMING,
			                    caller='project.CachedQueries.get',
			                    entity_type='Project',
			                    fittesmerter=True)
			assert len(result) == 1
			self.all[result[0]['code']] = result[0]
			return result[0]
		return self.all[code]

	def get_active_projects(self, refresh=False):
		if not self.active_projects or refresh:
			query = ('SELECT %s FROM Project WHERE status="active" ORDER BY name'\
			         % self.columns)
			result = db.execute(query, print_timing=_PRINT_QUERY_TIMING,
			                    caller='project.CachedQueries.get_active_projects',
			                    entity_type='Project',
			                    fittesmerter=True)
			self.all.update(dict((p['code'],p) for p in result))
			self.__class__.active_projects = result
		return self.active_projects


	def get_more_projects_hack(self, refresh=False):
		if not self.more_projects_hack or refresh:
			query = '''SELECT %s FROM Project
			WHERE code IN ('pelle1','pelle2','solan','kurt','kutoppen',
			              'knerten_02','knerten_03',
			              'rulletrappen', 'hakkebakke_pilot',
			              'kongsberg','kongsbeg_dc','konsgberg_uae'
			              'goretex_lucywalker'
			              'big_buck_bunny', 'assetlib')
			ORDER BY name'''% self.columns
			self.__class__.more_projects_hack =\
			    db.execute(query,
			                print_timing=_PRINT_QUERY_TIMING,
			                caller='project.CachedQueries.get_more_projects_hack',
			                entity_type='Project',
			                fittesmerter=True)
			self.all.update(dict((p['code'],p) for p in self.more_projects_hack))
		return self.more_projects_hack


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
			                    print_query=_PRINT_QUERY_TIMING,
			                    caller='project.CachedQueries.count')
			self.__dict__[key] = dict((e['id'], e['entity_count']) for e in result)
		return self.__dict__[key]


	def _count_users(self):
		result = db.execute(('SELECT Project_id AS id, COUNT(User_id) AS entity_count '
		                     'FROM `x_project_user` GROUP BY Project_id'),
		                    print_query=_PRINT_QUERY_TIMING,
		                    caller='project._count_users.count')
		self.count_user = dict((e['id'], e['entity_count']) for e in result)
		return self.count_user


class ProjectConfig(object):
	projects = {}
	all = {}
	def __init__(self, ids=None):
		result = db.execute("SELECT * FROM config WHERE entity_type='Project'",
		                    print_timing=True,
		                    caller='ProjectConfig')
		for i, res in enumerate(result):
			if res['datatype'] == 'int':
				res['value'] = int(res['value'])
			if res['datatype'] == 'bool':
				res['value'] = res['value'] == 1
			if res['datatype'] == 'list':
				res['value'] = res['value'].split('#')
			self.__class__.all = result

		for res in result:
			pname = res['code'] or 'default'
			self.__class__.projects.setdefault(pname, {})
			self.__class__.projects[pname][res['key']] = res['value']

	@classmethod
	def get(self, projectname, key, default=qshot.NO_VALUE):
		value = self.projects.get(projectname, {}).get(key)
		if not value:
			if default != qshot.NO_VALUE:
				return default
			return self.projects['default'][key]
		return value


if __name__=='__main__':
	shot = Shot.shots(409, scoped_session=True)
	pc = ProjectConfig([409,408])
	p = Projects()
	p.get('test_project')
	p
