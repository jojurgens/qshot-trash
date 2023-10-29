import os, sys
import unittest

os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

sys.path.insert(0, os.path.dirname(__file__))
import _setup_testdata, _bootstrap # type: ignore
_bootstrap.unittesting_bootstrap()
sys.path.pop(0)

import qshot
import qshot.sql.session
import qshot.sql.model as m
from qshot.lib.qdebug import assert_raises, run_test
if 'api2' in __file__:
	import qshot.api2 as api
else:
	import qshot.api as api


class test_Api_MapEntity(unittest.TestCase):

	def __init__(self, x):
		super(test_Api_MapEntity, self).__init__(x)
		self.startSession()

	def startSession(self):
		"""Set up a clean SqLite database and replace the one currently in use on
		all model tables - then add some basic test data.

		We don't need to run this with every test method; only after running
		methods that change the data"""
		_setup_testdata.start_session(create_stuff=False)

		S = m.Shot
		prj = m.Project('prj')
		prj.add_to_session()
		shots = [
		    S('abc', title='q', description='foo', project=prj),
		    S('ab',  title='w', description='foo', project=prj),
		    S('bc',  title='e', description='foo', project=prj),
		    S('bac', title='r', description='bar', project=prj),
		    S('c',   title='t', description='bar', project=prj),
		    S('a',   title='y', description='bar', project=prj),
		    S('A',   title='u', description='bar', project=prj)
		]
		prj.commit()
		self.project = prj

	def setUp(self):
		qshot._QGRID_ENTITY = True

	def test_map_entity_arg(self):
		shots = api._fnd('Shot', code='abc')
		assert isinstance(shots, api.ShotList)
		assert isinstance(shots[0], api.ShotEntity)

		shots = api._fnd('Shot', code='abc', map_entity=False)
		assert isinstance(shots, api.ShotList)
		assert isinstance(shots[0], dict)

	def test_gui_find(self):
		shots = api._gui_find('Shot', code='abc')
		assert isinstance(shots, api.ShotList)
		assert isinstance(shots[0], dict)

		# Deprecated, but allowing this in order to provide diff compatibility with dev branch
		##assert_raises(qshot.ArgumentError, api._gui_find,
		##              'Shot', code='abc', map_entity=True)

	def test_global_setting(self):
		assert qshot._QGRID_ENTITY is True
		qshot._QGRID_ENTITY = False

		shots = api._fnd('Shot', code='abc', map_entity=False)
		assert isinstance(shots[0], dict)

		shots = api._fnd('Shot', code='abc', map_entity=True)
		assert isinstance(shots[0], api.ShotEntity)

		qshot._QGRID_ENTITY = True
		shots = api._fnd('Shot', code='abc', map_entity=None)
		assert isinstance(shots[0], api.ShotEntity)


	def test_1_avoid_errors_when_wingdb_calls_len(self):
		shots = api._fnd('Shot', code='abc', map_entity=False)
		assert shots._raw is None
		assert len(shots)==1

	def test_1_lazy_execute(self):
		shots = api._fnd('Shot', code='abc', map_entity=False)
		assert shots._raw is None
		assert isinstance(shots[0], dict)

		shots = api._fnd('Shot', code='abc', map_entity=True)
		assert shots._raw is None
		assert isinstance(shots[0], api.ShotEntity)

def run():
	run_test(test_Api_MapEntity)

if __name__=='__main__':
	run()
