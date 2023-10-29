"""
* test_rel_fetch_o2m_integration.py contains integration tests that use SqlLite and perform real database queries
* test_rel_fetch_o2m_unit.py mocks everything else (mostly) and tests FetchOneToMany in isolation
"""

import os, sys
import unittest
from unittest.mock import patch, Mock

os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import _setup_testdata, _bootstrap # type: ignore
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


class MockEntity(Mock):

	def __getitem__(self, k):
		if k=='id':
			return self._id
		return self.__dict__[k]

	def __getattr__(self, k):
		if k=='DATA':
			return self.__dict__

	def set_relationship_attr(*args, **kwargs):
		print('set_relationship_attr', args, kwargs)


class TestFetchOneToMany_RealSchema(unittest.TestCase):

	# FixMe: We need more tests here for more complesx cases where relation column MUST be provided
	# FixMe: Test FetchOneToMany._set_attr in isolation

	_entity_id = 987654321
	def setUp(self):
		self.mockEntity = MockEntity(spec=api.entitylist.ShotEntity)
		self.mockEntity.entity_type = 'Shot'
		self.mockEntity.id = self._entity_id

	expect_filters = [['shot_id', 'is', [_entity_id]]]
	expect_args = {
	    'backref_attr_on_parent': '',
	    'link_type': 'Task',
	    'relation_column': 'shot_id',
	    'set_attribute': True,
	    'set_backref': True
	}

	@patch('qshot.sql.util.introspect.is_one_to_many', return_value=True)
	@patch(api_name + '.entity_relations._fnd', return_value=[])
	@patch(api_name + '.entity_relations.FetchOneToMany._set_attr')
	def test_relation_defaults(self, *patches):
		"""
		Test that if no relation_column is provided, it's automatically set based on
		the entity's type.
		"""
		fetcher = FetchOneToMany(self.mockEntity, 'Task')
		self.assertEqual(fetcher.args, self.expect_args)

	# Run a couple of times with less and less patches to isolate failures
	@patch('qshot.sql.util.introspect.is_one_to_many', return_value=True)
	@patch(api_name + '.entity_relations._fnd', return_value=[])
	@patch(api_name + '.entity_relations.FetchOneToMany._set_attr')
	def test_default_filters(self, *patches):
		"""
		Test that if no relation_column is provided, filters are automatically set to entity.id
		"""
		fetcher = FetchOneToMany(self.mockEntity, 'Task')
		self.assertEqual(fetcher.filters, self.expect_filters)


	# Run the above a couple of times with less and less patches to isolate failures:

	#@patch('qshot.sql.util.introspect.is_one_to_many', return_value=True)
	@patch(api_name + '.entity_relations._fnd', return_value=[])
	@patch(api_name + '.entity_relations.FetchOneToMany._set_attr')
	def test_with_introspect_is_one_to_many(self, *patches):
		fetcher = FetchOneToMany(self.mockEntity, 'Task')
		self.assertEqual(fetcher.args, self.expect_args)
		self.assertEqual(fetcher.filters, self.expect_filters)

	@patch('qshot.sql.util.introspect.is_one_to_many', return_value=True)
	@patch(api_name + '.entity_relations._fnd', return_value=[])
	#@patch(api_name + '.entity_relations.FetchOneToMany._set_attr')
	def test_with_set_attr(self, *patches):
		fetcher = FetchOneToMany(self.mockEntity, 'Task')
		self.assertEqual(fetcher.args, self.expect_args)
		self.assertEqual(fetcher.filters, self.expect_filters)

	def test_without_patches(self, *patches):
		fetcher = FetchOneToMany(self.mockEntity, 'Task')
		self.assertEqual(fetcher.args, self.expect_args)
		self.assertEqual(fetcher.filters, self.expect_filters)

	# ..................................................................................


	@patch('qshot.sql.util.introspect.is_one_to_many', return_value=True)
	@patch(api_name + '.entity_relations._fnd', return_value=[])
	@patch(api_name + '.entity_relations.FetchOneToMany._set_attr')
	def test_extra_filters(self, *patches):
		"""
		Test that relation_filter is set correctly when extra filters are provided.
		"""
		fetcher = FetchOneToMany(self.mockEntity, 'Task', [['code', 'is', 'bar']])
		self.assertEqual(
		    fetcher.filters,
		    [['code', 'is', 'bar'], ['shot_id', 'is', [987654321]]]
		)


class TestFetchOneToMany_ImaginarySchema(unittest.TestCase):

	# FixMe: We need more tests here for more complesx cases where relation column MUST be provided
	# FixMe: Test FetchOneToMany._set_attr in isolation

	_entity_id = 987654321
	expect_filters = [['foo_id', 'is', [_entity_id]]]
	expect_args = {
	    'backref_attr_on_parent': '',
	    'link_type': 'Bar',
	    'relation_column': 'foo_id',
	    'set_attribute': True,
	    'set_backref': True
	}

	def setUp(self):
		self.mockEntity = MockEntity(spec=api.entitylist.ShotEntity)
		self.mockEntity.entity_type = 'Foo'
		self.mockEntity.id = self._entity_id

		patches = [
			patch('qshot.sql.util.introspect.is_one_to_many', return_value=True),
			patch(api_name + '.entity_relations._fnd', return_value=[]),
			patch(api_name + '.entity_relations.FetchOneToMany._set_attr')
		]
		self.mocks = [p.start() for p in patches]

	def tearDown(self):
		for mock in self.mocks:
			mock.stop()

	def test_1_relation_defaults(self, *pathches):
		"""
		Test that if no relation_column is provided, it's automatically set based on
		the entity's type.
		"""
		fetcher = FetchOneToMany(self.mockEntity, 'Bar')
		self.assertEqual(fetcher.args, self.expect_args)

	def test_2_default_filters(self, *pathches):
		"""
		Test that if no relation_column is provided, filters are automatically set to entity.id
		"""
		fetcher = FetchOneToMany(self.mockEntity, 'Bar')
		self.assertEqual(fetcher.filters, self.expect_filters)

	def test_custom_relation_column(self):
		"""
		Test that if a relation_column is provided, it's utilized.
		"""
		fetcher = FetchOneToMany(
			self.mockEntity, 'Bar',
			relation_column = 'link_to_Foo on_bar', # should be a separate test for this arg, but whatev
			backref_attr_on_parent = 'link_to_Bar_on_Foo'
		)

		self.assertDictContainsSubset({
			'backref_attr_on_parent': 'link_to_Bar_on_Foo',
			'relation_column': 'link_to_Foo on_bar',
		}, fetcher.args)
		self.assertEqual(fetcher.filters, [['link_to_Foo on_bar', 'is', [987654321]]])

# Run the tests
if __name__ == '__main__':
	unittest.main()