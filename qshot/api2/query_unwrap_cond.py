def unwrap_conditions(conditions, default_operator='all'):
	"""
	Recursively searches for an operator in nested conditions and untangles conditions
	to ensure a standard format of a conditions dict is returned.

	Args:
	    conditions (dict or list): The conditions, which may be deeply nested or varied in format.
	    default_operator (str): The default operator to use if none is explicitly provided in the conditions.

	Returns:
	    dict: A standardized conditions dict with 'operator' and 'conditions' keys.
	"""
	# Base case: if conditions is directly a list, wrap it with default operator
	if isinstance(conditions, list):
		return {'operator': default_operator, 'conditions': conditions}

	# If conditions is a dict and contains 'conditions' key
	if 'conditions' in conditions:
		# Extract operator if present, or use default
		operator = conditions.get('operator', default_operator)
		nested_conditions = conditions['conditions']

		# Recurse if nested_conditions is a dict, to untangle further
		if isinstance(nested_conditions, dict):
			return unwrap_conditions(nested_conditions, default_operator=operator)

		# If nested_conditions is a list, return with the found or default operator
		if isinstance(nested_conditions, list):
			return {'operator': operator, 'conditions': nested_conditions}

	# If conditions is a dict but doesn't fit above patterns, wrap it as a single condition list
	return {'operator': default_operator, 'conditions': [conditions]}

import unittest

# Assuming unwrap_conditions is defined as provided earlier

class TestExtractConditions(unittest.TestCase):
	def test_simple_list_conditions(self):
		conditions = ['status', 'is', 'active']
		expected = {'operator': 'all', 'conditions': conditions}
		result = unwrap_conditions(conditions)
		self.assertEqual(result, expected)

	def test_nested_conditions_with_operator(self):
		conditions = {'operator': 'any', 'conditions': [['status', 'is', 'active']]}
		result = unwrap_conditions(conditions)
		self.assertEqual(result, conditions)

	def test_deeply_nested_conditions(self):
		conditions = {'conditions': {'conditions': [['status', 'is', 'active']], 'operator': 'any'}}
		expected = {'operator': 'any', 'conditions': [['status', 'is', 'active']]}
		result = unwrap_conditions(conditions)
		self.assertEqual(result, expected)

	def test_missing_operator_defaults_to_all(self):
		conditions = {'conditions': [['status', 'is', 'active']]}
		expected = {'operator': 'all', 'conditions': [['status', 'is', 'active']]}
		result = unwrap_conditions(conditions)
		self.assertEqual(result, expected)

	def test_incorrect_conditions_format(self):
		# Assuming the function should handle incorrect formats gracefully
		conditions = "incorrect format"
		expected = {'operator': 'all', 'conditions': ["incorrect format"]}
		result = unwrap_conditions(conditions)
		self.assertEqual(result, expected)

	def test_condition_dict_without_conditions_key(self):
		# This tests how the function should behave if a dict without 'conditions' key is passed
		conditions = {'some_key': 'some_value'}
		expected = {'operator': 'all', 'conditions': [{'some_key': 'some_value'}]}
		result = unwrap_conditions(conditions)
		self.assertEqual(result, expected)

# This code block is necessary to run the tests when the script is executed.
if __name__ == '__main__':
	unittest.main()
