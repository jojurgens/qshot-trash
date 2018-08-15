import time
import qshot
from qshot.sql import capitalize
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.configg.gui as CONFIG2

import qshot.loggers
_LOGNAME = 'qshot.entities.project.find'
LOG = qshot.loggers.register_logger(_LOGNAME)
_PRINT_QUERY_TIMING = qshot.loggers.print_calls['startup']

class CachedQueries(object):
	__shared_state__ = {}

	def __init__(self):
		self.__dict__ = self.__shared_state__
		tm = time.time()
		self.active_projects = None
		self.more_projects_hack = None
		self.testprojects = None
		self.get_active_projects()
		#self.get_more_projects_hack()

		self.count('Sequence')
		self.count('Shot')
		self.count('Task')
		self.count('User')

		tmm = time.time()-tm
		msg = 'CACHED QUERIES: %s sec' % round(tmm, 3)
		if tmm > 1: LOG.warn(msg)
		elif tmm > 0.5: LOG.important(msg)
		elif tmm > 0.1: LOG.info(msg)
		else: LOG.debug(msg)


	def __getitem__(self, key):
		return self.__dict__[key]


	def get_active_projects(self, refresh=False):
		if not self.active_projects or refresh:
			query = (('SELECT id, name, code, project_type, status, technique FROM %s '
			          'WHERE (status="active" AND retired=0) OR id IN (1001, 1000, 999)'
			          ' ORDER BY name') % capitalize('Project'))
			self.active_projects = sqh.execute(query, print_query=_PRINT_QUERY_TIMING,
			                                   caller='project.CachedQueries.get_active_projects')
		return self.active_projects


	def get_more_projects_hack(self, refresh=False):
		if not self.more_projects_hack or refresh:
			# 'solan2_animatic35',  'solan2_animatic2a', 'solan2_animatic2', 'solan2_animatic3',
			query = '''SELECT  id, name, code, status, project_type, technique FROM %s
			WHERE (code IN ('pelle1','pelle2','solan','solan2','knutsen','kurt',
			              'kutoppen', 'rulletrappen', 'hakkebakke_pilot',
			              'knerten_03', 'hakkebakke','odd', 'solan3',
			              'olsenbanden_2017', 'knerten_04','elias') or (year>2017 AND status!='active'))
			       AND retired=0
			ORDER BY Name''' % capitalize('Project')

			self.more_projects_hack =\
			    sqh.execute(query,
			                print_query=_PRINT_QUERY_TIMING,
			                caller='project.CachedQueries.get_more_projects_hack')
		return self.more_projects_hack


	def get_testprojects(self, refresh=False):
		if not self.testprojects or refresh:
			# 'solan2_animatic35',  'solan2_animatic2a', 'solan2_animatic2', 'solan2_animatic3',
			query = '''SELECT  id, name, code, status, project_type, technique FROM %s
			WHERE status='test' and retired!=1 ORDER BY Name''' % capitalize('Project')

			self.testprojects =\
			    sqh.execute(query, caller='project.CachedQueries.get_testprojects')
		return self.testprojects


	def count(self, entity_type, refresh=False):
		if entity_type=='User':
			return self._count_users()
		query = '''
		SELECT  prj.id, COUNT(e.id) AS entity_count FROM {0} AS prj
		   LEFT JOIN %s AS e ON e.project_id = prj.id
		   WHERE e.status != 'omt'
		   GROUP BY  prj.id ORDER BY entity_count DESC'''.format(capitalize('Project'))
		key = 'count_' + entity_type.lower()
		if key not in self.__dict__ or refresh:
			result = sqh.execute(query % entity_type.lower(),
			                     print_query=_PRINT_QUERY_TIMING,
			                     caller='project.CachedQueries.count')
			self.__dict__[key] = dict((e['id'], e['entity_count']) for e in result)
		return self.__dict__[key]


	def _count_users(self):
		result = sqh.execute(('SELECT Project_id AS id, COUNT(User_id) AS entity_count '
		                      'FROM `x_project_user` GROUP BY Project_id'),
		                     print_query=_PRINT_QUERY_TIMING,
		                     caller='project._count_users.count')
		self.count_user = dict((e['id'], e['entity_count']) for e in result)
		return self.count_user


def find(filters, extract=True, return_query=False, count_links=True, caller=''):
	LOG.debug('find - ' + unicode(filters))

	query = m.Project.query().order_by(m.Project.code)
	filters = filters or {}

	if filters:
		if filters.get('conditions'):
			ids = map(int, filters['conditions']['conditions'][0][2])
			query = query.filter(m.Project.id.in_(ids))
		if filters.get('location'):
			l = filters['location'][0]
			if l == 'YouTube':
				query = query.filter(m.or_(m.Project.youtube != None, m.Project.youtube != ''))
			elif l == 'Vimeo':
				query = query.filter(m.or_(m.Project.vimeo != None, m.Project.vimeo != ''))
			elif l == 'Root Path Unknown':
				query = query.filter(m.or_(m.Project.path_root==None, m.Project.path_root==''))
			elif l == 'Online Path Unknown':
				query = query.filter(m.or_(m.Project.path_online==None, m.Project.path_online==''))
			elif l == 'Movie Path Unknown':
				query = query.filter(m.or_(m.Project.path_movie==None, m.Project.path_movie==''))
			elif l == 'Root Path Changed':
				query = query.filter(m.Project.path_movie_exists==False)
			elif l == 'Online Path Changed':
				query = query.filter(m.Project.path_online_exists==False)
			elif l == 'Offline Path Changed':
				query = query.filter(m.Project.path_offline_exists==False)
			elif l == 'Movie Path Changed':
				query = query.filter(m.Project.path_movie_exists==False)
			elif l == 'Projects with Movies':
				query = query.filter(m.or_(m.Project.path_movie!=None, m.Project.path_movie!=''))
			else:
				query = query.filter(m.Project.path_root.like(l+':%'))

#			if filters
##		if filters['status'] != 'All':
##			query = query.filter(m.Project.status==filters['status'])

		for k in ('status', 'technique', 'project_type', 'year'):
			if filters.get(k):
				attr = getattr(m.Project, k)
				if len(filters[k])>1:
					query = query.filter(attr.in_(filters[k]))
				else:
					query = query.filter(attr==filters[k][0])

		if 'search_text' in filters:
			if 'text_search' in filters:
				raise ArithmeticError('search_text and text_search')
			filters['text_search'] = filters.pop('search_text')
		if filters.get('text_search'):# and len(filters['search_text'])>2:
			clauses, text = [], filters['text_search'].replace('*', '%')
			columns = ('name', 'client', 'agency',  'description', 'tag_str',
		              'crew_director', 'crew_art_director',
		              'path_root', 'path_online', 'path_movie')
			if len(text)<3:
				clauses.append(m.Project.name.like('{0}%'.format(text)))
			else:
				for k in columns:
					clauses.append(getattr(m.Project, k).like('%{0}%'.format(text)))
			query = query.filter(m.or_(*clauses))
			'''Search the database. Searches for given text in the following fields:
		Name, Product/Client, Agency, Description, Tags, Director, Art Director,
		and path to Root, Online, and Movie.
		Press Esc to clear the search field.'''

	#sqh.print_query(query)
	if return_query:
		return query

	projects = query.all()

	if count_links:
		pprojects = []
		#for i, p in enumerate(projects):
		pprojects = [p.extract() for p in projects]

		# CachedQueries must be called AFTER main query, due to session.commit
		# todo: isn't shit already cached?
		cached_queries = CachedQueries()

		for p in pprojects:
			for typ in ('sequence', 'shot', 'task'):
				p['count_'+typ] = cached_queries['count_'+typ].get(p['id'], 0)
			p['count_user'] = cached_queries.count_user.get(p['id'], 0)


	return pprojects

if __name__=="__main__":
	pcache = CachedQueries()
	pcache.get_active_projects()
	pcache.get_more_projects_hack()
	pcache.get_testprojects()