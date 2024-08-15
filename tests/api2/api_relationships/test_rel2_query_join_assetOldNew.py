import os, sys
import unittest

os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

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

		shot_query = QuerySet(
		    entity_type='Shot', conditions={'conditions': shot_filter},
		)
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

if __name__ == '__main__':
	unittest.main()