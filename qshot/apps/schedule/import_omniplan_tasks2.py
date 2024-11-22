# -*- coding: utf-8-*-
"""
COMPLETELY IGNORE commented out code
I repeat IGNORE commented out code, it WILL be removed
Unit tests and docs exist in separate files
"""

from __future__ import annotations

import csv
import datetime as dt
from itertools import groupby
from typing import Optional as opt, List, Tuple
import sqlalchemy
import qshot.sql.events
from qshot.lib.prettytable import PrettyTable
from qshot.sql.model import Task, User, Shot

import logging
import logging.handlers


# Configure logger
def configure_logging(socket_handler=True, console_handler=True) -> logging.Logger:
	LOG = logging.getLogger(__name__)
	LOG.setLevel(logging.DEBUG)
	LOG.propagate = False

	socket_handler = logging.handlers.SocketHandler('localhost', 3983)
	socket_handler.setLevel(logging.DEBUG)

	console_handler = logging.StreamHandler()
	console_handler.setLevel(logging.INFO)
	formatter = logging.Formatter('%(funcName)s: %(message)s # L%(lineno)d')
	console_handler.setFormatter(formatter)

	LOG.addHandler(socket_handler)
	LOG.addHandler(console_handler)
	return LOG

LOG = configure_logging(
	socket_handler=__name__ == '__main__',
	console_handler=__name__ == '__main__'
)
qshot.sql.events.NO_EVENTS2 = True

class OmniKeys:
	ID = 'qID'
	USER = 'Assigned'
	STEP = 'qStep'
	CODE = 'qSeqCode'
	START_DATE = 'Start'
	END_DATE = 'End'
	QS_USERNAME = 'firstname'

class OmniEntry:
	"""
	Represents an entry in the Omni system.

	Attributes:
		id (int): The unique ID of the entry.
		user (str): The user assigned to the entry.
		step (str): The step associated with the entry.
		code (str): The code of the entry.
		start_date (Optional[datetime]): The start date of the task.
		due_date (Optional[datetime]): The due date of the task.
	::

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
	def __init__(self, entry: dict[str, str], strict=False):
		self.id:int = int(entry[OmniKeys.ID])
		self.user:str = entry[OmniKeys.USER]
		self.step:str = entry[OmniKeys.STEP]
		self.code:str = entry[OmniKeys.CODE]

		self.start_date: opt[dt.datetime] = self._parse_date(
			entry.get(OmniKeys.START_DATE), strict
		)
		self.due_date: opt[dt.datetime] = self._parse_date(
			entry.get(OmniKeys.END_DATE), strict
		)

	def __repr__(self) -> str:
		return f"OmniEntry({self.id}, {self.user}, {self.step}, {self.code})"

	def _parse_date(self, date_str: str, strict: bool) -> opt[dt.datetime]:
		"""Parses a date string into a datetime object."""
		if not date_str:
			return None
		try:
			return dt.datetime.strptime(date_str, '%Y-%m-%d')
		except (ValueError, TypeError):
			try:
				return dt.datetime.strptime(date_str, '%d/%m/%Y')
			except (ValueError, TypeError):
				message = f'Could not parse date: {date_str}'
				if strict:
					raise ValueError(message)
				else:
					LOG.warning(message)

def read_csv_data(file_path: str) -> list[OmniEntry]:
	"""Reads data from a CSV file and returns a list of OmniEntry objects. ::

	    >>> read_csv_data('C:\\Users\\jo\\Downloads\\fla_shots_v4.csv')
	    [OmniEntry(357413, Chris, anim, q001.0),
	     OmniEntry(370246, Markus, light, q001.0),
	    etc
	"""
##	missing_id = []
	with open(file_path, 'r') as file:
		reader = csv.DictReader(file)
		data = [dict(row) for row in reader]

	result = []
	for row in data:
		if row[OmniKeys.ID]:
			result.append(OmniEntry(row))
		else:
			name = row[OmniKeys.CODE] or row["Title"]
			if name.startswith('q'):
				LOG.warning(f'No id on {name} - skipping')
##				missing_id.append((row[OmniKeys.CODE] or row["Title"]).lower())
	return result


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

def sync_task_users(
	seq_task: Task,
	omni: OmniEntry,
	user: User,
	shots_by_seq: dict[int, list[Shot]],
	dry_run: bool
) -> None:
	changes = []
	LOG.debug((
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
			LOG.debug(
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
		LOG.debug(f'{seq_task.code} {column} = {seq_date} > {omni_date}')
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
				LOG.debug(f'   {shot_task.code} {column} = {shot_task[column]} > {omni_date}')
				changes.append([
					'Task', shot_task.id, column, shot_task[column], omni_date
				])

				if not dry_run:
					setattr(shot_task, column, omni_date)
	return changes


class QshotData(object):
	def __init__(self, task_ids: list[int], strict=False):
		self.tasks: list[Task] = Task.find(Task.id.in_(task_ids))
		self.user_by_name: dict[str, User] = self._get_users_by_name()

	def _get_qshot_tasks(self, task_ids: list[int], strict: bool) -> list[Task]:
		tasks: list[Task] = Task.find(Task.id.in_(task_ids))

		# maybe move back to main
		found_task_ids = [t.id for t in tasks]
		missing_in_qshot = [id for id in task_ids if id not in found_task_ids]
		if missing_in_qshot:
			message = f'Omniplan contains {len(missing_in_qshot)} Qshot task ids that do not match any entry in Qshot database'
			if strict:
				raise ValueError(message)
			else:
				LOG.warning(message)
		#if no_match_tasks:
		#	print('CSV has %i entries that do not match any task' % len(no_match_tasks))
		#	for entry in no_match_tasks:
		#		print(entry)

	def _get_users_by_name(self) -> dict[str, User]:
		"""Retrieves users from the database and maps usernames to User objects."""
		users: list[User] = User.find()
		userdict = {user.fm_nickname: user for user in users}
		userdict['Jee; Kristian K.'] = userdict['Ove']
		return userdict

class Validator(object):
	def __init__(
		self,
		qshot_tasks: list[Task],
		qshot_users: list[User],
		omni_data: list[OmniEntry],
		strict: bool
	):
		self.qshot_tasks = qshot_tasks
		self.qshot_users = qshot_users
		self.omni_data = omni_data
		self.strict = strict

		self.tasks_missing_in_qshot: list[OmniEntry] = []
		self.users_no_match: list[str] = []

	def validate(self):
		"""Performs validation checks on tasks and users."""
		self.tasks_missing_in_qshot = self._validate_tasks()
		self.users_no_match = self._validate_users()

	def _validate_tasks(self) -> List[OmniEntry]:
		"""Validates that all tasks in the CSV are present in the database."""
		found_task_ids = [t.id for t in self.qshot_tasks]
		missing_in_qshot = [om for om in self.omni_data if om.id not in found_task_ids]
		if missing_in_qshot:
			message = (
				f'Omniplan contains {len(missing_in_qshot)} Qshot task ids'
				f' that do not match any entry in Qshot database'
			)
			if self.strict:
				raise ValueError(message)
			else:
				LOG.warning(message)
		return missing_in_qshot

	def _validate_users(self) -> List[str]:
		"""Validates that all users in the CSV are present in the database."""
		users_in_data = set(om.user for om in self.omni_data)
		users_no_match = sorted(users_in_data - self.qshot_users.keys())
		if users_no_match:
			LOG.warning(
				'CSV has %i users that do not match any user: %s' % (
					len(users_no_match), ', '.join(users_no_match),
				)
			)
			if self.strict:
				raise ValueError('Missing users')
		return users_no_match

class Matcher(object):
	"""Matches Omni data with Qshot data to synchronize tasks and users."""
	def __init__(self, omni_data: list[OmniEntry], qshot_data, sync_different_user: bool = True, strict: bool = False):
		self._sync_different_user = sync_different_user
		self.omni_data = omni_data
		self.qshot_data = qshot_data

		self.validator = Validator(
			qshot_tasks = self.qshot_data.tasks,
			qshot_users = self.qshot_data.user_by_name,
			omni_data = self.omni_data,
			strict = strict
		)
		self.validator.validate()

		# Find matches between tasks and omni entries
		omni_dict = {omni.id: omni for omni in self.omni_data}
		self.matches, self.no_match = self.match_tasks(
			self.qshot_data.tasks, omni_dict, self.qshot_data.user_by_name
		)
		self.match_result: MatchResult = self.categorize_matches(self.matches)
		self.print_match_summary(self.match_result)

	def match_tasks(
		    self,
			tasks: list[Task],
			omni_dict: dict[int, OmniEntry],
			user_by_name: dict[str, User]
		) -> tuple[list[tuple[Task, OmniEntry, opt[User]]], list]:
		"""Matches tasks with data entries and assigns users."""
		matches = []
		no_match = []
		for t in tasks:
			omni_entry = omni_dict[t.id]
##			omni_step = omni_entry.step
			omni_code = f"{omni_entry.code}_{omni_entry.step}"
			if omni_code != t.code:
				LOG.warning(f'Code mismatch: {omni_code} - {t.code}')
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

	def categorize_matches(self, matches: _MatchType) -> MatchResult:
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
		if self._sync_different_user:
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

	def print_match_summary(self, match_result: MatchResult, print_all=False) -> None:
		"""Prints a summary of user matches."""
		def count_stuff(data):
			return (
				len(set(t.sequence_id for t, _, _ in data)),
				len(data)
			)

		for text, data, action, print_tasks in [
			('Different User',          match_result.different_user,     'Sync' if self._sync_different_user else 'Skip', True),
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
					PrettyTable.default_align = "l"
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

def main(file_path, dry_run=False):
	"""Main function for synchronizing OmniPlan and Qshot tasks."""
	omni_data = read_csv_data(file_path)
	omni_dict = {omni.id: omni for omni in omni_data if omni.id}
	qshot_data = QshotData(list(omni_dict))

	matchclass = Matcher(omni_data, qshot_data)
	matches = matchclass.matches
	match_result = matchclass.match_result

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
		sqlalchemy.or_(
			Task.sequence_id.in_(sequence_ids),
			Task.shot_id.in_(shot_ids)
		),
		Task.step.in_(task_steps)
	).all()
	LOG.info(f'Updating {len(shot_tasks)} tasks on {len(shots)} shots...')

	# n+1 avoidance
	shots_by_seq = {s.sequence_id: [] for s in shots}
	for shot in shots:
		shots_by_seq[shot.sequence_id].append(shot)
	# ..................................................................................

	changes = []

	for seq_task, omni, user in match_result.all_changes:
		changes += sync_task_users(seq_task, omni, user, shots_by_seq, dry_run)

	for seq_task, omni in match_result.different_start_date:
		changes += sync_dates(seq_task, omni, 'start_date', shots_by_seq, dry_run)

	for seq_task, omni in match_result.different_due_date:
		changes += sync_dates(seq_task, omni, 'due_date', shots_by_seq, dry_run)

	if not dry_run:
		Task.commit()


if __name__ == "__main__":
	#file_path = os.path.join(os.path.dirname(__file__), 'omniplan.csv'
	main('omniplan.csv', dry_run=False)

