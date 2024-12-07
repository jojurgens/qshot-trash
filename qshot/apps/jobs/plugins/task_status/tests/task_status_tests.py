

import unittest
import datetime as dt
import json
from unittest.mock import patch, MagicMock

from qshot.apps.jobs.plugins.task_status.task_status import (
	TaskChanges, ChangedTask, ChangeEntry, _DATE_FORMAT
)

class TestTaskChanges(unittest.TestCase):
	def setUp(self):
		# Mock Task, Shot, Asset
		patcher_task = patch('qshot.apps.jobs.plugins.task_status.task_status.Task')
		patcher_shot = patch('qshot.apps.jobs.plugins.task_status.task_status.Shot')
		patcher_asset = patch('qshot.apps.jobs.plugins.task_status.task_status.Asset')

		self.mock_task = patcher_task.start()
		self.mock_shot = patcher_shot.start()
		self.mock_asset = patcher_asset.start()

		self.addCleanup(patcher_task.stop)
		self.addCleanup(patcher_shot.stop)
		self.addCleanup(patcher_asset.stop)

		# Set up Task.query.all() to return sample data
		self.sample_task_query_result = [
			MagicMock(
				_mapping={
					'task_id': 101,
					'task_code': 'TASK-101',
					'task_step': 'Modeling',
					'task_status': 'In Progress',
					'task_usernames': 'user1',
					'projectname': 'Project1',
					'project_id': 201,
					'shot_id': 401,
					'shot_code': 'SHOT-01',
					'sequence_code': 'SEQ-01',
					'sequence_id': 301,
					'asset_id': None,
					'asset_code': None,
					'asset_type': None
				}
			),
			MagicMock(
				_mapping={
					'task_id': 102,
					'task_code': 'TASK-102',
					'task_step': 'Texturing',
					'task_status': 'Completed',
					'task_usernames': 'user2',
					'projectname': 'Project1',
					'project_id': 201,
					'shot_id': None,
					'shot_code': None,
					'sequence_code': None,
					'sequence_id': None,
					'asset_id': 501,
					'asset_code': 'ASSET-01',
					'asset_type': 'Prop'
				}
			)
		]

		self.mock_task.query.return_value.outerjoin.return_value.outerjoin.return_value.where.return_value.order_by.return_value.all.return_value = self.sample_task_query_result

		# Create sample qshot_job_rows data
		self.sample_qshot_job_rows = [
			{
				'id': 1,
				'payload': json.dumps({
					'task': 101,
					'changed_by': {'name': 'user1'},
					'previous_status': 'foo',
					'new_status': 'bar',
					'some_other_data': 'value1',
					'previous_change': dt.datetime(1940, 4, 9, 1, 0).strftime(_DATE_FORMAT),
				}),
				'code': 'TASK_CHANGE',
				'created_at': dt.datetime(2023, 10, 1, 12, 0)
			},
			{
				'id': 2,
				'payload': json.dumps({
					'task': 102,
					'changed_by': {'name': 'user2'},
					'previous_status': 'bar',
					'new_status': 'bar',
					'some_other_data': 'value1',
					'previous_change': dt.datetime(1945, 5, 8, 0).strftime(_DATE_FORMAT),
					'some_other_data': 'value2'
				}),
				'code': 'TASK_CHANGE',
				'created_at': dt.datetime(2023, 10, 1, 13, 0)
			}
		]
	def _make_payload(self, **kwargs):
		load = {
			'task': 101,
			'changed_by': {'name': 'user1'},
			'previous_status': 'foo',
			'new_status': 'bar',
			'some_other_data': 'value1',
			'previous_change': dt.datetime(1940, 4, 9, 1, 0).strftime(_DATE_FORMAT),
		}
		load.update(kwargs)
		return json.dumps(load)

	def test_init_with_qshot_job_rows(self):
		"""Test initialization with qshot_job_rows."""
		task = TaskChanges(self.sample_qshot_job_rows)
		self.assertEqual(len(task.changed_tasks), 2)
		self.assertEqual(len(task.all_changes), 2)

	def test_filter_tasks(self):
		"""Test filtering tasks based on attributes."""
		task = TaskChanges(self.sample_qshot_job_rows)
		filtered = task.filter_tasks(task_status='Completed')
		self.assertEqual(len(filtered.changed_tasks), 1)
		self.assertEqual(filtered.changed_tasks[0].task_id, 102)

	def test_filter_changes(self):
		"""Test filtering changes based on attributes."""
		task = TaskChanges(self.sample_qshot_job_rows)
		filtered_changes = task.filter_changes(changed_by='user1')
		self.assertEqual(len(filtered_changes), 1)
		self.assertEqual(filtered_changes[0].changed_by, 'user1')

	def test_to_dict(self):
		"""Test converting tasks to a dictionary."""
		task = TaskChanges(self.sample_qshot_job_rows)
		dict_data = task.to_dict(['task_id'])
		self.assertEqual(len(dict_data), 2)
		self.assertIn((101,), dict_data)
		self.assertIn((102,), dict_data)

	def test_group_tasks(self):
		"""Test grouping tasks based on attributes."""
		task = TaskChanges(self.sample_qshot_job_rows)
		grouped = task.group_tasks(['project_id'])
		self.assertEqual(len(grouped), 1)
		self.assertIn((201,), grouped)
		self.assertEqual(len(grouped[(201,)].changed_tasks), 2)

	def test_group_changes(self):
		"""Test grouping changes based on attributes."""
		task = TaskChanges(self.sample_qshot_job_rows)
		grouped = task.group_changes(['changed_by'])
		self.assertEqual(len(grouped), 2)
		self.assertIn(('user1',), grouped)
		self.assertIn(('user2',), grouped)

	def test_invalid_payload_json(self):
		"""Test handling of invalid JSON payload."""
		invalid_qshot_job_rows = [
			{
				'id': 3,
				'payload': 'invalid json',
				'code': 'TASK_CHANGE',
				'created_at': dt.datetime(2023, 10, 1, 14, 0)
			}
		]
		with self.assertRaises(json.decoder.JSONDecodeError):
			TaskChanges(invalid_qshot_job_rows)

	def test_missing_changed_by(self):
		"""Test handling of missing 'changed_by' in payload."""
		qshot_job_rows_missing_changed_by = [
			{
				'id': 4,
				'payload': json.dumps({
					'task': 103,
					'previous_status': 'foo',
					'new_status': 'bar',
					'previous_change': dt.datetime(1975, 1, 3, 0).strftime(_DATE_FORMAT),
				}),
				'code': 'TASK_CHANGE',
				'created_at': dt.datetime(2023, 10, 1, 15, 0)
			}
		]
		self.mock_task.query.return_value.outerjoin.return_value.outerjoin.return_value.where.return_value.order_by.return_value.all.return_value = [
			MagicMock(
				_mapping={
					'task_id': 103,
					'task_code': 'TASK-103',
					'task_step': 'Rigging',
					'task_status': 'Not Started',
					'task_usernames': '',
					'projectname': 'Project2',
					'project_id': 202,
					'shot_id': 402,
					'shot_code': 'SHOT-02',
					'sequence_code': 'SEQ-02',
					'sequence_id': 302,
					'asset_id': None,
					'asset_code': None,
					'asset_type': None
				}
			)
		]
		task = TaskChanges(qshot_job_rows_missing_changed_by)
		self.assertEqual(len(task.changed_tasks), 1)
		change_entry = task.changed_tasks[0].change_entries[0]
		self.assertEqual(change_entry.changed_by, 'unknown')

	def test_unhandled_keys_in_data(self):
		"""Test that unhandled keys in data raise an exception."""
		data_with_extra_key = {
			'task_id': 104,
			'task_code': 'TASK-104',
			'task_status': 'In Progress',
			'task_step': 'Animation',
			'task_usernames': 'user3',
			'project_id': 202,
			'projectname': 'Project2',
			'sequence_id': None,
			'sequence_code': None,
			'shot_id': None,
			'shot_code': None,
			'asset_id': 502,
			'asset_code': 'ASSET-02',
			'asset_type': 'Character',
			'extra_key': 'extra_value',
			'change_entries': [
				{
					'change_id': 5,
					'changed': dt.datetime(2023, 10, 1, 16, 0),
					'changed_by': 'user3',
					'code': 'TASK_CHANGE',
					'new_status': 'In Progress',
					'previous_change': None,
					'previous_status': 'Not Started',
					'task': 104
				}
			]
		}
		with self.assertRaises(ArithmeticError):
			ChangedTask(data_with_extra_key)

	def test_changed_task_repr(self):
		"""Test the __repr__ method of ChangedTask."""
		task = TaskChanges(self.sample_qshot_job_rows)
		first_task = task.changed_tasks[0]
		repr_str = repr(first_task)
		self.assertIn('<ChangedTask', repr_str)

	def test_change_entry_repr(self):
		"""Test the __repr__ method of ChangeEntry."""
		task = TaskChanges(self.sample_qshot_job_rows)
		first_change_entry = task.all_changes[0]
		repr_str = repr(first_change_entry)
		self.assertIn('<ChangeEntry', repr_str)

class TestChangedTask(unittest.TestCase):
	def setUp(self):
		self.sample_data = {
			'task_id': 101,
			'task_code': 'TASK-101',
			'task_status': 'In Progress',
			'task_step': 'Modeling',
			'task_usernames': 'user1',
			'project_id': 201,
			'projectname': 'Project1',
			'sequence_id': 301,
			'sequence_code': 'SEQ-01',
			'shot_id': 401,
			'shot_code': 'SHOT-01',
			'asset_id': None,
			'asset_code': None,
			'asset_type': None,
			'change_entries': [
				{
					'change_id': 1,
					'changed': dt.datetime(2023, 10, 1, 12, 0),
					'changed_by': 'user1',
					'code': 'TASK_CHANGE',
					'new_status': 'In Progress',
					'previous_change': None,
					'previous_status': 'Not Started',
					'task': 101
				}
			]
		}
		self.changed_task = ChangedTask(self.sample_data)

	def test_init(self):
		"""Test initialization of ChangedTask."""
		self.assertEqual(self.changed_task.task_id, 101)
		self.assertEqual(self.changed_task.task_code, 'TASK-101')
		self.assertEqual(self.changed_task.task_status, 'In Progress')

	def test_text(self):
		"""Test the text method of ChangedTask."""
		text = self.changed_task.text()
		self.assertIn('Project1', text)

class TestChangeEntry(unittest.TestCase):
	def setUp(self):
		self.parent_task = MagicMock()
		self.parent_task.task_code = 'TASK-101'
		self.sample_data = {
			'change_id': 1,
			'changed': dt.datetime(2023, 10, 1, 12, 0),
			'changed_by': 'user1',
			'code': 'TASK_CHANGE',
			'new_status': 'In Progress',
			'previous_change': None,
			'previous_status': 'Not Started',
			'task': 101,
			'parent': self.parent_task
		}
		self.change_entry = ChangeEntry(**self.sample_data)

	def test_init(self):
		"""Test initialization of ChangeEntry."""
		self.assertEqual(self.change_entry.change_id, 1)
		self.assertEqual(self.change_entry.changed_by, 'user1')

	def test_repr(self):
		"""Test the __repr__ method of ChangeEntry."""
		repr_str = repr(self.change_entry)
		self.assertIn('<ChangeEntry', repr_str)
