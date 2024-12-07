"""
### Data Structure


**`DbRow`**:
   Represents a database record containing information about a task, asset, or shot. Core fields:
   - **Task-related**: `task_code`, `task_id`, `task_status`, `task_step`, `task_usernames`
   - **Asset-related**: `asset_code`, `asset_id`, `asset_type`
   - **Shot-related**: `shot_code`, `shot_id`, `sequence_code`, `sequence_id`
   - **Project-related**: `project_id`, `projectname`

2. **`ChangeEntry`**:
   Represents a single change made to a task. Core fields:
   - `change_id`: Unique identifier for the change.
   - `changed`: Timestamp of the change.
   - `changed_by`: User responsible for the change.
   - `new_status`, `previous_status`: Task status before and after the change.
   - Links to the parent task (`_parent`).

3. **`ChangedTask`**:
   Groups changes made to a specific task. Core fields:
   - Inherits all fields from `DbRow`.
   - `change_entries`: List of associated `ChangeEntry` objects.
   - `latest_change`: The most recent change for this task.

4. **`TaskChanges`**:
   Central class for managing and analyzing task changes. Core attributes:
   - `changed_tasks`: List of `ChangedTask` objects.
   - `all_changes`: Flattened list of all `ChangeEntry` objects across tasks.
"""
from __future__ import annotations
import datetime as dt
import json
from copy import deepcopy
import qshot
from qshot.sql.model import Task, Shot, Asset
##from .datatypes import DbRow, ChangeEntry, ChangedTask

import datetime as dt


class _Data:

	def __repr__(self) -> str:
		text = []
		for k, v in self.__dict__.items():
			if v not in (None, ''):
				text.append('{}: {}'.format(k, f"'{v}'" if isinstance(v, str) else v))
		return f"<{self.__class__.__name__} {', '.join(text)} at {hex(id(self))}>"

	def __getitem__(self, key):
		return getattr(self, key)

	def __setitem__(self, key, value):
		setattr(self, key, value)

from dataclasses import dataclass


@dataclass # experiment
class DbRow:
	"""
	Data example: ::

	  {'asset_code': 'addMonolith',
	   'asset_id': 14239,
	   'asset_type': 'Setdress',
	   'project_id': 1692,
	   'projectname': 'fullgass',
	   'sequence_code': None,
	   'sequence_id': None,
	   'shot_code': None,
	   'shot_id': None,
	   'task_code': 'addMonolith_model',
	   'task_id': 358214,
	   'task_status': 'ip',
	   'task_step': 'model',
	   'task_usernames': 'Adrian.d'}
	"""
	def __init__(
			self,
			asset_code: opt[str]=None,
			asset_id: opt[int]=None,
			asset_type: opt[str]=None,
			project_id: opt[int]=None,
			projectname: opt[str]=None,
			sequence_code: opt[str]=None,
			sequence_id: opt[int]=None,
			shot_code: opt[str]=None,
			shot_id: opt[int]=None,
			task_code: opt[str]=None,
			task_id: opt[int]=None,
			task_step: opt[str]=None,
			task_status: opt[str]=None,
			task_usernames: opt[str]=None
		):
		for key, value in locals().copy().items():
			if key not in ('self', '__class__'):
				setattr(self, key, value)
		qshot._BREAKPOINT

	def __getitem__(self, key):
		return getattr(self, key)

	def __setitem__(self, key, value):
		setattr(self, key, value)

class ChangedTask(_Data):
	"""
	Data example: ::
	{
	   'asset_code': 'addMonolith',
	   'asset_id': 14239,
	   'asset_type': 'Setdress',
	   'change_entries': [
	       <ChangeEntry addMonolith_model 2024-12-04 01:00 Jo Jurgens ip>,
		   <ChangeEntry addMonolith_model 2024-12-04 01:00 Jo Jurgens tfix>
		],
	   'link_code': 'addMonolith',
	   'link_id': 14239,
	   'link_type': 'Asset',
	   'project_id': 1692,
	   'projectname': 'fullgass',
	   'sequence_code': None,
	   'sequence_id': None,
	   'shot_code': None,
	   'shot_id': None,
	   'task_code': 'addMonolith_model',
	   'task_id': 358214,
	   'task_status': 'ip',
	   'task_step': 'model',
	   'task_usernames': 'Adrian.d'
	}
	"""

	class keys:
		link_type = 'link_type'
		link_id = 'link_id'
		link_code = 'link_code'
		task_id = 'task_id'
		task_code = 'task_code'
		task_status = 'task_status'
		task_step = 'task_step'
		task_usernames = 'task_usernames'
		project_id = 'project_id'
		projectname = 'projectname'
		sequence_id = 'sequence_id'
		sequence_code = 'sequence_code'
		shot_id = 'shot_id'
		shot_code = 'shot_code'
		asset_id = 'asset_id'
		asset_code = 'asset_code'
		asset_type = 'asset_type'

	def __init__(self, data):
		if isinstance(data, dict):
			data = data.copy()
		else:
			data = data.__dict__.copy()
		self.link_type: str = data.pop('link_type', ('Shot' if data['shot_id'] else 'Asset'))
		self.link_id: int = data.pop('link_id', (data['shot_id'] or data['asset_id']))
		self.link_code: str = data.pop('link_code', (data['shot_id'] or data['asset_id']))
		self.task_id: int = data.pop('task_id')
		self.task_code: str = data.pop('task_code')
		self.task_step: str = data.pop('task_step')
		self.task_usernames: str = data.pop('task_usernames')
		self.project_id: int = data.pop('project_id')
		self.projectname: str = data.pop('projectname')
		self.sequence_id: int = data.pop('sequence_id')
		self.sequence_code: str = data.pop('sequence_code')
		self.shot_id: int = data.pop('shot_id')
		self.shot_code: str = data.pop('shot_code')
		self.asset_id: int = data.pop('asset_id')
		self.asset_code: str = data.pop('asset_code')
		self.asset_type: str = data.pop('asset_type')

		# Possibly redundant to have task status here?
		# We're only really interested in the status on latest ChangedTask
		self.task_status: str = data.pop('task_status')

		#for i, change in data['change_entries']:
		#	if
		##if all([isinstance(x, ChangeEntry) for x in data['change_entries']]):
		#	change_entries = data.pop('change_entries')
		#else:
		change_entries = data.pop('change_entries')
		self.change_entries: list[ChangeEntry] = []
		for change in change_entries:
			if isinstance(change, ChangeEntry):
				change = xxxxchange.__dict__.copy()
			#else:
			#	change = change#.copy()
			if '_parent' in change:
				xxxxchange.pop('_parent', None)
			self.change_entries.append(
				ChangeEntry(**change, parent=self)
			)
		self.change_entries.sort(key=lambda x: x.changed, reverse=True)
		self.latest_change: ChangeEntry = self.change_entries[0]
####		change_entries = [ChangeEntry(**x, parent=self) for x in change_entries]
##		self.change_entries: list[ChangeEntry] = sorted(
##			self.change_entries,
##			key = lambda x: x.changed,
##			reverse = True
##		)
		if data:
			raise ArithmeticError('Unhandled keys in data: %s' % ', '.join(data))


	def text(self):
		count = len(self.change_entries)
		return [
			f"{self.projectname}/{self.task_code}"
			f" {self.latest_change.previous_status or '<none'} > {self.latest_change.new_status}"
			f" ({count} change{'' if count==1 else 's'})"
		]
	def __repr__(self) -> str:
		return f"<ChangedTask {' '.join(self.text())} at {hex(id(self))}>"

	def __deepcopy__(self, memo):
		data = self.__dict__.copy()
		for i, change in enumerate(data['change_entries']):
			change = change.__dict__.copy()
			change.pop('_parent')
			data['change_entries'][i] = change
##		changes = data.pop('change_entries')
##		data['change_entries'] = [{k:v for k, v in self.change_entries if k!='_parent'}]
		return self.__class__(data)

	def __getitem__(self, key):
		return getattr(self, key)

	def __setitem__(self, key, value):
		setattr(self, key, value)

class ChangeEntry(_Data):
	"""
	Data example: ::

	  {'_parent': <ChangedTask fullgass addMonolith_model ip (2 changes)>,
	  'change_id': 7,
	  'changed': datetime.datetime(2024, 12, 4, 1, 0, 13),
	  'changed_by': 'Jo Jurgens',
	  'code': 'task_status_changed_fullgass/addMonolith_model',
	  'new_status': 'tfix',
	  'previous_change': 'Jo',
	  'previous_status': 'apr',
	  'task_id': 358214
	}
	"""
	class keys:
		change_id = 'change_id'
		changed = 'changed'
		changed_by = 'changed_by'
		code = 'code'
		new_status = 'new_status'
		previous_change = 'previous_change'
		previous_status = 'previous_status'
		task_id = 'task_id'

	def __init__(
			self,
			change_id: int,
			changed: dt.datetime,
			changed_by: str,
			code: str,
			new_status: str,
			previous_change: str,
			previous_status: str,
			parent: ChangedTask,
			task: opt[int]=None, # backwards compatibility
			task_id: opt[int]=None, # backwards compatibility
			**unknown_data
		) -> None:
		self._parent = parent
		self.change_id: int = change_id
		self.changed: dt.datetime = changed
		self.changed_by: str = changed_by
		self.code: str = code
		self.new_status: str = new_status
		self.previous_change: str = previous_change
		self.previous_status: str = previous_status
		self.task_id: int = task or task_id
		self.__dict__.update(unknown_data)
		qshot._BREAKPOINT

	def __repr__(self) -> str:
		return (
			f"<ChangeEntry {self._parent.task_code}"
			f" {self.changed.strftime(_DATE_FORMAT)}"
			f" {self.changed_by} {self.new_status}"
			f" at {hex(id(self))}>"
		)
	def text(self):
		return (
			f"{self._parent.task_code}"
			f" {self.changed.strftime(_DATE_FORMAT)}"
			f" {self.changed_by} {self.new_status})"
		)
_DATE_FORMAT = '%Y-%m-%d %H:%M'

from typing import Optional as opt
class TaskChanges:

	def __init__(
			self,
			qshot_job_rows: opt[list[dict]],
			changed_tasks: opt[ChangedTask]=None
		):
		self._raw_data = qshot_job_rows or []

		if changed_tasks:
			self.changed_tasks: ChangedTask = changed_tasks
		else:
			processed = _TaskFetcher(self._raw_data)
			self.changed_tasks: ChangedTask = processed.changed_tasks
		self.all_changes = []
		for ct in self.changed_tasks:
			self.all_changes.extend(ct.change_entries)

##		# just testing:
##		self.mega_organized = self.to_dict(['link_type', 'project_id', 'link_id', 'task_id'])
##		self

	def __repr__(self):
		text = ['<TaskChanges']
		for c in self.changed_tasks:
			text.append('   %s' % c)
		text.append('at %s>' % hex(id(self)))
		return '\n'.join(text)

	def __deepcopy__(self, memo):
		if qshot._NAVIGATION_HELPER:
			ChangedTask.__deepcopy__
			ChangeEntry.__deepcopy__
		return self.__class__(
			qshot_job_rows = deepcopy(self._raw_data),
			changed_tasks = deepcopy(self.changed_tasks)
		)

	def __len__(self):
		return len(self.changed_tasks)

	def __index__(self, index):
		return self.changed_tasks[index]

	def __slice__(self, start, stop):
		return self.changed_tasks[start:stop]

	def to_dict(self, keys: list) -> dict:
		dictdata = {}
		for change in self.changed_tasks:
			key = tuple(change[k] for k in keys)
			assert  key not in dictdata, f"Duplicate key: {key}"
			dictdata[key] = change
		return dictdata

	def filter_tasks(
			self,
			link_type: opt[str]=None,
			link_id: opt[int]=None,
			link_code: opt[str]=None,
			task_id: opt[int]=None,
			task_code: opt[str]=None,
			task_status: opt[str]=None,
			task_step: opt[str]=None,
			project_id: opt[int]=None,
			projectname: opt[str]=None,
			sequence_id: opt[int]=None,
			sequence_code: opt[str]=None
		) -> TaskChanges:
		"""Filters changed tasks based on given attributes."""
		filters = {
			k: v for k, v in locals().items()
			if k not in ('self', '__class__') and v is not None
		}
		filtered_tasks = [
			task for task in self.changed_tasks
			if all(getattr(task, key) == value for key, value in filters.items())
		]
		return TaskChanges(None, changed_tasks=filtered_tasks)

	def filter_changes(
			self,
			change_id: int=None,
			changed: dt.datetime=None,
			changed_by: str=None,
			code: str=None,
			new_status: str=None,
			previous_change: str=None,
			previous_status: str=None,
			task: int=None,
			collapse=True
		) -> list[ChangeEntry]:
		"""Filters change entries based on given attributes.
		if collapse, only return the newest entry per task"""
		filters = {
			k: v for k, v in locals().items()
			if k not in ('self', '__class__', 'collapse') and v is not None
		}
		filtered_changes = [
			change for change in self.all_changes
			if all(getattr(change, key) == value for key, value in filters.items())
		]
		newest_changes = {}
		if collapse:
			for change in filtered_changes:
				task_id = change.task_id
				if (
					task_id not in newest_changes
					or change.changed > newest_changes[task_id].changed
				):
					newest_changes[task_id] = change
		return list(newest_changes.values())

	def group_tasks(self, keys: list[str]) -> dict[tuple, TaskChanges]:
		"""Groups tasks based on the provided attributes."""
		grouped = {}
		for task in self.changed_tasks:
			group_key = tuple(getattr(task, key) for key in keys)
			grouped.setdefault(group_key, []).append(task)
		return {key: TaskChanges(None, changed_tasks=tasks) for key, tasks in grouped.items()}

	def group_changes(self, keys: list[str]) -> dict[tuple, ChangeEntry]:
		"""Groups changes based on the provided attributes."""
		grouped = {}
		for change in self.all_changes:
			group_key = tuple(getattr(change, key) for key in keys)
			grouped.setdefault(group_key, []).append(change)
		return grouped


class _TaskFetcher:
	def __init__(self, qshot_rows):

		# Massage data to group entries by task id
##		qshot_rows_by_task_id = self._massage_data(qshot_rows)
		taskdata = self._fetch_data(qshot_rows)
		self.changed_tasks = list(map(ChangedTask, taskdata))


	def _fetch_data(self, qshot_job_rows: list[dict], error_handling='strict') -> list[DbRow]:
		change_entries_processed = []
		for row in qshot_job_rows:
			# Load payload JSON and extract data
			payload = {}
			try:
				payload = json.loads(row['payload'])
			except json.decoder.JSONDecodeError as e:
				if error_handling == 'strict':
					raise e
				print(f"Error decoding JSON payload: {repr(e)}")

			payload['changed_by'] = payload.get('changed_by', {}).get('name', 'unknown')
			payload['changed'] = row['created_at']
			payload['change_id'] = row['id']
			payload['code'] = row['code']
			change_entries_processed.append(payload)

		# Group entries by task id
		qshot_rows_by_task_id = {}
		for entry in change_entries_processed:
			task_id = entry['task']
			qshot_rows_by_task_id.setdefault(task_id, []).append(entry)

		data = self._fetch_tasks_and_structure_data(
			list(qshot_rows_by_task_id.keys())
		)
		for row in data:
			row['change_entries'] = qshot_rows_by_task_id[row['task_id']]
		return data

	def _fetch_tasks_and_structure_data(self, task_ids: list[int]) -> list[DbRow]:
		"""Query the database for task information"""
		query = (
			Task.query(
				Task.id.label('task_id'),
				Task.code.label('task_code'),
				Task.step.label('task_step'),
				Task.status.label('task_status'),
				Task.usernames.label('task_usernames'),
				Task.projectname.label('projectname'),
				Task.project_id.label('project_id'),
				Shot.id.label('shot_id'),
				Shot.code.label('shot_code'),
				Shot.seqname.label('sequence_code'),
				Shot.sequence_id.label('sequence_id'),
				Asset.id.label('asset_id'),
				Asset.code.label('asset_code'),
				Asset.type.label('asset_type'),
			)
			.outerjoin(Shot, Task.shot_id == Shot.id)
			.outerjoin(Asset, Task.asset_id == Asset.id)
			.where(Task.id.in_(task_ids))
			.order_by(Task.code)
		)
		result = [DbRow(**row._mapping) for row in query.all()]

		# Attach change entries to the task data

		return result
