import time
import qshot
from qshot.sql import whore
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.configg.gui as CONFIG2
_PRINT_QUERY_TIMING = CONFIG2.print_calls['startup']

import qshot.loggers
_LOGNAME = 'qshot.entities.project.find'
_CRITICAL = qshot.loggers.register_logger(_LOGNAME).critical




def find(filters, extract=True, return_query=False, count_links=True, caller=''):
	_CRITICAL(unicode(filters))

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

	if projects and count_links:
		print 'PROJECT.FIND conutn disabled'
		for p in projects:
			for typ in ('sequence', 'shot', 'task'):
				p['count_'+typ] = 666
		p['count_user'] = 666 # huh?
		pprojects = []
		#for i, p in enumerate(projects):
		#pprojects = [p.extract() for p in projects]

##		import qshot.api.cache as api_cache
##		pcache = ProjectCache()
##		count
##
##		for p in pprojects:
##			for typ in ('sequence', 'shot', 'task'):
##				p['count_'+typ] = cached_queries['count_'+typ].get(p['id'], 0)
##			p['count_user'] = cached_queries.count_user.get(p['id'], 0)


	return [p.extract() for p in projects]