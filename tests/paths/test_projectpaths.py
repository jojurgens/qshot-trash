"""
These are not full fledged tests yet, but we should still run them.
Most of these tests work against the production database, not a fake SqLite db,
so care should be taken not to change or add any data with these tests.
Several tests also require the Qvisten file server to be avilable
"""
import os, sys
import unittest

os.environ['RUNNING_UNITTEST'] = 'True'
os.environ['MYSQL_UNITTEST'] = 'True'

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import _bootstrap # type: ignore
_bootstrap.unittesting_bootstrap(testdb=True)
sys.path.pop(0)

import qshot.filesys.projectpaths.resolve_path2 as r2
import qshot.filesys.projectpaths.resolve_path_test as rtest
from qshot.lib.qdebug.helpers import run_test


class test_ResolvePath(unittest.TestCase):
	def test_project2(self):
		rtest.test_project(r2)
	def test_asset2(self):
		rtest.test_asset(r2)
	def test_footage2(self):
		rtest.test_footage(r2)
	def test_sequence2(self):
		rtest.test_sequence(r2)
	def test_shot2(self):
		rtest.test_shot(r2)
	def test_is_what2(self):
		rtest.test_is_what(r2)

	def test_resolve2_projectname(self):
		rtest.test_resolve2_projectname()
	def test_resolve2_assetname(self):
		rtest.test_resolve2_assetname()
	def test_resolve2_asset_step(self):
		rtest.test_resolve2_asset_step()
	def test_resolve2_split_sequence_root(self):
		rtest.test_resolve2_split_sequence_root()
	def test_resolve2_split_sequence(self):
		rtest.test_resolve2_split_sequence()
	def test_resolve2_shotname(self):
		rtest.test_resolve2_shotname()

if __name__=='__main__':
	unittest.main(verbosity=2)