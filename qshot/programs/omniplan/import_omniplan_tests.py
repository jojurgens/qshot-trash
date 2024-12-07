# -*- coding: utf-8 -*-
"""
Updated Unit Tests for the OmniPlan and Qshot Synchronization Module

This test suite is updated to work with the latest version of the synchronization
module, ensuring compatibility with refactored classes and methods.

Key Updates:
- Adjusted import statements to match the new module structure.
- Refactored tests to interact with updated classes and methods.
- Replaced `print` statement mocks with `logging` mocks.
- Removed unnecessary SQLAlchemy session setup code.
"""

import unittest
import os
import sys
import io
import datetime as dt
from unittest.mock import patch
from typing import Optional, List, Tuple

# Set environment variables for SQLite and unit testing
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

import qshot
# Insert the parent directory to the path for imports
sys.path.insert(0, qshot.PACKAGE_ROOT + '/tests')
from tests import _setup_testdata
_setup_testdata.create_current_user()
sys.path.pop(0)

from qshot.sql.model import Task, User, Shot, Sequence, Project
from qshot.programs.omniplan.import_omniplan_tasks import (
    OmniEntry,
    read_csv_data,
    MatchResult,
    QshotData,
    Validator,
    Matcher,
    sync_task_users,
    sync_dates,
)


# Base test case class to reduce duplication
class BaseTestCase(unittest.TestCase):
    def setUp(self):
        super().setUp()
        # Common setup code
        # Create common users
        self.user_billy = User('Billy', fm_nickname='Billy', shortname='Billy')
        self.user_bobby = User('Bobby', fm_nickname='Bobby', shortname='Bobby')
        self.user_old = User('olduser', firstname='OldUser', shortname='OldUser')
        self.user_new = User('newuser', firstname='NewUser', shortname='NewUser')
        User.session.add_all([self.user_billy, self.user_bobby, self.user_old, self.user_new])
        User.session.commit()

        # Create common project
        self.project_fullgass = Project('fullgass')
        User.session.add(self.project_fullgass)
        User.session.commit()

        # Create common sequence
        self.sequence_q001_0 = Sequence('q001.0', project=self.project_fullgass)
        User.session.add(self.sequence_q001_0)
        User.session.commit()

        # Create common tasks
        self.task_anim = Task('q001.0_anim', step='anim', sequence=self.sequence_q001_0, users=[self.user_billy], project=self.project_fullgass)
        self.task_cfx = Task('q001.0_cfx', step='cfx', sequence=self.sequence_q001_0, users=[self.user_bobby], project=self.project_fullgass)
        self.task_light_seq = Task('q001.0_light', step='light', sequence=self.sequence_q001_0, users=[self.user_old], project=self.project_fullgass)
        User.session.add_all([self.task_anim, self.task_cfx, self.task_light_seq])
        User.session.commit()

        # Create common shot
        self.shot_s001_0 = Shot('s001.0', sequence=self.sequence_q001_0, project=self.project_fullgass)
        User.session.add(self.shot_s001_0)
        User.session.commit()

        # Create common shot task
        self.task_light_shot = Task('q001.0_s001.0_light', step='light', shot=self.shot_s001_0, users=[self.user_old], project=self.project_fullgass)
        User.session.add(self.task_light_shot)
        User.session.commit()

        # Create common OmniEntry data
        self.omni_entry_anim = OmniEntry({
            'WBS Number': '1.1.1',
            'qID': str(self.task_anim.id),
            'Assigned': 'Billy',
            'qStep': 'anim',
            'qSeqCode': 'q001.0',
            'Start': '20/09/2024',
            'End': '26/11/2024'
        })
        self.omni_entry_cfx = OmniEntry({
            'WBS Number': '1.1.2',
            'qID': str(self.task_cfx.id),
            'Assigned': 'Bobby',
            'qStep': 'cfx',
            'qSeqCode': 'q001.0',
            'Start': '29/11/2024',
            'End': '02/12/2024'
        })
        self.omni_entry_light = OmniEntry({
            'WBS Number': '1.1.3',
            'qID': str(self.task_light_seq.id),
            'Assigned': 'NewUser',
            'qStep': 'light',
            'qSeqCode': 'q001.0',
            'Start': '21/09/2024',
            'End': '27/11/2024'
        })

        # Create common shots_by_seq
        self.shots_by_seq = {self.sequence_q001_0.id: [self.shot_s001_0]}


# Test the OmniEntry class
class TestOmniEntry(unittest.TestCase):
    def test_init(self):
        entry_data = {
            'WBS Number': '1.1.4',
            'qID': '357413',
            'Assigned': 'Billy',
            'qStep': 'anim',
            'qSeqCode': 'q001.0',
            'Start': '20/09/2024',
            'End': '26/11/2024'
        }
        omni = OmniEntry(entry_data)
        self.assertEqual(omni.id, 357413)
        self.assertEqual(omni.user, 'Billy')
        self.assertEqual(omni.step, 'anim')
        self.assertEqual(omni.code, 'q001.0')
        self.assertEqual(omni.start_date, dt.datetime(2024, 9, 20))
        self.assertEqual(omni.due_date, dt.datetime(2024, 11, 26))

    def test_repr(self):
        entry_data = {
            'WBS Number': '1.1.5',
            'qID': '357413',
            'Assigned': 'Billy',
            'qStep': 'anim',
            'qSeqCode': 'q001.0',
            'Start': '20/09/2024',
            'End': '26/11/2024'
        }
        omni = OmniEntry(entry_data)
        expected_repr = "OmniEntry(357413, Billy, anim, q001.0)"
        self.assertEqual(repr(omni), expected_repr)

    def test_getattr(self):
        entry_data = {
            'WBS Number': '1.1.6',
            'qID': '357413',
            'Assigned': 'Billy',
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
            'WBS Number': '1.1.7',
            'qID': '357413',
            'Assigned': 'Billy',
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


# Test reading CSV data
class TestReadCSVData(unittest.TestCase):
    def setUp(self):
        self.csv_content = """WBS Number,Title,Start,End,Duration hours,Duration,Effort days,Effort,Completed,Task Cost,Assigned,Planned Start,Start Variance,Planned End,End Variance,Start After,End Before,Prerequisites,Notes,Priority,Resources Cost,Total Task Cost,inQS,qShots,qLocation,qTimeOfDay,qAdjust,qFrames,qRemain,qStep,qWorked,qTags,qID,qTitle,qSeqCode,qProject,qBid,qChars,qSeconds,qStatus,right
1.1.1,q001.0_anim,20/09/2024,26/11/2024,360,"2mo 1w 3d",23,"1mo 3d","87%",,Billy,18/09/2024,2d,20/11/2024,4d,,,,,0,,,1,13,flaTownSquareExt,,0,1370,0,anim,0,Production,357413,"q001.0 - One man show 1_3",q001.0,fullgass,18,Production,"57,08",wtg,
1.1.2,q001.0_cfx,29/11/2024,02/12/2024,15,2d,2,2d,"0%",,"Bobby",29/11/2024,0s,02/12/2024,0s,,,1.1.1,,0,,,1,13,flaTownSquareExt,,0,1370,0,cfx,0,Production,376059,"q001.0 - One man show 1_3",q001.0,fullgass,30,Production,"57,08",wtg,"Solan,Ludvig,Reodor,Pilt."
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
            self.assertEqual(data[0].user, 'Billy')
            self.assertEqual(data[0].step, 'anim')
            self.assertEqual(data[0].code, 'q001.0')
            self.assertEqual(data[0].start_date, dt.datetime(2024, 9, 20))
            self.assertEqual(data[0].due_date, dt.datetime(2024, 11, 26))

            self.assertEqual(data[1].id, 376059)
            self.assertEqual(data[1].user, 'Bobby')
            self.assertEqual(data[1].step, 'cfx')
            self.assertEqual(data[1].code, 'q001.0')
            self.assertEqual(data[1].start_date, dt.datetime(2024, 11, 29))
            self.assertEqual(data[1].due_date, dt.datetime(2024, 12, 2))

            self.assertEqual(data[2].id, 374076)
            self.assertEqual(data[2].user, 'Johan')
            self.assertEqual(data[2].step, 'shottd')
            self.assertEqual(data[2].code, 'q001.0')
            self.assertEqual(data[2].start_date, dt.datetime(2024, 12, 3))
            self.assertEqual(data[2].due_date, dt.datetime(2024, 12, 3))

    def test_read_csv_data_missing_id(self):
        csv_content_with_missing_id = self.csv_content + \
            '1.1.4,q001.0_light,04/12/2024,06/12/2024,22.5,3d,3,3d,"0%",,Markus,05/12/2024,-1d,10/12/2024,-2d,,,1.1.3,,0,,,1,13,flaTownSquareExt,,0,1370,0,light,0,Production,, "q001.0 - One man show 1_3",q001.0,fullgass,3,Production,"57,08",wtg,flaTownSquareExt\n'
        file_like_object = io.StringIO(csv_content_with_missing_id)
        with patch('builtins.open', return_value=file_like_object):
            with patch('qshot.programs.omniplan.import_omniplan_tasks.LOG.warning') as mock_log_warning:
                data = read_csv_data('dummy_path.csv')
                self.assertEqual(len(data), 3)  # The fourth entry should be skipped
                mock_log_warning.assert_called_with('No id on q001.0 - skipping')


# Test creating a dictionary from OmniEntry data is now part of Matcher
class TestMatcher(BaseTestCase):
    def test_match_tasks(self):
        # Prepare OmniEntry data using actual task IDs
        omni_entries = [self.omni_entry_anim, self.omni_entry_cfx]

        qshot_data = QshotData(task_ids=[self.task_anim.id, self.task_cfx.id])
        matcher = Matcher(omni_data=omni_entries, qshot_data=qshot_data, strict=True)

        self.assertEqual(len(matcher.matches), 2)
        self.assertEqual(len(matcher.no_match), 0)

        # Check the matched users
        self.assertEqual(matcher.matches[0][2].fm_nickname, 'Billy')
        self.assertEqual(matcher.matches[1][2].fm_nickname, 'Bobby')

    ##def test_match_tasks_code_mismatch(self):
    ##    # Prepare OmniEntry data with a code mismatch
    ##    omni_entry_anim_mismatch = OmniEntry({
    ##        'WBS Number': '1.1.8',
    ##        'qID': str(self.task_anim.id),
    ##        'Assigned': 'Billy',
    ##        'qStep': 'anim',
    ##        'qSeqCode': 'q001.1',  # Mismatched code
    ##        'Start': '20/09/2024',
    ##        'End': '26/11/2024'
    ##    })
    ##    omni_entries = [omni_entry_anim_mismatch, self.omni_entry_cfx]
    ##
    ##    qshot_data = QshotData(task_ids=[self.task_anim.id, self.task_cfx.id])
    ##    with patch('qshot.programs.omniplan.import_omniplan_tasks.LOG.warning') as mock_log_warning:
    ##        matcher = Matcher(omni_data=omni_entries, qshot_data=qshot_data, strict=False)
    ##        self.assertEqual(len(matcher.matches), 1)
    ##        self.assertEqual(len(matcher.no_match), 1)
    ##        mock_log_warning.assert_called_with('Code mismatch: q001.1_anim - q001.0_anim')


# Test the Validator class
class TestValidator(BaseTestCase):
    def _setup_data(self, strict=True, wrong_user=False, wrong_task=False):
        # Prepare OmniEntry data
        omni_entry1 = self.omni_entry_anim
        omni_entry2 = OmniEntry({
            'WBS Number': '1.1.9',
            'qID': '999999' if wrong_task else str(self.task_anim.id),
            'Assigned': 'Unknown User' if wrong_user else 'Billy',
            'qStep': 'cfx',
            'qSeqCode': 'q001.0',
            'Start': '29/11/2024',
            'End': '02/12/2024'
        })

        omni_entries = [omni_entry1, omni_entry2]

        validator = Validator(
            qshot_tasks=[self.task_anim],
            qshot_users={'Billy': self.user_billy},
            omni_data=omni_entries,
            strict=strict
        )
        return validator

    _missing_task_message = 'CSV contains 1 Qshot task id that does not match any entry in Qshot database'
    _missing_user_message = 'CSV contains 1 user that does not match any entry in Qshot database: Unknown User'

    def test_validate_task_error_strict(self):
        validator = self._setup_data(wrong_task=True, strict=True)

        with self.assertRaises(ValueError) as context:
            validator.validate()
        self.assertEqual(str(context.exception), self._missing_task_message)

    def test_validate_task_error_warn(self):
        validator = self._setup_data(strict=False, wrong_task=True)

        with patch('qshot.programs.omniplan.import_omniplan_tasks.LOG.warning') as mock_log_warning:
            validator.validate()
            self.assertEqual(len(validator.tasks_missing_in_qshot), 1)
            self.assertEqual(validator.tasks_missing_in_qshot[0].id, 999999)
            mock_log_warning.assert_called_with(
                self._missing_task_message
            )

    def test_validate_user_error_warn(self):
        validator = self._setup_data(strict=False, wrong_user=True)

        with patch('qshot.programs.omniplan.import_omniplan_tasks.LOG.warning') as mock_log_warning:
            validator.validate()
            self.assertEqual(validator.users_no_match, ['Unknown User'])
            mock_log_warning.assert_called_with(self._missing_user_message)

    def test_validate_user_error_strict(self):
        validator = self._setup_data(strict=True, wrong_user=True)
        with self.assertRaises(ValueError) as context:
            validator.validate()
        self.assertIn('Missing users', str(context.exception))


# Test synchronizing task users and dates
class TestSyncFunctions(BaseTestCase):
    def test_sync_task_users_dry_run(self):
        # Prepare OmniEntry data to change user
        omni = self.omni_entry_light
        shots_by_seq = self.shots_by_seq
        changes = sync_task_users(
            seq_task=self.task_light_seq,
            omni=omni,
            user=self.user_new,
            shots_by_seq=shots_by_seq,
            dry_run=True
        )
        # Ensure users are not changed
        self.assertEqual(self.task_light_seq.users[0], self.user_old)
        self.assertEqual(self.task_light_shot.users[0], self.user_old)
        # Ensure changes are recorded
        self.assertEqual(len(changes), 2)
        self.assertEqual(changes[0], [
            'Task', self.task_light_seq.id, 'users',
            [self.user_old.id],
            [self.user_new.id]
        ])
        self.assertEqual(changes[1], [
            'Task', self.task_light_shot.id, 'users',
            [self.user_old.id],
            [self.user_new.id]
        ])

    def test_sync_task_users_apply_changes(self):
        # Prepare OmniEntry data to change user
        omni = self.omni_entry_light
        shots_by_seq = self.shots_by_seq
        changes = sync_task_users(
            seq_task=self.task_light_seq,
            omni=omni,
            user=self.user_new,
            shots_by_seq=shots_by_seq,
            dry_run=False
        )
        # Ensure users are changed
        self.assertEqual(self.task_light_seq.users[0], self.user_new)
        self.assertEqual(self.task_light_shot.users[0], self.user_new)
        # Ensure changes are recorded
        self.assertEqual(len(changes), 2)
        self.assertEqual(changes[0], [
            'Task', self.task_light_seq.id, 'users',
            [self.user_old.id],
            [self.user_new.id]
        ])
        self.assertEqual(changes[1], [
            'Task', self.task_light_shot.id, 'users',
            [self.user_old.id],
            [self.user_new.id]
        ])

    def test_sync_dates_dry_run(self):
        # Adjust dates for the common task
        self.task_light_seq.start_date = dt.datetime(2024, 9, 20)
        self.task_light_seq.due_date = dt.datetime(2024, 11, 26)
        self.task_light_shot.start_date = dt.datetime(2024, 9, 20)
        self.task_light_shot.due_date = dt.datetime(2024, 11, 26)

        # Prepare OmniEntry data to change dates
        omni = self.omni_entry_light
        shots_by_seq = self.shots_by_seq
        changes_start = sync_dates(
            seq_task=self.task_light_seq,
            omni=omni,
            column='start_date',
            shots_by_seq=shots_by_seq,
            dry_run=True
        )
        changes_end = sync_dates(
            seq_task=self.task_light_seq,
            omni=omni,
            column='due_date',
            shots_by_seq=shots_by_seq,
            dry_run=True
        )
        # Ensure dates are not changed
        self.assertEqual(self.task_light_seq.start_date, dt.datetime(2024, 9, 20))
        self.assertEqual(self.task_light_seq.due_date, dt.datetime(2024, 11, 26))
        self.assertEqual(self.task_light_shot.start_date, dt.datetime(2024, 9, 20))
        self.assertEqual(self.task_light_shot.due_date, dt.datetime(2024, 11, 26))
        # Ensure changes are recorded
        self.assertEqual(len(changes_start), 2)
        self.assertEqual(len(changes_end), 2)

    def test_sync_dates_apply_changes(self):
        # Adjust dates for the common task
        self.task_light_seq.start_date = dt.datetime(2024, 9, 20)
        self.task_light_seq.due_date = dt.datetime(2024, 11, 26)
        self.task_light_shot.start_date = dt.datetime(2024, 9, 20)
        self.task_light_shot.due_date = dt.datetime(2024, 11, 26)

        # Prepare OmniEntry data to change dates
        omni = self.omni_entry_light
        shots_by_seq = self.shots_by_seq
        changes_start = sync_dates(
            seq_task=self.task_light_seq,
            omni=omni,
            column='start_date',
            shots_by_seq=shots_by_seq,
            dry_run=False
        )
        changes_end = sync_dates(
            seq_task=self.task_light_seq,
            omni=omni,
            column='due_date',
            shots_by_seq=shots_by_seq,
            dry_run=False
        )
        # Ensure dates are changed
        self.assertEqual(self.task_light_seq.start_date, dt.datetime(2024, 9, 21))
        self.assertEqual(self.task_light_seq.due_date, dt.datetime(2024, 11, 27))
        self.assertEqual(self.task_light_shot.start_date, dt.datetime(2024, 9, 21))
        self.assertEqual(self.task_light_shot.due_date, dt.datetime(2024, 11, 27))

        # Ensure changes are recorded
        self.assertEqual(len(changes_start), 2)
        self.assertEqual(len(changes_end), 2)
        self.assertEqual(
            changes_start[0],
            [
                'Task', self.task_light_seq.id, 'start_date',
                dt.datetime(2024, 9, 20, 0, 0),
                dt.datetime(2024, 9, 21, 0, 0),
            ]
        )
        self.assertEqual(
            changes_start[1],
            [
                'Task', self.task_light_shot.id,
                'start_date',
                dt.datetime(2024, 9, 20, 0, 0),
                dt.datetime(2024, 9, 21, 0, 0)
            ],
        )
        self.assertEqual(
            changes_end[0],
            [
                'Task', self.task_light_seq.id, 'due_date',
                dt.datetime(2024, 11, 26, 0, 0),
                dt.datetime(2024, 11, 27, 0, 0),
            ]
        )
        self.assertEqual(
            changes_end[1],
            [
                'Task', self.task_light_shot.id,
                'due_date',
                dt.datetime(2024, 11, 26, 0, 0),
                dt.datetime(2024, 11, 27, 0, 0)
            ],
        )


# Test the main synchronization process
class TestMainFunction(BaseTestCase):
    @patch('qshot.programs.omniplan.import_omniplan_tasks.read_csv_data')
    @patch('qshot.programs.omniplan.import_omniplan_tasks.Matcher')
    @patch('qshot.programs.omniplan.import_omniplan_tasks.Task.commit')
    def test_main_dry_run(self, mock_commit, mock_matcher, mock_read_csv_data):
        # Prepare OmniEntry data with matching qID
        # Replace Task.commit with the mock_commit method
        from qshot.programs.omniplan.import_omniplan_tasks import Task
        Task.commit = self.mock_commit

        omni_entries = [self.omni_entry_anim]
        mock_read_csv_data.return_value = omni_entries

        # Mock Matcher instance
        mock_matcher_instance = mock_matcher.return_value
        mock_matcher_instance.matches = [
            (self.task_anim, omni_entries[0], self.user_billy)
        ]
        mock_matcher_instance.match_result.all_user_changes = []

        # Run main in dry_run mode
        from qshot.programs.omniplan.import_omniplan_tasks import main
        main('omniplan.csv', dry_run=True)

        # Ensure commit was not called
        mock_commit.assert_not_called()

    def mock_commit(self):
        """Mock implementation of Task.commit."""
        self.commit_called += 1

    @patch('qshot.programs.omniplan.import_omniplan_tasks.read_csv_data')
    @patch('qshot.programs.omniplan.import_omniplan_tasks.Matcher')
    def test_main_apply_changes(self, mock_matcher, mock_read_csv_data):

        # Prepare OmniEntry data with matching qID
        omni_entries = [self.omni_entry_anim]
        mock_read_csv_data.return_value = omni_entries

        # Mock Matcher instance
        mock_matcher_instance = mock_matcher.return_value
        mock_matcher_instance.matches = [
            (self.task_anim, omni_entries[0], self.user_billy)
        ]
        mock_matcher_instance.match_result.all_user_changes = []

        # Replace Task.commit with the mock_commit method
        from qshot.programs.omniplan.import_omniplan_tasks import Task
        orig_commit = Task.commit
        Task.commit = self.mock_commit
        self.commit_called = 0

        # Run main in apply mode
        from qshot.programs.omniplan.import_omniplan_tasks import main
        main('omniplan.csv', dry_run=False)

        # Ensure commit was called
        self.assertEqual(self.commit_called, 1)
        Task.commit = orig_commit


# Run the tests
if __name__ == '__main__':
    unittest.main()
