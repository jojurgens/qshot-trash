"""
* test_rel_fetch_o2m_integration.py contains integration tests that use SqlLite and perform real database queries
* test_rel_fetch_o2m_unit.py mocks everything else (mostly) and tests FetchOneToMany in isolation
"""

import os, sys
import unittest


os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import _setup_testdata, _bootstrap # type: ignore
_bootstrap.unittesting_bootstrap()
sys.path.pop(0)

import qshot
from qshot.qsix import map2
if 'api2' in __file__:
	import qshot.api2 as api
	from qshot.api2.entity_relations import _get_fetch_method
else:
	import qshot.api as api
	from qshot.api.entity_relations import _get_fetch_method

from qshot.lib.qdebug import assert_raises##, run_test


EXPECT_VERSIONS_ON_SHOT1 = ['q001.0_s001.0_anim1_t1_shoot',
                            'q001.0_s001.0_anim1_t1_denoise',
                            'q001.0_s001.0_anim1_t2_shoot',
                            'q001.0_s001.0_anim2_t1_shoot',
                            'q001.0_s001.0_anim2_t1_denoise',
                            'q001.0_s001.0_anim2_t1_cleanup',
                            'q001.0_s001.0_clean1_t1_shoot']

EXPECT_VERSIONS_ON_SHOT1_AND_2 = \
    ['q001.0_s002.0_anim1_t1_shoot',
     'q001.0_s002.0_clean1_t1_shoot'] + EXPECT_VERSIONS_ON_SHOT1

EXPECT_VERSIONS_SHOTS__SHOT1 = [
    ('q001.0_s001.0_anim1_t1_shoot',   'q001.0_s001.0'),
    ('q001.0_s001.0_anim1_t1_denoise', 'q001.0_s001.0'),
    ('q001.0_s001.0_anim1_t2_shoot',   'q001.0_s001.0'),
    ('q001.0_s001.0_anim2_t1_shoot',   'q001.0_s001.0'),
    ('q001.0_s001.0_anim2_t1_denoise', 'q001.0_s001.0'),
    ('q001.0_s001.0_anim2_t1_cleanup', 'q001.0_s001.0'),
    ('q001.0_s001.0_clean1_t1_shoot',  'q001.0_s001.0')]

EXPECT_VERSIONS_SHOTS__BOTH = \
     [('q001.0_s002.0_anim1_t1_shoot',   'q001.0_s002.0'),
      ('q001.0_s002.0_clean1_t1_shoot',  'q001.0_s002.0')] + EXPECT_VERSIONS_SHOTS__SHOT1

# fetch_one_to_many() used to magically sort versions by newest file date,
# but this was inconsistent with how find() and other fetch methods work
# So for now, only use alphabetical sorting for asserting results
# 37782b76a1e1fdb1e3f1e9e486cdb5610f59e174+1
(EXPECT_VERSIONS_ON_SHOT1,
 EXPECT_VERSIONS_ON_SHOT1_AND_2,
 EXPECT_VERSIONS_SHOTS__SHOT1,
 EXPECT_VERSIONS_SHOTS__BOTH) = map2(sorted, (EXPECT_VERSIONS_ON_SHOT1,
                                             EXPECT_VERSIONS_ON_SHOT1_AND_2,
                                             EXPECT_VERSIONS_SHOTS__SHOT1,
                                             EXPECT_VERSIONS_SHOTS__BOTH))


def _one_to_many__assert_raises(obj):
	"""
	# todo: This should raise an exception earlier, since there is no backref
	# eg `Shot.created_by` is a relationship, but there is no `User.shot_id`
	# on the other side

	shot._fetch_one_to_many('User', backref_attr_on_parent = 'created_by')
	assert_raises(qshot.exc.SchemaError,
		  shot._fetch_one_to_many, 'User',
		  backref_attr_on_parent = 'created_by',
		  error_message=("'Shot.assets' is a 'many to many' relationship"))
	"""
	# ensure that we get exception when trying to fetch on none-o2m columns
	# This uses qshot.sql.inspect.is_one_to_many(), so should be considered
	# test for that as well
	err = assert_raises(qshot.exc.SchemaError,
                        obj._fetch_one_to_many, 'code',
                        error_message = 'Found no property named*on table*')

	err = assert_raises(qshot.exc.SchemaError,
                        obj._fetch_one_to_many, 'Sequence',
                        backref_attr_on_parent = 'boom_bada_bing',
                        error_message=("Found no property named 'boom_bada_bing'"
                                       " on table 'Shot'"))

	err = assert_raises(qshot.exc.SchemaError,
                        obj._fetch_one_to_many, 'Sequence',
                        backref_attr_on_parent = 'sequence',
                        error_message=("'Shot.sequence' is on the 'many' side of"
                                       " a one-to-many relationship"))

	assert_raises(qshot.exc.SchemaError,
                  obj._fetch_one_to_many, 'Asset',
                  error_message=("'Shot.assets' is a 'many to many' relationship"))



class _fetchtst(unittest.TestCase):

	def __init__(self, x):
		super(_fetchtst, self).__init__(x)
		self.startSession()

	def startSession(self):
		"""Set up a clean SqLite database and replace the one currently in use on
		all model tables - then add default test data.

		We don't need to run this with every test method; only *after* running
		methods that change the data"""
		self.session = _setup_testdata.start_session()

class TestEntityList__one_to_many(_fetchtst):
	def test_assert_raises(self):
		self.startSession()
		shotlist = api._fnd('Shot',
		                    project = self.session['data']['project'],
		                    seqname = self.session['data']['seq1'].code)
		_one_to_many__assert_raises(shotlist)

	def test_getter(self):
		shots = api._fnd('Shot',
		                 project = self.session['data']['project'],
		                 seqname = self.session['data']['seq1'].code)
		assert not shots._fetched_children
		versions = shots.versions
		self._assert_result(shots, versions)


	def test_fetch_one_to_many(self):
		# Test the actual fetch method. This is kind of redundant, as it is
		# called by both getters (tested by test_getter)
		# and fetch() (tested by test_fetchmethod) - both call this one

		#  same test for Entity, but
		# Get shots, then versions connected to shots in ShotList
		# This will use ShotList._fetch_one_to_many(), which puts
		# backref to the parent shot on each version
		shots = api._fnd('Shot',
		                 project = self.session['data']['project'],
		                 seqname = self.session['data']['seq1'].code)

		versions = shots._fetch_one_to_many('Version')
		assert isinstance(versions._queryset, api.QuerySet)
		assert isinstance(shots[0].versions, api.VersionList)
		assert shots[0].versions._queryset == 'nothing-set_relationship_attr'
		assert isinstance(shots[0].versions[0], api.VersionEntity)
		self._assert_result(shots, versions)

	def test_fetchmethod_get_args(self):
		# Test the function that tells us which fetch method to use and with what args

		func1, args1 = _get_fetch_method('Shot', True, 'versions')
		assert func1 == '_fetch_one_to_many'
		assert args1 == {'link_type': 'Version',
		                 'relation_column': 'shot_id',
		                 'set_attribute': False,
		                 'set_backref': False}

	def test_fetchmethod(self):
		shots = api._fnd('Shot',
		                 project = self.session['data']['project'],
		                 seqname = self.session['data']['seq1'].code)
		func, args = _get_fetch_method('Shot', True, 'versions')
		func = getattr(shots, func)

		versions = func(**args)
		assert shots._fetched_children == {}
		assert 'versions' not in shots[0].DATA
		assert 'shot' not in versions[0].DATA

		expect = EXPECT_VERSIONS_ON_SHOT1_AND_2

		wrongnesses = []
		for i, v in enumerate(versions): # [v.code for v in versions]
			if v.code != expect[i]:
				wrongnesses.append((i, v.code, expect[i]))
		if wrongnesses:
			raise AssertionError('Not expected result')

	def _assert_result(self, shots, versions):
		expect = EXPECT_VERSIONS_ON_SHOT1_AND_2

		assert 'versions' not in shots.__dict__
		assert all([hasattr(s, 'versions') for s in shots])

		assert [v.code for v in versions] == expect
		assert len(versions)==9

		# Contents of shot.versions should be same as versions returned
		# by call to ShotList._fetch_one_to_many
		shot1_shot2_ids = ([id(v) for v in shots[0]['versions']] \
		                   + [id(v) for v in shots[1]['versions']])
		assert sorted([id(v) for v in versions]) == sorted(shot1_shot2_ids)

		versions_shot_1 = api._fnd('Shot', project = self.session['data']['project'],
	                               code = shots[0].code)\
	                               ._fetch_one_to_many('Version')
		versions_shot_2 = api._fnd('Shot', project = self.session['data']['project'],
	                               code = shots[1].code)\
	                               ._fetch_one_to_many('Version')

		assert sorted([v.code for v in versions_shot_1])\
		       == EXPECT_VERSIONS_ON_SHOT1
		assert sorted([v.code for v in versions_shot_2])\
		       == EXPECT_VERSIONS_ON_SHOT1_AND_2[-2:]

		assert 'versions' in shots._fetched_children
		assert 'versions' in shots[0].DATA
		assert 'shot' in versions[0].DATA

	def test_column_argument(self):
		# This test is pretty much the same for Entity and EntityList
		shots = api._fnd('Shot',
		                 project = self.session['data']['project'],
		                 seqname = self.session['data']['seq1'].code)

		version = shots._fetch_one_to_many('Version',
										   columns=['code', 'newest'])[0]

		for k in ('code', 'id', 'shot_id', 'newest'):
			assert k in version.DATA, "Expected column '%s' not in query result" % k
		for k in ('oldest', 'status', 'created_at'):
			assert k not in version.DATA, "Excluded column '%s' in query result" % k



class TestEntity__one_to_many(_fetchtst):

	def test_assert_raises(self):
		shot = api.find_one('Shot', id=self.session['data']['shots1'][0].id)
		_one_to_many__assert_raises(shot)

	def _assert_versions_on_shot(self, shot, versions, versions_on_shot):
		expect = EXPECT_VERSIONS_SHOTS__SHOT1
		assert ('versions' in shot.DATA) == versions_on_shot
		assert sorted([v.code for v in versions]) == [x[0] for x in expect]
		assert len(versions) == len(expect)

	def test_getter1(self):
		shot = api.find_one('Shot', id=self.session['data']['shots1'][0].id)
		versions = shot.versions
		self._assert_versions_on_shot(shot, versions, True)

	def test_getter2(self):
		shot = api.find_one('Shot', id=self.session['data']['shots1'][0].id)
		versions = shot.versions

		expect = EXPECT_VERSIONS_SHOTS__SHOT1
		result = [(v.code, v.shot.code) for v in versions]
		for i, (versionname, shotname) in enumerate(sorted(result)):
			assert versionname == expect[i][0]
			assert shotname == expect[i][1]
		assert len(versions) == len(expect)

	def test_fetchmethod_get_argsNEW(self):
		# Test function that tells us which fetch method to use and with what args

		func, args = _get_fetch_method('Shot', False, 'versions')
		assert func == '_fetch_one_to_many'
		assert args == {
	        'link_type': 'Version',
	        'relation_column': 'shot_id',
	        'set_attribute': False,
	        'set_backref': False}

	def test_fetchmethod(self):
		expect = EXPECT_VERSIONS_ON_SHOT1
		shot = api.find_one('Shot', id=self.session['data']['shots1'][0].id)

		func, args = _get_fetch_method('Shot', False, 'versions')
		func = getattr(shot, func)
		versions = func(**args)

		self._assert_versions_on_shot(shot, versions, False)

		assert 'versions' not in shot.DATA
		assert sorted([v.code for v in versions]) == expect
		assert len(versions) == len(expect)

	def test_column_argument(self):
		shots = api.find_one('Shot', id=self.session['data']['shots1'][0]['id'])
		versions = shots._fetch_one_to_many('Version',
										   columns=['code', 'newest'])

		for k in ('code', 'id', 'shot_id', 'newest'):
			assert k in versions[0].DATA
		for k in ('oldest', 'status', 'created_at'):
			assert k not in versions[0].DATA


if __name__=='__main__':
	unittest.main()