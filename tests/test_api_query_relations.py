# -*- coding: utf-8-*-
from __future__ import print_function
import os,sys, time
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

SESSION = {}
SQLITE = True
if SQLITE:
	os.environ['QSHOT_SQLITE'] = 'True'

import unittest
import qshot.api as api
import qshot.sql.model_sqlite as m
import qshot.sql.session
from qshot.core.exceptions import SchemaError

from qshot.lib.qdebug.helpers import assert_raises, run_test
from qshot.api.query import QuerySet
from qshot.api.query_custom import filter_shots_by_assets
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
	"""Ensure new query system yields same results as old one"""

	def _setup_old_query(self):
		data = SESSION['data']
		assets = data['assets']
		shots1 = data['shots1']
		billy, bobby, benny = assets['billy'], assets['bobby'], assets['benny']

		# entities must have ids
		billy.commit()
		return data, assets, shots1, billy, bobby, benny

	def _do_old_query(self, args, expect_filter_ids, expect_querystr, expect_length, expect_result_ids):
		shot_filter = filter_shots_by_assets(**args)
		assert sorted(shot_filter[0][2]) == expect_filter_ids

		shot_query = QuerySet(entity_type='Shot', conditions={'conditions': shot_filter},
		                      secret_argument='this comes from find.do_query')
		assert expect_querystr in shot_query.format_query()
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

		self._do_old_query(args, expect_filter_ids=[shots1[0].id, shots1[1].id, shots1[2].id, shots1[3].id],
		                   expect_querystr=("WHERE `Shot`.retired = false AND `Shot`.id IN (1, 2, 3, 4)"
											if qshot.sql.SQA_1_4 else
											"WHERE `Shot`.retired = 0 AND `Shot`.id IN (1, 2, 3, 4)"),
		                   expect_length=4,
		                   expect_result_ids = [shots1[0].id, shots1[1].id, shots1[2].id, shots1[3].id])

	def _test_do_new_query(self, shot_filters, asset_filters, expect_length,
	                       query_str, expect_result_ids):
		data = SESSION['data']
		cond = {
		    'conditions': [
		        ['project_id','is', data['project']['id']],
		        {'join_path': 'assets.Asset',
		         'operator': 'all',
		         'conditions': [asset_filters]
		         }]}
		if shot_filters:
			cond['conditions'].extend(shot_filters)

		shot_query = QuerySet(entity_type='Shot',
		                      conditions=cond,
		                      secret_argument='this comes from find.do_query')
		assert query_str in shot_query.format_query()

		result = shot_query.query_all()
		assert len(result)==expect_length
		assert [x.id for x in result] == expect_result_ids

	def test_1b_new_query(self):
		data = SESSION['data']
		shots1 = SESSION['data']['shots1']
		self._test_do_new_query(shot_filters = None,
		                        asset_filters = ['code','is', 'billy'],
		                        expect_length = 3,
		                        query_str = "`Shot`.project_id = 1 AND `Asset`.code = 'billy'",
		                        expect_result_ids = [shots1[1].id, shots1[2].id, shots1[3].id])

	def test_2b_new_query(self):
		data = SESSION['data']
		shots1 = SESSION['data']['shots1']
		self._test_do_new_query(shot_filters = None,
		                        asset_filters = ['code','is', ['billy','bobby']],
		                        expect_length = 4,
		                        query_str = "`Shot`.project_id = 1 AND `Asset`.code IN ('billy', 'bobby')",
		                        expect_result_ids = [shots1[0].id, shots1[1].id, shots1[2].id, shots1[3].id])



class AssetQueryTest_o2m(_base):
	pass

def run():
	run_test(AssetQueryTest_CompareToOld)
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
		query2 = qshot.api.find('Project', conditions.copy())
		assert [prj.code for prj in query2.execute()]== ['p2', 'p3']

		conditions['conditions'][1]['conditions'].append(['tagstr', 'is', 'poof'])
		query3 = qshot.api.find('Project', conditions.copy())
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
	run()

