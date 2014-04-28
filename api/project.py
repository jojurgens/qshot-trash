from qshot.api._base import _auto_session, m, UniqueNameError
import qshot.sql.helpers as sqh

@_auto_session
def create(code='', name='', commit=True, **kwargs):
	if not name:
		import qshot.lib.helpers as h
		name = code
		code = h.str_safe(code.lower())
	entity = m.Project(code=code, name=name, **kwargs)
	return entity


class ProjectCache(object):
	__shared_state__ = {'_active_projects': []}
	def __init__(self):
		self.__dict__ = self.__shared_state__

	# Todo: Invalidate cache when user:
	#   creates project
	#   changes status
	def get_active_projects(self, refresh=False):
		if not self._active_projects or refresh:
			_INCLUDE_BUNNY=("big_buck_XXXXbunny",'big_buck_bunnyXXXXX')['jj' in __file__]
			self._active_projects = sqh.execute(
			    """SELECT project.id, project.code, project.name, project.project_type
			    FROM project
			    INNER JOIN Task
			    ON Task.status NOT IN ('omt', 'fin')
			       AND Task.retired!=1
			       AND  Task.project_id=Project.id
			       AND (Project.status='active' OR Project.code='%s')
			    GROUP BY Project.id
			    ORDER BY Project.name"""% _INCLUDE_BUNNY)
			#return dict((p['code'], p) for p in projects)
		return self._active_projects