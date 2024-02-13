import os
from qshot import api
import qshot.icons2 as qicons
from qshot.sql.helpers import _sq_exe


def fetch_projects(active_only=False):
	querystr = """
SELECT prj.id, prj.code, prj.name, prj.project_type, prj.status, prj.department, prj.brand
FROM
	taskgroup AS tg
LEFT JOIN project AS prj ON  tg.project_id = prj.id
WHERE tg.project_id IS NOT NULL AND tg.retired=0
GROUP BY prj.id"""
	if active_only:
		querystr = querystr.replace('AND tg.retired=0', "AND status='active' AND tg.retired=0")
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

def fetch_users(active_only):
	if active_only:
		users = _sq_exe(
			"SELECT id, shortname, shortname as code, shortname as name"
			" FROM User"
			" WHERE retired=0 AND active=1 AND shortname>''  ORDER BY shortname"
		)
	else:
		users = _sq_exe(
			"SELECT user_id AS id, username, username AS code, username as name"
			" FROM TaskWork"
			" WHERE retired=0 AND shortname>''  GROUP BY user_id  ORDER BY username"
		)
	return users


def fetch_taskgroups(ended=False):
	if 0:
		from qshot.sql.model import TaskGroup, TaskGroupDefault, TaskWork
		ended_condition = TaskGroup.ended == 0 if not ended else None

		query = session.query(
			TaskGroupDefault.number.label("number"),
			func.substring_index(TaskGroupDefault.category, ' ', 1).label("category_number"),
			case(
				[
					(func.length(TaskGroup.category) > 0, TaskGroup.category),
					],
				else_=TaskGroupDefault.category_label
				).label("taskgroup_category"),
			case(
				[
					(func.length(TaskGroup.label) > 0, TaskGroup.label),
					],
				else_=TaskGroupDefault.label
				).label("taskgroup_label"),
			TaskGroup.id.label("id"),
			TaskGroup.ended.label("ended"),
		).join(
			TaskGroup, TaskWork.taskgroup_id == TaskGroup.id
		).join(
			TaskGroupDefault, TaskGroup.taskgroupdefault_id == TaskGroupDefault.id
		).filter(
			TaskWork.retired == 0,
			*([ended_condition] if ended_condition is not None else [])
		).group_by(
			TaskWork.taskgroup_id
		).order_by(
			"taskgroup_category", "taskgroup_label"
		)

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

	TaskGroup.id            AS "id",
	TaskGroup.ended         AS "ended"

	FROM TaskWork
	JOIN TaskGroup         ON Taskwork.taskgroup_id = TaskGroup.id
	JOIN TaskGroupDefault  ON TaskGroup.taskgroupdefault_id   = TaskGroupDefault.id

	WHERE TaskWork.retired=0 {ended}
	GROUP BY Taskwork.taskgroup_id
	ORDER BY taskgroup_category, taskgroup_label
	""".strip().format(ended=' AND ended=0' if not ended else '')

	if os.getenv('QSHOT_SQLITE'):
		# FixMe 2024:  TaskGroupDefault.category_number has been set, right?
		# Need to use Python 3.11 here for IF statement to work
		querystr = """SELECT
	       TaskGroupDefault.`number`,
	       TaskGroupDefault.category_number AS "category_number",
           TaskGroupDefault.category_label AS "taskgroup_category",
	       TaskGroupDefault.label AS "taskgroup_label",
	       TaskGroup.id AS "id", TaskGroup.ended AS "ended"
	       FROM TaskWork
	       JOIN TaskGroup         ON Taskwork.taskgroup_id = TaskGroup.id
	       JOIN TaskGroupDefault  ON TaskGroup.taskgroupdefault_id   = TaskGroupDefault.id
	       WHERE TaskWork.retired=0 {ended}
	       GROUP BY Taskwork.taskgroup_id
	       ORDER BY taskgroup_category, taskgroup_label
	       """.strip().format(ended=' AND ended=0' if not ended else '')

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