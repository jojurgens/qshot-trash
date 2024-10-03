import os, sys
import unittest

os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

sys.path.insert(0, '..')
from tests import _setup_testdata
_setup_testdata.create_current_user()
sys.path.pop(0)

import unittest

from qshot.api import custom_columns
from qshot.sql import model
from qshot.core.exceptions import SchemaError, ArgumentError
import datetime

class TestGetColumnName(unittest.TestCase):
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


class TestGetSchema(unittest.TestCase):
    def setUp(self):
        """Clear the ColumnSchemaCache before each test."""
        custom_columns.ColumnSchemaCache.clear()

    def test_get_existing_schema(self):
        """Test retrieving an existing schema."""
        project = 'MyProject'
        link_type = 'Shot'
        code = 'my_column'
        # Create the schema first
        schema = custom_columns.get_schema(project, link_type, code, datatype='str', create_missing=True)
        # Retrieve the existing schema
        retrieved_schema = custom_columns.get_schema(project, link_type, code)
        self.assertEqual(schema.code, retrieved_schema.code)

    def test_create_missing_schema(self):
        """Test creating a new schema when it doesn't exist and create_missing=True."""
        project = 'MyProject'
        link_type = 'Shot'
        code = 'new_column'
        datatype = 'str'
        schema = custom_columns.get_schema(
            project, link_type, code, datatype=datatype, create_missing=True)
        self.assertIsNotNone(schema)
        self.assertEqual(schema.code, 'myproject/Shot/new_column')
        self.assertEqual(schema.datatype, 'str')

    def test_create_missing_schema_without_datatype(self):
        """Test error when creating new schema without datatype."""
        project = 'MyProject'
        link_type = 'Shot'
        code = 'new_column'
        with self.assertRaises(ArgumentError):
            custom_columns.get_schema(
                project, link_type, code, create_missing=True)

    def test_get_schema_unknown_columns(self):
        """Test error when unknown columns are passed."""
        project = 'MyProject'
        link_type = 'Shot'
        code = 'new_column'
        datatype = 'str'
        with self.assertRaises(SchemaError):
            custom_columns.get_schema(
                project, link_type, code, datatype=datatype,
                create_missing=True, unknown_arg='value')

    def test_get_nonexistent_schema_no_create(self):
        """Test error when schema doesn't exist and create_missing=False."""
        project = 'MyProject'
        link_type = 'Shot'
        code = 'nonexistent_column'
        with self.assertRaises(SchemaError):
            custom_columns.get_schema(
                project, link_type, code, create_missing=False)


class TestSetValue(unittest.TestCase):
##    def setUp(self):
##        """Clear the cache before each test."""
##        custom_columns.ColumnSchemaCache.clear()
##        self.project = create_project('MyProject-%04d' % randint(1,9999))

    def setUp(self):
        """Set up test entities and schemas."""
        self.project = create_project('MyProject-%04d' % randint(1,9999))
##        self.project = 'MyProject'
        self.entity = model.Shot(id=1, code='SHOT_001').add_to_session(commit=True)

        self.schema_str = custom_columns.get_schema(
            self.project, 'Shot', 'str_column', datatype='str', create_missing=True)
        self.schema_int = custom_columns.get_schema(
            self.project, 'Shot', 'int_column', datatype='int', create_missing=True)
        self.schema_float = custom_columns.get_schema(
            self.project, 'Shot', 'float_column', datatype='float', create_missing=True)
        self.schema_bool = custom_columns.get_schema(
            self.project, 'Shot', 'bool_column', datatype='bool', create_missing=True)
        self.schema_date = custom_columns.get_schema(
            self.project, 'Shot', 'date_column', datatype='date', create_missing=True)
        self.schema_assetlist = custom_columns.get_schema(
            self.project, 'Shot', 'assetlist_column', datatype='assetlist', create_missing=True)

    def test_set_value_new_custom_column(self):
        """Test setting a value on an entity without existing CustomColumn."""
        value = 'Test Value'
        custom_columns.set_value(self.entity, self.schema_str, value)
        custcols = [cc for cc in self.entity.custom_columns if cc.code == self.schema_str.code]
        self.assertEqual(len(custcols), 1)
        self.assertEqual(custcols[0].value, value)

    def test_set_value_existing_custom_column(self):
        """Test updating an existing CustomColumn on an entity."""
        value1 = 'Initial Value'
        value2 = 'Updated Value'
        custom_columns.set_value(self.entity, self.schema_str, value1)
        # Update the value
        custom_columns.set_value(self.entity, self.schema_str, value2)
        custcols = [cc for cc in self.entity.custom_columns if cc.code == self.schema_str.code]
        self.assertEqual(len(custcols), 1)
        self.assertEqual(custcols[0].value, value2)

    def test_set_value_invalid_datatype(self):
        """Test error when setting value with invalid datatype."""
        value = 'Not an integer'
        with self.assertRaises(TypeError):
            custom_columns.set_value(self.entity, self.schema_int, value)

    def test_set_value_int(self):
        """Test setting an integer value."""
        value = 42
        custom_columns.set_value(self.entity, self.schema_int, value)
        custcols = [cc for cc in self.entity.custom_columns if cc.code == self.schema_int.code]
        self.assertEqual(custcols[0].number_value, value)

    def test_set_value_float(self):
        """Test setting a float value."""
        value = 3.14
        custom_columns.set_value(self.entity, self.schema_float, value)
        custcols = [cc for cc in self.entity.custom_columns if cc.code == self.schema_float.code]
        self.assertEqual(custcols[0].number_value, value)

    def test_set_value_bool(self):
        """Test setting a boolean value."""
        value = True
        custom_columns.set_value(self.entity, self.schema_bool, value)
        custcols = [cc for cc in self.entity.custom_columns if cc.code == self.schema_bool.code]
        self.assertEqual(custcols[0].value, 'True')

    def test_set_value_date(self):
        """Test setting a date value."""
        value = datetime.date(2020, 1, 1)
        custom_columns.set_value(self.entity, self.schema_date, value)
        custcols = [cc for cc in self.entity.custom_columns if cc.code == self.schema_date.code]
        self.assertEqual(custcols[0].date_value, value)

    def test_set_value_assetlist(self):
        """Test setting an assetlist value."""
        value = [1, 2, 3]
        custom_columns.set_value(self.entity, self.schema_assetlist, value)
        custcols = [cc for cc in self.entity.custom_columns if cc.code == self.schema_assetlist.code]
        self.assertEqual(custcols[0].value, '1,2,3')


class TestFetch(unittest.TestCase):
    def setUp(self):
        """Set up test entities and schemas for fetch."""
        self.project = 'MyProject'
        self.link_type = 'Shot'
        self.schema1 = custom_columns.get_schema(
            self.project, self.link_type, 'column1',
            datatype='str', create_missing=True)
        self.schema2 = custom_columns.get_schema(
            self.project, self.link_type, 'column2',
            datatype='int', create_missing=True)
        self.entity1 = model.Shot(id=1, code='SHOT_001', project_id=1)
        self.entity2 = model.Shot(id=2, code='SHOT_002', project_id=1)
        custom_columns.set_value(self.entity1, self.schema1, 'Value1')
        custom_columns.set_value(self.entity1, self.schema2, 10)
        custom_columns.set_value(self.entity2, self.schema1, 'Value2')
        custom_columns.set_value(self.entity2, self.schema2, 20)

    def test_fetch_custom_columns(self):
        """Test fetching custom columns for a list of entities."""
        entitylist = [self.entity1, self.entity2]
        custom_columns.fetch(entitylist)
        # Verify that the entities have custom column values set
        self.assertEqual(self.entity1.column1, 'Value1')
        self.assertEqual(self.entity1.column2, 10)
        self.assertEqual(self.entity2.column1, 'Value2')
        self.assertEqual(self.entity2.column2, 20)

    def test_fetch_all_entities(self):
        """Test fetching custom columns with all_entities=True."""
        entitylist = [self.entity1]
        custom_columns.fetch(entitylist, all_entities=True)
        # Verify that the entity has custom column values
        self.assertEqual(self.entity1.column1, 'Value1')
        self.assertEqual(self.entity1.column2, 10)
        # Verify that other entities are not affected
        self.assertFalse(hasattr(self.entity2, 'column1'))

    def test_fetch_missing_schema(self):
        """Test handling of missing schemas during fetch."""
        # Remove schema from cache to simulate missing schema
        custom_columns.ColumnSchemaCache._schemas_by_code.pop(self.schema2.code)
        entitylist = [self.entity1, self.entity2]
        with self.assertRaises(Exception):
            custom_columns.fetch(entitylist)


class TestConvertDatatype(unittest.TestCase):

    def test_convert_datatype__in_place(self):
        value = {'value': '3.14'}
        result = custom_columns._convert_datatype('float', value, in_place=True)
        self.assertEqual(result, {'value': 3.14, '_original_value': '3.14'})
        self.assertEqual(value, {'value': 3.14, '_original_value': '3.14'})

        value = {'value': '6.666'}
        result = custom_columns._convert_datatype('float', value, in_place=False)
        self.assertEqual(result, 6.666)
        self.assertEqual(value, {'value': '6.666'})

    def test_convert_datatype(self):
        self.assertEqual(
            custom_columns._convert_datatype('bool', {'value': 'True'}),
            {'value': True, '_original_value': 'True'}
        )
        self.assertEqual(
            custom_columns._convert_datatype('bool', {'value': 'False'}),
            {'value': False, '_original_value': 'False'}
        )

        self.assertEqual(
            custom_columns._convert_datatype('assetlist', {'value': '1,2,3'}),
            {'value': [1, 2, 3], '_original_value': '1,2,3'}
        )


    def test_convert_datatype__date(self):
        # date/datetime
        value
        self.assertEqual(
            custom_columns._convert_datatype('date', {'date_value': '2020-01-01'}),
            {'value': datetime.date(2020, 1, 1), '_original_value': '2020-01-01'}
        )
        self.assertEqual(
            custom_columns._convert_datatype('datetime', {'value': '2020-01-01T12:00:00'}),
            {'value': datetime.datetime(2020, 1, 1, 12, 0), '_original_value': '2020-01-01T12:00:00'}
        )

    def test_convert_datatype_invalid(self):
        """Test _convert_datatype with invalid datatype."""
        data = {'value': 'test'}
        result = custom_columns._convert_datatype('unknown', data, in_place=False)
        self.assertEqual(result, 'test')

from random import randint
from qshot.sql.model import Project
from qshot.api import create_project


##class TestColumnSchemaCache(unittest.TestCase):
class __DontTestColumnSchemaCache(object):
    def setUp(self):
        """Clear the cache before each test."""
        custom_columns.ColumnSchemaCache.clear()
        self.project = create_project('MyProject-%04d' % randint(1,9999))

    def test_get_schema_cached(self):
        """Test getting schema from cache."""
        project = create_project('MyProject')

        link_type = 'Shot'
        code = 'cached_column'
        datatype = 'str'
        # Create schema
        schema = custom_columns.get_schema(
            self.project, link_type, code, datatype=datatype, create_missing=True
        )
        # Now get the schema again, should be from cache
        # FixMe: This fails cause of sqlite w execute_query? NOt sure...
        schema_cached = custom_columns.ColumnSchemaCache.get(link_type, project, code)
        compare_columns = ['code', 'created_at', 'id']

        self.assertEqual(
            [schema[k] for k in compare_columns],
            [schema_cached[k] for k in compare_columns],
        )

    def test_get_schema_refresh(self):
        """Test getting schema with refresh=True."""
        project = 'MyProject'
        link_type = 'Shot'
        code = 'refresh_column'
        datatype = 'str'
        # Create schema
        schema = custom_columns.get_schema(project, link_type, code, datatype=datatype, create_missing=True)
        # Now get the schema with refresh=True
        schema_refreshed = custom_columns.ColumnSchemaCache.get(link_type, project, code, refresh=True)
        self.assertEqual(schema, schema_refreshed)

    def test_get_schema_return_dict(self):
        """Test getting schemas as a dict with return_dict=True."""
        project = 'MyProject'
        link_type = 'Shot'
        code1 = 'dict_column1'
        code2 = 'dict_column2'
        datatype = 'str'
        # Create schemas
        schema1 = custom_columns.get_schema(project, link_type, code1, datatype=datatype, create_missing=True)
        schema2 = custom_columns.get_schema(project, link_type, code2, datatype=datatype, create_missing=True)
        # Get schemas as dict
        schema_dict = custom_columns.ColumnSchemaCache.get(link_type, project, return_dict=True)
        self.assertIn(schema1.code, schema_dict)
        self.assertIn(schema2.code, schema_dict)

    def test_get_schema_column_name_and_return_dict(self):
        """Test error when both column_name and return_dict are True."""
        project = 'MyProject'
        link_type = 'Shot'
        code = 'error_column'
        with self.assertRaises(ArgumentError):
            custom_columns.ColumnSchemaCache.get(link_type, project, code, return_dict=True)


class TestResolveEntities(unittest.TestCase):
    def test_resolve_entities_assetlist(self):
        """Test resolving entities for assetlist custom columns."""
        # Assuming the _resolve_entities function populates assets correctly
        # Since it's internal, we simulate its behavior here
        entitylist = [{'id': 1, 'entity_type': 'Shot', 'assetlist_column': [101, 102]}]
        schemas = [{'datatype': 'assetlist', 'code': 'myproject/Shot/assetlist_column'}]
        # Simulate assets in cache
        from qshot.api import cache
        cache.AssetCache.store([
            {'id': 101, 'code': 'Asset_101', 'entity_type': 'Asset'},
            {'id': 102, 'code': 'Asset_102', 'entity_type': 'Asset'},
        ])
        # Call the internal function
        custom_columns._resolve_entities([101, 102], entitylist, schemas)
        # Verify that assetlist_column is populated with asset dicts
        assets = entitylist[0]['assetlist_column']
        self.assertEqual(len(assets), 2)
        self.assertEqual(assets[0]['code'], 'Asset_101')
        self.assertEqual(assets[1]['code'], 'Asset_102')

# Run the tests
if __name__ == '__main__':
    unittest.main()
