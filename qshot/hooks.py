import qshot
from qshot.gui.main_config import _DEFAULT_PROJECTS

def before_set_project(project):
	"""Change which project will be set"""
	if qshot.LOCATION == 'animando':
		if project and 'elias' not in project['code']:
			project = _DEFAULT_PROJECTS['elias']
	return project


def projectcache_query_clauses(query):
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