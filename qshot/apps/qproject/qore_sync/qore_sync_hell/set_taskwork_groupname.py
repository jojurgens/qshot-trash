QUERY = """
SELECT
		IF (LENGTH(TaskGroup.category) > 0,
			TaskGroup.category,
			TaskGroupDefault.category_label
		) AS "taskgroup.category",
		IF (LENGTH(TaskGroup.label) > 0,
			TaskGroup.label,
			TaskGroupDefault.label
		) AS "taskgroup.label",
		TaskGroupDefault.number AS "tdef.number",
		TaskGroup.id            AS "taskgroup.id",

		TaskWork.id,
		TaskWork.code,
		TaskWork.name

	FROM TaskWork
		LEFT OUTER JOIN Task             ON TaskWork.task_id              = Task.id
		LEFT OUTER JOIN TaskGroup        ON TaskWork.taskgroup_id         = TaskGroup.id
		LEFT OUTER JOIN TaskGroupDefault ON TaskGroup.taskgroupdefault_id = TaskGroupDefault.id

	WHERE taskgroup_name='' OR taskgroup_name IS NULL
	ORDER BY TaskWork.date
"""

from qshot.sql.helpers import execute_query
taskworks = execute_query(QUERY)
statements = []

for tw in taskworks:
	taskgroup_name = '%s / %s' % (tw['taskgroup.category'], tw['taskgroup.label'])
	taskgroup_name = taskgroup_name.replace('\n', ' ').replace('\r', ' ')[:254]
	stmnt = ("UPDATE TaskWOrk SET taskgroup_name='%s' WHERE id=%i;"
			 % (taskgroup_name, tw['id']))
	print(stmnt)


"""
UPDATE taskwork
SET projectname='ferie_fravaer', project_id=1630, taskgroup_name=''
WHERE project_id IS NULL AND retired=0 AND CODE LIKE 'Ferie, syk%'
"""