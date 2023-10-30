# -*- coding: utf-8-*-
from __future__ import print_function
import os,sys, time

sys.path.insert(0, os.path.dirname(__file__))
import _setup_testdata, _bootstrap
_bootstrap.unittesting_bootstrap()
sys.path.pop(0)

os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

SESSION = {}
SQLITE = True

import unittest
import qshot.constants as c
import qshot.api2 as api
import qshot.sql.model_sqlite as m
import qshot.sql.session
from qshot.core.exceptions import SchemaError

from qshot.lib.qdebug.helpers import assert_raises, run_test
from qshot.api2.query import QuerySet
from qshot.api2 import query_custom
from qshot.api2.query_custom import filter_shots_by_assets
import qshot.sql

sys.path.insert(0, '..') # py3 go to hell
from tests import _setup_testdata
_setup_testdata.create_current_user()
sys.path.pop(0)

class _base(unittest.TestCase):

	def __init__(self, x):
		super(_base, self).__init__(x)
		self.startSession()

	def startSession(self):
		"""Set up a clean SqLite database and replace the one currently in use on
		all model tables - then add default test data.

		We don't need to run this with every test method; only after running
		methods that change the data"""
		tm = time.time()
		if SQLITE:
			#SESSION['session'] = qshot.sql.session.init(create=True)
			SESSION['session'] = m.set_sqlite_session()

		_setup_testdata.create_current_user()
		SESSION['data'] = _setup_testdata.project_seq_shots(commit=False)
		_setup_testdata.shots_with_tasks(SESSION['data'], commit=False)
		_setup_testdata.assets_with_tasks(SESSION['data'], commit=False)
		#_setup_testdata.takes_with_versions(SESSION['data'], commit=True)
		#SESSION['data'] = SESSION['data']
		#print('init session', round(time.time()-tm, 3))
		_setup_testdata.assign_assets_to_shots(SESSION['data'])
		SESSION['data']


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
	"""

	def _setup_old_query(self):
		data = SESSION['data']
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
		self._do_old_query(args, expect_filter_ids=[shots1[1].id, shots1[2].id, shots1[3].id],
						   expect_querystr=(
							   "WHERE `Shot`.retired = false AND `Shot`.id IN (2, 3, 4)"
							   if qshot.sql.SQA_1_4 else
							   "WHERE `Shot`.retired = 0 AND `Shot`.id IN (2, 3, 4)"),
						   expect_length=3,
						   expect_result_ids= [shots1[1].id, shots1[2].id, shots1[3].id])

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
		data = SESSION['data']
		cond = {
			'conditions': [
				['project_id','is', data['project']['id']],
				{c.JOIN_PATH: 'assets.Asset',
				 'operator': 'all',
				 'conditions': asset_filters
				 }]}
		if shot_filters:
			cond['conditions'].extend(shot_filters)

		shot_query = QuerySet(entity_type='Shot',
							  conditions=cond) # m2m
		assert query_str in shot_query.format_query(pretty=False)

		result = shot_query.query_all()
		assert len(result)==expect_length
		assert [x.id for x in result] == expect_result_ids

	def test_1b_new_query(self):
		shots1 = SESSION['data']['shots1']

		self._test_do_new_query(
			shot_filters = None,
			asset_filters = [['code','is', 'billy']],
			expect_length = 3,
			query_str = "`Shot`.project_id = 1 AND `Asset`.code = 'billy'",
			expect_result_ids = [shots1[1].id, shots1[2].id, shots1[3].id]
		)

	def test_2b_new_query(self):
		data = SESSION['data']
		shots1 = SESSION['data']['shots1']

		self._test_do_new_query(
			shot_filters = None,
			asset_filters = [['code','is', ['billy','bobby']]],
			expect_length = 4,
			query_str = "`Shot`.project_id = 1 AND `Asset`.code IN ('billy', 'bobby')",
			expect_result_ids = [shots1[0].id, shots1[1].id, shots1[2].id, shots1[3].id])



class AssetQuery_RelationsBalooba(_base):
	# This test sometimes fails if AssetQueryTest_CompareToOldhas already run
	# Exception: DetachedInstanceError: Instance <Project at 0x8b94848> is not bound to a Session ...
	def setUp(self):
		#super(AssetQuery_RelationsBalooba, self).__init__(x)
		SESSION['session'] = m.set_sqlite_session()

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
		##	'frank': m.User('Frank'),
		##	'ollie': m.User('Ollie'),
		##	'ward': m.User('Ward')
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
		##print('-' * 100)
		##entities.print_query()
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
		#  m.Asset('bobby', prj, shots=[s1]),
		#  m.Asset('larry', prj, shots=[s1, s2]),
		#  m.Asset('benny', prj, shots=[s1]),
		#  m.Asset('terry', prj)

		cond, ents, names = self._do_query('tasks.Task', [['status', 'is', 'ip'],
														  ['step', 'is', 'rig']])
		assert names == ['bobby', 'larry']

		cond, ents, names = self._do_query('shots.Shot', [['code', 'is', 's1']])
		assert names == ['benny', 'bobby', 'larry']

		cond, ents, names = self._do_query('shots.Shot', [['code', 'is', 's2']])
		assert names == ['larry']

	def test_fuckedUp(self):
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
		from  qshot.sql.helpers import print_query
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
		##print_query(rightieness)
		result = [x.code for x in rightieness.all()]
		assert result == [u'benny', u'bobby', u'larry'] # NO, WRONG, JESUS WHY
		# FUCKING CHRIST ON A STICK
		print('Correct/slow alias query: {:.2f}'.format(time.time()-tm))
		result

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
		queee = QuerySet(entity_type='Project', conditions=self._condition())
		statement = queee.format_query(pretty=False).replace('`', '')
		assert 'FROM Project JOIN Asset' in statement
		assert "AND Asset.type = 'Set'" in statement

	def test_find(self):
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
		assert [prj.code for prj in query3.execute()]== ['p1', 'p2']


		# We had to add stuff to db here, in order for find() to work, so
		# restart db session to leave things nice and tidy for the next test method
		m.set_sqlite_session()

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

if __name__=='__main__':
	unittest.main()

