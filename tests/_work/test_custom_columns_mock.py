"""

The provided tests use mocking to replace SQLAlchemy objects and database
interactions. By setting up the mocks in the `setUp` method, we avoid
repeating the same mock declarations in each test method. This approach
allows us to focus on testing the logic of the `custom_columns` module
without relying on the actual database implementation.

**Explanation:**

- **Test Classes with Mocks:**
  - `TestGetSchemaWithMocking`:
     Tests the `get_schema` function using mocks for `resolve_one`, `ColumnSchemaCache`,
     `ColumnSchema`, and `ProjectCache.get`.
  - `TestSetValueWithMocking`:
     Tests the `set_value` function using mocks for `resolve_one` and `CustomColumn`.
  - `TestFetchWithMocking`:
     Tests the `fetch` function using mocks for `_gui_find`, `ColumnSchemaCache`,
     and `ProjectCache.get`.
  - `TestGetColumnNameWithMocking`:
     Tests the `get_column_name` function, which doesn't require database interactions.
  - `TestEdgeCasesWithMocking`:
     Tests edge cases and error handling in the `custom_columns` module.

- **Avoiding Repetition:**
  - Mocks are set up in the `setUp` method of each test class, avoiding the need
     o declare the same mocks as decorators on every test method.
  - The `tearDown` method ensures that all patches are stopped after each test.

- **Mocking Strategy:**
  - **`resolve_one`**:
     Mocked to return predefined entities or schemas based on the arguments.
  - **`ColumnSchemaCache`**:
     Mocked to simulate cache behavior and return predefined schemas.
  - **`CustomColumn`**:
     Mocked to track instantiation and method calls without interacting with the database.
  - **`_gui_find`**:
     Mocked to simulate database queries and return predefined custom column data.


"""

import os, sys
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

sys.path.insert(0, '..')
from tests import _setup_testdata
_setup_testdata.create_current_user()
sys.path.pop(0)


import unittest
from unittest.mock import patch, Mock, MagicMock
from qshot.api import custom_columns
from qshot.sql import model
from qshot.core.exceptions import SchemaError, ArgumentError, SchemaError, FindOneError
import datetime

class TestGetSchemaWithMocking(unittest.TestCase):
    """Test the get_schema function using mocks to replace SQLAlchemy objects."""

    def setUp(self):
        # Mock the cache and database interactions
        self.patcher_resolve_one = patch('qshot.api.custom_columns.resolve_one')
        self.patcher_cache_ProjectCache_get = patch('qshot.api.cache.ProjectCache.get')
        self.patcher_ColumnSchemaCache = patch('qshot.api.custom_columns.ColumnSchemaCache')
        self.patcher_ColumnSchema = patch('qshot.sql.model.ColumnSchema')

        self.mock_resolve_one = self.patcher_resolve_one.start()
        self.mock_ProjectCache_get = self.patcher_cache_ProjectCache_get.start()
        self.mock_ColumnSchemaCache = self.patcher_ColumnSchemaCache.start()
        self.mock_ColumnSchema = self.patcher_ColumnSchema.start()

        # Mock project
        self.mock_project = Mock()
        self.mock_project.code = 'myproject'
        self.mock_project.id = 1
        self.mock_ProjectCache_get.return_value = self.mock_project

        # Mock schema cache
        self.mock_schema = Mock()
        self.mock_schema.code = 'myproject/Shot/my_column'
        self.mock_schema.datatype = 'str'
        self.mock_ColumnSchemaCache.get.return_value = self.mock_schema

    def tearDown(self):
        self.patcher_resolve_one.stop()
        self.patcher_cache_ProjectCache_get.stop()
        self.patcher_ColumnSchemaCache.stop()
        self.patcher_ColumnSchema.stop()

    def test_get_existing_schema(self):
        """Test retrieving an existing schema using mocks."""
        project = 'MyProject'
        link_type = 'Shot'
        code = 'my_column'

        # Call get_schema
        schema = custom_columns.get_schema(project, link_type, code)

        # Assertions
        self.mock_ProjectCache_get.assert_called_with(project)
        expected_code = 'myproject/Shot/my_column'
        self.mock_ColumnSchemaCache.get.assert_called_with(
            link_type, self.mock_project, expected_code, return_dict=False)
        self.assertEqual(schema, self.mock_schema)

    def test_create_missing_schema(self):
        """Test creating a new schema when it doesn't exist, using mocks."""
        # Simulate no existing schema
        self.mock_ColumnSchemaCache.get.return_value = None

        # Mock ColumnSchema constructor
        mock_new_schema = Mock()
        self.mock_ColumnSchema.return_value = mock_new_schema

        project = 'MyProject'
        link_type = 'Shot'
        code = 'new_column'
        datatype = 'str'

        # Call get_schema with create_missing=True
        schema = custom_columns.get_schema(
            project, link_type, code, datatype=datatype, create_missing=True)

        # Assertions
        self.mock_ProjectCache_get.assert_called_with(project)
        expected_code = 'myproject/Shot/new_column'
        self.mock_ColumnSchemaCache.get.assert_called_with(
            link_type, self.mock_project, expected_code, return_dict=False)
        self.mock_resolve_one.assert_called_with('Project', self.mock_project)
        self.mock_ColumnSchema.assert_called()
        self.assertEqual(schema, mock_new_schema)
        mock_new_schema.add_to_session.assert_called_with(True)
        self.mock_ColumnSchemaCache.clear.assert_called()

    def test_create_missing_schema_without_datatype(self):
        """Test error when creating new schema without datatype, using mocks."""
        self.mock_ColumnSchemaCache.get.return_value = None
        project = 'MyProject'
        link_type = 'Shot'
        code = 'new_column'

        with self.assertRaises(ArgumentError):
            custom_columns.get_schema(
                project, link_type, code, create_missing=True)

    def test_get_nonexistent_schema_no_create(self):
        """Test error when schema doesn't exist and create_missing=False, using mocks."""
        self.mock_ColumnSchemaCache.get.return_value = None
        project = 'MyProject'
        link_type = 'Shot'
        code = 'nonexistent_column'

        with self.assertRaises(SchemaError):
            custom_columns.get_schema(
                project, link_type, code, create_missing=False)

    def test_get_schema_unknown_columns(self):
        """Test error when unknown columns are passed, using mocks."""
        self.mock_ColumnSchemaCache.get.return_value = None
        self.mock_ColumnSchema.columns.return_value = ['link_type', 'code', 'name', 'datatype', 'project']
        project = 'MyProject'
        link_type = 'Shot'
        code = 'new_column'
        datatype = 'str'

        with self.assertRaises(SchemaError):
            custom_columns.get_schema(
                project, link_type, code, datatype=datatype,
                create_missing=True, unknown_arg='value')

class TestSetValueWithMocking(unittest.TestCase):
    """Test the set_value function using mocks to replace SQLAlchemy objects."""

    def setUp(self):
        # Mock resolve_one and CustomColumn
        self.patcher_resolve_one = patch('qshot.api.custom_columns.resolve_one')
        self.patcher_CustomColumn = patch('qshot.sql.model.CustomColumn')

        self.mock_resolve_one = self.patcher_resolve_one.start()
        self.mock_CustomColumn = self.patcher_CustomColumn.start()

        # Mock entity
        self.mock_entity = Mock()
        self.mock_entity.entity_type = 'Shot'
        self.mock_entity.id = 1
        self.mock_entity.custom_columns = []

        # Mock schema
        self.mock_schema = Mock()
        self.mock_schema.code = 'myproject/Shot/my_column'
        self.mock_schema.datatype = 'str'

        # Configure resolve_one to return the entity or schema
        def resolve_one_side_effect(entity_type, value):
            if entity_type == 'Shot':
                return self.mock_entity
            elif entity_type == 'ColumnSchema':
                return self.mock_schema
            else:
                return None

        self.mock_resolve_one.side_effect = resolve_one_side_effect

    def tearDown(self):
        self.patcher_resolve_one.stop()
        self.patcher_CustomColumn.stop()

    def test_set_value_new_custom_column(self):
        """Test setting a value on an entity without existing CustomColumn, using mocks."""
        value = 'Test Value'

        # Call set_value
        custom_columns.set_value(self.mock_entity, self.mock_schema, value, resolved=False)

        # Assertions
        self.mock_resolve_one.assert_any_call('Shot', self.mock_entity)
        self.mock_resolve_one.assert_any_call('ColumnSchema', self.mock_schema)
        self.mock_CustomColumn.assert_called()
        new_custcol = self.mock_CustomColumn.return_value
        self.assertEqual(new_custcol.value, value)
        new_custcol.add_to_session.assert_called()
        new_custcol.commit.assert_called()

    def test_set_value_existing_custom_column(self):
        """Test updating an existing CustomColumn on an entity, using mocks."""
        # Existing CustomColumn
        existing_custcol = Mock()
        existing_custcol.code = self.mock_schema.code
        self.mock_entity.custom_columns = [existing_custcol]
        value = 'Updated Value'

        # Call set_value
        custom_columns.set_value(self.mock_entity, self.mock_schema, value, resolved=False)

        # Assertions
        self.mock_resolve_one.assert_called_with('Shot', self.mock_entity)
        self.mock_CustomColumn.assert_not_called()
        self.assertEqual(existing_custcol.value, value)
        existing_custcol.commit.assert_called()

    def test_set_value_invalid_datatype(self):
        """Test error when setting value with invalid datatype, using mocks."""
        self.mock_schema.datatype = 'int'
        value = 'Not an integer'

        with self.assertRaises(TypeError):
            custom_columns.set_value(self.mock_entity, self.mock_schema, value, resolved=False)

    def test_set_value_int(self):
        """Test setting an integer value, using mocks."""
        self.mock_schema.datatype = 'int'
        value = 42

        custom_columns.set_value(self.mock_entity, self.mock_schema, value, resolved=False)

        new_custcol = self.mock_CustomColumn.return_value
        self.assertEqual(new_custcol.number_value, value)
        new_custcol.commit.assert_called()

    def test_set_value_float(self):
        """Test setting a float value, using mocks."""
        self.mock_schema.datatype = 'float'
        value = 3.14

        custom_columns.set_value(self.mock_entity, self.mock_schema, value, resolved=False)

        new_custcol = self.mock_CustomColumn.return_value
        self.assertEqual(new_custcol.number_value, value)
        new_custcol.commit.assert_called()

    def test_set_value_bool(self):
        """Test setting a boolean value, using mocks."""
        self.mock_schema.datatype = 'bool'
        value = True

        custom_columns.set_value(self.mock_entity, self.mock_schema, value, resolved=False)

        new_custcol = self.mock_CustomColumn.return_value
        self.assertEqual(new_custcol.value, 'True')
        new_custcol.commit.assert_called()

    def test_set_value_date(self):
        """Test setting a date value, using mocks."""
        self.mock_schema.datatype = 'date'
        value = datetime.date(2020, 1, 1)

        custom_columns.set_value(self.mock_entity, self.mock_schema, value, resolved=False)

        new_custcol = self.mock_CustomColumn.return_value
        self.assertEqual(new_custcol.date_value, value)
        new_custcol.commit.assert_called()

    def test_set_value_assetlist(self):
        """Test setting an assetlist value, using mocks."""
        self.mock_schema.datatype = 'assetlist'
        value = [1, 2, 3]

        custom_columns.set_value(self.mock_entity, self.mock_schema, value, resolved=False)

        new_custcol = self.mock_CustomColumn.return_value
        self.assertEqual(new_custcol.value, '1,2,3')
        new_custcol.commit.assert_called()

class TestFetchWithMocking(unittest.TestCase):
    """Test the fetch function using mocks to replace database interactions."""

    def setUp(self):
        # Mock _gui_find and ColumnSchemaCache
        self.patcher_gui_find = patch('qshot.api.custom_columns._gui_find')
        self.patcher_ColumnSchemaCache = patch('qshot.api.custom_columns.ColumnSchemaCache')
        self.patcher_ProjectCache_get = patch('qshot.api.cache.ProjectCache.get')

        self.mock_gui_find = self.patcher_gui_find.start()
        self.mock_ColumnSchemaCache = self.patcher_ColumnSchemaCache.start()
        self.mock_ProjectCache_get = self.patcher_ProjectCache_get.start()

        # Mock entities
        self.entity1 = Mock()
        self.entity1['id'] = 1
        self.entity1['entity_type'] = 'Shot'
        self.entity1['project_id'] = 1
        self.entity1._custom_columns = {}
        self.entity1._KoLuMnS = {}
        self.entity2 = Mock()
        self.entity2['id'] = 2
        self.entity2['entity_type'] = 'Shot'
        self.entity2['project_id'] = 1
        self.entity2._custom_columns = {}
        self.entity2._KoLuMnS = {}
        self.entitylist = [self.entity1, self.entity2]

        # Mock schemas
        self.mock_schema1 = Mock()
        self.mock_schema1.code = 'myproject/Shot/column1'
        self.mock_schema1.datatype = 'str'
        self.mock_schema2 = Mock()
        self.mock_schema2.code = 'myproject/Shot/column2'
        self.mock_schema2.datatype = 'int'
        self.mock_ColumnSchemaCache.get.return_value = [self.mock_schema1, self.mock_schema2]

        # Mock custom column data
        self.mock_gui_find.return_value.execute.return_value = None
        self.mock_gui_find.return_value.__iter__.return_value = [
            {'code': self.mock_schema1.code, 'value': 'Value1', 'shot_id': 1},
            {'code': self.mock_schema2.code, 'value': '10', 'shot_id': 1},
            {'code': self.mock_schema1.code, 'value': 'Value2', 'shot_id': 2},
            {'code': self.mock_schema2.code, 'value': '20', 'shot_id': 2},
        ]

        # Mock ColumnSchemaCache._schemas_by_code
        self.mock_ColumnSchemaCache._schemas_by_code = {
            self.mock_schema1.code: self.mock_schema1,
            self.mock_schema2.code: self.mock_schema2,
        }

    def tearDown(self):
        self.patcher_gui_find.stop()
        self.patcher_ColumnSchemaCache.stop()
        self.patcher_ProjectCache_get.stop()

    def test_fetch_custom_columns(self):
        """Test fetching custom columns for a list of entities, using mocks."""
        custom_columns.fetch(self.entitylist)

        # Assertions
        self.mock_ColumnSchemaCache.get.assert_called_with('Shot', self.entity1['project_id'])
        self.mock_gui_find.assert_called_with(
            'CustomColumn',
            columns=['code', 'value', 'date_value', 'id', 'shot_id'],
            fancyfilters=unittest.mock.ANY,
            map_entity=False,
            query_name='q::fetchCustomColumns'
        )

        # Check that custom columns are set
        self.assertEqual(self.entity1.column1, 'Value1')
        self.assertEqual(self.entity1.column2, 10)
        self.assertEqual(self.entity2.column1, 'Value2')
        self.assertEqual(self.entity2.column2, 20)

    def test_fetch_with_missing_schema(self):
        """Test handling missing schemas during fetch, using mocks."""
        # Remove a schema to simulate missing schema
        self.mock_ColumnSchemaCache._schemas_by_code.pop(self.mock_schema2.code)

        with self.assertRaises(Exception):
            custom_columns.fetch(self.entitylist)

class TestGetColumnNameWithMocking(unittest.TestCase):
    """Test the get_column_name function with mocks."""

    def test_get_column_name_project(self):
        """Test get_column_name for 'Project' link_type."""
        link_type = 'Project'
        projectname = 'MyProject'
        code = 'my_column'
        expected = 'Project/my_column'
        result = custom_columns.get_column_name(link_type, projectname, code)
        self.assertEqual(result, expected)

    def test_get_column_name_other(self):
        """Test get_column_name for other link_types."""
        link_type = 'Shot'
        projectname = 'MyProject'
        code = 'my_column'
        expected = 'myproject/Shot/my_column'
        result = custom_columns.get_column_name(link_type, projectname, code)
        self.assertEqual(result, expected)

    def test_get_column_name_invalid_code(self):
        """Test get_column_name raises SchemaError on invalid code."""
        link_type = 'Shot'
        projectname = 'MyProject'
        code = 'MyProject/Shot/another_column'
        with self.assertRaises(SchemaError):
            custom_columns.get_column_name(link_type, projectname, code)

class TestEdgeCasesWithMocking(unittest.TestCase):
    """Test edge cases and error handling in custom_columns module using mocks."""

    def setUp(self):
        # Mock the necessary components
        self.patcher_resolve_one = patch('qshot.api.custom_columns.resolve_one')
        self.mock_resolve_one = self.patcher_resolve_one.start()

        # Mock entity
        self.mock_entity = Mock()
        self.mock_entity.entity_type = 'Shot'
        self.mock_entity.id = 1
        self.mock_entity.custom_columns = []

        # Mock schema
        self.mock_schema = Mock()
        self.mock_schema.code = 'myproject/Shot/my_column'
        self.mock_schema.datatype = 'unsupported_type'

        # Configure resolve_one
        self.mock_resolve_one.return_value = self.mock_entity

    def tearDown(self):
        self.patcher_resolve_one.stop()

    def test_set_value_unsupported_datatype(self):
        """Test setting a value with an unsupported datatype."""
        value = 'Test Value'

        with self.assertRaises(Exception):
            custom_columns.set_value(self.mock_entity, self.mock_schema, value, resolved=False)

    def test_get_schema_invalid_project(self):
        """Test get_schema with an invalid project."""
        with patch('qshot.api.cache.ProjectCache.get', side_effect=Exception('Invalid project')):
            with self.assertRaises(Exception):
                custom_columns.get_schema('InvalidProject', 'Shot', 'my_column')

    def test_fetch_no_entities(self):
        """Test fetch function with an empty entity list."""
        with patch('qshot.api.custom_columns.ColumnSchemaCache.get') as mock_cache_get:
            custom_columns.fetch([])
            mock_cache_get.assert_not_called()

# Run the tests
if __name__ == '__main__':
    unittest.main()
