"""
Automate the creation of missing tasks for all entities (Assets, Sequeces
or Shots) within a specified project. Identifies entities that lack certain tasks and
creates them.

You can run the script either interactively or by providing command-line arguments.

### Running with Command-Line Arguments

The script accepts the following command-line arguments:

- `-link_type`: The type of entity to create tasks for (`Asset` or `Shot`).
- `-project_id`: The ID of the project within Qshot.
- `-steps`: (Optional) A comma-separated list of specific steps to create tasks for.
    If omitted, tasks for all steps will be created.
- `-testdb`: Use test database instead of production database


To create all missing tasks for assets in project with ID `1008`:

```bash
python create_missing_tasks.py -link_type Asset -project_id 1008
```

To create missing tasks only for the `design`, `model`, and `rig` steps:

```bash
python create_missing_tasks.py -link_type Asset -project_id 1008 -steps design,model,rig
```

### Interactive Mode

If you run the script without command-line arguments, it will enter interactive mode:

```bash
python create_missing_tasks.py
```

**Interactive Steps:**

- **Select Entity Type**:
   You'll be prompted to choose between creating tasks for Assets or Shots.
   - Enter `1` for Assets.
   - Enter `2` for Shots.

- **Enter Project ID**:
   Provide the Qshot project ID. Examples:
   - `1008` for `kardemommeby`.
   - `1005` for `knutsen2`.
   - `1202` for `kutoppen2`.

- **Specify Steps**:
   Enter specific steps to create tasks for, separated by commas (e.g., `design,model,rig`).
   To create tasks for all steps, simply press Enter without typing anything.

"""
from __future__ import print_function, annotations

import sys

if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import os
	x = os.path.dirname(__file__)
	while not os.path.exists(x + '/_qshot_bootstrap.py'):
		x = os.path.dirname(x)
	sys.path.insert(1, x)

import qshot
from qshot.qsix import raw_input
from qshot.config.tasks import get_steps
from qshot import api2
from qshot.api2 import _create_task
from qshot.config.tasks import get_steps_all, Step

if qshot.TYPE_CHECKING:
	from typing import Optional as op
	from qshot.api2 import (
		ShotList, SequenceList, AssetList, TaskList,
		ShotEntity, SequenceEntity, AssetEntity, TaskEntity
	)
	from qshot.config.tasks import Step
STEPS = get_steps_all()

import qshot.sql.events
qshot.sql.events._FUCKING_USERNAME_HACKSHIT = 'Qshot'


def _get_stuff(
	link_type: str, # (`Asset`, `Sequence` or `Shot`)
	project_id: op[ int ],
	entity_ids: op[ list[int] ], # Specific entity IDs to filter
	steps: op[ list[str] ],
	skip_omitted = True # Skip entities with status 'omt'.
	) -> tuple[ShotList|SequenceList|AssetList, TaskList]:
	"""
	Retrieve entities of given link type, their tasks and all steps for given link type.
	Returns a list of tuples containing entities and the steps for which tasks are missing.

	"""
	if link_type=='Sequence':
		filters: list[list] = [['sequence_type', 'startswith', 'act']]
	else:
		filters: list[list] = []

	if project_id:
		filters.append(['project_id','is', project_id])
	elif entity_ids:
		filters.append(['id','is', entity_ids])
	else:
		raise qshot.exc.FilterError('Need project_ids or entitty_ids')

	if skip_omitted:
		filters.append(['status', 'is_not', 'omt'])

	if steps:
		# not implemented - filter linked tasks by step
		pass

	entities = api2._fnd(link_type, filters)
	return entities, entities.tasks

def get_missing_tasks(
	link_type: str,
	project_id: op[int] = None,
	entity_ids: op[list[int]] = None,
	steps: op[list[str]] = None,
	dry_run = False
	) -> list[tuple[ShotEntity|AssetEntity|SequenceEntity, str]]:

	entities, tasks = _get_stuff(link_type, project_id, entity_ids, steps)
	steps: list[Step] = get_steps(link_type, entities[0].project.code)

	tasks_by_entity = qshot.sdict() # dict[int, dict[str, TaskEntity]]= {}
	for t in tasks:
		tasks_by_entity.setdefault(t.entity.id, {})
		tasks_by_entity[t.entity.id][t.step] = t

	missing_tasks = {} # type: dict[tuple[str, int], tuple[ShotEntity|AssetEntity|SequenceEntity, str]]

	for ent in entities:
		#_check_entity(ent, tasks_by_entity.get(ent.id, {}), steps, tasks_create, count)
		if ent.status=='omt':
			continue
		tasks_by_step = tasks_by_entity.get(ent.id) or {}
		for step in steps:
			# For each step, create task if step not listed in tasks_by_step.
			# Too much magic here
			if step not in tasks_by_step.keys():
				missing_tasks[(ent.code, step.weight)] = (ent, step.code)

	return list(missing_tasks.values())

def run(
	link_type: str,
	project_id: int,
	entity_ids: op[list[int]] = None,
	steps: op[list[str]] = None,
	dry_run = False,
	interactive=True
	):

	missing_tasks = get_missing_tasks(link_type, project_id, entity_ids, steps)

	print('-'*100)
	entity_count = len(set([e.id for e, st in missing_tasks]))
	step_count = len(set([st for e, st in missing_tasks]))
	task_count = len(missing_tasks)

	print(
		'Found {entity_count} {etype}{e_s} with {task_count} missing tasks'
		' on {step_count} different step{s_s}'
		.format(
			etype = link_type.lower(),
			e_s = 's' if entity_count > 1 else '',
			t_s = 's' if task_count > 1 else '',
			s_s = 's' if step_count > 1 else '',
			**locals()
		))

	if not missing_tasks:
		if interactive:
			raw_input('Nothing to do here')
		return

	if interactive:
		raw_input('Press Enter to create %i new tasks\n' % len(missing_tasks))

	result = []
	for i, (entity, step) in enumerate(missing_tasks):
		if dry_run:
			result.append((entity, step, 'wtg'))
		else:
			result.append(
				_create_task(entity, step, status='wtg')
			)
		print(f'{i + 1} of {len(missing_tasks)}: {result[-1]}')
	return result

if __name__=='__main__':
	# -link_type Sequence -project_id 1692 -dry_run
	from _qshot_bootstrap import global_argparse
	parser = global_argparse()
	parser.add_argument(
		'-link_type', help='Type of entity to create tasks for')
	parser.add_argument(
		'-project_id', type=int, help='Project id')
	parser.add_argument(
		'-steps', help='Specific steps to create tasks for', default='')
	parser.add_argument(
		'-dry_run', action='store_true', help='Dont do it!')
	args = parser.parse_args()

	if args.project_id:
		#if len(sys.argv) > 1 and len(sys.argv)!=3 and sys.argv[1]!='-database':
		run(
			link_type=args.link_type,
			steps=[x for x in args.steps.split(',') if x],
			project_id=int(args.project_id),
			interactive=False,
			dry_run=args.dry_run,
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
			inp = raw_input('Enter 1 to create asset tasks, 2 for shot tasks, 3 for sequence...\n').strip()
			if inp=='1':
				link_type = 'Asset'
			elif inp=='2':
				link_type = 'Shot'
			elif inp=='3':
				link_type = 'Sequence'
			else:
				raw_input("You typed with wrongness. I'm, gonna die now")
				sys.exit(0)

			print('\nEnter the qshot project id.'
				  '\nFor example 1008 for kardemommeby, 1692 for fulgass, 1476 for sabeltann2.'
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
			run(link_type, project_id, steps=steps, interactive=True, dry_run=args.dry_run)

			raw_input('\nDone. Press Enter to start again, or close this window')
			print('\n'*3)
