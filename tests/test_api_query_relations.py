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
import _setup_testdata
import qshot.api as api
import qshot.sql.model_sqlite as m
import qshot.sql.session
from qshot import SchemaError

from qshot.lib.helpers import assert_raises, run_test

class AssetQueryTest(unittest.TestCase):

	def __init__(self, x):
		super(AssetQueryTest, self).__init__(x)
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

	def test_old_query(self):
		data = SESSION['data']
		def cond(ids):
			return {'filters': {
			    'conditions': [
			        {'conditions': [['id', 'is', ids]]}]},
			    'project_id': SESSION['data']['project'].id}
		from qshot.api.query import QuerySet
		from qshot.api.query_custom import filter_shots_by_assets
		args = cond([data['assets']['billy']])
		assets = data['assets']
		shots1 = data['shots1']
		billy, bobby, benny = assets['bobby'], assets['billy'], assets['billy']

		# entities must have ids
		billy.commit()
		has_billy_filter= [['assets', 'contains', [data['assets']['billy']]]]
		has_billy = filter_shots_by_assets(has_billy_filter, project_id=data['project'].id)
		assert sorted(has_billy[0][2]) == [shots1[1].id, shots1[2].id, shots1[3].id]

		shot_query = QuerySet(entity_type='Shot',
		                      conditions={'conditions': has_billy},
		                      secret_argument='this comes from find.do_query')
		assert ("WHERE `Shot`.retired = 0 AND `Shot`.id IN (2, 3, 4)"
		        " ORDER BY `Shot`.code") in shot_query.format_query()
		result = shot_query.query_all(secret_argument='skdjqw9u9eu9d')
		assert [x.id for x in result] == [shots1[1].id, shots1[2].id, shots1[3].id]


def run():
	run_test(AssetQueryTest)

if __name__=='__main__':
	run()

