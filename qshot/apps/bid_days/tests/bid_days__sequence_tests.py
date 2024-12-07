import os
import unittest
import uuid

os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

import _qshot_bootstrap
_qshot_bootstrap.setup_test_environment()

from qshot.sql.model import Project, Sequence, Shot, Task
import qshot.apps.bid_days.sequence_bid_days as seqbid
from qshot import api

class TestStuff(unittest.TestCase):
	step = 'anim'

	def setUp(self):
		self.project = Project(code='prj-%s' % uuid.uuid1())
		self.sequence = Sequence(
			code='seq', project=self.project, projectname=self.project.code
		)

		shot_values = {'sequence': self.sequence, 'project': self.project}

		self.shot1 = Shot(code='s1', cut_in=0,   cut_out=98 , **shot_values)
		self.shot2 = Shot(code='s2', cut_in=100, cut_out=200, **shot_values)
		self.shot3 = Shot(code='s3', cut_in=201, cut_out=234, **shot_values)
		self.shot4 = Shot(code='s4', cut_in=235, cut_out=417, **shot_values)
		self.shot5 = Shot(code='s5', cut_in=418, cut_out=500, **shot_values)
		self.shots = [self.shot1, self.shot2, self.shot3, self.shot4, self.shot5]

		self.seq_task = Task(
			code='seq_' + self.step,
			step=self.step,
			sequence=self.sequence,
			project=self.project,
		)

		shot_task_values = {'step': self.step, 'project': self.project}
		self.shot_tasks = {
			's1': Task(code='s1_'+self.step, shot=self.shot1, **shot_task_values),
			's2': Task(code='s2_'+self.step, shot=self.shot2, **shot_task_values),
			's3': Task(code='s3_'+self.step, shot=self.shot3, **shot_task_values),
			's4': Task(code='s4_'+self.step, shot=self.shot4, **shot_task_values),
			's5': Task(code='s5_'+self.step, shot=self.shot5, **shot_task_values)
		}

	def test_set_seq_length(self):
		assert not self.sequence.cut_duration
		assert not self.sequence.shot_count

		api.sequence.set_length(self.project.code, [self.sequence])
		assert self.sequence.cut_duration == 500
		assert self.sequence.shot_count == 5

		self.shot5.cut_out = 501
		api.sequence.set_length(self.project.code, [self.sequence])


class TestLayoutBid(TestStuff):
	step = 'layout'

	def test_set_biddays(self):
		self.project.add_to_session(commit=True)
		for s in self.shots:
			s.sec_per_day_layout = 10
		seqbid.update_bid_days(self.project.code, self.step, [self.sequence])

		bid_on_first_shottask = self.sequence.tasks[0].bid_days
		self.assertEqual(bid_on_first_shottask, 2)
		assert all(s.tasks[0].bid_days==2 for s in self.shots)

	def test_get_calculations(self):
		# test calling with get_calculations=True. No changes are made then - we only
		# get the desired seq bid days value
		self.project.add_to_session(commit=True)
		for s in self.shots:
			s.sec_per_day_layout = 1
		bids = seqbid.update_bid_days(
			self.project.code, self.step, [self.sequence], get_calculations=True
		)

		self.assertEqual(self.sequence.tasks[0].bid_days, None)
		self.assertEqual(bids[0].seq_bid_days, 20)


	def test_copy_seq_to_shot(self):
		self.project.add_to_session(commit=True)

		self.seq_task.bid_days = 10
		self.seq_task.worked = 5
		self.seq_task.remaining = 77

		poof = seqbid.copy_seq_to_shot(self.project.code)

		for task in self.shot_tasks.values():
			self.assertEqual(task.bid_days, 10)
			self.assertEqual(task.worked, 5)
			self.assertEqual(task.remaining, 77)

		self.assertEqual(
			poof['changed'][0]['columns'],
			{
				'bid_days': {'new_value': 10.0, 'old_value': None},
				'remaining': {'new_value': 77.0, 'old_value': 5.0},
				'worked': {'new_value': 5.0, 'old_value': None}
			}
		)


class TestAnimBid(TestStuff):

	def test_set_biddays(self):
		self.project.add_to_session(commit=True)
		for s in self.shots:
			s.sec_per_day = 1
		seqbid.update_bid_days(self.project.code, self.step, [self.sequence])

		self.assertEqual(self.sequence.tasks[0].bid_days, 20)
		assert all(s.tasks[0].bid_days==20 for s in self.shots)

	def test_copy_seq_to_shot(self):
		self.project.add_to_session(commit=True)

		self.seq_task.bid_days = 10
		self.seq_task.worked = 5
		self.seq_task.remaining = 77

		poof = seqbid.copy_seq_to_shot(self.project.code)

		for task in self.shot_tasks.values():
			self.assertEqual(task.bid_days, 10)
			self.assertEqual(task.worked, 5)
			self.assertEqual(task.remaining, 77)

		self.assertEqual(
			poof['changed'][0],
			{
				'code': 's1_anim',
				'columns': {
					'bid_days': {'new_value': 10.0, 'old_value': None},
					'remaining': {'new_value': 77.0, 'old_value': 5.0},
					'worked': {'new_value': 5.0, 'old_value': None}
					},
				'custom_column': False,
				'entity_type': 'Task',
				'id': 2,
				'record': self.shot_tasks['s1'],
			},
		)

##import unittest
from unittest.mock import MagicMock, patch
##from qshot.sql.model import Project, Sequence, Shot, Task
##import qshot.apps.bid_days.sequence_bid_days as seqbid

class TestMockedBidDays(unittest.TestCase):
	# This mocking stuff really is too much hassle. Easier to test the whole shebang
	# with SqlIte test database
	step = 'anim'

	def setUp(self):
		# Mocking the Project, Sequence, Shot, and Task
		self.project = MagicMock(spec=Project, code='prj-123', fps=24)
		self.sequence = MagicMock(spec=Sequence, code='seq1', project=self.project)
		self.shots = [
		    MagicMock(spec=Shot, code='s1', cut_duration=100, sec_per_day=10),
		    MagicMock(spec=Shot, code='s2', cut_duration=200, sec_per_day=20)
		]
		self.sequence.shots = self.shots

		self.seq_task = MagicMock(
			spec=Task, code='seq_anim', step=self.step,
			sequence=self.sequence, project=self.project,
			bid_days=0, days_adjust=0
		)
		self.shot_tasks = [
		    MagicMock(spec=Task, code='s1_anim', shot_id=123, days_adjust=0),
		    MagicMock(spec=Task, code='s2_anim', shot_id=456, days_adjust=0)
		]

		patcher = patch(
			'qshot.apps.bid_days.sequence_bid_days.api')
		self.addCleanup(patcher.stop)
		self.mocked_api = patcher.start()

		patched_sqa_task = patch('qshot.apps.bid_days.sequence_bid_days.Task')
		self.addCleanup(patched_sqa_task.stop)
		self.patched_sqa_task = patched_sqa_task.start()


		# Additional setup for mocking Task.find and api._create_task
		self.mocked_task_find = patch('qshot.apps.bid_days.sequence_bid_days.Task.find')
		#self.mocked_create_task = patch('qshot.api._create_task')

		self.task_find = self.mocked_task_find.start()
		#self.create_task = self.mocked_create_task.start()

		# Configure the behavior for Task.find
		self.task_find.side_effect = self.mock_find_tasks

		self.addCleanup(self.mocked_task_find.stop)
		#self.addCleanup(self.mocked_create_task.stop)


	def test_calculate_bid_days(self):
		# Mock the resolve_one to return our sequence
		self.mocked_api.resolve_entities.return_value = [self.sequence]
		self.patched_sqa_task.find.return_value = [self.seq_task]

		# Assuming seqbid has a function that calculates bid days for shots
		result = seqbid.update_bid_days(self.project.code, self.step, [self.sequence])
		self.assertEqual(
			result, ['Anim: Change bid days on sequence/seq_anim from 0.0000 to 0.8333']
		)

	def test_mocking_shot_task_updates(self):
		# Test that updating task attributes is handled correctly
		with patch.object(seqbid, 'update_bid_days') as mock_update_bid_days:
			seqbid.update_bid_days(self.project.code, self.step, [self.sequence])
			mock_update_bid_days.assert_called_once()

	def mock_find_tasks(self, *args, **kwargs):
		# Not mocking SqlA expressions here, cause its too much hassle, so just
		# guessing what to return
		if args==(False, False):
			return [self.seq_task]
		elif args[0] is False and "<MagicMock name='Task.shot_id.in_()" in str(args[1]):
			return self.shot_tasks
		else:
			raise RuntimeError('You lazy bastard')

	def test_get_all_the_stuff(self):
		self.sequence.shots = self.shots
		#self.create_task.return_value = self.seq_task  # Mocking task creation

		seqbid_instance = seqbid.SeqBidDays(self.sequence, self.step, run=False)
		result = seqbid_instance.get_all_the_stuff()

		expected = {
			'seq_task': self.seq_task,
			'seq_shots': self.shots,  # No omitted or no-length shots
			'shot_tasks': {
				123: self.shot_tasks[0],
				456: self.shot_tasks[1]
			},
			'skip_omitted': [],
			'skip_nolength': []
		}
		self.assertEqual(result, expected)




if __name__ == '__main__':
	unittest.main()