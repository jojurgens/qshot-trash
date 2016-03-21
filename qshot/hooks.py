import qshot
from qshot.config import default_projects

def before_set_project(project):
	return project
	"""Change which project will be set"""
	if qshot.LOCATION == 'animando':
		if project and 'elias' not in project['code']:
			project = default_projects['elias']
	return project


def projectcache_query_clauses(query):
	return query
	if qshot.LOCATION == 'animando':
		if 'WHERE' not in query:
			raise qshot.QueryError('No upper case WHERE in query string')
		query = query.replace('WHERE ', 'WHERE tag_str="animando" AND ')
	return query

def project_query(query, filters):
	import qshot.sql.model as m
	if qshot.LOCATION == 'animando':
		query = query.filter(m.Project.tag_str=='animando')
	return query