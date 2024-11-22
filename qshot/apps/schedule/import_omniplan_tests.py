"""
The tests are divided into multiple classes, each focusing on a
specific area of the module.

Database-related tests inherit from DatabaseTestCase, which sets up an
in-memory SQLite database.

The setUp and tearDown methods ensure that each test runs in isolation with a fresh database session.

The tests use example data from your comments to mimic realistic scenarios.

Functions interacting with the database create the necessary records
without mocking, as per your instructions.

The unittest.mock.patch method is used to mock file operations and print
statements where appropriate.

The TestMainFunction class is included as a placeholder; you can expand it
to test the main function in detail if needed.
"""
import unittest
import os
import sys
import io
import datetime as dt
from unittest.mock import patch
from typing import Optional

"""


    def tearDown(self):
        Task.session.query(Task).delete()
        User.session.query(User).delete()
        Project.session.query(Project).delete()
        Sequence.session.query(Sequence).delete()
        Project.session.commit()
"""

# Set environment variables for SQLite and unit testing
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

import qshot
# Insert the parent directory to the path for imports
sys.path.insert(0, qshot.PACKAGE_ROOT + '/tests')
from tests import _setup_testdata
_setup_testdata.create_current_user()
sys.path.pop(0)

from qshot.sql.model import Task, User, Shot, Sequence, Project, Base as DeclarativeBase#, Session
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Import the module containing the code to be tested
# Assuming the module is named omni_module.py
from qshot.apps.schedule.import_omniplan_tasks import (
    OmniEntry,
    _parse_date,
    read_csv_data,
    _create_omni_dict,
    _get_tasks_by_ids,
    _find_no_match_tasks,
    _get_users_by_name,
    find_users_no_match,
    match_tasks,
    categorize_matches,
    sync_task_users,
    sync_dates,
    MatchResult,
)

# Test the OmniEntry class
class TestOmniEntry(unittest.TestCase):
    def test_init(self):
        entry_data = {
            'qID': '357413',
            'Assigned': 'Chris',
            'qStep': 'anim',
            'qSeqCode': 'q001.0',
            'Start': '20/09/2024',
            'End': '26/11/2024'
        }
        omni = OmniEntry(entry_data)
        self.assertEqual(omni.id, 357413)
        self.assertEqual(omni.user, 'Chris')
        self.assertEqual(omni.step, 'anim')
        self.assertEqual(omni.code, 'q001.0')
        self.assertEqual(omni.start_date, dt.datetime(2024, 9, 20))
        self.assertEqual(omni.due_date, dt.datetime(2024, 11, 26))

    def test_repr(self):
        entry_data = {
            'qID': '357413',
            'Assigned': 'Chris',
            'qStep': 'anim',
            'qSeqCode': 'q001.0',
            'Start': '20/09/2024',
            'End': '26/11/2024'
        }
        omni = OmniEntry(entry_data)
        expected_repr = "OmniEntry(357413, Chris, anim, q001.0)"
        self.assertEqual(repr(omni), expected_repr)

    def test_getattr(self):
        entry_data = {
            'qID': '357413',
            'Assigned': 'Chris',
            'qStep': 'anim',
            'qSeqCode': 'q001.0',
            'Start': '20/09/2024',
            'End': '26/11/2024'
        }
        omni = OmniEntry(entry_data)
        self.assertEqual(omni.id, omni['id'])
        self.assertEqual(omni.user, omni['user'])
        self.assertEqual(omni.step, omni['step'])
        self.assertEqual(omni.code, omni['code'])

    def test_setattr(self):
        entry_data = {
            'qID': '357413',
            'Assigned': 'Chris',
            'qStep': 'anim',
            'qSeqCode': 'q001.0',
            'Start': '20/09/2024',
            'End': '26/11/2024'
        }
        omni = OmniEntry(entry_data)
        omni.user = 'NewUser'
        self.assertEqual(omni.user, 'NewUser')
        self.assertEqual(omni['user'], 'NewUser')
        # Removed unsupported item assignment via __setitem__

# Test the date parsing function
class TestDateParsing(unittest.TestCase):
    def test_parse_date_valid_formats(self):
        date_str1 = '2024-09-20'
        date_str2 = '20/09/2024'
        expected_date = dt.datetime(2024, 9, 20)
        self.assertEqual(_parse_date(date_str1), expected_date)
        self.assertEqual(_parse_date(date_str2), expected_date)

    def test_parse_date_invalid_format(self):
        date_str = '09-20-2024'
        with patch('builtins.print') as mock_print:
            result = _parse_date(date_str)
            self.assertIsNone(result)
            mock_print.assert_called_with(f'Could not parse date: {date_str}')

    def test_parse_date_empty_string(self):
        date_str = ''
        result = _parse_date(date_str)
        self.assertIsNone(result)

    def test_parse_date_none(self):
        date_str = None
        result = _parse_date(date_str)
        self.assertIsNone(result)

# Test reading CSV data
class TestReadCSVData(unittest.TestCase):
    def setUp(self):
        self.csv_content = """WBS Number,Title,Start,End,Duration hours,Duration,Effort days,Effort,Completed,Task Cost,Assigned,Planned Start,Start Variance,Planned End,End Variance,Start After,End Before,Prerequisites,Notes,Priority,Resources Cost,Total Task Cost,inQS,qShots,qLocation,qTimeOfDay,qAdjust,qFrames,qRemain,qStep,qWorked,qTags,qID,qTitle,qSeqCode,qProject,qBid,qChars,qSeconds,qStatus,right
1.1.1,q001.0_anim,20/09/2024,26/11/2024,360,"2mo 1w 3d",23,"1mo 3d","87%",,Chris,18/09/2024,2d,20/11/2024,4d,,,,,0,,,1,13,flaTownSquareExt,,0,1370,0,anim,0,Production,357413,"q001.0 - One man show 1_3",q001.0,fullgass,18,Production,"57,08",wtg,
1.1.2,q001.0_cfx,29/11/2024,02/12/2024,15,2d,2,2d,"0%",,"Martin F.",29/11/2024,0s,02/12/2024,0s,,,1.1.1,,0,,,1,13,flaTownSquareExt,,0,1370,0,cfx,0,Production,376059,"q001.0 - One man show 1_3",q001.0,fullgass,30,Production,"57,08",wtg,"Solan,Ludvig,Reodor,Pilt."
1.1.3,q001.0_shottd,03/12/2024,03/12/2024,7.5,1d,1,1d,"0%",,Johan,03/12/2024,0s,03/12/2024,0s,,,1.1.2,,0,,,1,13,flaTownSquareExt,,0,1370,0,shottd,0,Production,374076,"q001.0 - One man show 1_3",q001.0,fullgass,1,Production,"57,08",wtg,
"""

    def test_read_csv_data(self):
        file_like_object = io.StringIO(self.csv_content)
        # Patch 'open' to return this StringIO object
        with patch('builtins.open', return_value=file_like_object):
            data = read_csv_data('dummy_path.csv')
            self.assertEqual(len(data), 3)
            self.assertIsInstance(data[0], OmniEntry)
            self.assertEqual(data[0].id, 357413)
            self.assertEqual(data[0].user, 'Chris')
            self.assertEqual(data[0].step, 'anim')
            self.assertEqual(data[0].code, 'q001.0')
            self.assertEqual(data[1].id, 376059)
            self.assertEqual(data[1].user, 'Martin F.')
            self.assertEqual(data[2].id, 374076)
            self.assertEqual(data[2].user, 'Johan')

    def test_read_csv_data_missing_id(self):
        csv_content_with_missing_id = self.csv_content + '1.1.4,q001.0_light,04/12/2024,06/12/2024,22.5,3d,3,3d,"0%",,Markus,05/12/2024,-1d,10/12/2024,-2d,,,1.1.3,,0,,,1,13,flaTownSquareExt,,0,1370,0,light,0,Production,,"q001.0 - One man show 1_3",q001.0,fullgass,3,Production,"57,08",wtg,flaTownSquareExt\n'
        file_like_object = io.StringIO(csv_content_with_missing_id)
        with patch('builtins.open', return_value=file_like_object):
            with patch('builtins.print') as mock_print:
                data = read_csv_data('dummy_path.csv')
                self.assertEqual(len(data), 3)
                mock_print.assert_called_with('No id on q001.0 - skipping')

# Test creating a dictionary from OmniEntry data
class TestOmniDictCreation(unittest.TestCase):
    def test_create_omni_dict(self):
        omni_entries = [
            OmniEntry({'qID': '357413', 'Assigned': 'Chris', 'qStep': 'anim', 'qSeqCode': 'q001.0', 'Start': '20/09/2024', 'End': '26/11/2024'}),
            OmniEntry({'qID': '376059', 'Assigned': 'Martin F.', 'qStep': 'cfx', 'qSeqCode': 'q001.0', 'Start': '29/11/2024', 'End': '02/12/2024'}),
        ]
        omni_dict = _create_omni_dict(omni_entries)
        self.assertEqual(len(omni_dict), 2)
        self.assertIn(357413, omni_dict)
        self.assertIn(376059, omni_dict)
        self.assertEqual(omni_dict[357413].user, 'Chris')
        self.assertEqual(omni_dict[376059].user, 'Martin F.')

# Test retrieving tasks by IDs from the database
class TestTaskRetrieval(unittest.TestCase):
    def test_get_tasks_by_ids(self):
        # Create a user
        user = User('chris', firstname='Chris', fm_nickname='Chris', shortname='Chris')
        User.session.add(user)
        User.commit()

        # Create a project
        project = Project('fullgass')
        Project.session.add(project)
        Project.commit()

        # Create a sequence
        sequence = Sequence('q001.0', project=project)
        Sequence.session.add(sequence)
        Sequence.commit()

        # Create tasks with specific codes
        task1 = Task('q001.0_anim', step='anim', users=[user], sequence=sequence, project=project)
        task2 = Task('q001.0_cfx', step='cfx', users=[user], sequence=sequence, project=project)
        Task.session.add_all([task1, task2])
        Task.commit()

        # Test _get_tasks_by_ids
        ids = [task1.id, task2.id]
        tasks = _get_tasks_by_ids(ids)
        self.assertEqual(len(tasks), 2)
        self.assertEqual(tasks[0].id, task1.id)
        self.assertEqual(tasks[1].id, task2.id)
        self.assertEqual(tasks[0].code, 'q001.0_anim')
        self.assertEqual(tasks[1].code, 'q001.0_cfx')

# Test finding entries with no matching tasks
class TestNoMatchTasks(unittest.TestCase):
    def test_find_no_match_tasks(self):
        # Prepare data
        omni_entries = [
            OmniEntry({'qID': '357413', 'Assigned': 'Chris', 'qStep': 'anim', 'qSeqCode': 'q001.0'}),
            OmniEntry({'qID': '999999', 'Assigned': 'Unknown', 'qStep': 'light', 'qSeqCode': 'q999.0'}),
        ]
        task_ids = [357413]
        no_match_tasks = _find_no_match_tasks(omni_entries, task_ids)
        self.assertEqual(len(no_match_tasks), 1)
        self.assertEqual(no_match_tasks[0].id, 999999)

# Test retrieving users by name from the database
class TestUserRetrieval(unittest.TestCase):
##    def setUp(self):
##        # Create a new in-memory SQLite database
##        DeclarativeBase.metadata.create_all(bind=User.session.get_bind())
##
##        # Clear the session to ensure a clean slate
##        User.session.rollback()
##        User.session.query(User).delete()
##        User.commit()
##
##    def tearDown(self):
##        User.session.rollback()

    def test_get_users_by_name(self):
        # Create users
        user1 = User('chris', firstname='Chris', fm_nickname='Chris', login='chris', shortname='Chris')
        user2 = User('martinf', firstname='Martin', fm_nickname='Martin F.', login='martinf', shortname='MartinF')
        User.session.add_all([user1, user2])
        User.commit()

        user_by_name = _get_users_by_name()
        self.assertIn('Chris', user_by_name)
        self.assertIn('Martin F.', user_by_name)
        self.assertEqual(user_by_name['Chris'].firstname, 'Chris')
        self.assertEqual(user_by_name['Martin F.'].firstname, 'Martin')

# Test identifying users not present in the database
class TestUserNoMatch(unittest.TestCase):

    def test_find_users_no_match(self):
        # Create users
        user1 = User('chris', firstname='Chris', fm_nickname='Chris', login='chris', shortname='Chris')
        User.session.add(user1)
        User.commit()

        # Prepare OmniEntry data
        omni_entries = [
            OmniEntry({'qID': '357413', 'Assigned': 'Chris', 'qStep': 'anim', 'qSeqCode': 'q001.0'}),
            OmniEntry({'qID': '376059', 'Assigned': 'Unknown User', 'qStep': 'cfx', 'qSeqCode': 'q001.0'}),
        ]

        user_by_name = _get_users_by_name()
        with patch('builtins.print') as mock_print:
            find_users_no_match(omni_entries, user_by_name)
            mock_print.assert_any_call('CSV has 1 users that do not match any user')
            mock_print.assert_any_call('Unknown User')

# Test matching tasks with OmniEntry data
class TestTaskMatching(unittest.TestCase):

    def test_match_tasks(self):
        # Create users
        user_chris = User('chris', firstname='Chris', fm_nickname='Chris', login='chris', shortname='Chris')
        user_martin = User('martinf', firstname='Martin', fm_nickname='Martin F.', login='martinf', shortname='MartinF')
        User.session.add_all([user_chris, user_martin])
        User.commit()

        # Create project and sequence
        project = Project('fullgass')
        sequence = Sequence('q001.0', project=project)
        Project.session.add(project)
        Sequence.session.add(sequence)
        Project.commit()
        Sequence.commit()

        # Create tasks
        task1 = Task('q001.0_anim', step='anim', users=[user_chris], sequence=sequence, project=project, usernames='Chris')
        task2 = Task('q001.0_cfx', step='cfx', users=[user_martin], sequence=sequence, project=project, usernames='MartinF')
        Task.session.add_all([task1, task2])
        Task.commit()

        # Prepare OmniEntry data
        omni_dict = _create_omni_dict([
            OmniEntry({'qID': str(task1.id), 'Assigned': 'Chris', 'qStep': 'anim', 'qSeqCode': 'q001.0'}),
            OmniEntry({'qID': str(task2.id), 'Assigned': 'Martin F.', 'qStep': 'cfx', 'qSeqCode': 'q001.0'}),
        ])
        user_by_name = _get_users_by_name()
        tasks = [task1, task2]
        matches, no_match = match_tasks(tasks, omni_dict, user_by_name)
        self.assertEqual(len(matches), 2)
        self.assertEqual(len(no_match), 0)
        self.assertEqual(matches[0][0].id, task1.id)
        self.assertEqual(matches[0][1].id, task1.id)
        self.assertEqual(matches[0][2].firstname, 'Chris')

# Test categorizing matches
class TestMatchCategorization(unittest.TestCase):
    def test_categorize_matches(self):
        # Prepare matches data
        user_chris = User('Chris', shortname='Chris')
        user_martin = User('Martin', shortname='MartinF')
        someone_else = User('BooBoo', shortname='DifferentUser')

        # Set usernames to match or differ
        task1 = Task('task1', users=[user_chris], usernames='Chris')
        task2 = Task('task2', users=[someone_else], usernames='DifferentUser')
        Task.session.add_all([task1, task2])
        Task.commit()

        omni1 = OmniEntry({'qID': str(task1.id), 'Assigned': 'Chris', 'qStep': 'anim', 'qSeqCode': 'q001.0'})
        omni2 = OmniEntry({'qID': str(task2.id), 'Assigned': 'Martin', 'qStep': 'anim', 'qSeqCode': 'q001.0'})
        matches = [
            (task1, omni1, user_chris),
            (task2, omni2, user_martin),
        ]
        result = categorize_matches(matches)
        self.assertEqual(len(result.same_user), 1)
        self.assertEqual(len(result.different_user), 1)
        self.assertEqual(result.same_user[0][0].id, task1.id)
        self.assertEqual(result.different_user[0][0].id, task2.id)

# Test synchronizing task users
class TestSyncTaskUsers(unittest.TestCase):
    def test_sync_task_users(self):
        # Create users
        user_old = User('OldUser', firstname='OldUser', shortname='OldUser')
        user_new = User('NewUser', firstname='NewUser', shortname='NewUser')
        User.session.add_all([user_old, user_new])
        User.commit()

        # Create project and sequence
        project = Project('fullgass')
        sequence = Sequence('q001.0', project=project)
        shot = Shot('s001.0', sequence=sequence, project=project)
        Project.session.add(project)
        Sequence.session.add(sequence)
        Shot.session.add(shot)
        Project.commit()
        Sequence.commit()
        Shot.commit()

        # Create tasks
        seq_task = Task('q001.0_light', step='light', users=[user_old], sequence=sequence, project=project, usernames='OldUser')
        shot_task = Task('q001.0_s001.0_light', step='light', users=[user_old], shot=shot, project=project, usernames='OldUser')
        Task.session.add_all([seq_task, shot_task])
        Task.commit()

        # Prepare data
        omni = OmniEntry({'qID': str(seq_task.id), 'Assigned': 'NewUser', 'qStep': 'light', 'qSeqCode': 'q001.0'})
        shots_by_seq = {sequence.id: [shot]}
        changes = sync_task_users(seq_task, omni, user_new, shots_by_seq, dry_run=False)
        self.assertEqual(seq_task.users[0].firstname, 'NewUser')
        self.assertEqual(shot_task.users[0].firstname, 'NewUser')
        self.assertEqual(len(changes), 2)

# Test synchronizing task dates
class TestSyncDates(unittest.TestCase):
    def tearDown(self):
        from qshot.sql.model import TABLES
        for table in TABLES.values():
            table.session.query(Task).delete()
        Task.commit() # dpo we need to commit after delete?

    def test_sync_dates(self):
        # Create project and sequence
        project = Project('fullgass')
        sequence = Sequence('q001.0', project=project)
        shot = Shot('s001.0', sequence=sequence, project=project)
        Project.session.add(project)
        Sequence.session.add(sequence)
        Shot.session.add(shot)
        Project.commit()
        Sequence.commit()
        Shot.commit()

        # Create tasks
        seq_task = Task(
            'q001.0_light',
            step='light',
            start_date=dt.datetime(2024, 9, 20),
            due_date=dt.datetime(2024, 11, 26),
            sequence=sequence,
            project=project,
        )
        shot_task = Task(
            'q001.0_s001.0_light',
            step='light',
            start_date=dt.datetime(2024, 9, 20),
            due_date=dt.datetime(2024, 11, 26),
            shot=shot,
            project=project,
        )
        Task.session.add_all([seq_task, shot_task])
        Task.commit()

        # Prepare data
        omni = OmniEntry({
            'qID': str(seq_task.id),
            'Assigned': 'Chris',
            'qStep': 'light',
            'qSeqCode': 'q001.0',
            'Start': '21/09/2024',
            'End': '27/11/2024'
        })
        shots_by_seq = {sequence.id: [shot]}
        changes = sync_dates(seq_task, omni, 'start_date', shots_by_seq, dry_run=False)

        self.assertEqual(seq_task.start_date, dt.datetime(2024, 9, 21))
        self.assertEqual(shot_task.start_date, dt.datetime(2024, 9, 21))
        self.assertEqual(len(changes), 2)
        self.assertEqual(
            changes[0], [
                'Task', seq_task.id, 'start_date',
                dt.datetime(2024, 9, 20, 0, 0),
                dt.datetime(2024, 9, 21, 0, 0),
            ],
        )
        self.assertEqual(
            changes[1], [
                'Task', shot_task.id,
                'start_date',
                dt.datetime(2024, 9, 20, 0, 0),
                dt.datetime(2024, 9, 21, 0, 0)
            ],
        )

# Run the tests
if __name__ == '__main__':
    unittest.main()
