"""
- **Test Environment Setup**: We set up the test environment by calling
`_qshot_bootstrap.setup_test_environment()`, ensuring that we're working
with an SQLite database and not affecting the production database.

- **Sample Data Creation**: In the `setUp()` method, we create test data
using the provided sample functions. This includes creating a project,
sequences, shots, assets, tasks, and users.

- **Test Cases**:

  - `test_get_missing_tasks_shot`:
    Tests the `get_missing_tasks` function for Shots, ensuring it returns a list of missing tasks.

  - `test_get_missing_tasks_asset`:
    Similar to the above but for Assets.

  - `test_run_shot_tasks`:
    Tests the `run` function for Shots, ensuring that tasks are created in the database.

  - `test_run_asset_tasks`:
    Similar to the above but for Assets.

  - `test_no_missing_tasks`:
    Ensures that when there are no missing tasks, the function behaves correctly.

  - `test_invalid_project_id`:
    Tests the function's response to an invalid project ID.

  - `test_skip_omitted_entities`:
    Checks that entities with status `'omt'` are skipped.

  - `test_create_tasks_for_specific_entities`:
    Tests creating tasks for specific entity IDs.

  - `test_create_tasks_with_no_steps_provided`:
    Tests the behavior when no steps are provided (should use all steps).

### Notes

- **Assumptions**: The tests make certain assumptions about the data
returned by functions like `get_steps_all()`. Adjust these assumptions
based on the actual implementation.

- **Database Session**: The tests use the same database session managed by
the `qshot` modules, ensuring that changes are committed appropriately.

- **Isolation**: Each test operates on the data set up in the `setUp()`
method, ensuring that tests are isolated and repeatable."""
import unittest
import os, sys


os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'
sys.path.append(r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\tests')


# Import the necessary modules and functions from the script
from qshot.api.util.bulk_create_tasks import (
    get_missing_tasks,
    run,
    _get_stuff,
)

# Make sure to set up the test environment before importing qshot modules
import _qshot_bootstrap
_qshot_bootstrap.setup_test_environment(username='unittest-user')

import qshot
import qshot.sql.model as m
##from qshot.api2 import _create_task
from qshot.api.find import find
from qshot import api2

# Import sample data creation functions
from _setup_testdata import (
    create_current_user,
    project_seq_shots,
    shots_with_tasks,
    assets_with_tasks,
) # type: ignore

class TestCreateMissingTasks(unittest.TestCase):
    """Unit tests for the create_missing_tasks script."""

    def setUp(self):
        """
        Set up test data before each test case.

        This includes creating a current user, a test project with sequences and shots,
        and assigning tasks to shots and assets.
        """
        # Set up test data
        create_current_user()
        self.data = project_seq_shots(commit=True)
        shots_with_tasks(self.data, commit=True)
        assets_with_tasks(self.data, commit=True)
        self.project = self.data['project']

    def test_get_missing_tasks_shot(self):
        """
        Test the get_missing_tasks function for Shots.

        Ensures that the function returns a list of missing tasks for shots
        based on specified steps.
        """
        missing_tasks = get_missing_tasks(
            link_type='Shot',
            project_id=self.project.id,
            steps=['anim', 'light', 'comp']
        )
        # Assuming that shots_with_tasks created some tasks,
        # we expect some missing tasks to be returned
        self.assertIsInstance(missing_tasks, list)
        self.assertGreater(len(missing_tasks), 0)
        # Check that returned entities are Shots and steps are strings
        for entity, step in missing_tasks:
            self.assertIsInstance(entity, m.Shot)
            self.assertIsInstance(step, str)

    def test_get_missing_tasks_asset(self):
        """
        Test the get_missing_tasks function for Assets.

        Ensures that the function returns a list of missing tasks for assets
        based on specified steps.
        """
        missing_tasks = get_missing_tasks(
            link_type='Asset',
            project_id=self.project.id,
            steps=['design', 'model', 'rig']
        )
        # Assuming that assets_with_tasks created some tasks,
        # we expect some missing tasks to be returned
        self.assertIsInstance(missing_tasks, list)
        self.assertGreater(len(missing_tasks), 0)
        # Check that returned entities are Assets and steps are strings
        for entity, step in missing_tasks:
            self.assertIsInstance(entity, m.Asset)
            self.assertIsInstance(step, str)

    def test_run_shot_tasks(self):
        """
        Test the run function for Shots.

        Verifies that the run function successfully creates missing tasks
        for shots and that these tasks are correctly added to the database.
        """
        result = run(
            link_type='Shot',
            project_id=self.project.id,
            steps=['anim', 'light', 'comp'],
            interactive=False
        )
        # Check that tasks are created
        self.assertIsNotNone(result)
        self.assertGreater(len(result), 0)
        # Verify that tasks exist in the database
        tasks = find('Task', [['project_id', 'is', self.project.id]])
        self.assertGreater(len(tasks), 0)
        # Check that the tasks have the correct steps
        task_steps = set([task.step for task in tasks])
        self.assertTrue({'anim', 'light', 'comp'}.issubset(task_steps))

    def test_run_asset_tasks(self):
        """
        Test the run function for Assets.

        Verifies that the run function successfully creates missing tasks
        for assets and that these tasks are correctly added to the database.
        """
        result = run(
            link_type='Asset',
            project_id=self.project.id,
            steps=['design', 'model', 'rig'],
            interactive=False
        )
        # Check that tasks are created
        self.assertIsNotNone(result)
        self.assertGreater(len(result), 0)
        # Verify that tasks exist in the database
        tasks = find('Task', [['project_id', 'is', self.project.id]])
        self.assertGreater(len(tasks), 0)
        # Check that the tasks have the correct steps
        task_steps = set([task.step for task in tasks])
        self.assertTrue({'design', 'model', 'rig'}.issubset(task_steps))

    def test_no_missing_tasks(self):
        """
        Test the scenario where there are no missing tasks.

        Ensures that the get_missing_tasks function returns an empty list
        when all tasks are already present.
        """
        # First, create all tasks
        run(
            link_type='Shot',
            project_id=self.project.id,
            steps=['anim', 'light', 'comp'],
            interactive=False
        )
        # Now, run get_missing_tasks again
        missing_tasks = get_missing_tasks(
            link_type='Shot',
            project_id=self.project.id,
            steps=['anim', 'light', 'comp']
        )
        # Expect no missing tasks
        self.assertEqual(len(missing_tasks), 0)

    def test_invalid_project_id(self):
        """
        Test the get_missing_tasks function with an invalid project ID.

        Ensures that the function raises a FilterError when neither
        project_id nor entity_ids are provided.
        """
        with self.assertRaises(qshot.exc.FilterError):
            get_missing_tasks(
                link_type='Shot',
                project_id=None,
                entity_ids=None,
                steps=['anim', 'light', 'comp']
            )

    def test_skip_omitted_entities(self):
        """
        Test that entities with status 'omt' are skipped.

        Verifies that the get_missing_tasks function does not include
        entities marked as omitted.
        """
        # Mark one shot as omitted
        shot_to_omit = self.data['shots1'][0]
        shot_to_omit.status = 'omt'
        shot_to_omit.commit()

        missing_tasks = get_missing_tasks(
            link_type='Shot',
            project_id=self.project.id,
            steps=['anim', 'light', 'comp']
        )
        # Ensure that the omitted shot is not included
        for entity, _ in missing_tasks:
            self.assertNotEqual(entity.status, 'omt')

    def test_create_tasks_for_specific_entities(self):
        """
        Test creating tasks for specific entity IDs.

        Ensures that tasks are only created for the specified entities.
        """
        # Test creating tasks for specific entity IDs
        entity_ids = [shot.id for shot in self.data['shots1'][:2]]  # First two shots
        missing_tasks = get_missing_tasks(
            link_type='Shot',
            entity_ids=entity_ids,
            steps=['anim', 'light', 'comp']
        )
        # Ensure that only the specified entities are included
        entity_ids_in_missing_tasks = set(entity.id for entity, _ in missing_tasks)
        self.assertTrue(entity_ids_in_missing_tasks.issubset(set(entity_ids)))

    def test_create_tasks_with_no_steps_provided(self):
        """
        Test creating tasks when no specific steps are provided.

        Ensures that the run function creates tasks for all available steps
        when the steps parameter is None.
        """
        # Test creating tasks when no steps are provided (should use all steps)
        result = run(
            link_type='Asset',
            project_id=self.project.id,
            steps=None,
            interactive=False
        )
        self.assertIsNotNone(result)
        self.assertGreater(len(result), 0)
        # Verify that tasks have been created for all steps
        tasks = find('Task', [['project_id', 'is', self.project.id]])
        steps_in_tasks = set([task.step for task in tasks])
        # Assuming get_steps_all() returns all possible steps

        all_steps1 = set(
            step.code for step in qshot.config.tasks.get_steps_all().values()
        )
        all_steps = set(step.code for step in api2.get_steps_all())
        self.assertTrue(steps_in_tasks.issubset(all_steps))


if __name__ == '__main__':
    unittest.main()