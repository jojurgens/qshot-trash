import os, sys
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

import unittest, warnings
if os.getenv('QSHOT_SQLITE'):
	import qshot.sql.model_sqlite as m
else:
	import qshot.sql.model as m
import qshot.sql
from qshot.lib.qdebug.helpers import assert_raises, run_test

sys.path.insert(0, '..') # py3 go to hell
from tests import _setup_testdata
_setup_testdata.create_current_user()
sys.path.pop(0)

class test_Model_Task(unittest.TestCase):

	def test_link_type(self):
		# Task.link_type isnt set until commit
		asset = m.Asset('ass1')
		shot = m.Shot('shot')
		TASK = m.Task('task1', step='x', asset=asset)

		assert TASK.link_type is None
		TASK.add_to_session(commit=True)
		assert TASK.link_type == 'Asset'

		TASK.asset = None
		assert TASK.link_type == 'Asset'
		TASK.commit()
		assert TASK.link_type == ''

		TASK.shot = shot
		assert TASK.link_type == ''
		TASK.commit()
		assert TASK.link_type == 'Shot'

		TASK.sequence = m.Sequence('seq')
		assert TASK.link_type == 'Shot'
		TASK.commit()
		assert TASK.link_type == 'Sequence'

	def test_entity(self):
		asset = m.Asset('ass1')
		shot = m.Shot('shot')
		TASK = m.Task('task1', step='x', asset=asset)
		TASK.add_to_session()
		shot.add_to_session()

		assert TASK.entity is None
		TASK.commit()
		assert TASK.entity is asset

		TASK.shot = shot
		TASK.commit()
		assert TASK.entity is shot

	def test_validator_notnull(self): # stupid test
		TASK = m.Task('s1_anim', step='anim')
		TASK.add_to_session()
		TASK.commit()
		assert TASK.usernames == ''
		assert TASK.status == ''

	def test_validator_user(self):
		#if os.getenv('QSHOT_SQLITE'):
		#	warnings.warn('test_validator_user cannot run when using sqlite')
		users = _setup_testdata.create_users({}, commit=False)
		users = list(users['users'].values())

		# Add user to new uncommitted task. Task.usernames will be set by
		# events.before_insert()
		TASK = m.Task('s1_anim', step='anim')#, users=users.values())
		TASK._usernames_debug = None

		assert TASK.users == []
		assert TASK.usernames == ''
		assert TASK._usernames_debug is None
		#TASK.add_to_session()
		#TASK.commit()
		del(TASK)

		TASK2 = m.Task('s1_anim', step='anim')#, users=users.values())
		TASK2._usernames_debug = None
		assert TASK2.users == []
		TASK2.users = users
		assert TASK2.usernames == ''
		TASK2.commit()
		assert TASK2.usernames == 'frank,ollie'
		assert TASK2._usernames_debug == 'before_insert 3'

		TASK2.users = []
		TASK2.commit()
		assert TASK2.usernames == ''
		assert TASK2._usernames_debug == 'before_update 2'

		TASK3 = m.Task('s1_anim', step='anim',  users=users)
		TASK3._usernames_debug = None

		assert TASK3.users == users

		#if qshot.sql.SQA_1_4:
		#	gudd = TASK3.usernames
		#	assert TASK3.usernames == 'frank,ollie'
		#else:
		#	assert TASK3.usernames is None # huh - 1.3 only?
		assert TASK3.usernames is None
		TASK3.commit()
		assert TASK3.usernames == 'frank,ollie'

		#if qshot.sql.SQA_1_4:
		#	assert TASK3._usernames_debug == 'before_update 3'
		#else:
		assert TASK3._usernames_debug == 'before_insert 3'


def run():
	run_test(test_Model_Task)

if __name__=='__main__':
	run()