import unittest
from qshot.api.project import validate

class TestValidate(unittest.TestCase):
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