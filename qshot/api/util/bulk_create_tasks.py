"""
Quick and dirty hack to create *all* non-existent tasks on given project/entity type
"""
from __future__ import print_function

import sys

if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import os
	x = os.path.dirname(__file__)
	while not os.path.exists(x + '/_qshot_bootstrap.py'):
		x = os.path.dirname(x)
	sys.path.insert(1, x)

from qshot.qsix import raw_input
from qshot.config.tasks import get_steps
from qshot import api2
from qshot.api2 import _create_task
from qshot.config.tasks import get_steps_all

STEPS = get_steps_all()

import qshot.sql.events
qshot.sql.events._FUCKING_USERNAME_HACKSHIT = 'Qshot'



def _get_stuff(entity_type, project_id, entity_ids=None):
	if entity_ids:
		entities = api2._fnd(
			entity_type, [['id','is', entity_ids],
						  ['status', 'is_not', 'omt']]
		)
	else:
		entities = api2._fnd(
			entity_type, [['project_id','is', project_id],
						  ['status', 'is_not', 'omt']]
		)
	tasks = entities.tasks
	tasks = entities.tasks # type: api2.entitylist.TaskList
	if tasks:
		steps = get_steps(entity_type, tasks[0].projectname)
	else:
		steps = []
	return entities, tasks, steps

def _check_entity(ent, tasks_by_step, steps, tasks_create, count):
	# type: (ShotEntity, dict[str, TaskEntity], list[str], dict, int) -> None
	if ent.status=='omt':
		return
	for step in steps:
		if step not in tasks_by_step.keys():
			tasks_create[(ent.code, step.weight)] = (ent, step.code)
			count['entities'].append(ent)
			count['steps'].append(step)

def get_missing_tasks(entity_type, project_id, entity_ids=None, steps=None):
	entities, tasks, all_steps = _get_stuff(entity_type, project_id)

	# hm... applying to those steps that have tasks already?
	# This makes little sense
	##if steps and steps!=['']:
	##	steps2 = [st for st in all_steps if st.code in steps]
	##	steps = steps2
	##else:
	##	steps = all_steps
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
	steps = [STEPS[st] for st in steps]
	tasks_create, count = get_missing_tasks(entity_type, project_id, entity_ids, steps)

	for k in sorted(tasks_create.keys()):
		(entity, step) = tasks_create[k]
		print('Missing task: %s_%s' % (entity.code, step))

	print('-'*100)
	entity_count = len(set([e.id for e in count['entities']]))
	task_count = len(tasks_create)
	step_count = len(set(count['steps']))
	print(
		'Found {entity_count} {etype}{e_s} with {task_count} missing tasks'
		' on {step_count} step{s_s}'
		.format(
			etype = entity_type.lower(),
			e_s = 's' if entity_count > 1 else '',
			t_s = 's' if task_count > 1 else '',
			s_s = 's' if step_count > 1 else '',
			**locals()
		))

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
	for i, entity_code in enumerate(sorted(tasks.keys())):
		entity, step = tasks[entity_code]
		if entity.status!='omt':
			result.append(
				_create_task(entity, step, status='wtg')
			)
			print('%i of %i: %s' % (i+1, len(tasks), result[-1]))
	return result

if __name__=='__main__':
	from _qshot_bootstrap import global_argparse
	parser = global_argparse()
	parser.add_argument('-link_type', help='Type of entity to create tasks for')
	parser.add_argument('-project_id', type=int, help='Project id')
	parser.add_argument('-steps', help='Specific steps to create tasks for', default='')
	args = parser.parse_args()

	if args.project_id:
		#if len(sys.argv) > 1 and len(sys.argv)!=3 and sys.argv[1]!='-database':
		run(
			entity_type = args.link_type,
			steps = [x for x in args.steps.split(',') if x],
			project_id = int(args.project_id),
			interactive=False
		)
		"""for t in tasks:
			t.setattr('bid_days', 3.5)
		t.commit()
		link_type, project_id, steps = sys.argv[1:]
		project_id = int(project_id)
		steps = steps.split(',')
		run(link_type, project_id, steps=steps, interactive=False)"""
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
