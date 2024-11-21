# -*- coding: utf-8-*-

from __future__ import annotations
import csv
import json
import datetime
import datetime as dt
from typing import Optional as opt
from typing import Optional, List, Tuple, Dict, Any

id = 'qID'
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

SYNC_DIFFERENT_USER = True

class OmniEntry:
	def __init__(self, entry: dict[str, str]):
		self.id:int = int(entry[id])
		self.user:str = entry[USER]
		self.step:str = entry[STEP]
		self.code:str = entry[CODE]

		# Why do Python 3 typehints have to be so bloody unreadable
		if False:
			self.start_date: Optional[dt.datetime] = _parse_date(entry.get(START_DATE))
			self.due_date: Optional[dt.datetime] = _parse_date(entry.get(END_DATE))

		self.start_date = _parse_date(entry.get(START_DATE)) # type: Optional[dt.datetime]
		self.due_date = _parse_date(entry.get(END_DATE)) # type: Optional[dt.datetime]

	def __repr__(self) -> str:
		return f"OmniEntry({self.id}, {self.user}, {self.step}, {self.code})"

	def __getattr__(self, name: str) -> Optional[str|dt.datetime|int]:
		return self.__dict__[name]

	def __getitem__(self, name: str) -> Optional[str|dt.datetime|int]:
		return self.__dict__[name]

	def __setattr__(self, name: str, value: Any) -> None:
		self.__dict__[name] = value

##def get_seqs():
##	from qshot.sql.helpers import execute_query
##	seqs = execute_query('SELECT id, pj, code, step from TASK where sequence_id IS NOT NULL and project_id=1692')
##	return {seq['code']: seq for seq in seqs}

def read_csv_data(
	file_path: str
) -> list[OmniEntry]:
	"""Reads data from a CSV file and returns a list of dictionaries."""
	missing_id = []
	with open(file_path, 'r') as file:
		reader = csv.DictReader(file)
		data = [dict(row) for row in reader]

	result = []
	for row in data:
		if row[id]:
			result.append(OmniEntry(row))
		else:
			print(f'No id on {row[CODE] or row["Title"]} - skipping')
			missing_id.append((row[CODE] or row["Title"]).lower())
	return result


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
	omni_data: list[OmniEntry], task_ids: list[int]
) -> list[OmniEntry]:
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
		#if omni_step in {'fx', '2d'}:
		#	omni_step = 'vfx'
		omni_code = f"{omni_entry.code}_{omni_step}"
		#if (
		#	omni_code != t.code
		#	and (omni_code.split('_')[-1], t.code.split('_')[-1])!=('vfx', 'fx')
		#):
		if omni_code != t.code:
			print(f'Code mismatch: {omni_code} - {t.code}')
			no_match.append((t, omni_entry))
			continue
		user = user_by_name.get(omni_entry.user) if omni_entry.user else None
		matches.append((t, omni_entry, user))
	return matches, no_match

_MatchType = List[Tuple[Task, OmniEntry, Optional[User]]]

class MatchResult:
	def __init__(self):
		self.same_user: _MatchType = []
		self.different_user: _MatchType = []
		self.no_qshot_user: _MatchType = []
		self.no_omni__has_qshot: _MatchType = []
		self.no_nothing: _MatchType = []
		self.all_changes: _MatchType = []
		self.different_start_date: List[Tuple[Task, OmniEntry]] = []
		self.different_due_date: List[Tuple[Task, OmniEntry]] = []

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
	result.all_changes = result.different_user + result.no_qshot_user
	if SYNC_DIFFERENT_USER:
		result.all_changes.extend(result.different_user)
	result.all_changes = sorted(
				result.all_changes, key=lambda x: x[0].code
	)
	# Loop through seq tasks again to check dates
	for t, omni_entry, _ in matches:
		if omni_entry.start_date != t.start_date:
			result.different_start_date.append((t, omni_entry))
		if omni_entry.due_date != t.due_date:
			result.different_due_date.append((t, omni_entry))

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
		('Different User',          match_result.different_user,     'Sync' if SYNC_DIFFERENT_USER else 'Skip', True),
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
				if print_tasks:
					print(table)


def _parse_date(date_str: str) -> opt[dt.datetime]:
	"""Parses a date string into a datetime object."""
	if not date_str:
		return None
	try:
		return dt.datetime.strptime(date_str, '%Y-%m-%d')
	except (ValueError, TypeError):
		try:
			return dt.datetime.strptime(date_str, '%d/%m/%Y')
		except:
			print(f'Could not parse date: {date_str}')
			return None


##def sync_task_dates(
##	matches: list[tuple[Task, OmniEntry, User]]
##) -> None:
##	"""Synchronizes task start and end dates with data."""
##	for t, omni_entry, _ in matches:
##		start_date = _parse_date(omni_entry[START_DATE])
##		due_date = _parse_date(omni_entry[END_DATE])
##		if start_date:
##			t.start_date = start_date
##		if due_date:
##			t.due_date = due_date


def sync_task_users(
	seq_task: Task,
	omni: OmniEntry,
	user: User,
	shots_by_seq: dict[int, list[Shot]],
	dry_run: bool
) -> None:
	CHANGES = []
	sync_task_users(seq_task, omni, user, shots_by_seq, dry_run)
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
	return CHANGES

def sync_dates(
	seq_task:Task,
	omni:OmniEntry,
	column:str,
	shots_by_seq:dict[int, list[Shot]],
    dry_run:bool
):
	CHANGES = []
	seq_date = getattr(seq_task, column)
	omni_date = omni[column]
	if seq_date != omni_date:
		print(f'{seq_task.code} {column} = {seq_date} > {omni_date}')
		CHANGES.append([
			'Task', seq_task.id, column,
			seq_date, omni_date
		])
		seq_shots = shots_by_seq[seq_task.sequence_id]
		for shot in seq_shots:
			shot_tasks = [t for t in shot.tasks if t.step == seq_task.step]
			if shot_tasks:
				shot_task = shot_tasks[0]
				print(f'   {shot_task.code} {column} = {shot_task[column]} > {omni_date}')
				CHANGES.append([
					'Task', shot_task.id, column, shot_task[column], omni_date
				])

				if not dry_run:
					setattr(shot_task, column, omni_date)
	return CHANGES



def main(file_path, dry_run=False):
	data = read_csv_data(file_path)
	print(data)
	# Dict of omni entries keyed by task id
	omni_dict = create_omni_dict(data)
	ids = [om.id for om in data]

	# get corresponding QShot tasks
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

	#
	match_result = categorize_matches(matches)
	print_match_summary(match_result)

	# Prefetch shots with tasks to avoid n+1
	sequence_ids = [t.sequence_id for t, _, _ in matches]
	shots: list[Shot] = Shot.find(
		Shot.sequence_id.in_(sequence_ids),
		joinedload=['tasks'],
		precommit=False
	)

	# Prefetch tasks on shots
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
		CHANGES += sync_task_users(seq_task, omni, user, shots_by_seq, dry_run)

	for seq_task, omni in match_result.different_start_date:
		if omni.start_date != seq_task.start_date:
			print(omni.start_date, '>', seq_task.start_date)
		CHANGES += sync_dates(seq_task, omni, 'start_date', shots_by_seq, dry_run)

	for seq_task, omni in match_result.different_due_date:
		#if omni.due_date != seq_task.due_date:
		#	print(omni.due_date, '>', seq_task.due_date)
		CHANGES += sync_dates(seq_task, omni, 'due_date', shots_by_seq, dry_run)

##	with open(
##		r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\qshot\apps\schedule'
##		r'\fla_shots_v4.csv', 'w'
##	) as f:
##		text = json.dumps(CHANGES)
##		f.write(text.replace(']], [', ']],\n['))

	if not dry_run:
		Task.commit()


if __name__ == "__main__":
	#file_path = r'C:\Users\jo\Downloads\fla_shots_v3_C1_Erlend.csv'
	#file_path = r'C:\Users\jo\Downloads\fla_shots_v4.csv'
	file_path = r'C:\Users\jo\Downloads\fla_shots_v4.csv'
	main(file_path, dry_run=False)
