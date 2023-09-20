from qshot.sql.model import Task
from qshot.sql.helpers import execute_query


querystr = """SELECT * FROM eventlog
WHERE table_id=17
AND created_at>'2023-09-07 00:00:00'
AND projectname='spermageddon'
AND USER='Fredrik'
AND attribute_name = 'bid_days'
AND entity_name NOT LIKE '%anim'
AND entity_name NOT LIKE '%layout'
"""
eventlog_entries = execute_query(querystr)

task_ids = sorted(set([ev['entity_id'] for ev in eventlog_entries]))
tasks = Task.find(Task.id.in_(task_ids))
tasks = {t.id: t for t in tasks}

current_values = {}

for ev in eventlog_entries: # ev = eventlog_entries[0]
	task = tasks[ev['entity_id']]
	current_values[task.id] = task.bid_days
	print('{taskname} {old} -> {new}'.format(taskname=task.code, old=task.bid_days, new=ev['new_value']))
	task.bid_days = ev['new_value']

task.commit()