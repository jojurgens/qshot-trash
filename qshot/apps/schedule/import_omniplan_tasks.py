from __future__ import annotations
import csv
import json
import datetime
from typing import Optional as opt
from typing import Optional, List, Tuple, Dict, Any

ID = 'qID'
USER = 'Assigned'
STEP = 'qStep'
CODE = 'qSeqCode'
START_DATE = 'Start'
END_DATE = 'End'
QS_USERNAME = 'firstname'

from sqlalchemy import or_
import qshot.sql.events
qshot.sql.events.NO_EVENTS2 = True
from qshot.sql.model import Task, User, Shot, Sequence

class OmniEntry:
	def __init__(self, entry: dict[str, str]):
		self.id:int = int(entry[ID])
		self.user:str = entry[USER]
		self.step:str = entry[STEP]
		self.code:str = entry[CODE]
		self.start_date:Optional[datetime.datetime] = parse_date(entry.get(START_DATE))
		self.end_date:Optional[datetime.datetime] = parse_date(entry.get(END_DATE))

	def __repr__(self) -> str:
		return f"OmniEntry({self.id}, {self.user}, {self.step}, {self.code})"

	def __getattr__(self, name: str) -> Optional[str|datetime.datetime|int]:
		return self.__dict__[name]

	def __getitem__(self, name: str) -> Optional[str|datetime.datetime|int]:
		return self.__dict__[name]

	def __setattr__(self, name: str, value: Any) -> None:
		self.__dict__[name] = value



def read_csv_data(
	file_path: str
) -> list[OmniEntry]:
	"""Reads data from a CSV file and returns a list of dictionaries."""
	with open(file_path, 'r') as file:
		reader = csv.DictReader(file)
		data = [dict(row) for row in reader]
	return list(map(OmniEntry, data))


def create_omni_dict(
	data: list[OmniEntry]
) -> dict[int, OmniEntry]:
	"""Creates a dictionary mapping IDs to data entries."""
	return {omni.id: omni for omni in data}

def get_tasks_by_ids(
	ids: list[int]
) -> list[Task]:
	"""Retrieves tasks from the database by IDs."""
	return Task.find(Task.id.in_(ids))


def find_no_match_tasks(
	omni_data: list[OmniEntry], task_ids: list[int]) -> list[OmniEntry]:
	"""Finds data entries with IDs not matching any task."""
	return [om for om in omni_data if om.id not in task_ids]


def print_no_match_tasks(
	no_match_tasks: list[OmniEntry]
) -> None:
	"""Prints entries that do not match any tasks."""
	if no_match_tasks:
		print('CSV has %i entries that do not match any task' % len(no_match_tasks))
		for entry in no_match_tasks:
			print(entry)


def get_users_by_name() -> dict[str, User]:
	"""Retrieves users from the database and maps usernames to User objects."""
	users = User.find()  # type: list[User]
	return {user.fm_nickname: user for user in users}


def find_users_no_match(
		omni_data: list[OmniEntry],
		user_by_name: dict[str, User]
	) -> None:
	"""Identifies users in data not present in the database."""
	users_in_data = set(om.user for om in omni_data)
	users_no_match = sorted(users_in_data - user_by_name.keys())
	if users_no_match:
		print('CSV has %i users that do not match any user' % len(users_no_match))
		for user in users_no_match:
			print(user)


def match_tasks(
		tasks: list[Task],
		omni_dict: dict[int, OmniEntry],
		user_by_name: dict[str, User]
	) -> tuple[list[tuple[Task, OmniEntry, opt[User]]], list]:
	"""Matches tasks with data entries and assigns users."""
	matches = []
	no_match = []
	for t in tasks:
		omni_entry = omni_dict[t.id]
		omni_step = omni_entry.step
		if omni_step in {'fx', '2d'}:
			omni_step = 'vfx'
		omni_code = f"{omni_entry.code}_{omni_step}"
		if omni_code != t.code:
			print(f'Code mismatch: {omni_code} - {t.code}')
			no_match.append((t, omni_entry))
			continue
		user = user_by_name.get(omni_entry.user) if omni_entry.user else None
		matches.append((t, omni_entry, user))
	return matches, no_match

_MatchType = List[Tuple[Task, dict, Optional[User]]]

class MatchResult:
	def __init__(self):
		self.same_user: _MatchType = []
		self.different_user: _MatchType = []
		self.no_qshot_user: _MatchType = []
		self.no_omni__has_qshot: _MatchType = []
		self.no_nothing: _MatchType = []
		self.all_changes: _MatchType = []

def categorize_matches(matches: _MatchType) -> MatchResult:
	"""Categorizes matches based on user assignments."""
	result = MatchResult()

	for t, omni_entry, user in matches:
		if user:
			if user.shortname == t.usernames:
				result.same_user.append((t, omni_entry, user))
			elif t.usernames:
				result.different_user.append((t, omni_entry, user))
			else:
				result.no_qshot_user.append((t, omni_entry, user))
		else:
			if t.usernames:
				result.no_omni__has_qshot.append((t, omni_entry, user))
			else:
				result.no_nothing.append((t, omni_entry, user))
	result.all_changes = sorted(
		result.different_user + result.no_qshot_user, key=lambda x: x[0].code
	)
	return result

from itertools import groupby
from qshot.lib.prettytable import PrettyTable
PrettyTable.default_align = "l"

def print_match_summary(match_result: MatchResult, print_all=1) -> None:
	"""Prints a summary of user matches."""
	def count_stuff(data):
		return (
			len(set(t.sequence_id for t, _, _ in data)),
			len(data)
		)

	for text, data, action, print_tasks in [
		('Different User',          match_result.different_user,     'Skip',     True),
		('No Omni, has Qshot User', match_result.no_omni__has_qshot, 'Skip',     True),
		('Same User',               match_result.same_user,          'Nothing',  False),
		('No Qshot User',           match_result.no_qshot_user,      'Sync',     True),
		('No Data',                 match_result.no_nothing,         'Nothing',  True),
	]:
		if data:
			seqcount, taskcount = count_stuff(data)
			print(f'\n\n{text}: {taskcount} tasks on {seqcount} sequences')
			print(f'  Action: {action}')

			if print_tasks or print_all:
				table = PrettyTable()
				table.field_names = ["Seq", "Step", "Qshot", "Omni"]
				table.align = 'l'

				data.sort(key=lambda x: x[0].sequence_id)
				for _, grouped_tasks in groupby(data, key=lambda x: x[0].sequence_id):
					grouped_list = list(grouped_tasks)
					first_task_code = grouped_list[0][0].code.split('_')[0]

					for i, (task, omni, user) in enumerate(grouped_list):
						step = task.code.split('_')[-1]
						table.add_row([
							first_task_code if i==0 else '', step, task.usernames, omni.user
						])
				print(table)



##def update_tasks_user(
##	matches: list[tuple[Task, OmniEntry, User]]
##) -> None:
##	"""Updates tasks with user assignments."""
##	for t, _, user in matches:
##		t.user = user


def parse_date(date_str: str) -> opt[datetime.datetime]:
	"""Parses a date string into a datetime object."""
	try:
		return datetime.datetime.strptime(date_str, '%Y-%m-%d')
	except (ValueError, TypeError):
		return None


def sync_task_dates(
	matches: list[tuple[Task, OmniEntry, User]]
) -> None:
	"""Synchronizes task start and end dates with data."""
	for t, omni_entry, _ in matches:
		start_date = parse_date(omni_entry[START_DATE])
		end_date = parse_date(omni_entry[END_DATE])
		if start_date:
			t.start_date = start_date
		if end_date:
			t.due_date = end_date

"""
qSeqCode,Assigned,qStep,qID
q001.0,Chris,anim,357413
q001.0,Martin F.,cfx,376059
q001.0,Johan,shottd,374076
q001.0,Patricia,light,370246
q001.0,Johannes,comp,370245
q001.3,Joachim,anim,357414
q001.3,Martin F.,cfx,376060
q001.3,Johan,shottd,374077
q001.3,Markus,light,370249
q001.3,Johannes,comp,370248
q001.7,Sondre,anim,357415
q001.7,Jee,cfx,376061
q001.7,Johan,fx,370253
q001.7,Johan,shottd,374078
q001.7,Markus,light,370252
q001.7,Johannes,comp,370251
q002.0,Chris,anim,357894
q002.0,Johan,shottd,374079
q002.0,Patricia,light,370255
q002.0,Martin F.,cfx,376062
q002.0,Johan,light,370255
q002.0,Johannes,comp,370254
q002.5,William,anim,357895
q002.5,Johan,shottd,374080
q002.5,Patricia,light,370258
q002.5,Martin F.,cfx,376063
q002.5,Johan,light,370258
q002.5,Johannes,comp,370257
"""
def main(dry_run=False):
	"""Orchestrates data synchronization."""
	file_path = r'C:\Users\jo\Downloads\fla_shots_v3_C1_Erlend.csv'
	data = read_csv_data(file_path)
	print(data)

	omni_dict = create_omni_dict(data)
	ids = [om.id for om in data]
	tasks = get_tasks_by_ids(ids)
	task_ids = [t.id for t in tasks]

	# Get the tasks that are in the CSV but not in the database
	no_match_tasks = find_no_match_tasks(data, task_ids)
	print_no_match_tasks(no_match_tasks)

	# get the users from the database
	user_by_name = get_users_by_name()
	find_users_no_match(data, user_by_name)

	# Find matches between tasks and omni entries
	matches, no_match = match_tasks(tasks, omni_dict, user_by_name)


	match_result = categorize_matches(matches)
	print_match_summary(match_result)

	# Prefetch shots with tasks to avoid n+1
	sequence_ids = [t.sequence_id for t, _, _ in matches]
	shots: list[Shot] = Shot.find(
		Shot.sequence_id.in_(sequence_ids),
		joinedload=['tasks'],
		precommit=False
	)

	shot_ids = [s.id for s in shots]
	task_steps = sorted(set(t.step for t, _, _ in matches))
	shot_tasks: list[Task] = Task.query(
		joinedload=['users'],
		precommit=False
	).filter(
		or_(
			Task.sequence_id.in_(sequence_ids),
			Task.shot_id.in_(shot_ids)
		),
		Task.step.in_(task_steps)
	).all()

	print(f'Updating {len(shot_tasks)} tasks on {len(shots)} shots...')
	# n+1 avoidance
	shots_by_seq = {s.sequence_id: [] for s in shots}
	for shot in shots:
		shots_by_seq[shot.sequence_id].append(shot)

	CHANGES = [] # entity type, entity_id, old_value, new_value, summary

	for seq_task, omni, user in match_result.all_changes:
		summary_str = (
			f'{seq_task.code} users = {[user.shortname for usr in seq_task.users]} > {[user.shortname]}'
		)
		print(summary_str)
		CHANGES.append([
			'Task', seq_task.id, 'users',
			[usr.id for usr in seq_task.users],
			[user.id]
		])

		if not dry_run:
			seq_task.users = [user]
			seq_task.usernames = user.shortname

		# Update tasks on all shots linked to sequence
		seq_shots: list[Shot] = shots_by_seq[seq_task.sequence_id]

		for shot in seq_shots:
			shot_tasks = [t for t in shot.tasks if t.step == seq_task.step]
			if shot_tasks:
				shot_task: Task = shot_tasks[0]
				summary_str = (
					f'{shot_task.code}'
					f' users:  {[user.shortname for usr in shot_task.users]}'
					f' > {[user.shortname]}'
				)
				print('   ',summary_str)
				CHANGES.append([
					'Task', shot_task.id, 'users',
					[usr.id for usr in shot_task.users],
					[user.id]
				])

				if not dry_run:
					shot_task.users = [user]
					shot_task.usernames = user.shortname
	with open(
		r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\qshot\apps\schedule'
		r'\import_omniplan_tasks3.json', 'w'
	) as f:
		text = json.dumps(CHANGES)
		f.write(text.replace(']], [', ']],\n['))

	if not dry_run:
		Task.commit()
####		Task
##	update_tasks_user(match_result.all_changes)
##	sync_task_dates(matches)


if __name__ == "__main__":
	main(dry_run=False)
