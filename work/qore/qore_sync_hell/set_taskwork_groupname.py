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
		TaskGroupDefault.category AS "tdef.category",
		TaskGroup.id            AS "taskgroup.id",


		TaskWork.id,
		TaskWork.code,
		TaskWork.name,
		TaskWork.taskgroup_name

	FROM TaskWork
		LEFT OUTER JOIN Task             ON TaskWork.task_id              = Task.id
		LEFT OUTER JOIN TaskGroup        ON TaskWork.taskgroup_id         = TaskGroup.id
		LEFT OUTER JOIN TaskGroupDefault ON TaskGroup.taskgroupdefault_id = TaskGroupDefault.id

	ORDER BY TaskWork.date
"""
import sys
sys.path.append(r'C:\qvisten_pipeline\QSHOT\qshot-beta')
from qshot.sql.helpers import execute_query

def main():
	taskworks = execute_query(QUERY)

	for tw in taskworks:
		#taskgroup_name = '%s %s / %s' % (tw['taskgroup.category'], tw['taskgroup.label'])
		taskgroup_name = (
				'%s %s / %s (%s)'
				% ((tw['tdef.category'] or '').split(' ')[0],
				   (tw['taskgroup.category'] or '?'),
				   (tw['taskgroup.label'] or '?'),
				   (tw['tdef.number'] or '?')))

		taskgroup_name = taskgroup_name.replace('\n', ' ').replace('\r', ' ')[:254]  # old: %s" , tw['taskgroup_name'].replace('\r', ' --- '))
		stmnt = ("UPDATE TaskWork SET taskgroup_name='%s' WHERE id=%i;"
				 % (taskgroup_name, tw['id']))
		if tw['taskgroup_name'] != taskgroup_name:
			print(stmnt)
			execute_query(stmnt)

if __name__=='__main__':
	import time
	while True:
		main()
		print('Done, sleeping')
		time.sleep(600)