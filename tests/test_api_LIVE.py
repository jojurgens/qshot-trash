import os, sys
import datetime as dt
import unittest
import warnings

os.environ['RUNNING_UNITTEST'] = 'True'
os.environ['MYSQL_UNITTEST'] = 'True'

sys.path.insert(0, os.path.dirname(__file__))
import _setup_testdata, _bootstrap # type: ignore
_bootstrap.unittesting_bootstrap(sqlite=False, testdb=True)
sys.path.pop(0)

import qshot
import qshot.api as api
import qshot.sql.model as m
from qshot.lib.qdebug.helpers import run_test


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

		assert api_takes[0]._shots[0].code == 'q010.0_s001.0'
		shot1 = api_takes[0]._shots[0]

		and_again = shot1._fetch_many_to_many('Take')
		assert names(and_again) == [u'q010.0_s001.0_anim1_t1', u'q010.0_s001.0_bg1_t1']

		and_again = api_takes_shots[0]._fetch_many_to_many('Take')
		assert names(and_again) == [u'q010.0_s001.0_anim1_t1', u'q010.0_s001.0_bg1_t1']


class Test_live_filters(unittest.TestCase):
	def __test_datefilters(self):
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
		                  {'operator': 'and',
		                   'conditions': [['projectname', 'is', [u'big_buck_bunny']],
		                                  ['status', 'is_not', ['omt', 'hld', 'fin', 'cmpt', '$NULL', '-1']],
		                                  ['link_type', 'is', 'Shot'],
		                                  #['usernames', 'is', [u'Frode']]
		                                  ]})
		assert '08_a-team_019_comp' in [x.code for x in query._queryset.query]

	def test_bbb_conditions_2(self):
		query = api._fnd('Task',
		              {'operator': 'and',
		               'conditions': [['projectname', 'is', [u'big_buck_bunny']],
		                              ['status', 'is', ['ip']],
		                              ['link_type', 'is', 'Shot'],
		                              ['usernames', 'is', [u'Rasmus']]]})
		assert query._queryset.query.one().code=='09_tree_trunk_003_comp'

	def __test_bbb_conditions_3(self):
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

	def __test_bbb_conditions_4(self):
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
		query = _fnd('Task',
		              {'operator': 'and',
		               'conditions': [['projectname', 'is', [u'big_buck_bunny']],
		                              ['status', 'is_not', ['omt', 'hld', 'fin', 'cmpt', '$NULL', '-1']],
		                              ['link_type', 'is', 'Shot']]},
		              dates = {'date': dt.date(2013, 10, 3),
		                       'what': 'end',
		                       'when': 'on'})
		assert [t.code for t in query._queryset.query.all()] == [u'09_tree_trunk_009_comp']

class Test_ResolveUser(unittest.TestCase):
	def __test_resolve_user(self):
		import qshot.api.user
		qshot.api.user._resolve_username_test()

class TestVariousStuff(unittest.TestCase):
	def test_api_cache_thread(self):
		from qshot.api import cache
		cache._test_thread()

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

	def __test_api_cache2(self):
		if sys.version_info.major==3:
			print('Skip TestVariousStuff.test_api_cache2() in Python 3')
			return
		from qshot.api import cache
		cache._test2()

	def test_api_projectconfig(self):
		import qshot.api.config
		qshot.api.config._test()

import qshot.core.exceptions
from qshot.api import ProjectCache

class TestProjectCache(unittest.TestCase):

	def test_get_with_string_code(self):
		# Test when argument is a string code.
		project_cache = ProjectCache()
		project = project_cache.get("big_buck_bunny")
		self.assertEqual(project.id, 98)

	def test_get_with_int_id(self):
		# Test when argument is an integer id.
		project_cache = ProjectCache()
		project = project_cache.get(98)
		self.assertEqual(project.id, 98)
		self.assertEqual(project.code, "big_buck_bunny")

	def test_get_with_invalid_arg_type(self):
		# Test when the argument is of an invalid type.
		project_cache = ProjectCache()
		with self.assertRaises(TypeError):
			project_cache.get(3.14)  # Should raise TypeError

	def test_get_with_nonexistent_code(self):
		# Test when the code does not exist in the cache.
		project_cache = ProjectCache()
		with self.assertRaises(qshot.core.exceptions.NothingFoundError):
			project_cache.get("NonExistentCode")

	def test_get_with_default_value(self):
		# Test with a default value provided.
		project_cache = ProjectCache()
		project = project_cache.get("NonExistentCode", default=None)
		self.assertIsNone(project)


def run():
	run_test(TestVariousStuff)
	run_test(Test_live_fetch_many_to_many)
	run_test(Test_live_filters)

if __name__=='__main__':
	run()
