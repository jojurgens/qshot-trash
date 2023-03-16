import time
import qshot
import qshot.api, qshot.api.project
from qshot.qsix import map2
from qshot.api import execute_query
from qshot.sql.model import Asset, Task
from qshot.sql.helpers import replace_sessions
from qshot.api.cache import ProjectCache2
from qshot import loggers
try:
	from ... import config as qclock_config
	from ...datatypes import ProjectData, TaskData, TaskGroupData
except:
	from qshot.apps.qclock import config as qclock_config
	from qshot.apps.qclock.datatypes import ProjectData, TaskData, TaskGroupData


TASKGROUP_QUERY = """
SELECT /* hello: 23djk028 */
	tgdef.version AS "version",
	IF(LENGTH(tg.category)>0, tg.category, tgdef.category_label) AS "category",
	tgdef.code AS tdef_code,
	tg.code AS tg_code,
	IF(LENGTH(tg.label)>0, tg.label, tgdef.label) AS "label",
	tgdef.number,
	/*tg.qshot_type AS taskgroup_type,
	tg.asset_type,
	tg.step,
	tg.ended,
	tg.id,
	tg.projectname AS _tg_projectname,*/
	prj.code AS _prj_projectname,
	tg.*
FROM
	taskgroup AS tg
	LEFT JOIN taskgroupdefault AS tgdef ON  tg.taskgroupdefault_id = tgdef.id
	LEFT JOIN project AS prj  ON  tg.project_id = prj.id
WHERE prj.id={project_id}
ORDER BY tgdef.category, tgdef.label
""".strip()

class Reader(object):
	_log = loggers.getLogger(__name__ + '.Reader')


	def get_projects(self, state='active'):
		"""Get list of projects for display in Activity window"""
		qs_projects = ProjectCache2.filter('status', 'active')

		# Separate QShot and none-Qshot projects. This isn't really supported in
		# the database while we swicth from Qore to TiffBiffen
		projects = []
		for prj in qs_projects:
			if prj.year is None or prj.year < 2022:
				continue
			data = prj.__dict__.copy()
			data['_is_qshot'] = prj.submenu.lower() != 'Qore'
			data['_is_active'] = prj.status == 'Active'
			data['icon'] = self._get_project_icon(data)
			projects.append(data)
		return map2(ProjectData, projects)

	def _get_project_icon(self, project):
		if project['_is_qshot']:
			return qshot.api.project.guess_project_icon(project)
		else:
			return qshot.api.project.guess_project_icon(project['name'])

	def get_taskgroups(self,
					   project, # type: ProjectData
					   active_only=False,
					   week=None,
					   user=None
					   ):
		"""Get list of taskgroups for display in Activity window"""
		self._log.debug('Fetch taskgroups for project {pp_code} ({pp_id})'
						.format(**project)) # type: ignore

		querystr = TASKGROUP_QUERY.format(project_id=project.pp_id)
		if qclock_config.PRINT_SQL_QUERIES:
			print(querystr)
		taskgroups = execute_query(querystr)

		taskgroups_dict = {}
		for tg in taskgroups:
			tg = TaskGroupData(tg)
			taskgroups_dict[tg._sortkey] = tg

		taskgroups_sorted = [taskgroups_dict[key]
							 for key in sorted(taskgroups_dict)]
		return taskgroups_sorted # type: dict[str, TaskData]

	def get_tasks(self,
				  project, # type: ProjectData | None
				  activity # type: TaskGroupData | None
				  ):
		"""Get list of tasks for display in Activity window"""
		# ToDo:
		#  Optimize this query
		#  Filter by assigned user, status etc
		#  Maybe cache results.
		tm  = time.time()
		replace_sessions()
		link_type = activity.tg_qshot_type

		query = Task.query(joined_load = [link_type.lower()])\
                    .filter(Task.project_id == project.pp_id,
			                Task.link_type == link_type,
			                Task.status != 'omt',
			                Task.step == activity.tg_step)\
			        .order_by(Task.code)

		assert qclock_config.REPLACE_UNKNOWN_ASSET_TYPE
		if str(activity.tg_asset_type).lower()=='prop':
			# Painful hack that has cost so much pain: All other asset types
			# (vehicles, setdress, etc) count as props
			query = query.join(Task.asset)\
                .filter(Asset.type.notin_(('char', 'set')))
		elif activity.tg_asset_type:
			query = query.join(Task.asset)\
                .filter(Asset.type==activity.tg_asset_type)

		tasks = query.all()
		#  Throw away SqlAlchemy objects, and only use the required data
		data = map2(TaskData, [t.extract() for t in tasks])

		self._log.debug('taskquery: %i tasks in %s sec' % (len(tasks), time.time()-tm))
		return data # type: list[TaskData]

	def get_recent_tasks(self, user_id):
		#self._log.debug(str(user_id))
		from qshot.apps.qclock.api.old import qshot_readers
		return qshot_readers.recent_tasks(user_id,
                                          query_name='App.api.get_recent_tasks')

	def get_user_tasks(self, user_id):
		#self._log.debug(str(user_id))
		from qshot.apps.qclock.api.old import qshot_readers
		return qshot_readers.user_tasks(user_id, query_name='App.api.get_user_tasks')