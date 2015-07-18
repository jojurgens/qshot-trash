import unittest
import qshot.sql.model_sqlite as m
from qshot.lib.helpers import assert_raises, run_test

class test_Model_Task(unittest.TestCase):

	def test_link_type(self):
		# also tested in test_api_task

		ass = m.Asset('ass')
		#ass.add_to_session()
		task1 = m.Task('task1', step='anim', asset=ass)
		task2 = m.Task('task1', step='comp') # should raise Task.before_insert

		assert task1.link_type == 'Asset'
		assert task2.link_type is None

		ass.tasks.append(task2)
		assert task2.link_type == 'Asset'

		task1.asset = None
		assert task1.link_type == ''

		task1.asset = ass
		assert task1.link_type == 'Asset'
		assert task2.link_type == 'Asset'
		ass.tasks = []
		assert task1.link_type == ''
		assert task2.link_type == ''


	def test_validator_notnull(self): # stupid test
		tsk = m.Task('s1_anim', step='anim')
		tsk.add_to_session()
		tsk.commit()
		assert tsk.usernames == ''
		assert tsk.status == ''

	def test_get_linked(self):
		ass = m.Asset('asset')
		shot = m.Shot('shot')
		task = m.Task('task1', step='anim', asset=ass)
		assert task.get_linked() is ass
		task.asset = None
		assert task.get_linked() is None
		task.shot = shot
		assert task.get_linked() is shot


def run():
	run_test(test_Model_Task)

if __name__=='__main__':
	run()