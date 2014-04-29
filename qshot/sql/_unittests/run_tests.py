# set sys.path
import os, imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

import unittest
import doctest

#import qshot.sql._unittests.find as find
import qshot.sql._unittests.test_events as events
import qshot.sql._unittests.test_main as api
import qshot.sql._unittests.test_version as version

class __Test_Find(unittest.TestCase):
	def test_find_shots(self):
		find.test_find_shots()

	def test_find_shots_by_tasks(self):
		find.test_find_shots_by_tasks()


class Test_Events(unittest.TestCase):
	def test_events(self):
		events.test_events()


class Test_Api(unittest.TestCase):
	def test_1(self):
		api.test1()
	def test_2(self):
		api.test2()

class Test_Version(unittest.TestCase):
	def test_1(self):
		version.test_versions()
	def test_2(self):
		version.test_media()

def _run_test(cls):
	suite = unittest.TestLoader().loadTestsFromTestCase(cls)
	unittest.TextTestRunner(verbosity=3).run(suite)

if __name__=='__main__':
	_run_test(Test_Events) # run first, not sqlite, blahrgh
	_run_test(Test_Api)
	#_run_test(Test_Find)
	_run_test(Test_Version)
