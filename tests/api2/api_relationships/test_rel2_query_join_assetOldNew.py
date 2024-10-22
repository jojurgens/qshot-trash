import os, sys
import unittest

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
	"""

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