"""
Waaay to many tests oh my god


**Comments Added:**

1. **Merging Tests:**
   - `test_assert_unique_entity_code`
      can be merged with `test_assert_unique_entity_code` in the same class.
   - `test_invalid_types` in `TestMegaValidator` is similar to other tests and can be merged.

2. **Splitting Tests:**
   - `test_create_entity___no_project`
      contains multiple assertions and scenarios;
	  split into separate tests like `test_ignore_validators_unique_code`.
   - `test_validate_code`
      contains multiple test cases;
	  split into `test_validate_code_valid` and `test_validate_code_invalid`.
   - `test_validate_columns_exist`
      handles both raising and non-raising scenarios; split into separate tests for clarity.
   - `test_invalid_code` in `TestMegaValidator`
      handles different scenarios; split into separate tests for each scenario.
"""
import os, sys
import unittest

os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'
import _qshot_bootstrap
_qshot_bootstrap.setup_test_environment()

import qshot
import qshot.core.exceptions
import qshot.sql.model as m
from qshot.lib.qdebug.helpers import assert_raises

if qshot.__version__.startswith('3') or 'api2' in __file__:
	from qshot.api2.create import _create_entity
	from qshot.api2 import validators as vld
	_mock_module = 'qshot.api2.validators'
else:
	from qshot.api.create import _create_entity
	from qshot.api import validators as vld
	_mock_module = 'qshot.api.validators'

class TestCreateEntity(unittest.TestCase):

	def test_entity_creation(self):
		"""Just create a whole bunch of assets to see if anything raises an exception """
		# Dict of test cases: entity type and their respective codes
		if qshot._NAVIGATION_HELPER:
			# All of thesse need tests:
			import qshot.api.create as cr
			cr.CUSTOM_CREATE_FUNCTIONS
			{
				'Project': cr._create_project,
				'Slate':   cr._create_slate,
				'Take':    cr._create_take,
				'Task':    cr._create_task,
				'User':    cr._create_user,
				'Version': cr._create_version,
				'SmLightSetup': cr._create_light_setup,
			}

		project = _create_entity(
			'Project',
			'PRJ001',
			department=1,
			project_type='foo',
			status='Active',
			return_type='record',
			commit=True,
		)
		self.assertEqual(project.code, 'prj001')

		asset = _create_entity('Asset', 'ass1', project=project)
		user = _create_entity('User', 'user1', login='uuuuu', firstname='poo', lastname='boo')
		task = _create_entity('Task', artist=user, entity=asset, step='foo', code=asset.code+'_foo')
		# seq shot version

	def test_create_entity__validation_raises(self):
		with self.assertRaises(vld.RequiredValueMissing) as context:
			_create_entity('Asset', code='foo')
		self.assertIn(
			"Cannot check uniqueness of entity code when no project", str(context.exception)
		)
		_create_entity(
			'Asset', code='foo',
			ignore_validators=vld.ValidatorNames.unique_code
		)
		project = m.Project('bobby')

		with self.assertRaises(vld.RequiredValueMissing):
			_create_entity('Asset', code='foo')

		# Commit project so that above RequiredValueMissing won't raise
		project.add_to_session(commit=True)
		_create_entity('Asset', code='foo', project=project)

		# Trigger UniqueNameError
		with self.assertRaises(qshot.core.exceptions.UniqueNameError):
			_create_entity('Asset', code='foo', project=project)


class Test_ValidateEntityData(unittest.TestCase):
	def test_dingDangDong(self):
		result = vld.validate_entity('Project', {'code': 'Foo Foo Fiff'})
		assert result == [
			"code 'Foo Foo Fiff' contains spaces",
			'Missing values for required column(s) on Project: name'
		]

		assert vld.validate_entity(
			'Asset', {'code': 'Foo Foo Fiff'},
			ignore=[vld.ValidatorNames.unique_code]
		) == ["code 'Foo Foo Fiff' contains spaces"]

class TestValidators(unittest.TestCase):

	def setUp(self):
		# Common setup for all tests, if any
		self.project = m.Project('balls')
		self.project.add_to_session(commit=True)

	def test_required_columns__result(self):
		va = vld.validate_required_columns('Shot', {'code': 'foo'}, raise_exception=False)
		assert va == (
			False, ['sequence'], 'Missing values for required column(s) on Shot: sequence'
		)

	def test_required_columns__callback(self):
		foo = {'faf': False}
		def callback(message):
			foo['faf'] = True
			assert message == 'Missing values for required column(s) on Shot: sequence'
		vld.validate_required_columns('Shot', {'code': 'foo'}, error_callback=callback)
		self.assertTrue(foo['faf'])

	def test_required_columns__exception(self):
		assert_raises(
			vld.ValidatorExceptions.required_columns,
			vld.validate_required_columns,
			'Shot', {'code': 'foo'},
			error_message = "Missing values for required column(s) on Shot: sequence"
		)

	# Test for assert_unique_entity_code
	def test_assert_unique_entity_code(self):
		# Assume there is a function `mock_project` that creates a mock project
		result = vld.assert_unique_entity_code(
			'Project', self.project.code, self.project, raise_exception=False
		)
		self.assertEqual(result, (False, "A project named 'balls' already exists"))

		assert_raises(
			qshot.exc.UniqueNameError,
			vld.assert_unique_entity_code,
			'Project', self.project.code, self.project,
			error_message = "A project named 'balls' already exists"
		)

	# Test for validate_code
	def test_validate_code(self):
		# Test cases for different entity types
		test_cases = {
			'Project': ('valid_code', True),
			'Asset': ('invalid code', False),
			# Add more test cases as needed
		}

		for entity_type, (code, expected) in test_cases.items():
			result, message = vld.validate_code(entity_type, code)
			self.assertEqual(result, expected)

	def test_asset_code(self):
		valid, errors, warnings = vld.validate_asset_code('A B')
		self.assertEqual(errors, ["Asset code 'A B' contains spaces"])
		self.assertEqual(warnings, ["Asset code 'A B' starts with a capital letter"])

		valid, errors, warnings = vld.validate_asset_code('A @!~@!')
		self.assertEqual(errors, [
			"Asset code 'A @!~@!' contains spaces",
			"Asset code 'A @!~@!' contains illegal characters. Only A-Z, underscore and 0-9 allowed"
		])

		valid, errors, warnings = vld.validate_asset_code('666xxx')
		self.assertEqual(
			(errors, warnings),
			(["Asset code '666xxx' starts with a number"], [])
		)

	# Test for validate_columns_exist
	def test_validate_columns_exist_raises(self):
		entity_type = 'Project'
		self.assertEqual(
			vld.validate_columns_exist(
				entity_type, ['code', 'whatsThis'], raise_exception=False
			), (
				False,
				'Table Project has no column(s) named whatsThis',
				['code'],
				['whatsThis'],
			))

		assert_raises(
			qshot.exc.SchemaError,
			vld.validate_columns_exist,
			entity_type, ['code', 'thisNoColumn'],
			error_message='Table Project has no column(s) named thisNoColumn'
		)

		from unittest.case import _AssertRaisesContext
		with _AssertRaisesContext(
			qshot.exc.SchemaError, "Table Proect has no column(s) named stupidColumn"
		) as context:
			vld.validate_columns_exist(entity_type, ['code', 'stupidColumn'])
		assert str(context.exception) == 'Table Project has no column(s) named stupidColumn'

	def test_validate_columns_exist(self):
		self.assertEqual(
			vld.validate_columns_exist('Asset', ['type', 'subtype']),
			(True, '', ['type', 'subtype'], [])  # valid, message, known, unknown
		)
		self.assertEqual(
			vld.validate_columns_exist('Asset', ['type', 'BOING'], raise_exception=False),
			(False, 'Table Asset has no column(s) named BOING', ['type'], ['BOING'])
		)

		# 3x:
		valid, message, known, unknown = vld.validate_columns_exist('Asset', ['type', 'subtype'])
		self.assertEqual([valid, known, unknown, message], [True, ['type', 'subtype'], [], ''])

		with self.assertRaises(qshot.exc.SchemaError):
			vld.validate_columns_exist('Asset', ['BALLZ'])

	# Test for validate_required_columns
	def test_validate_required_columns(self):
		entity_type = 'Project'
		columns = {'name': 'New Project'}
		result, missing, message = vld.validate_required_columns(entity_type, columns)
		self.assertTrue(result)

	def test_validate_code_spaces(self):
		result, message = vld.validate_code('Shot', 'Invalid Code')
		self.assertFalse(result)
		self.assertEqual(message, "code 'Invalid Code' contains spaces")

		result, message = vld.validate_code('Asset', '123code')
		self.assertFalse(result)

		result, message = vld.validate_code('Project', 'PROJECT')
		self.assertFalse(result)
		self.assertEqual(
			message, "code 'PROJECT' contains upper case characters"
		)

	def test_validate_required_columns_missing(self):
		passed, missing, message = vld.validate_required_columns(
			'Shot', ['column1'], raise_exception=False
		)
		self.assertFalse(passed)
		self.assertEqual(missing, ['sequence'])

		assert_raises(
			vld.ValidatorExceptions.required_columns,
			vld.validate_required_columns,
			'Shot', ['column1'],
			error_message = "Missing values for required column(s) on Shot: sequence"
		)

import unittest
import qshot

class TestMegaValidator(unittest.TestCase):


	def test_project_column_error(self):
		with self.assertRaises(vld.ValidatorExceptions.validate_code):
			vld.MegaValidator(entity_type='Project', code='PRJ001', project=13)

	def test_entity_type_not_supported(self):
		booff = vld.ValidatorExceptions.unsupported_entity_type
		vld.ValidatorExceptions.unsupported_entity_type = ArithmeticError
		with self.assertRaises(ArithmeticError):
			vld.MegaValidator(entity_type='Assetfile', code='ASSET001', project=123)
		vld.ValidatorExceptions.unsupported_entity_type = booff

	def test_unknown_entity_type(self):
		with self.assertRaises(vld.ValidatorExceptions.unsupported_entity_type):
			vld.MegaValidator(entity_type='Unknown', code='UNKNWN', project=123)

	def test_missing_project(self):
		with self.assertRaises(vld.ValidatorExceptions.required_columns):
			vld.MegaValidator(entity_type='Asset', code='ASSET001', project=None)

	def test_invalid_code(self):
		project = m.Project('foo').add_to_session(commit=True)
		with self.assertRaises(vld.ValidatorExceptions.validate_code):
			vld.MegaValidator(entity_type='Asset', code='INVALID CODE', project=project)

		with self.assertRaises(vld.ValidatorExceptions.required_columns):
			vld.MegaValidator('Asset', 'INVALID CODE', None)

		vava = vld.MegaValidator('Asset', 'INVALID CODE', project, instant_raise=False)
		assert vava.errors == ["code 'INVALID CODE' contains spaces"]

	def test_unknown_columns(self):
		with self.assertRaises(vld.ValidatorExceptions.unknown_column):
			vld.MegaValidator(
				'Project', 'snask', None, i_dont_know_what_column_this_is='SH001'
			)

	def test_invalid_types(self):
		assert_raises(
			vld.ValidatorExceptions.required_columns,
			vld.validate_required_columns,
			'Shot', ['code'],
			error_message="Missing values for required column(s) on Shot: sequence"
		)

class TestValidators3(unittest.TestCase):

	def test_create_entity___no_project(self):
		with self.assertRaises(vld.RequiredValueMissing) as context:
			_create_entity('Asset', code='foo')
		self.assertIn(
			"Cannot check uniqueness of entity code when no project", str(context.exception)
		)
		_create_entity(
			'Asset', code='foo',
			ignore_validators=vld.ValidatorNames.unique_code
		)
		project = m.Project('bobby')

		with self.assertRaises(vld.RequiredValueMissing):
			_create_entity('Asset', code='foo')

		# Commit project so that above RequiredValueMissing won't raise
		project.add_to_session(commit=True)
		_create_entity('Asset', code='foo', project=project)

		# Trigger UniqueNameError
		with self.assertRaises(qshot.core.exceptions.UniqueNameError):
			_create_entity('Asset', code='foo', project=project)


from unittest.mock import patch, MagicMock

class TestValidatorsWithMock(unittest.TestCase):

	def setUp(self):
		self.project = {'id': 1, 'name': 'TestProject'}
		self.entity_type = 'Asset'

	@patch(_mock_module + '.db.execute_query')
	def test_assert_unique_entity_code_duplicate(self, mock_execute_query):
		# Simulate a duplicate code existing in the database
		mock_execute_query.return_value = [{'id': 1}]
		with self.assertRaises(qshot.exc.UniqueNameError):
			vld.assert_unique_entity_code(
				self.entity_type, 'DUPLICATE_CODE', self.project
			)
		mock_execute_query.assert_called_once()

	@patch(_mock_module + '.db.execute_query')
	def test_assert_unique_entity_code_unique(self, mock_execute_query):
		# Simulate no duplicate code existing in the database
		mock_execute_query.return_value = []
		unique, message = vld.assert_unique_entity_code(
			self.entity_type, 'UNIQUE_CODE', self.project
		)
		self.assertTrue(unique)
		self.assertEqual(message, '')
		mock_execute_query.assert_called_once()

	@patch(_mock_module + '.db.execute_query')
	def test_validate_entity_with_mocked_db(self, mock_execute_query):
		# Simulate no duplicate code existing in the database
		mock_execute_query.return_value = []
		errors = vld.validate_entity(
			self.entity_type, {'code': 'ValidCode', 'project': self.project}
		)
		self.assertEqual(errors, [])

	@patch(_mock_module + '.db.execute_query')
	def test_validate_entity_duplicate_code(self, mock_execute_query):
		# Simulate a duplicate code existing in the database
		mock_execute_query.return_value = [{'id': 1}]
		errors = vld.validate_entity(
			self.entity_type, {'code': 'DUPLICATE_CODE', 'project': self.project},
			raise_exception=False
		)
		self.assertIn(
			"An asset named 'DUPLICATE_CODE' already exists on project 'TestProject'",
			errors,
		)

if __name__ == '__main__':
	unittest.main()

