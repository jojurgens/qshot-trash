import unittest
import qshot.sql.model_sqlite as m
from qshot.lib.helpers import assert_raises, run_test

class test_Model_Note(unittest.TestCase):

	def test_note__link_tasks_to_note(self):
		#p = m.Project.find_one(m.Project.code=='test_project')
		ass = m.Asset('ass')
		#ass.add_to_session()
		task1,task2,task3 = map(lambda i: m.Task(code=str(i), step='anim', asset=ass), range(3))
		task4 = m.Task('4', step='comp')

		note1 = m.Note()
		note1.link_tasks_to_note([task1,task2])
		note1.link_tasks_to_note([task3], append=True)

		assert note1.step == 'anim'
		assert note1.linked_entity_type == 'Asset'

		assert note1.tasks == [task1,task2,task3]

		note1.link_tasks_to_note([task1,task2])
		assert note1.tasks == [task1,task2]

		try:
			note1.link_tasks_to_note([task4])
			raise Exception('Should have raised')
		except:
			pass

def _run():
	run_test(test_Model_Note)

if __name__=='__main__':
	_run()