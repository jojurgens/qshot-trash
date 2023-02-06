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
	def test_set_asset(self):
		prj = m.Project(code='prj')
		asset = m.Asset('bobby', project=prj)
		task = m.Task(code='foo', asset=asset, project=prj)
		assert task.link_type == 'Asset'

		task.asset = None
		assert not task.link_type
		assert not task.asset_type

	def test_set_seqshot(self):
		prj = m.Project(code='prj')
		seq = m.Sequence('q1', project=prj)
		shot = m.Shot(code='s1', project=prj)

		task = m.Task(code='foo', sequence=seq, project=prj)
		assert task.link_type == 'Sequence'
		task.sequence = None
		assert not task.link_type

		task.shot = shot
		assert task.link_type=='Shot'

	def test_entity(self):
		asset = m.Asset('ass1')
		shot = m.Shot('shot')
		task = m.Task('task1', asset=asset)
		task.add_to_session()
		shot.add_to_session()

		assert task.entity is None
		task.commit()
		assert task.entity is asset

		task.asset = None
		task.shot = shot
		task.commit()
		assert task.entity is shot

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
		TASK.users == [] # 1
		TASK.users = users # 2
		TASK.users = [] # 3
		TASK.users = users # 4
		users[0].tasks = []
##		assert TASK.usernames == ''
##		assert TASK._usernames_debug is None
		#TASK.add_to_session()
		#TASK.commit()
##		del(TASK)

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