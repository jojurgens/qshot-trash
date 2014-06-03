import unittest
from qshot import Path
from qshot.lib.helpers import assert_raises, run_test

try:
	from naming import *
except:
	import sys
	sys.path.append('../')
	from naming import *
def test_Name_asset():
	a = Name('ollie/assetDev/ollie.ma')
	assert a == 'ollie'
	assert a.path == 'ollie/assetDev/ollie.ma'
	assert a.entity_type == 'Asset'

	b = Name('ward', 'Asset')
	assert b == 'ward'
	assert b.path == ''
	assert b.entity_type == 'Asset'

class Test_AssetNames(unittest.TestCase):

	def test_get_assetname__guess_from_path(self):
		# the following can be deduced just from the path
		a = Name('ollie/assetDev/ollie.ma')
		b = Name('frank/design/frank.psd')
		c = Name('milt/textures/face.tif')
		assert a, a.entity_type == ('ollie', 'Asset')
		assert b, b.entity_type == ('ollie', 'Asset')
		assert c, c.entity_type == ('ollie', 'Asset')

		assert_raises(ResolveError, Name, 'assets/ollie/whatever/ollie.ma')
		assert_raises(ResolveError, Name, 'assets/ollie/dev/ollie.ma')
		assert_raises(ResolveError, Name, 'assets/ollie/work/head.tif')


	def test_get_assetname__search_folders(self):
		# Create a folder structure on disk, then try to guess the asset name based
		# on the existence of a folder named assetDev, texture or design folder in
		# any of the path's parent folders.

		# 1: All attempts at getting asset name will
		# fail, because there is not assetDev, design or texture folder
		dirnames = ['ollie/whatever/ollie.ma',
	                'ollie/dev/ollie.ma',
	                'ollie/work/head.tif']
		with Path().tempdir() as tempdir:
			for test in dirnames:
				pth = Path(tempdir, test).mkfile()
				name = get_assetname(pth)
				assert name == '', "Expected nothing, got '%s'" % name

		# 2: Now add an assetDev, design, or texture folder as well
		for standarddir in ASSET_SUBDIRS:
			dirnames2 = dirnames[:]
			dirnames2.insert(0, 'ollie/%s' % standarddir)
			with Path().tempdir() as tempdir:
				for test in dirnames2:
					pth = Path(tempdir, test).mkfile()
					name = get_assetname(pth)
					assert name == 'ollie'
					print name, pth


class Test_SeqShotNames(unittest.TestCase):

	def test_is_seqshot_name(self):

		assert is_seqname('q001.0')
		assert not is_seqname('s001.0')
		assert not is_seqname('q001.0_s001.0')

		assert not is_shotname('q001.0')
		assert not is_shotname('s001.0')
		assert not is_shotname('q001.0_001.0')
		assert is_shotname('q001.0_s001.0')

		assert is_shot_shortname('s001.0')
		assert not is_shot_shortname('q001.0_s001.0')
		assert not is_shot_shortname('q001.0')
		assert not is_shot_shortname('s001')

	def test_pad(self):
		assert pad(1)    == '001.0'
		assert pad(10)   == '010.0'
		assert pad(101)  == '101.0'
		assert pad(1.5)  == '001.5'
		assert pad(1.55) == '001.55' # hmmm
		assert pad(10.5) == '010.5'
		assert pad(101.5)== '101.5'


		assert pad('1')    == '001.0'
		assert pad('1.1') == '001.1'
		assert pad('00001.1000') == '001.1'

		assert pad('shot01')   == '001.0'
		assert pad('shot01.5') == '001.5'




def te_st_shotname():
	run_test
	#a = SeqName(1)
	#assert SeqName(1.5) == 'q001.5'

	nm = Names()

	ANALPING = [
		nm.get_shot(1,2),
		nm.get_shot(1.1,2.2),
		nm.get_shot('q001.0_s001.0'),
		nm.get_shot({'code': 'q001.0_s001.0'})]

	# test_verify
	assert nm.verify_seq('q123.4')
	assert nm.verify_seq('q001.0')
	assert nm.verify_seq('q001') is False
	assert nm.verify_seq('q001.0_s001.0') is False
	assert nm.verify_seq('Q001.0') is False

	assert nm.verify_shot('q123.4_s567.8')
	assert nm.verify_shot('q001.0_s001.0')
	assert nm.verify_shot('q001_s001') is False
	assert nm.verify_shot('q001.0_ss001.0') is False
	assert nm.verify_shot('001.0_001.0') is False

	# test get_seq_shot
	getname_tests = [(1,'001.0'), (1,'010.0'), (100,'100.0'),
		             (1.0,'001.0'), (10.0,'010.0'), (100.0,'100.0'),
		             (1.5,'001.5'), (10.5,'010.5'), (100.5,'100.5'),
		             (1.55,'001.55'), (10.55,'010.55'), (100.55,'100.55')]

	# seq
	for num, expect in getname_tests:
		result = nm.get_seq(num)
		if result != 'q'+expect:
			message = "Passed %s - expected 'q%s', got 'q%s'" % (num, expect, result)

	#shot
	for num, expect in getname_tests:
		result = nm.get_shot('s', num)
		if result != 'q'+expect:
			message = "Passed %s - expected 'q%s', got 'q%s'" % (num, expect, result)


if __name__=='__main__':
	run_test(Test_AssetNames)
	run_test(Test_SeqShotNames)

##	test_get_assetname__search_folders()
##	test_Name_asset()
##	test_get_assetname__guess_from_path()
##	test_pad()
##	test_is_seqshot_name()
##	#test_shotname()




	import time
	tm = time.time()
	n = Name('q00%s'%2)
	for i in range(1,1000000):
		Name('q00%s'%i)
	print'1 000 000 names in', round(time.time()-tm, 5), 'seconds'
	1
##if __name__=='__main__':
##	assert verify_shot('q123.4_s567.8')
##	assert verify_shot('q001.0_s001.0')
##	assert verify_shot('q001_s001') is False
##	assert verify_shot('q001.0_ss001.0') is False
##	assert verify_shot('001.0_001.0') is False