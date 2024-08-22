import os, sys, time
from datetime import datetime
import unittest
os.environ['MYSQL_UNITTEST'] = '1'
os.environ['QSHOT_TEST_DB'] = '1'
####from sqlalchemy.orm import aliased
##from sqlalchemy.sql import exists
##from sqlalchemy.orm import aliased
##from sqlalchemy.sql import exists

##os.environ['QSHOT_SQLITE'] = 'True'
##os.environ['RUNNING_UNITTEST'] = 'True'

sys.path.insert(0, '..') # py3 go to hell
from tests import _setup_testdata
sys.path.pop(0)
sys.argv.append('-testdb')

tm = time.time()
##import qshot.constants as c
import qshot.api as api
##import qshot.sql.model as m
from qshot.sql.model import Version, Shot
from qshot.sql.helpers import print_query
from qshot.api.query_custom import find_newer_anim_versions,  shots_w_version_date_mismatch__SUBQUERY, shots_w_version_date_mismatch_EXISTS

import qshot.sql.session
##from qshot.core.exceptions import SchemaError

####from qshot.lib.qdebug.helpers import assert_raises, run_test
##from qshot.api.query import QuerySet
##from qshot.api import query_custom
####from qshot.api.query_custom import filter_shots_by_assets
##import qshot.sql

print('Imported in {:.2f} seconds'.format(time.time() - tm))

tm = time.time()
##_setup_testdata.create_current_user()
##print('Created current user in {:.2f} seconds'.format(time.time() - tm))

makedate = lambda x: datetime.strptime(x +' 00:00:00', '%Y-%m-%d %H:%M:%S')

def setup_shots_versions(add_versions_to_seq2=False):
	"""
	Set up an animation project using SqlAlchemy. The schema is similar to ShotGun/ShotGrid
	Versions are linked to shots, shots to sequences, all are linked to projects.

	The _setup_testdata.project_seq_shots() gives us data like this:

		{
			'project': Project(code='project'),
			'seq1': Sequence('seq1'),
			'seq2': Sequence('seq2'),
			'shots1': [Shot('q001.0_s001.0'), Shot('q001.0_s002.0'), Shot('q001.0_s003.0'),
					   Shot('q001.0_s004.0'), Shot('q001.0_s005.0')],
			'shots2': [Shot('q002.0_s001.0'), Shot('q002.0_s002.0'), Shot('q002.0_s003.0'),
					   Shot('q002.0_s004.0'), Shot('q002.0_s005.0')],
			'users': {'frank': User('frank', id=3), 'ollie': User('ollie', id=4)}
		}
	"""
	# Excruciatlingly detailed explanations to help CoPilot...
	tm = time.time()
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

	# second shot, same steps, but now anim is oldest and cache is newer...
	q1_s2_anim_older = Version(
		'q1_s2_anim_older', step='anim',
		project=project, shot=shot2,
		newest=makedate('1940-4-9')
	)
	q1_s2_cache_newer = Version(
		'q1_s2_cache_newer', step='cache',
		project=project, shot=shot2,
		newest=makedate('1945-5-8')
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

##	for v in (q1_s1_anim1_older, q1_s1_anim2_newer, q1_s1_anim3_newer, q1_s1_cache_older, q1_s2_anim_older, q1_s2_cache_newer):
##		v.add_to_session()
##	Version.commit()
##	print('Created stuff in {:.2f} seconds'.format(time.time() - tm))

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
	if add_versions_to_seq2:
		project, q2_shot1, q2_shot2 = (
			testdata['project'], testdata['shots2'][0], testdata['shots2'][0],
		)

		q2_s1_anim_older = Version(
			'q2_s1_anim1_older', step='anim',
			project=project, shot=q2_shot1,
			newest=makedate('1914-7-28')
		)
		q2_s1_cache_newer = Version(
			'q1_s1_cache_older', step='cache',
			project=project, shot=q2_shot1,
			newest=makedate('1940-4-9')
		)
		q2_s2_anim_newer = Version(
			'q2_s2_anim_newer', step='anim',
			project=project, shot=q2_shot2,
			newest=makedate('1940-4-9')
		)
		q2_s2_cache_older = Version(
			'q2_s2_cache_older', step='cache',
			project=project, shot=q2_shot2,
			newest=makedate('1914-7-28')
		)

		testdata['versions'].update({
			'q2_s1_anim_older': q2_s1_anim_older,
			'q2_s1_cache_newer': q2_s1_cache_newer,
			'q2_s2_anim_newer': q2_s2_anim_newer,
			'q2_s2_cache_older': q2_s2_cache_older
		})

	for v in testdata['versions'].values():
		v.add_to_session()
	Version.commit()
	return testdata


class TestQuery_versions_with_date_mismatch(unittest.TestCase):
	def test_newer_anim_versions(self):
		# Execute the query and return all results
		data = setup_shots_versions()
		tm = time.time()
		query = find_newer_anim_versions(
			'anim', 'cache', project_id=data['project']['id']
		)
		print_query(query)
		print('Built query in {:.2f} seconds'.format(time.time() - tm))

		tm = time.time()
		newer_versions = query.all()
		print('Executed query in {:.2f} seconds'.format(time.time() - tm))
		assert len(newer_versions) == 2

		# Assert that there is exactly one result, if this is expected for the test
		print(newer_versions)
		##return newer_versions
		newer_versions
		assert [v.code for v in newer_versions] == ['q1_s1_anim2_newer', 'q1_s1_anim3_newer']

		query2 = find_newer_anim_versions(
			'anim', 'cache', project_id=data['project']['id'],
			expressions=[Version.code.like('%anim2%')]
		)
		print_query(query2)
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
		assert [v.code for v in result] == ['q1_s1_anim2_newer', 'q1_s1_anim3_newer']

		# ................................................................................

		# Same as above, but leave one version out
		all_versions2 = api.find(
			'Version', [
				['project_id', 'is', data['project']['id']],
				['code', 'is_not', 'q1_s1_anim3_newer']
			]
		)
		assert all_versions2._listcount()==7
		api_query2 = all_versions2._queryset.query
		new_query2 = find_newer_anim_versions('anim', 'cache', query=api_query2)
		result2 = new_query2.all()
		print_query(new_query2)
		assert [v.code for v in result2] == ['q1_s1_anim2_newer']

class TestQuery_shots_with_version_date_mismatch(unittest.TestCase):
	def test_shots_w_newer_anim_versions(self):
		data = setup_shots_versions()
		# Execute the query and return all results
		shot_query = shots_w_version_date_mismatch_EXISTS(
			'anim', 'cache', project_id=data['project']['id']
		)

		tm = time.time()
		shots_w_newer_versions = shot_query.all()
		print('Executed shot query in {:.2f} seconds'.format(time.time() - tm))
		print_query(shot_query)
		assert [s.code for s in shots_w_newer_versions] == ['q001.0_s001.0']

	def test_shots_with_existing_query(self):
		# Similar to test_versions_with_existing_query() above, but looking for
		# shots that have version date mismatches, using shots_w_version_date_mismatch()
		data = setup_shots_versions()

		all_shots = api.find(
			'Shot', [['project_id', 'is', data['project']['id']]]
		)
		assert all_shots._listcount()==10

		api_query = all_shots._queryset.query
		new_query = shots_w_version_date_mismatch_EXISTS('anim', 'cache', query=api_query)
		result = new_query.all()
		print_query(new_query)
		assert [s.code for s in result] == ['q001.0_s001.0']
		result
		# ................................................................................
		# add a few versions to shots in seq2 where anim is newer than cache
		# and check if they are returned by the query

	def test_shots_with_existing_query2(self):
		# Similar to the above, but with extra filters
		testdata = setup_shots_versions(add_versions_to_seq2=True)

		# First get ALL  shots with mismatched dates
		all_shots = api.find(
			'Shot', [['project_id', 'is', data['project']['id']]]
		)
		result = shots_w_version_date_mismatch_EXISTS(
			'anim', 'cache', query=all_shots._queryset.query
		).all()
		assert [s.code for s in result] == ['q001.0_s001.0', ' ']

		# Again, but with extra filters
		all_shots2 = api.find(
			'Shot', [
				['project_id', 'is', testdata['project']['id']],
				['code', 'is_not', 'q002.0_s001.0']
			]
		)
		result = shots_w_version_date_mismatch_EXISTS(
			'anim', 'cache', query=all_shots2._queryset.query
		).all()
		assert [s.code for s in result] == ['q001.0_s001.0']


	def test_shots_with_existing_query3(self):
		# Similar to the above, but with sequence filter
		testdata = setup_shots_versions(add_versions_to_seq2=True)

		all_shots2 = api.find(
			'Shot', [
				['project_id', 'is', testdata['project']['id']],
				['sequence_id', 'is_not', testdata['seq2']['id']]
			]
		)
		result = shots_w_version_date_mismatch_EXISTS(
			'anim', 'cache', query=all_shots2._queryset.query
		).all()
		assert [s.code for s in result] == ['q001.0_s001.0']



class TestQuery_shots_with_version_date_mismatch_SUBQUERY(unittest.TestCase):
	def test_shots_w_newer_anim_versions(self):
		if os.getenv('MYSQL_UNITTEST'):
			return
		data = setup_shots_versions()
		# Execute the query and return all results
		shot_query = shots_w_version_date_mismatch__SUBQUERY(
			'anim', 'cache', project_id=data['project']['id']
		)

		tm = time.time()
		shots_w_newer_versions = shot_query.all()
		print('Executed shot query in {:.2f} seconds'.format(time.time() - tm))
		print_query(shot_query)
		assert [s.code for s in shots_w_newer_versions] == ['q001.0_s001.0']

	def test_shots_with_existing_query(self):
		# Similar to test_versions_with_existing_query() above, but looking for
		# shots that have version date mismatches, using shots_w_version_date_mismatch__SUBQUERY()
		if os.getenv('MYSQL_UNITTEST'):
			return
		data = setup_shots_versions()

		all_shots = api.find(
			'Shot', [['project_id', 'is', data['project']['id']]]
		)
		assert all_shots._listcount()==10

		api_query = all_shots._queryset.query
		new_query = shots_w_version_date_mismatch__SUBQUERY('anim', 'cache', query=api_query)
		result = new_query.all()
		print_query(new_query)
		assert [s.code for s in result] == ['q001.0_s001.0']
		result
		# ................................................................................
		# add a few versions to shots in seq2 where anim is newer than cache
		# and check if they are returned by the query

	def test_shots_with_existing_query2(self):
		if os.getenv('MYSQL_UNITTEST'):
			return
		# Similar to the above, but with extra filters
		testdata = setup_shots_versions(add_versions_to_seq2=True)

		# First get ALL  shots with mismatched dates
		all_shots = api.find('Shot', [['project_id', 'is', testdata['project']['id']]])

		result = shots_w_version_date_mismatch__SUBQUERY(
			'anim', 'cache', query=all_shots._queryset.query
		).all()
		assert [s.code for s in result] == ['q001.0_s001.0', 'q002.0_s001.0']

		# Again, but with extra filters
		all_shots2 = api.find(
			'Shot', [
				['project_id', 'is', testdata['project']['id']],
				['code', 'is_not', 'q002.0_s001.0']
			]
		)
		result = shots_w_version_date_mismatch(
			'anim', 'cache', query=all_shots2._queryset.query
		).all()
		assert [s.code for s in result] == ['q001.0_s001.0']


	def test_shots_with_existing_query3(self):
		# Similar to the above, but with sequence filter
		testdata = setup_shots_versions(add_versions_to_seq2=True)

		all_shots2 = api.find(
			'Shot', [
				['project_id', 'is', testdata['project']['id']],
				['sequence_id', 'is_not', testdata['seq2']['id']]
			]
		)
		result = shots_w_version_date_mismatch__SUBQUERY(
			'anim', 'cache', query=all_shots2._queryset.query
		).all()
		assert [s.code for s in result] == ['q001.0_s001.0']


class TestApi_shots_with_version_date_mismatch(unittest.TestCase):
	def test_api_find_custom_query_filter(self):
		testdata = setup_shots_versions(add_versions_to_seq2=False)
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
		assert [s.code for s in shots] == ['q001.0_s001.0']
		shots.print_query()
		shots

	def test_api_find_custom_query_filter2(self):
		# Same as above but with additional filters
		testdata = setup_shots_versions(add_versions_to_seq2=True)

		conditions = {
			'operator': 'all',
			'conditions': [
				['project_id', 'is', testdata['project']['id']],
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

		shots = api.find('Shot', conditions=conditions)
		assert [s.code for s in shots] == ['q001.0_s001.0', 'q002.0_s001.0']
		shots.print_query()

