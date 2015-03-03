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
	_active_projects = []
	_active_projects2 = []
	_active_projects_with_tasks = []
	projects = {}
	_columns = ('Project.id', 'Project.code', 'Project.status', 'Project.path_root',
	            'Project.name', 'Project.project_type', 'Project.technique') # uc
	_INCLUDE_BUNNY=("", "OR Project.code='big_buck_bunny'")[False]

##	def __init__(self):
##		self.__dict__ = self.__shared_state__

	# Todo: Invalidate cache when user:
	#   creates project
	#   changes status

	@classmethod
	def get_active_projects(cls, refresh=False):
		"""Returns main columns for active projects, with tasks, silly man"""
		assert refresh in (True,False,None)
		_INCLUDE_BUNNY=("AND Project.code!='big_buck_bunny'",
		                "OR Project.code='big_buck_bunny'")[False]
		if not cls._active_projects or refresh:
			query = """SELECT %s
			    FROM project
			    INNER JOIN Task
			    ON Task.status NOT IN ('omt', 'fin')
			       AND Task.retired!=1
			       AND  Task.project_id=Project.id
			       AND (Project.status='active' %s)
			    GROUP BY Project.id
			    ORDER BY Project.name"""% (', '.join(cls._columns), _INCLUDE_BUNNY)
			cls._active_projects = sqh.execute(query)

		for p in cls._active_projects:
			if p['id'] not in cls.projects:
				cls.projects[p['id']] = p

		return cls._active_projects


	@classmethod
	def get_active_projects2(cls, refresh=False):#, include_projects_with_active_tasks=False):
		"""``get_active_projects`` only returns projects with tasks. This returns all projects that are active."""
		assert refresh in (True,False,None)
		_INCLUDE_BUNNY=("AND code!='big_buck_bunny'",
		                "OR code='big_buck_bunny'")[False]
		if not cls._active_projects2 or refresh:
			query = """SELECT %s
			    FROM project
			    WHERE Project.status = 'active' %s
			    GROUP BY Project.id
			    ORDER BY Project.name"""% (', '.join(cls._columns), _INCLUDE_BUNNY)
			cls._active_projects2 = sqh.execute(query)

		for p in cls._active_projects2:
			if p['id'] not in cls.projects:
				cls.projects[p['id']] = p

		return cls._active_projects2


	@classmethod
	def get_active_projects_with_tasks(cls, refresh=False):
		"""Returns main columns for active projects, with tasks, silly man"""
		assert refresh in (True,False,None)
		_INCLUDE_BUNNY=("AND Project.code!='big_buck_bunny'",
		                "OR Project.code='big_buck_bunny'")[False]
		if not cls._active_projects_with_tasks or refresh:
			query = """SELECT %s
			    FROM project
			    INNER JOIN Task
			    ON Task.status NOT IN ('omt', 'fin')
			       AND Task.retired!=1
			       AND  Task.project_id=Project.id
			       AND (Project.status='active' %s)
			    GROUP BY Project.id
			    ORDER BY Project.name"""% (', '.join(cls._columns), _INCLUDE_BUNNY)
			cls._active_projects_with_tasks = sqh.execute(query)

		for p in cls._active_projects_with_tasks:
			if p['id'] not in cls.projects:
				cls.projects[p['id']] = p

		return cls._active_projects_with_tasks


	@classmethod
	def get_project(cls, code_or_id):
		id,code = None, None
		if isinstance(code_or_id, (int,long)):
			id = code_or_id
		else:
			code = code_or_id

		if id:
			if id in cls.projects:
				return cls.projects[id]
			else:
				query = sqh.execute(('SELECT %s FROM Project WHERE id=%i') \
				                    % (', '.join(cls._columns), id))
				if query:
					cls.projects[id] = query[0]
				else:
					raise Exception('no matching project')

			return cls.projects[id]

		elif code:
			proj = [p for p in cls.projects.values() if p['code'] == code]
			if proj:
				assert len(proj)==1
				return proj[0]
			else:
				query = sqh.execute("SELECT  %s FROM Project WHERE code='%s'"\
				                    % (', '.join(cls._columns), code))
				assert len(query)==1
				cls.projects[query[0]['id']] = query[0]
				return query[0]
		raise ArithmeticError('Failed to figure out project')

	@classmethod
	def clear(cls):
		del(cls._active_projects[:],
		    cls._active_projects2[:],
		    cls._active_projects_with_tasks[:],
	        cls.projects[:])

if __name__=='__main__':
	pcache = ProjectCache
	get_active_projects            = pcache.get_active_projects()
	get_active_projects2           = pcache.get_active_projects2()
	get_active_projects_with_tasks = pcache.get_active_projects_with_tasks()
	solan2a = pcache.get_project('solan2')
	solan2b  = pcache.get_project(879)
	solan2c  = pcache.get_project('big_buck_bunny')
	solan2a