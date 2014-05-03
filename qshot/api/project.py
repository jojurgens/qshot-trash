from qshot.api._base import _auto_session, m, UniqueNameError
import qshot.sql.helpers as sqh
import qshot.config as CONFIG

@_auto_session
def create(code='', name='', commit=True, **kwargs):
	if not name:
		import qshot.lib.helpers as h
		name = code
		code = h.str_safe(code.lower())
	entity = m.Project(code=code, name=name, **kwargs)
	return entity


class ProjectCache(object):
	__shared_state__ = {'_active_projects': [], 'projects': {}}
	_columns = ('project.id', 'project.code', 'project.status',
	            'project.name', 'project.project_type')

	def __init__(self):
		self.__dict__ = self.__shared_state__

	# Todo: Invalidate cache when user:
	#   creates project
	#   changes status
	def get_active_projects(self, refresh=False):
		assert refresh in (True,False,None)
		if not self._active_projects or refresh:
			_INCLUDE_BUNNY=("big_buck_XXXXbunny",'big_buck_bunnyXXXXX')[CONFIG.IS_DEV]
			self._active_projects = sqh.execute(
			    """SELECT %s
			    FROM project
			    INNER JOIN Task
			    ON Task.status NOT IN ('omt', 'fin')
			       AND Task.retired!=1
			       AND  Task.project_id=Project.id
			       AND (Project.status='active' OR Project.code='%s')
			    GROUP BY Project.id
			    ORDER BY Project.name"""% (', '.join(self._columns), _INCLUDE_BUNNY))
			#return dict((p['code'], p) for p in projects)

		for p in self._active_projects:
			if p['id'] not in self.projects:
				self.projects[p['id']] = p

		return self._active_projects


	def get_project(self, code_or_id):
		id,code = None, None
		if isinstance(code_or_id, (int,long)):
			id = code_or_id
		else:
			code = code_or_id

		if id:
			if id in self.projects:
				return self.projects[id]
			else:
				query = sqh.execute(('SELECT project.id, project.code, '
				                     'project.name, project.project_type '
				                     'FROM Project WHERE id=%i') % id)
				if query:
					self.projects[id] = query[0]
				else:
					raise Exception('no matching project')

			return self.projects[id]

		elif code:
			proj = [p for p in self.projects.values() if p['code'] == code]
			if proj:
				assert len(proj)==1
				return proj[0]
			else:
				query = sqh.execute("SELECT  %s FROM Project WHERE code='%s'"\
				                    % (', '.join(self._columns), code))
				assert len(query)==1
				self.projects[query[0]['id']] = query[0]
				return query[0]
		raise('Failed to figure out project')

if __name__=='__main__':
	pcache = ProjectCache()
	pcache.get_active_projects()
	solan2a = pcache.get_project('solan2')
	solan2b  = pcache.get_project(879)
	solan2c  = pcache.get_project('big_buck_bunny')
	solan2a