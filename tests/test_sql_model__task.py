import os
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

import unittest
import qshot.sql.model_sqlite as m
from qshot.lib.helpers import assert_raises, run_test

class test_Model_Task(unittest.TestCase):

	def test_link_type(self):
		# Task.link_type isnt set until commit
		asset = m.Asset('ass1')
		shot = m.Shot('shot')
		task = m.Task('task1', step='x', asset=asset)

		assert task.link_type is None
		task.add_to_session(commit=True)
		assert task.link_type == 'Asset'

		task.asset = None
		assert task.link_type == 'Asset'
		task.commit()
		assert task.link_type == ''

		task.shot = shot
		assert task.link_type == ''
		task.commit()
		assert task.link_type == 'Shot'

		task.sequence = m.Sequence('seq')
		assert task.link_type == 'Shot'
		task.commit()
		assert task.link_type == 'Sequence'



	def test_entity(self):
		asset = m.Asset('ass1')
		shot = m.Shot('shot')
		task = m.Task('task1', step='x', asset=asset)
		task.add_to_session()
		shot.add_to_session()

		assert task.entity is None
		task.commit()
		assert task.entity is asset

		task.shot = shot
		task.commit()
		assert task.entity is shot


	def test_validator_notnull(self): # stupid test
		tsk = m.Task('s1_anim', step='anim')
		tsk.add_to_session()
		tsk.commit()
		assert tsk.usernames == ''
		assert tsk.status == ''


def run():
	run_test(test_Model_Task)

if __name__=='__main__':
	run()