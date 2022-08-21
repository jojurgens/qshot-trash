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
import qshot
import qshot.api as api
import qshot.sql.model_sqlite as m
import qshot.sql.session
from qshot.core.exceptions import SchemaError

sys.path.insert(0, '..') # py3 go to hell
from tests import _setup_testdata
_setup_testdata.create_current_user()
sys.path.pop(0)

from qshot.lib.qdebug.helpers import assert_raises, run_test

class _fetchtst(unittest.TestCase):

	def __init__(self, x):
		super(_fetchtst, self).__init__(x)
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
		_setup_testdata.takes_with_versions(SESSION['data'], commit=True)
		#SESSION['data'] = SESSION['data']
		#print('init session', round(time.time()-tm, 3))


def _test_assert_is_one_to_many(obj):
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



class Test_api_Entity__fetch_one_to_many(_fetchtst):
	#  2016.06-m2m

	def test_assert_is_one_to_many(self):
		shotlist = api._fnd('Shot',
		                    project = SESSION['data']['project'],
		                    seqname = SESSION['data']['seq1'].code)
		_test_assert_is_one_to_many(shotlist[0])

	def test_1fetch_one_to_many(self):
		#  same test for Entity, but
		expect = ['q001.0_s001.0_anim1_t1_shoot',
		          'q001.0_s001.0_anim1_t1_denoise',
		          'q001.0_s001.0_anim1_t2_shoot',
		          'q001.0_s001.0_anim2_t1_shoot',
		          'q001.0_s001.0_anim2_t1_denoise',
		          'q001.0_s001.0_anim2_t1_cleanup',
		          'q001.0_s001.0_clean1_t1_shoot']

		# Get shots, then versions connected to shots in ShotList
		# This will use ShotList._fetch_one_to_many(), which puts
		# backref to the parent shot on each version
		shot = api.find_one('Shot', id=SESSION['data']['shots1'][0].id)

		versions = shot._fetch_one_to_many('Version')
		assert hasattr(shot, '_versions')

		assert [v.code for v in versions] == expect
		assert len(versions)==7


class Test_api_EntityList__fetch_one_to_many(_fetchtst):
	def test_assert_is_one_to_many(self):
		self.startSession()

		shotlist = api._fnd('Shot',
		                    project = SESSION['data']['project'],
		                    seqname = SESSION['data']['seq1'].code)
		_test_assert_is_one_to_many(shotlist)

	def test_fetch_one_to_many(self):
		#  same test for Entity, but
		expect = ['q001.0_s001.0_anim1_t1_shoot',
		          'q001.0_s001.0_anim1_t1_denoise',
		          'q001.0_s001.0_anim1_t2_shoot',
		          'q001.0_s001.0_anim2_t1_shoot',
		          'q001.0_s001.0_anim2_t1_denoise',
		          'q001.0_s001.0_anim2_t1_cleanup',
		          'q001.0_s001.0_clean1_t1_shoot',
		          'q001.0_s002.0_anim1_t1_shoot',
		          'q001.0_s002.0_clean1_t1_shoot']

		# Get shots, then versions connected to shots in ShotList
		# This will use ShotList._fetch_one_to_many(), which puts
		# backref to the parent shot on each version
		shots = api._fnd('Shot',
		                 project = SESSION['data']['project'],
		                 seqname = SESSION['data']['seq1'].code)

		versions = shots._fetch_one_to_many('Version')
		assert all([hasattr(s, '_versions') for s in shots])

		assert [v.code for v in versions] == expect
		assert len(versions)==9

		shot1_shot2_ids = ([id(v) for v in shots[0]._versions] \
		                   + [id(v) for v in shots[1]._versions])
		assert sorted([id(v) for v in versions]) == sorted(shot1_shot2_ids)

		versions_shot_1 = api._fnd('Shot', project = SESSION['data']['project'],
		                           code = shots[0].code)\
		                           ._fetch_one_to_many('Version')
		versions_shot_2 = api._fnd('Shot', project = SESSION['data']['project'],
		                           code = shots[1].code)\
		                           ._fetch_one_to_many('Version')

		assert [v.code for v in versions_shot_1] == expect[:-2]
		assert [v.code for v in versions_shot_2] == expect[-2:]



class Test_entity_fetch_many_to_many(_fetchtst):

##	def test_assert_is_many_to_many(self):
##		shotlist = api._fnd('Shot',
##		                    project = SESSION['data']['project'],
##		                    seqname = SESSION['data']['seq1'].code)
##		_test_assert_is_one_to_many(shotlist)

	def setUp(self):
		# test_backref_empty() modifies the database, so other tests may fail. Make a new default
		# session that the next test will use
		##self.startSession()

		assert SESSION['data'] is SESSION['data']
		#[x.code for x in all_tasks2]

	def test_fetch_one_to_many(self):
		assert SESSION['data'] is SESSION['data']
		tasks = api._fnd('Task', project = SESSION['data']['project'])
		users = tasks.users
		assert sorted([x.shortname for x in users]) == ['frank','ollie']

		task = api.find_one('Task', code='billy_design')
		task_user = task._fetch_many_to_many('User')
		assert len(task_user) == 1
		assert task_user[0].shortname=='frank'

		# repeat for single Entity
		frank = users[0]
		frank_tasks = frank._fetch_many_to_many('Task')
		assert sorted([x.code for x in frank_tasks]) == ['billy_design',
		                                                 'billy_model',
		                                                 'bobby_design',
		                                                 'bobby_model',
		                                                 'house_rig',
		                                                 'q001.0_s001.0_anim',
		                                                 'q001.0_s001.0_light',
		                                                 'q001.0_s002.0_anim',
		                                                 'q001.0_s002.0_comp',
		                                                 'q001.0_s002.0_layout',
		                                                 'q001.0_s002.0_light',
		                                                 'q001.0_s003.0_comp']

		_setup_testdata.assign_assets_to_shots(SESSION['data'])
		shots = api._fnd('Shot')
		shots_dict = dict((x.code, x) for x in shots)

		assets = shots._fetch_many_to_many('Asset')
		assets_dict = dict((x.code, x) for x in assets)

		assert sorted([x.code for x in assets]) == ['benny', 'billy', 'bobby',
		                                            'bottle', 'chair']

		shot_assets = shots_dict['q001.0_s001.0']._fetch_many_to_many('Asset')
		assert sorted([x.code for x in shot_assets]) == [u'benny', u'bobby', u'bottle', u'chair']

		shot_assets = shots_dict['q001.0_s002.0']._fetch_many_to_many('Asset')
		assert sorted([x.code for x in shot_assets]) == [u'billy', u'bobby']

		asset_shots = assets_dict['benny']._fetch_many_to_many('Shot')
		assert sorted([x.code for x in asset_shots]) == [u'q001.0_s001.0', u'q001.0_s003.0']


	def test_backref_empty(self):
		# Also test tasks that have no users, to ensure that they get an empty users attr added
		shots = api._fnd('Shot')
		#assets = shots._fetch_many_to_many('Asset')

		no_users = api._create_task(entity=shots[0], code='task_without_users', step='banana')
		no_users = api.find_one('Task', id=no_users.id)
		no_users._fetch_many_to_many('User')
		assert no_users.__dict__['_users'] == []

		#all_tasks = api._fnd('Task')
		#all_tasks._fetch_many_to_many('User')
		#no_user_task_from_entlist = [x for x in all_tasks if x.id==no_users.id][0]
		#assert no_user_task_from_entlist.__dict__['_users'] == []
		#assert id(no_user_task_from_entlist) != id(no_users)



class test_Api_Take_fetch(_fetchtst):
	def test_takelist_versions(self):
		shot = api.find_one('Shot', id=SESSION['data']['shots1'][0].id)
		shot._fetch_many_to_many('Take')

	def test_takelist_versions(self):
		shot = api.find_one('Shot', id=SESSION['data']['shots1'][0].id)
		shot._fetch_many_to_many('Take')



class test_Api_Task_fetch(_fetchtst):
	def test_shot__sequences(self):
		shots = api._fnd('Shot', project=SESSION['data']['project'])
		seqs = shots.fetch_sequences() # calls _fetch_many_other_side
		assert seqs[0].id == SESSION['data']['seq1'].id
		assert seqs[1].id == SESSION['data']['seq2'].id


	def test_shot_get_single_task(self):
		##self.startSession()

		shots = api._fnd('Shot', project=SESSION['data']['project'])
		assert all(['tasks' not in s for s in shots])

		tasks = shots[0].get_tasks_by_step('anim')
		assert len(tasks)==1
		assert tasks[0].code == 'q001.0_s001.0_anim'
		assert ['_tasks' not in s for s in shots] \
		       == [False, True, True, True, True, True, True, True, True, True]


	def __test_1fetch_tasks_on_shotlist(self): # unittest @iwueiwu
		# get shots
		##self.startSession()

		for x,(y,v) in api.ENTITY_TYPES.items():
			y._call_counter = 0
			v._call_counter = 0
		api.ShotEntity._call_counter
		shots = api._fnd('Shot', project=SESSION['data']['project']) # x = shots[0]
		assert all(['_tasks' not in x.__dict__ for x in shots])
		assert all(['tasks'  not in x._KoLuMnS for x in shots])

		assert shots._call_counter == 1, shots[0]._call_counter == 10

		# then get tasks
		_inject_debug_data = object()
		tasks = shots.fetch_tasks(_inject_debug_data=_inject_debug_data)

		# 2018-09-12: The following fails due to changes to EntityList - casting all entitylists
		# on entities to EntityList - eg shot.tasks is TaskList, not list
		## assert tasks._call_counter == 4 # one TaskList returned by fetch_tasks(); 3 shots have tasks
		## assert len(tasks) == 11
		assert tasks._call_counter == 11 # one TaskList returned by fetch_tasks(); 10 shots have tasks
		assert len(tasks) == 12

		assert all(['_tasks' in x.__dict__ for x in shots])
		assert all(['tasks' in x._KoLuMnS for x in shots])

		shots2 = api._fnd('Shot', project=SESSION['data']['project'])
		shots2._debug_task_property = False
		tasks2 = shots2.tasks
		assert len(tasks2) == 12 # eh... this used to be 11

		assert len(tasks) == len(tasks2)
		assert tasks[0] is not tasks2[0]
		assert tasks[0].id == tasks2[0].id


	def test_fetch_tasks_on_assetlist(self): # same as above, but with assets
		##self.startSession()

		assets = api._fnd('Asset', project=SESSION['data']['project']) # x = assets[0]
		assert all(['_tasks' not in x.__dict__ for x in assets])
		assert all(['tasks'  not in x._KoLuMnS for x in assets])

		# then get tasks
		_inject_debug_data = object()
		tasks = assets.fetch_tasks(_inject_debug_data=_inject_debug_data)
		assert len(tasks) == 9

		assert all(['_tasks' in x.__dict__ for x in assets])
		assert all(['tasks' in x._KoLuMnS for x in assets])

		assets2 = api._fnd('Asset', project=SESSION['data']['project'])
		assets2._debug_task_property = False
		tasks2 = assets2.tasks
		assert len(tasks2) == 9

		assert len(tasks) == len(tasks2)
		assert tasks[0] is not tasks2[0]
		assert tasks[0].id == tasks2[0].id


	def test_fetch_tasks_on_shot(self):
		##self.startSession()

		oneshot = api._fnd('Shot', id=SESSION['data']['shots1'][0].id)
		oneshot._debug_task_property =  False
		tasks1 = oneshot.fetch_tasks()

		oneshot2 = api._fnd('Shot', id=SESSION['data']['shots1'][0].id)
		oneshot2._debug_task_property =  False
		tasks2 = oneshot2.tasks
		assert tasks1[0].id == tasks2[0].id
		assert tasks1[0] is not tasks2[0]
		oneshot2._debug_task_property =  False
		assert tasks2[0] is oneshot2.tasks[0]


	# unittest 78393
	def test_fetch_tasks_on_asset(self): # same as above, but with assets
		self.startSession()

		# repeat, with assets
		oneasset = api._fnd('Asset', id=SESSION['data']['assets']['bobby'].id)
		oneasset._debug_task_property =  False

		# feth_tasks() calls readers.fetch_linked_tasks()
		tasks1 = oneasset.fetch_tasks() # calls

		oneasset2 = api._fnd('Asset', id=SESSION['data']['assets']['bobby'].id)
		oneasset2._debug_task_property =  False
		tasks2 = oneasset2.tasks
		assert tasks1[0].id == tasks2[0].id
		assert tasks1[0] is not tasks2[0]
		oneasset2._debug_task_property =  False
		assert tasks2[0] is oneasset2.tasks[0]


	def test_fetched_task__backref_shot(self):
		self.startSession()

		shot = api.find_one('Shot', id=SESSION['data']['shots1'][0].id)
		shot._debug_task_property =  False
		tasks = shot.tasks
		assert	all([t._shot==shot for t in tasks])


	def __test_task_fetch_backref(self):
		self.startSession()

		data = {'shot': SESSION['data']['shots1'][0],
		        'shot_task': SESSION['data']['tasks']['seq1_shot1_anim'],
		        'asset': SESSION['data']['assets']['billy'],
		        'asset_task': SESSION['data']['tasks']['billy_design']}
		for ptype in ('shot','asset'):
			task = api.find_one('Task', id=data[ptype+'_task'].id)
			parent = getattr(task, ptype)
			assert parent is getattr(task, ptype)
			assert parent is getattr(task, '_'+ptype)
			assert parent is not data[ptype] # not persistent
			assert '_tasks' not in parent # task hasnt been added parent._tasks


def run_with_coverage(func):
	def wrapper(*args, **kw):
		from . import coverage
		from qshot import Path
		cov_dir = Path(__file__).parent / 'coverage'
		cov_dir.mkdir()
		cov_dir = str(cov_dir)
		cov = coverage.coverage()
		cov.start()

		res = func(*args, **kw)

		cov.stop()
		cov.html_report(directory=cov_dir)
		print(cov_dir)
		Path(cov_dir).startfile()

		return res
	return wrapper

#@run_with_coverage
def run():
	run_test(Test_entity_fetch_many_to_many)
	run_test(Test_api_Entity__fetch_one_to_many)
	run_test(Test_api_EntityList__fetch_one_to_many)
	run_test(test_Api_Take_fetch)
	run_test(test_Api_Task_fetch)

if __name__=='__main__':
	run()

