"""
Quick and dirty hack to create *all* non-existent tasks on given project/entity type
"""
import sys
sys.path.append(r'c:\qvisten_pipeline\qshot-dev')
from qshot.api.find import find
from qshot.api.task import create_task
from qshot.config.tasks import get_steps

import qshot.sql.events
qshot.sql.events._FUCKING_USERNAME_HACKSHIT = 'Qshot'

from qshot import LoggedInUser
LoggedInUser.set_user('qshot')


def _get_stuff(entity_type, project_id, entity_ids=None):
	if entity_ids:
		entities = find(entity_type, id=entity_ids)
	else:
		entities =  find(entity_type, project_id=project_id)
	tasks = entities.fetch_tasks()
	steps = get_steps(entity_type, tasks[0].projectname)
	return entities, tasks, steps

def check_entity(ent, tasks_by_step, steps, tasks_create, count):
	if ent.status=='omt':
		return
	#tasks_by_step = tasks_by_entity.get(ent.id, {})
	for step in steps:
		##if (step in ('editorial', 'animatic')
		##    or (PROJECT_ID==1202 and step == 'colkey')):
		##	continue
		if (ent.project_id==1202
		    and ent.entity_type in ('Sequence', 'Shot')
		    and step not in ('layout', 'anim', 'block')):
			continue
		if step not in tasks_by_step.keys():
			tasks_create[(ent.code, step.weight)] = (ent, step.code)
			count['entities'].append(ent)
			count['steps'].append(step)

def run(entity_type, project_id, entity_ids=None):
	entities, tasks, steps = _get_stuff(entity_type, project_id)

	# Should probably do this with Pandas:
	tasks_by_entity = {}
	for t in tasks:
		tasks_by_entity.setdefault(t.entity.id, {})
		tasks_by_entity[t.entity.id][t.step] = t

	tasks_create = {}
	count = {'entities': [], 'steps': []}

	for ent in entities:
		check_entity(ent, tasks_by_entity.get(ent.id, {}), steps, tasks_create, count)

	for k in sorted(tasks_create.keys()):
		(entity, step) = tasks_create[k]
		print('Missing task: %s_%s' % (entity.code, step))

	print('-'*100)
	print ('Found %i %ss with %i missing tasks on %i different steps'
           % (len(set(count['entities'])), entity_type.lower(),
              len(tasks_create),
              len(set(count['steps']))))
	if not tasks_create:
		raw_input('Nothing to do here')
		sys.exit(0)

	raw_input('Press Enter to create %i new tasks\n' % len(tasks_create))

	for i, (entity, step) in enumerate(sorted(tasks_create.values())):
		result = create_task(entity, step, status='wtg')
		print '%i of %i: %s' % (i+1, len(tasks_create), result)

	#raw_input('Done')


if __name__=='__main__':
	entity_type = sys.argv[1]
	project_id = sys.argv[2]
	run(entity_type, project_id)
