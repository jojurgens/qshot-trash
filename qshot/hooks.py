import qshot
from qshot.config import default_projects as _default_projects

#def override_set_project(project):
def before_set_project(project):
	return project
	"""Change which project will be set"""
	if qshot.LOCATION == 'animondo':
		if project and 'elias' not in project['code']:
			project = _DEFAULT_PROJECTS['elias']
	return project

#def override_projectcache_query_clauses(query):
def projectcache_query_clauses(query):
	return query
	if qshot.LOCATION == 'animondo':
		if 'WHERE' not in query:
			raise qshot.QueryError('No upper case WHERE in query string')
		query = query.replace('WHERE ', 'WHERE tag_str="animondo" AND ')
	return query
