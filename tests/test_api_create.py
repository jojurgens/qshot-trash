import unittest

import _qshot_bootstrap
_qshot_bootstrap.setup_test_environment()

import qshot
import qshot.core.exceptions
import qshot.sql.model as m
from qshot.lib.qdebug.helpers import assert_raises

if qshot.__version__.startswith('3'):
	from qshot.api.create import _create_entity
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

		project = _create_entity('Project', 'PRJ001')
		self.assertEqual(project.code, 'prj001')

		asset = _create_entity('Asset', 'ass1')
		user = _create_entity('User', 'user1', login='uuuuu', firstname='poo', lastname='boo')
		task = _create_entity('Task', entity=asset, step='foo', code=asset.code+'_foo')
		# seq shot version

	def test_create_entity__validation_raises(self):
		_create_entity('Asset', code='foo')
		with self.assertRaises(qshot.core.exceptions.UniqueNameError):
			_create_entity('Asset', code='foo')

		project = m.Project('bobby').add_to_session(commit=True)

##		with self.assertRaises(ValidatorExceptions.validate_code):
##			_create_entity('Asset', code='FIFF FAFF', project=project)
##
##		with self.assertRaises(ValidatorExceptions.unknown_column):
##			_create_entity('Asset', code='hohoho', project=project, DRUDDEL=123)

class Test_ValidateEntityData(unittest.TestCase):
	def test_dingDangDong(self):
		result = validate_entity('Project', {'code': 'Foo Foo Fiff'})
		assert result == [
			"code 'Foo Foo Fiff' contains spaces",
			'Missing values for required column(s) on Project: name'
		]

		assert validate_entity(
			'Asset', {'code': 'Foo Foo Fiff'},
			ignore = [ValidatorNames.unique_code]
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
			assert message=='Missing values for required column(s) on Shot: sequence'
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

	# Test for validate_asset_code
	def test_validate_asset_code(self):
		code = 'ValidAssetCode'
		valid, errors, warnings = validate_asset_code(code)
		self.assertTrue(not errors)

	# Test for validate_columns_exist
	def test_validate_columns_exist_raises(self):
		entity_type = 'Project'
		columns = {'name': 'New Project', 'nonexistent_column': 'value'}
		passed,  message, known, unknown = validate_columns_exist(
			entity_type, columns, raise_exception=False
		)
		self.assertFalse(passed)
		self.assertTrue('nonexistent_column' in unknown)

		assert_raises(
			qshot.exc.SchemaError,
			validate_columns_exist,
			entity_type, columns,
			error_message = "Table Project has no column(s) named nonexistent_column"
		)
		with self.assertRaises(qshot.exc.SchemaError):
			validate_columns_exist(entity_type, columns)

		with self.assertRaisesMessage(
			qshot.exc.SchemaError,
			"Table Project has no column\(s\) named nonexistent_column"
			):
			validate_columns_exist(entity_type, columns)

		from unittest.case import _AssertRaisesContext
		with _AssertRaisesContext(
			qshot.exc.SchemaError,
			"Table Project has no column\(s\) named nonexistent_column"
			):
			validate_columns_exist(entity_type, columns)

	def assertRaisesMessage(self, expected, expected_regex, *args, **kwargs):
		from unittest.case import _AssertRaisesContext
		context = _AssertRaisesContext(expected, self, expected_regex)
		kwargs['msg'] = 'POOF'
		try:
			return context.handle('assertRaises', args, kwargs)
		finally:
			# bpo-23890: manually break a reference cycle
			context = None

	def test_validate_columns_exist(self):
		valid, message, known, unknown = validate_columns_exist('Asset', ['type', 'subtype'])
		self.assertEqual([valid, known, unknown, message], [True, ['type', 'subtype'], [], ''])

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

import unittest
import qshot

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
			error_message = "Missing values for required column(s) on Shot: sequence"
		)

if __name__ == '__main__':
	unittest.main()