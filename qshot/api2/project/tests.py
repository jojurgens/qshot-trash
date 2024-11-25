import unittest
from qshot.api.project import validate


import unittest
from unittest.mock import patch

# Mocking ProjectCache and other dependencies
class MockProject:
    def __init__(self, code):
        self.code = code

import unittest
from unittest.mock import patch
from qshot.api.project.validate import ValidateProject

class TestValidateProject(unittest.TestCase):

    def test_validate_code_missing(self):
        values = {'code': ''}
        validator = ValidateProject(values)
        self.assertIn('code', validator.errors)
        self.assertIn("Missing required value 'Code'.", validator.errors['code'])

    def test_validate_code_uppercase(self):
        values = {'code': 'TESTCODE'}
        validator = ValidateProject(values)
        self.assertIn('code', validator.errors)
        self.assertIn("Code can only have lowercase characters.", validator.errors['code'])

    def test_validate_code_illegal_characters(self):
        values = {'code': 'test@code!'}
        validator = ValidateProject(values)
        self.assertIn('code', validator.errors)
        self.assertIn("Code contains illegal characters.", validator.errors['code'])

    def test_validate_code_starts_with_number(self):
        values = {'code': '123testcode'}
        validator = ValidateProject(values)
        self.assertIn('code', validator.errors)
        self.assertIn("Code cannot start with a number.", validator.errors['code'])

    @patch('qshot.api.project.validate.ProjectCache.all')
    def test_validate_code_already_used(self, mock_project_cache_all):
        mock_project_cache_all.return_value = [MockProject('existingcode')]
        values = {'code': 'existingcode'}
        validator = ValidateProject(values)
        self.assertIn('code', validator.errors)
        self.assertIn("Code is already used by another project.", validator.errors['code'])

    def test_validate_name_missing(self):
        values = {'code': 'testcode', 'name': ''}
        validator = ValidateProject(values)
        self.assertIn('name', validator.errors)
        self.assertIn("Missing required value 'Name'.", validator.errors['name'])

    def test_validate_department_missing(self):
        values = {'code': 'testcode', 'department': ''}
        validator = ValidateProject(values)
        self.assertIn('department', validator.errors)
        self.assertIn("Missing required value 'Department'.", validator.errors['department'])

    def test_validate_year_missing(self):
        values = {'code': 'testcode', 'year': ''}
        validator = ValidateProject(values)
        self.assertIn('year', validator.errors)
        self.assertIn("Missing required value 'Year'.", validator.errors['year'])

    def test_validate_year_invalid(self):
        values = {'code': 'testcode', 'year': 'Nineteen Eighty Four'}
        validator = ValidateProject(values)
        self.assertIn('year', validator.errors)
        self.assertIn("Invalid year.", validator.errors['year'])

    def test_validate_brand_missing_required(self):
        values = {'code': 'testcode', 'brand': '', 'project_type': 'Commercial',
                  'has_server_folder': True}
        validator = ValidateProject(values)
        self.assertIn('brand', validator.errors)
        self.assertIn("Missing required value 'Brand'.", validator.errors['brand'])

    def test_validate_brand_not_required(self):
        values = {
            'code': 'testcode',
            'brand': '',
            'project_type': 'Feature Film',
            'has_server_folder': True,
        }
        validator = ValidateProject(values)
        self.assertNotIn('brand', validator.errors)

    def test_validate_fps_missing_required(self):
        values = {
            'code': 'testcode',
            'project_type': 'Commercial',
            'tb': 1,
            'technique': '3d',
            'fps': '',
        }
        validator = ValidateProject(values)
        self.assertIn('Missing values for fps', validator.warnings[0])

    def test_validate_fps_present(self):
        values = {'code': 'testcode', 'fps': '24', 'tb': 1}
        validator = ValidateProject(values)
        self.assertEqual(len(validator.warnings), 0)

    def test_validate_project_type_missing(self):
        values = {'code': 'testcode', 'project_type': ''}
        validator = ValidateProject(values)
        self.assertIn('project_type', validator.errors)
        self.assertIn("Missing required value 'Project Type'", validator.errors['project_type'])

    def test_validate_status_missing(self):
        values = {'code': 'testcode', 'status': ''}
        validator = ValidateProject(values)
        self.assertIn('status', validator.errors)
        self.assertIn("Missing required value 'Status'", validator.errors['status'])

    def test_missing_tb_warning(self):
        values = {'code': 'testcode', 'tb': ''}
        validator = ValidateProject(values)
        self.assertIn('Missing 24/7 id.', validator.warnings[0])

    def test_validator_valid_with_all_fields(self):
        values = {
            'code': 'testcode',
            'name': 'Valid Project',
            'department': 'Production',
            'year': '2022',
            'project_type': 'Short Film',
            'status': 'Completed',
            'tb': 'some_id',
            'fps': '24',
            'resolution': '1920x1080',
            'brand': 'Test Brand',
        }
        validator = ValidateProject(values)
        self.assertTrue(validator.valid)
        self.assertEqual(len(validator.errors), 0)
        self.assertEqual(len(validator.warnings), 0)

    def test_validate_fps_not_required(self):
        values = {'code': 'testcode', 'fps': '', 'tb': 1}
        validator = ValidateProject(values)
        self.assertEqual(len(validator.warnings), 0)

    def test_validate_year_invalid_format(self):
        values = {'code': 'testcode', 'year': '20213'}
        validator = ValidateProject(values)
        self.assertIn('year', validator.errors)
        self.assertIn("Invalid year.", validator.errors['year'])

    def test_validate_year_too_early(self):
        values = {'code': 'testcode', 'year': '1899'}
        validator = ValidateProject(values)
        self.assertIn('year', validator.errors)
        self.assertIn("Invalid year.", validator.errors['year'])

    def test_validate_code_valid(self):
        values = {'code': 'validcode'}
        validator = ValidateProject(values)
        self.assertNotIn('code', validator.errors)

    def test_validate_name_valid(self):
        values = {'code': 'validcode', 'name': 'Valid Project Name'}
        validator = ValidateProject(values)
        self.assertNotIn('name', validator.errors)

    def test_validate_department_valid(self):
        values = {'code': 'validcode', 'department': 'Production'}
        validator = ValidateProject(values)
        self.assertNotIn('department', validator.errors)

    def test_validate_year_valid(self):
        values = {'code': 'validcode', 'year': '2022'}
        validator = ValidateProject(values)
        self.assertNotIn('year', validator.errors)

    def test_validate_code_with_special_characters(self):
        values = {'code': 'valid_code'}
        validator = ValidateProject(values)
        self.assertNotIn('code', validator.errors)

    def test_validate_code_with_numbers(self):
        values = {'code': 'code123'}
        validator = ValidateProject(values)
        self.assertNotIn('code', validator.errors)

    @patch('qshot.api.project.validate.ProjectCache.all')
    def test_validate_code_not_assert_unique(self, mock_project_cache_all):
        mock_project_cache_all.return_value = [MockProject('BOOBOO')]
        values = {'code': 'unique_code'}
        validator = ValidateProject(values)
        self.assertNotIn('code', validator.errors)


class TestValidateProject2(unittest.TestCase):
    """
    Test missing name: Check if an error message is added to ERRORS['name'] when the 'name' value is missing.
    Test missing code: Check if an error message is added to ERRORS['code'] when the 'code' value is missing.
    Test invalid code: Check if an error message is added to ERRORS['code'] when the 'code' contains illegal characters.
    Test code starts with number: Check if an error message is added to ERRORS['code'] when the 'code' starts with a number.
    Test missing year: Check if an error message is added to ERRORS['year'] when the 'year' value is missing.
    Test invalid year: Check if an error message is added to ERRORS['year'] when the 'year' is not in the format 'YYYY'.
    Test missing brand: Check if an error message is added to ERRORS['brand'] when the 'brand' value is missing
    """
    def test_missing_name(self):
        values = {
            'code': '123',
            'year': '2022',
            'brand': 'ABC',
            'project_type': 'Feature Film'
        }
        result = validate(values)
        self.assertIn("Missing required value 'Name'.", result.ERRORS['name'])

    def test_missing_code(self):
        values = {
            'name': 'Project Name',
            'year': '2022',
            'brand': 'ABC',
            'project_type': 'Feature Film'
        }
        result = validate(values)
        self.assertIn("Missing required value 'Code'.", result.ERRORS['code'])

    def test_invalid_code(self):
        values = {
            'code': '123#',
            'name': 'Project Name',
            'year': '2022',
            'brand': 'ABC',
            'project_type': 'Feature Film'
        }
        result = validate(values)
        self.assertIn("Code contains illegal characters.", result.ERRORS['code'])

    def test_code_starts_with_number(self):
        values = {
            'code': '123abc',
            'name': 'Project Name',
            'year': '2022',
            'brand': 'ABC',
            'project_type': 'Feature Film'
        }
        result = validate(values)
        self.assertIn("Code cannot start with a number.", result.ERRORS['code'])

    def test_missing_year(self):
        values = {
            'code': '123',
            'name': 'Project Name',
            'brand': 'ABC',
            'project_type': 'Feature Film'
        }
        result = validate(values)
        self.assertIn("Missing required value 'Year'.", result.ERRORS['year'])

    def test_invalid_year(self):
        values = {
            'code': '123',
            'name': 'Project Name',
            'year': 'abcd',
            'brand': 'ABC',
            'project_type': 'Feature Film'
        }
        result = validate(values)
        self.assertIn("Invalid year.", result.ERRORS['year'])

    def test_missing_brand(self):
        values = {
            'code': '123',
            'name': 'Project Name',
            'year': '2022',
            'project_type': 'Commercial'
        }
        result = validate(values)
        self.assertIn("Missing required value 'Brand'.", result.ERRORS['brand'])

    def test_missing_not_so_important(self):
        values = {
            'code': '123',
            'name': 'Project Name',
            'year': '2022',
            'project_type': 'Feature Film',
            'extra_column': None
        }
        result = validate(values)
        self.assertIn("Missing values for extra_column.", result.WARNINGS['foo'])

if __name__ == '__main__':
    unittest.main()