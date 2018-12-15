__all__ = ['find']
import time
import qshot
from qshot.sql import whore
import qshot.sql.model as m
import qshot.api as api
import qshot.config._stupid_gui_config as CONFIG2

import qshot.loggers
_LOGNAME = 'qshot.entities.project.find_project'
LOG = qshot.loggers.register_logger(_LOGNAME)
_PRINT_QUERY_TIMING = qshot.loggers.print_calls['startup']

def find_project(filters, extract=True, return_query=False, count_links=True,
                 caller='', query_name='', map_entity=None):
	"""Called by Project page - has some custom stupidity so can't just use api.find()"""
	LOG.important(unicode(filters))
	initial_args = locals().copy()
	query_name = query_name + ' > api.project.find_project'
	if return_query:
		raise Exception('return_query')

	query = m.Project.query().order_by(m.Project.code)
	filters = filters or {}
	expressions = []

	if filters:
		# TODO: refaactor this to not use expressions
		if filters.get('conditions'):
			ids = map(int, filters['conditions']['conditions'][0][2])
			expressions.append(m.Project.id.in_(ids))
		if filters.get('location'):
			l = filters['location'][0]
			if l == 'YouTube':
				expressions.append(m.or_(m.Project.youtube != None, m.Project.youtube != ''))
			elif l == 'Vimeo':
				expressions.append(m.or_(m.Project.vimeo != None, m.Project.vimeo != ''))
			elif l == 'Root Path Unknown':
				expressions.append(m.or_(m.Project.path_root==None, m.Project.path_root==''))
			elif l == 'Online Path Unknown':
				expressions.append(m.or_(m.Project.path_online==None, m.Project.path_online==''))
			elif l == 'Movie Path Unknown':
				expressions.append(m.or_(m.Project.path_movie==None, m.Project.path_movie==''))
			elif l == 'Root Path Changed':
				expressions.append(m.Project.path_movie_exists==False)
			elif l == 'Online Path Changed':
				expressions.append(m.Project.path_online_exists==False)
			elif l == 'Offline Path Changed':
				expressions.append(m.Project.path_offline_exists==False)
			elif l == 'Movie Path Changed':
				expressions.append(m.Project.path_movie_exists==False)
			elif l == 'Projects with Movies':
				expressions.append(m.or_(m.Project.path_movie!=None, m.Project.path_movie!=''))
			else:
				expressions.append(m.Project.path_root.like(l+':%'))

#			if filters
##		if filters['status'] != 'All':
##			query = query.filter(m.Project.status==filters['status'])

		for k in ('status', 'technique', 'project_type', 'year'):
			if filters.get(k):
				attr = getattr(m.Project, k)
				if len(filters[k])>1:
					expressions.append(attr.in_(filters[k]))
				else:
					expressions.append(attr==filters[k][0])

		if 'search_text' in filters:
			if 'text_search' in filters:
				raise ArithmeticError('search_text and text_search')
			filters['text_search'] = filters.pop('search_text')
		if filters.get('text_search'):# and len(filters['search_text'])>2:
			clauses, text = [], filters['text_search'].replace('*', '%')
			searchcolumns = ('name', 'client', 'agency',  'description', 'tag_str',
		              'crew_director', 'crew_art_director',
		              'path_root', 'path_online', 'path_movie')
			if len(text)<3:
				clauses.append(m.Project.name.like('{0}%'.format(text)))
			else:
				for k in searchcolumns:
					clauses.append(getattr(m.Project, k).like('%{0}%'.format(text)))
			expressions.append(m.or_(*clauses))
			'''Search the database. Searches for given text in the following fields:
		Name, Product/Client, Agency, Description, Tags, Director, Art Director,
		and path to Root, Online, and Movie.
		Press Esc to clear the search field.'''

	func = api._gui_find if map_entity else api.find
	projects = func('Project', query_name=query_name,
	                expressions=expressions)
	return projects

def find(*args, **kwargs):
	qshot.RAISE_HELL('renamed function find')
	return find_project(*args, **kwargs)
