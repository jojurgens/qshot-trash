# -*- coding: utf-8-*-
import os,sys
SESSION = {}
SQLITE = False
if SQLITE:
	os.environ['QSHOT_SQLITE'] = 'True'
import unittest
import qshot
sys.path.insert(0, os.path.dirname(__file__))
import _setup_testdata
import qshot.api as api
import qshot.sql.model_sqlite as m
import qshot.sql.session

from qshot.lib.helpers import assert_raises, run_test

class test_Api_Fetch(unittest.TestCase):

	def __init__(self, x):
		super(test_Api_Fetch, self).__init__(x)
		if not SESSION:
			self.startSession()
		self.data = SESSION['data']


	def startSession(self):
		"""Sets up a clean SqLite database and adds test data. We don't need to
		run this with every test method; only after running method that change the
		data"""
		if SQLITE:
			print '-'*80
			SESSION['session'] = m.set_sqlite_session()
			assert qshot.sql.session.SESSION is SESSION['session']

		SESSION['data'] = _setup_testdata.project_seq_shots(commit=False)
		_setup_testdata.shots_with_tasks(SESSION['data'], commit=False)
		_setup_testdata.assets_with_tasks(SESSION['data'])


	def test_shot__sequences(self):
		shots = api.find('Shot', project=self.data['project'])
		seqs = shots.fetch_sequences()
		assert seqs[0].id == self.data['seq1'].id
		assert seqs[1].id == self.data['seq2'].id


	def test_shot_get_single_task(self):
		shots = api.find('Shot', project=self.data['project'])
		assert all(['tasks' not in s for s in shots])

		tasks = shots[0].get_tasks_by_step('anim')
		assert len(tasks)==1
		assert tasks[0].code == 'seq1_shot1_anim'
		assert ['_tasks' not in s for s in shots] \
		       == [False, True, True, True, True, True, True, True, True, True]


	def test_fetch_tasks_on_shotlist(self): # unittest @iwueiwu
		# get shots
		for x,(y,v) in api.ENTITY_TYPES.items():
			y._call_counter = 0
			v._call_counter = 0
		api.ShotEntity._call_counter
		shots = api.find('Shot', project=self.data['project']) # x = shots[0]
		assert all(['_tasks' not in x.__dict__ for x in shots])
		assert all(['tasks'  not in x._KoLuMnS for x in shots])

		assert shots._call_counter == 1, shots[0]._call_counter == 10

		# then get tasks
		_inject_debug_data = object()
		tasks = shots.fetch_tasks(_inject_debug_data=_inject_debug_data)
		assert tasks._call_counter == 4 # one TaskList returned by fetch_tasks(); 3 shots have tasks
		assert len(tasks) == 11

		assert all(['_tasks' in x.__dict__ for x in shots])
		assert all(['tasks' in x._KoLuMnS for x in shots])

		shots2 = api.find('Shot', project=self.data['project'])
		shots2._debug_task_property = False
		tasks2 = shots2.tasks
		assert len(tasks2) == 11

		assert len(tasks) == len(tasks2)
		assert tasks[0] is not tasks2[0]
		assert tasks[0].id == tasks2[0].id


	def test_fetch_tasks_on_assetlist(self): # same as above, but with assets
		assets = api.find('Asset', project=self.data['project']) # x = assets[0]
		assert all(['_tasks' not in x.__dict__ for x in assets])
		assert all(['tasks'  not in x._KoLuMnS for x in assets])

		# then get tasks
		_inject_debug_data = object()
		tasks = assets.fetch_tasks(_inject_debug_data=_inject_debug_data)
		assert len(tasks) == 9

		assert all(['_tasks' in x.__dict__ for x in assets])
		assert all(['tasks' in x._KoLuMnS for x in assets])

		assets2 = api.find('Asset', project=self.data['project'])
		assets2._debug_task_property = False
		tasks2 = assets2.tasks
		assert len(tasks2) == 9

		assert len(tasks) == len(tasks2)
		assert tasks[0] is not tasks2[0]
		assert tasks[0].id == tasks2[0].id


	def test_1fetch_tasks_on_shot(self):
		oneshot = api.find('Shot', id=self.data['shots1'][0].id)
		oneshot._debug_task_property =  False
		tasks1 = oneshot.fetch_tasks()

		oneshot2 = api.find('Shot', id=self.data['shots1'][0].id)
		oneshot2._debug_task_property =  False
		tasks2 = oneshot2.tasks
		assert tasks1[0].id == tasks2[0].id
		assert tasks1[0] is not tasks2[0]
		oneshot2._debug_task_property =  False
		assert tasks2[0] is oneshot2.tasks[0]

	def test_1fetch_tasks_on_asset(self): # same as above, but with assets
		# repeat, with assets
		oneasset = api.find('Asset', id=self.data['assets']['bobby'].id)
		oneasset._debug_task_property =  False
		tasks1 = oneasset.fetch_tasks()

		oneasset2 = api.find('Asset', id=self.data['assets']['bobby'].id)
		oneasset2._debug_task_property =  False
		tasks2 = oneasset2.tasks
		assert tasks1[0].id == tasks2[0].id
		assert tasks1[0] is not tasks2[0]
		oneasset2._debug_task_property =  False
		assert tasks2[0] is oneasset2.tasks[0]


	def test_fetched_task__backref_shot(self):
		shot = api.find_one('Shot', id=self.data['shots1'][0].id)
		shot._debug_task_property =  False
		tasks = shot.tasks
		assert	all([t._shot==shot for t in tasks])


	def test_task_fetch_backref(self):
		data = {'shot': self.data['shots1'][0],
		        'shot_task': self.data['tasks']['seq1_shot1_anim'],
		        'asset': self.data['assets']['billy'],
		        'asset_task': self.data['tasks']['billy_design']}
		for ptype in ('shot','asset'):
			task = api.find_one('Task', id=data[ptype+'_task'].id)
			parent = getattr(task, ptype)
			assert parent is getattr(task, ptype)
			assert parent is getattr(task, '_'+ptype)
			assert parent is not data[ptype] # not persistent
			assert '_tasks' not in parent # task hasnt been added parent._tasks





##class test_Api_Fetch(unittest.TestCase):
##	def test__ShotMixin_shots(self):
##		seqs = api.find('Sequence', projectname='big_buck_bunny')
##		all_shots = seqs.shots
##		assert len(all_shots) == 31
##		all_shots[0].code == '08_a-team_001'
##		assert all_shots[0]._sequence.id == seqs[0].id
##
##		seq1 = api.find('Sequence', projectname='big_buck_bunny')
##		seq1_shots = seq1.shots
##
##		assets = api.find_one('Asset', projectname='big_buck_bunny',type='char')
##		asset.shots
##		seq1_shots
##
##



def run():
	run_test(test_Api_Fetch)

if __name__=='__main__':
	run()