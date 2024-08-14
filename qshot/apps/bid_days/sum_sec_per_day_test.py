import os
import time
import unittest

os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

from qshot.sql.model import Project, Sequence, Shot, Task
import qshot.apps.bid_days.sum_sec_per_day as sumsec
from qshot import api

class TestStuff(unittest.TestCase):
	step = 'anim'

	def setUp(self):
		self.project = Project(code='prj-%s' % time.time(), name='MyMovie', fps=25)
		self.sequence = Sequence(
			code='seq', project=self.project, cut_duration=500
		)

		shot_values = {
			'sequence': self.sequence,
			'project': self.project,
			'sec_per_day': 2,
			'sec_per_day_layout': 10
		}

		self.shot1 = Shot(code='s1', cut_in=0,   cut_out=98 , **shot_values)
		self.shot2 = Shot(code='s2', cut_in=100, cut_out=200, **shot_values)
		self.shot3 = Shot(code='s3', cut_in=201, cut_out=234, **shot_values)
		self.shot4 = Shot(code='s4', cut_in=235, cut_out=417, **shot_values)
		self.shot5 = Shot(code='s5', cut_in=418, cut_out=500, **shot_values)
		self.shots = [self.shot1, self.shot2, self.shot3, self.shot4, self.shot5]
		self.sequence.cut_duration = sum([s.cut_duration for s in self.shots])
		assert self.sequence.cut_duration == 500

##		self.seq_task = Task(
##			code='seq_' + self.step,
##			step=self.step,
##			sequence=self.sequence,
##			project=self.project
##		)
##
##		shot_task_values = {'step': self.step, 'project': self.project}
##		self.shot_tasks = {
##			's1': Task(code='s1_'+self.step, shot=self.shot1, **shot_task_values),
##			's2': Task(code='s2_'+self.step, shot=self.shot2, **shot_task_values),
##			's3': Task(code='s3_'+self.step, shot=self.shot3, **shot_task_values),
##			's4': Task(code='s4_'+self.step, shot=self.shot4, **shot_task_values),
##			's5': Task(code='s5_'+self.step, shot=self.shot5, **shot_task_values)
##		}
	step = 'layout'

	def test_get_biddays(self):
		self.project.add_to_session(commit=True)
##		for s in self.shots:
##			s.sec_per_day_layout = 10
		seqbid = sumsec.SequenceBid(self.sequence, 'layout')
		seqbid.bid_days
		self.assertEqual(seqbid.bid_days, 2)

	def test_fps(self):
		seqbid = sumsec.SequenceBid(self.sequence, 'layout')

		# with different fps
		shotbids = seqbid.get_bid_days(fps=50)
		self.assertEqual(sum(shotbids), 1)

	def test_default_values(self):
		for s in self.shots:
			s.sec_per_day = 0
		seqbid = sumsec.SequenceBid(self.sequence, 'layout')
		shotbids = seqbid.get_bid_days(step='anim', default_sec_per_day=1)
		self.assertEqual(sum(shotbids), 20)

		shotbids2 = seqbid.get_bid_days(step='anim', default_sec_per_day=0.5)
		self.assertEqual(sum(shotbids2), 40)

	def test_get_calculations(self):
		# test calling with get_calculations=True. Nop vcha ges are made then - we only
		# get the desired seq bid days value
		self.project.add_to_session(commit=True)
		for s in self.shots:
			s.sec_per_day_layout = 1
		bid = sumsec.SequenceBid(
			self.sequence, self.step, self.sequence
		)

		self.assertEqual(bid.bid_days, 20)

	def test_table(self):
		seqbid = sumsec.SequenceBid(self.sequence, 'layout')
		table1 = seqbid.table()
		assert '*25.00' not in table1
		assert '(99 / 25) / 10.0' in table1
		assert '500 fr' in table1
		assert '20.000 sec' in table1
		assert '2.000 days' in table1

		print(table1)

		self.shots[0].sec_per_day_layout = 0
		table2 = seqbid.table()
		assert '(99 / 25) / 25.0' in table2
		assert '1.762 days' in table2
		print(table2)

if __name__=='__main__':
	unittest.main()
