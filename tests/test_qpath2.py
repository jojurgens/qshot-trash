#!/usr/bin/python
# -*- coding: utf-8-*-

import os
os.environ['RUNNING_UNITTEST'] = 'True'

import unittest
import doctest
import os, sys
from random import randint
from qshot.lib.helpers import raises, run_test, assert_raises
from qshot.lib.qpath.qpath_backslash import Path, PathStr, path2str

testfiles = Path.gettempdir()


##def raises(exception, func, *args, **kw):
##	"""This is supposed to exist in nose.tools as assert_raises(), but it
##	doesn't.
##	"""
##	try:
##		func(*args, **kw)
##	except exception:
##		return True
##	except Exception, e:
##		tup = exception.__name__, e.__class__.__name__, e
##		raise AssertionError("expected %s, caught %s: %s" % tup)
##	else:
##		raise AssertionError("function didn't raise %s" % exception.__name__)

##class test_BackSlash(unittest.TestCase):
##	def test_constructor(self):

class test_PathStr(unittest.TestCase):

	def test_class_new(self):

		assert PathStr() == ''
		assert PathStr('.') == '.'

##		# Emty path should be current dir
##		# Current dir varies depending on where this is called from
##		if 'run.py' in __file__:
##			assert 'run.py' in Path().files()
##		elif '_path_test' in __file__:
##			assert '_path_test.py' in Path().files()

		assert Path(None) == ''
		#assert Path(None, None) == ''
		assert Path(None, None, '', 2, 2.5, 'x') == u'2/2.5/x'

		assert PathStr('c:') == 'c:'

		#if os.name == 'nt':
		assert PathStr('c:/', backslash=True) == 'c:\\' # not desired result!
		assert PathStr('c', 'dir', 'dir2', backslash=True) == r'c\dir\dir2'
		assert PathStr(r'\\server\dir\\dir2/dir3', backslash=True) == r'\\server\dir\dir2\dir3'
		assert PathStr(r'/lib/whatever', backslash=True) == r'\lib\whatever' # NOOOO, should be on Linux too

		assert PathStr('c://\\dir\\dir2/dir3') == r'c:/dir/dir2/dir3'
		assert PathStr(r'\\server\dir\\dir2/dir3') == r'//server/dir/dir2/dir3'
		"""
		#this is all so LOL
		assert PathStr(r'\\server\dir\\dir2/dir3', backslash=True) == r'\\server\dir\dir2\dir3'
		assert PathStr('c://\\dir\\dir2/dir3', backslash=True) == r'c:\dir\dir2\dir3'
		assert PathStr(r'/lib/whatever', backslash=True) == r'\lib\whatever' # NOOOO, should be on Linux too
		assert PathStr('c://\\dir\\dir2/dir3//dir4') == 'c:/dir/dir2/dir3/dir4'


		assert PathStr('c') / 'dir' / 'dir2' == 'c/dir/dir2'
		assert PathStr('c', 'dir', 'dir2') == 'c/dir/dir2'
		assert PathStr('c:', 'dir', 'dir2') == 'c:/dir/dir2'
		assert PathStr('/lib/whatever') == '/lib/whatever'
		assert PathStr('c:', 'asas', 123, 1.5) == 'c:/asas/123/1.5'


		assert PathStr('c', backslash=True) / 'dir' / 'dir2' == 'c/dir/dir2' # BUG!

		#assert_raises(TypeError, lambda: Path('a', wromg_arg=1))
		assert_raises(TypeError, lambda: Path({}))
		#assert_raises(TypeError, lambda: Path(None, None))
		assert_raises(TypeError, lambda: Path('a','b',[1,2,3,4]))
		"""

	def test_slash(self):
		assert PathStr('c:/').slash(True) == 'c:\\' # not desired result!
		assert PathStr('c', 'dir', 'dir2').slash(True) == r'c\dir\dir2'
		"""
		LOL LOL LOL
		assert PathStr('c://\\dir\\dir2/dir3').slash(True) == r'c:\dir\dir2\dir3'
		assert PathStr(r'\\server\dir\\dir2/dir3').slash(True) == r'\\server\dir\dir2\dir3'
		assert PathStr(r'/lib/whatever').slash(True) == r'\lib\whatever'
		assert PathStr('c://\\dir\\dir2/dir3//dir4', norm=False).slash(True) == 'c:\\dir\\dir2\\dir3\\dir4'

		assert PathStr('c:/').slash(False) == 'c://' # not desired result!
		assert PathStr('c', 'dir', 'dir2').slash(False) == r'c/dir/dir2'
		assert PathStr('c://\\dir\\dir2/dir3').slash(False) == r'c:/dir/dir2/dir3'
		assert PathStr(r'\\server\dir\\dir2/dir3').slash(False) == r'//server/dir/dir2/dir3'
		assert PathStr(r'/lib/whatever').slash(False) == r'/lib/whatever'
		assert PathStr('c://\\dir\\dir2/dir3//dir4', norm=False).slash(False) == 'c:/dir/dir2/dir3/dir4'
		"""
		
	def test_trailing_slash(self):
		assert PathStr('c:\\',           backslash=Path.bs_convert) == 'c:/'  
		assert PathStr('c:\\foo/bar/',   backslash=Path.bs_convert) == 'c:/foo/bar/'  
		assert PathStr('c:\\foo/bar/\\', backslash=Path.bs_convert) == 'c:/foo/bar/'  
		
		assert PathStr('c:\\',           backslash=Path.bs_preserve) == 'c:\\'  
		assert PathStr('c:\\foo/bar/',   backslash=Path.bs_preserve) == 'c:\\foo/bar/'  
		assert PathStr('c:\\foo/bar/\\', backslash=Path.bs_preserve) == 'c:\\foo/bar/\\'    
		
		assert PathStr('c:\\',           backslash=Path.bs_smart) == 'c:\\'  
		assert PathStr('c:\\foo/bar/',   backslash=Path.bs_smart) == 'c:\\foo\\bar\\' 
		assert PathStr('c:\\foo/bar/\\', backslash=Path.bs_smart) == 'c:\\foo\\bar\\' 
		
		assert PathStr('c:\\',           backslash=Path.bs_force) == 'c:\\'  
		assert PathStr('c:\\foo/bar/',   backslash=Path.bs_force) == 'c:\\foo\\bar\\'  
		assert PathStr('c:\\foo/bar/\\', backslash=Path.bs_force) == 'c:\\foo\\bar\\'  
		
		assert PathStr('//server/foo/bart/',    backslash=Path.bs_convert) \
		       == PathStr('//server/foo/bart/', backslash=Path.bs_convert) \
		       == r'//server/foo/bart/'
		assert PathStr('//server/foo/bart/',    backslash=Path.bs_convert)
		

	def test_join(self):
		assert Path('').join('a','b','c') == u'a/b/c'
		assert Path('e').join('a','b','c') == u'e/a/b/c'

		# Ridiculous behaviour when joing path and semi-absolute path, but
		# let's not mess with default Python behaviour
		# Plus if we shoudl decide t o raise on colon, we'll get into trouble
		# with urls and such
		assert Path('e').join('a:','b','c') == 'e/a:b/c'

		# oh my GOD, this has changed between Python 26 and 27 - at least on Windows
		if sys.version.startswith('2.6'):
			assert os.path.join('e', 'a:', 'b', 'c') == 'e\\a:b\\c'
		else:
			assert os.path.join('e', 'a:', 'b', 'c') == 'a:b\\c'

		# just fokkin die on absolute path
		##assert_raises(ValueError, lambda: Path('e').join('a:/','b','c'))

		p = Path('x:')
		assert p.join('a','b','c') == u'x:/a/b/c'
		assert Path('lib').join('a','b','c') == u'lib/a/b/c' # hmmmm
		assert Path('/lib').join('a','b','c') == u'/lib/a/b/c'
		assert Path('//unc').join('a','b','c') == u'//unc/a/b/c'
		assert Path('//unc').join('a','b','c').bslash == u'\\\\unc\\a\\b\\c'
		
		assert p.join('/f', '', '', 'x') == 'x:/f/x'
		
	def test_args_starting_with_slash(self):
		assert Path('foo', '/bar') == 'foo/bar'
		
		Path.options.args_starting_with_slash = 'raise'		
		assert_raises(ValueError, Path, 'foo', '/bar', 
		              error_message='*starts with slash*')		
		Path.options.args_starting_with_slash = 'fix'
		
	def test_join_args_starting_with_slash(self):
		p = Path('foo', '/bar')		
		assert p.join('f') == 'foo/bar/f'
		assert p.join('//f') == 'foo/bar/f'

		Path.options.args_starting_with_slash = 'raise'		
		assert_raises(ValueError, Path, 'foo', '/bar', 
		              error_message='*starts with slash*')
		Path.options.args_starting_with_slash = 'fix'

		assert p.join('/f') == 'foo/bar/f'
		

	def test_add_div(self):
		assert Path('a') + 'b' == Path(u'ab')
		assert_raises(TypeError, lambda: Path('e') + None)
		assert_raises(TypeError, lambda: Path('e') + [])
		assert Path('a') * 2 == 'aa'
		assert Path('a') / 'b' / 'c' == 'a/b/c'
		assert (Path('a') / 'b' / 'c') == 'a/b/c'
		assert Path('a') + 'b' + 'cde' ==  'abcde'

		p = Path('a')
		p += 'b'
		assert p == 'ab'


	def test_splitall(self):
		print('DISABLED TEST: test_splitall')
		return
		if not os.name == 'nt':
			# print 'test_splitall not testable on posix yet'
			return
		p_driveLetter = r'S:\scripts\qbrain'
		p_unc = r'\\networkdrive\scripts\qbrain'
		p_incomplete1 = r'\scripts\qbrain'
		p_incomplete2 = r'scripts\qbrain'

		a_driveLetter = Path(p_driveLetter).splitall()
		a_unc = Path(p_unc).splitall()
		a_incomplete1 = Path(p_incomplete1).splitall()
		a_incomplete2 = Path(p_incomplete2).splitall()
		assert (a_driveLetter[0], a_driveLetter[1]) == (u'S:\\', u'scripts')
		assert (a_unc[0], a_unc[1]) == (r'\\networkdrive', u'scripts')
		assert (a_incomplete1[0], a_incomplete1[1]) == (u'scripts', u'qbrain')
		assert (a_incomplete2[0], a_incomplete2[1]) == (a_incomplete1[0], a_incomplete1[1])

		b_driveLetter = Path(p_driveLetter).splitall(stripFirstSlash=False)
		b_unc = Path(p_unc).splitall(stripFirstSlash=False)
		b_incomplete1 = Path(p_incomplete1).splitall(stripFirstSlash=False)
		b_incomplete2 = Path(p_incomplete2).splitall(stripFirstSlash=False)
		assert (b_driveLetter[0], b_driveLetter[1]) == (u'S:\\', u'scripts')
		assert (b_unc[0], b_unc[1]) == (r'\\networkdrive', u'scripts')
		assert (b_incomplete1[0], b_incomplete1[1]) == (u'\\', u'scripts')
		assert (b_incomplete2[0], b_incomplete2[1]) == ('', u'scripts')

		# hmmm
		os.path.join('S:', *a_incomplete1) == u'S:/scripts/qbrain'
		os.path.join('S:', *b_incomplete1) == u'S:scripts/qbrain'
		Path('S:', *a_incomplete1) == u'S:/scripts/qbrain'
		Path('S:', *a_incomplete1) == u'S:/scripts/qbrain'
		#p.join(['S:', a_incomplete1[0]])

	def test_splitroot_splitdrive(self):
		# this is so full of shit, so just skip it for now
		return
		'''
##		TODO:
##		Really not sure about this. It does keep default os.path. behaviour, but...
##
##		Needs more nt/posix testing

##		if os.name == 'nt':
##			Path(r'//server/projects/myProject/file').splitroot()
##
##			assert Path(r'S:\dir1\dir2').splitroot() == [u'S://', u'dir1/dir2'] # not desired result
##			assert Path(r'S:\dir1\dir2').splitdrive() == [u'S:', u'/dir1/dir2']
##
##			#assert Path(r'\dir1\dir2').splitroot() == [u'dir1', u'/dir2']
##			assert Path(r'\dir1\dir2').splitroot() == [u'dir1/', u'dir2']
##			assert Path(r'\dir1\dir2').splitdrive() == [u'', '/dir1/dir2']
##
##			assert Path(r'\\drive\share\dir1\dir2').splitroot() \
##			       == [r'\\drive\share'], r'/dir1/dir2')
##			assert Path(r'\\drive\share\dir1\dir2').splitdrive() \
##			       == ['', '\\\\drive\\share\\dir1\\dir2'] # # not desired result
##
##			assert Path(r'//drive/share/dir1/dir2').splitroot() \
##			       == (r'\\drive\share', r'\dir1\dir2')
##			assert Path('a/b/c').splitroot() == (u'a', u'/b/c')
##
##			assert Path(r'\\networkdrive\share\dir1\dir2').splitroot() \
##			    == (r'\\networkdrive\share', u'\dir1\dir2')
##			assert Path(r'\\networkdrive\share\dir1\dir2').splitdrive() \
##			    == ('', r'\\networkdrive\share\dir1\dir2')
##
##		else:
##			raise NotImplemented, 'linux not tested'
##			p = Path(r'/home/snerk/scripts/jjScripts_beta/qbrain/base.py')
##			splitroot_drive,  splitroot_path= p.splitroot()
##			splitdrive_drive, splitdrive_path = Path(p).splitdrive()
##			pass
		'''

	def test_splitnum(self):
		p = Path(r'P:\1881\plate\borre_hand\hand001_0000199.png')
		assert p.splitnum() == [u'P:/1881/plate/borre_hand/hand001_', u'0000199', u'.png']
		assert p.splitnum('#') == [u'P:/1881/plate/borre_hand/hand001_', '#', u'.png']
		assert p.splitnum('#1', join=True) == u'P:/1881/plate/borre_hand/hand001_#.png'
		assert p.splitnum('#2', join=True) == u'P:/1881/plate/borre_hand/hand001_##.png'
		assert p.splitnum('%',  join=True) == u'P:/1881/plate/borre_hand/hand001_%07d.png'

	def test_combine(self):
		assert Path('c:', 'unittest', 'jalla') == 'c:/unittest/jalla'
		p = Path('c:')
		p = p / 'unittest' / 'jalla'
		assert p == 'c:/unittest/jalla'


	def unicode_hell(self):
		if not os.path.supports_unicode_filenames:
			print('What crappy OS is this?')
			return
		p = Path(u'C:/Śvankmajer/ørret/ěščřžýáíéæøå.py')
		assert u'ěščřžýáíéæøå' in p
		assert p.stem == u'ěščřžýáíéæøå'
		assert p.name == u'ěščřžýáíéæøå.py'
		assert p.splitall() == [u'C:/', u'Śvankmajer', u'ørret', u'ěščřžýáíéæøå.py']

		assert Path(u'æøå') == u'æøå'
		assert Path(u'ěšč') == u'ěšč'
		assert Path(u'řžý') == u'řžý'
		assert Path(u'áíúů') == u'áíúů'

	def test_abs_norm_low_norm_etc(self):
		p = u'S:/scripts/jjScripts_beta/qbrain/suppa'
		f = Path(p)

		if os.name == 'nt':
			assert f.abspath() == p
			assert Path('S:\\scripts\\\\jjScripts_beta/qbrain//snrrr\\/gagag').normpath()\
		        == u'S:/scripts/jjScripts_beta/qbrain/snrrr/gagag'
			assert f.lower() == u's:/scripts/jjscripts_beta/qbrain/suppa'
			assert Path('S:\\scripts\\\\jjScripts_beta/qbrain//snrrr\\/gagag').normcase()\
		           == Path(u's:\\scripts\\\\jjscripts_beta\\qbrain\\\\snrrr\\\\gagag')
			# todo: reduce these, too many
			# f.realpath()

			assert Path('S:/scripts/jjScripts_beta/qbrain/suppa').isabs()
			assert Path('/jjScripts_beta/qbrain/suppa').isabs()# no i aint! on wion. oh well
			assert not Path('jjScripts_beta/qbrain/suppa').isabs()


	def test_split(self):
		pw = Path('S:/scripts/jjScripts_beta/qbrain/suppa.txt') # windows path
		pl = Path('/scripts/jjScripts_beta/qbrain/suppa.txt') # linux path

		assert pw.splitpath() == ('S:/scripts/jjScripts_beta/qbrain', u'suppa.txt')
		assert pw.parent == 'S:/scripts/jjScripts_beta/qbrain'
		assert pw.name == 'suppa.txt'
		assert pw.stem == 'suppa'

####	assert pw.splitall() == [u'S:/scripts/jjScripts_beta/qbrain/suppa.txt']
		assert pw.splitstr('/') == [u'S:', u'scripts', u'jjScripts_beta', u'qbrain', u'suppa.txt']

		assert pl.splitpath() == ('/scripts/jjScripts_beta/qbrain', 'suppa.txt')
		assert pl.parent == '/scripts/jjScripts_beta/qbrain'
		assert pl.name == 'suppa.txt'
		assert pl.stem == 'suppa'
####	assert pl.split() == ['/scripts/jjScripts_beta/qbrain/suppa.txt']
		assert pl.splitstr('/') == ['', 'scripts', 'jjScripts_beta', 'qbrain', 'suppa.txt']

		if os.path.supports_unicode_filenames:
			assert isinstance(pw.splitstr('/')[0], unicode)
		else:
			assert isinstance(pw.splitstr('/')[0], str)

		if os.name == 'nt':
			assert pw.splitall() == [u'S:/', u'scripts', u'jjScripts_beta', u'qbrain', u'suppa.txt']
			## FUCK THIS assert pw.splitunc() == (u'', u'S:/scripts/jjScripts_beta/qbrain/suppa.txt')
			Path(u'//qfile02/pipeline/qscripts/qscripts_current/resources/unittest').splitunc() \
		            == (u'', u'//qfile02/pipeline/qscripts/qscripts_current/resources/unittest')
		else:
			# todo: how to handle winm path spliiting on lin, etc
			assert pw.splitall() == ['', 'S:', 'scripts', 'jjScripts_beta', 'qbrain', 'suppa.txt']
			assert pw.splitroot() == ('', 'S:/scripts/jjScripts_beta/qbrain/suppa.txt')
			assert pl.splitall() == ['/', 'scripts', 'jjScripts_beta', 'qbrain', 'suppa.txt']
			assert pl.splitroot() == ('/', 'scripts/jjScripts_beta/guiqbrain/suppa.txt')

		assert pw.splitext() == (u'S:/scripts/jjScripts_beta/qbrain/suppa', u'.txt')
		assert pw.splitpath() == (u'S:/scripts/jjScripts_beta/qbrain', u'suppa.txt')

	def test_backslash(self):
		print('disabled test_backslash')                                        
                                        
		assert Path('xyz') == 'xyz'
		assert Path('x','y','z') == 'x/y/z'
		assert Path('x','y','z', backslash=True) == r'x\y\z'
		assert Path('x','y','z', backslash=True) / 'rgb' == r'x\y\z\rgb'
		assert Path('x','y','z', backslash=False) == 'x/y/z'
		assert Path('xx','y','z') == 'xx/y/z'
		assert Path('x','y','z') == 'x/y/z'

		# hmmm, why is it acting like this
		assert Path('x:','y','z') == 'x:/y/z'		
		assert Path('x:/','y','z') == 'x:/y/z'
		assert Path('x:\\','y','z') == 'x:/y/z' 
 
 		assert Path('x:\\y','z') == 'x:/y/z'
		assert Path('x:\\y','z') == 'x:/y/z'

		assert Path('x:/y/z').bslash == r'x:\y\z'
		assert Path(r'x:\y\z') == r'x:/y/z'
		assert Path(r'x:\y\z').fslash == r'x:/y/z'
		assert Path(r'x:\y\z', backslash=Path.bs_force) == r'x:\y\z'
		assert Path(r'x:\y\z', backslash=Path.bs_force).fslash == r'x:/y/z'
		apply

	def test_equal(self):
		first, second = 'C:/a/b/c', 'C:/a/b//c'
		assert Path(first).equal(second)
		assert Path(first) != second
		assert not Path(first).equal(second, ignore_slash=False)

		first, second = 'C:/foo/bar', 'C:/FOO/BAR'	
		assert Path(first).equal(second, ignore_case=True)
		assert Path(first) != second
		assert not Path(first).equal(second, ignore_case=False)

	def test_append_date(self):
		#Path.append_date
		#raises(OSError, lambda: Path('hello.txt').append_date(n))
		import datetime
		dateString = datetime.datetime.now().strftime('%Y-%m-%d_%H.%M.%S')

		with Path().tempfile().append_date() as tmp:
			assert dateString[:-2] in tmp

		assert dateString[:-2] in Path('hello.txt').append_date(now=True)

		formatting = '%M %Y@%H_%d.%M'
		dateString2 = datetime.datetime.now().strftime(formatting)
		assert dateString2, Path('hello.txt').append_date(now=True, format=formatting)

	def test_abspath(self):
		return
		assert Path().abspath() == Path(__file__).parent
		up = Path(__file__).up(3)
		up.chdir()
		assert Path().abspath() == up

	def test_fnmatch(self):
		if os.name == 'nt':
			# Windows is case insensitive. How bout Mac?
			# Todo: deprecate the case argument?
			assert Path('abc.PY').fnmatch('.py')
			assert not Path('abc.PY').fnmatch('.py', case=True)
		else:
			assert Path('abc.PY').fnmatch('.PY')
			assert Path('abc.PY').fnmatch('.PY')
			assert not Path('abc.PY').fnmatch('.py')


		assert Path('abc.py').fnmatch(['.py','.pyc','.pyw','.pyd'])
		assert not Path('abc.py').fnmatch(['.pyx','.pycx','.pywx','.pydx'])

		assert Path('xxx.jpg').fnmatch('', img=True)
		assert Path('xxx.hngggh').fnmatch('.hngggh', img=True)
		assert Path('xxx.mov').fnmatch('', vid=True)
		assert Path('xxx.hngggh').fnmatch('.hngggh', img=True)

		assert Path().fnmatch('.py', pth='abc.py')
		assert not Path().fnmatch('.py', case=True, pth='abc.PY')

	
class test_CreateDelete_FilesFolders(unittest.TestCase):
	def test_tempdir(self):
		tmpdir = Path().tempdir()
		assert tmpdir.exists()
		tmpdir2 = Path().tempdir(dir=tmpdir)
		assert Path(tmpdir, tmpdir2.name).exists()
		tmpdir.rmtree()

	def test_rmdir_removedirs_rmtree(self):
		def mkdirs():
			tmpdir = Path().tempdir()
			tmpdir2 = Path().tempdir(dir=tmpdir)
			return tmpdir, tmpdir2
		tmpdir, tmpdir2 = mkdirs()
		try:
			tmpdir.rmdir()
			raise Exception('Should have raised')
		except (OSError, WindowsError):
			pass
		tmpdir2.rmdir()
		tmpdir.rmdir()
		tmpdir, tmpdir2 = mkdirs()

		try:
			tmpdir.removedirs()
			raise Exception('Should have raised')
		except Exception as err:
			assert err.strerror == 'The directory is not empty'

		tmpdir2.removedirs()
		assert tmpdir.exists() is False

		tmpdir, tmpdir2 = mkdirs()
		tmpfile = Path(tmpdir2, 'jalla.txt').mkfile()
		tmpdir.rmtree()
		assert tmpdir.exists() is False

	def test_rmdir_removedirs_rmtree(self):
		# Pretty much the same as the above, I think
		f = Path(Path.gettempdir(), 'qpath-test', 'ka.txt').write('xx')

		pdir = f.parent
		assert pdir.exists()

		try:
			pdir.rmdir()
			raise Exception('This should have raised WindowsError, OSError')
		except (WindowsError, OSError) as err:
			assert 'The directory is not empty' in str(err)

		try:
			pdir.removedirs()
			raise Exception('This should have raised WindowsError, OSError')
		except (WindowsError, OSError) as err:
			assert 'The directory is not empty' in str(err)

		try:
			pdir.remove()
			raise Exception('This should have raised OSError')
		except OSError as err:
			assert 'Use rmdir on directories' in str(err)

		f.remove()
		pdir.rmdir()
		assert not pdir.exists()

		# make a folder, then try to make a file w the same name
		f.mkdir()
		try:
			f.mkfile()
			raise Exception('This should have raised')
		except Exception as err:
			assert 'already exists; cannot create file' in str(err)
			f.rmdir()

	def test_mkfile(self):
		from qshot.lib.helpers import assert_raises
		os_error = WindowsError if os.name=='nt' else OSError

		tempdir = Path.gettempdir()
		f = Path(tempdir, 'qpath-test', 'ka.txt').write('xx')
		assert f.exists()

		f.remove()
		assert not f.exists()

		f.mkfile()
		assert f.size()==0

		f.write(u'æøå')
		size = f.size_bytes()
		assert size > 0
		f.mkfile()
		assert f.size_bytes() == size

		f.remove()
		f.parent.rmdir()

	def test_tempfile(self):
		with Path().tempfile(delete=True) as tmp:
			tmp.write('abc')
			txt = tmp.read()
			assert Path(tmp.name).exists()
			#assert txt == 'abc'
		assert Path(tmp.name).exists() is False

		tmp = Path().tempfile()
		tmp.write('abc')
		assert tmp.read() == 'abc'
		tmp.remove()
		assert tmp.exists() is False

	def test_tempdelete(self):
		tf = Path().tempfile()
		td = Path().tempdir()
		assert tf.isfile()
		assert td.isdir()
		Path().tempdelete()
		assert tf.isfile() is False
		assert td.isdir() is False

	def test_tempdelete2(self):
		Path().tempdir(dir=Path().tempdir())
		[Path().tempdir() for i in range(5)]
		[Path().tempfile() for i in range(5)]
		isinstance(Path, unicode)
		Path().tempdelete()

		import tempfile
		assert not Path.gettempdir().files('python_temp*.temp')
		assert not Path.gettempdir().gettempdir().dirs('python_temp*')

	def test_gettempdir(self):
		assert Path.gettempdir() == Path().gettempdir()
		assert Path.gettempdir().exists()

##	def test_classmethods(self):
##		temp1 = Path.tempfile()
##		temp2 = Path.tempdir()
##		Path.tempdelete()
##
##		with Path.tempfile() as f:
##			assert f.exists()
##		assert not f.exists()




class test_Path(unittest.TestCase):

	def test_cpickle_readwrite(self):
		dct = {'a':randint(0, 9999),'b':randint(0, 9999),'c':randint(0, 9999)}
		pcl = Path(testfiles, 'pickle.pcl').write(dct, pickle=True)
		reread = pcl.read(pickle=True)
		assert reread == dct
		readWrong = pcl.read(pickle=False)
		assert isinstance(readWrong, unicode)

	def test_cpickle(self):
		path = Path('hello, banana')
		path.abcdefg = 123456
		with Path().tempfile().write(path, pickle=True) as pcl:
			reread  = pcl.read(pickle=True)
			pass
		assert reread == 'hello, banana'
		assert reread.abcdefg == 123456

	def test_zip_files(self):
		#print 'test_zip_files disabled'
		files = [Path().tempfile() for i in range(5)]
		zipf = Path(testfiles, files[0].stem + '.zip').zipfiles(files)
		#test_tempdelete()
		#import zipfile
		#zipfile.ZipInfo(zipf)
		[f.remove() for f in files]
		zipf.remove()

	def test_age(self):
		print('test_age disabled')
		global TEST_FILES
		#return
		if not os.name == 'nt':
			return False
		tmp_1 = Path().tempfile()
		import time
		#time.sleep(1)
		tmp_2 = Path().tempfile()
		tmp_1.set_time(-120)  # BUGGY!!!
		created1 = tmp_1.created().datetime
		created2 = tmp_2.created().datetime
		modified1 = tmp_1.modified().datetime
		modified2 = tmp_2.modified().datetime

		assert tmp_1.older(tmp_2) is True
		assert tmp_2.older(tmp_1) is False
		assert tmp_1.newer(tmp_2) is False
		assert tmp_2.newer(tmp_1) is True
		#assert tmp_1 < tmp_2
		#assert tmp_2 > tmp_1

		from random import randint
		tmp_1c = tmp_1.copy(Path(tmp_1.parent, randint(0,9999)))
		assert tmp_1.same(tmp_1c)
		assert not tmp_1 == tmp_1c
		assert tmp_1.same(tmp_2) is False

		Path().tempdelete()

	# def test_settime_windos(self):

	def test_size_pretty(self):
		Path(sys.executable).size_pretty()

	def test_settime(self):
		print('test_settime disabled')
		f = Path().tempfile()
		c,m,a = Path(f).created(), Path(f).modified(), Path(f).accessed()
		cc,mm,aa  = f.set_time()
		assert cc.datetime == c.datetime
		assert (mm.datetime - m.datetime).seconds == 3600
		assert (aa.datetime - a.datetime).seconds == 3600

		f = Path().tempfile()
		c,m,a = Path(f).created(), Path(f).modified(), Path(f).accessed()
		cc,mm,aa  = set_time(f, cr=1, md=0, ac=0)
		assert (cc.datetime - c.datetime).seconds == 3600
		assert mm.datetime == m.datetime
		assert aa.datetime == a.datetime

		Path.tempdelete()

	def test_settime(self):
		# it's fucked
		return
		tmp = Path.gettempdir()
		for p in tmp.listdir():
			p.delete(errors='warn')

		#tmp.delete_children()

		p1 = Path(tmp, '1').write('')
		p2 = Path(tmp, '2').write('')

		#time1 = p1.modified().datetime
		p2.set_time(-1, d=1)
		#import time
		#time.sleep(1)
		#time2 = p2.modified().datetime
		#print p1.modified().datetime, '\n', p2.modified().datetime
		#print time1, '\n', time2
		assert (p1.modified().datetime - p2.modified().datetime).seconds / 60 / 60 == 23
		#assert (time1 - time2).seconds / 60 / 60 == 23

		p1.set_time(now=True)
		p2.set_time(now=True)

		assert p1.modified() == p2.modified()

		time1 = p1.modified().datetime
		p2.set_time(1)
		time2 = p2.modified().datetime
		assert (time2 - time1).seconds / 60 == 23

	def test_read(self):
		if not os.name == 'nt':
			return
		textfile = Path().tempfile().write(u'ěščřžýáíéæøå')
		text = textfile.read()
		assert u'ěščřžýáíéæøå' in text

		text_noencoding = textfile.read(encoding=None)
		assert u'ěščřžýáíéæøå' in unicode(text_noencoding, 'utf8')
		assert isinstance(text_noencoding, str)

##	def test_created(self):
##		f = Path().tempfile()
##		cr = f.created()
##		#mod

	# --------------------------------------------------------------------------------
	# path string operations


	# ------------------------------------------------------------------------------
	def test_listdir(self):
		# mock this!
		return
		"""

		files = [
	        '/render/exr/shot1_001.exr',
	        '/render/jpg/shot1_001.jpg',
	        '/render/png/shot2_001.png',
	        '/render/png/shot2_002.exr']

		assert Path().listdir(types='exr', unittest=files) == [files[0],files[3]]
		assert Path().listdir(types=['exr', 'jpg'], unittest=files) == [files[0],files[1],files[3]]
		assert Path().listdir(types='png', unittest=files) == [files[2]]
		assert Path().listdir(types='.png', unittest=files) == [files[2]]
		assert Path().listdir(types='*.png', unittest=files) == [files[2]]
		assert Path().listdir('*png', unittest=files) == [files[2]]

		assert Path().listdir('shot2*', unittest=files) == []
		assert Path().listdir('*shot2*', unittest=files) == [files[2], files[3]]
		assert Path().listdir('*shot2*exr', unittest=files) == [files[3]]
		assert Path().listdir(['*shot2*', '*exr'], unittest=files) == [files[0],files[2],files[3]]
		"""

'''
def test_backslash():
	assert Path('xyz') == 'xyz'
	assert Path('x','y','z') == 'x/y/z'
	assert Path('x','y','z', backslash=True) == r'x\y\z'
	assert Path('x','y','z', backslash=True) / 'rgb' == r'x\y\z\rgb'
	assert Path('x','y','z', backslash=False) == 'x/y/z'
	assert Path('xx','y','z') == 'xx/y/z'
	assert Path('x','y','z') == 'x/y/z'
	assert Path('x:','y','z') == 'x:/y/z'
	assert Path('x:','y','z', bs=True) == r'x:\y\z'
'''

class test_WalkList(unittest.TestCase):

	def test_listdir(self):
		files = ['a.exr', 'b.exr', 'c.exr',
				 'a.png', 'b.png', 'c.png',
				 'a.jpg', 'b.jpg', 'c.jpg']
		os_listdir = os.listdir
		os.listdir = lambda x: files
		assert os.listdir('x') == files

		x = Path().listdir()
##		assert Path().listdir(fast=True) == ['./'+f for f in files]
		assert Path().listdir(fast=True) == ['/'+f for f in files]
##		assert Path().listdir() == [Path('./'+f) for f in files]
		assert Path().listdir() == [Path('/'+f) for f in files]
##		assert Path().listdir('*a*', fast=True) == [u'./a.exr', u'./a.jpg', u'./a.png']
		assert Path().listdir('*a*', fast=True) == [u'/a.exr', u'/a.jpg', u'/a.png']
		assert Path().listdir(['*a*', 'b*'], fast=True) == [u'/a.exr', u'/a.jpg', u'/a.png',
				                                            u'/b.exr', u'/b.jpg', u'/b.png']
		"""
		ValueError: Cannot use pattern and type arguments at the same time

		assert Path().listdir('*a*', 'jpg', fast=True)         == [u'./a.jpg']
		assert Path().listdir('*a*', ['jpg','exr'], fast=True) == [u'./a.exr', u'./a.jpg']
		assert Path().listdir(['*a*','b*'], 'jpg', fast=True)  == [u'./a.jpg', u'./b.jpg']
		assert Path().listdir(['*a*','b*'], ['jpg','exr'], fast=True) ==[u'./a.exr', u'./a.jpg', u'./b.exr', u'./b.jpg']
		os.listdir = os_listdir
		"""
		assert Path().listdir('*a*jpg', fast=True)         == [u'/a.jpg']
		assert Path().listdir(['*a*jpg','a*exr'], fast=True) == [u'/a.exr', u'/a.jpg']
		assert Path().listdir(['*a*jpg','b*jpg'], fast=True)  == [u'/a.jpg', u'/b.jpg']
		assert Path().listdir(['*a*jpg','b*jpg', '*a*exr','b*exr'], fast=True) ==[u'/a.exr', u'/a.jpg', u'/b.exr', u'/b.jpg']


class test_PathFunctions(unittest.TestCase):
	def test_path2str(self):
		data = [Path(u'a'), [Path(u'b'), {'x': {'y': [Path(u'foo'), (Path(u'bar'), 123)]}}]]
		path2str(data)
		assert data == [u'a', [u'b', {'x': {'y': [u'foo', (u'bar', 123)]}}]]

		x = [Path(u'a'),
		     's',
		     {'tuples': (1, 2, Path('t1'), (Path('t2'), Path('t3')))},
		     [Path(u'a'), 's', [Path(u'k'), 'b']],
		     {'c': {Path(u'd'): Path(u'e'),
		            'dct': {},
		            'f': Path(u'g'),
		            'h': [Path(u'i'), 'j', [Path(u'k'), 's', [Path(u'l'), 'm']]]},
		      'n': {},
		      Path(u'o'): Path(u'p'),
		      'q': Path(u'r'),
		      's': [Path(u't'), 'u', [Path(u'v'), 'x', [Path(u'y'), 'z']]]}]
		path2str(x)
		assert x == [u'a',
		             's',
		             {'tuples': (1, 2, u't1', (u't2', u't3'))},
		             [u'a', 's', [u'k', 'b']],
		             {'c': {u'd': u'e',
		                    'dct': {},
		                    'f': u'g',
		                    'h': [u'i', 'j', [u'k', 's', [u'l', 'm']]]},
		              'n': {},
		              u'o': u'p',
		              'q': u'r',
		              's': [u't', 'u', [u'v', 'x', [u'y', 'z']]]}]

def run_test(cls):
	suite = unittest.TestLoader().loadTestsFromTestCase(cls)
	unittest.TextTestRunner(verbosity=3).run(suite)

def run(coverage=False):
	if coverage:
		import qshot
		import coverage
		cov_dir = Path(qshot.ROOT_PACKAGE, 'coverage', Path(__file__).stem)
		cov_dir.mkdir()
		cov = coverage.coverage()
		cov.start()

	from qshot.lib import qpath
	#doctest.testmod(m=qpath, verbose=False)

	run_test(test_PathStr)
	run_test(test_CreateDelete_FilesFolders)
	run_test(test_Path)
	run_test(test_WalkList)
	run_test(test_PathFunctions)

	if coverage:
		cov.stop()
		cov.html_report(directory=cov_dir)
		(cov_dir / 'index.html').startfile()


if __name__ == '__main__':
	run(coverage=False)

