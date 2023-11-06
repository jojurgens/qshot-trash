import os, sys
import unittest
from unittest.mock import patch, Mock

sys.path.insert(0, os.path.dirname(__file__))
import _setup_testdata, _bootstrap
_bootstrap.unittesting_bootstrap()
sys.path.pop(0)

if 'api2' in __file__:
	from qshot import api2 as api
	from qshot.api2.entity_relations import FetchOneToMany
	api_name = 'qshot.api2'
else:
	from qshot import api
	from qshot.api.entity_relations import FetchOneToMany
	api_name = 'qshot.api'



class TestFetchOneToMany2(unittest.TestCase):

	class MockShot(Mock):
		def __getitem__(self, k):
			if k=='id':
				return self._id
			return self.__dict__[k]

		def __getattr__(self, k):
			if k=='DATA':
				return self.__dict__

	def setUp(self):
		self.entity_mock = self.MockShot(spec=api.entitylist.ShotEntity)
		self.entity_mock.entity_type = 'Shot'
		print(		self.entity_mock.entity_type)
		self.entity_mock._id = 1

	def test_relation_column_default(self):
		"""
		Test that if no relation_column is provided, it's automatically set based on the entity's type.
		"""
		# Setup
		with patch('qshot.sql.util.introspect.is_one_to_many', return_value=True), \
             patch(api_name + '.entity_relations._fnd', return_value=[]):  # Mock the required functions

			# Act
			fetcher = FetchOneToMany(self.entity_mock, 'LinkType')

			# Assert
			self.assertEqual(fetcher.relation_column, 'testentity_id')  # Default is entity_type in lowercase + '_id'

	def test_relation_column_custom(self):
		"""
		Test that if a relation_column is provided, it's utilized.
		"""
		# Setup
		with patch('qshot.sql.util.introspect.is_one_to_many', return_value=True), \
             patch(api_name + '.entity_relations._fnd', return_value=[]):  # Mock the required functions

			# Act
			custom_column = 'custom_column'
			fetcher = FetchOneToMany(self.entity_mock, 'LinkType', relation_column=custom_column)

			# Assert
			self.assertEqual(fetcher.relation_column, custom_column)

	def test_project_arg(self):
		"""
		Test that project_arg is set correctly.
		"""
		project_arg = 'test_project'
		fetcher = FetchOneToMany(self.entity_mock, 'LinkType', project=project_arg)
		self.assertEqual(fetcher.project_arg, project_arg)

	def test_relation_filter_default(self):
		"""
		Test the default value of relation_filter when not provided.
		"""
		fetcher = FetchOneToMany(self.entity_mock, 'LinkType')
		self.assertIsNone(fetcher.relation_filter)

	def test_relation_filter_custom(self):
		"""
		Test that relation_filter is set correctly when provided.
		"""
		relation_filter = {'key': 'value'}
		fetcher = FetchOneToMany(self.entity_mock, 'LinkType', relation_filter=relation_filter)
		self.assertEqual(fetcher.relation_filter, relation_filter)

	def test_filters_default(self):
		"""
		Test the default value of filters when not provided.
		"""
		fetcher = FetchOneToMany(self.entity_mock, 'Task')
		self.assertEqual(fetcher.filters, [])

	def test_filters_custom(self):
		"""
		Test that filters are set correctly when provided.
		"""
		filters = [['code', 'is', 'foo'], ['step', 'is', 'poo']]
		with patch('qshot.sql.util.introspect.is_one_to_many', return_value=True):
			fetcher = FetchOneToMany(
				self.entity_mock, 'Task', filters=filters, set_backref=False)
		for x in filters:
			assert x in fetcher.filters
		assert fetcher.filters[-1][0] == 'shot_id'

# Run the tests
if __name__ == '__main__':
	unittest.main()
