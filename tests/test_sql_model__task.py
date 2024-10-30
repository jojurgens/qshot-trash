import os, sys

os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'
sys.path.insert(0, '..') # py3 go to hell
from tests import _setup_testdata
_setup_testdata.create_current_user()
sys.path.pop(0)

import unittest, warnings

import qshot.sql
import qshot.sql.model_sqlite as m
from qshot.lib.qdebug.helpers import assert_raises, run_test


from qshot.lib.qdebug.helpers import assert_raises, run_test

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
		assert task.entity is asset
		assert task.id is None
		assert task.entity.id is None

		task.asset = None
		task.shot = shot
		task.commit()
		assert task.entity is shot

	def test_validator_notnull(self): # stupid test
		TASK = m.Task('s1_anim', step='anim')
		TASK.add_to_session()
		TASK.commit()
		assert TASK.usernames == ''
		assert TASK.status == 'wtg'

	def test_validator_user(self):
		if os.getenv('QSHOT_SQLITE'):
			warnings.warn('test_validator_user cannot run properly when using sqlite')

		users = _setup_testdata.create_users({}, commit=False)
		users = list(users.values())

		TASK2 = m.Task('s1_anim', step='anim')
		TASK2.users = users
		assert TASK2.usernames == ''

		# Task._set_usernames() is only called when events are installed, which
		# is not the case with SqLite using tests. Need to fix that
		assert TASK2.usernames == ''
		if os.getenv('QSHOT_SQLITE'):
			TASK2._set_usernames('unittest')

		if TASK2.usernames != 'frank,ollie':
			raise AssertionError("task usernames is '%s'" % TASK2.usernames)


		TASK2.users = []
		if os.getenv('QSHOT_SQLITE'):
			TASK2._set_usernames('unittest2') # Call explicitely - normally auto called by events.py
		assert TASK2.usernames == ''

		TASK3 = m.Task('s1_anim', step='anim',
					   users=[users[1], users[0]])

		assert TASK3.users == [users[1], users[0]]
		assert TASK3.usernames in (None, '') # Should always be '', but SqlAlchemy is doing something silly while unittesting
		if os.getenv('QSHOT_SQLITE'):
			TASK3._set_usernames('unittest')

		TASK3.commit()
		assert TASK3.usernames == 'frank,ollie'
		TASK3.commit()

		task3b = m.Task.find_one(m.Task.id==TASK3.id)
		assert task3b.users == [users[1], users[0]]

def run():
	run_test(test_Model_Task)

if __name__=='__main__':
	run()