# -*- coding: utf-8-*-

from __future__ import annotations

import csv
import datetime as dt
from typing import Optional as opt, List, Tuple, Any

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

SYNC_DIFFERENT_USER = True

class OmniEntry:
	""" ::

	  >>> omni = OmniEntry({
	          'qID': '357413', 'Assigned': 'Chris', 'qStep': 'anim',
	  ...     'qSeqCode': 'q001.0', 'Start': '20/09/2024', 'End': '26/11/2024'
	  ... })
	  >>> omni
	  OmniEntry(357413, Chris, anim, q001.0)
	  >>> omni.__dict__
	  {'id': 357413,
	   'user': 'Chris',
	   'step': 'anim',
	   'code': 'q001.0',
	   'start_date': datetime.datetime(2024, 9, 20, 0, 0),
	   'due_date': datetime.datetime(2024, 11, 26, 0, 0)}
	"""
	def __init__(self, entry: dict[str, str]):
		# data looks like this:
		"""{'WBS Number': '1.1.1', 'Title': 'q001.0_anim', 'Start': '20/09/2024', 'End': '26/11/2024', 'Duration hours': '360', 'Duration': '2mo 1w 3d', 'Effort days': '23', 'Effort': '1mo 3d', 'Completed': '87�\xa0%', 'Task Cost': '', 'Assigned': 'Chris', 'Planned Start': '18/09/2024', 'Start Variance': '2d', 'Planned End': '20/11/2024',
		'End Variance': '4d', 'Start After': '', 'End Before': '', 'Prerequisites': '', 'Notes': '', 'Priority': '0', 'Resources Cost': '', 'Total Task Cost': '', 'inQS': '1', 'qShots': '13', 'qLocation': 'flaTownSquareExt', 'qTimeOfDay': '', 'qAdjust': '0', 'qFrames': '1370', 'qRemain': '0', 'qStep': 'anim', 'qWorked': '0',
		'qTags': 'Production', 'qID': '357413', 'qTitle': 'q001.0 - One man show 1_3', 'qSeqCode': 'q001.0', 'qProject': 'fullgass', 'qBid': '18', 'qChars': 'Production', 'qSeconds': '57,08', 'qStatus': 'wtg', 'right': ''}
		"""
		entry = {k: entry.get(k) for k in (ID, USER, STEP, CODE, START_DATE, END_DATE)}
		self.id:int = int(entry[ID])
		self.user:str = entry[USER]
		self.step:str = entry[STEP]
		self.code:str = entry[CODE]

		self.start_date: opt[dt.datetime]  = _parse_date(entry.get(START_DATE))
		self.due_date: opt[dt.datetime] = _parse_date(entry.get(END_DATE))

	def __repr__(self) -> str:
		return f"OmniEntry({self.id}, {self.user}, {self.step}, {self.code})"

	def __getattr__(self, name: str) -> opt[str|dt.datetime|int]:
		return self.__dict__[name]

	def __getitem__(self, name: str) -> opt[str|dt.datetime|int]:
		return self.__dict__[name]

	def __setattr__(self, name: str, value: Any) -> None:
		self.__dict__[name] = value

def read_csv_data(
	file_path: str
) -> list[OmniEntry]:
	"""Reads data from a CSV file and returns a list of dictionaries. ::

	    >>> read_csv_data('C:\\Users\\jo\\Downloads\\fla_shots_v4.csv')
	    [OmniEntry(357413, Chris, anim, q001.0),
	     OmniEntry(376059, Martin F., cfx, q001.0),
	     OmniEntry(374076, Johan, shottd, q001.0),
	     OmniEntry(370246, Markus, light, q001.0),
	     OmniEntry(370245, Johannes, comp, q001.0),
	    etc
	"""

	# Csv looks like this:
	"""
	WBS Number,Title,Start,End,Duration hours,Duration,Effort days,Effort,Completed,Task Cost,Assigned,Planned Start,Start Variance,Planned End,End Variance,Start After,End Before,Prerequisites,Notes,Priority,Resources Cost,Total Task Cost,inQS,qShots,qLocation,qTimeOfDay,qAdjust,qFrames,qRemain,qStep,qWorked,qTags,qID,qTitle,qSeqCode,qProject,qBid,qChars,qSeconds,qStatus,right
	1.1.1,q001.0_anim,20/09/2024,26/11/2024,360,2mo 1w 3d,23,1mo 3d,87 %,,Chris,18/09/2024,2d,20/11/2024,4d,,,,,0,,,1,13,flaTownSquareExt,,0,1370,0,anim,0,Production,357413,q001.0 - One man show 1_3,q001.0,fullgass,18,Production,"57,08",wtg,
	1.1.2,q001.0_cfx,29/11/2024,02/12/2024,15,2d,2,2d,0 %,,Martin F.,29/11/2024,0s,02/12/2024,0s,,,1.1.1,,0,,,1,13,flaTownSquareExt,,0,1370,0,cfx,0,Production,376059,q001.0 - One man show 1_3,q001.0,fullgass,30,Production,"57,08",wtg,"Solan,Ludvig,Reodor,Pilt."
	1.1.3,q001.0_shottd,03/12/2024,03/12/2024,"7,5",1d,1,1d,0 %,,Johan,03/12/2024,0s,03/12/2024,0s,,,1.1.2,,0,,,1,13,flaTownSquareExt,,0,1370,0,shottd,0,Production,374076,q001.0 - One man show 1_3,q001.0,fullgass,1,Production,"57,08",wtg,
	1.1.4,q001.0_light,04/12/2024,06/12/2024,"22,5",3d,3,3d,0 %,,Markus,05/12/2024,-1d,10/12/2024,-2d,,,1.1.3,,0,,,1,13,flaTownSquareExt,,0,1370,0,light,0,Production,370246,q001.0 - One man show 1_3,q001.0,fullgass,3,Production,"57,08",wtg,flaTownSquareExt
	"""

	missing_id = []
	with open(file_path, 'r') as file:
		reader = csv.DictReader(file)
		data = [dict(row) for row in reader]

	result = []
	for row in data:
		if row[ID]:
			result.append(OmniEntry(row))
		else:
			print(f'No id on {row[CODE] or row["Title"]} - skipping')
			missing_id.append((row[CODE] or row["Title"]).lower())
	return result


def _create_omni_dict(
	data: list[OmniEntry]
) -> dict[int, OmniEntry]:
	"""Creates a dict mapping IDs to data entries. ::

	   {357413: OmniEntry(357413, Chris, anim, q001.0),
	    370246: OmniEntry(370246, Markus, light, q001.0), etc...
	"""
	return {omni.id: omni for omni in data}

def _get_tasks_by_ids(
	ids: list[int]
) -> list[Task]:
	"""Retrieves tasks from the database by task ids stored in OmniPlan. ::

	    [Task('fullgass/q001.0_anim/Chris/rev', id=357413),
	     Task('fullgass/q001.0_light/Markus.B/wtg', id=370246), etc...
	"""
	return Task.find(Task.id.in_(ids))


def _find_no_match_tasks(
	omni_data: list[OmniEntry], task_ids: list[int]
) -> list[OmniEntry]:
	"""Finds data entries with IDs not matching any task."""
	return [om for om in omni_data if om.id not in task_ids]


def _print_no_match_tasks(
	no_match_tasks: list[OmniEntry]
) -> None:
	"""Prints entries that do not match any tasks."""
	if no_match_tasks:
		print('CSV has %i entries that do not match any task' % len(no_match_tasks))
		for entry in no_match_tasks:
			print(entry)


def _get_users_by_name() -> dict[str, User]:
	"""Retrieves users from the database and maps usernames to User objects."""
	users = User.find()  # type: list[User]
	userdict = {user.fm_nickname: user for user in users}
	userdict['Jee; Kristian K.'] = userdict['Ove']
	return userdict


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
		omni_code = f"{omni_entry.code}_{omni_step}"
		if omni_code != t.code:
			print(f'Code mismatch: {omni_code} - {t.code}')
			no_match.append((t, omni_entry))
			continue
		user = user_by_name.get(omni_entry.user) if omni_entry.user else None
		matches.append((t, omni_entry, user))
		"""
		Examples of what local values may look like at this point:
		t           Task('fullgass/q001.0_light/PatriciaD. Cid/wtg', id=370246)
		t.users     [<User('patricia.cid', id=1061)]
		omni_entry  OmniEntry(370246, Markus, light, q001.0)
		omni_code   'q001.0_light'
		t.code      'q001.0_light'
		user <User('markus.bruland', id=1146)

		matches[-1]:
		  (Task('fullgass/q001.0_light/PatriciaD. Cid/wtg', id=370246),
		   OmniEntry(370246, Markus, light, q001.0),
		   <User('markus.bruland', id=1146))
		 """
	return matches, no_match

_MatchType = List[Tuple[Task, OmniEntry, opt[User]]]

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
	result.all_changes = result.no_qshot_user[:]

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

def sync_task_users(
	seq_task: Task,  # eg Task('fullgass/q001.0_s001.0_light/PatriciaD. Cid/wtg', id=367556)
	omni: OmniEntry, # OmniEntry(370246, Markus, light, q001.0)
	user: User,      # <User('markus.bruland', id=1146)
	shots_by_seq: dict[int, list[Shot]],
	dry_run: bool
) -> None:
	changes = []
	print((
		f'{seq_task.code} qshot: {[usr.fm_nickname for usr in seq_task.users]} - omni: {omni.user} '
	))

	changes.append([
		'Task', seq_task.id, 'users',
		[usr.id for usr in seq_task.users],
		[user.id]
	]) # eg: ['Task', 370246, 'users', [1146], [1146]]

	# Example of task before:
	#  seq_task:
	#      Task('fullgass/q001.0_light/PatriciaD. Cid/wtg', id=370246)
	#  seq_task.users:
	#      [<User('patricia.cid', id=1061)]

	if not dry_run:
		seq_task.users = [user]
		seq_task.usernames = user.shortname

	# Example of task after:
	#  seq_task:
	#      Task('fullgass/q001.0_light/Markus.B/wtg', id=370246)
	#  seq_task.users:
	#      [<User('markus.bruland', id=1146)]

	# Update tasks on all shots linked to sequence
	seq_shots: list[Shot] = shots_by_seq[seq_task.sequence_id]

	for shot in seq_shots:
		shot_tasks = [t for t in shot.tasks if t.step == seq_task.step]
		if shot_tasks:
			shot_task: Task = shot_tasks[0]
			print(
				f'{shot_task.code}'
				f' users:  {[usr.shortname for usr in shot_task.users]}'
				f' > {[user.shortname]}'
			)

			changes.append([
				'Task', shot_task.id, 'users',
				[usr.id for usr in shot_task.users],
				[user.id]
			]) # eg ['Task', 367556, 'users', [1061], [1146]]

			if not dry_run:
				shot_task.users = [user]
				shot_task.usernames = user.shortname
	return changes

def sync_dates(
	seq_task:Task,
	omni:OmniEntry,
	column:str,
	shots_by_seq:dict[int, list[Shot]],
    dry_run:bool
):
	changes = []
	seq_date = getattr(seq_task, column)
	omni_date = omni[column]
	if seq_date != omni_date:
		print(f'{seq_task.code} {column} = {seq_date} > {omni_date}')
		changes.append([
			'Task', seq_task.id, column,
			seq_date, omni_date
		])
		if not dry_run:
			setattr(seq_task, column, omni_date)
		seq_shots = shots_by_seq[seq_task.sequence_id]
		for shot in seq_shots:
			shot_tasks = [t for t in shot.tasks if t.step == seq_task.step]
			if shot_tasks:
				shot_task = shot_tasks[0]
				print(f'   {shot_task.code} {column} = {shot_task[column]} > {omni_date}')
				changes.append([
					'Task', shot_task.id, column, shot_task[column], omni_date
				])

				if not dry_run:
					setattr(shot_task, column, omni_date)
	return changes


class MatchOmniQShot(object):
	def __init__(self, csv_path):
		self.omni_data = read_csv_data(file_path)
		self.omni_dict = _create_omni_dict(self.omni_data)
		ids = [om.id for om in self.omni_data]

		# get corresponding QShot tasks
		self.qshot_tasks = _get_tasks_by_ids(ids)
		task_ids = [t.id for t in self.qshot_tasks]

		# Get the tasks that are in the CSV but not in the database
		self.no_match_tasks = _find_no_match_tasks(self.omni_data, task_ids)
		_print_no_match_tasks(self.no_match_tasks)

		# get the users from the database
		self.user_by_name = _get_users_by_name()
		find_users_no_match(self.omni_data, self.user_by_name)

		# Find matches between tasks and omni entries
		self.matches, self.no_match = match_tasks(
			self.qshot_tasks, self.omni_dict, self.user_by_name
		)
		self.match_result: MatchResult = categorize_matches(self.matches)
		print_match_summary(self.match_result)


NEW = True
if NEW:
	import qshot.apps.schedule.import_omniplan_tasks2 as  cock

def main(file_path, dry_run=False):
	data = read_csv_data(file_path)
	print(data)
	# Dict of omni entries keyed by task id
	omni_dict = _create_omni_dict(data)
	ids = [om.id for om in data]

	# get corresponding QShot tasks
	tasks = _get_tasks_by_ids(ids)
	task_ids = [t.id for t in tasks]

	# Get the tasks that are in the CSV but not in the database
	no_match_tasks = _find_no_match_tasks(data, task_ids)
	_print_no_match_tasks(no_match_tasks)

	# get the users from the database
	user_by_name = _get_users_by_name()
	find_users_no_match(data, user_by_name)

	# Find matches between tasks and omni entries
	matches, no_match = match_tasks(tasks, omni_dict, user_by_name)

	match_result: MatchResult = categorize_matches(matches)
	print_match_summary(match_result)
##	if NEW:
##		omni2_data = cock.read_csv_data(file_path)
##		omni2_dict = {omni.id: omni for omni in omni2_data if omni.id}
##		qshot2_data = cock.QshotData(list(omni2_dict))
##
##		matchclass = cock.Matcher(omni2_data, qshot2_data)
##		matches = matchclass.matches
##
##	if NEW:
##		assert match_result.all_changes == matchclass.match_result.all_changes
##		assert match_result.different_start_date == matchclass.match_result.different_start_date
##		assert match_result.different_due_date == matchclass.match_result.different_due_date
##		assert len(data) == len(matchclass.omni_data)
##		assert len(omni_dict) == len({omni.id: omni for omni in matchclass.omni_data})
##		assert len(ids) == len([om.id for om in matchclass.omni_data])
##		assert task_ids == [t.id for t in matchclass.qshot_data.tasks]
##		assert user_by_name == matchclass.qshot_data.user_by_name
##		assert matches == matchclass.matches
##		assert len(no_match) == len(matchclass.no_match)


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
	# ..................................................................................

	changes = [] # entity type, entity_id, old_value, new_value, summary

	for seq_task, omni, user in match_result.all_changes:
		changes += sync_task_users(seq_task, omni, user, shots_by_seq, dry_run)

	for seq_task, omni in match_result.different_start_date:
		if omni.start_date != seq_task.start_date:
			print(omni.start_date, '>', seq_task.start_date)
		changes += sync_dates(seq_task, omni, 'start_date', shots_by_seq, dry_run)

	for seq_task, omni in match_result.different_due_date:
		#if omni.due_date != seq_task.due_date:
		#	print(omni.due_date, '>', seq_task.due_date)
		changes += sync_dates(seq_task, omni, 'due_date', shots_by_seq, dry_run)

	if not dry_run:
		Task.commit()


if __name__ == "__main__":
	file_path = r'C:\Users\jo\Downloads\fla_shots_v4.csv'
	main(file_path, dry_run=False)

