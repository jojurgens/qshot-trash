import os
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'
import unittest

SQLITE = 1
if SQLITE:
	import qshot.sql.model_sqlite as m
else:
	import qshot.sql.model as m
from qshot.sql.helpers import print_query
from qshot.lib.helpers import run_test
import qshot.api.shotgroup as shotgr

import _setup_testdata
_setup_testdata.create_current_user()


##def _make_shot(prj, code):
##	def make_version(i, prj, shot):
##		v = m.Version('s%i'%i, shot=shot, project=prj)
##		if SQLITE:
##			v.add_to_session()
##			v.commit()
##		return v
##
##	shot = m.Shot(code, project=prj)
##	if SQLITE:
##		shot.add_to_session()
##
##	for i in range(3):
##		make_version(i, prj, shot)
##	return shot

class __test_Sql_ShotGroup(unittest.TestCase):
	def test_things(self):
		project = m.Project('xx')

		shots = [m.Shot('q001.0_s%03d.0'%i, project) for i in range(0, 10)]
		project.commit()

		# group with shots 0 and 1
		gr1a = shotgr.create(shots[0], shots[1])
		assert gr1a.shots == [shots[0], shots[1]]
		assert gr1a.name == 'q001.0 s0-1'

		# Create group with shots 0 and 2
		# Since a group with the *first* shots is used, that group is used
		# This actually is pretty unintuitive, but it ain't worth the bother to change it
		gr1b = shotgr.create(shots[0], shots[2])
		assert gr1a is gr1b
		assert gr1b.shots == [shots[0], shots[1], shots[2]]
		assert gr1a.name == 'q001.0 s0-2'

		# Remove a shot from the group
		shotgr.remove_entities(gr1a, [shots[0]])
		assert gr1a.shots == [shots[1], shots[2]]

		# Make another group
		gr2 = shotgr.create(shots[4], shots[1], shots[5])
		assert gr2.shots == [shots[1], shots[4], shots[5]]
		assert gr1a.shots == [shots[2]]
		assert gr2.name == 'q001.0 s1,4-5'
		assert gr1a.name == 'q001.0 s1-2' # wrong!

		# Find the shotgroup that a shot belongs to
		find_something = shotgr.find_one(shots[2])
		assert find_something is gr1a
		assert find_something is gr1a



def run():
	run_test(test_Sql_ShotGroup)

if __name__=='__main__':
	run()