import os, sys
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

import unittest
import qshot.sql.model_sqlite as m
from qshot.lib.helpers import assert_raises, run_test

sys.path.insert(0, '..') # py3 go to hell
from tests import _setup_testdata
_setup_testdata.create_current_user()
sys.path.pop(0)

class __test_Model_Note(unittest.TestCase):

	def __test_note__link_tasks_to_note(self):
		#p = m.Project.find_one(m.Project.code=='test_project')
		ass = m.Asset('ass1')
		#ass.add_to_session()
		task1 = m.Task(code='1', step='design', asset=ass)
		task2 = m.Task(code='2', step='design', asset=ass)
		task3 = m.Task(code='3', step='design', asset=ass)
		task4 = m.Task('orphan', step='comp')

		# must be committed, or task.entity won't work
		ass.add_to_session()
		ass.commit()

		note1 = m.Note(code='alsd;a;sl;dla;d')
		note1.link_tasks_to_note([task1,task2])
		note1.link_tasks_to_note([task3], append=True)

		assert note1.step == 'design'
		assert note1.linked_entity_type == 'Asset'

		assert note1.tasks == [task1,task2,task3]

		note1.link_tasks_to_note([task1,task2])
		assert note1.tasks == [task1,task2]

		try:
			note1.link_tasks_to_note([task4])
			raise Exception('Should have raised')
		except:
			pass

##if __name__=='__main__':
##	test_Model_Note().test_note__link_tasks_to_note()

def run():
	run_test(test_Model_Note)

if __name__=='__main__':
	run()