# -*- coding: utf-8-*-
import os, sys, time
import unittest
from unittest.mock import patch, Mock

os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import _setup_testdata, _bootstrap # type: ignore
_bootstrap.unittesting_bootstrap()
sys.path.pop(0)

import qshot.constants as c
import qshot.sql.session
import qshot.sql.model as m

if 'api2' in __file__:
	import qshot.api2 as api
	from qshot.api2.query import QuerySet
	from qshot.api2 import query_condition
	api_name = 'qshot.api2'
else:
	import qshot.api as api
	from qshot.api.query import QuerySet
	from qshot.api import query_condition
	api_name = 'qshot.api'


class _base(unittest.TestCase):

	def __init__(self, x):
		super(_base, self).__init__(x)
		self.startSession()

	def startSession(self):
		"""Set up a clean SqLite database and replace the one currently in use on
		all model tables - then add default test data.

		We don't need to run this with every test method; only after running
		methods that change the data"""
		self.session = _setup_testdata.start_session()
		_setup_testdata.assign_assets_to_shots(self.session)



class AssetQuery_RelationsBalooba(_base):
	# This test sometimes fails if AssetQueryTest_CompareToOldhas already run
	# Exception: DetachedInstanceError: Instance <Project at 0x8b94848> is not bound to a Session ...
	def __init__(self, x):
		super(AssetQuery_RelationsBalooba, self).__init__(x)

		prj = self.prj = m.Project('movie'+str(id(self)))
		s1 = self.s1 = m.Shot('s1', project=prj)
		s2 = self.s2 = m.Shot('s2', project=prj)
		s3 = self.s3 = m.Shot('s3', project=prj)

		self.assets = {
		    'bobby':  m.Asset('bobby', prj, shots=[s1]),
		    'larry':  m.Asset('larry', prj, shots=[s1, s2]),
		    'benny':  m.Asset('benny', prj, shots=[s1]),
		    'terry':  m.Asset('terry', prj)
		}
		##users = {
		##    'frank': m.User('Frank'),
		##    'ollie': m.User('Ollie'),
		##    'ward': m.User('Ward')
		##}

		self.tasks = {
		    'bobby_model':  m.Task('bobby_model',  asset=self.assets['bobby'],  step='model',  status='fin'),
		    'bobby_rig':    m.Task('bobby_rig',    asset=self.assets['bobby'],  step='rig',    status='ip'),
		    'larry_model':  m.Task('larry_model',  asset=self.assets['larry'],  step='model',  status='fin'),
		    'larry_rig':    m.Task('larry_rig',    asset=self.assets['larry'],  step='rig',    status='ip'),
		    'benny_model':  m.Task('benny_model',  asset=self.assets['benny'],  step='model',  status='fin'),
		    'benny_model':  m.Task('benny_model',  asset=self.assets['benny'],  step='rig',    status='rej'),
		}
		self.prj.add_to_session(True)
		self.prj.commit()

	def _do_query(self, join_path, filters):
		cond = {
		    'conditions': [
		        ['project_id','is', self.prj.id],
		        {'join_path': join_path, 'operator': 'all',
		         'conditions': filters}]}

		entities = api._fnd('Asset', cond)
		return cond, entities, [x.code for x in entities]

	def test_1_shitThatWorks(self):
		"""
		SELECT `asset`.*
		FROM   asset
			   JOIN x_shot_asset AS x_Shot_Asset_1
				 ON `asset`.id = x_Shot_Asset_1.asset_id
			   JOIN shot
				 ON `shot`.id = x_Shot_Asset_1.shot_id
		WHERE  `asset`.retired = 0
			   AND `asset`.project_id = 8
			   AND `shot`.code = 's1'
		ORDER  BY `asset`.code
		"""
		cond, ents, names = self._do_query(
			'tasks.Task', [['status', 'is', 'ip'], ['step', 'is', 'rig']]
		)
		assert names == ['bobby', 'larry']

		cond, ents, names = self._do_query('shots.Shot', [['code', 'is', 's1']])
		assert names == ['benny', 'bobby', 'larry']

		cond, ents, names = self._do_query('shots.Shot', [['code', 'is', 's2']])
		assert names == ['larry']

	def test_wrong_result_cause_we_need_to_use_table_aliases(self):
		# Here we want to get benny and bobby, but NOT larry, since s2 is assigned to him.
		# But somehow we're matching larry because the s1 assignment is NOT s2.
		# Guess we need to use aliases and stuff for this query, which is a pain

		# Here we actually test that the queries return the WRONG result
		from sqlalchemy.orm import aliased

		cond, ents, names = self._do_query('shots.Shot', [['code', 'is_not', 's2']])
		assert names == [u'benny', u'bobby', u'larry'] #SO WRONG!

		Asset, Shot = m.Asset, m.Shot
		"""
		from qshot.sql.model import Shot, Asset, Task, sqh, or_, and_
		from sqlalchemy.orm import aliased
		Task2 = aliased(Task)
		query = Shot.query()\
					 .join(Shot.assets)\
					 .join(Asset.tasks)\
					 .filter(Shot.project_id==281)\
					 .filter(and_(
						 and_(
							 Task.step.in_(['design', 'model']),
										   Task.status=='ip',
							and_(
								 Task2.step=='rig',
								Task2.status=='ip')
						 )))

		"""
		query = m.Asset.query(Asset) \
		               .join(Asset.shots) \
		               .filter(Asset.project_id==self.prj.id) \
		               .order_by(Asset.code)

		# No aliases, so result is wrong!
		tm = time.time()
		wrongness = query.filter(Shot.code=='s1') \
		                 .filter(Shot.code!='s2')
		result = [x.code for x in wrongness.all()]
		assert result == ['benny', 'bobby', 'larry']
		print('Wrong query: {:.2f}'.format(time.time()-tm))

		# This is how to get the correct result
		# But sometimes it's slow as FUCK, and sometimes it isn't! Why?
		tm = time.time()
		rightieness = query.filter(Shot.code=='s1',
		                           aliased(Shot).code!='s2')
		result = [x.code for x in rightieness.all()]
		assert result == [u'benny', u'bobby', u'larry'] # NO, WRONG, JESUS WHY
		# FUCKING CHRIST ON A STICK
		print('Correct/slow alias query: {:.2f}'.format(time.time()-tm))


class TestOneToMany(unittest.TestCase):
	def _createStuff(self):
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
		queee = QuerySet('Project', self._condition())
		statement = queee.format_query(pretty=False).replace('`', '')
		assert 'FROM Project JOIN Asset' in statement
		assert "AND Asset.type = 'Set'" in statement

	def test_find(self):
		_setup_testdata.start_session(create_stuff=False)
		self._createStuff()

		[x.add_to_session() for x in (self.p1, self.p2, self.p3)]
		self.p1.commit()

		##from qshot.sql.model import Project, Asset
		##query = Project.query().join(Project.assets).filter(Asset.type=='Set')
		##assert len(query.all()) == 0
		##ballz = qshot.sql.helpers.print_query(query)

		query1 = api.find(
		    'Project', self._condition([['type', 'is', 'Set']]) # case sensitive in SqLite!
			)
		assert [prj.code for prj in query1.execute()] == ['p2', 'p3']

		# multiple clauses, ALL/AND
		query2 = api.find(
			'Project',
			self._condition(
				[['type', 'is', 'Set'],
		         ['description', 'is', 'foo']]
			),  # case sensitive in SqLite!
		)
		assert [prj.code for prj in query2.execute()]== ['p2']

		# multiple clauses, ANY/OR
		query3 = api.find(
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
		# call condition functions directly
		expression, instr_attr = query_condition._do_relational(
		    m.Project, self._condition()['conditions'][0]
		)
		assert (
			expression.left.table.name, expression.left.name, expression.right.value
			) == ('Asset', 'type', 'Set')
		assert str(instr_attr) == 'Project.assets'

	def test_do_condition(self):
		# the required  joins are added to a
		joins = []
		expression = query_condition.do_condition(m.Project, self._condition(), joins)
		assert (
			expression.left.table.name, expression.left.name, expression.right.value
			) == ('Asset', 'type', 'Set')
		assert joins == [m.Project.assets]

	def test_multiple_relations(self):
		self._createStuff()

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
		query2 = api.find('Project', conditions.copy())
		assert [prj.code for prj in query2.execute()]== ['p2', 'p3']

		conditions['conditions'][1]['conditions'].append(['tagstr', 'is', 'poof'])
		query3 = api.find('Project', conditions.copy())
		assert [prj.code for prj in query3.execute()]== ['p3']

		# Filters ought to look something like this:
		"""
		'conditions': [
			['assets', 'is', [['type', 'is', 'Set']]],
			['sequence', 'is', [['title', 'is', 'bar']]]
		],
		'conditions': [
			['assets.type', 'is', 'Set'],
			['sequence.title', 'is', 'bar']]
		],
		"""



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
		self.patcher_m = patch(api_name + '.query_condition.m')
		self.mock_m = self.patcher_m.start()
		self.mock_m.TABLES = {'Asset': Mock()}

		self.patcher_log = patch(api_name + '.query_condition.LOG')
		self.mock_log = self.patcher_log.start()

		self.patcher_get_column_schema = patch(api_name + '.query_condition._get_column_schema')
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

		with patch(api_name + '.query_condition.do_condition') as mock_do_condition:
			mock_do_condition.return_value = Mock()
			expression, attr = query_condition._do_relational(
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

		with patch(api_name + '.query_condition._one_to_many') as mock_one_to_many:
			mock_one_to_many.return_value = Mock()
			expression, attr = query_condition._do_relational(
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

		with patch(api_name + '.query_condition.do_condition') as mock_do_condition:
			mock_do_condition.return_value = Mock()

			# Call `query_condition._do_relational`.
			#This will be calling `query_condition.do_condition()`, which we are mocking
			expression, attr = query_condition._do_relational(
			    table=self.mock_table, cond=self.condition
			)

			mock_do_condition.assert_called_once_with(
				table=self.mock_m.TABLES['Asset'],
				condition=self.condition,
				cond_joins=None,
				debug={'rel': 'm2m'}
			)
			self.assertIsNotNone(expression)
			self.assertIsNotNone(attr)


if __name__ == '__main__':
	unittest.main()