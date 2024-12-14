from __future__ import annotations

"""
COMPLETELY IGNORE commented out code
I repeat IGNORE commented out code, it WILL be removed
Unit tests and docs exist in separate files
"""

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
import qshot.sql.events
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
qshot.sql.events.NO_EVENTS2 = True

ERROR_HANDLING = 'warn'
LOG_DIR = 'S:\Schedule\qshot\omniplan_imports'



class ChangesLogger:
	def __init__(self, changes: list, input_file: str):
		self.changes = changes
		self.input_file = input_file
		self.timestamp = dt.datetime.now().strftime("%Y-%m-%d__%H.%M.%S")
		self.folder = Qpath(LOG_DIR, self.timestamp)
		self.folder.mkdir()
		self.processed_tasks = {}
		self.pretty_table = Qpath('')
		self.summary_file = Qpath('')
		self.changes_file = Qpath('')
		self.dest_csv = Qpath('')

	def copy_input_file(self):
		"""Copy the input CSV file to the log folder."""
		input_path = Qpath(self.input_file)
		if input_path.exists():
			self.dest_csv = self.folder / input_path.name
			input_path.copy(self.dest_csv)
			LOG.debug(f"Copied input file to {self.dest_csv}")
		else:
			LOG.warning(f"Input file {self.input_file} does not exist.")

	def serialize_json(self, obj):
		"""Serialize objects for JSON dumping."""
		if isinstance(obj, dt.datetime):
			return obj.strftime('%Y-%m-%d')
		return obj

	def save_changes_json(self):
		"""Save the changes list as a JSON file in the log folder."""
		self.changes_file = self.folder / "changes.json"
		with open(self.changes_file, "w", encoding="utf-8") as f:
			json.dump(self.changes, f, indent=4, default=self.serialize_json)
		LOG.debug(f"Saved changes JSON to {self.changes_file}")

	def process_changes(self):
		"""Process changes to merge by task_id."""
		for change in self.changes:
			task_id = change.get('task_id')
			task_code = change.get('task_code', 'N/A')

			if not task_id:
				LOG.warning("Change entry missing 'task_id'; skipping.")
				continue

			if task_id not in self.processed_tasks:
				self.processed_tasks[task_id] = {
					'task_code': task_code,
					'old_user': '', 'new_user': '',
					'old_date': '', 'new_date': ''
				}

			column = change.get('column')
			if column == 'users':
				old = change.get('old_user', '')
				new = change.get('new_user', '')
				if old != new:
					self.processed_tasks[task_id]['old_user'] = old
					self.processed_tasks[task_id]['new_user'] = new
				else:
					self.processed_tasks[task_id]['old_user'] = ''
					self.processed_tasks[task_id]['new_user'] = ''
			elif column == 'start_date':
				old_date = change.get('old_value')
				new_date = change.get('new_value')
				if old_date != new_date:
					self.processed_tasks[task_id]['old_date'] = old_date.strftime('%Y-%m-%d') if old_date else ''
					self.processed_tasks[task_id]['new_date'] = new_date.strftime('%Y-%m-%d') if new_date else ''
				else:
					self.processed_tasks[task_id]['old_date'] = ''
					self.processed_tasks[task_id]['new_date'] = ''

		# Remove tasks that have no relevant changes (i.e., only 'due_date' was changed)
		tasks_before = len(self.processed_tasks)
		self.processed_tasks = {
			task_id: task for task_id, task in self.processed_tasks.items()
			if any([task['old_user'], task['new_user'], task['old_date'], task['new_date']])
		}
		tasks_removed = tasks_before - len(self.processed_tasks)
		if tasks_removed > 0:
			LOG.debug(f"Removed {tasks_removed} tasks with no relevant changes.")

	def build_pretty_table(self):
		"""Build a PrettyTable from the processed tasks."""
		if not self.processed_tasks:
			LOG.debug("No relevant changes to report in PrettyTable.")
			return

		self.pretty_table = PrettyTable()
		self.pretty_table.field_names = ["Task Code", "Old User", "New User", "Old Date", "New Date"]
		self.pretty_table.align = "l"  # Align all columns to the left

		for task in sorted(self.processed_tasks.values(), key=lambda t: t['task_code']):
			self.pretty_table.add_row([
				task['task_code'],
				task['old_user'] or '',
				task['new_user'] or '',
				task['old_date'] or '',
				task['new_date'] or ''
			])

		LOG.debug("Built PrettyTable with processed tasks.")

	def save_pretty_table(self):
		"""Save the PrettyTable summary to a text file."""
		if not self.pretty_table:
			LOG.debug("PrettyTable is not built; skipping summary file.")
			return

		header = (
			f"Saved with Qshot {qshot.__version__}\n"
			f"{dt.datetime.now().strftime('%B %d, %Y %H:%M:%S')}\n"
			f"User: {qshot.LoggedInUser.name}\n\n"
		)

		self.summary_file = self.folder / "changes_summary.txt"
		with open(self.summary_file, "w", encoding="utf-8") as f:
			f.write(header)
			f.write(str(self.pretty_table))
		LOG.debug(f"Saved PrettyTable summary to {self.summary_file}")

	def save_all(self):
		"""Execute all steps to save the changes log."""
		LOG.debug("Starting to save changes log.")
		self.copy_input_file()
		self.save_changes_json()
		self.process_changes()
		self.build_pretty_table()
		self.save_pretty_table()
		LOG.debug(f"Saved CSV and restore data to {self.folder}")
		return self.folder