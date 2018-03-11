from qshot.sql.model import Task
from qshot.sql.events import EventLog
from qshot.sql.helpers import execute, print_query
import qshot.sql.events
qshot.sql.events.NO_EVENTS2 = True

QUERY = ("SELECT user, created_at, created_by FROM EventLog "
         "WHERE entity_type='task' AND entity_id=%i "
         "AND attribute_name='status' ORDER BY id DESC LIMIT 1")
#PROJECTS = ['olsenbanden_2016','big_buck_bunny','test_project']
PROJECTS = ['solan2']

if __name__=='__main__':
	tasks = Task.query().filter(Task.projectname.in_(PROJECTS),
		                        Task.status_changed==None,
		                        Task.step=='textless',
		                        ~Task.status.in_(['','wtg']))
	print_query(tasks)
	tasks = tasks.all()
	print len(tasks), 'tasks\n'

	for i, t in enumerate(tasks):
		print i, t
		events = execute(QUERY % t.id, precommit=qshot.NOCOMMIT)
		print len(events), QUERY
		if events:
			t.status_changed = events[0]['created_at']
			print '%i of %i' % (i+1, len(tasks))
			try:
				print t, events[0]['created_at']
			except:
				print events[0]['created_at']
	Task.commit()

"""
QUERY = ("SELECT user, created_at, created_by FROM EventLog "
         "WHERE entity_type='task' AND entity_id=%i "
         "AND attribute_name='status' ORDER BY id")# DESC LIMIT 1")

tasks = Task.find(Task.projectname.in_(['odd','elias','hakkebakke']),
                  Task.status.in_(['','wtg']))
print len(tasks), 'tasks\n'
for i, t in enumerate(tasks):
	events = execute(QUERY % t.id, precommit=qshot.NOCOMMIT)
	if len(events)==1:
		t.status_changed = None#events[0]['created_at']
		print '%i of %i' % (i+1, len(tasks))
		try:
			print t, events[0]['created_at']
		except:
			print events[0]['created_at']
Task.commit()
"""
