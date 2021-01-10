"""
Quick and dirty hack to create *all* non-existent tasks on given project/entity type
"""
from __future__ import print_function as _print_function
import sys

if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import imp, os; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

from qshot.api import _fnd
from qshot.api.task import create_task
from qshot.config.tasks import get_steps

import qshot.sql.events
qshot.sql.events._FUCKING_USERNAME_HACKSHIT = 'Qshot'

from qshot import LoggedInUser
LoggedInUser.set_user('qshot')


def _get_stuff(entity_type, project_id, entity_ids=None):
	if entity_ids:
		entities = _fnd(entity_type, id=entity_ids)
	else:
		entities =  _fnd(entity_type, project_id=project_id)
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

def run(entity_type, project_id, entity_ids=None, steps=None):
	entities, tasks, all_steps = _get_stuff(entity_type, project_id)
	if steps and steps!=['']:
		steps2 = [st for st in all_steps if st.code in steps]
		steps = steps2
	else:
		steps = all_steps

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
		print('%i of %i: %s' % (i+1, len(tasks_create), result))

	#raw_input('Done')


if __name__=='__main__':
	if len(sys.argv)==1:
		while 1:
			print('-'*80)
			inp = raw_input('Enter 1 to create asset tasks, 2 for shot tasks...\n').strip()
			if inp=='1':
				entity_type = 'Asset'
			elif entity_type=='2':
				entity_type = 'Shot'
			else:
				raw_input("You typed with wrongness. I', gonna die now")
				sys.exit(0)

			print('\nEnter the qshot project id.'
				  '\nFor example 1008 for kardemommeby, 1005 for knutsen2, 1202 for kutoppen2.'
				  "\nYou can find the id on the project's Overview page in Qshot...")
			project_id = raw_input('').strip()
			try:
				project_id = int(project_id)
			except Exception as err:
				print(repr(err))
				raw_input("You typed with wrongness. I', gonna die now")
				sys.exit(0)

			print('\nEnter the names of specific steps - separated with commas and with no spaces.'
				  '\nFor example "design,model,rig"'
				  '\nTo create tasks for ALL steps, just hit Enter')
			steps = raw_input('').split(',')

			print('')
			run(entity_type, project_id, steps=steps)

			raw_input('\nDone. Press Enter to start again, or close this window')
			print('\n'*3)

##	entity_type = sys.argv[1]
##	project_id = sys.argv[2]
##
##	steps = sys.argv[3].split(',') if len(sys.argv)==4 else []
##	run(entity_type, project_id, steps=steps)
