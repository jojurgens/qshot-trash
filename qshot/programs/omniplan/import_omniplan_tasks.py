"""
Module for synchronizing tasks and user assignments between OmniPlan CSV data
and Qshot database tasks.


- Ensure OmniPlan tasks contain the correct custom fields that map directly to Qshot tasks:
  - `qID`: The Qshot task ID. This must match an existing Qshot task (check the *Auditing/Id* column in the Qshot task page).
  - `Assigned`: The user’s *OmniPlan Name* as it appears in Qshot. Must match one existing Qshot user.
  - `Start` and `End`: Dates in formats accepted by the importer (e.g. `dd/mm/yyyy`).

  The following can be left out, though Qshot will show a warning
  - `qSeqCode`: The sequence code from Qshot. This must match how sequences are named in Qshot.
  - `qStep`: The Qshot step name. Must match the step naming used in Qshot.

- Confirm that each OmniPlan task you want to sync has a valid `qID`. Do not rely on task names alone; the importer matches tasks *only* by `qID`.

- Keep OmniPlan user assignments consistent with the exact user short names as set in Qshot.
- If a user name in OmniPlan differs from Qshot, it won’t sync. Update the **OmniPlan Username** column on the Admin/User page in Qshot.

- Before exporting from OmniPlan, review:
  - Each relevant task line includes `qID`.
  - Dates are correct and formatted correctly.
  - Users and steps are spelled exactly as they appear in Qshot.

- When the CSV is imported, tasks with matching IDs and codes update automatically:
  - Existing Qshot task user assignments update to match OmniPlan’s `Assigned` user.
  - Start and end dates in Qshot adjust to match OmniPlan’s `Start` and `End`.
  - Tasks without matching users or steps remain unchanged.

- If issues occur, check the messages sjhown in the comman window by the importer, and check against the CSV content. Adjust any non-matching fields in OmniPlan and export again.

- After running the importer, a summary of changes is logged. Examine these logs to confirm that tasks and assignments updated as intended.

The importer saves an undo log in case something goes very wrong, but the actual undo functionality has not been implemented yet.

------------------------------------------------------------------------------------------


Features:
- Reads OmniPlan task data from CSV files and maps them to Qshot tasks.
- Synchronizes user assignments and task dates.
- Provides validation for missing or mismatched tasks and users.
- Supports saving change logs and generating Markdown summaries.

Classes:
- `OmniEntry`: Represents a task entry in the OmniPlan system.
- `MatchResult`: Categorizes matched Qshot and OmniPlan tasks.
- `Validator`: Validates the consistency of OmniPlan and Qshot data.
- `Matcher`: Matches and categorizes OmniPlan tasks with Qshot tasks.
- `QshotData`: Retrieves Qshot tasks and user data.

Functions:
- `read_csv_data`: Parse OmniPlan CSV into OmniEntry objects.
- `sync_task_users`: Update user assignments in Qshot tasks and related data.
- `sync_dates`: Synchronize task start and due dates.
- `save_changes_log`: Save change details as JSON and Markdown summaries.
- `import_omniplan_tasks`: Main function for syncing OmniPlan and Qshot tasks.


Command Line Interface:
- Supports arguments for input file path, interactive mode, and dry-run simulation. ::

    usage: import_omniplan_tasks.py [-h] [-interactive] [-dry_run] [-testdb] filepath

    positional arguments:
      filepath      Path to CSV file

    optional arguments:
      -interactive  Ask for confirmation before saving to database
      -dry_run      Run sync without saving any changes
      -testdb       Use test database

"""

from __future__ import annotations

import os, sys
import datetime as dt
import csv
import json
import argparse
from itertools import groupby
from typing import Optional as opt, List, Tuple
import sqlalchemy

if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	x = os.path.dirname(__file__)
	while not os.path.exists(x + '/_qshot_bootstrap.py'):
		x = os.path.dirname(x)
	sys.path.insert(1, x)


if '-testdb' in sys.argv:
	os.environ['QSHOT_TEST_DB'] = '1'

from qshot import Path as Qpath
from qshot.lib.prettytable import PrettyTable
from qshot.sql.model import Task, User, Shot


import logging
import logging.handlers


def _configure_logging(socket_handler=True, console_handler=True) -> logging.Logger:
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

LOG = _configure_logging(
	socket_handler=__name__ == '__main__',
	console_handler=__name__ == '__main__'
)

#import qshot.sql.events
#qshot.sql.events.NO_EVENTS2 = True

ERROR_HANDLING = 'warn'
LOG_DIR = 'S:\Schedule\qshot\omniplan_imports'



class _OmniKeys:
	ID = 'qID'
	WBS = 'WBS Number'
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
		self.wbs:str = entry[_OmniKeys.WBS]
		self.id:int = int(entry[_OmniKeys.ID])
		self.user:str = entry[_OmniKeys.USER]
		self.step:str = entry[_OmniKeys.STEP]
		self.code:str = entry[_OmniKeys.CODE]

		self.start_date: opt[dt.datetime] = self._parse_date(
			entry.get(_OmniKeys.START_DATE), strict
		)
		self.due_date: opt[dt.datetime] = self._parse_date(
			entry.get(_OmniKeys.END_DATE), strict
		)

	def __repr__(self) -> str:
		return f"OmniEntry({self.id}, {self.user}, {self.step}, {self.code})"

	def __getitem__(self, key):
		return getattr(self, key)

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

# TODO: Make this a class. Handle errors as described above`
# TODO: Make _omniKeys part of this reader class
def read_csv_data(file_path: str) -> list[OmniEntry]:
	"""Reads data from a CSV file and returns a list of OmniEntry objects. ::

	    >>> read_csv_data('C:\\Users\\jo\\Downloads\\fla_shots_v4.csv')
	    [OmniEntry(357413, Chris, anim, q001.0),
	     OmniEntry(370246, Markus, light, q001.0),
	    etc
	"""
	with open(file_path, 'r', encoding='utf-8-sig') as file:
		reader = csv.DictReader(file)
		data = [dict(row) for row in reader]

	result = []
	for row in data:
		if row[_OmniKeys.ID]:
			result.append(OmniEntry(row))
		else:
			name = row[_OmniKeys.CODE] or row["Title"]
			if name.startswith('q'):
				LOG.warning(f'No id on {name} - skipping')
	return result


_MatchType = List[Tuple[Task, OmniEntry, opt[User]]]
class MatchResult:
	"""
	Represents the result of matching Qshot and OmniPlan tasks.

	* `different_user` (`Task`, `OmniEntry`, `User`):
	   QShot/OmniPlan tasks with different users assigned.
	* `no_qshot_user` (`Task`, `OmniEntry`, `User`):
	   Qshot/Omni tasks where the Qshot task has no user, while the Omni task does.
	* `no_omni_user` (`Task`, `OmniEntry`, `User`):
	   Qshot/Omni tasks where the Qshot task has a user assigned, while the Omni task does not.
	* `no_user_changes`:
	   Tasks with no changes to users.
	* `all_user_changes`: All changes that need to be made (will be deprecated).
	* `different_due_date`:
	   Qshot/Omni tasks with different due dates.
	* `different_start_date`:
	   Qshot/Omni tasks with different due dates.
	* `same_user`: Tasks with the same user.

	Each entry contains a pair of matching Qshot and omniPlan tasks - and in
	some cases a QShot user object representing the user that is assigned to the
	OmniPlan task
	"""
	def __init__(self):
		self.same_user: _MatchType = []
		self.different_user: _MatchType = []
		self.no_qshot_user: _MatchType = []
		self.no_omni_user: _MatchType = []
		self.no_user_changes: _MatchType = []
		self.all_user_changes: _MatchType = []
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
	changes.append({
		"task_id": seq_task.id,
		"task_code": seq_task.code,
		"column": "users",
		"old_value": [usr.id for usr in seq_task.users],
		"new_value": [user.id],
		"old_user": seq_task.usernames,
		"new_user": user.fm_nickname
	})

	if not dry_run:
		seq_task.users = [user]
		seq_task.usernames = user.shortname

	# Update tasks on all shots linked to sequence
	seq_shots: list[Shot] = shots_by_seq[seq_task.sequence_id]

	for shot in seq_shots:
		shot_tasks = [t for t in shot.tasks if t.step == seq_task.step]
		if shot_tasks:
			shot_task: Task = shot_tasks[0]
			LOG.debug(f'{shot_task.code} users:  {[usr.shortname for usr in shot_task.users]} > {[user.shortname]}')

			changes.append({
				"task_id": shot_task.id,
				"task_code": shot_task.code,
				"column": "users",
				"old_value": [usr.id for usr in shot_task.users],
				"new_value": [user.id],
				"old_user": shot_task.usernames,
				"new_user": user.fm_nickname
			})

			if not dry_run:
				shot_task.users = [user]
				shot_task.usernames = user.shortname
	return changes

def sync_dates(
	seq_task: Task,
	omni: OmniEntry,
	column: str,
	shots_by_seq: dict[int, list[Shot]],
	dry_run: bool
) -> None:
	changes = []
	seq_date = getattr(seq_task, column)
	omni_date = omni[column]
	if seq_date != omni_date:
		LOG.debug(f'{seq_task.code} {column} = {seq_date} > {omni_date}')
		changes.append({
			"task_id": seq_task.id,
			"task_code": seq_task.code,
			"column": column,
			"old_value": seq_date,
			"new_value": omni_date,
			"old_user": None,
			"new_user": None
		})
		if not dry_run:
			setattr(seq_task, column, omni_date)

		seq_shots = shots_by_seq[seq_task.sequence_id]
		for shot in seq_shots:
			shot_tasks = [t for t in shot.tasks if t.step == seq_task.step]
			if shot_tasks:
				shot_task = shot_tasks[0]
				LOG.debug(f'   {shot_task.code} {column} = {getattr(shot_task, column)} > {omni_date}')
				changes.append({
					"task_id": shot_task.id,
					"task_code": shot_task.code,
					"column": column,
					"old_value": getattr(shot_task, column),
					"new_value": omni_date,
					"old_user": None,
					"new_user": None
				})

				if not dry_run:
					setattr(shot_task, column, omni_date)
	return changes


class QshotData(object):
	# ToDo: Handle errors as described above
	def __init__(self, task_ids: list[int], strict=False):
		self.tasks: list[Task] = Task.find(Task.id.in_(task_ids), precommit=False)
		self.user_by_name: dict[str, User] = self._get_users_by_name()

	def _get_qshot_tasks(self, task_ids: list[int], strict: bool) -> list[Task]:
		tasks: list[Task] = Task.find(Task.id.in_(task_ids))

		found_task_ids = [t.id for t in tasks]
		missing_in_qshot = [id for id in task_ids if id not in found_task_ids]
		if missing_in_qshot:
			message = (
				f'Omniplan contains {len(missing_in_qshot)} Qshot task ids that'
				f' do not match any entry in Qshot database'
			)
			if strict:
				raise ValueError(message)
			else:
				LOG.warning(message)

	def _get_users_by_name(self) -> dict[str, User]:
		"""
		Retrieves users from the database and returns a dict keyed by `fm_nickname`
		(the way each user's name appears in the OmniPlan CSV).
		"""
		users: list[User] = User.find(precommit=False)
		userdict = {user.fm_nickname: user for user in users}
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
				'CSV contains {count} Qshot task id{s}'
				' that do{es} not match any entry in Qshot database'
				.format(**_plural(missing_in_qshot))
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
				"CSV contains {count} user{s} that do{es} not match any entry"
				' in Qshot database: {no_match}'.format(
					no_match = ', '.join(users_no_match),
					**_plural(users_no_match)
				)
			)
			if self.strict:
				raise ValueError('Missing users')

		return users_no_match

def _plural(objects):
	count = len(objects)
	return {
		'count': count,
		's': '' if count==1 else 's',
		'es':  'es' if count==1 else ''
	}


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
		"""Matches tasks with data entries and assigns users. ::

		   matcher.match_tasks(
		       tasks = [
			       Task('fullgass/q001.0_anim/Chris/rev', id=357413),
				   Task('fullgass/q001.0_cfx/Martin Fatnes/wtg', id=376059),
				   Task('fullgass/q001.0_comp/Johannes/wtg', id=370245),
				   Task('fullgass/q001.0_light/Markus.B/wtg', id=370246),
				],
			omni_dict = {
			    357413: OmniEntry(357413, Chris, anim, q001.0),
				370245: OmniEntry(370245, Johannes, comp, q001.0),
				370246: OmniEntry(370246, Markus, light, q001.0),
				376059: OmniEntry(376059, Martin F., cfx, q001.0)
			},
			users_by_name = {
			    'Chris': <User('chris.lampropoulos', id=1019),
				'Johannes': <User('johannes.gustafsson', id=995),
				'Markus': <User('markus.bruland', id=1146),
				'Martin F.': <User('martin.fatnes', id=1072)
			})

		Returns a list of matches, with each entry being a tuple of Qshot Task,
		corresponding OmniPlan entry and the Qshot user that is assigned to the
		task in OmniPlan: ::

		[(Task('fullgass/q001.0_anim/Chris/rev', id=357413),
		  OmniEntry(357413, Chris, anim, q001.0),
		  <User('chris.lampropoulos', id=1019)),
		(Task('fullgass/q001.0_cfx/Martin Fatnes/wtg', id=376059),
		 OmniEntry(376059, Martin F., cfx, q001.0),
		 <User('martin.fatnes', id=1072)),
		 ...
		"""
		matches = []
		no_match = []
		for t in tasks:
			omni_entry = omni_dict[t.id]
			omni_code = f"{omni_entry.code}_{omni_entry.step}"
			if omni_code != t.code:
				if omni_code=='_':
					LOG.warning(
						f"Incomplete data in WBS {omni_entry.wbs}"
						f"- assuming Qshot task {t.code} (omni user: {omni_entry.user},"
						f" start: {omni_entry.start_date.strftime('%Y-%m-%d')})"
					)
				no_match.append((t, omni_entry))
				continue
			user = user_by_name.get(omni_entry.user) if omni_entry.user else None
			matches.append((t, omni_entry, user))
		return matches, no_match

	def categorize_matches(self, matches: _MatchType) -> MatchResult:
		"""
		Puts matches into different dicts based on whether the OmniPlan and Qshot
		entries are diffferent.

		Each dict entry contains a pair of matching Qshot and omniPlan tasks - and in
		some cases a QShot user object representing the user that is assigned to the
		OmniPlan task

		Returns a `MatchResult` object with the following data:

		* `different_user` (`Task`, `OmniEntry`, `User`):
		   QShot/OmniPlan tasks with different users assigned.
		* `no_qshot_user` (`Task`, `OmniEntry`, `User`):
		   Qshot/Omni tasks where the Qshot task has no user, while the Omni task does.
		* `no_omni_user` (`Task`, `OmniEntry`, `User`):
		   Qshot/Omni tasks where the Qshot task has a user assigned, while the Omni task does not.
		* `no_user_changes`:
		   Tasks with no changes to users.
		* `all_user_changes`: All changes that need to be made (will be deprecated).
		* `different_due_date`:
		   Qshot/Omni tasks with different due dates.
		* `different_start_date`:
		   Qshot/Omni tasks with different due dates.
		* `same_user`: Tasks with the same user.
		"""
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
					result.no_omni_user.append((t, omni_entry, user))
				else:
					result.no_user_changes.append((t, omni_entry, user))

		result.all_user_changes = result.no_qshot_user[:]
		if self._sync_different_user:
			result.all_user_changes.extend(result.different_user)

		result.all_user_changes = sorted(
					result.all_user_changes, key=lambda x: x[0].code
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
			('Different User',          match_result.different_user,  'Sync' if self._sync_different_user else 'Skip', True),
			('No Omni, has Qshot User', match_result.no_omni_user,    'Skip',     True),
			('Same User',               match_result.same_user,       'Nothing',  False),
			('No Qshot User',           match_result.no_qshot_user,   'Sync',     True),
			('No Data',                 match_result.no_user_changes, 'Nothing',  True),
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


def import_omniplan_tasks(file_path, dry_run=False, interactive=True):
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

	if interactive and not dry_run:
		input('\nPress Enter to continue, or close this window...')
	changes = []

	for seq_task, omni, user in match_result.all_user_changes:
		changes += sync_task_users(seq_task, omni, user, shots_by_seq, dry_run)

	for seq_task, omni in match_result.different_start_date:
		changes += sync_dates(seq_task, omni, 'start_date', shots_by_seq, dry_run)

	for seq_task, omni in match_result.different_due_date:
		changes += sync_dates(seq_task, omni, 'due_date', shots_by_seq, dry_run)

	if not dry_run:
		Task.commit()
	return changes


INTERACTIVE = True
if __name__ == "__main__":
	parser = argparse.ArgumentParser()
	parser.add_argument(
		'filepath', default='omniplan.csv', help='Path to CSV file'
	)
	parser.add_argument(
		'-interactive', action='store_true',
		help='Ask for confirmation before saving to database'
	)
	parser.add_argument(
		'-dry_run', action='store_true',
		help='Run sync without saving any changes'
	)
	#parser.add_argument(
	#	'-strict', action='store_true',
	#	help='Die immediately on any errors, instead of importing those tasks that dont have errors')
	parser.add_argument(
		'-testdb', action='store_true',
		help='Use test database')
	args = parser.parse_args()
	if args.dry_run:
		print('Test run - no changes will be saved!')
	if args.interactive:
		try:
			changes = import_omniplan_tasks(
				args.filepath, dry_run=args.dry_run, interactive=args.interactive
			)
		except Exception as err:
			import traceback
			print(traceback.format_exc())
			qshot.report_exception(print_=False)
			input('\nMiserable failure :-(')
			sys.exit(666)
	else:
		changes = import_omniplan_tasks(
			args.filepath, dry_run=args.dry_run, interactive=args.interactive
		)

	from qshot.programs.omniplan.save_changelogs import ChangesLogger
	changelogs = ChangesLogger(changes, args.filepath)
	changelogs.save_all()

	if args.interactive or 1:
		print(f"Saved logs to {changelogs.folder}.")
		if input(
			'Press F, then Enter, to open log folder. Press Enter to exit...\n'
			).lower() =='f':
			changelogs.summary_file.selectfile()
