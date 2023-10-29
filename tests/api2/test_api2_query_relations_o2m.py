# -*- coding: utf-8-*-
from __future__ import print_function as _print_function
import os, sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import _setup_testdata, _bootstrap
_bootstrap.unittesting_bootstrap()
sys.path.pop(0)

import qshot.constants as c
import qshot.api2 as api
import qshot.sql.session
import qshot.sql.model as m
from qshot.api2.query import QuerySet


class TestOneToMany(unittest.TestCase):
	def _doDingDang(self):
		p1 = m.Project(code='p1')
		p2 = m.Project(code='p2')
		p3 = m.Project(code='p3')
		self.assets = {
			'bobby': m.Asset(code='bobby', type='char'),
			'thing': m.Asset(code='thing', type='prop'),

			'billy': m.Asset(code='billy', type='char'),
			'house': m.Asset(code='house', type='set', description='foo'),

			'benny': m.Asset(code='benny', type='char'),
			'road': m.Asset(code='road', type='set'),
		}
		p1.assets = [
		    self.assets['bobby'],
		    self.assets['thing'],
		]
		p2.assets = [
		    self.assets['benny'],
		    self.assets['house']
		]
		p3.assets = [
		    self.assets['billy'],
		    self.assets['road']
		]
		self.p1, self.p2, self.p3 = p1, p2, p3

	def _condition(self, filters=None, operator='all'):
		filters = filters or [['type', 'is', 'Set']]
		return {
			'conditions': [
				{
					'join_path': 'assets.Asset',
					'operator': operator,
					'conditions': filters
				}
			],
			'operator': 'all'
		}

	def test_query(self):
		queee = QuerySet(
			entity_type='Project',
			conditions=self._condition(),
			#secret_argument='UNITTEST'
		)
		statement = queee.format_query(pretty=False).replace('`', '')
		assert 'FROM Project JOIN Asset' in statement
		assert "AND Asset.type = 'Set'" in statement

	def test_find(self):
		_setup_testdata.start_session(create_stuff=False)
		self._doDingDang()

		[x.add_to_session() for x in (self.p1, self.p2, self.p3)]
		self.p1.commit()

		##from qshot.sql.model import Project, Asset
		##query = Project.query().join(Project.assets).filter(Asset.type=='Set')
		##assert len(query.all()) == 0
		##ballz = qshot.sql.helpers.print_query(query)

		query1 = qshot.api2.find(
		    'Project', self._condition([['type', 'is', 'Set']]) # case sensitive in SqLite!
			)
		assert [prj.code for prj in query1.execute()] == ['p2', 'p3']

		# multiple clauses, ALL/AND
		query2 = qshot.api2.find(
			'Project',
			self._condition(
				[['type', 'is', 'Set'],
		         ['description', 'is', 'foo']]
			),  # case sensitive in SqLite!
		)
		assert [prj.code for prj in query2.execute()]== ['p2']

		# multiple clauses, ANY/OR
		query3 = qshot.api2.find(
			'Project',
			self._condition(
				[['type', 'is', 'Prop'],
		         ['description', 'is', 'foo']],
		        operator='any'
			),
		)
		self.assertEqual(
			[prj.code for prj in query3.execute()],
			['p1', 'p2']
		)

		# We had to add stuff to db here, in order for find() to work, so
		# restart db session to leave things nice and tidy for the next test method
		_setup_testdata.start_session(create_stuff=False)

	def test_do_relational(self):
		from qshot.api2.query_condition import _do_relational

		# call condition functions directly
		expression, instr_attr = _do_relational(
		    m.Project, self._condition()['conditions'][0]
		)
		assert (
			expression.left.table.name, expression.left.name, expression.right.value
			) == ('Asset', 'type', 'Set')
		assert str(instr_attr) == 'Project.assets'

	def test_do_condition(self):
		# the required  joins are added to a
		from qshot.api2.query_condition import do_condition

		joins = []
		expression = do_condition(m.Project, self._condition(), joins)
		assert (
			expression.left.table.name, expression.left.name, expression.right.value
			) == ('Asset', 'type', 'Set')
		assert joins == [m.Project.assets]

	def test_multiple_relations(self):
		self._doDingDang()

		seqs = {
		    'q1': m.Sequence('seq1', title='foo', project=self.p1),
		    'q2': m.Sequence('q002', title='bar', project=self.p2),
		    'q3': m.Sequence('s3',   title='bar', tagstr='poof', project=self.p3),
		}
		[x.add_to_session() for x in (self.p1, self.p2, self.p3)]
		self.p1.commit()

		#from qshot.sql.model import Project, Asset, Sequence
		#query = Project.query(
		#    ).join(
		#        Project.assets,
		#        Project.sequences
		#        ).filter(
		#            Asset.type=='Set',
		#            Sequence.title=='bar'
		#        )
		#query.all()
		#qshot.sql.helpers.print_query(query)

		# multiple clauses, ALL/AND
		conditions = {
		    'conditions': [
		        {
		            'join_path': 'assets.Asset',
		            'operator': 'all',
		            'conditions': [['type', 'is', 'Set']],
		        }, {
		            'join_path': 'sequences.Sequence',
		            'operator': 'all',
		            'conditions': [['title', 'is', 'bar']],
		        },
		    ],
		    'operator': 'all',
		}
		query2 = qshot.api2.find('Project', conditions.copy())
		assert [prj.code for prj in query2.execute()]== ['p2', 'p3']

		conditions['conditions'][1]['conditions'].append(['tagstr', 'is', 'poof'])
		query3 = qshot.api2.find('Project', conditions.copy())
		assert [prj.code for prj in query3.execute()]== ['p3']


from unittest.mock import patch, Mock
import qshot.api2.query_condition

class TestMockRelationships(unittest.TestCase):
	"""Lazy ass ChatGPT tests"""

	def setUp(self):
		self.mock_table = Mock()
		self.mock_table.__tablename__ = 'Shot'
		self.condition = {
		    'conditions': [['code', 'is', 'billy']],
		    'join_path': 'assets.Asset',
		    'operator': 'all'
		}
		self.patcher_m = patch('qshot.api2.query_condition.m')
		self.mock_m = self.patcher_m.start()
		self.mock_m.TABLES = {'Asset': Mock()}

		self.patcher_log = patch('qshot.api2.query_condition.LOG')
		self.mock_log = self.patcher_log.start()

		self.patcher_get_column_schema = patch('qshot.api2.query_condition._get_column_schema')
		self.mock_get_column_schema = self.patcher_get_column_schema.start()

	def tearDown(self):
		self.patcher_m.stop()
		self.patcher_log.stop()
		self.patcher_get_column_schema.stop()

	def test_o2m_relationship(self):
		self.mock_m.TABLES = {'Asset': Mock()}
		schema = {
		    'relationship_type': 'o2m',
		    'name': 'assets',
		}
		self.mock_get_column_schema.return_value = schema

		with patch('qshot.api2.query_condition.do_condition') as mock_do_condition:
			mock_do_condition.return_value = Mock()
			expression, attr = qshot.api2.query_condition._do_relational(
			    self.mock_table, self.condition
			)

			mock_do_condition.assert_called_once_with(
			    self.mock_m.TABLES['Asset'],
			    self.condition,
			    cond_joins = None,
			    debug = {'rel': 'o2m'}
			)
			self.assertIsNotNone(expression)
			self.assertIsNotNone(attr)

	def test_m2o_relationship(self):
		schema = {
		    'relationship_type': 'm2o',
		    'name': 'assets',
		}
		self.mock_get_column_schema.return_value = schema

		with patch('qshot.api2.query_condition._one_to_many') as mock_one_to_many:
			mock_one_to_many.return_value = Mock()
			expression, attr = qshot.api2.query_condition._do_relational(
			    self.mock_table, self.condition
			)

			mock_one_to_many.assert_called_once()
			self.assertIsNotNone(expression)
			self.assertIsNone(attr)

	def test_m2m_relationship(self):
		self.mock_m.TABLES = {'Asset': Mock()}
		schema = {
		    'relationship_type': 'm2m',
		    'name': 'assets',
		}
		self.mock_get_column_schema.return_value = schema

		with patch('qshot.api2.query_condition.do_condition') as mock_do_condition:
			mock_do_condition.return_value = Mock()
			expression, attr = qshot.api2.query_condition._do_relational(
			    self.mock_table, self.condition
			)

			mock_do_condition.assert_called_once_with(
			    self.mock_m.TABLES['Asset'], self.condition,
			    cond_joins=None, debug={'rel': 'm2m'}
			)
			self.assertIsNotNone(expression)
			self.assertIsNotNone(attr)

if __name__ == '__main__':
	unittest.main()