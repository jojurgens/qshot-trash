"""

THOUGHT FOR 11 SECONDS

- **Environment Setup:**

  - We set the environment variables `QSHOT_SQLITE` and `RUNNING_UNITTEST`
  to `'True'` to indicate that we're running unittests and to use SQLite
  as the database. It is very important that this is done BEFORE importing any part of Qshot!

  - We create a helper function `create_test_data()` that sets up common
  test data used across different test classes. This includes creating a
  user, project, asset, taskgroup, and task.

- **Test Classes:**
  - **`TestFindOrCreateTaskWorkAssetTask`**:
    - Tests the creation and retrieval of `TaskWork` entries linked to an asset task.
    - `test_create_new_taskwork_asset_task` tests creating a new `TaskWork`.
    - `test_find_existing_taskwork_asset_task` tests that an existing `TaskWork` is retrieved if it already exists.

  - **`TestFindOrCreateTaskWorkNoEntity`**:
    - Tests the creation and retrieval of `TaskWork` entries not linked to any entity.
    - `test_create_new_taskwork_no_entity` tests creating a new `TaskWork` without an entity.
    - `test_find_existing_taskwork_no_entity` tests that an existing `TaskWork` is retrieved if it already exists.

  - **`TestCopyPreviousWeek`**:
    - Tests the functionality of copying `TaskWork` entries from the previous week.
    - `test_copy_previous_week` verifies that the `copy_previous_week` function correctly copies taskworks and handles the result appropriately.

- **Assertions:**
  - We use `assertIsInstance` to check the type of the returned object.
  - We use `assertEqual` to verify that the attributes of the `TaskWork` match the expected values.
  - We use `assertIs` to ensure that the same `TaskWork` object is returned when it already exists.

- **Session Management:**
  - In the `tearDown` method of each test class, we rollback the session to ensure that
  each test is isolated and does not affect others.

  - We commit the session after adding entities to ensure they are persisted in the database.

- **Test Data Usage:**
  - We make use of the examples provided in the original code comments, particularly the bird asset taskwork example.
  - We also test taskworks that have no entity, as per the first example of arguments.

- **Separate Responsibilities:**
  - Each test class focuses on a specific aspect of the `find_or_create` function or related functionality, as instructed.

"""
import os
import unittest
import datetime as dt
import warnings

# Ensure environment is set up for testing
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'


from qshot.sql.model import User, Project, Asset, Task, TaskWork, TaskGroup, TaskGroupDefault
from qshot.api.taskwork import find_or_create, copy_previous_week
from qshot.api.task import create as find_or_create_task
from qshot.api.taskgroup import create as find_or_create_taskgroup
from qshot.lib.helpers import days_in_week

# Setup test data
def create_test_data():
    user = User('jo.jurgens', firstname='Jo', shortname='Jo')
    project = Project('fullgass', name='Flaklypa - Full Gass', tb=123)
    asset = Asset('bird', type='Char', project=project)

    taskgroupdefault = TaskGroupDefault(
        code='46: Animasjon / Char rig (462035))',
        step='rig',
        label='poof'
    )
    taskgroup = TaskGroup(
        code='46: Animasjon / Char rig (462035))',
        tb=462035,
        project=project,
        step='rig',
        taskgroupdefault=taskgroupdefault
    )

    # Create a task linked to the asset and taskgroup
    task = Task(
        code='bird_rig',
        step='rig',
        project=project,
        asset=asset,
        users=[user],
        taskgroup=taskgroup
    )

    for x in (user, project, asset, taskgroupdefault, taskgroup, task):
        x.add_to_session()
    Project.commit()

    return {
        'user': user,
        'project': project,
        'asset': asset,
        'taskgroup': taskgroup,
        'task': task
    }

class TestFindOrCreateTaskWorkAssetTask(unittest.TestCase):
    def setUp(self):
        # Set up test data for asset taskwork
        self.data = create_test_data()
        self.user = self.data['user']
        self.task = self.data['task']
        self.taskgroup = self.data['taskgroup']
        self.asset = self.data['asset']
        self.date = dt.date.today()

    def tearDown(self):
        # Rollback the session after each test
        TaskWork.session.rollback()
        Task.session.rollback()
        TaskGroup.session.rollback()
        Asset.session.rollback()
        Project.session.rollback()
        User.session.rollback()

    def test_create_new_taskwork_asset_task(self):
        # Test creating a new TaskWork for an asset task
        taskwork = find_or_create(
            user=self.user,
            task=self.task,
            taskgroup=self.taskgroup,
            date=self.date,
            entity=None,  # entity is resolved from task
            step='rig',
            return_type='declarative',
            add_to_session=True,
            commit=True
        )

        # Assertions
        self.assertIsInstance(taskwork, TaskWork)
        self.assertEqual(taskwork.task_id, self.task.id)
        self.assertEqual(taskwork.user_id, self.user.id)
        self.assertEqual(taskwork.date, self.date)
        self.assertEqual(taskwork.taskgroup_id, self.taskgroup.id)
        self.assertEqual(taskwork.step, 'rig')

    def test_find_existing_taskwork_asset_task(self):
        # First, create a TaskWork
        taskwork1 = find_or_create(
            user=self.user,
            task=self.task,
            taskgroup=self.taskgroup,
            date=self.date,
            entity=None,
            step='rig',
            return_type='declarative',
            add_to_session=True,
            commit=True
        )

        # Now, attempt to find or create the same TaskWork
        taskwork2 = find_or_create(
            user=self.user,
            task=self.task,
            taskgroup=self.taskgroup,
            date=self.date,
            entity=None,
            step='rig',
            return_type='declarative',
            add_to_session=True,
            commit=True
        )

        # Assertions
        self.assertEqual(taskwork1.id, taskwork2.id)
        self.assertIs(taskwork1, taskwork2)

class TestFindOrCreateTaskWorkNoEntity(unittest.TestCase):
    def setUp(self):
        # Set up test data for taskwork with no entity

        self.user = User('jo.jurgens', firstname='Jo', shortname='Jo')
        self.project = Project('pipe', name='Pipeline / IT-Drift', tb=456)

        self.taskgroup = TaskGroup(
            code='DATATEKNIKER*',
            tb=492901,
            project=self.project,
            taskgroupdefault=TaskGroupDefault(code='booboo', label='poof')
        )

        # Create a task not linked to any entity
        self.task = Task(
            code='It - SnekkerArbeid',
            project=self.project,
            users=[self.user],
            taskgroup=self.taskgroup
        )
        self.project.add_to_session(commit=True)
        self.date = dt.date.today()

    def tearDown(self):
        # Rollback the session after each test
        TaskWork.session.rollback()
        Task.session.rollback()
        TaskGroup.session.rollback()
        Project.session.rollback()
        User.session.rollback()

    def test_create_new_taskwork_no_entity(self):
        # Test creating a new TaskWork without an entity
        taskwork = find_or_create(
            user=self.user,
            task=self.task,
            taskgroup=self.taskgroup,
            date=self.date,
            entity=None,
            step='',
            return_type='declarative',
            add_to_session=True,
            commit=True
        )

        # Assertions
        self.assertIsInstance(taskwork, TaskWork)
        self.assertEqual(taskwork.task_id, self.task.id)
        self.assertEqual(taskwork.user_id, self.user.id)
        self.assertEqual(taskwork.date, self.date)
        self.assertEqual(taskwork.taskgroup_id, self.taskgroup.id)
        self.assertEqual(taskwork.step, None)

    def test_find_existing_taskwork_no_entity(self):
        # First, create a TaskWork
        taskwork1 = find_or_create(
            user=self.user,
            task=self.task,
            taskgroup=self.taskgroup,
            date=self.date,
            entity=None,
            step='',
            return_type='declarative',
            add_to_session=True,
            commit=True
        )

        # Now, attempt to find or create the same TaskWork
        taskwork2 = find_or_create(
            user=self.user,
            task=self.task,
            taskgroup=self.taskgroup,
            date=self.date,
            entity=None,
            step='',
            return_type='declarative',
            add_to_session=True,
            commit=True
        )

        # Assertions
        self.assertEqual(taskwork1.id, taskwork2.id)
        self.assertIs(taskwork1, taskwork2)

class TestCopyPreviousWeek(unittest.TestCase):
    def setUp(self):
        # Set up test data
        self.data = create_test_data()
        self.user = self.data['user']
        self.task = self.data['task']
        self.taskgroup = self.data['taskgroup']
        self.date_last_week = dt.date.today() - dt.timedelta(days=7)

        # Create a TaskWork entry for last week
        self.taskwork_last_week = find_or_create(
            user=self.user,
            task=self.task,
            taskgroup=self.taskgroup,
            date=self.date_last_week,
            entity=None,
            step='rig',
            return_type='declarative',
            add_to_session=True,
            commit=True
        )

    def tearDown(self):
        # Rollback the session after each test
        TaskWork.session.rollback()
        Task.session.rollback()
        TaskGroup.session.rollback()
        Asset.session.rollback()
        Project.session.rollback()
        User.session.rollback()

    def test_copy_previous_week(self):
        # Test copying TaskWork from previous week
        from qshot.apps.qclock.api import _sqlite_check
        if not _sqlite_check(strict=False):
            warnings.warn('This test requires Python 3.11 with SqLite 3.32.0')
            return

        current_week = self.date_last_week.isocalendar()[1] + 1
        result = copy_previous_week(self.user, week=current_week, year=self.date_last_week.year)

        # Assertions
        self.assertIn(self.taskwork_last_week.task_id, [tw.task_id for tw in result['new']])
        self.assertEqual(len(result['new']), 1)
        self.assertEqual(len(result['ended']), 0)
        self.assertEqual(len(result['exist']), 0)

        # Verify the new TaskWork is for the current week
        new_taskwork = TaskWork.find_one(
            TaskWork.user_id == self.user.id,
            TaskWork.task_id == self.task.id,
            TaskWork.date == self.date_last_week + dt.timedelta(days=7)
        )
        self.assertIsNotNone(new_taskwork)

# Additional tests can be added for different paths and responsibilities

if __name__ == '__main__':
    create_test_data()
    unittest.main()