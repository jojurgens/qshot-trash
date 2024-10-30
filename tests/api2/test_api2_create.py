# test.py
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

if qshot.__version__.startswith('3'):
	from qshot.api2.create import _create_entity
	from qshot.api2.validators import (
		MegaValidator, ValidatorNames, ValidatorExceptions,
		assert_unique_entity_code, validate_asset_code, validate_code, validate_columns_exist,
		validate_required_columns, validate_entity
	)
else:
	from qshot.api.create import _create_entity
	from qshot.api.validators import (
		MegaValidator, ValidatorNames, ValidatorExceptions,
		assert_unique_entity_code, validate_asset_code, validate_code, validate_columns_exist,
		validate_required_columns, validate_entity
	)

class TestCreateEntity(unittest.TestCase):

	def test_entity_creation(self):
		# Dict of test cases: entity type and their respective codes
		test_cases = {
			'Asset': 'Ass1'
			#'Project': 'PRJ001',
			#'Slate': 'SL001',
			#'Take': 'TK001',
			#'Task': 'TSK001',
			#'User': 'USR001',
			#'Version': 'VER001',
			#'SmLightSetup': 'LS001'
		}

		for entity_type, code in test_cases.items():
			entity = _create_entity(
				entity_type, code=code, ignore_validators=[ValidatorNames.unique_code]
			)
			self.assertIsNotNone(entity)
			self.assertEqual(entity.code, code)

	def test_create_entity__validation_raises(self):
		with self.assertRaises(ValidatorExceptions.required_columns):
			_create_entity('Asset', code='foo')

		project = m.Project('bobby').add_to_session(commit=True)

		with self.assertRaises(ValidatorExceptions.validate_code):
			_create_entity('Asset', code='FIFF FAFF', project=project)

		with self.assertRaises(ValidatorExceptions.unknown_column):
			_create_entity('Asset', code='hohoho', project=project, DRUDDEL=123)

class Test_ValidateEntityData(unittest.TestCase):
	def test_dingDangDong(self):
		result = validate_entity('Project', {'code': 'Foo Foo Fiff'})
		assert result == [
			"code 'Foo Foo Fiff' contains spaces",
			'Missing values for required column(s) on Project: name'
		]

		assert validate_entity(
			'Asset', {'code': 'Foo Foo Fiff'},
			ignore=[ValidatorNames.unique_code]
		) == ["code 'Foo Foo Fiff' contains spaces"]

class TestValidators(unittest.TestCase):

	def setUp(self):
		# Common setup for all tests, if any
		self.project = m.Project('balls')
		self.project.add_to_session(commit=True)

	def test_required_columns__result(self):
		va = validate_required_columns('Shot', {'code': 'foo'}, raise_exception=False)
		assert va == (
			False, ['sequence'], 'Missing values for required column(s) on Shot: sequence'
		)

	def test_required_columns__callback(self):
		def callback(message):
			assert message == 'Missing values for required column(s) on Shot: sequence'
		validate_required_columns('Shot', {'code': 'foo'}, error_callback=callback)

	def test_required_columns__exception(self):
		assert_raises(
			ValidatorExceptions.required_columns,
			validate_required_columns,
			'Shot', {'code': 'foo'},
			error_message = "Missing values for required column(s) on Shot: sequence"
		)

	# Test for assert_unique_entity_code
	def test_assert_unique_entity_code(self):
		# Assume there is a function `mock_project` that creates a mock project
		result = assert_unique_entity_code(
			'Project', self.project.code, self.project, raise_exception=False
		)
		self.assertEqual(result, (False, "A project named 'balls' already exists"))

		assert_raises(
			qshot.exc.UniqueNameError,
			assert_unique_entity_code,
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
			result, message = validate_code(entity_type, code)
			self.assertEqual(result, expected)

	def test_asset_code(self):
		valid, errors, warnings = validate_asset_code('A B')
		self.assertEqual(errors, ["Asset code 'A B' contains spaces"])
		self.assertEqual(warnings, ["Asset code 'A B' starts with a capital letter"])

		valid, errors, warnings = validate_asset_code('A @!~@!')
		self.assertEqual(errors, [
			"Asset code 'A @!~@!' contains spaces",
			"Asset code 'A @!~@!' contains illegal characters. Only A-Z, underscore and 0-9 allowed"
		])

		valid, errors, warnings = validate_asset_code('666xxx')
		self.assertEqual(
			(errors, warnings),
			(["Asset code '666xxx' starts with a number"], [])
		)

	# Test for validate_columns_exist
	def test_validate_columns_exist_raises(self):
		entity_type = 'Project'
		self.assertEqual(
			validate_columns_exist(
				entity_type, ['code', 'whatsThis'], raise_exception=False
			), (
				False,
				'Table Project has no column(s) named whatsThis',
				['code'],
				['whatsThis'],
			))

		assert_raises(
			qshot.exc.SchemaError,
			validate_columns_exist,
			entity_type, ['code', 'thisNoColumn'],
			error_message='Table Project has no column(s) named thisNoColumn'
		)

		from unittest.case import _AssertRaisesContext
		with _AssertRaisesContext(
			qshot.exc.SchemaError, "Table Proect has no column(s) named stupidColumn"
		) as context:
			validate_columns_exist(entity_type, ['code', 'stupidColumn'])
		assert str(context.exception) == 'Table Project has no column(s) named stupidColumn'

	def test_validate_columns_exist(self):
		self.assertEqual(
			validate_columns_exist('Asset', ['type', 'subtype']),
			(True, '', ['type', 'subtype'], [])  # valid, message, known, unknown
		)
		self.assertEqual(
			validate_columns_exist('Asset', ['type', 'BOING'], raise_exception=False),
			(False, 'Table Asset has no column(s) named BOING', ['type'], ['BOING'])
		)

		with self.assertRaises(qshot.exc.SchemaError):
			validate_columns_exist('Asset', ['BALLZ'])

	# Test for validate_required_columns
	def test_validate_required_columns(self):
		entity_type = 'Project'
		columns = {'name': 'New Project'}
		result, missing, message = validate_required_columns(entity_type, columns)
		self.assertTrue(result)

	def test_validate_code_spaces(self):
		result, message = validate_code('Shot', 'Invalid Code')
		self.assertFalse(result)
		self.assertEqual(message, "code 'Invalid Code' contains spaces")

		result, message = validate_code('Asset', '123code')
		self.assertFalse(result)

		result, message = validate_code('Project', 'PROJECT')
		self.assertFalse(result)
		self.assertEqual(
			message, "code 'PROJECT' contains upper case characters"
		)

	def test_validate_required_columns_missing(self):
		passed, missing, message = validate_required_columns(
			'Shot', ['column1'], raise_exception=False
		)
		self.assertFalse(passed)
		self.assertEqual(missing, ['sequence'])

		assert_raises(
			ValidatorExceptions.required_columns,
			validate_required_columns,
			'Shot', ['column1'],
			error_message = "Missing values for required column(s) on Shot: sequence"
		)

class TestMegaValidator(unittest.TestCase):

	def test_project_column_error(self):
		with self.assertRaises(ValidatorExceptions.validate_code):
			MegaValidator(entity_type='Project', code='PRJ001', project=13)

	def test_entity_type_not_supported(self):
		booff = ValidatorExceptions.unsupported_entity_type
		ValidatorExceptions.unsupported_entity_type = ArithmeticError
		with self.assertRaises(ArithmeticError):
			MegaValidator(entity_type='Assetfile', code='ASSET001', project=123)
		ValidatorExceptions.unsupported_entity_type = booff

	def test_unknown_entity_type(self):
		with self.assertRaises(ValidatorExceptions.unsupported_entity_type):
			MegaValidator(entity_type='Unknown', code='UNKNWN', project=123)

	def test_missing_project(self):
		with self.assertRaises(ValidatorExceptions.required_columns):
			MegaValidator(entity_type='Asset', code='ASSET001', project=None)

	def test_invalid_code(self):
		project = m.Project('foo').add_to_session(commit=True)
		with self.assertRaises(ValidatorExceptions.validate_code):
			MegaValidator(entity_type='Asset', code='INVALID CODE', project=project)

		with self.assertRaises(ValidatorExceptions.required_columns):
			MegaValidator('Asset', 'INVALID CODE', None)

		vava = MegaValidator('Asset', 'INVALID CODE', project, instant_raise=False)
		assert vava.errors == ["code 'INVALID CODE' contains spaces"]

	def test_unknown_columns(self):
		with self.assertRaises(ValidatorExceptions.unknown_column):
			MegaValidator(
				'Project', 'snask', None, i_dont_know_what_column_this_is='SH001'
			)

	def test_invalid_types(self):
		assert_raises(
			ValidatorExceptions.required_columns,
			validate_required_columns,
			'Shot', ['code'],
			error_message="Missing values for required column(s) on Shot: sequence"
		)

from unittest.mock import patch, MagicMock

class TestValidatorsWithMock(unittest.TestCase):

	def setUp(self):
		self.project = {'id': 1, 'name': 'TestProject'}
		self.entity_type = 'Asset'

	@patch('qshot.api.validators.db.execute_query')
	def test_assert_unique_entity_code_duplicate(self, mock_execute_query):
		# Simulate a duplicate code existing in the database
		mock_execute_query.return_value = [{'id': 1}]
		with self.assertRaises(qshot.exc.UniqueNameError):
			assert_unique_entity_code(
				self.entity_type, 'DUPLICATE_CODE', self.project
			)
		mock_execute_query.assert_called_once()

	@patch('qshot.api.validators.db.execute_query')
	def test_assert_unique_entity_code_unique(self, mock_execute_query):
		# Simulate no duplicate code existing in the database
		mock_execute_query.return_value = []
		unique, message = assert_unique_entity_code(
			self.entity_type, 'UNIQUE_CODE', self.project
		)
		self.assertTrue(unique)
		self.assertEqual(message, '')
		mock_execute_query.assert_called_once()

	@patch('qshot.api.validators.db.execute_query')
	def test_validate_entity_with_mocked_db(self, mock_execute_query):
		# Simulate no duplicate code existing in the database
		mock_execute_query.return_value = []
		errors = validate_entity(
			self.entity_type, {'code': 'ValidCode', 'project': self.project}
		)
		self.assertEqual(errors, [])

	@patch('qshot.api.validators.db.execute_query')
	def test_validate_entity_duplicate_code(self, mock_execute_query):
		# Simulate a duplicate code existing in the database
		mock_execute_query.return_value = [{'id': 1}]
		errors = validate_entity(
			self.entity_type, {'code': 'DUPLICATE_CODE', 'project': self.project},
			raise_exception=False
		)
		self.assertIn(
			"An asset named 'DUPLICATE_CODE' already exists on project 'TestProject'",
			errors,
		)

if __name__ == '__main__':
	unittest.main()

