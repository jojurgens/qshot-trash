import os
os.environ['MYSQL_UNITTEST'] = '1'


import unittest
from unittest.mock import patch, MagicMock
from qshot.programs.projectal import pusher
from qshot.programs.projectal import update_tasks
module = 'qshot.programs.projectal.pusher'

class TestPusher(unittest.TestCase):

    def setUp(self):
        # Mocking external dependencies
        self.patcher_api_post = patch(module+'.api.post')
        self.mock_api_post = self.patcher_api_post.start()

        self.patcher_Task_create = patch(module+'.Task.create')
        self.mock_Task_create = self.patcher_Task_create.start()

        self.patcher_execute_query = patch(module+'.execute_query')
        self.mock_execute_query = self.patcher_execute_query.start()

        self.patcher_get_qshot_data = patch(module+'.get_qshot_data')
        self.mock_get_qshot_data = self.patcher_get_qshot_data.start()

        self.patcher_print_timing = patch(module+'.print_timing')
        self.mock_print_timing = self.patcher_print_timing.start()

        self.addCleanup(patch.stopall)

        # Setting up common test data
        self.daddy_task = {'uuId': 'daddy-uuid'}
        self.child_task = {'uuId': 'child-uuid'}
        self.sequence = {
            'id': 5200,
            'code': 'q666.0',
            'title': 'Car footage',
            'status': 'omt',
            'shot_count': 143,
            'cut_duration': 13293,
            'seconds': '553',
            'sequence_type': 'Act1',
            'pj': '',
            'tasks': []
        }
        self.qstask = {
            'id': 356862,
            'code': 'q666.0_anim',
            'step': 'anim',
            'status': 'wtg',
            'bid_days': 123.083,
            'days_adjust': None,
            'start_date': None,
            'due_date': None,
            'pj': None,
            'users': [{
                'id': 967, 'pj': 'e3d92c13-6198-4270-aa76-51ce5115caa3', 'login': 'karl.erlandsen'
            }]
        }

    def test_create_sequence_success(self):
        """Test creating a sequence with valid data"""
        self.mock_Task_create.return_value = {'uuId': 'sequence-uuid'}
        self.sequence['pj'] = ''
        result = pusher.create_sequence(self.sequence)
        self.mock_Task_create.assert_called_once()
        self.mock_execute_query.assert_called_once()
        self.assertEqual(result, {'uuId': 'sequence-uuid'})

    def test_create_task_success(self):
        """Test creating a task with valid data"""
        self.mock_Task_create.return_value = {'uuId': 'task-uuid'}
        result = pusher.create_task(self.qstask, self.sequence)
        self.mock_Task_create.assert_called_once()
        self.mock_execute_query.assert_called_once()
        self.assertEqual(result, {'uuId': 'task-uuid'})



    def test_ding_dong_daddy(self):
        """Test ding_dong_daddy function main flow"""
        self.mock_get_qshot_data.return_value = [self.sequence]
        self.sequence['pj'] = ''
        pusher.ding_dong_daddy()

        # Are you DRUNK? qshot data is PASSED to ding_dong_daddy, it never calls it
        self.mock_get_qshot_data.assert_called_once()
        self.mock_Task_create.assert_called()
        self.mock_execute_query.assert_called()

    def test_create_sequence_invalid_seconds(self):
        """Test create_sequence handles invalid seconds"""
        self.sequence['seconds'] = 'invalid'
        with patch(module+'.print') as mock_print:
            result = pusher.create_sequence(self.sequence)
            mock_print.assert_called_with('Failed to convert seconds to float: invalid')
        self.assertIsNotNone(result)


    def test_ding_dong_daddy_sequence_pj_exists(self):
        """Test ding_dong_daddy skips creating sequence if pj exists"""
        self.sequence['pj'] = 'existing-sequence-uuid'
        pusher.QSHOT_DATA = [self.sequence]

        with patch(module+'.create_sequence') as mock_create_sequence:
            pusher.ding_dong_daddy()
            mock_create_sequence.assert_not_called()

    def test_ding_dong_daddy_task_pj_exists(self):
        """Test ding_dong_daddy skips creating task if pj exists"""
        self.qstask['pj'] = 'existing-task-uuid'
        self.sequence['tasks'] = [self.qstask]
        pusher.QSHOT_DATA = [self.sequence]

        with patch(module+'.create_task') as mock_create_task:
            pusher.ding_dong_daddy()
            mock_create_task.assert_not_called()

    def test_ding_dong_daddy_empty_data(self):
        """Test ding_dong_daddy handles empty QSHOT_DATA"""
        self.mock_get_qshot_data.return_value = []
        pusher.ding_dong_daddy()
        self.mock_get_qshot_data.assert_called_once()
        self.mock_Task_create.assert_not_called()

class TestCreateTask(TestPusher):

    def test_create_task_already_exists(self):
        """Test create_task when task already exists and force is False"""
        self.qstask['pj'] = 'existing-uuid'
        result = pusher.create_task(self.qstask, self.sequence)
        self.assertIsNone(result)
        self.mock_Task_create.assert_not_called()

    def test_create_task_force(self):
        """Test create_task when task already exists and force is True"""
        self.qstask['pj'] = 'existing-uuid'
        result = pusher.create_task(self.qstask, self.sequence, force=True)
        self.assertIsNotNone(result)
        self.mock_Task_create.assert_called_once()

    def test_create_task_missing_user_pj(self):
        """Test create_task handles missing user pj"""
        self.qstask['users'][0]['pj'] = None
        with patch(module+'.print') as mock_print:
            pusher.create_task(self.qstask, self.sequence)
            mock_print.assert_called()
        # Task should still be created even if user pj is missing
        self.mock_Task_create.assert_called_once()

    def test_create_task_no_users(self):
        """Test create_task with empty users list"""
        self.qstask['users'] = []
        result = pusher.create_task(self.qstask, self.sequence)
        self.assertIsNotNone(result)
        self.mock_Task_create.assert_called_once()

    def test_create_task_invalid_bid_days(self):
        """Test create_task handles non-numeric bid_days"""
        self.qstask['bid_days'] = 'invalid'
        result = pusher.create_task(self.qstask, self.sequence)
        self.assertIsNotNone(result)
        self.mock_Task_create.assert_called_once()


class TestLinkTasks(TestPusher):
    def test_link_tasks_success(self):
        """Test linking tasks with valid data"""
        self.mock_api_post.return_value = [{'clue': 'OK', 'uuId': 'some-uuid'}]
        result = pusher.link_tasks(self.daddy_task, self.child_task)
        self.mock_api_post.assert_called_once()
        self.assertEqual(result, [{'clue': 'OK', 'uuId': 'some-uuid'}])

    def test_link_tasks_relationship_exists(self):
        """Test linking tasks when relationship already exists"""
        error_message = 'Some error message (Relationship "daddy-uuid" to "child-uuid" already exists.)'
        self.mock_api_post.side_effect = Exception(error_message)
        with patch(module+'.print') as mock_print:
            result = pusher.link_tasks(self.daddy_task, self.child_task)
            mock_print.assert_called_with(error_message)
        self.mock_api_post.assert_called_once()
        self.assertEqual(result, {})

    @patch(module+'.reraise')
    @patch(module+'.sys.exc_info')
    def test_link_tasks_general_exception(self, mock_exc_info, mock_reraise):
        """Test link_tasks handles general exceptions"""
        error_message = 'Some other error'
        self.mock_api_post.side_effect = Exception(error_message)
        pusher.link_tasks(self.daddy_task, self.child_task)
        mock_reraise.assert_called_once_with(*mock_exc_info())

    def test_ding_dong_daddy_task_dependencies(self):
        """Test ding_dong_daddy handles task dependencies for multiple sequences correctly"""
        # Set up QSHOT_DATA with multiple sequences and tasks
        sequences = [{
                'id': 100,
                'code': 'seq1',
                'title': 'Test Sequence 1',
                'status': 'omt',
                'shot_count': 10,
                'cut_duration': 1000,
                'seconds': '100',
                'sequence_type': 'Act1',
                'pj': '',
                'tasks': [
                    {'id': 1, 'code': 'seq1_anim', 'step': 'anim', 'pj': None},
                    {'id': 2, 'code': 'seq1_cfx', 'step': 'cfx', 'pj': None},
                    {'id': 3, 'code': 'seq1_fx', 'step': 'fx', 'pj': None},
                    {'id': 4, 'code': 'seq1_shottd', 'step': 'shottd', 'pj': None},
                    {'id': 5, 'code': 'seq1_light', 'step': 'light', 'pj': None},
                    {'id': 6, 'code': 'seq1_comp', 'step': 'comp', 'pj': None},
                ]
            }, {
                'id': 101,
                'code': 'seq2',
                'title': 'Test Sequence 2',
                'status': 'omt',
                'shot_count': 5,
                'cut_duration': 500,
                'seconds': '50',
                'sequence_type': 'Act2',
                'pj': '',
                'tasks': [
                    {'id': 7, 'code': 'seq2_anim', 'step': 'anim', 'pj': None},
                    {'id': 8, 'code': 'seq2_cfx', 'step': 'cfx', 'pj': None},
                    {'id': 9, 'code': 'seq2_fx', 'step': 'fx', 'pj': None},
                    {'id': 10, 'code': 'seq2_shottd', 'step': 'shottd', 'pj': None},
                    {'id': 11, 'code': 'seq2_light', 'step': 'light', 'pj': None},
                    {'id': 12, 'code': 'seq2_comp', 'step': 'comp', 'pj': None},
                ]
            }
        ]
        self.mock_get_qshot_data.return_value = sequences
        # Mock create_task to return tasks with uuId based on step
        def mock_create_task(qstask, sequence, force=False):
            return {'uuId': qstask['step'] + '-uuid'}

        with patch(module + '.create_task', side_effect=mock_create_task) as mock_create_task:
            with patch(module + '.link_tasks') as mock_link_tasks:
                pusher.ding_dong_daddy(sequences)

                # Verify that tasks were created
                self.assertEqual(mock_create_task.call_count, sum(len(seq['tasks']) for seq in sequences))

                # Verify that link_tasks was called with correct dependencies for all sequences
                expected_calls = [
                    # Sequence 1
                    (({'uuId': 'anim-uuid'}, {'uuId': 'cfx-uuid'}),),
                    (({'uuId': 'anim-uuid'}, {'uuId': 'fx-uuid'}),),
                    (({'uuId': 'cfx-uuid'}, {'uuId': 'shottd-uuid'}),),
                    (({'uuId': 'fx-uuid'}, {'uuId': 'light-uuid'}),),
                    (({'uuId': 'shottd-uuid'}, {'uuId': 'light-uuid'}),),
                    (({'uuId': 'light-uuid'}, {'uuId': 'comp-uuid'}),),
                    # Sequence 2
                    (({'uuId': 'anim-uuid'}, {'uuId': 'cfx-uuid'}),),
                    (({'uuId': 'anim-uuid'}, {'uuId': 'fx-uuid'}),),
                    (({'uuId': 'cfx-uuid'}, {'uuId': 'shottd-uuid'}),),
                    (({'uuId': 'fx-uuid'}, {'uuId': 'light-uuid'}),),
                    (({'uuId': 'shottd-uuid'}, {'uuId': 'light-uuid'}),),
                    (({'uuId': 'light-uuid'}, {'uuId': 'comp-uuid'}),)
                ]
                mock_link_tasks.assert_has_calls(expected_calls, any_order=True)


if __name__ == '__main__':
    unittest.main()
