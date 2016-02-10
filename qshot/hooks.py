import qshot
from qshot.gui.main_config import _DEFAULT_PROJECTS

def before_set_project(project):
	"""Change which project will be set"""
	if qshot.LOCATION == 'animondo':
		if project and 'elias' not in project['code']:
			project = _DEFAULT_PROJECTS['elias']
	return project


def projectcache_query_clauses(query):
	if qshot.LOCATION == 'animondo':
		if 'WHERE' not in query:
			raise qshot.QueryError('No upper case WHERE in query string')
		query = query.replace('WHERE ', 'WHERE tag_str="animondo" AND ')
	return query
