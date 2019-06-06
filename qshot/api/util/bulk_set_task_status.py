"""
Quick and dirty hack to create *all* non-existent tasks on given project/entity type
"""
import sys
sys.path.append(r'c:\qvisten_pipeline\qshot-dev')
from qshot.api.find import find
from qshot.api.task import create_task
from qshot.config.tasks import get_steps
from qshot.sql.model import Task,TABLES, or_
from qshot.sql.helpers import print_query

ENTITY_TYPE = 'Shot'
PROJECT_ID = 1003
ENTITY_IDS = []

if __name__=='__main__':
	task_query = (Task.query(Task)
	                  .filter(or_(Task.status=='', Task.status==None))
	                  .order_by(Task.code, Task.status))
	if ENTITY_IDS:
		col = getattr(Task, ENTITY_TYPE.lower()+'_id')
		task_query = task_query.filter(col.in_(ENTITY_IDS))
	else:
		task_query = task_query.filter(Task.project_id==PROJECT_ID)

	join_col = getattr(Task, ENTITY_TYPE.lower())
	task_query = task_query.join(join_col)

	rel_status_col = getattr(TABLES[ENTITY_TYPE], 'status', None)
	if rel_status_col is not None:
		task_query = task_query.filter(rel_status_col!='omt')

	print_query(task_query)
	tasks = task_query.all()

	for t in tasks:
		print('Updating %s' % t)
		t.status = 'wtg'

	raw_input('Press Enter to save %i tasks\n' % len(tasks))
	tasks[0].commit()