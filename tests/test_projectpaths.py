"""
These are not full fledged tests yet, but we should still run them.
Most of these tests work against the production database, not a fake SqLite db,
so care should be taken not to change or add any data with these tests.
Several tests also require the Qvisten file server to be avilable
"""
import os, sys
import unittest
os.environ['RUNNING_UNITTEST'] = 'True'

sys.path.insert(0, os.path.dirname(__file__))
import _bootstrap
_bootstrap.unittesting_bootstrap(sqlite=False)
sys.path.pop(0)

import qshot.projectpaths.assetpath2 as asp2
import qshot.projectpaths.resolve_path_old as r1
import qshot.projectpaths.resolve_path2 as r2
import qshot.projectpaths.resolve_path_test as rtest
import qshot.projectpaths.shotpath_test as shot_test
from qshot.lib.qdebug.helpers import run_test

class test_AssetPath(unittest.TestCase):

	##def test_assetpath(self):
	##	import qshot.projectpaths.assetpath as asp
	##	asp._test_assetpath()
    ##
	##def test_assetpath_all_paths(self):
	##	import qshot.projectpaths.assetpath as asp
	##	asp._test_all_paths()
    ##
	##def test_assetpath_assetdir(self):
	##	import qshot.projectpaths.assetpath as asp
	##	asp._test_assetdir()

	# -------------------------------------------------------------------------
	def test_assetpath2_expand(self):
		asp2._test_expand()

	def test_assetpath2_relative_path(self):
		asp2._test_relative_path()

	def test_assetpath2_default_files(self):
		asp2._test_default_files()

	def test_assetpath2_default_files2(self):
		asp2._test_default_files2()

	def test_assetpath2_assetdir_from_entity(self):
		asp2._test_assetdir_from_entity()


class test_ResolvePath(unittest.TestCase):
	def test_project1(self):
		rtest.test_project(r1)
	def test_asset1(self):
		rtest.test_asset(r1)
	def test_footage1(self):
		rtest.test_footage(r1)
	def test_sequence1(self):
		rtest.test_sequence(r1)
	def test_shot1(self):
		rtest.test_shot(r1)
	def test_is_what1(self):
		rtest.test_is_what(r1)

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

class test_ShotPath(unittest.TestCase):

	def test_seqpath(self):
		shot_test.test_seqpath()
	def test_shotpath_outdir(self):
		shot_test.test_shotpath_outdir()
	def test_shotpath_imgfile(self):
		shot_test.test_shotpath_imgfile()
	def test_shotpath_imgpath(self):
		shot_test.test_shotpath_imgpath()
	def test_relative_path(self):
		shot_test.test_relative_path()
	def te_st_unc_path(self):
		shot_test.test_unc_path()
	def test_misc(self):
		shot_test.test_misc()

def run():
	run_test(test_AssetPath)
	run_test(test_ResolvePath)
	run_test(test_ShotPath)

if __name__=='__main__':
	unittest.main(verbosity=2)