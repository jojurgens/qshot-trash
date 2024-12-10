import os
from qshot import api
import qshot.icons2 as qicons
from qshot.sql.helpers import _sq_exe


def fetch_projects(active_only=False, department=None):
	where_department = where_active = ''
	if department is not None:
		where_department = ' AND prj.department = {dep}'.format(dep=int(department))
	if active_only:
		where_active = ' AND prj.status="active"'
	querystr = ("""
		SELECT prj.id, prj.code, prj.name, prj.project_type, prj.status, prj.department, prj.brand
		FROM
			taskgroup AS tg
		LEFT JOIN project AS prj ON  tg.project_id = prj.id
		WHERE tg.project_id IS NOT NULL AND tg.retired=0{where_department}{where_active}
		GROUP BY prj.id"""
    ).format(**locals())

	#if active_only:
	#	querystr = querystr.replace('AND tg.retired=0', "AND status='active' AND tg.retired=0")

	projects = _sq_exe(querystr)
	for project in projects:
		projectname = project['code']
		icon = api.project.get_project_icon(project)
		if not icon:
			if 'kardemomme' in projectname.lower():
				icon = api.project.get_project_icon({'code': 'kardemommeby'})
			elif 'kutoppen' in projectname.lower():
				icon = api.project.get_project_icon({'code': 'kutoppen'})
			elif 'aukrust' in projectname.lower():
				icon = api.project.get_project_icon({'code': 'aukrust'})
			else:
				icon = qicons.shotgun.Project
		if icon:
			project['icon'] = icon.QIcon

	return projects

def fetch_users(active_only, department=None):
	"""
	Fetches user data, optionally filtered by activity status and project department.
	"""
	base_where = " WHERE TaskWork.retired=0"
	activity_where = " AND User.active=1" if active_only else ""
	department_where = ""

	if department is not None:
		department_where = " AND Project.department = {dep}".format(dep=int(department))

	querystr = """
	SELECT
		User.id AS id,
		User.shortname AS code,
		User.shortname AS name
	FROM TaskWork
	LEFT JOIN Project ON TaskWork.project_id = Project.id
	LEFT JOIN User ON TaskWork.user_id = User.id
	{base_where}{activity_where}{department_where}
	GROUP BY User.id
	ORDER BY User.shortname
	""".format(
		base_where=base_where,
		activity_where=activity_where,
		department_where=department_where
	).strip()

	return _sq_exe(querystr)


def fetch_taskgroups(ended=False, department=None):
	base_where = ' AND ended=0' if not ended else ''
	dept_where = ''
	if department is not None:
		dept_where = ' AND Project.department = {dep}'.format(dep=int(department))

	querystr = """
	SELECT
		TaskGroupDefault.`number`,
		SUBSTRING_INDEX(TaskGroupDefault.category, ' ', 1) AS "category_number",
		IF ( LENGTH(TaskGroup.category) > 0,
			TaskGroup.category,
			TaskGroupDefault.category_label ) AS "taskgroup_category",
		IF ( LENGTH(TaskGroup.label) > 0,
			TaskGroup.label,
			TaskGroupDefault.label ) AS "taskgroup_label",
		TaskGroup.id AS "id",
		TaskGroup.ended AS "ended"
	FROM TaskWork
	JOIN TaskGroup ON TaskWork.taskgroup_id = TaskGroup.id
	JOIN Project ON TaskWork.project_id = Project.id
	JOIN TaskGroupDefault ON TaskGroup.taskgroupdefault_id = TaskGroupDefault.id
	WHERE TaskWork.retired=0{ended}{dept}
	GROUP BY TaskWork.taskgroup_id
	ORDER BY taskgroup_category, taskgroup_label
	""".format(ended=base_where, dept=dept_where).strip()

	if os.getenv('QSHOT_SQLITE'):
		# Need to use Python 3.11 here for IF statement to work
		querystr = """
		SELECT
			TaskGroupDefault.`number`,
			TaskGroupDefault.category_number AS "category_number",
			TaskGroupDefault.category_label AS "taskgroup_category",
			TaskGroupDefault.label AS "taskgroup_label",
			TaskGroup.id AS "id",
			TaskGroup.ended AS "ended"
		FROM TaskWork
		JOIN TaskGroup ON TaskWork.taskgroup_id = TaskGroup.id
		JOIN Project ON TaskWork.project_id = Project.id
		JOIN TaskGroupDefault ON TaskGroup.taskgroupdefault_id = TaskGroupDefault.id
		WHERE TaskWork.retired=0{ended}{dept}
		GROUP BY TaskWork.taskgroup_id
		ORDER BY taskgroup_category, taskgroup_label
		""".format(ended=base_where, dept=dept_where).strip()

	all_groups = _sq_exe(querystr)

	groups = {}
	for gr in all_groups:
		key = (gr['number'], gr['taskgroup_category'], gr['taskgroup_label'])
		if key not in groups:
			groups[key] = gr.copy()
			groups[key]['id'] = []
			groups[key]['groupColumn'] = u'{category_number} {taskgroup_category}'.format(**gr)
			groups[key]['code'] = groups[key]['name'] = (
				u'{number}: {taskgroup_label}'.format(**gr)
			)
		groups[key]['id'].append(gr.pop('id'))
	result = []
	for k in sorted(groups.keys()):
		result.append(groups[k])
	return result

def taskgroup_condition(slected):

	# FixMe: Filter key, for eample user_id in qshot.entities.taskwork.page.taskwork_sidebar.UserBox
	ids = []
	for entry in slected:
		if entry and entry['id']:
			ids.extend(entry['id'])

	if ids:
		return {
			'operator': 'all',
			'conditions': [['taskgroup_id', 'is', ids]],
			'_hello': 'lk20230peikow3',
		}
