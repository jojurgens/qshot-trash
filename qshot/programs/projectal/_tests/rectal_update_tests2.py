import os
import datetime as dt
import unittest
from unittest.mock import MagicMock, patch

from qshot.programs.projectal.update_tasks2 import (
    TaskSyncer, DateEntry, StartDate, CloseDate, DurationEntry, HOURS_PER_DAY
)
import qshot.programs.projectal.update_tasks2 as update_tasks2


class DictObject:
    def __init__(self, **entries):
        self.__dict__.update(entries)

    def __getitem__(self, key):
        return self.__dict__.get(key, None)

    def __setitem__(self, key, value):
        self.__dict__[key] = value

    def get(self, key, default=None):
        return self.__dict__.get(key, default)

    def save(self):
        pass  # Placeholder for the save method


class TestTaskSyncer(unittest.TestCase):

    def setUp(self):
        self.syncer = TaskSyncer('test_project')
        self.po_task_template = DictObject(
            uuId='test-po-task-uuid',
            name='Test Task',
            startTime=0,
            closeTime=0,
            staffList=[],
            description=''
        )

    @patch('qshot.programs.projectal.update_tasks2.PoTask.query')
    def test_fetch_po_task_found(self, mock_query):
        po_task = self.po_task_template
        mock_query.return_value = [po_task]
        result = self.syncer.fetch_po_task('test-po-task-uuid')
        self.assertEqual(result, po_task)

    @patch('qshot.programs.projectal.update_tasks2.PoTask.query')
    def test_fetch_po_task_not_found(self, mock_query):
        mock_query.return_value = []
        with patch('builtins.print') as mock_print:
            result = self.syncer.fetch_po_task('non-existent-uuid')
            self.assertIsNone(result)
            mock_print.assert_called_with('Projectal task not found for uuId non-existent-uuid')

    @patch('qshot.programs.projectal.update_tasks2.PoTask.query')
    def test_fetch_po_task_exception(self, mock_query):
        mock_query.side_effect = Exception('Database error')
        with patch('builtins.print') as mock_print:
            result = self.syncer.fetch_po_task('error-uuid')
            self.assertIsNone(result)
            mock_print.assert_called_with('Error fetching Projectal task with uuId error-uuid: Database error')

    @patch('qshot.programs.projectal.update_tasks2.get_qshot_data')
    def test_fetch_qshot_data(self, mock_get_qshot_data):
        mock_get_qshot_data.return_value = [{'tasks': []}]
        result = self.syncer.fetch_qshot_data()
        self.assertEqual(result, [{'tasks': []}])

    @patch('qshot.programs.projectal.update_tasks2.TaskSyncer.fetch_qshot_data')
    @patch('qshot.programs.projectal.update_tasks2.TaskSyncer.sync_task')
    def test_sync_tasks(self, mock_sync_task, mock_fetch_qshot_data):
        mock_fetch_qshot_data.return_value = [
            {'tasks': [{'code': 'task1'}, {'code': 'task2'}]},
            {'tasks': [{'code': 'task3'}]}
        ]
        self.syncer.sync_tasks()
        self.assertEqual(mock_sync_task.call_count, 3)

    @patch('qshot.programs.projectal.update_tasks2.TaskSyncer.fetch_po_task')
    @patch('qshot.programs.projectal.update_tasks2.bid_to_date.get_schedule')
    def test_sync_task_updates_dates(self, mock_get_schedule, mock_fetch_po_task):
        qs_task = {
            'pj': 'test-po-task-uuid',
            'start_date': dt.datetime(2024, 10, 1),
            'bid_days': 3,
            'code': 'test_code',
            'users': []
        }
        po_task = self.po_task_template
        po_task.save = MagicMock()
        mock_fetch_po_task.return_value = po_task
        mock_get_schedule.return_value = dt.datetime(2024, 10, 3, 9, 0)

        self.syncer.sync_task(qs_task, update_dates=True)

        expected_startTime = int(dt.datetime(2024, 10, 1, 9, 0, tzinfo=dt.timezone.utc).timestamp() * 1000)
        expected_closeTime = int(dt.datetime(2024, 10, 3, 9, 0, tzinfo=dt.timezone.utc).timestamp() * 1000)
        self.assertEqual(po_task['startTime'], expected_startTime)
        self.assertEqual(po_task['closeTime'], expected_closeTime)
        po_task.save.assert_called_once()

    @patch('qshot.programs.projectal.update_tasks2.TaskSyncer.fetch_po_task')
    def test_sync_task_no_qs_task(self, mock_fetch_po_task):
        self.syncer.sync_task(None)
        self.assertIn('No Qshot task', self.syncer.WARNINGS)

    @patch('qshot.programs.projectal.update_tasks2.TaskSyncer.fetch_po_task')
    def test_sync_task_missing_pj(self, mock_fetch_po_task):
        qs_task = {'code': 'test_code'}
        self.syncer.sync_task(qs_task)
        self.assertIn('`pj` (projectal uuID) not set on Qshot task', self.syncer.WARNINGS)

    @patch('qshot.programs.projectal.update_tasks2.TaskSyncer.fetch_po_task')
    def test_sync_task_no_po_task_found(self, mock_fetch_po_task):
        qs_task = {'pj': 'test-po-task-uuid', 'code': 'test_code'}
        mock_fetch_po_task.return_value = None
        with patch('builtins.print') as mock_print:
            self.syncer.sync_task(qs_task)
            self.assertIn(
                f"No task found with uuId {qs_task['pj']}, for Qshot task {qs_task}",
                self.syncer.ERRORS
            )
            mock_print.assert_called_with(self.syncer.ERRORS[-1])

    @patch('qshot.programs.projectal.update_tasks2.TaskSyncer.fetch_po_task')
    def test_sync_task_update_staff_missing_pj(self, mock_fetch_po_task):
        qs_task = {
            'pj': 'test-po-task-uuid',
            'code': 'test_code',
            'users': [
                {'id': 1, 'pj': None, 'fm_nickname': 'user1'}
            ]
        }
        po_task = self.po_task_template
        po_task.save = MagicMock()
        mock_fetch_po_task.return_value = po_task

        with patch('builtins.print') as mock_print:
            self.syncer.sync_task(qs_task, update_staff=True)
            self.assertIn('Missing pj on user 1 user1', self.syncer.ERRORS)
            mock_print.assert_called_with(self.syncer.ERRORS[-1])
            po_task.save.assert_not_called()

    @patch('qshot.programs.projectal.update_tasks2.TaskSyncer.fetch_po_task')
    def test_sync_task_update_staff(self, mock_fetch_po_task):
        qs_task = {
            'pj': 'test-po-task-uuid',
            'code': 'test_code',
            'users': [
                {'id': 1, 'pj': 'user-uuid-1', 'fm_nickname': 'user1'},
                {'id': 2, 'pj': 'user-uuid-2', 'fm_nickname': 'user2'},
            ]
        }
        po_task = self.po_task_template
        po_task['staffList'] = [
            {'uuId': 'user-uuid-1', 'name': 'User One', 'resourceLink': {'utilization': 0, 'duration': 0}}
        ]
        po_task.save = MagicMock()
        mock_fetch_po_task.return_value = po_task

        self.syncer.sync_task(qs_task, update_staff=True)

        expected_staffList = [
            {
                'uuId': 'user-uuid-1',
                'name': 'user1',
                'resourceLink': {'utilization': 0, 'duration': 0}
            },
            {
                'uuId': 'user-uuid-2',
                'name': 'user2',
                'resourceLink': {'utilization': 0, 'duration': 0}
            }
        ]
        self.assertEqual(po_task['staffList'], expected_staffList)
        po_task.save.assert_called_once()

    @patch('qshot.programs.projectal.update_tasks2.TaskSyncer.fetch_po_task')
    def test_sync_task_save_exception(self, mock_fetch_po_task):
        qs_task = {
            'pj': 'test-po-task-uuid',
            'code': 'test_code',
            'start_date': dt.datetime(2024, 10, 1),
            'bid_days': 3,
            'users': []
        }
        po_task = self.po_task_template
        po_task.save = MagicMock(side_effect=Exception('Save failed'))
        mock_fetch_po_task.return_value = po_task

        with patch('builtins.print') as mock_print:
            self.syncer.sync_task(qs_task, update_dates=True)
            self.assertIn(
                'Error saving Projectal task Test Task (test-po-task-uuid): Save failed',
                self.syncer.ERRORS
            )
            mock_print.assert_called_with(self.syncer.ERRORS[-1])

    def test_start_date_entry(self):
        qshot_date = dt.datetime(2024, 10, 1, 9, 0)
        po_timestamp = int(dt.datetime(2024, 9, 30, 9, 0).timestamp() * 1000)
        start_date = StartDate(qshot_date, po_timestamp)
        self.assertFalse(start_date.equal)

    def test_close_date_entry(self):
        qshot_date = dt.datetime(2024, 10, 3, 9, 0)
        qshot_date_utc = dt.datetime(
            2024, 10, 3, 9, 0, tzinfo=dt.timezone.utc
        )  # Set timezone explicitly
        po_timestamp = int(qshot_date_utc.timestamp() * 1000)
        close_date = CloseDate(qshot_date, po_timestamp)
        self.assertTrue(close_date.equal)

    def test_duration_entry(self):
        duration = DurationEntry(3, HOURS_PER_DAY)
        self.assertEqual(duration.duration_minutes, int(3 * HOURS_PER_DAY * 60))
        self.assertEqual(duration.duration_seconds, duration.duration_minutes * 60)

    def test_date_entry_format_date(self):
        qshot_date = dt.datetime(2024, 10, 1, 9, 0)
        po_timestamp = int(qshot_date.timestamp() * 1000)
        date_entry = DateEntry(qshot_date, po_timestamp)
        self.assertEqual(date_entry.format_date('qs_date'), 'Oct 01 09:00')
        self.assertEqual(date_entry.format_date('qs_date', hours=False), 'Oct 01')

    def test_date_entry_repr(self):
        qshot_date = dt.datetime(2024, 10, 1, 9, 0)
        po_timestamp = int(qshot_date.timestamp() * 1000)
        date_entry = DateEntry(qshot_date, po_timestamp)

        date_repr = repr(date_entry)
        self.assertIn('<DateEntry eq: False', date_repr)
        self.assertIn(f'qs: {qshot_date}', date_repr)
        self.assertIn(f'{po_timestamp}', date_repr)


if __name__ == '__main__':
    unittest.main()
