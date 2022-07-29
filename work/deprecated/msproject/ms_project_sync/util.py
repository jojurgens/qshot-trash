from __future__ import print_function
import sys
sys.path.append(r'c:\qvisten_pipeline\qshit-dev')
from qshot.entities.task.task_dependencies import parent_task, STEPS
import app as _app
import sync
from config import ms_colname
# Todo: make the various parts of this work on their own, without needing the app


#ms_task_names =
##ms_tasks = app.ms_tasks
##qs_tasks = app.qs_tasks
##NO_ID = []
##
###all_ms_tasks = app.ms_tasks.values() + app.tasklist.ms_task_orphans.values()

# get ALL Qshot

def parent_task(all_tasks, this_task):
	# Find all tasks assigned to same entity as this_task
	all_tasks = [t for t in all_tasks if t['entity']==this_task['entity']]

	# Get the step config for this_task
	this_step = STEPS.get(this_task['step'])
	if not this_step:
		return None

	parent_tasks = [t for t in all_tasks if t['step'] == this_step['parent']]

	if not parent_tasks and STEPS[this_step['code']]['parent'] is not None:
		parent_tasks = [t for t in all_tasks if t['step'] == STEPS['default']['code']]

	if not parent_tasks:
		return None

	parent = parent_tasks[0]
	if parent is this_task:
		return None
	if parent['status']=='omt':
		return parent_task(all_tasks, parent)
	return parent


def get(task, key):
	return task[key]

class FakeTask(object):
	def __init__(self, ms_task):
		self.ms_task = ms_task
		self.entity  = ms_task[ms_colname('entity')]
		self.status  = ms_task[ms_colname('status')]
		self.step    = ms_task[ms_colname('step')]
		self.wbs     = ms_task.Wbs

	def __getitem__(self, key):
		return self.__dict__[key]

	def __repr__(self):
		return '<Task %s_%s (%s)>' % (self.entity, self.step, self.wbs)

def set_predecessors(ms_tasks):
	# First make a dict of all tasks, keyed by entity name and step.
	# We wrap each task in a class that provides compatibility with
	# normal Qshot entities, so that the parent_task function will work out of the box.
	taskdict = {}
	for t in ms_tasks:
		t = FakeTask(t)
		taskdict[(t.entity, t.step)] = t

	for t in taskdict.values():
		predecessor = parent_task(list(taskdict.values()), t)
		if predecessor:#t and t.ms_task.Predecessors != predecessor.wbs:
			print('Link %s to %s' % (t, predecessor))
			setattr(t.ms_task, 'Predecessors', predecessor.wbs)
		elif t.step != 'design':
			if t.ms_task.Predecessors:
				t.ms_task.Predecessors = ''
			print('Found no predecessors for %s' % t)
			predecessor = parent_task(list(taskdict.values()), t)

if __name__=='__main__':
	PROJECTNAME = 'sabeltann'
	app = _app.MsSyncApp()
	app.load('Asset', PROJECTNAME, diff=False)
	set_predecessors(app.ms.ms_tasks_all)


