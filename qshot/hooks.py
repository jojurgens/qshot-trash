import qshot
from qshot.config import default_projects

def before_set_project(project):
	"""Change which project will be set"""
	if qshot.LOCATION == 'animondo':
		if project and 'elias' not in project['code']:
			project = default_projects['elias']
	return project


def projectcache_query_clauses(query):
	if qshot.LOCATION == 'animondo':
		if 'WHERE' not in query:
			raise qshot.QueryError('No upper case WHERE in query string')
		query = query.replace('WHERE ', 'WHERE tag_str="animondo" AND ')
	return query
