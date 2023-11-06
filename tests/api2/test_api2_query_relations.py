# -*- coding: utf-8-*-
from __future__ import print_function as _print_function
import os, sys, time
import unittest
from unittest.mock import patch, Mock

sys.path.insert(0, os.path.dirname(__file__))
import _setup_testdata, _bootstrap # type: ignore
_bootstrap.unittesting_bootstrap()
sys.path.pop(0)

import qshot.constants as c
import qshot.sql.session
import qshot.sql.model as m

if 'api2' in __file__:
	import qshot.api2 as api
	from qshot.api2.query import QuerySet
	from qshot.api2 import query_custom
	from qshot.api2 import query_condition
	api_name = 'qshot.api2'
else:
	import qshot.api as api
	from qshot.api.query import QuerySet
	from qshot.api import query_custom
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


class AssetQueryTest_CompareToOld(_base):
	"""
	Ensure new query system yields same results as old one.

	The ugly old system - still used by Qshot gui - FIRST does the asset query
	with `query_custom.filter_shots_by_assets`. This returns the ids for shots
	linked to assets found, and we then fetch shots with matching ids.

	The new system does a proper join, with a semi ugly condition syntax which we'll eventually improve: ::

	   {'conditions': [['project_id', 'is', 1003],
					   {'conditions': [['code', 'is', 'langemann']],
						'join_path': 'assets.Asset',
						'operator': 'all'}]}

		SELECT Shot.* FROM Shot
		   JOIN x_Shot_Asset AS x_Shot_Asset_1 ON Shot.id = x_Shot_Asset_1.Shot_id
		    JOIN Asset ON Asset.id = x_Shot_Asset_1.Asset_id
		   WHERE Shot.retired = 0
			  AND Shot.project_id = 1003
			  AND Asset.code = 'langemann' AND Asset.project_id= 1003
			  ORDER BY Shot.code


	The ugly old system - still used by Qshot gui - FIRST does the asset query
	with `query_custom.filter_shots_by_assets`. This returns the ids for shots
	linked to assets found, and we then fetch shots with matching ids.

	The new system does a proper join, with a semi ugly condition syntax which we'll eventually improve: ::

	   {'conditions': [['project_id', 'is', 1003],
                       {'conditions': [['code', 'is', 'langemann']],
                        'join_path': 'assets.Asset',
                        'operator': 'all'}]}

        SELECT Shot.* FROM Shot
           JOIN x_Shot_Asset AS x_Shot_Asset_1 ON Shot.id = x_Shot_Asset_1.Shot_id
            JOIN Asset ON Asset.id = x_Shot_Asset_1.Asset_id
           WHERE Shot.retired = 0
              AND Shot.project_id = 1003
              AND Asset.code = 'langemann' AND Asset.project_id= 1003
              ORDER BY Shot.code
	"""

	def _setup_old_query(self):
		data = self.session['data']
		assets = data['assets']
		shots1 = data['shots1']
		billy, bobby, benny = assets['billy'], assets['bobby'], assets['benny']

		# entities must have ids
		billy.commit()
		return data, assets, shots1, billy, bobby, benny

	def _do_old_query(self, args, expect_filter_ids, expect_querystr, expect_length, expect_result_ids):
		"""
		Butt ugly hack for finding shots that cotain certain assets.
		It queries shots or seqs with given asset assigned, and returns the seq/shot_ids

			SELECT Shot.id, Shot.code FROM Shot
				INNER JOIN x_Shot_Asset AS x_Shot_Asset_1 ON Shot.id = x_Shot_Asset_1.Shot_id
				INNER JOIN Asset ON Asset.id = x_Shot_Asset_1.Asset_id
			 WHERE Shot.retired = 0
				AND Shot.project_id=1
				AND `Asset`.code = 'billy'
			 GROUP BY Shot.id ORDER BY Shot.code #8e421
		 """
		shot_filter = query_custom.filter_shots_by_assets(**args)
		assert sorted(shot_filter[0][2]) == expect_filter_ids

		shot_query = QuerySet(entity_type='Shot', conditions={'conditions': shot_filter})
		if expect_querystr not in shot_query.format_query(pretty=False):
			print(shot_query.format_query(pretty=False).split('WHERE')[-1])
			print(expect_querystr)
			raise AssertionError('not expected querystr')
		#\nWHERE `Shot`.retired = false\n\tAND `Shot`.id IN (43811, 43812, 43813)

		result = shot_query.query_all()
		assert len(result) == expect_length
		assert [x.id for x in result] == expect_result_ids

	def test_1a_old_query(self):
		data, assets, shots1, billy, bobby, benny = self._setup_old_query()

		args = {
			'filters': [['assets', 'contains', [billy]]],
			'project_id': data['project'].id}
		self._do_old_query(
			args,
			expect_filter_ids = [shots1[1].id, shots1[2].id, shots1[3].id],
			expect_querystr = (
				"WHERE `Shot`.retired = false AND `Shot`.id IN (2, 3, 4)"
				if qshot.sql.SQA_1_4 else
				"WHERE `Shot`.retired = 0 AND `Shot`.id IN (2, 3, 4)"),
			expect_length = 3,
			expect_result_ids = [shots1[1].id, shots1[2].id, shots1[3].id])

	def test_2a_old_query(self):
		data, assets, shots1, billy, bobby, benny = self._setup_old_query()

		args = {
			'filters': [['assets', 'contains', (billy, bobby)]],
			'project_id': data['project'].id}

		self._do_old_query(
			args,
			expect_filter_ids = [shots1[0].id, shots1[1].id, shots1[2].id, shots1[3].id],
			expect_querystr = (
				"WHERE `Shot`.retired = false AND `Shot`.id IN (1, 2, 3, 4)"
				if qshot.sql.SQA_1_4 else
				"WHERE `Shot`.retired = 0 AND `Shot`.id IN (1, 2, 3, 4)"
				),
			expect_length=4,
			expect_result_ids = [shots1[0].id, shots1[1].id, shots1[2].id, shots1[3].id]
		)

	def _test_do_new_query(self, shot_filters, asset_filters, expect_length,
						   query_str, expect_result_ids):
		# This tests cond_joins > query.join(cond_joins[0])

		data = self.session['data']
		cond = {
			'conditions': [
				['project_id','is', data['project']['id']],
				{c.JOIN_PATH: 'assets.Asset',
				 'operator': 'all',
				 'conditions': asset_filters
				 }]}
		if shot_filters:
			cond['conditions'].extend(shot_filters)

		shot_query = QuerySet(entity_type='Shot', conditions=cond)
		assert query_str in shot_query.format_query(pretty=False)

		result = shot_query.query_all()
		assert len(result)==expect_length
		assert [x.id for x in result] == expect_result_ids

	def test_1b_new_query(self):
		shots1 = self.session['data']['shots1']

		self._test_do_new_query(
			shot_filters = None,
			asset_filters = [['code','is', 'billy']],
			expect_length = 3,
			query_str = "`Shot`.project_id = 1 AND `Asset`.code = 'billy'",
			expect_result_ids = [shots1[1].id, shots1[2].id, shots1[3].id]
		)

	def test_2b_new_query(self):
		shots1 = self.session['data']['shots1']

		self._test_do_new_query(
			shot_filters = None,
			asset_filters = [['code','is', ['billy','bobby']]],
			expect_length = 4,
			query_str = "`Shot`.project_id = 1 AND `Asset`.code IN ('billy', 'bobby')",
			expect_result_ids = [shots1[0].id, shots1[1].id, shots1[2].id, shots1[3].id])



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
			expression, attr = query_condition._do_relational(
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