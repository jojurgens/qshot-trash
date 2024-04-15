import os
import time
import unittest

os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

from qshot.sql.model import Project, Sequence, Shot, Task
import qshot.sql.maintenance.sequence_bid_days as seqbid
from qshot import api

class TestStuff(unittest.TestCase):
	step = 'anim'

	def setUp(self):
		self.project = Project(code='prj-%s' % time.time())
		self.sequence = Sequence(code='seq', project=self.project)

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



class Te__stAnimBid(TestStuff):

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

if __name__=='__main__':
	unittest.main()
