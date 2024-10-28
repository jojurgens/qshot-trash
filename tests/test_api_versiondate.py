import os, sys, time
from datetime import datetime
import unittest

os.environ['RUNNING_UNITTEST'] = 'True'
if True:
	os.environ['MYSQL_UNITTEST'] = '1'
	os.environ['QSHOT_TEST_DB'] = '1'
else:
	os.environ['QSHOT_SQLITE'] = 'True'

sys.path.insert(0, '..') # py3 go to hell
from tests import _setup_testdata
sys.path.pop(0)

tm = time.time()
import qshot.api as api
from qshot.sql.model import Version
from qshot.sql.helpers import print_query
from qshot.api.query_custom import find_newer_anim_versions,  shots_w_version_date_mismatch

tm = time.time()
##_setup_testdata.create_current_user()
##print('Created current user in {:.2f} seconds'.format(time.time() - tm))

makedate = lambda x: datetime.strptime(x +' 00:00:00', '%Y-%m-%d %H:%M:%S')

def setup_shots_versions():
	testdata = _setup_testdata.project_seq_shots()
	project = testdata['project']
	shot1, shot2, shot3 = testdata['shots1'][:3]

	# first anim version is older than anything else
	q1_s1_anim1_older = Version(
		'q1_s1_anim1_older', step='anim',
		project=project, shot=shot1,
		newest=makedate('1914-7-28')
	)
	# second anim is newer than any other version, including higher steps
	q1_s1_anim2_newer = Version(
		'q1_s1_anim2_newer', step='anim',
		project=project, shot=shot1,
		newest=makedate('1945-5-8')
	)
	q1_s1_anim3_newer = Version(
		'q1_s1_anim3_newer', step='anim',
		project=project, shot=shot1,
		newest=makedate('1945-5-8')
	)

	q1_s1_cache_older = Version(
		'q1_s1_cache_older', step='cache',
		project=project, shot=shot1,
		newest=makedate('1940-4-9')
	)

	# second shot, same thing
	q1_s2_anim_older = Version(
		'q1_s2_anim_newer', step='anim',
		project=project, shot=shot2,
		newest=makedate('1945-5-8')
	)
	q1_s2_cache_newer = Version(
		'q1_s2_cache_older', step='cache',
		project=project, shot=shot2,
		newest=makedate('1940-4-9')
	)

	# Shot with cache version and ANOTHER step
	q1_s3_cache = Version(
		'q1_s3_cache', step='cache',
		project=project, shot=shot3,
		newest=makedate('1945-5-8')
	)
	q1_s3_comp = Version(
		'q1_s3_comp', step='anim',
		project=project, shot=shot3,
		newest=makedate('1945-5-8')
	)

	testdata['versions'] = {
		'q1_s1_anim1_older': q1_s1_anim1_older,
		'q1_s1_anim2_newer': q1_s1_anim2_newer,
		'q1_s1_anim3_newer': q1_s1_anim3_newer,
		'q1_s1_cache_older': q1_s1_cache_older,
		'q1_s2_anim_older': q1_s2_anim_older,
		'q1_s2_cache_newer': q1_s2_cache_newer,
		'q1_s3_cache': q1_s3_cache,
		'q1_s3_comp': q1_s3_comp
	}
	for v in testdata['versions'].values():
		v.add_to_session()
	Version.commit()
	return testdata


class TestQuery_versions_with_date_mismatch(unittest.TestCase):
	def test_versions_newer(self):
		# Execute the query and return all results
		data = setup_shots_versions()

		query = find_newer_anim_versions(
			'anim', 'cache', project_id=data['project']['id']
		)
		newer_versions = query.all()

		assert [v.code for v in newer_versions] == [
			'q1_s1_anim2_newer', 'q1_s1_anim3_newer', 'q1_s2_anim_newer'
		]

		# with extra expressions
		query2 = find_newer_anim_versions(
			'anim', 'cache', project_id=data['project']['id'],
			expressions=[Version.code.like('q1_s1_anim2_%')]
		)
		newer_versions2 = query2.all()
		assert [v.code for v in newer_versions2] == ['q1_s1_anim2_newer']

	def test_versions_with_existing_query(self):
		data = setup_shots_versions()
		all_versions = api.find(
			'Version', [['project_id', 'is', data['project']['id']]]
			)
		assert all_versions._listcount()==8

		api_query = all_versions._queryset.query
		new_query = find_newer_anim_versions('anim', 'cache', query=api_query)
		result = new_query.all()
		print_query(new_query)
		assert [v.code for v in result] == [
			'q1_s1_anim2_newer', 'q1_s1_anim3_newer', 'q1_s2_anim_newer'
		]

		# ................................................................................

		# Same as above, but leave one version out
		all_versions2 = api.find(
			'Version', [
				['project_id', 'is', data['project']['id']],
				['code', 'is_not', 'q1_s1_anim3_newer']
			]
		)
		assert all_versions2._listcount()==7

		new_query2 = find_newer_anim_versions(
			'anim', 'cache', query=all_versions2._queryset.query
		)
		result2 = new_query2.all()
		assert [v.code for v in result2] == [
			'q1_s1_anim2_newer', 'q1_s2_anim_newer'
		]


class TestQuery_shots_with_version_date_mismatch(unittest.TestCase):
	def test_shots_w_newer_anim_versions(self):
		data = setup_shots_versions()

		shot_query = shots_w_version_date_mismatch(
			'anim', 'cache', project_id=data['project']['id']
		)

		shots_w_newer_versions = shot_query.all()
		assert (
			[s.code for s in shots_w_newer_versions]
			== ['q001.0_s001.0', 'q001.0_s002.0']
		)

	def test_shots_with_existing_query(self):
		# Pass existing query
		data = setup_shots_versions()

		all_shots = api.find(
			'Shot', [
				['project_id', 'is', data['project']['id']],
				['code', 'is_not', 'q001.0_s001.0']
			]
		)
		assert all_shots._listcount()==9

		api_query = all_shots._queryset.query
		new_query = shots_w_version_date_mismatch('anim', 'cache', query=api_query)
		result = new_query.all()
		assert [s.code for s in result] == ['q001.0_s002.0']


class TestApi_shots_with_version_date_mismatch(unittest.TestCase):
	def test_api_find_custom_query_filter(self):
		testdata = setup_shots_versions()
		conditions = {
			'operator': 'all',
			'conditions': [
				['project_id', 'is', testdata['project']['id']],
				{
					'custom_query': {
						'what': 'shots_w_version_date_mismatch',
						'arguments': {
							'current_step': 'anim',
							'other_step': 'cache'
						}
					}}
			]}

		shots = api.find('Shot', conditions=conditions)
		assert [s.code for s in shots] == ['q001.0_s001.0', 'q001.0_s002.0']

	def test_api_find_custom_query_filter2(self):
		# Same as above but with additional filters
		testdata = setup_shots_versions()

		conditions = {
			'operator': 'all',
			'conditions': [
				['project_id', 'is', testdata['project']['id']],
				['code', 'is_not', 'q001.0_s002.0'],
				{
					'custom_query': {
						'what': 'shots_w_version_date_mismatch',
						'arguments': {
							'current_step': 'anim',
							'other_step': 'cache',
							'comparision': 'newer'
						}
					}}
			]}
		# This will return too many shots if custom_query isnt run
		shots = api.find('Shot', conditions=conditions)
		assert [s.code for s in shots] == ['q001.0_s001.0']

