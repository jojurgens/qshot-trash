from __future__ import print_function

import unittest
import warnings
import datetime as dt
import os, sys

sys.path.insert(0, os.path.dirname(__file__))
import _setup_testdata, _bootstrap
_bootstrap.unittesting_bootstrap(sqlite=False)
##_setup_testdata.create_current_user()
sys.path.pop(0)

import qshot
import qshot.api as api
from qshot.api import _fnd
import qshot.sql.model as m
from qshot.lib.qdebug.helpers import assert_raises, run_test
from qshot.api._base import Operators as op


def names(entities):
	return sorted(set([x.code for x in entities]))

class Test_live_fetch_many_to_many(unittest.TestCase):

	def test_shots_takes(self):
		q = 'q010.0_'
		expect_shot_names = [q+'s001.0', q+'s002.0',
		                     q+'s005.0', q+'s006.0']
		expect_take_names = [q+'s001.0_anim1_t1',   q+'s001.0_bg1_t1',    q+'s002.0_anim1_t1',
		                     q+'s002.0_block 1_t1', q+'s002.0_fg1_t1',    q+'s005.0_anim1_t1',
		                     q+'s005.0_anim2_t1',   q+'s005.0_block_t1',  q+'s005.0_clean1_t1',
		                     q+'s005.0_fg1_t1',     q+'s006.0_anim1_t1',  q+'s006.0_anim2_t1',
		                     q+'s006.0_block1_t1',  q+'s006.0_clean1_t1', q+'s006.0_fg1_t1']

		db_takes = m.Take.find(m.Take.projectname=='hakkebakke',
		                       m.Take.seqname=='q010.0',
		                       joinedload=['shots'])

		assert names(db_takes) == expect_take_names

		db_takes_shots = []
		for x in db_takes:
			db_takes_shots.extend(x.shots)
		assert names(db_takes_shots) == expect_shot_names

		# API
		api_takes = api._fnd('Take', projectname='hakkebakke', seqname='q010.0')
		assert names(api_takes) == expect_take_names

		api_takes_shots = api_takes._fetch_many_to_many('Shot')
		assert names(api_takes_shots) == expect_shot_names

		# so, this actually works
		# tisss = api._fnd('Shot', ['takes','is', [x.id for x in api_takes]])

		assert api_takes[0].shots[0].code == 'q010.0_s001.0'
		shot1 = api_takes[0].shots[0]

		and_again = shot1._fetch_many_to_many('Take')
		assert names(and_again) == [u'q010.0_s001.0_anim1_t1', u'q010.0_s001.0_bg1_t1']

		and_again = api_takes_shots[0]._fetch_many_to_many('Take')
		assert names(and_again) == [u'q010.0_s001.0_anim1_t1', u'q010.0_s001.0_bg1_t1']


class Test_live_filters(unittest.TestCase):
	def test_datefilters(self):
		warnings.warn(qshot.constants.DISABLED_TEST+': test_api_LIVE.Test_live_filters.test_datefilters()')
		return
		"""This test does NOT work with SqLite, as it doesn't have a datetime datatype"""
		#if not api.find_one('Version', [['code', 'is', 'a']])
		precommit = qshot.constants.precommit
		qshot.constants.precommit = False
		if not api._fnd('Version', [['code', 'is', 'date_unittest-a']]):
			versions = {
		        '2030-04-10 22:15':    m.Version('date_unittest-a', newest=dt.datetime(2030, 4, 10, 22, 15)),
		        '2030-04-11':          m.Version('date_unittest-b', newest=dt.datetime(2030, 4, 11)),
		        '2030-04-11 09:09:09': m.Version('date_unittest-c', newest=dt.datetime(2030, 4, 11, 9, 9, 9)),
		        '2030-04-11 10:11:12': m.Version('date_unittest-d', newest=dt.datetime(2030, 4, 11, 10, 11, 12)),
		        '2030-04-12 00:00:01': m.Version('date_unittest-e', newest=dt.datetime(2030, 4, 12, 0, 0, 1)),
		    }
			for v in versions.values():
				v.add_to_session()
			m.Version.commit()
		else:
			versions = api._fnd('Version', ['code', 'startswith','date_unittest-'])
			versions = dict((v.code, v) for v in versions)

		assert api.find_one('Version', [['code', 'is', 'date_unittest-a']])

		assert 1 == len(api._fnd('Version', [['newest', 'is', '2030-4-11 09:09:09']]))
		assert 1 == len(api._fnd('Version', [['newest', 'is', '2030-4-11']]))
		assert 3 == len(api._fnd('Version', [['newest', 'on', '2030-4-11']]))
		assert 3 == len(api._fnd('Version', [['newest', 'on', '2030-4-11 09:09:09']]))
		assert 4 == len(api._fnd('Version', [['newest', 'larger_or_equal', '2030-4-11']]))
		assert 3 == len(api._fnd('Version', [['newest', 'larger_or_equal', '2030-4-11 09:09:09']]))
		assert 2 == len(api._fnd('Version', [['newest', 'larger', '2030-4-11 09:09:09']]))
		assert 1 == len(api._fnd('Version', [['newest', 'smaller', '2030-4-11'],
	                                         ['code','startswith','date_unittest']]))
		# When filtering by `larger than` with just a date, the query will return
		# other dates from the same day that do have timestamps. Not perfectly intuitive,
		# perhaps, but so be it
		assert 3 == len(api._fnd('Version', [['newest', 'larger', '2030-4-11']]))

	def test_bbb_conditions_1(self):
		query = api._fnd('Task',
		                  {'operator': 'all',
		                   'conditions': [['projectname', 'is', [u'big_buck_bunny']],
		                                  ['status', 'is_not', ['omt', 'hld', 'fin', 'cmpt', '$NULL', '-1']],
		                                  ['link_type', 'is', 'Shot'],
		                                  #['usernames', 'is', [u'Frode']]
		                                  ]})
		assert '08_a-team_019_comp' in [x.code for x in query._queryset.query]

	def test_bbb_conditions_2(self):
		query = api._fnd('Task',
		              {'operator': 'all',
		               'conditions': [['projectname', 'is', [u'big_buck_bunny']],
		                              ['status', 'is', ['ip']],
		                              ['link_type', 'is', 'Shot'],
		                              ['usernames', 'is', [u'Rasmus']]]})
		assert query._queryset.query.one().code=='09_tree_trunk_003_comp'

	def bbb_conditions_3(self):
		"""
		SELECT `Task`.* FROM `Task`
		WHERE `Task`.retired = false
			AND `Task`.projectname = 'big_buck_bunny'
			AND `Task`.status NOT IN ('omt', 'hld', 'fin', 'cmpt', '-1', '')
			AND `Task`.status IS NOT NULL
			AND `Task`.link_type = 'Shot'
			AND `Task`.start_date <= '2013-10-03 23:59:99'
			AND `Task`.due_date >= '2013-10-03 00:00:00'
			ORDER BY `Task`.code
			"""
		warnings.warn(qshot.constants.DISABLED_TEST+': test_api_LIVE.Test_live_filters.__bbb_conditions_3()')
		return
		r"""
		query = _fnd('Task',
		              {'operator': 'and',
		               'conditions': [['projectname', 'is', [u'big_buck_bunny']],
		                              ['status', 'is_not', ['omt', 'hld', 'fin', 'cmpt', '$NULL', '-1']],
		                              ['link_type', 'is', 'Shot']]},
		              dates = {'date': dt.date(2013, 10, 3),
		                       'what': 'ip',
		                       'when': 'on'})
		assert [t.code for t in query._queryset.query.all()] \
			   == [u'09_tree_trunk_009_comp', u'fx']
		"""

	def test_bbb_conditions_4(self):
		"""
		SELECT `Task`.* FROM `Task`
		WHERE `Task`.retired = false
		    AND `Task`.projectname = 'big_buck_bunny'
		    AND `Task`.status NOT IN ('omt', 'hld', 'fin', 'cmpt', '-1', '')
		    AND `Task`.status IS NOT NULL
		    AND `Task`.link_type = 'Shot'
		    AND `Task`.due_date >= '2013-10-03 00:00:00'
		    AND `Task`.due_date <= '2013-10-03 23:59:99'
		    ORDER BY `Task`.code
		"""
		warnings.warn(qshot.constants.DISABLED_TEST+': test_api_LIVE.Test_live_filters.test_bbb_conditions_4()')
		return
		"""
		query = _fnd('Task',
		              {'operator': 'and',
		               'conditions': [['projectname', 'is', [u'big_buck_bunny']],
		                              ['status', 'is_not', ['omt', 'hld', 'fin', 'cmpt', '$NULL', '-1']],
		                              ['link_type', 'is', 'Shot']]},
		              dates = {'date': dt.date(2013, 10, 3),
		                       'what': 'end',
		                       'when': 'on'})
		assert [t.code for t in query._queryset.query.all()] \
			== [u'09_tree_trunk_009_comp']
		"""

class Test_resolve_user(unittest.TestCase):
	def __test_resolve_user(self):
		import qshot.api.user
		qshot.api.user._resolve_username_test()

class TestVariousStuff(unittest.TestCase):
	def test_api_cache_thread(self):
		from qshot.api import cache
		cache._test_thread()

	def test_api_cache(self):
		from qshot.api import cache
		cache._test1()

	def test_api_cache2(self):
		from qshot.api import cache
		cache._test2()

	def test_api_projectconfig(self):
		import qshot.api.config
		qshot.api.config._test()

class TestVariousStuff(unittest.TestCase):
	def test_api_cache_thread(self):
		from qshot.api import cache
		cache._test_thread()

	def test_api_cache1(self):
		from qshot.api import cache
		cache._test1()

	def test_api_cache2(self):
		from qshot.api import cache
		cache._test2()

	def test_api_projectconfig(self):
		import qshot.api.config
		qshot.api.config._test()

class TestVariousStuff(unittest.TestCase):
	def test_api_cache_thread(self):
		# Don't run this if Qt isn't available
		try:
			from  qshot.qt import Qt
		except ImportError:
			print('Skipping TestVariousStuff.test_api_cache_thread() because Qt missing')
			return
		from qshot.api import cache
		cache._test_thread()

	def test_api_cache1(self):
		from qshot.api import cache
		cache._test1()

	def test_api_cache2(self):
		if sys.version_info.major==3:
			print('Skip TestVariousStuff.test_api_cache2() in Python 3')
			return
		from qshot.api import cache
		cache._test2()

	def test_api_projectconfig(self):
		import qshot.api.config
		qshot.api.config._test()

class Test_get_neighbors(unittest.TestCase):
	def test_get_neighbors(self):
		def do_it(shot, expect):
			before, after = api.shot.get_neighbors(shot)
			if expect[0]:
				assert before['id']==expect[0]
			else:
				assert before is None
			if expect[1]:
				assert after['id']==expect[1]
			else:
				assert after is None
		do_it(28439, (None, 28440))
		do_it(28440, (28439, 28441))
		do_it(32802, (32801, 28465))
		do_it(28465, (32802, None))
		do_it(26453, (None, None))
		do_it(27929, (None, 27930))
		do_it(27930, (27929, None))

class TestLoggedInUser(unittest.TestCase):
	def test_replace_session(self):
		warnings.warn('Disabled test_replace_session')
		return
		user1 = qshot.LoggedInUser.user
		user2 = qshot.LoggedInUser.user
		assert user1 is user2
		qshot.sql.helpers.replace_sessions()
		user3 = qshot.LoggedInUser.user
		assert user1 is not user3


def run():
	run_test(TestLoggedInUser)
	run_test(Test_live_fetch_many_to_many)
	run_test(Test_resolve_user)
	run_test(TestVariousStuff)
	run_test(Test_get_neighbors)
	run_test(Test_live_filters)

if __name__=='__main__':
	run()
