# -*- coding: utf-8-*-

import unittest
import _setup_testdata
import qshot.api
import qshot.sql.model_sqlite as m
import qshot.api.find as ff

from qshot.lib.helpers import assert_raises, run_test


class test_Api_Fetch(unittest.TestCase):

	def setUp(self):
		m.set_sqlite_session()
		self.data = _setup_testdata.project_seq_shots()
		_setup_testdata.shots_with_tasks(self.data)

	def test_shot_get_single_task(self):
		shots = ff.find('Shot', project=self.data['project'])
		assert all(['tasks' not in s for s in shots])

		tasks = shots[0].get_tasks_by_step('anim')
		assert len(tasks)==1
		assert tasks[0].code == 'seq1_shot1_anim'
		assert ['tasks' not in s for s in shots] \
		       == [False, True, True, True, True, True, True, True, True, True]

	def test_shot__sequences(self):
		shots = ff.find('Shot', project=self.data['project'])
		seqs = shots.fetch_sequences()
		assert seqs[0].id == self.data['seq1'].id
		assert seqs[1].id == self.data['seq2'].id

	def test_1_fetch_tasks(self):
		shots = ff.find('Shot', project=self.data['project'])
		tasks = shots.fetch_tasks()
		tasks

	def test_1_fetch_tasks2(self):
		shots = ff.find('Shot', project=self.data['project'])
		tasks = shots.fetch_tasks()
		tasks


def run():
	run_test(test_Api_Fetch)

if __name__=='__main__':
	run()