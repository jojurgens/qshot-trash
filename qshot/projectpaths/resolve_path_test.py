from __future__ import print_function
import qshot.projectpaths.resolve_path_old as r1
import qshot.projectpaths.resolve_path2 as r2
from qshot.projectpaths.resolve_path_old import ResolvePathError
from qshot.lib.qdebug.helpers import assert_raises

PRINT = False

def _assert(func, *args):
	expect = args[-1]
	args = args[:1]
	result = func(*args)
	assert result == expect
	args_str = "', '".join(args)
	if PRINT:
		print("%s('%s') > '%s'" % (str(func).split(' ')[1], args_str, result))

def test_project(m):
	#_assert( m.split_project, 'N:/2020_knutsen2/footage',            ['N:/2020_knutsen2',       'footage']     )
	#_assert( m.split_project, 'N:/2020_knutsen2/footage/anim/',      ['N:/2020_knutsen2',       'footage/anim'])
	#_assert( m.split_project, 'C:/qvisten/solan2/footage/\\/', ['C:/qvisten/solan2','footage']     )

	if hasattr(m, 'chop_project'):
		_assert( m.chop_project, 'N:/2020_knutsen2/footage',            'footage'     )
		_assert( m.chop_project, 'N:/2020_knutsen2/footage/anim/',      'footage/anim')

	_assert(m.project, 'N:/2020_knutsen2/footage', '2020_knutsen2')

	assert_raises(ResolvePathError, m.project, 'N:')
	assert_raises(ResolvePathError, m.project, '2020_knutsen2/footage/q001.0')
	assert_raises(ResolvePathError, m.project, '\\qfile02\2020_knutsen2')

def test_is_what(m):
	assert m.is_asset('N:/2020_knutsen2/asset/char/fisk')
	assert m.is_asset('N:/2020_knutsen2/footage/anim/') is False

	assert m.is_shot('N:/2020_knutsen2/footage/q001.0/shot1')
	assert m.is_shot('N:/2020_knutsen2/asset/char/fisk') is False

	assert m.is_sequence(r'G:\solan3\footage\q025.5\shots\q025.5_s039.0') is False
	assert m.is_sequence(r'G:\solan3\footage\q025.5')
	assert m.is_sequence(r'G:\solan3\footage\q025.5\shots')
	assert m.is_sequence(r'G:\solan3\footage\q025.5\anim')
	assert m.is_sequence(r'G:\solan3\footage') is False


def test_asset(m):
	m.split_asset_root('N:\\2020_knutsen2/assets/char/fisk/')
	_assert( m.split_asset_root, 'N:/2020_knutsen2/asset/char/fisk/',   ['N:/2020_knutsen2/asset', 'char/fisk'])
	_assert( m.split_asset_root, 'N:\\2020_knutsen2/AssET/char/fisk/',  ['N:/2020_knutsen2/asset', 'char/fisk'])
	_assert( m.split_asset_root, 'N:\\2020_knutsen2/assets/char/fisk/', ['N:/2020_knutsen2/assets', 'char/fisk'])

	# resolve asset_type
	assert m.asset_type('N:/2020_knutsen2/asset/char/fisk/')               == 'char'

	# get asset name
	assert m.asset('N:/2020_knutsen2/asset/char/fisk/')                          == 'fisk'
	#assert m.asset('P:\\/2020_knutsen2"@#*@/asset/char/fisk\\skksjdkjs')         == 'fisk'
	assert m.asset('N:/2020_knutsen2/asset/char/fisk/model/FISK_model.mb')       == 'fisk'
	assert m.asset('N:/2020_knutsen2/asset/char/FISK/model/fisk_model.mb')       == 'FISK'
	assert m.resolve_path('asset',
	                    'N:/2020_knutsen2/asset/char/FISK/model/fisk_model.mb')== 'FISK'

	assert_raises(ResolvePathError, m.asset, 'N:/2020_knutsen2/asset')
	assert_raises(ResolvePathError, m.asset, 'N:/2020_knutsen2/asset/char')
	assert_raises(ResolvePathError, m.asset, 'N:/2020_knutsen2/footage')

	assert_raises(ResolvePathError, m.asset_type, 'N:/2020_knutsen2/asset')
	assert_raises(ResolvePathError, m.asset_type, 'N:/2020_knutsen2/footage')

def test_footage(m):
	if hasattr(m, 'split_footage'):
		_assert( m.split_footage, 'N:/2020_knutsen2/fOOtage/q001.0',       ['N:/2020_knutsen2/fOOtage', 'q001.0'])
		_assert( m.split_footage, 'N:/2020_knutsen2/footage/q001.0/shot1', ['N:/2020_knutsen2/footage', 'q001.0/shot1'])
	else:
		_assert( m.split_sequence_root, 'N:/2020_knutsen2/fOOtage/q001.0',       [None, None])
		_assert( m.split_sequence_root, 'N:/2020_knutsen2/footage/q001.0',       ['N:/2020_knutsen2/footage', 'q001.0'])
		_assert( m.split_sequence_root, 'N:/2020_knutsen2/footage/q001.0/shot1', ['N:/2020_knutsen2/footage', 'q001.0/shot1'])

def test_sequence(m):
	_assert( m.split_sequence, 'N:/2020_knutsen2/footage/q001.0',
	               ['N:/2020_knutsen2/footage/q001.0', ''])
	_assert( m.split_sequence, 'N:/2020_knutsen2/footage/q001.0/q001.0/stuff',
	               ['N:/2020_knutsen2/footage/q001.0', 'q001.0/stuff'])

	# get sequence name
	assert m.sequence('N:/2020_knutsen2/footage/q001.0')                       == 'q001.0'
	assert m.sequence('N:/2020_knutsen2/footage/q001.0/shots')                 == 'q001.0'
	assert m.resolve_path('sequence', 'N:/2020_knutsen2/footage/q001.0/shots') == 'q001.0'

	if 'resolve_path2' in str(m):
		assert m.sequence('N:/2020_knutsen2/footage') == None
		assert_raises(ResolvePathError, m.sequence, 'N:/2020_knutsen2/footage/myFilthySequence')
		assert m.sequence('N:/2020_knutsen2/asset/char/bobbyBang') == None
	else:
		assert_raises(ResolvePathError, m.sequence, 'N:/2020_knutsen2/footage')
		assert_raises(ResolvePathError, m.sequence, 'N:/2020_knutsen2/footage/myFilthySequence')
		assert_raises(ResolvePathError, m.sequence, 'N:/2020_knutsen2/asset/char/bobbyBang')

def test_shot(m):
	assert m.shot('N:/prj/footage/q001/s001')          == 's001'
	assert m.shot('N:/prj/footage/q001/shots/s001')    == 's001'

	assert_raises(ResolvePathError, m.shot, 'N:/2020_knutsen2/footage/q001.0')
	assert_raises(ResolvePathError, m.shot, 'N:/2020_knutsen2/footage/q001.0/shots')
	assert_raises(ResolvePathError, m.shot, 'N:/2020_knutsen2/footage/q001.0/shots/myFilthyShot')
	assert_raises(ResolvePathError, m.shot, 'N:/2020_knutsen2/footage/q001.0/myFilthyShot')
	assert_raises(ResolvePathError, m.shot, 'N:/2020_knutsen2/asset/char/bobbyBang')



def test_resolve2_projectname():
	# how the hell to do this without db or folder lookup for none-standard paths
	assert r2._r2_project('R:/2020_knutsen2/asset/char/bob/model/dev/bob_model.ma')\
	       == '2020_knutsen2'
	assert r2._r2_project('S:/pipeline/test_projects/qshot_test_project/asset/char/bob/model/dev/bob_model.ma') \
	       == 'qshot_test_project'
	try:
		assert r2._r2_project('//qfile02/feature/adventures_of_bobby_bang/workspace.mel') \
			   == 'sdlsjkdjksjdksjkdjksjd'
	except r2.ResolveError as err:
		assert str(err) == 'Windows drive letter paths only'

def test_resolve2_assetname():
	assert r2.asset('N:/2020_knutsen2/asset/char/bobby/') == 'bobby'

def test_resolve2_asset_step():
	assert r2.asset_step('N:/2020_knutsen2/asset/char/bobby/model') == 'model'

def test_resolve2_split_sequence_root():
	assert r2.split_sequence_root('N:/sabeltann/footage/q001.0') \
	       == ['N:/sabeltann/footage', 'q001.0']
	assert r2.split_sequence_root(r'\\server\feature\sabeltann\footage\q001.0') \
	       == ['//server/feature/sabeltann/footage', 'q001.0']

def test_resolve2_split_sequence():
	assert r2.split_sequence('N:/sabeltann/footage/q001.0') \
	       == ['N:/sabeltann/footage/q001.0', '']

	assert r2.split_sequence('N:/sabeltann/footage/q001.0/anim') \
	       == ['N:/sabeltann/footage/q001.0', 'anim']

	assert r2.split_sequence('N:/sabeltann/footage/q001.0/anim') \
	       == ['N:/sabeltann/footage/q001.0', 'anim']

	assert r2.split_sequence(r'\\server\feature\sabeltann\footage\q001.0//shots//render') \
	       == ['//server/feature/sabeltann/footage/q001.0', 'shots/render']

	# output dir
	assert r2.split_sequence(r'N:\sabeltann\output\render\q005.0\shots\q005.0_s001.0') \
	       == ['N:/sabeltann/output/render/q005.0', 'shots/q005.0_s001.0']

def test_resolve2_shotname():
	assert r2.shot('N:/prj/footage/q001/s001') == 's001'
	#assert shotname('N:/prj/footage/q001/s001') == 's001'
	assert r2._resolve_shot('N:/prj/footage/q001/s001') == 's001'

	assert r2.shot('N:/prj/footage/q001/shots/s001') == 's001'
	#assert shotname('N:/prj/footage/q001/s001') == 's001'
	assert r2._resolve_shot('N:/prj/footage/q001/shots/s001') == 's001'

	assert r2.shot(r'\\server\feature\sabeltann\footage\q001.0//shots/q001.0_s001.0') == 'q001.0_s001.0'
	assert r2._resolve_shot(r'\\server\feature\sabeltann\footage\q001.0//shots/q001.0_s001.0') == 'q001.0_s001.0'

import unittest
class ResolvePathTest(unittest.TestCase):
	def test_project_r1(self)                  : test_project(r1)
	def test_asset_r1(self)                    : test_asset(r1)
	def test_footage_r1(self)                  : test_footage(r1)
	def test_sequence_r1(self)                 : test_sequence(r1)
	def test_shot_r1(self)                     : test_shot(r1)
	def test_is_what_r1(self)                  : test_is_what(r1)
	def test_project_r2(self)                  : test_project(r2)
	def test_asset_r2(self)                    : test_asset(r2)
	def test_footage_r2(self)                  : test_footage(r2)
	def test_sequence_r2(self)                 : test_sequence(r2)
	def test_shot_r2(self)                     : test_shot(r2)
	def test_is_what_r2(self)                  : test_is_what(r2)
	def test_resolve2_projectname(self)        : test_resolve2_projectname()
	def test_resolve2_assetname(self)          : test_resolve2_assetname()
	def test_resolve2_asset_step(self)         : test_resolve2_asset_step()
	def test_resolve2_split_sequence_root(self): test_resolve2_split_sequence_root()
	def test_resolve2_split_sequence(self)     : test_resolve2_split_sequence()
	def test_resolve2_shotname(self)	       : test_resolve2_shotname()

if __name__=='__main__':
	test_project(r1)
	test_asset(r1)
	test_footage(r1)
	test_sequence(r1)
	test_shot(r1)
	test_is_what(r1)

	test_project(r2)
	test_asset(r2)
	test_footage(r2)
	test_sequence(r2)
	test_shot(r2)
	test_is_what(r2)

	test_resolve2_projectname()
	test_resolve2_assetname()
	test_resolve2_asset_step()
	test_resolve2_split_sequence_root()
	test_resolve2_split_sequence()
	test_resolve2_shotname()


### get shot name
##assert shot('N:/prj/footage/q001/s001')                                            == 's001'
##assert shot('N:/prj/footage/q001/shots/s001')                                      == 's001'
##assert shot('N:/prj/footage/q001/shots/q001.0_s001.0')                             == 'q001.0_s001.0'
##assert shot('N:/prj/footage/q001/shots/q001.0_s001.0b')                            == 'q001.0_s001.0b'
##assert shot('N:/prj/footage/q001/shots/q001.0_s0001.0')



##if __name__=='__main__':
##	print chop_project('s:/folder/something/test_projects/qshot_test_project/asset/char/bob/',
##	                   r'S:\folder\something\test_projects/qshot_test_project')
##	print chop_project('asset/char/bob/model/dev/bob_model.ma',
##	                   u'S:/pipeline/test_projects/qshot_test_project')
##
##	assert_raises(ResolveError, project, 'N:')
##	assert_raises(ResolveError, project, '2020_knutsen2/footage/q001.0')
##	assert_raises(ResolveError, project, '\\qfile02\2020_knutsen2')
##	assert_raises(ResolveError, asset_type, 'N:/2020_knutsen2/asset')
##	assert_raises(ResolveError, asset_type, 'N:/2020_knutsen2/footage')
##	assert_raises(ResolveError, asset, 'N:/2020_knutsen2/asset')
##	assert_raises(ResolveError, asset, 'N:/2020_knutsen2/asset/char')
##	assert_raises(ResolveError, asset, 'N:/2020_knutsen2/footage')
##	assert_raises(ResolveError, sequence, 'N:/2020_knutsen2/footage')
##	assert_raises(ResolveError, sequence, 'N:/2020_knutsen2/footage/myFilthySequence')
##	assert_raises(ResolveError, sequence, 'N:/2020_knutsen2/asset/char/bobbyBang')
##	assert_raises(ResolveError, shot, 'N:/2020_knutsen2/footage/q001.0/shots')
##	assert_raises(ResolveError, shot, 'N:/2020_knutsen2/footage/q001.0/shots/myFilthyShot')
##	assert_raises(ResolveError, shot, 'N:/2020_knutsen2/footage/q001.0/myFilthyShot')
##	assert_raises(ResolveError, shot, 'N:/2020_knutsen2/asset/char/bobbyBang')
##	assert_raises(ResolveError, shot, 'N:/2020_knutsen2/footage/q001.0')
##	assert_raises(ResolveError, shot, 'N:/2020_knutsen2/footage/q001.0/shots')
##	assert_raises(ResolveError, shot, 'N:/2020_knutsen2/footage/q001.0/shots/myFilthyShot')
##	assert_raises(ResolveError, shot, 'N:/2020_knutsen2/footage/q001.0/myFilthyShot')
##	assert_raises(ResolveError, shot, 'N:/2020_knutsen2/asset/char/bobbyBang')