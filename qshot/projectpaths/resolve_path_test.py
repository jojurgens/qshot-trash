import resolve_path as r1
from resolve_path import ResolvePathError
import qshot.projectpaths.resolve_path2 as r2
from qshot.lib.helpers import assert_raises


def _assert_print(func, *args):
	expect = args[-1]
	args = args[:1]
	result = func(*args)
	assert result == expect
	args_str = "', '".join(args)
	print "%s('%s') > '%s'" % (str(func).split(' ')[1], args_str, result)

def _test_project(m):
	_assert_print( m.split_project, 'N:/knutsen/footage',            ['N:/knutsen',       'footage']     )
	_assert_print( m.split_project, 'N:/knutsen/footage/anim/',      ['N:/knutsen',       'footage/anim'])
	_assert_print( m.split_project, 'C:/qvisten/solan2/footage/\\/', ['C:/qvisten/solan2','footage']     )

	_assert_print( m.chop_project, 'N:/knutsen/footage',            'footage'     )
	_assert_print( m.chop_project, 'N:/knutsen/footage/anim/',      'footage/anim')
	_assert_print( m.chop_project, 'C:/qvisten/solan2/footage///',  'footage'     )

	_assert_print(m.project, 'N:/knutsen/footage', 'knutsen')
	_assert_print(m.project, 'C:/qvisten/solan2/footage', 'solan2')

	assert_raises(ResolvePathError, m.project, 'N:')
	assert_raises(ResolvePathError, m.project, 'knutsen/footage/q001.0')
	assert_raises(ResolvePathError, m.project, '\\qfile01\feature\knutsen')

def _test_is_what(m):
	assert m.is_asset('N:/knutsen/asset/char/fisk')
	assert m.is_asset('N:/knutsen/footage/anim/') is False

	assert m.is_shot('N:/knutsen/footage/q001.0/shot1')
	assert m.is_shot('N:/knutsen/asset/char/fisk') is False

	assert m.is_sequence(r'G:\solan3\footage\q025.5\shots\q025.5_s039.0') is False
	assert m.is_sequence(r'G:\solan3\footage\q025.5')
	assert m.is_sequence(r'G:\solan3\footage\q025.5\shots')
	assert m.is_sequence(r'G:\solan3\footage\q025.5\anim')
	assert m.is_sequence(r'G:\solan3\footage') is False


def _test_asset(m):
	m.split_asset_root('N:\\knutsen/assets/char/fisk/')
	_assert_print( m.split_asset_root, 'N:/knutsen/asset/char/fisk/',   ['N:/knutsen/asset', 'char/fisk'])
	_assert_print( m.split_asset_root, 'N:\\knutsen/AssET/char/fisk/',  ['N:/knutsen/asset', 'char/fisk'])
	_assert_print( m.split_asset_root, 'N:\\knutsen/assets/char/fisk/', ['N:/knutsen/assets', 'char/fisk'])

	# resolve asset_type
	assert m.asset_type('N:/knutsen/asset/char/fisk/')               == 'char'
	assert m.asset_type('C:\\qvisten/////solan2/asset/char//fisk\\') == 'char'
	assert m.resolve_path('asset_type',
	                    'C:\\qvisten/////solan2/asset/char//fisk\\') == 'char'

	# get asset name
	assert m.asset('N:/knutsen/asset/char/fisk/')                          == 'fisk'
	assert m.asset('P:\\/knutsen"@#*@/asset/char/fisk\\skksjdkjs')         == 'fisk'
	assert m.asset('N:/knutsen/asset/char/fisk/model/FISK_model.mb')       == 'fisk'
	assert m.asset('N:/knutsen/asset/char/FISK/model/fisk_model.mb')       == 'FISK'
	assert m.resolve_path('asset',
	                    'N:/knutsen/asset/char/FISK/model/fisk_model.mb')== 'FISK'

	assert_raises(ResolvePathError, m.asset, 'N:/knutsen/asset')
	assert_raises(ResolvePathError, m.asset, 'N:/knutsen/asset/char')
	assert_raises(ResolvePathError, m.asset, 'N:/knutsen/footage')

	assert_raises(ResolvePathError, m.asset_type, 'N:/knutsen/asset')
	assert_raises(ResolvePathError, m.asset_type, 'N:/knutsen/footage')

def _test_footage(m):
	_assert_print( m.split_footage, 'N:/knutsen/fOOtage/q001.0',       ['N:/knutsen/fOOtage', 'q001.0'])
	_assert_print( m.split_footage, 'N:/knutsen/footage/q001.0/shot1', ['N:/knutsen/footage', 'q001.0/shot1'])

def _test_sequence(m):
	_assert_print( m.split_sequence, 'N:/knutsen/footage/q001.0',
	               ['N:/knutsen/footage/q001.0', ''])
	_assert_print( m.split_sequence, 'N:/knutsen/footage/q001.0/q001.0/stuff',
	               ['N:/knutsen/footage/q001.0', 'q001.0/stuff'])

	# get sequence name
	assert m.sequence('N:/knutsen/footage/q001.0')                       == 'q001.0'
	assert m.sequence('N:/knutsen/footage/q001.0/shots')                 == 'q001.0'
	assert m.resolve_path('sequence', 'N:/knutsen/footage/q001.0/shots') == 'q001.0'

	assert_raises(ResolvePathError, m.sequence, 'N:/knutsen/footage')
	assert_raises(ResolvePathError, m.sequence, 'N:/knutsen/footage/myFilthySequence')
	assert_raises(ResolvePathError, m.sequence, 'N:/knutsen/asset/char/bobbyBang')

def _test_shot(m):
	assert m.shot('N:/prj/footage/q001/s001')          == 's001'
	assert m.shot('N:/prj/footage/q001/shots/s001')    == 's001'

	assert_raises(ResolvePathError, m.shot, 'N:/knutsen/footage/q001.0')
	assert_raises(ResolvePathError, m.shot, 'N:/knutsen/footage/q001.0/shots')
	assert_raises(ResolvePathError, m.shot, 'N:/knutsen/footage/q001.0/shots/myFilthyShot')
	assert_raises(ResolvePathError, m.shot, 'N:/knutsen/footage/q001.0/myFilthyShot')
	assert_raises(ResolvePathError, m.shot, 'N:/knutsen/asset/char/bobbyBang')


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
##	assert_raises(ResolveError, project, 'knutsen/footage/q001.0')
##	assert_raises(ResolveError, project, '\\qfile01\feature\knutsen')
##	assert_raises(ResolveError, asset_type, 'N:/knutsen/asset')
##	assert_raises(ResolveError, asset_type, 'N:/knutsen/footage')
##	assert_raises(ResolveError, asset, 'N:/knutsen/asset')
##	assert_raises(ResolveError, asset, 'N:/knutsen/asset/char')
##	assert_raises(ResolveError, asset, 'N:/knutsen/footage')
##	assert_raises(ResolveError, sequence, 'N:/knutsen/footage')
##	assert_raises(ResolveError, sequence, 'N:/knutsen/footage/myFilthySequence')
##	assert_raises(ResolveError, sequence, 'N:/knutsen/asset/char/bobbyBang')
##	assert_raises(ResolveError, shot, 'N:/knutsen/footage/q001.0/shots')
##	assert_raises(ResolveError, shot, 'N:/knutsen/footage/q001.0/shots/myFilthyShot')
##	assert_raises(ResolveError, shot, 'N:/knutsen/footage/q001.0/myFilthyShot')
##	assert_raises(ResolveError, shot, 'N:/knutsen/asset/char/bobbyBang')
##	assert_raises(ResolveError, shot, 'N:/knutsen/footage/q001.0')
##	assert_raises(ResolveError, shot, 'N:/knutsen/footage/q001.0/shots')
##	assert_raises(ResolveError, shot, 'N:/knutsen/footage/q001.0/shots/myFilthyShot')
##	assert_raises(ResolveError, shot, 'N:/knutsen/footage/q001.0/myFilthyShot')
##	assert_raises(ResolveError, shot, 'N:/knutsen/asset/char/bobbyBang')

if __name__=='__main__':
	_test_project(r1)
	_test_asset(r1)
	_test_footage(r1)
	_test_sequence(r1)
	_test_shot(r1)
	_test_is_what(r1)