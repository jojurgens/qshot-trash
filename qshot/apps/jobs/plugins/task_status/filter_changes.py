"""
Filter changed tasks based on a set of filtering rules where we consider which
task changes to include based on what status the lastest change on each task has.

- We use a YAML file with fiter rulesto determine which `task_status` changes should trigger email notifications:

```yaml
default:
    include_qshot_auto_changes:
        # Do report the following steps even when changes are made
        # automatically by Qshot. Any other auto changes will be ignored.
        - rej
        - tchck
    ignore_all:
        # Never report changes TO these statuses (mostly render related)
        - view
        - pend
        - run
        - omt
        - hld # hold/block
    ignore:
        - wtg to rdy # convert to list of dicts: [{'wtg': 'rdy'}, {'apr': 'fin'}]
        - apr to fin
    force:
        # Override above ignore settings for some changes. For example, tasks being
        # paused are not reported except when artist is actually working on it
        - ip to hld
```
Note that this config is not set in stone - feel free to adjust it as needed.

- **Keys in Configuration**:
  - `include_qshot_auto_changes`:
    Always report specific changes made automatically by the system (e.g., `rej`, `tchck`).
  - `ignore_all`:
    Ignore all changes to certain statuses (e.g., `view`, `pend`).
  - `ignore`:
    Ignore specific status transitions (e.g., `wtg` â†’ `rdy`, `apr` â†’ `fin`).
  - `force`:
    Force-report specific status transitions, even if they match ignored patterns
    (e.g., `ip` â†’ `hld`).

	Filters changes to tasks based on configuration rules.

Given a set of changed tasks and a configuration YAML describing which status transitions to include,
this class allows selective filtering. Useful for determining which tasks need email notifications.

**Configuration Keys:**
- include_qshot_auto_changes:
  Always include certain transitions made automatically by Qshot.
  Example: ['rej', 'tchck']

- ignore_all:
  Ignore all tasks whose final status matches any of these.
  Example: ['view', 'pend', 'run', 'omt', 'hld']

- ignore:
  Ignore specific transitions. Must use "old to new" format.
  Example: ['wtg to rdy', 'apr to fin']

- force:
  Force-include certain transitions even if ignored by previous rules.
  Example: ['ip to hld']

**Usage Example:** ::


# Demo data
task_data = [{
        'task_id': 1,
        'change_entries': [
		    # qshot auto: new_status=rej; should be kept if included
			{'previous_status': 'wtg', 'new_status': 'rej', 'changed_by': 'QShot'}]
    }, {
        'task_id': 2,
        'change_entries': [
		    # qshot auto: new_status=pend; ignored if not included
            {'previous_status': 'wtg', 'new_status': 'pend', 'changed_by': 'QShot'}]
    }, {
        'task_id': 3,
        'change_entries': [
            # user change: wtg->rdy ignored if in ignore list
            {'previous_status': 'wtg', 'new_status': 'rdy', 'changed_by': 'User'}]
    },{
        'task_id': 4,
        'change_entries': [
            # user change: ip->hld forced even if ignored
            {'previous_status': 'ip', 'new_status': 'hld', 'changed_by': 'User'}]
    }, {
        'task_id': 5,
        'change_entries': [
            # user change: wtg->ip normal transition not ignored
            {'previous_status': 'wtg', 'new_status': 'ip', 'changed_by': 'User'}]
    }
]

changes = TaskChanges(None, [ChangedTask(d) for d in task_data])

config = {
    'include_qshot_auto_changes': ['rej'],
    'ignore_all': ['view', 'pend'],
    'ignore': ['wtg to rdy'],
    'force': ['ip to hld']
}

filtered = (
    FilterBunny(changes, config)
    .filter_ignore_all()
    .filter_include_qshot_auto_changes()
    .filter_ignore()
    .filter_force()
)

# After filtering:
# Task 1: rej by QShot included
# Task 2: pend by QShot ignored (not in include_qshot_auto_changes, also in ignore_all)
# Task 3: wtg->rdy ignored by ignore list
# Task 4: ip->hld forced
# Task 5: wtg->ip included (not ignored)

for t in filtered.filtered.changed_tasks:
    print("Task {} final status: {}".format(t.task_id, t.latest_change.new_status))
# Expected output:
# Task 1 final status: rej
# Task 4 final status: hld
# Task 5 final status: ip
"""
import yaml
from typing import List, Tuple
import datetime as dt
from copy import deepcopy
from typing import Optional as opt

from qshot.apps.jobs.plugins.task_status.task_status import (
	TaskChanges, ChangedTask, ChangeEntry
)

import yaml
from typing import List, Tuple
import datetime as dt
from typing import Optional as opt

class FilterBunny:
	# Note: Using explicit loops rather than elegant one liners and calls to `next()`
	# in a lot of places here, to make it easier to step through the code
	def __init__(self, task_changes: TaskChanges, config: dict):
		"""Initialize with TaskChanges and configuration."""
		self.original: TaskChanges = task_changes
		self.filtered: TaskChanges = task_changes # deepcopy(task_changes)
		self.removed = {'ignore_all': [], 'ignore': [], 'qshot_auto': [], 'forced': []}
		self.config = config

	def __repr__(self):
		text = [
			f'<FilterBunny ({len(self.filtered)}'
			f' of {len(self.original)} task changes)'
		]
		for ct in self.filtered.changed_tasks: # type: ChangedTask
			text.append('    ' + ' '.join(ct.text()))
		text.append(f'at {hex(id(self))}')
		return '\n'.join(text)


	def filter_ignore_all(self, in_place=True):
		# type: (bool) -> 'FilterBunny'
		# Removes tasks if latest_change.new_status is in ignore_all
		ignore_statuses = set(self.config.get('ignore_all', []))
		#changed_tasks: TaskChanges = self.filtered
		preserved_changes = []
		for changed_task in self.filtered.changed_tasks: # type: ChangedTask
			# Consider only the latest change entry for each task
			latest_change = changed_task.change_entries[0]
			# If the latest status is in ignore_all, remove it
			if latest_change.new_status in ignore_statuses:
				self.removed['ignore_all'].append(changed_task)
			else:
				preserved_changes.append(changed_task)
		filtered = TaskChanges(
			None, changed_tasks=preserved_changes
		)
		if in_place:
			self.filtered = filtered
			return self
		else:
			bunny = FilterBunny(self.original, self.config)
			bunny.filtered = filtered
			return  bunny

	def filter_include_qshot_auto_changes(self, in_place=True):
		# type: (bool) -> 'FilterBunny'
		# If changed_by is Qshot, remove it unless the final status is in include_qshot_auto_changes
		include_statuses = set(self.config.get('include_qshot_auto_changes', []))
		preserved_changes = []
		for changed_task in self.filtered.changed_tasks:
			latest_change = changed_task.change_entries[0]
			# If Qshot made the change and new_status not in include, remove it
			if latest_change.changed_by.lower() == 'qshot':
				if latest_change.new_status not in include_statuses:
					self.removed['qshot_auto'].append(changed_task)
					continue
			preserved_changes.append(changed_task)
		filtered = TaskChanges(
			None, changed_tasks=preserved_changes
		)
		if in_place:
			self.filtered = filtered
			return self
		else:
			bunny = FilterBunny(self.original, self.config)
			bunny.filtered = filtered
			return bunny

	def filter_ignore(self, in_place=True):
		# type: (bool) -> 'FilterBunny'
		# Remove tasks if (previous_status, new_status) matches config ignore transitions
		ignore_transitions = self._parse_transitions(self.config.get('ignore', []))
		preserved_changes = []
		for changed_task in self.filtered.changed_tasks:
			latest_change = changed_task.change_entries[0]
			transition = (latest_change.previous_status, latest_change.new_status)
			# If transition is in ignore list, remove it
			if transition in ignore_transitions:
				self.removed['ignore'].append(changed_task)
			else:
				preserved_changes.append(changed_task)
		filtered = TaskChanges(
			None, changed_tasks=preserved_changes
		)
		if in_place:
			self.filtered = filtered
			return self
		else:
			bunny = FilterBunny(self.original, self.config)
			bunny.filtered = filtered
			return bunny

	def filter_force(self, in_place=True):
		# type: (bool) -> 'FilterBunny'
		# Force certain transitions to be included even if previously removed
		force_transitions = self._parse_transitions(self.config.get('force', []))

		# Combine all tasks from filtered and removed
		all_tasks = self.filtered.changed_tasks + sum(self.removed.values(), [])
		preserved = []
		new_removed = {'ignore_all': [], 'ignore': [], 'qshot_auto': [], 'forced': []}

		for ct in all_tasks:
			latest_change = ct.change_entries[0]
			transition = (latest_change.previous_status, latest_change.new_status)
			# If transition is forced, ensure it's preserved
			if transition in force_transitions:
				preserved.append(ct)
				self.removed['forced'].append(ct)
			else:
				# check if previously removed
				#if ct in self.removed['ignore_all'] or ct in self.removed['ignore'] or ct in self.removed['qshot_auto']:
				#	# keep it removed
				# If not forced and previously removed, keep it removed
				# If not previously removed, preserve it
				if any(ct in self.removed[k] for k in self.removed.keys()):
					for k in self.removed.keys():
						if ct in self.removed[k]:
							new_removed[k].append(ct)
				else:
					if ct not in preserved:
						preserved.append(ct)

		filtered = TaskChanges(
			None, changed_tasks=list({t:1 for t in preserved}.keys())
		)
		self.removed = new_removed
		if in_place:
			self.filtered = filtered
			return self
		else:
			bunny = FilterBunny(self.original, self.config)
			bunny.filtered = filtered
			return bunny

	def _parse_transitions(self, transitions_list):
		# type: (List[str]) -> List[Tuple[str,str]]
		# Parse a list of "old to new" status strings into tuples
		parsed_transitions = []
		for item in transitions_list:
			if ' to ' in item:
				prev_status, new_status = item.strip().split(' to ')
				parsed_transitions.append((prev_status.strip(), new_status.strip()))
		return parsed_transitions


import unittest

def _create_change_entry(
	id=0,
	changed=None,
	changed_by='User',
	code='code',
	new_status='ip',
	previous_change='',
	previous_status='wtg',
	task_id=1001,
	parent=None
):
	"""Create a ChangeEntry object with given attributes."""
	if changed is None:
		changed = dt.datetime.now()
	return dict(
		change_id=id,
		changed=changed,
		changed_by=changed_by,
		code=code,
		new_status=new_status,
		previous_change=previous_change,
		previous_status=previous_status,
		task=task_id,
		task_id=task_id
	)

def create_changed_task(
	task_id=1001,
	task_code='',
	task_status='ip',
	task_step='rig',
	task_usernames='user1',
	project_id=1,
	projectname='project',
	sequence_id=None,
	sequence_code=None,
	shot_id=None,
	shot_code=None,
	asset_id=123,
	asset_code='bunny',
	asset_type='char',
	change_entries=None
):
	"""Create a ChangedTask object with given attributes."""
	data = {
		'task_id': task_id,
		'task_code': f'{asset_code or shot_code}_{task_step}',
		'task_status': task_status,
		'task_step': task_step,
		'task_usernames': task_usernames,
		'project_id': project_id,
		'projectname': projectname,
		'sequence_id': sequence_id,
		'sequence_code': sequence_code,
		'shot_id': shot_id,
		'shot_code': shot_code,
		'asset_id': asset_id,
		'asset_code': asset_code,
		'asset_type': asset_type,
		'change_entries': change_entries
	}
	ct = ChangedTask(data)
	return ct

def create_task_changes(changed_tasks=None):
	# type: (List[ChangedTask]) -> TaskChanges
	if changed_tasks is None:
		changed_tasks = []
	return TaskChanges(None, changed_tasks=changed_tasks)
	return tc

class TestFilterBunny(unittest.TestCase):
	def test_filter_ignore_all(self):
		# This test covers ignoring tasks with final status in ignore_all
		# Expect result: second task removed, first task preserved
		task_changes = create_task_changes(
			changed_tasks=[
				create_changed_task(
					task_id=10, task_status='foo', task_step='model', task_usernames='user1',
					change_entries=[
						# Not ignored because final status = rej, not in ignore_all
						_create_change_entry(id=1, changed_by='supervisor', previous_status='wtg', new_status='ip', changed=dt.datetime(1938, 6, 21)),
						_create_change_entry(id=2, changed_by='supervisor', previous_status='wtg', new_status='rej', changed=dt.datetime(1938, 6, 22)),
					]
				),
				create_changed_task(
					task_id=20, task_status='foo', task_step='model', task_usernames='user1',
					change_entries=[
						# Will be ignored because final status = ip and ip is in ignore_all
						_create_change_entry(id=3, changed_by='producer', previous_status='wtg', new_status='ip', changed=dt.datetime(1938, 6, 22)),
					]
				)
			]
		)
		filth = FilterBunny(task_changes, {
			#'include_qshot_auto_changes': ['rej', 'tchck'],
			'ignore_all': ['foo', 'ip'],
			#'ignore': ['wtg to rdy', 'apr to fin'],
			#'force': ['ip to hld']
		})
		filth.filter_ignore_all()
		self.assertEqual(len(filth.original), 2)  # original: 2
		self.assertEqual(len(filth.filtered), 1)  # filtered: 1 (task_id=10 kept)

		self.assertEqual(
			filth.filtered.changed_tasks[0].task_id, 10
		)
		self.assertIn('(1 of 2 task changes)', repr(filth))
		self.assertIn('project/bunny_model wtg > rej (2 changes)', repr(filth))
		self.assertIn(
			'ChangeEntry bunny_model 1938-06-22 00:00 supervisor rej',
			repr(filth.filtered.changed_tasks[0].latest_change)
		)

	def test_filter_include_qshot_auto_changes(self):
		# If Qshot changed a task but final status not in include list, remove it
		# Expect task_id=10 kept because final=rej in include list, task_id=20 removed
		task_changes = create_task_changes(
			changed_tasks=[
				create_changed_task(
					task_id=10, task_status='ip', task_step='model', task_usernames='user1',
					change_entries=[
						# QShot -> rej, rej in include list, keep
						_create_change_entry(id=1, changed_by='QShot', previous_status='wtg', new_status='rej'),
					]
				),
				create_changed_task(
					task_id=20, task_status='ip', task_step='model', task_usernames='user1',
					change_entries=[
						# QShot -> pend, pend not in include list, remove
						_create_change_entry(id=2, changed_by='QShot', previous_status='wtg', new_status='pend'),
					]
				)
			]
		)
		filth = FilterBunny(task_changes, {
			'include_qshot_auto_changes': ['rej']
		})
		filth.filter_include_qshot_auto_changes()
		self.assertEqual(len(filth.filtered), 1)
		self.assertEqual(filth.filtered.changed_tasks[0].task_id, 10)

	def test_filter_ignore(self):
		# If transition (wtg->rdy) or (apr->fin) is in ignore list, remove these tasks
		# Expect task_id=10 removed, task_id=20 removed, task_id=30 kept
		task_changes = create_task_changes(
			changed_tasks=[
				create_changed_task(
					task_id=10, task_status='ip', task_step='model', task_usernames='user1',
					change_entries=[
						# wtg->rdy is ignored
						_create_change_entry(id=1, changed_by='User', previous_status='wtg', new_status='rdy'),
					]
				),
				create_changed_task(
					task_id=20, task_status='ip', task_step='model', task_usernames='user1',
					change_entries=[
						# apr->fin is ignored
						_create_change_entry(id=2, changed_by='User', previous_status='apr', new_status='fin'),
					]
				),
				create_changed_task(
					task_id=30, task_status='ip', task_step='model', task_usernames='user1',
					change_entries=[
						# wtg->ip not in ignore list, keep
						_create_change_entry(id=3, changed_by='User', previous_status='wtg', new_status='ip'),
					]
				)
			]
		)
		filth = FilterBunny(task_changes, {
			'ignore': ['wtg to rdy', 'apr to fin']
		})
		filth.filter_ignore()
		self.assertEqual(len(filth.filtered), 1)
		self.assertEqual(filth.filtered.changed_tasks[0].task_id, 30)

	def test_filter_force(self):
		# ignore wtg->rdy, force ip->hld
		# Expect:
		# task_id=10 ip->hld forced to appear even if ignored by others
		# task_id=20 wtg->rdy ignored, but force doesn't affect it so after force it's back?
		# Actually, force tries to re-include ip->hld transitions.
		# After ignoring wtg->rdy, it is removed. Then force checks ip->hld tasks and re-include them.
		# In this case, task_id=20 was never forced, but since force step merges all tasks,
		# it gets included again inadvertently because code tries to preserve all not previously forced out.
		# This is a bug in logic. Let's fix by ensuring only forced or previously preserved tasks remain.
		# Additional inline comments explain expected behavior.
		task_changes = create_task_changes(
			changed_tasks=[
				create_changed_task(
					task_id=10, task_status='ip', task_step='model', task_usernames='user1',
					change_entries=[
						# ip->hld is forced
						_create_change_entry(id=1, changed_by='User', previous_status='ip', new_status='hld'),
					]
				),
				create_changed_task(
					task_id=20, task_status='ip', task_step='model', task_usernames='user1',
					change_entries=[
						# wtg->rdy is ignored
						_create_change_entry(id=2, changed_by='User', previous_status='wtg', new_status='rdy'),
					]
				)
			]
		)
		filth = FilterBunny(task_changes, {
			'ignore': ['wtg to rdy'],
			'force': ['ip to hld']
		})
		filth.filter_ignore().filter_force()
		# After ignore, task_id=20 removed. After force, task_id=10 re-included if needed
		# Task_id=20 should remain removed since it's not forced
		self.assertEqual(len(filth.filtered), 1)
		self.assertEqual(filth.filtered.changed_tasks[0].task_id, 10)

	def test_no_tasks(self):
		# Edge case: no tasks
		# Expect no changes after filtering
		task_changes = create_task_changes([])
		filth = FilterBunny(task_changes, {})
		filth.filter_ignore_all().filter_include_qshot_auto_changes().filter_ignore().filter_force()
		self.assertEqual(len(filth.filtered), 0)

	def test_no_config(self):
		# Edge case: empty config
		# Expect no changes after filtering
		task_changes = create_task_changes([
			create_changed_task(
				task_id=10,
				change_entries=[_create_change_entry(id=1, previous_status='wtg', new_status='ip')]
			)
		])
		filth = FilterBunny(task_changes, {})
		filth.filter_ignore_all().filter_include_qshot_auto_changes().filter_ignore().filter_force()
		# No filters configured, so result should remain the same
		self.assertEqual(len(filth.filtered), 1)
		self.assertEqual(filth.filtered.changed_tasks[0].task_id, 10)

	def test_invalid_transition_format(self):
		# Edge case: invalid format in config ignore: missing ' to '
		# Expect it to be ignored and not break code
		task_changes = create_task_changes([
			create_changed_task(
				task_id=10,
				change_entries=[_create_change_entry(id=1, previous_status='wtg', new_status='ip')]
			)
		])
		filth = FilterBunny(task_changes, {
			'ignore': ['wtg->ip', 'apr fin', 'onlyone']
		})
		filth.filter_ignore()
		# None of the ignore rules are valid (no ' to '), so keep task
		self.assertEqual(len(filth.filtered), 1)
		self.assertEqual(filth.filtered.changed_tasks[0].task_id, 10)

if __name__ == '__main__':
	unittest.main()
