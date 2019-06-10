"""
Quick and dirty hack to create *all* non-existent tasks on given project/entity type
"""
import sys
sys.path.append(r'c:\qvisten_pipeline\qshot-dev')
from qshot.api.find import find
from qshot.api.task import create_task
from qshot.config.tasks import get_steps

ENTITY_TYPE = 'Shot'
PROJECT_ID = 1003
ENTITY_IDS = []

def _get_fuckers(ENTITY_IDS, ENTITY_TYPE, PROJECT_ID, find, get_steps):
	if not ENTITY_IDS:
		ENTITY_IDS = [x.id for x in  find(ENTITY_TYPE,
		                                  ['project_id', 'is', PROJECT_ID])]
		entities = find(ENTITY_TYPE, [['id','is',ENTITY_IDS]])
	else:
		entities =  find(ENTITY_TYPE, [['project_id', 'is', PROJECT_ID]])
	tasks = entities.fetch_tasks()
	steps = get_steps(ENTITY_TYPE, tasks[0].projectname)
	return entities, tasks, steps

def check_entity(ent, tasks_exist, steps, PROJECT_ID, tasks_create, count):
	if ent.status=='omt':
		return
	tasks_by_step = tasks_exist.get(ent.id ,{})
	for step in steps:
		if (step in ('editorial', 'animatic')
	        or (PROJECT_ID==1003 and
	            step in ('slap', 'colkey'))):
			continue
		if step not in tasks_by_step.keys():
			tasks_create[(ent.code, step.weight)] = (ent, step.code)
			count['entities'].append(ent)
			count['steps'].append(step)

if __name__=='__main__':
	entities, tasks, steps = _get_fuckers(ENTITY_IDS, ENTITY_TYPE, PROJECT_ID, find, get_steps)

	# Should probably do this with Pandas:
	tasks_exist = {}
	for t in tasks:
		tasks_exist.setdefault(t.entity.id, {})
		tasks_exist[t.entity.id][t.step] = t

	tasks_create = {}
	count = {'entities': [], 'steps': []}

	for ent in entities:
		check_entity(ent, tasks_exist, steps, PROJECT_ID, tasks_create, count)

	for k in sorted(tasks_create.keys()):
		(entity, step) = tasks_create[k]
		print('Missing task: %s_%s' % (entity.code, step))

	print('-'*100)
	print ('Found %i %ss with %i missing tasks for %i steps'
		   % (len(set(count['entities'])), ENTITY_TYPE.lower(),
	          len(tasks_create),
	          len(set(count['steps']))))
	if not tasks_create:
		raw_input('Nothing to do here')
		sys.exit(0)

	raw_input('Press Enter to create_task %i new tasks\n' % len(tasks_create))

	for i, (entity, step) in enumerate(sorted(tasks_create.values())):
		result = create_task(entity, step, status='wtg')
		print '%i of %i: %s' % (i+1, len(tasks_create), result)

	raw_input('Done')
