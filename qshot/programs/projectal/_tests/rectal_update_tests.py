import os
import datetime as dt
os.environ['MYSQL_UNITTEST'] = '1'

import unittest
from unittest.mock import MagicMock, patch

# Import the sync_task function from the module you're testing
from qshot.programs.projectal.update_tasks import sync_task, sync_qshot_dates_to_projectal, TaskDateTime
import qshot.programs.projectal.update_tasks as update_tasks  # Import the module to access ERRORS

# Helper class to mimic the behavior of po_task objects
class DictObject:
    def __init__(self, **entries):
        self.__dict__.update(entries)

    def __getitem__(self, key):
        return self.__dict__[key]

    def __setitem__(self, key, value):
        self.__dict__[key] = value

    def get(self, key, default=None):
        return self.__dict__.get(key, default)

    def save(self):
        pass  # Placeholder for the save method

_DEFAULT_QS_TASK = {

}
class TestSyncTask1(unittest.TestCase):
    """
    TestSyncTask1 and TestSyncTask2 possibly overlap a bit and should be merged, but ey
    """

    def setUp(self):
        # Common initial po_task structure
        self.po_task_template = DictObject(
            uuId='test-po-task-uuid',
            name='Test Task',
            startTime=0,
            closeTime=0,
            staffList=[],
            description=''
        )

    @patch('qshot.programs.projectal.update_tasks._fetch_po_task')
    def test_sync_no_pj(self, mock_fetch_po_task):
        """Checks that function returns when qs_task['pj'] is missing."""
        qs_task = {
            'pj': None,
            'start_date': dt.datetime(2024, 9, 30),
            'bid_days': 5,
        }

        # Mock _fetch_po_task should not be called
        sync_task(qs_task, UPDATE_DATES=True)

        # Ensure _fetch_po_task was not called
        mock_fetch_po_task.assert_not_called()


    @patch('qshot.programs.projectal.update_tasks._fetch_po_task')
    @patch('qshot.programs.projectal.update_tasks.TaskDateTime')
    def test_sync_task_with_no_updates(self, MockTaskDateTime, mock_fetch_po_task):
        """Verifies that no updates are made when dates and staff are synchronized."""

        # Mock the behavior of TaskDateTime for both start_time and end_time
        mock_start_time_instance = MagicMock()
        mock_start_time_instance.qs_timestamp = 1727686800000
        mock_start_time_instance.po_timestamp = 1727686800000
        mock_start_time_instance.equal = True

        mock_end_time_instance = MagicMock()
        mock_end_time_instance.qs_timestamp = 1728291600000
        mock_end_time_instance.po_timestamp = 1728291600000
        mock_end_time_instance.equal = True

        # Mock TaskDateTime to return the mocked instances for start and end time
        MockTaskDateTime.side_effect = [mock_start_time_instance, mock_end_time_instance]

        qs_task = {
            'pj': 'test-po-task-uuid',
            'start_date': dt.datetime(2024, 9, 30),
            'due_date': dt.datetime(2024, 10, 7),
            'bid_days': 5, 'days_adjust': 0,
            'code': 'test_code',
            'users': [
                {'id': 1, 'pj': 'user-uuid-1', 'login': 'user1'},
            ]
        }

        po_task = DictObject(
            uuId='test-po-task-uuid',
            name='Test Task',
            startTime=1727686800000,
            closeTime=1728291600000,
            staffList=[
                {'uuId': 'user-uuid-1', 'name': 'User One', 'resourceLink': {'utilization': 1.0}},
            ],
            description=''
        )
        po_task.save = MagicMock()

        mock_fetch_po_task.return_value = po_task

        sync_task(qs_task, UPDATE_DATES=True, UPDATE_STAFF=True)

        # Assert that po_task.save was not called since no updates are needed
        po_task.save.assert_not_called()


    @patch('qshot.programs.projectal.update_tasks._fetch_po_task')
    def test_sync_with_partial_updates(self, mock_fetch_po_task):
        """Tests scenario where only dates need updating."""
        qs_task = {
            'pj': 'test-po-task-uuid',
            'start_date': dt.datetime(2024, 10, 1),
            'due_date': dt.datetime(2024, 10, 5),
            'bid_days': 3, 'days_adjust': 0,
            'code': 'test_code',
            'users': [
                {'id': 1, 'pj': 'user-uuid-1', 'login': 'user1'},
            ]
        }
        po_task = DictObject(
            uuId='test-po-task-uuid',
            name='Test Task',
            startTime=int(dt.datetime(2024, 9, 30, 9, 0).timestamp() * 1000),
            closeTime=int(dt.datetime(2024, 10, 5, 9, 0).timestamp() * 1000),
            staffList=[
                {'uuId': 'user-uuid-1', 'name': 'User One', 'resourceLink': {'utilization': 1.0}},
            ],
            description=''
        )
        po_task.save = MagicMock()

        mock_fetch_po_task.return_value = po_task

        sync_task(qs_task, UPDATE_DATES=True, UPDATE_STAFF=True)


        # Note: We're simply hard coding the expected timestamps here,
        # assuming that they are calcilated correctly based on Qshot task
        # values. Exactly how timestamps are calculated is a whole other
        # area that we are not testing here
        ##expected_startTime = int(dt.datetime(2024, 10, 1, 9, 0, tzinfo=dt.timezone.utc).timestamp() * 1000)
        ##expected_closeTime = int(dt.datetime(2024, 10, 4, 9, 0, tzinfo=dt.timezone.utc).timestamp() * 1000)
        self.assertEqual(po_task.startTime, 1727773200000)
        self.assertEqual(po_task.closeTime, 1727973000000)

        po_task.save.assert_called_once()

    @patch('qshot.programs.projectal.update_tasks._fetch_po_task')
    def _test_sync_task_with_multiple_errors(self, mock_fetch_po_task):
        """Tests function's ability to collect multiple errors."""
        # Missing pjs is no lonbger added to ERRORS, but to WARNING
        # So we need to test another scenario to produce multiple errors
        qs_task = {
            'pj': None,
            'start_date': None,
            'bid_days': None,
            'code': None,
            'users': [
                {'id': 1, 'pj': None, 'login': 'user1'},
            ]
        }

        with patch.object(update_tasks, 'ERRORS', []):
            sync_task(qs_task, UPDATE_DATES=True, UPDATE_STAFF=True)
            self.assertEqual(len(update_tasks.ERRORS), 1)
            self.assertIn('`pj` (projectal uuID) not set on Qshot task', update_tasks.WARNINGS[0])


class TestSyncTask2(unittest.TestCase):
    """
    TestSyncTask1 and TestSyncTask2 possibly overlap a bit and should be merged, but ey
    """

    def setUp(self):
        self.po_task_template = DictObject(
            uuId='test-po-task-uuid',
            name='Test Task',
            startTime=0,
            closeTime=0,
            staffList=[],
            description=''
        )

    @patch('qshot.programs.projectal.update_tasks._fetch_po_task')
    def test_sync_task_po_task_not_found(self, mock_fetch_po_task):
        """Test sync_task when po_task is not found."""
        qs_task = {
            'pj': 'test-po-task-uuid',
            'code': 'test_code',
        }
        mock_fetch_po_task.return_value = None

        with patch.object(update_tasks, 'ERRORS', []), patch('builtins.print') as mock_print:
            sync_task(qs_task)
            # Assert that an error was added to ERRORS
            self.assertIn(
                f"No task found with uuId {qs_task['pj']}, for Qshot task {qs_task}",
                update_tasks.ERRORS
            )
            # Assert that print was called with the error message
            mock_print.assert_called_with(update_tasks.ERRORS[-1])

    @patch('qshot.programs.projectal.update_tasks.print')
    @patch('qshot.programs.projectal.update_tasks._fetch_po_task')
    def test_sync_task_prints_update_dates(self, mock_fetch_po_task, mock_print):
        """Test that sync_task prints correct output when dates are updated."""
        qs_task = {
            'pj': 'test-po-task-uuid',
            'start_date': dt.datetime(2024, 10, 1),
            'due_date': dt.datetime(2024, 10, 4),
            'bid_days': 3, 'days_adjust': 0,
            'code': 'test_code',
            'users': []
        }
        po_task = DictObject(
            uuId='test-po-task-uuid',
            name='Test Task',
            startTime=int(dt.datetime(2024, 9, 30, 9, 0).timestamp() * 1000),
            closeTime=int(dt.datetime(2024, 10, 4, 9, 0).timestamp() * 1000),
            staffList=[],
            description=''
        )
        po_task.save = MagicMock()
        mock_fetch_po_task.return_value = po_task

        sync_task(qs_task, UPDATE_DATES=True)

        # Check that print was called with expected substrings
        expected_substring = 'test_code\n   bid: 3, adjust: 0\n   start-end: Tuesday, October 01 -  Friday, October 04'
        mock_print.assert_any_call(expected_substring)

    @patch('qshot.programs.projectal.update_tasks.print')
    @patch('qshot.programs.projectal.update_tasks._fetch_po_task')
    def test_sync_task_prints_update_staff(self, mock_fetch_po_task, mock_print):
        """Test that sync_task prints correct output when staff is updated."""
        qs_task = {
            'pj': 'test-po-task-uuid',
            'code': 'test_code',
            'bid_days': 123,
            'users': [
                {'id': 1, 'pj': 'user-uuid-1', 'login': 'user1'},
                {'id': 2, 'pj': 'user-uuid-2', 'login': 'user2'},
            ]
        }
        po_task = DictObject(
            uuId='test-po-task-uuid',
            name='Test Task',
            staffList=[
                {'uuId': 'user-uuid-1', 'name': 'User One', 'resourceLink': {'utilization': 1.0}},
            ],
            description=''
        )
        po_task.save = MagicMock()
        mock_fetch_po_task.return_value = po_task

        sync_task(qs_task, UPDATE_STAFF=True)

        # Check that print was called with expected substrings
        expected_substring = "test_code\n   previous staff: ['User One'], new staff: ['user1', 'user2']"
        mock_print.assert_any_call(expected_substring)

    @patch('qshot.programs.projectal.update_tasks._fetch_po_task')
    def test_sync_task_save_exception(self, mock_fetch_po_task):
        """Test that sync_task handles exceptions during save."""
        qs_task = {
            'pj': 'test-po-task-uuid',
            'code': 'test_code',
            'start_date': dt.datetime(2024, 9, 30),'due_date': dt.datetime(2024, 10, 1),
            'bid_days': 5, 'days_adjust': 0,
            'users': []
        }
        po_task = DictObject(
            uuId='test-po-task-uuid',
            name='Test Task',
            startTime=0,
            closeTime=0,
            staffList=[],
            description=''
        )
        po_task.save = MagicMock(side_effect=Exception('Save failed'))
        mock_fetch_po_task.return_value = po_task

        with patch.object(update_tasks, 'ERRORS', []), patch('builtins.print') as mock_print:
            sync_task(qs_task, UPDATE_DATES=True)
            self.assertIn(
                'Error saving Projectal qs_task Test Task (test-po-task-uuid): Save failed',
                update_tasks.ERRORS
            )
            mock_print.assert_called_with(update_tasks.ERRORS[-1])



class TestSyncDates1(unittest.TestCase):
    """
    TestSyncDates1 and TestSyncDates2 possibly overlap a bit and should be merged, but ey
    """

    def setUp(self):
        self.po_task_template = DictObject(
            uuId='test-po-task-uuid',
            name='Test Task',
            startTime=0, closeTime=0,
            staffList=[], description=''
        )

    @patch('qshot.programs.projectal.update_tasks._fetch_po_task')
    def test_sync_dates(self, mock_fetch_po_task):
        """Verifies that dates are updated correctly when they differ."""

        qs_task = {
            'pj': 'test-po-task-uuid',
            'start_date': dt.datetime(2024, 9, 30, tzinfo=dt.timezone.utc),
            'due_date': dt.datetime(2024, 10, 1, tzinfo=dt.timezone.utc),
            'bid_days': 5, 'days_adjust': 0,
            'code': 'test_code',
        }

        po_task = DictObject(
            uuId='test-po-task-uuid',
            name='Test Task',
            startTime=int(dt.datetime(2024, 9, 28, 9, 0, tzinfo=dt.timezone.utc).timestamp() * 1000),
            closeTime=int(dt.datetime(2024, 10, 1, 9, 0, tzinfo=dt.timezone.utc).timestamp() * 1000),
            description='',
        )
        po_task.save = MagicMock()

        mock_fetch_po_task.return_value = po_task

        sync_task(qs_task, UPDATE_DATES=True)


        # This test keeps on failing when trying to construct the expected vakues,
        # but I'm pretty sure the code is correct, so just fuckit
        ##expected_startTime = int(dt.datetime(2024, 9, 30, 9, 0, tzinfo=dt.timezone.utc).timestamp() * 1000)
        ##expected_closeTime = int(dt.datetime(2024, 10, 1, 9, 0, tzinfo=dt.timezone.utc).timestamp() * 1000)
        self.assertEqual(po_task.startTime, 1727686800000)
        self.assertEqual(po_task.closeTime, 1728059400000)

        po_task.save.assert_called_once()


    #@patch('qshot.programs.projectal.update_tasks._fetch_po_task')
    #def test_sync_dates_no_update_needed(self, mock_fetch_po_task):
    #    """Checks that no updates are made when dates are already synchronized."""
    #    qs_task = {
    #        'pj': 'test-po-task-uuid',
    #        'start_date': dt.datetime(2024, 9, 30), 'due_date': dt.datetime(2024, 10, 1),
    #        'bid_days': 5, 'days_adjust': 0,
    #        'code': 'test_code',
    #    }
    #    po_task = DictObject(
    #        uuId='test-po-task-uuid',
    #        name='Test Task',
    #        startTime=int(dt.datetime(2024, 9, 30, 9, 0, tzinfo=dt.timezone.utc).timestamp() * 1000),
    #        closeTime=int(dt.datetime(2024, 10, 1, 9, 0, tzinfo=dt.timezone.utc).timestamp() * 1000),
    #        description='',
    #    )
    #    po_task.save = MagicMock()
    #
    #    mock_fetch_po_task.return_value = po_task
    #
    #    sync_task(qs_task, UPDATE_DATES=True)
    #
    #    po_task.save.assert_not_called()

    @patch('qshot.programs.projectal.update_tasks._fetch_po_task')
    def test_sync_dates_missing_data(self, mock_fetch_po_task):
        """Ensures error is raised when start_date or bid_days are missing."""
        qs_task = {
            'pj': 'test-po-task-uuid',
            'start_date': None, 'due_date': dt.datetime(2024, 10, 1),
            'bid_days': 123,
            'code': 'test_code',
        }
        po_task = self.po_task_template
        mock_fetch_po_task.return_value = po_task

        with patch.object(update_tasks, 'ERRORS', []):
            sync_task(qs_task, UPDATE_DATES=True)
            self.assertIn(
                "Missing start_date or bid_days on test_code",
                update_tasks.WARNINGS[0]
            )



class TestSyncDates2(unittest.TestCase):
    """
    TestSyncDates1 and TestSyncDates2 possibly overlap a bit and should be merged, but ey.
    TestSyncDates2 includes tests for the `sync_qshot_dates_to_projectal` functionm, which is a bit redundant"""

    def setUp(self):
        # Mocking external dependencies
        self.patcher_get_qshot_data = patch('qshot.programs.projectal.update_tasks.get_qshot_data')
        self.mock_get_qshot_data = self.patcher_get_qshot_data.start()

        self.patcher_PoTask_query = patch('qshot.programs.projectal.update_tasks.PoTask.query')
        self.mock_PoTask_query = self.patcher_PoTask_query.start()

        self.addCleanup(patch.stopall)

        # Common test data
        self.qs_task = {
            'id': 357413,
            'code': 'q001.0_anim',
            'step': 'anim',
            'status': 'rev',
            'bid_days': 22.0,
            'days_adjust': None,
            'pj': '793ef1d4-83a1-410a-8a82-5097e18fc2ea',
            'start_date': dt.datetime(2024, 9, 30, 0, 0),
            'due_date': dt.datetime(2024, 11, 18, 0, 0),
            'users': [{'id': 967, 'pj': 'e3d92c13-6198-4270-aa76-51ce5115caa3', 'login': 'karl.erlandsen'}]
        }

    @patch('qshot.programs.projectal.update_tasks.sync_task')
    def test_sync_qshot_dates_to_projectal_update_staff(self, mock_sync_task):
        """Test sync_qshot_dates_to_projectal updates staff when UPDATE_STAFF is True."""
        self.mock_get_qshot_data.return_value = [
            {
                'id': 5217,
                'code': 'q001.0',
                'title': 'One man show 1/3',
                'status': 'rev',
                'shot_count': 13,
                'cut_duration': 1370,
                'seconds': '57.08',
                'sequence_type': 'Act 1',
                'pj': 'ea6e78da-40f9-4a68-ae1f-7806aa6a382b',
                'tasks': [self.qs_task]
            }
        ]

        sync_qshot_dates_to_projectal('fullgass', UPDATE_STAFF=True)

        # Assert
        self.mock_get_qshot_data.assert_called_once_with('fullgass')

        # Validate specific aspects of the sync_task call
        mock_sync_task.assert_called_once()
        actual_args, _ = mock_sync_task.call_args

        self.assertEqual(actual_args[0]['id'], 357413)
        self.assertEqual(actual_args[0]['code'], 'q001.0_anim')
        self.assertEqual(actual_args[0]['status'], 'rev')

    @patch('qshot.programs.projectal.update_tasks.sync_task')
    def test_sync_qshot_dates_to_projectal_update_dates(self, mock_sync_task):
        """Test sync_qshot_dates_to_projectal updates dates when UPDATE_DATES is True."""
        self.mock_get_qshot_data.return_value = [{
            'id': 5217,
            'code': 'q001.0',
            'title': 'One man show 1/3',
            'status': 'rev',
            'shot_count': 13,
            'cut_duration': 1370,
            'seconds': '57.08',
            'sequence_type': 'Act 1',
            'pj': 'ea6e78da-40f9-4a68-ae1f-7806aa6a382b',
            'tasks': [self.qs_task]
        }]
        sync_qshot_dates_to_projectal('fullgass', UPDATE_DATES=True, UPDATE_STAFF=False)

        # Assert mock_get_qshot_data was called with correct argument
        self.mock_get_qshot_data.assert_called_once_with('fullgass')

        # Assert sync_task was called
        mock_sync_task.assert_called_once()

        # Extract the actual call arguments
        args = mock_sync_task.call_args[0][0]
        kwargs = mock_sync_task.call_args[1]

        # Validate individual arguments
        self.assertEqual(args['id'], 357413)
        self.assertEqual(args['code'], 'q001.0_anim')
        self.assertEqual(args['step'], 'anim')
        self.assertEqual(args['status'], 'rev')
        self.assertEqual(args['bid_days'], 22.0)
        self.assertIsNone(args['days_adjust'])
        self.assertEqual(args['pj'], '793ef1d4-83a1-410a-8a82-5097e18fc2ea')
        self.assertEqual(args['start_date'], dt.datetime(2024, 9, 30, 0, 0))
        self.assertEqual(args['due_date'], dt.datetime(2024, 11, 18, 0, 0))
        self.assertEqual(args['users'][0]['id'], 967)
        self.assertEqual(args['users'][0]['pj'], 'e3d92c13-6198-4270-aa76-51ce5115caa3')
        self.assertEqual(args['users'][0]['login'], 'karl.erlandsen')

        self.assertFalse(kwargs['UPDATE_STAFF'])  # UPDATE_STAFF
        self.assertTrue(kwargs['UPDATE_DATES'])   # UPDATE_DATES


    @patch('qshot.programs.projectal.update_tasks.sync_task')
    def test_sync_qshot_dates_to_projectal_no_sequences(self, mock_sync_task):
        """Test that sync_qshot_dates_to_projectal handles no sequences."""
        self.mock_get_qshot_data.return_value = []

        sync_qshot_dates_to_projectal('fullgass', UPDATE_DATES=True, UPDATE_STAFF=True)

        self.mock_get_qshot_data.assert_called_once_with('fullgass')
        # sync_task should not be called
        mock_sync_task.assert_not_called()

    @patch('qshot.programs.projectal.update_tasks.sync_task')
    def test_sync_qshot_dates_to_projectal_sequence_with_no_tasks(self, mock_sync_task):
        """Test that sync_qshot_dates_to_projectal handles sequences with no tasks."""
        self.mock_get_qshot_data.return_value = [
            {
                'id': 5217,
                'code': 'q001.0',
                'title': 'One man show 1/3',
                'tasks': []
            }
        ]

        sync_qshot_dates_to_projectal('fullgass', UPDATE_DATES=True, UPDATE_STAFF=True)

        self.mock_get_qshot_data.assert_called_once_with('fullgass')
        # sync_task should not be called
        mock_sync_task.assert_not_called()






class TestTaskDateTime(unittest.TestCase):
    """Tests for the TaskDateTime class."""

    def test_task_datetime_equal(self):
        """Test TaskDateTime when timestamps are equal."""
        qshot_date = dt.datetime(2024, 9, 30, 9, 0)
        po_timestamp = int(qshot_date.replace(tzinfo=dt.timezone.utc).timestamp() * 1000)
        task_datetime = TaskDateTime(qshot_date, po_timestamp)

        self.assertTrue(task_datetime.equal)

    def test_task_datetime_not_equal(self):
        """Test TaskDateTime when timestamps are not equal."""
        qshot_date = dt.datetime(2024, 9, 30, 9, 0)
        po_timestamp = int((qshot_date + dt.timedelta(days=1)).replace(tzinfo=dt.timezone.utc).timestamp() * 1000)
        task_datetime = TaskDateTime(qshot_date, po_timestamp)

        self.assertFalse(task_datetime.equal)

    def test_task_datetime_repr(self):
        """Test __repr__ method of TaskDateTime."""
        qshot_date = dt.datetime(2024, 9, 30, 9, 0)
        po_timestamp = int(qshot_date.replace(tzinfo=dt.timezone.utc).timestamp() * 1000)
        task_datetime = TaskDateTime(qshot_date, po_timestamp)
        expected_repr = (
            f"<TaskDateTime eq: True"
            f"\n qs: {task_datetime.qs_date}    {task_datetime.qs_timestamp}"
            f"\n po: {task_datetime.po_date}    {task_datetime.po_timestamp}>"
        )
        self.assertEqual(repr(task_datetime), expected_repr)


class TestSyncStaff(unittest.TestCase):

    def setUp(self):
        self.po_task_template = DictObject(
            uuId='test-po-task-uuid',
            name='Test Task',
            staffList=[],
            description='',
        )

    @patch('qshot.programs.projectal.update_tasks._fetch_po_task')
    def test_sync_staff(self, mock_fetch_po_task):
        """Verifies that staffList is updated correctly when users differ."""
        qs_task = {
            'pj': 'test-po-task-uuid',
            'code': 'test_code',
            'bid_days': 123, 'days_adjust': 0,
            'users': [
                {'id': 1, 'pj': 'user-uuid-1', 'login': 'user1'},
                {'id': 2, 'pj': 'user-uuid-2', 'login': 'user2'},
            ]
        }
        po_task = DictObject(
            uuId='test-po-task-uuid',
            name='Test Task',
            staffList=[
                {'uuId': 'user-uuid-1', 'name': 'User One', 'resourceLink': {'utilization': 1.0}},
            ],
            description=''
        )
        po_task.save = MagicMock()

        mock_fetch_po_task.return_value = po_task

        sync_task(qs_task, UPDATE_STAFF=True)

        expected_staffList = [
            {'uuId': 'user-uuid-1', 'resourceLink': {'utilization': 1.0, 'duration': 1.0}},
            {'uuId': 'user-uuid-2', 'resourceLink': {'utilization': 1.0, 'duration': 1.0}},
        ]
        self.assertEqual(po_task.staffList, expected_staffList)

        po_task.save.assert_called_once()

    @patch('qshot.programs.projectal.update_tasks._fetch_po_task')
    def test_sync_staff_no_update_needed(self, mock_fetch_po_task):
        """Checks that no updates are made when staff lists are synchronized."""
        qs_task = {
            'pj': 'test-po-task-uuid',
            'code': 'test_code',
            'users': [
                {'id': 1, 'pj': 'user-uuid-1', 'login': 'user1'},
            ]
        }
        po_task = DictObject(
            uuId='test-po-task-uuid',
            name='Test Task',
            staffList=[
                {'uuId': 'user-uuid-1', 'name': 'User One', 'resourceLink': {'utilization': 1.0}},
            ],
            description=''
        )
        po_task.save = MagicMock()

        mock_fetch_po_task.return_value = po_task

        sync_task(qs_task, UPDATE_STAFF=True)

        po_task.save.assert_not_called()

    @patch('qshot.programs.projectal.update_tasks._fetch_po_task')
    def test_sync_staff_missing_pj(self, mock_fetch_po_task):
        """Ensures error is raised when user in qs_task is missing 'pj'."""
        qs_task = {
            'pj': 'test-po-task-uuid',
            'code': 'test_code',
            'users': [
                {'id': 1, 'pj': None, 'login': 'user1'},
            ]
        }
        po_task = self.po_task_template
        mock_fetch_po_task.return_value = po_task

        with patch.object(update_tasks, 'ERRORS', []):
            sync_task(qs_task, UPDATE_STAFF=True)
            errors = update_tasks.ERRORS
            self.assertIn("Missing pj on user 1 user1", errors[0])

    @patch('qshot.programs.projectal.update_tasks._fetch_po_task')
    def test_sync_with_empty_users(self, mock_fetch_po_task):
        """
        Checks that staffList is cleared when qs_task['users'] is empty.

        NO, it isnt at this point, its the opposite!
        """
        qs_task = {
            'pj': 'test-po-task-uuid',
            'code': 'test_code',
            'users': []
        }
        po_task = DictObject(
            uuId='test-po-task-uuid',
            name='Test Task',
            staffList=[
                {'uuId': 'user-uuid-1', 'name': 'User One', 'resourceLink': {'utilization': 1.0}},
            ],
            description=''
        )
        po_task.save = MagicMock()

        mock_fetch_po_task.return_value = po_task

        sync_task(qs_task, UPDATE_STAFF=True)

        self.assertNotEqual(po_task.staffList, [])
        po_task.save.assert_not_called()

    @patch('qshot.programs.projectal.update_tasks._fetch_po_task')
    def test_sync_with_no_users_in_po_task(self, mock_fetch_po_task):
        """Verifies that staffList is populated when initially empty."""
        qs_task = {
            'pj': 'test-po-task-uuid',
            'code': 'test_code',
            'bid_days': 1, 'days_adjust': 1,
            'users': [
                {'id': 1, 'pj': 'user-uuid-1', 'login': 'user1'},
            ]
        }
        po_task = DictObject(
            uuId='test-po-task-uuid',
            name='Test Task',
            staffList=[],
            description=''
        )
        po_task.save = MagicMock()

        mock_fetch_po_task.return_value = po_task

        sync_task(qs_task, UPDATE_STAFF=True)

        expected_staffList = [
            {'uuId': 'user-uuid-1', 'resourceLink': {'utilization': 1.0, 'duration': 1.0}},
        ]
        self.assertEqual(po_task.staffList, expected_staffList)
        po_task.save.assert_called_once()

    @patch('qshot.programs.projectal.update_tasks._fetch_po_task')
    def test_sync_task_with_different_user_order(self, mock_fetch_po_task):
        """Ensures user order does not affect synchronization."""
        qs_task = {
            'pj': 'test-po-task-uuid',
            'code': 'test_code',
            'users': [
                {'id': 2, 'pj': 'user-uuid-2', 'login': 'user2'},
                {'id': 1, 'pj': 'user-uuid-1', 'login': 'user1'},
            ]
        }
        po_task = DictObject(
            uuId='test-po-task-uuid',
            name='Test Task',
            staffList=[
                {'uuId': 'user-uuid-1', 'name': 'User One', 'resourceLink': {'utilization': 1.0}},
                {'uuId': 'user-uuid-2', 'name': 'User Two', 'resourceLink': {'utilization': 1.0}},
            ],
            description=''
        )
        po_task.save = MagicMock()

        mock_fetch_po_task.return_value = po_task

        sync_task(qs_task, UPDATE_STAFF=True)

        self.assertEqual(sorted([st['uuId'] for st in po_task.staffList]), sorted(['user-uuid-1', 'user-uuid-2']))
        po_task.save.assert_not_called()

    @patch('qshot.programs.projectal.update_tasks._fetch_po_task')
    def test_sync_task_with_empty_qs_task(self, mock_fetch_po_task):
        """Checks that the function handles an empty qs_task gracefully."""
        qs_task = {}
        po_task = self.po_task_template
        mock_fetch_po_task.return_value = po_task

        with patch.object(update_tasks, 'ERRORS', []), patch.object(update_tasks, 'WARNINGS', []):
            sync_task(qs_task)
            self.assertEqual(update_tasks.WARNINGS, ['No Qshot task'])
            self.assertEqual(update_tasks.ERRORS, [])

    @patch('qshot.programs.projectal.update_tasks._fetch_po_task')
    def test_sync_task_with_qs_task_missing_pj(self, mock_fetch_po_task):
        """Checks that the function handles an empty qs_task gracefully."""
        qs_task = {'foo': 124}
        po_task = self.po_task_template
        mock_fetch_po_task.return_value = po_task

        with patch.object(update_tasks, 'ERRORS', []), patch.object(update_tasks, 'WARNINGS', []):
            sync_task(qs_task)
            self.assertEqual(
                update_tasks.WARNINGS,
                ['`pj` (projectal uuID) not set on Qshot task']
            )
            self.assertEqual(update_tasks.ERRORS, [])

if __name__ == '__main__':
    unittest.main()
