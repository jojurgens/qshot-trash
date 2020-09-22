import os, time
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'
import unittest

import qshot
import qshot.sql.model as m
from qshot.sql.helpers import print_query
from qshot.lib.helpers import run_test
import qshot.api.slate as sl

import _setup_testdata
_setup_testdata.create_current_user()


class test_Sql_ShotGroup(unittest.TestCase):

	def _create_stuff(self):
		project = m.Project('unittest-%i' % time.time())
		shots = []
		takes = {}
		for i in range(0, 5):
			shotname = 'q001.0_s%03d.0' % i
			shot = m.Shot(shotname, project)
			shots.append(shot)
			takes[shotname] = [m.Take('%s_take_%i' % (shotname, y),
									  shots=[shot], project=project)
							   for y in range(3)]

		project.add_to_session(commit=True) # required for test to work
		return project, shots, takes

	def test_create(self):
		project, shots, takes = self._create_stuff()
		# group with shots 0 and 1
		slate1 = sl.create_slate(project=project, shots=[shots[1], shots[0]])
		assert slate1.code == '%s_0001' % project.code
		assert slate1.name == 'q1_s0-1'
		assert slate1.shots == [shots[1], shots[0]]
		assert shots[0].slates == [slate1]

		slate2 = sl.create_slate(project=project, shots=[shots[0], shots[2], shots[3]])
		assert slate2.code == '%s_0002' % project.code
		assert slate2.name == 'q1_s0,2-3'
		assert slate2.shots == [shots[0], shots[2], shots[3]]
		assert shots[0].slates == [slate1, slate2]

	def test_create_resolve(self):
		project = m.Project('xx')

		shots = [m.Shot('q001.0_s%03d.0'%i, project) for i in range(0, 10)]
		project.add_to_session(commit=True) # required for test to work

		# group with shots 0 and 1
		project_dict = qshot._entity_hash(project)
		shot_dicts = qshot._entity_hash([shots[1], shots[0]])
		slate1 = sl.create_slate(project = project_dict,
									shots = shot_dicts)
		assert slate1.project == project
		assert slate1.shots == [shots[1], shots[0]]

	def test_1add_entities(self):
		project, shots, takes = self._create_stuff()

		slate = sl.create_slate(project=project, shots=[shots[0], shots[1]])
		assert slate.shots == [shots[0], shots[1]]

		sl.add_entities(slate, [shots[2]] + shots[2].takes)

		assert slate.name == 'q1_s0-2'
		assert slate.shots == [shots[0], shots[1], shots[2]]
		assert slate.takes == shots[2].takes

		# Replace entities
		sl.add_entities(slate, [shots[3], shots[3].takes[0]], replace=True)
		assert slate.name == 'q1_s3'
		assert slate.shots == [shots[3]]
		assert slate.takes == [shots[3].takes[0]]

	def test_2remove_entities(self):
		project, shots, takes = self._create_stuff()
		shot0_takes = shots[0].takes
		shot1_takes = shots[1].takes
		slate = sl.create_slate(project=project,
								shots=[shots[0], shots[1]],
								takes = shot0_takes + shot1_takes)
		assert slate.name == 'q1_s0-1'
		assert slate.shots == [shots[0], shots[1]]
		assert slate.takes == shot0_takes + shot1_takes

		sl.remove_entities(slate, [shots[0]] + shot1_takes)
		assert slate.name == 'q1_s1'
		assert slate.shots == [shots[1]]
		assert slate.takes == shot0_takes


def run():
	run_test(test_Sql_ShotGroup)

if __name__=='__main__':
	run()