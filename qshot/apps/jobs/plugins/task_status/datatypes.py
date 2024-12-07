class _Data:

	def __repr__(self) -> str:
		text = []
		for k, v in self.__dict__.items():
			if v not in (None, ''):
				text.append('{}: {}'.format(k, f"'{v}'" if isinstance(v, str) else v))
		return f"<{self.__class__.__name__} {', '.join(text)}>"

	def __getitem__(self, key):
		return getattr(self, key)

	def __setitem__(self, key, value):
		setattr(self, key, value)

from dataclasses import dataclass


@dataclass # experiment
class DbRow:
	"""
	Experiment to please the anal type hinting hipsters among us. This is
	only ever populated with database data, so pretty much a total waste of
	time. Think I'll stick to the boomer approach.
	"""
	asset_code: str
	asset_id: int
	asset_type: str
	project_id: int
	projectname: str
	sequence_code: str
	sequence_id: int
	shot_code: str
	shot_id: int
	task_code: str
	task_id: int
	task_step: str
	task_status: str
	task_usernames: str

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

	##def __setattr__(self, name, value):
	##	expected_type = self.__annotations__.get(name)
	##	if expected_type and not isinstance(value, expected_type):
	##		raise TypeError(f"Expected {name} to be of type {expected_type}, got {type(value)}")
	##	super().__setattr__(name, value)

	def __getitem__(self, key):
		return getattr(self, key)

	def __setitem__(self, key, value):
		setattr(self, key, value)

class ChangedTask(_Data):
	class keys:
		link_type = 'link_type'
		link_id = 'link_id'
		link_code = 'link_code'
		task_id = 'task_id'
		task_code = 'task_code'
		task_status = 'task_status'
		task_step = 'task_step'
		project_id = 'project_id'
		projectname = 'projectname'
		sequence_id = 'sequence_id'
		sequence_code = 'sequence_code'

	def __init__(self, data):
		self.link_type: str = 'Shot' if data['shot_id'] else 'Asset'
		self.link_id: int = data['shot_id'] or data['asset_id']
		self.link_code: str = data['shot_code'] or data['asset_code']
		self.task_id: int = data['task_id']
		self.task_code: str = data['task_code']
		self.task_status: str = data['task_status']
		self.task_step: str = data['task_step']
		self.project_id: int = data['project_id']
		self.projectname: str = data['projectname']
		self.sequence_id: int = data['sequence_id']
		self.sequence_code: str = data['sequence_code']

		change_entries = [ChangeEntry(**x, parent=self) for x in data['change_entries']]
		self.change_entries: list[ChangeEntry] = sorted(
			change_entries,
			key = lambda x: x.changed,
			reverse = True
		)

	def __repr__(self) -> str:
		return f"<ChangedTask {self.text()}>"

	def text(self):
		count = len(self.change_entries)
		return (
			f"{self.projectname} {self.task_code} {self.task_status}"
			f" ({count} change{'' if count==1 else 's'})"
		)

	def __getitem__(self, key):
		return getattr(self, key)

	def __setitem__(self, key, value):
		setattr(self, key, value)

class ChangeEntry(_Data):
	class keys:
		change_id = 'change_id'
		changed = 'changed'
		changed_by = 'changed_by'
		code = 'code'
		new_status = 'new_status'
		previous_change = 'previous_change'
		previous_status = 'previous_status'
		task_id = 'task_id'

	def __init__(self,
				 change_id: int,
				 changed: dt.datetime,
				 changed_by: str,
				 code: str,
				 new_status: str,
				 previous_change: str,
				 previous_status: str,
				 task: int,
				 parent: ChangedTask) -> None:
		self._parent = parent
		self.change_id: int = change_id
		self.changed: dt.datetime = changed
		self.changed_by: str = changed_by
		self.code: str = code
		self.new_status: str = new_status
		self.previous_change: str = previous_change
		self.previous_status: str = previous_status
		self.task_id: int = task

	def __repr__(self) -> str:
		return (
			f"<ChangeEntry {self._parent.task_code} {self.changed.strftime('%Y-%m-%d %H:%M')}"
			f" {self.changed_by} {self.new_status}>"
		)