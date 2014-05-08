import unittest
from qshot import Path
#from qbrain.files._unipath  import *
#from qbrain.files._unipath.test import *
#import qbrain.files._unipath.test as tst
import unittest
import posixpath, ntpath

##def eq_(first, second):
####	if isinstance(first, basestring):
####		first = Path(first)
####	if isinstance(second, basestring):
####		second = Path(second)
##	assert first == second


class TestAbstractPath(unittest.TestCase):
	def test_repr(self):
		eq_(repr(Path("la_la_la")), "Path(u'la_la_la')") #jj
		eq_(repr(NTPath("la_la_la")), "NTPath(u'la_la_la')") #jj

class TestCalculatingPaths(unittest.TestCase):
##	def __init__(self):
##		self.setUp()

	def test_resolve(self):
		if not hasattr(self, 'write_link'):
			return
		else:
			tst.TestCalculatingPaths.test_resolve(self)

class TestListingDirectories(unittest.TestCase):
	def test_listdir_all(self):
		return





#class test_abstractpath(unittest.TestCase):
def test_abstractpath():
	t = TestAbstractPath()
	# test_repr
	#t.test_child()
	#t.test_components()
	t.test_properties()
	t.test_properties2()
	t.test_repr()
	#t.test_split_root()
	#t.test_split_root_vs_isabsolute()

	TestPathConstructor().test_posix()
	TestPathConstructor().test_nt()

	TestNorm().test_posix
	TestNorm().test_nt
	TestStringMethods().test_add()

	t = TestCalculatingPaths()
	t.setUp()
	t.test_inheritance()
	t.test_cwd()
	t.test_chdir_absolute_relative()
	t.test_chef()
	#t.test_absolute()
	#t.test_relative()
	t.test_resolve()
	t.tearDown()

##	t = TestRelPathTo()
##	t.setUp()
##	t.test1()
##	t.test2()
##	t.test3()
##	t.tearDown()

	t = TestStatAttributes()
	t.setUp()
	#t.set_times()
	#t.test_chmod()
	#t.test_exists()
	#t.test_isdir()
##	t.test_isfile()
##	t.test_islink()
##	t.test_ismount()
##	t.test_lexists()
	t.test_same_file()
	t.test_size()
	t.test_stat()
	t.test_statvfs()
	t.test_times()
	t.tearDown()

	t = TestCreateRenameRemove()
	t.setUp()
	t.test_mkdir_and_rmdir()
	t.test_mkdir_and_rmdir_with_parents()
	t.test_remove()
	#t.test_rename()
	t.test_rename_with_parents()
	t.tearDown()

	t = TestHighLevel()
	t.setUp()
	t.test_copy()
	t.test_copy_tree()
	t.test_move()
	#t.test_needs_update()
	t.test_read_file()
	t.tearDown()

	print 'done'


##	t = TestListingDirectories()
##	t.setUp()
##	t.test_listdir()
##	t.test_listdir_all()
##	t.test_listdir_arg_errors()
##	t.test_listdir_dead_links()
##	t.test_listdir_dirs()
##	t.test_listdir_dirs_no_links()
##	t.test_listdir_files()
##	t.test_listdir_files_no_links()
##	t.test_listdir_links()
##	t.test_listdir_names_only()
##	t.test_listdir_pattern()
##	t.test_listdir_pattern_names_only()
##	t.test_walk()
##	t.test_walk_bottom_up()
##	t.test_walk_dirs()
##	t.test_walk_files()
##	t.test_walk_links()
##	t.tearDown()






if __name__=='__main__':
	test_abstractpath()