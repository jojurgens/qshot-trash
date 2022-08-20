"""
Quick and dirty hack to create *all* non-existent tasks on given project/entity type
"""
from __future__ import print_function
from qshot.qsix import raw_input

import sys

if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import imp, os; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

from qshot.api import _fnd
from qshot.api import _create_task
from qshot.config.tasks import get_steps

import qshot.sql.events
qshot.sql.events._FUCKING_USERNAME_HACKSHIT = 'Qshot'



def _get_stuff(entity_type, project_id, entity_ids=None):
	if entity_ids:
		entities = _fnd(entity_type, [['id','is', entity_ids],
		                              ['status', 'is_not', 'omt']])
	else:
		entities =  _fnd(entity_type, [['project_id','is', project_id],
		                              ['status', 'is_not', 'omt']])
	#tasks = entities.fetch_tasks()
	tasks = entities.tasks
	steps = get_steps(entity_type, tasks[0].projectname)
	return entities, tasks, steps

def _check_entity(ent, tasks_by_step, steps, tasks_create, count):
	if ent.status=='omt':
		return
	for step in steps:
		if step not in tasks_by_step.keys():
			tasks_create[(ent.code, step.weight)] = (ent, step.code)
			count['entities'].append(ent)
			count['steps'].append(step)

def get_missing_tasks(entity_type, project_id, entity_ids=None, steps=None):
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
		_check_entity(ent, tasks_by_entity.get(ent.id, {}), steps, tasks_create, count)
	return tasks_create, count

def run(entity_type, project_id, entity_ids=None, steps=None, interactive=True):
	tasks_create, count = get_missing_tasks(entity_type, project_id, entity_ids, steps)

	for k in sorted(tasks_create.keys()):
		(entity, step) = tasks_create[k]
		print('Missing task: %s_%s' % (entity.code, step))

	print('-'*100)
	print('Found %i %ss with %i missing tasks on %i different steps'
           % (len(set(count['entities'])), entity_type.lower(),
              len(tasks_create),
              len(set(count['steps']))))

	if not tasks_create:
		if interactive:
			raw_input('Nothing to do here')
		return

	if interactive:
		raw_input('Press Enter to create %i new tasks\n' % len(tasks_create))

	result = do_it(tasks_create)
	return result

def do_it(tasks):
	result = []
	for i, (entity, step) in enumerate(sorted(tasks.values())):
		if entity.status!='omt':
			result.append(_create_task(entity, step, status='wtg'))
			print('%i of %i: %s' % (i+1, len(tasks), result[-1]))
	return result

if __name__=='__main__':
	#from qshot import LoggedInUser
	#LoggedInUser.set_user('qshot')

	if len(sys.argv) > 1 and len(sys.argv)!=3 and sys.argv[1]!='-database':
		#from qshot import LoggedInUser
		#LoggedInUser.set_user('qshot')
		tasks = _fnd('Task', link_type='Shot', step='anim', project_id=1008)
		for t in tasks:
			t.setattr('bid_days', 3.5)
		t.commit()
		link_type, project_id, steps = sys.argv[1:]
		project_id = int(project_id)
		steps = steps.split(',')
		run(link_type, project_id, steps=steps, interactive=False)
	else:
		while 1:
			print('-'*80)
			inp = raw_input('Enter 1 to create asset tasks, 2 for shot tasks...\n').strip()
			if inp=='1':
				link_type = 'Asset'
			elif inp=='2':
				link_type = 'Shot'
			else:
				raw_input("You typed with wrongness. I'm, gonna die now")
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
			run(link_type, project_id, steps=steps)

			raw_input('\nDone. Press Enter to start again, or close this window')
			print('\n'*3)
