"""
Quick and dirty hack to create *all* non-existent tasks on given project/entity type
"""
import sys
sys.path.append(r'c:\qvisten_pipeline\qshot-dev')
from qshot.api.find import find
from qshot.api.task import create_task
from qshot.config.tasks import get_steps3

ENTITY_TYPE = 'Asset'
PROJECTNAME = 'sabeltann'
ENTITY_IDS = []

if __name__=='__main__':
	if not ENTITY_IDS:
		ENTITY_IDS = [x.id for x in  find(ENTITY_TYPE,['projectname','is',PROJECTNAME])]
	entities = find(ENTITY_TYPE, [['id','is',ENTITY_IDS]])
	tasks = entities.fetch_tasks()
	steps = get_steps3(ENTITY_TYPE, PROJECTNAME)

	# Should probably do this with Pandas:
	tasks_exist = {}
	for t in tasks:
		tasks_exist.setdefault(t.entity.id, {})
		tasks_exist[t.entity.id][t.step] = t

	tasks_create = {}

	for ent in entities:
		tasks_by_step = tasks_exist.get(ent.id ,{})
		for step in steps:
			if step not in tasks_by_step.keys():
				tasks_create[(ent.code, step.weight)] = (ent, step.code)

	for k in sorted(tasks_create.keys()):
		(entity, step) = tasks_create[k]
		print 'CREATE %s_%s' % (entity.code, step)

	print '-'*100
	print ('Found %i %ss with %i tasks for %i steps'
		   % (len(entities), ENTITY_TYPE.lower(), len(tasks), len(steps)))
	if not tasks_create:
		raw_input('Nothing to do here')
		sys.exit(0)

	raw_input('Press Enter to create_task %i new tasks\n' % len(tasks_create))

	for i, (entity, step) in enumerate(sorted(tasks_create.values())):
		result = create_task(entity, step)
		print '%i of %i: %s' % (i+1, len(tasks_create), result)

	raw_input('Done')
