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

		SESSION['data'] = _setup_testdata.project_seq_shots()
		_setup_testdata.shots_with_tasks(SESSION['data'])

	def test_shot_get_single_task(self):
		shots = api.find('Shot', project=self.data['project'])
		assert all(['tasks' not in s for s in shots])

		tasks = shots[0].get_tasks_by_step('anim')
		assert len(tasks)==1
		assert tasks[0].code == 'seq1_shot1_anim'
		assert ['tasks' not in s for s in shots] \
		       == [False, True, True, True, True, True, True, True, True, True]

	def test_shot__sequences(self):
		shots = api.find('Shot', project=self.data['project'])
		seqs = shots.fetch_sequences()
		assert seqs[0].id == self.data['seq1'].id
		assert seqs[1].id == self.data['seq2'].id


	def test_1_fetch_tasks(self):
		shots = api.find('Shot', project=self.data['project'])
		tasks = shots.fetch_tasks()
		assert len(tasks) == 11

		shots2 = api.find('Shot', project=self.data['project'])
		shots2._debug_task_property = False
		tasks2 = shots2.tasks
		assert len(tasks2) == 11

		assert len(tasks) == len(tasks2)
		assert tasks[0] is not tasks2[0]
		assert tasks[0].id == tasks2[0].id

		oneshot = api.find('Shot', project=self.data['project'])[0]
		oneshot._debug_task_property =  False
		assert len(oneshot.tasks) == 3


		shot1 = api.find_one('Shot')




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