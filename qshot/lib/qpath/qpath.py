# -*- coding: utf-8-*-
# pyright: reportGeneralTypeIssues=true
from __future__ import print_function,  division, absolute_import
from qshot.qsix import basestring, unicode, long, map2, range2

if __name__=='__main__':
	def testy():
		from qshot.lib.qpath.qpath import qpath
		p = qpath(r'c:\faf')
		p
	testy()

__all__ = [
    'Path', 'PathMissing', 'PathStr', 'path2str',  'TimeFloat',
	'FILETYPES_IMAGE', 'FILETYPES_MOVIE', 'FILETYPES_DOCUMENT'
]
_DEV = 'dev' in __file__.lower() and 'master' not in __file__

# Deleted methods that can still be found in the old QPath:
# slash, emptydirs, walkdirs, walkfiles, walkfiles2, zipfiles, expand, images, movies
# TODOs:
# walk: Having dir_pattern AND patterm is confusing

import sys
import datetime
import datetime as dt
import time
import os
import posixpath
import ntpath
from warnings import warn

from . import pathstr as _pathstr

_PY3 = sys.version_info.major==3
_NAV = False

if os.name=='nt':
	from . import windows as _windows
if sys.version_info.major==2:
	_base = unicode # linux?
else:
	_base = str

_getcwd = os.getcwd
os.path = os.path


_TEXT_MODE = 'r'
if sys.version[0]=='2':
	# no idea what this is for
	if hasattr(file, 'newlines'): # type: ignore
		_TEXT_MODE = 'U'

	# Universal newline support
	_TEXT_MODE = 'r'
	if hasattr(file, 'newlines'): # type: ignore
		_TEXT_MODE = 'U'

FILETYPES_IMAGE = [
	'bmp', 'cr2', 'dib', 'dng', 'dpx', 'exr', 'gif', 'iff', 'jp2', 'jpeg', 'jpg',
	'jpx', 'nef', 'png', 'psd', 'tga', 'tif', 'tiff', 'tx', 'ico'
]
FILETYPES_MOVIE = 'mov mpg mpeg mp4 m4v avi mkv wmv mpv'.split(' ')
FILETYPES_DOCUMENT = ('calc csv doc odf pdf rtf txt xls md rst py').split(' ')
FILETYPES_3D = ('mb ma xgen spp sbs sbsar ztl abc vdb osl hip geo bgeo bgeo.sc'
                ' blend sim sim.gz sim.sc rat ifd ifd.sc obj dfx fbx'
				'nk usd').split(' ')
FILETYPES_PROGRAMMING = ('py pyc pyw js mel xml json yml yaml').split(' ')
FILETYPES_COMMON = (FILETYPES_IMAGE + FILETYPES_MOVIE + FILETYPES_DOCUMENT
					+ FILETYPES_3D +  FILETYPES_PROGRAMMING)

def _RAISE_HELL(msg):
	if 'dev' in __file__.lower():
		raise ArithmeticError(msg)

NAME = 'Path'
class OPTIONS:
	class _backslash_option(str):
		def __new__(cls, text):
			return str.__new__(cls, text)

	# Backslash policy options
	backslash_policy = _backslash_option('convert')
	"""Default backslash policy"""

	bs_preserve = _backslash_option('preserve')
	"""Preserve slashes in the input string"""

	bs_convert  = _backslash_option('convert')
	"""Convert backslashes in the input string to forward slashes"""

	# Force backslashes in the input string to forward slashes:
	bs_force    = _backslash_option('force')
	"""Force backslashes in the input string to forward slashes"""

	# Convert backslashes to forward slashes when appropriate:
	bs_smart    = _backslash_option('smart')
	"""Convert backslashes to forward slashes when appropriate"""

	## Join a path with an absolute path to a drive letter.
	#join_auto_add_slash_to_driveletters = True

	# ...............................................................

	# Path comparison options
	equal_ignore_case = True
	"""Ignore case when comparing paths"""

	equal_ignore_slash = True
	"""Ignore the trailing slash when comparing paths."""

	## Fix arguments starting with a slash.
	#fix_args_starting_with_slash = True

	args_starting_with_slash = (
		'raise' if _DEV and not os.getenv('RUNNING_UNITTEST') else 'fix'
	)
	"""How to handle cases where the FIRST argument starts with a slash."""

	# Default encoding.
	default_encoding = 'utf-8'

	# Text mode.
	text_mode = 'r'

	# Universal newline support - don't ask
	if sys.version_info.major=='2':
		if hasattr(file, 'newlines'): # type: ignore
			text_mode = 'U'


class PathStr(_base):
	if not _DEV:
		bs_preserve = OPTIONS.bs_preserve
		"""Preserve slashes in the input string"""

		bs_convert  = OPTIONS.bs_convert
		"""Convert backslashes in the input string to forward slashes"""

		# Force backslashes in the input string to forward slashes:
		bs_force    = OPTIONS.bs_force
		"""Force backslashes in the input string to forward slashes"""

		# Convert backslashes to forward slashes when appropriate:
		bs_smart    = OPTIONS.bs_smart
		"""Convert backslashes to forward slashes when appropriate"""
		options = OPTIONS

	_options = OPTIONS

	def __new__(cls, *args, **kwargs):
		# Figure out backslash policy. This may be passed when instancing Path;
		# otherwise, we'll use the default
		if '_backslash' in kwargs:
			_RAISE_HELL('inconsistent poo')
		backslash = kwargs.pop(
			'backslash', kwargs.pop('_backslash', cls._options.backslash_policy)
		)
		if args and any([args[-1] in [
			cls._options.bs_preserve,
			cls._options.bs_convert,
			cls._options.bs_force,
			cls._options.bs_smart
			]]):
			# oh no, passing policu just as arg is too much magic
			_RAISE_HELL('backslash policy passed as positional arg')
			backslash = args[-1]
			args = list(args[:-1])

		if backslash is True:
			backslash = cls._options.bs_force
		elif backslash is False:
			backslash = cls._options.bs_convert
		elif backslash not in ['preserve', 'convert', 'force', 'smart']:
			raise Exception('Invalid backslash policy')
		initial_args = args[:]

		if kwargs:
			_RAISE_HELL('kwargs not empty')
		kwargs['backslash'] = backslash

		#-----------------------------------------------------------------------

		# Validate and convert arguments
		# Pop empty args here, will break too many things otherwise.
		# We actually have some tests for empty args below, even though they're redundant when doing this
		POP_EMPTY_ARGS = True
		if POP_EMPTY_ARGS:
			args = [x for x in args if x not in (None, '')]
		else:
			args = list(args)
		for i, arg in enumerate(args):
			if (
				i > 0 and isinstance(arg, basestring)
			    and (
					arg.startswith('\\') or arg.startswith('/'))
				):

				"""
				If an argument that is NOT the first argument starts with a slash,
				Python's os.path.join behaves rather inconsistently on Windows vs Posix:

				   >>> posixpath.join('/foo', '/bar')
				   '/bar'
				   >>> ntpath.join('/foo', '/bar')
				   '/bar'
				   ...
				   >>> ntpath.join('C:/foo', '/bar')
				   'C:/bar'
				   >>> posixpath.join('C:/foo', '/bar')
				   '/bar'

				I can never decide which is the better option here,
				preserve os specific behaviour, magically fix or raise an exception to
				avoid the problem in the first place
				"""
				policy = cls._options.args_starting_with_slash
				msg = ("Argument to %s '%s' starts with slash") % (NAME, arg)
				if policy=='raise':
					raise ValueError(msg)
				elif policy=='warn':
					warn(msg)
				else:
					args[i] = args[i][1:]

			if isinstance(arg, basestring):
				# This is usually true, so check for this first, so we don't have to
				# call isinstance multiple times
				pass
			elif not POP_EMPTY_ARGS and arg is None:
				# Maybe this ought to raise an error, but converting this to ''
				# has no side effects and is less annoying
				args[i] = ''
			elif isinstance(arg, cls):
				args[i] = _base(arg)
			elif isinstance(arg, (int, long, float)):
				args[i] = _base(arg)
			elif isinstance(arg, list):
				args[i] = os.path.join(*arg)
			else:
				typ = str(type(arg))
				if any([x in typ for x in ('scandir', 'Win32DirEntryPython')]):
					# 2021-04-12 suddenly some machines started getting Win32DirEntryPython instead of ScanDir
					args[i] = arg.path
				else:
					m1 = ('Arguments must be str, unicode, int, long, float, %s'
					     ' or scandir.DirEntry - got %s')  % (cls.__name__, type(arg))
					m2 = "Arg: '%s'" % arg
					m3 = 'All args: %s' % args
					print('\n'.join([m1, m2, m3]))
					raise TypeError(m1)

		# ----------------------------------------------------------------------

		# If no args, return an empty PathStr(), NOT PathStr('.') - BUT WHY?
		# We only return PathStr('.') if user explicitely called with '.'
		if args==('.',):
			return _base.__new__(cls, '.')
		elif args in [(), ('',), (None,), ([],), []]:
			return _base.__new__(cls, '')
		#-----------------------------------------------------------------------

		if backslash==cls._options.bs_smart:
			if any(['\\' in x for x in initial_args]):
				joined_path = ntpath.join(*args)
				normed_path = ntpath.normpath(joined_path)
			else:
				joined_path = '/'.join(args).replace('\\', '/')  # posixpath.join() is lame
				normed_path = posixpath.normpath(joined_path)

		elif backslash==cls._options.bs_preserve:
			if len(args) == 1:
				joined_path = args[0]
			else:
				join_wo_slash = ''.join(initial_args)
				if '/' in join_wo_slash and '\\' in join_wo_slash:
					# We can't be sure whether to join with / or \, so disallow this
					raise ValueError("Cannot join path when backslash policy is 'preserve' and path contains both forward- and backslashes")
				elif '/' in join_wo_slash:
					joined_path = '/'.join(args)
				elif '\\' in join_wo_slash:
					joined_path = '\\'.join(args)
				else:
					joined_path = os.sep.join(args)

			# Use posix normpath. This will preserve any backslashes
			normed_path = posixpath.normpath(joined_path)

			# But do get rid of double backslashes (except at beginning of unc path)
			if normed_path.startswith('\\\\'):
				normed_path = '\\\\' + normed_path[2:].replace('\\\\', '\\')

		elif backslash==cls._options.bs_convert:
			# Force forward slashes. posixpath.normpath() does NOT actually
			# convert backslashes to forward - because people always use
			# backslashes in their Linux file names
			joined_path = '/'.join(args).replace('\\', '/')
			normed_path = posixpath.normpath(joined_path)

		elif backslash==cls._options.bs_force:
			# Force backslashes
			if len(args[0])==2 and args[0][1]==':':
				args[0] += '/' # Python can go to Hell
			joined_path = ntpath.join(*args)
			normed_path = ntpath.normpath(joined_path)

		else:
			raise Exception('I hate backslashes')

		# Restore trailing slash after normpath if the original path had one
		# FixMe: Make this configgable?
		try:
			if initial_args[-1][-1] in ('\\','/')\
		           and normed_path[-1] not in ('\\','/'):
				if backslash==cls._options.bs_preserve:
					normed_path += initial_args[-1][-1]
				elif backslash==cls._options.bs_smart:
					sep = '\\' if '\\' in normed_path else '/'
					normed_path += sep
				elif backslash==cls._options.bs_force:
					normed_path += '\\'
				else:
					normed_path += '/'
		except:
			# maybe last arg isn't a string
			pass

		return _base.__new__(cls, normed_path)

	def __init__(self, *args, **kwargs):
		self._backslash = kwargs.pop('backslash', None)
		if self._backslash is True:
			self._backslash = self._options.bs_force
		elif self._backslash is False:
			self._backslash = self._options.bs_convert
		elif not self._backslash:
			self._backslash = self._options.backslash_policy

		if args and str(type(args[0])) == "<type 'scandir.DirEntry'>":
			self._scandir = args[0]
		if kwargs:
			self.__dict__.update(kwargs)

		# We need this for compatibility with scandir.DirEntry:
		if not hasattr(self, 'path'):
			self.path = unicode(self)

	def __repr__(self):
		return '%s(%r)' % (self.__class__.__name__, _base(self))

	def __hash__(self):
		return hash(u'%s' % self)

	@classmethod
	def _join(class_, a, *p):
		"""Slightly modified os.path.join. Force slash if element is driveletter
		We do not use os.path.join because it's bad at joining Windows drive
		letter paths - ie os.path.join(c, 'asds', 'sda') > 'c:asds\\sda'"""
		def isabs(s):
			"""Test whether a path is absolute"""
			s = os.path.splitdrive(s)[1]
			return s != '' and s[:1] in '/\\'

		p = map2(_base, p)

		#Auto-add : in drive letter paths. Too much magic, maybe...
		if class_._options.equal_ignore_case:
			if (':' in a and ('/' not in a and '\\' not in a)
			    and not p[0][0] in '/\\'):# drivletter:/
				a  = a + '\\'
		path = a

		for b in p:
			if isabs(b):
				if not a=='.':
					policy = class_._options.args_starting_with_slash
					msg = ("Argument to %s.join() '%s' starts with slash") % (NAME, b)
					if policy=='raise':
						raise ValueError(msg)
					elif policy=='warn':
						warn(policy)
					path = path + '/' + b
			elif path == '' or path[-1:] in '/\\:':
				path = path + b
			else:
				path = path + '/' + b
		return path

	def join(self, *args):
		"""
		Slightly modified version of ``os.path.join``. Unlike the original method,
		this will add slash if first element is driveletter (second character is colon).::

		   >>> os.path.join('s:', '1', '2', '3')
		   's:1\\2\\3'
		   >>> {0}('s:').join(1,2,3)
		   {0}('s:/1/2/3')
		""".format(NAME)
		join = self._join(_base(self), *args)
		return self.__class__(join, backslash=self._backslash)


	# Adding a path and a string yields a path.
	def __add__(self, more): # orendorff
		"""
		Adding a {0} and a string yields a path. Adding a string and *then* a
		{0} yields a string.
		""".format(NAME)

		# It's possible that this ought to be deprecated. 'very long text ' + Path will give
		# us a new path object, even though what we probably expect is a text string.
		# Then again, people should just use 'very long text %s' % path

		if not isinstance(more, basestring):
			raise TypeError('Expected string, got %s' \
			        % str(type(more)).split("'")[1].split("'")[0])

		try:
			resultStr = _base.__add__(self, more)
		except TypeError:  #Python bug --- 2014: huh?
			resultStr = NotImplemented
		if resultStr is NotImplemented:
			return resultStr
		return self.__class__(resultStr, backslash=self._backslash)


	def __radd__(self, other):
		return other + unicode(self)

	def __div__(self, rel): # orendorff
		""" The / operator joins paths. ::

		  fp.__div__(rel) == fp / rel == fp.joinpath(rel)

		Join two path components, adding a separator character if
		needed.
		"""
		return self.__class__(unicode(self), rel, backslash=self._backslash)

	# Make the / operator work even when true division is enabled.
	# Not sure this works as expected in Py3
	__truediv__ = __div__

	def __eq__(self, other):
		# FixMe: Here path with different slashes are still considered equal.
		# Stop trying to be so damn smart. We're already raising hell when eq is
		# called with different slash paths though, so probably not a problem to
		# remove this funtionality. Should have a method called `same()` or `equal` or something. We already have
		if other in [(), ('',), (None,), ([],), [''], '']:
			return unicode(self) == ''

		a, b = unicode(self), unicode(other)
		if all(['/' in a, '\\' not in a, '\\' in b, '/' not in b]):
			import qshot
			qshot.RAISE_HELL(u'//\\ %s, %s' % (a, b))
		# Not at all sure why this raises a debug error...
		"""
		elif all(['\\' in a, '/' not in a, '/' in b, '\\' not in b]):
			import qshot
			qshot.RAISE_HELL(u'//\\ %s, %s' % (a, b))
		"""
		if self.__class__._options.equal_ignore_slash:
			self2  = [x for x in unicode(self).replace('\\','/').split('/') if x]
			other2 = [x for x in unicode(other).replace('\\','/').split('/') if x]
			return self2 == other2
		else:
			return unicode(self) == unicode(other)

	def not_equal(self, other):
		return not self.equal(other)

	def __deepcopy__(self, memo):
		# type: (object) -> PathStr
		return self.__class__(self, backslash=self._backslash)

	def __getstate__(self):
		return self.__dict__

	def __setstate__(self, memo):
		self.__dict__.update(memo)

	def __enter__(self):
		"""Used by context managers, eg with {}().temdir() as temp:""".format(NAME)
		return self

	def __exit__(self, exc_type, exc_val, exc_tb): # > PathStr
		"""
		Used by context managers.

		  with {}().temdir() as temp:
		    # do stuff

		When used with tempfiles, the temp dir/file is deleted.
		""".format(NAME)
		# type: (object, object, object) -> PathStr

		if self.parent == self.gettempdir(): # hngh; os access, but okay
			if os.path.isdir(self):
				self.rmtree()
			else:
				self.remove()

	@property
	def str(self):
		# type: () -> unicode
		return u'%s' % self

	# --------------------------------------------------------------------------
	# Properies: parts of the path.
	def ___path_elements(self): pass

	@property
	def drive(self):
		"""
		The drive specifier, for example 'C:'.
		This is always empty on systems that don't use drive specifiers.
		"""
		# TODO: Use splitall or os.path,splitdrive
		return self.splitroot()[0]

	@property
	def parent(self):
		"""The path without the final component; akin to os.path.dirname().
		   Example: {0}('/usr/lib/libpython.so').parent => {0}('/usr/lib')
		""".format(NAME)
		# type: () -> Path
		# bug: must cast to str first in case path contains ip number
		pth = self.__class__(os.path.dirname(unicode(self)), backslash=self._backslash)
		if pth.endswith('/') or pth.endswith('\\'):
			pth = self.__class__(pth[:-1]) # fixme: slice or whatever must return Path object
		return pth

	def _parent(self):
		_stupid_deprecation_checker('_parent', '')
		pth = self.parent
		isinstance(pth, Path) # WingIde completion helper
		return pth

	@property
	def name(self):
		"""The final component of the path.
		   Example: path('/usr/lib/libpython.so').name => {}('libpython.so')
		""".format(NAME)
		return os.path.basename(self)

	@property
	def stem(self):
		"""Same as path.name but with one file extension stripped off.
		   Example: {}('/home/guido/python.tar.gz').stem => 'python.tar'
		""".format(NAME)
		return os.path.splitext(os.path.basename(self))[0]

	@property
	def ext(self):
		"""The file extension, for example `.py`."""
		return os.path.splitext(self)[1]

	@property
	def ext2(self):
		"""The file extension, always lowercase and without the initial dot - for example `py`."""
		return os.path.splitext(self)[1][1:].lower()

	def up(self, levels):
		what = self
		for i in range2(levels):
			what = what.parent
		return what # type: path

#-------------------------------------------------------------------------------
	# os.path functions that only do string manipulation

	def ___string(self): pass # IDE navigation helper

	def normcase(self):
		'''``os.path.normcase``: Makes all characters lowercase and turns all
		slashes into backslashes on Windows. Probably deprecate, even if it's in
		os.path.'''
		return self.__class__(os.path.normcase(self), backslash=self._backslash)

	def normpath(self, backslash=None):
		'''``os.path.normpath``: Normalize path, eliminating double slashes, etc.'''
		##p = os.path.normpath(self)
		##p = p[:2] + p[2:].replace('//', '/').replace('\\\\', '\\')
		#return self.__class__(p, backslash=self._backslash)
		# should be enough to just return a new path, no?
		return self.__class__(self, backslash=self._backslash)

	#---------------------------------------------------------------------------

	# str like methods - these are equivalent to standard str/unicode methods,
	# only they return PathStr objects here. Haven't imeplented all here -
	# only those that we're likely to use

	def lower(self):
		return self.__class__(self.str.lower(), backslash=self._backslash)

	def split(self, *args):
		"""
		Same as str.split, but returns a {0} instance.
		Use {0}.splitstr to get a string back.
		""".format(NAME)

		# Note: ``str.split`` and ``os.path.split`` do different things, so it's a
		# little unintuitive what this method actually does. However, the user may
		# try to split a Path object thinking that it's a string, so making this
		# the equivalent of ``str.split`` is probably the safest.

		return _base(self).split(*args)

	def splitstr(self, splat):
		return [self.__class__(p, backslash=self._backslash)
		        for p in _base(self).split(splat)]

	@property
	def fslash(self):
		"""Return a new path with forward slashes"""
		return self.__class__(self, backslash=False)

	@property
	def bslash(self):
		"""Return a new path with backslashes"""
		return self.__class__(self, backslash=True)

	def replace(self, str1, str2):
		'''Replace first string with second in path. Returns a new path object.'''
		pth = unicode(self).replace(str1, str2)
		if str2 in ('/', '\\'):
			bs = self._options.bs_preserve
		else:
			bs = self._backslash
		return self.__class__(pth, backslash=bs)

	@property
	def url(self, backslash=False):
		"""
		Property: returns {0} as a ``file://`` string, for display in web browsers. ::

		  >>> {0}('c:/dir/dir2/file.txt').url
		  u'file:///c:/dir/dir2/file.txt'
		""".format(NAME)
		import urllib
		return 'file:///' + urllib.quote(self)

	############################################################################

	# splitting paths
	def ___splitting_paths(self): pass

	def splitall(self, stripFirstSlash=(os.name=='nt'), windows=True): # AbstractPath
		r""" Return a list of the path components in this path.

		The first item in the list will be a path. Its value will be either
		os.curdir, os.pardir, empty, or the root directory of this path (for
		example, '/' or 'C:\\'). The other items in the list will be strings.

		path.joinpath(*result) will yield the original path. ::

		  >>> Path('s:/scripts/qScripts').splitall()
		  [Path(u's:/'), u'scripts', u'qScripts']

		When passing relative paths or unc paths on Windows, first returned
		item will be the unc drive or directory, not just a slash.::

		   >>> Path(r'\dir1\dir2').splitall()
		   [Path(u'dir1'), u'dir2']
		   >>> Path(r'\\networkdrive\dir1\dir2').splitall()
		   [Path(u'\\\\networkdrive'), u'dir1', u'dir2']

		To force same results on Linux as on Windows, pass ``windows=True``
		"""
		parts = []
		loc = self
		while loc != os.curdir and loc != os.pardir:
			prev = loc
			if windows:
				# Force Linux to split unc paths the same way as on Windows
				# NOT TESTED!
				loc, child = ntpath.split(prev)
			else:
				loc, child = os.path.split(prev)
			if loc == prev:
				break
			parts.append(child)
		parts.append(loc)
		parts.reverse()

		# handle unc
		if (os.name=='nt') and (parts[0]=='//' or parts[0]=='\\\\'):
			parts2 = [parts[0]+parts[1]]
			parts2 += parts[2:]
			parts = parts2
		elif stripFirstSlash and (parts[0]=='/' or parts[0]=='\\' or parts[0]==''):
			# If path starts with slash and this is Windows and it isn't UNC, we don't
			# want root to just be the slash. Oh no Sir, we don't.
			parts = parts[1:]
		return parts

	def splitpath(self):
		"""``os.path.split``: Returns (p.parent, p.name). ::

		  >>> Path('c:/dir1/dir2/file.txt').split()
		  (Path(u'c:/dir1/dir2'), u'file.txt')
		"""
		# TODO 2015-04-12 - This is the same as os.path.split, confusing - but better if Path.split act like str.split
		parent, child = os.path.split(self)
		return self.__class__(parent, backslash=self._backslash), child

	if hasattr(os.path, 'splitunc'):
		def splitunc(self):
			unc, rest = os.path.splitunc(self)
			return self.__class__(unc, backslash=self._backslash), rest

		def _get_uncshare(self):
			unc, r = os.path.splitunc(self)
			return self.__class__(unc, backslash=self._backslash)

		uncshare = property(
			_get_uncshare, None, None,
			""" The UNC mount point for this path.
		This is empty for paths on local drives. """)

	def splitext(self):
		""" p.splitext() -> Return (p.stripext(), p.ext).

		Split the filename extension from this path and return
		the two parts.  Either part may be empty.

		The extension is everything from '.' to the end of the
		last path segment.  This has the property that if
		(a, b) == p.splitext(), then a + b == p.
		"""
		filename, ext = os.path.splitext(self)
		return self.__class__(filename, backslash=self._backslash), ext

	# -------------------------------------------------------------------------

	def splitroot(self): # AbstractPath
		'''Split a path into root and remainder.

		This has NOT been tested propert on Linux. ::

		  >>> Path('c:/foo').splitroot()
		  (Path('c:'), '/foo')
		  >>> Path('//server/shared_folder/foo').splitroot()
		  (Path('//server/shared_folder'), '/foo')
		  >>> Path('').splitroot()
		  ('', '')
		  >>> Path('.').splitroot()
		  ('', '.')
		  >>> Path('/foo/bar').splitroot()
		  ('', Path('/foo/bar'))
		  >>> Path('/foo').splitroot()
		  ('', Path('/foo'))
		  >>> Path('foo').splitroot()
		  ('', Path('foo'))

		We have kept the standard splitdrive command as ``Path.splitdrive`, to
		avoid changing the behaviour of the standard function, even though
		they overlap.
		'''
		# FIXME: Maybe raise Exception if path cannot be split, unlike `os.path.splitdrive`
		#        which just returns '' as the first element.
		if os.name!='nt':
			raise NotImplementedError('Never tested on Linux')
		sep = '\\' if '\\' in str(self) else '/'
		if str(self)=='':
			return ('', '')
		elif str(self)=='.':
			return ('', '.')
		elif self.startswith(sep+sep):
			root, rest = ntpath.splitunc(self) # py3 fail
		elif self[0].isalpha() and self[1]==':':
			root, rest = self[:2], self[2:]
		else:
			root, rest = os.path.splitdrive(self)
		if root:
			return self.__class__(root, backslash=self._backslash), rest
		else:
			return root, self.__class__(rest, backslash=self._backslash)

	def splitnum(self, numstring='', join=False):
		# todo 2015-05-20: Deal with tar.gz, ass.gz
		if self=='':
			raise ValueError('empty path')
		splat = _pathstr.splitnum(self, numstring, join)
		if splat==['','','']:
			return (splat,'')[join]
		if join:
			return self.__class__(splat, backslash=self._backslash)
		return [self.__class__(splat[0], backslash=self._backslash),
		        splat[1], splat[2]]
	splitnum.__doc__ = _pathstr.splitnum.__doc__

	def ___misc(self):
		'''Just a helper for easier IDE navigation, okay?'''
		pass

	def equal(self, other, ignore_slash=None, ignore_case=None, secret=''):
		'''Compares two path strings and returns True if they point to the same file/dir.

		* Disregards differences in slashes.
		* Case insensitive on Windows, unless case is True.
		* Case sensitive on Posix, unless case is ``False``.
		* TODO: compare unc and drive letters
		'''
		# We may want to change how a couple of these methods work,
		# so just some extra debug stuff to help us locate all usages
		_stupid_deprecation_checker('equal', secret)
		first = unicode(self)
		second = unicode(other)

		if ignore_case or (ignore_case is None and self._options.equal_ignore_case):
			first, second = first.lower(), second.lower()

		if ignore_slash or (ignore_slash is None and self._options.equal_ignore_slash):
			first  = os.path.normpath(first ).replace('\\','/')
			second = os.path.normpath(second).replace('\\','/')
			first  = [f for f in first.split('/' ) if f]
			second = [s for s in second.split('/') if s]

		return first == second
	_path_equal = lambda slf, *x, **xx: slf.equal(secret='foobarf', *x, **xx)

	def exactly(self, other, secret=''):
		_stupid_deprecation_checker('exactly', secret)
		return unicode(self) == unicode(other)
	_path_exactly = lambda slf, *x, **xx: slf.exactly(secret='foobarf', *x, **xx)

	def contains(self, other, ignore_case=None, secret=''):
		r"""Checks if ``other`` is part of ``self``, Disregards back/forward slash and case: ::

		   >>> 'c:/program' in 'C:\\Program Files'
		   False
		   >>> {0}('C:\\Program Files').contains('c:/program')
		   True
		""".format(NAME)
		_stupid_deprecation_checker('contains', secret)

		first = unicode(self).replace('\\', '/')
		if str(other) not in ('/', '\\'):
			second = unicode(other).replace('\\', '/')

		if ignore_case:
			first, second = first.lower(), second.lower()

		return second in first
	_path_contains = lambda slf, *x, **xx: slf.contains(secret='foobarf', *x, **xx)

	def insert(self, string, first=False):
		'''Inserts given text at beginning or end (default) of file name.
		Returns new path object.
		'''
		if first:
			return self.__class__(self.parent / string + self.name, backslash=self._backslash)
		name, ext = self.splitext()
		return self.__class__(name + string + ext, backslash=self._backslash)

	#@classmethod
	def fnmatch(self, pattern, case=None, img=False, vid=False, pth=''):
		"""
		Return True if name matches the given pattern. ::

		  *       matches everything
		  ?       matches any single character
		  [seq]   matches any character in seq
		  [!seq]  matches any char not in seq

		Performs match on ``self``. To  pass a filename
		to match on, like with the default fnmatch command, use ``pth``. ::

		  >>> {0}('hello.py').fnmatch('*.py')
		  True
		  >>> {0}().fnmatch('*.py', pth='hello.py')
		  True
		  >>> import fnmatch
		  >>> fnmatch('hello.py', '*.py')
		  False

		TODO: Follow {0} or fnmatch

		Pattern may be passed as ``str`` or as ``list`` of several patterns to match
		against: ::

		  >>> {0}('hello.txt').fnmatch(('*.py', '*.txt'))
		  True

		Use ``case`` if match *must* be (or not be) case sensitive. Default is same
		as os default; case insensitive on Windows, case sensitive on Linux.

		If ``img``, matches against default list of image file extensions:
		*png jpg exr dpx psd png tif tga gif iff*

		If ``vid``, matches against default list of movie file extensions:
		*mov avi mp4 mpg mpeg mkv*
		""".format(NAME)
		import fnmatch
		pth = pth or self

		if isinstance(pattern, basestring):
			pattern = [pattern] # make tuple

		if img:
			for x in 'png jpg jpeg exr dpx psd png tif tiff tga gif iff'.split(' '):
				pattern.append('*.'+x)
		if vid:
			for x in 'mov avi mp4 mpg mpeg mkv'.split(' '):
				pattern.append('*.'+x)

		for pat in pattern:
			if '*' not in pat and '?' not in pat and '[' not in pat:
				# oh for crying out loud, lets just do a quck hack here
				# We'll just assume the monkey is matching a file extension
				if pat.startswith('.')\
				   or pat in ('png jpg exr dpx psd png tif tiff tga gif mov avi '
				              'mp4 mpg mpeg mkv doc txt ma mb nk'):
					pat = '*'+pat
				else:
					raise ValueError('No wildcards provided for fnmatch string - *?[]')

			# do match
			if case:
				if fnmatch.fnmatchcase(pth, pat):
					return True
			elif case is False:
				if fnmatch.fnmatch(pth.lower(), pat.lower()):
					return True
			elif fnmatch.fnmatch(pth, pat):
				return True

		return False

	@property
	def filetype(self):
		ext = self.ext[1:].lower()
		if ext in FILETYPES_MOVIE:
			return 'movie'
		if ext in FILETYPES_IMAGE:
			return 'image'
		if ext in FILETYPES_DOCUMENT:
			return 'document'
		if ext in ('ma mb fbx blend obj ass 3ds max bvh c4d dae dxf lwo lws mud ztl'):
			return '3d'
		return ''

	# The rest of this class is mainly from Orendorff

	def __getattr__(self, key, value=None):
		# This doesnt work with hasattr, at least not on py3
		# Lets just be nice and allow usage of some standard os.path functions.
		if key=='dirname':
			return self.parent
		if key=='basename':
			return self.name

		raise AttributeError("%s has no attribute or method named '%s'" % (NAME, key))

	@classmethod
	def cwd(cls):
		""" Return the current working directory as a path object. """
		return cls(_getcwd())

	# --- Operations on path strings.

	isabs = os.path.isabs
	def abspath(self):
		'''``os.path.abspath`` - Return the absolute version of a path.'''
		return self.__class__(os.path.abspath(self), backslash=self._backslash)
	absolute = abspath

	def expanduser(self):
		'''``os.path.expanduser``
		Expand ~ and ~user constructs, eg $HOME.'''
		return self.__class__(os.path.expanduser(self), backslash=self._backslash)

	def expandvars(self):
		return self.__class__(os.path.expandvars(self), backslash=self._backslash)

	def glob(self, pattern):
		""" Return a list of path objects that match the pattern.

		pattern - a path relative to this directory, with wildcards.

		For example, path('/users').glob('*/bin/*') returns a list
		of all the files users have in their bin directories.
		"""
		import glob
		cls = self.__class__
		return [cls(s, backslash=self._backslash)
		        for s in glob.glob(_base(self / pattern))]

	def isunc(self):
		return (self.startswith('\\\\') or self.startswith('//')) and ':' not in self

	@property
	def mac(self):
		"""Qvisten hack, convert a drive letter or unc path to a Mac compatible path"""
		path = unicode(self).replace('\\', '/')
		for windowsPath in ('S:/', '//storage/pipeline', '//storage.qvisten.no/pipeline'):
			if windowsPath in path:
				path = path.replace(windowsPath, '/Volumes/pipeline/')
		return self.__class__(path, backslash=False)


#-------------------------------------------------------------------------------
#-------------------------------------------------------------------------------
#-------------------------------------------------------------------------------
#-------------------------------------------------------------------------------

class Path(PathStr):

	def exists(self):
		return os.path.exists(self)

	def isdir(self):
		'''``os.path.isdir``. True if path is a directory.'''
		return os.path.isdir(self)

	isfile = os.path.isfile
	islink = os.path.islink
	ismount = os.path.ismount

	if hasattr(os.path, 'samefile'):
		# Supposedly available in Python 3 on Windows
		# Python 2: http://timgolden.me.uk/python/win32_how_do_i/see_if_two_files_are_the_same_file.html
		samefile = os.path.samefile
	else:
		if _windows:
			samefile = _windows.samefile

	if hasattr(os, 'access'): # todo: linux only?
		def  access(self, mode):
			"""``os.access`` - Return true if current user has access to this path.

			mode - One of the constants ``os.F_OK``, ``os.R_OK``, ``os.W_OK``, ``os.X_OK``
			"""
			return os.access(self, mode)

	def stat(self):
		"""
		`os.stat` - Perform a `stat()` system call on this path.
		Returns a `os.stat_result` object. https://docs.python.org/3/library/stat.html
		"""
		return os.stat(self)

	def lstat(self):
		""" Like path.stat(), but do not follow symbolic links. """
		return os.lstat(self)

	def get_owner(self):
		r""" Return the name of the owner of this file or directory.

		This follows symbolic links.

		On Windows, this returns a name of the form 'DOMAIN\\User Name'.
		On Windows, a group can own a file or directory.
		"""
		# TODO: Deprecate?
		if os.name == 'nt':
			try:
				import win32security
			except:
				raise Exception("%s.owner requires win32all to be installed" % NAME)
			desc = win32security.GetFileSecurity(
				self, win32security.OWNER_SECURITY_INFORMATION)
			sid = desc.GetSecurityDescriptorOwner()
			account, domain, typecode = win32security.LookupAccountSid(None, sid)
			return domain + u'\\' + account
		else:
			try:
				import pwd
			except:
				raise Exception("%s.owner is not implemented on this platform." % NAME)
			st = self.stat()
			return pwd.getpwuid(st.st_uid).pw_name

	owner = property(
		get_owner, None, None,
		""" Name of the owner of this file or directory. """)

	# --- Modifying operations on files and directories
	#set_time = utime # linux only?

	if os.name!='nt':
		def chmod(self, mode):
			'''Change the access permissions of a file. Unix only.'''
			os.chmod(self, mode)

	### chown  # linux only?

	if _NAV:
		def _RENAME_________________________(self): pass

	# TODO: combine move, rename, mkdir, mkfile error handling
	def rename(self, new, remove_existing=False):
		'''Renames and/or moves file.

		When ``new`` is only the filename, the file will be put in the current
		working directory. Use ``renamefile`` to only alter the filename.

		TODO: Save renamed file where it already is. Check if ``new`` is a dir path or just a filename
		TODO: Compare to renames
		TODO: working dir
		TODO: Try to detect error if user is only passing name?
		'''
		if remove_existing and os.path.exists(new):
			# Raise if renaming to a path that is already a folder - to prevent accidental folder deletion
			if os.path.isdir(new):
				raise OSError('A folder with the same name already exists')
			os.remove(new)

		if os.path.dirname(new): # not if new is in current working dir
			self.mkdir(os.path.dirname(new))

		os.rename(self, new) # todo: OS.error doesn't include dir name
		return self.__class__(new, backslash=self._backslash) #jj

	def renamefile(self, new, remove_existing=False):
		"""
		Changes a file name, without moving it. Use ``rename()``
		with full path to target file if you also want to move it. """
		return self.rename(self.parent + '/' + new, remove_existing)

	def renames(self, new):
		"""
		Super-rename; create directories as necessary and delete any left
		empty.  Works like rename, except creation of any intermediate
		directories needed to make the new pathname good is attempted
		first.  After the rename, directories corresponding to rightmost
		path segments of the old name will be pruned way until either the
		whole path is consumed or a nonempty directory is found.

		Note: this function can fail with the new directory structure made
		if you lack permissions needed to unlink the leaf directory or
		file.
		"""
		os.renames(self, new)
		return self.__class__(new, backslash=self._backslash)

	def move_to(self, destination_dir, mkdir=True):
		'''Move self to given folder.

		This is *not* the same as the standard ``os.rename`` command in that we
		`*only* pass the target directory, not the file name as well. Use
		``{0}.rename`` for that.

		TODO: working dir
		'''.format(NAME)
		# TODO: maybe option to skip mkdir and test. Or just use rename
		destination = destination_dir + '/' + self.name
		destination = self.__class__(destination, backslash=self._backslash)
		if destination.name == self.name and os.path.isdir(destination):
			raise Exception(
				"Cannot copy a file into a folder with the same name as the file itself."
				" Use '%s.copy()' to do this." % NAME
			)

		if mkdir:
			destination_dir = self.__class__(destination_dir, backslash=self._backslash) # make path
			destination_dir.mkdir()
		rename = self.__class__('%s/%s' % (destination_dir, os.path.basename(self)),
		                        self._backslash)
		# tododo? Handle The process cannot access the file because it is being used by another process
		# tododo? Ignore Thumbs.db errors?
		os.rename(self, rename)
		return rename

	# --- Create/delete operations on directories

	def rmdir(self):
		os.rmdir(self)

	def removedirs(self):
		"""os.removedirs(path)

		Super-rmdir; remove a leaf directory and all empty intermediate
		ones.  Works like rmdir except that, if the leaf directory is
		successfully removed, directories corresponding to rightmost path
		segments will be pruned away until either the whole path is
		consumed or an error occurs.  Errors during this latter phase are
		ignored -- they generally mean that a directory was not empty.

		rmdir and removedirs are REALLY stupid, man.

		"""
		os.removedirs(self)

	# --- Modifying operations on files
	"""
	def touch(self):
		'''Set the access/modified times of this file to the current time.'''
		fd = os.open(self, os.O_WRONLY | os.O_CREAT, 0666) # py3 incmpatible
		os.close(fd)
		os.utime(self, None)
		return self #jj
	"""

	if hasattr(os, 'startfile'):
		# windows only. TODO: whats the linux equivalent
		def startfile(self):
			try:
				os.startfile(self)
			except WindowsError as err:
				# See if this is an UNC path with forward slashes.
				# If so, switch to backslashes and try again
				if self.startswith('//'):
					os.startfile(self.bslash)
				else:
					raise err
			return self

		load = startfile

	def selectfile(self):
		if sys.platform == 'darwin':
			import subprocess
			subprocess.Popen(r'open -R "%s"' % self, shell=True)			
		elif not os.name=='nt':
			warn('The selectfile command is Windows only')
			# dbus-send --session --dest=org.freedesktop.FileManager1 --type=method_call /org/freedesktop/FileManager1 org.freedesktop.FileManager1.ShowItems array:string:"file://foo/bar/" string:""
			return
		if self.exists():
			import subprocess
			subprocess.Popen(r'explorer /select, "%s"' % self.bslash)
		else:
			raise OSError(self.bslash+' not found')
		return self

	if _NAV:
		def _CREATE_DELETE__________________(self): pass

	def mkdir(self, newdir=None):
		'''
		Create directory, including missing hierarchy above it.

		http://code.activestate.com/recipes/82465/

		* Already exists, silently complete
		* Regular file in the way, raise an exception
		* Parent folder(s) missing, make them as well

		Returns path object.

		TODO: fix disk warning with UNC paths
		'''
		newdir = newdir and newdir or self
		if os.path.isdir(newdir):
			return self
		elif os.path.isfile(newdir):
			raise OSError("A file with the same name already exists (%s)." % newdir)
		else:
			head, tail = os.path.split(newdir) # Fixme: Fails if path is c:/ etc
			if head and not os.path.isdir(head):
				# DIE IF NO DRIVE!
				if head in ('//', r'\\'):
					raise Exception("Missing drive: "+self.drive)
				if head.endswith(':'):
					raise Exception("Missing drive: "+self.drive)
				self.mkdir(head)
			if tail:
				os.mkdir(newdir)
		# TODODODODODODO: Return NEW PATH
		return self

	def mkfile(self, name='', overwrite=False, errors='warn', mkdir=True, ignore_exists=False):
		'''Creates ``self`` as a file.

		Creates directory path to file if it doesn't exist and ``mkdir`` is True (default).

		If file already exists and ``ignore_exists`` (default False), prints
		warning and pretends everything is okay.
		'''
		# mkdir 25/23 seconds for 16 000 files

		if name:
			file_ = self / name
		else:
			file_ = self

		if file_.exists():
			if os.path.isdir(file_):
				raise OSError(("A directory named '%s' already exists; "
				               "cannot create file.") % file_.name)
			if overwrite is False and ignore_exists is False:
				if errors=='strict':
					raise OSError(file_+' exists')
				if errors=='warn':
					print(file_+' exists. No new file created.')
				return file_
		try: # todo 2014-10-16: inner exception never gonna raise
			if mkdir:
				file_.mkdir(file_.parent)
			try:
				f = open(file_, 'w')
				f.close()
			except Exception as err:
				if os.path.isdir(file_): # duplication
					raise OSError('A directory named %s already exists' % file_.name)
		except:
			return None
		return file_

	def delete(self, errors='strict'):
		'''Combines ``remove`` (delete file) and rmtree (delete folder, including subfolders).
		TODO: Recursive delete if error
		'''
		try:
			if os.path.isdir(self):
				self.rmtree()
			else:
				self.remove()
		except Exception as err:
			if errors=='warn':
				print('Fuck no %s' % self)
			elif errors=='ignore':
				pass
			else:
				raise err
		return True

	def remove(self, errors='strict'):
		'''Remove file.

		Returns True if successful (or file didn't exist in the first place),
		Raise if failed, unless ``errors`` is 'warn' or 'ignore'.

		:TODO: Error handling'''
		if os.path.isdir(self):
			raise OSError('Use rmdir on directories')
		if not os.path.exists(self):
			return True
		try:
			os.remove(self)
			return True
		except Exception as err:
			if errors=='strict':
				raise err
			if errors=='warn':
				print('Failed to remove %s' % self)
			return False

	def rmtree(self, parents=False):
		'''Recursively delete a directory, including its subfolders, with ``shutil.rmtree`` .

		http://docs.python.org/library/shutil.html#shutil.rmtree

		Returns ``None`` if directory doesn't exist; True if remove succeeded.

		If ``parents``, ill remove any empty folders above ``self`` as well.
		'''
		if not self.exists():
			return None
		if os.path.isfile(self):
			os.remove(self)
		import shutil
		shutil.rmtree(self)

		if not parents:
			return
		p = self.parent
		while p:
			try:
				os.rmdir(p)
			except os.error:
				break
			p = p.parent

		return True


	###########################################################################

	if _NAV:
		def _COPY___________________________(self): pass

	def copy_to(self, destination_dir, **kwargs):
		'''Same as `copy``, except it takes the target directory as argument;
		excluding the file name.'''
		destination = destination_dir + '/' + self.name
		destination_dir = self.__class__(destination_dir)
		if 'dev' in __file__.lower():
			if destination_dir.name == self.name and '.' in self.name and os.path.isfile(self):
				raise Exception(
					"Cannot copy a file into a folder with the same name as the file itself."
					" Use '%s.copy()' to do this." % NAME
				)

		return self.copy(destination, **kwargs)

	def copy(self,
	         destination = '',
	         copy2 = True,
	         errors = 'strict',
	         verbosity = 0,
	         skip_existing = False,
	         overwrite = False,
	         overwrite_older = False,
	         rename = False,
	         rename_existing = False):
		"""
		Copy a file. Same as shutil.copy2, but has different options when target exists.

		:param path destination:
		  Where to copy file to.
		:param bool copy2:
		  Copies all stat info (created/modified date etc). Default True.
		:param str errors:
		  How to handle errors. *'strict', 'warn', 'ignore'*. Default: *'strict'*
		:param bool overwrite:
		  Overwrites destination file if it already exists. Default False.
		:param bool overwrite_old:
		   Overwrites destination file if it exists *and* is older. Default False.
		:param bool rename: ``bool``
		  If file with the same name exists in the target location, rename the one
		  being copied.
		:param bool rename_existing: ``bool``
		  If file with the same name exists in the target location, rename the one
		  in the target location.
		:param bool rename_source:
		  If file with the same name exists in the target location, rename the one
		  being copied.
		:Return: ``{}(destination)``
		  Destination path object if all went well. None if copy failed.
		:todo:
		   Use win32
		:todo: fix for ``self.__cls__.copy()``
		""".format(NAME)

		if not destination:
			raise ValueError("'Must pass 'destination'")

		if not isinstance(destination, self.__class__):
			destination = self.__class__(destination, backslash=self._backslash) # probably don't need this

		if verbosity:
			print('COPY %s\n  to %s' % (self, destination))

		if os.path.isdir(destination):
			raise OSError('A folder with the name %s already exist' % destination)

		# If target file exists and we want to overwrite it, do that *after* copy
		# operation finishes, so that we don't end up deleting the existing target
		# file and then have the copy fail. Same goes for renaming existing target file
		# Note: If temp file already exists from previous round, shutil will simply
		# overwrite it, so we don't need to worry about that here.
		target_delete_old = False
		target_rename_old = False

		if os.path.exists(destination):
			if skip_existing:
				return self
			if rename_existing:
				# Schedule the existing target file to be renamed (we do this once the copying is done)
				if verbosity==2:
					print('    destination exists; rename old')
				target_rename_old = True

			elif rename:
				# Automatically rename the new item we're copying
				destination = self.__class__(
					self._copy_autoRename(destination),
					backslash=self._backslash
				)

			else:
				compare_age = self._copy_compare(destination)

				if compare_age=='destination same':
					# source and dest are identical; nothing more to do.
					if verbosity==2:
						print('    destination exists and is same age; abort')
					# Return destination even if it exists, since the end result is tye
					# sam as if we'd copied it
					return destination

				if not overwrite and not overwrite_older:
					raise OSError('Target exists')

				if compare_age=='destination newer' and not overwrite:
					raise OSError('A newer file with the same name exists in the target destination')

				elif overwrite or (overwrite_older and compare_age=='destination older'):
					# Schedule old file to be deleted
					target_delete_old = True

				else:
					raise OSError('Target exists')

		if not os.path.exists(os.path.dirname(destination)):
			if verbosity==2:
				print('    create parent folder')
			self.mkdir(destination.parent)

		return self._do_copy(destination, copy2,
		                     target_delete_old, target_rename_old, verbosity)


	def _do_copy(self, destination, copy2, target_delete_old, target_rename_old, verbosity=0):
		import shutil

		dest_renamed = ''
		if target_delete_old or target_rename_old:
			# target file already exists. rename old target file before copy
			# operation,then delete it after copy. This is so we don't loose the target
			# file if the copy operation fails.
			dest_renamed = self.__class__(
				destination, backslash=self._backslash
				).append_date() # type: Path
			i = 1
			while dest_renamed.exists():
				splat = dest_renamed.splitext()
				dest_renamed = self.__class__(
					'%s (%s)%s' % (splat[0], i, splat[1]), backslash=self._backslash
				)

			try:
				destination.rename(dest_renamed)
			except Exception as err:
				print('Copy operation failed:\nSource: %s\nTarget: %s' % (self, destination))
				raise err

		copy_result = self._do_copy_shutil(copy2, shutil, destination)

		if isinstance(copy_result, Exception) and (target_rename_old or target_delete_old):
			# Copy failed. The target file existed and has been temporarly renamed
			# Rename it back
			rename_error = None
			try:
				dest_renamed.rename(destination)
			except Exception as rename_error:
				error = (
			        'The copy operation failed. A file already existed in',
			        "the target location. This was renamed to '%s', but " % dest_renamed.name,
			        "renaming it back failed. You'll have to clean up this mess manually.",
			        "Copy error: %s - %s" % (copy_result.__class__.__name__, str(copy_result)),
			        "Rename error:  %s - %s" % (rename_error.__class__.__name__, str(rename_error))
			    )
				print('\n'.join(error))
				raise rename_error
			target_delete_old = False
			dest_renamed = None
			if rename_error:
				## okay, we managed to rename it back. Now raise the original exception
				raise(rename_error)

		if target_delete_old:
			# The original file in the target location was renamed before the copy; now delete it
			try:
				dest_renamed.remove()
			except Exception as err:
				# Deleting the original file. This is annoying but not critical
				print('\n'.join(('Copy succeeded. A file already existed in the target location. '
			           "This was renamed to '%s', but " % dest_renamed.name,
			           "deleting it after the copy operation failed."
			           "Please remove this file manually")))

		if isinstance(copy_result, Exception):
			##print('\nFailed to copy\n%s\nto\n%s\n'  % (self, destination)+\
			##      copy_result.__class__.__name__ + ': ' + str(copy_result) )
			raise copy_result

		return destination

	def _do_copy_shutil(self, copy2, shutil, destination):
		shutil_copy = [shutil.copy, shutil.copy2][copy2]

		# todo: Deal with speed of shutil, buffer size
		# http://blogs.blumetech.com/blumetechs-tech-blog/2011/05/faster-python-file-copy.html

		try:
			shutil_copy(self, (destination + '-COPY_TEMP'))
			copy_result = True
			# Copy sucessful - Rename the copied file to its proper name
			self.__class__(destination + '-COPY_TEMP').rename(destination)
		except Exception as err:
			copy_result = err
		return copy_result

	def _copy_autoRename(self, f, prefix=''):
		i = 1
		name, ext = os.path.splitext(f)
		while 1:
			if prefix:
				newname = name + '_' + prefix+ '_' + str(i).zfill(3) + ext
			else:
				newname = name + '(' + str(i).zfill(3) + ')' + ext
			if not os.path.exists(newname):
				return newname
			i+=1

	def _copy_compare(self, destination):
		# todo: same, older, newr, what to do with which
		if self.same(destination):
			return 'destination same'
		if self.older(destination):
			return 'destination newer'
		elif self.newer(destination):
			##print('\nDestination file is older\n\t%s\n\t%s\n\t%s\n\t%s'\
			##	   % (self.slash(), self.date().modified,
			##		  destination.slash(), destination.date().modified))
			return 'destination older'
		else:
			if os.path.getsize(self) == os.path.getsize(destination):
				return 'destination same'
			else:
				raise NotImplementedError

	###########################################################################

	if _NAV:
		def _STAT_DATE____________________(self): pass

	def older(self, other):
		'''Compares ``self`` with another path; returns True if ``self`` is same
		age or older.

		Returns:

		* True if file is newer.
		* False if age is same or source is older.
		* None if either file is missing.

		DEPRECATEd:

		* -1 if self doesn't exist;
		* -2 if other doesn't.
		* -3 if age is same.

		**This is a mess. True if older, done**
		'''
		'''
		Note: When unittesting by creating two files right after another, the time
		difference is so small that Python think they're the same age. You must
		insert time.sleep(0.01) for there to be enough difference.
		'''
		# tested feb 2012

		if not os.path.exists(self):
			return None
		if not os.path.exists(other):
			return None
		stat_self = os.stat(self)[8]
		stat_othr = os.stat(other)[8]

		return stat_self < stat_othr


	def newer(self, other, prnt=False):
		'''Compares age of current path with another one.

		Returns:

		* True if ``self`` is newer or ``other`` doesnt exist. **work on this**
		* False if ``other`` is newer.
		* None if age is same or ``self`` doesn't exist.
		'''
		#if not os.path.exists(other) or not self.exists():
		#	return None
		#return os.stat(self)[8] > os.stat(other)[8]  and True or False
		if self.same(other):
			return False

		older = self.older(other)

		if older is True:
			return False
		if older is False:
			return True
		return None

	def same(self, other, date=True, size=True, content=False):
		'''Compares two files to see if second is dupe of first.

		.. note::
		   This compares the actual files, regardless of naming and path.
		   To compare two path strings to see if they point to the same item,
		   use |equal|.
		'''
		if not os.path.exists(self) or not os.path.exists(other):
			return False

		if date and os.stat(self)[8] != os.stat(other)[8]:
			return False

		# Test size as well. Note that if files are same date but different size,
		# it's quite possible that the smaller files is the result of an aborted copy
		# of the larger file.
		if size and os.path.getsize(self) != os.path.getsize(other):
			return False

		# Compare content. This is slow, so it's off by default
		if content and self._bytes() != self.__class__(other)._bytes():
			return False

		return True

	def created(self):
		'''``os.path.getctime`` - Return creation time of the file as a TimeFloat object.

		Call with ``p.created().datetime``, ``p.created().str`` etc for different
		date formatting. See :class:`~qshot.lib.helpers.TimeFloat` for details.
		'''
		return TimeFloat(os.path.getctime(self))

	def accessed(self):
		"""``os.path.getatime`` - Return last access time of the file as a
		:class:`~qshot.lib.helpers.TimeFloat` object. """
		return TimeFloat(os.path.getatime(self))

	def modified(self):
		"""``os.path.getmtime`` - Return creation time of the file as a
		:class:`~qshot.lib.helpers.TimeFloat` object. """
		return TimeFloat(os.path.getmtime(self))

	###########################################################################

	if _NAV:
		def _STAT_SIZE____________________(self): pass

	def size_bytes(self):
		return os.path.getsize(self)

	def size_kb(self):
		size = os.path.getsize(self)
		return round(size / float((2**20) / (2**10)), 2) # division!

	def size(self, kb=True, mb=False, gb=False):
		print('warning: size() deprecated') # breakpoint 2015-09-02
		return _pathstr.size(self, kb, mb, gb)

	def size_pretty(self, size=None):
		'''Returns file size formatted as ``14kb``, ``2mb``, etc.'''
		return _pathstr.size_pretty(self, size)

	def append_date(self, now=False, separator='_', format='%Y-%m-%d_%H.%M.%S', date_of='', **kwargs):
		"""
		Appends date to file name (current time or modified date).

		:param now: ``bool``
		   Uses current date/time if True. Use file's modified date if False.
		   Default is False.
		:param date_of: ``path``
		   Use another file's modified date.
		:param separator: ``str``
		   Separator between file name and date string. Default ``'__'``
		:param format: ``str``
		   Format of date. Default: ``%Y-%m-%d_%H.%M.%S`` (1898-08-22_16.07.41)
		"""
		if not self.exists() and not date_of and not now:
			warn('append_date: File not found - using current time for date (%s)' % self)
			now = True
		if now:# or not os.path.exists(self):
			datestr = datetime.datetime.now().strftime(format)
		else:
			modified = (
				self.__class__(date_of).modified().datetime
				if date_of
				else self.modified().datetime
			)
			datestr = modified.strftime(format)
		new_name =  self.splitext()[0] + separator + datestr + self.ext
		return self.__class__(new_name, backslash=self._backslash)


	###########################################################################

	if _NAV:
		def _READ_WRITE________________(self): pass

	def write(
		    self,
		    data = '',
		    encoding = None,
		    errors = 'strict',
		    linesep = os.linesep,
		    append = False,
		    pickle = None
		):
		'''Writes data to file.

		If ``pickle`` is ``True``, writes file with cPickle.
		'''
		if pickle:
			from qshot.qsix import cPickle

			# Make parent dir and open file.
			mode = 'wb' if sys.version_info.major==3 else 'w'
			if self.parent:
				self.mkdir(self.parent)
				FILE = open(self, mode)
			else: # self is just the file name
				FILE = open(self.cwd() / self, mode)

			cPickle.dump(data, FILE)
			FILE.close()

		elif isinstance(data, list) or isinstance(data, tuple):
			self.write_lines(data, encoding, errors, linesep, append)
		else:
			self.write_text(data, encoding, errors, linesep, append)

		return self

	def open(self, mode='r'):
		""" Open this file. Creates the file if it doesnt exist. Returns a file object. """
		#from qshot import RAISE_HELL
		#RAISE_HELL('This is just SO deprecated, you lazy bastard')
		if os.path.isdir(self):
			raise Exception("'%s' is a directory. Cannot write." % self)
		if not os.path.exists(self):
			self.mkfile()
		if _PY3:
			return open(self, mode)
		else:
			return file(self, mode) # type: ignore

	def _bytes(self):
		""" Open this file, read all bytes, return them as a string. """
		f = self.open('rb')
		try:
			return f.read()
		finally:
			f.close()
			return False

	def write_bytes(self, bytes, append=False):
		""" Open this file and write the given bytes to it.

		Default behavior is to overwrite any existing file.
		Call p._write_bytes(bytes, append=True) to append instead.
		"""
		if append:
			mode = 'ab'
		else:
			mode = 'wb'
		f = self.open(mode)
		try:
			f.write(bytes)
		finally:
			f.close()

	def read(self, encoding='utf-8', errors='strict', secondary_encoding='iso-8859-1',
	         pickle=False, clean_linebreaks=False):
		'''
		Read file contents and return as unicode.

		.. note::
		   ``'\\r\\n'`` and ``'\\r'`` are automatically translated to ``'\\n'``.

		:param str encoding:
		  The Unicode encoding (or character set) of the file. If ``None``, the
		  contents are returned as an 8-bit ``str``. Default is *utf-8*.
		:param str secondary_encoding:
		  Alternate encoding to use if selected ``encoding`` fails.
		  Default is *iso-8859-1* (for reading Scandinavian charaters).
		:param str errors:
		  How to handle Unicode errors. See ``help(str.decode)`` for details.
		  Options are ``strict``, ``warn``, or ``ignore``; default is 'strict'
		:param bool pickle:
		  Read the file with cpickle
		:param bool clean_linebreaks:
		  Replace all *\r* line breaks with *\n*
		'''
		if pickle:
			from qshot.qsix import cPickle
			mode = 'rb' if sys.version_info.major==3 else 'r'
			FILE = open(self, mode)
			try:
				data = cPickle.load(FILE)
			except Exception as err:
				FILE.close()
				raise err

			FILE.close()
			return data

		if encoding is None:
			# 8-bit
			f = self.open(_TEXT_MODE)
			try:
				return f.read()
			finally:
				f.close()
		else:
			# Unicode
			import codecs
			f = codecs.open(self, 'r', encoding, errors)
			# (Note - Can't use 'U' mode here, since codecs.open
			# doesn't support 'U' mode, even in Python 2.3.)
			try:
				t = f.read()
			except Exception as err:
				f.close()
				if secondary_encoding:
					f = codecs.open(self, 'r', secondary_encoding, errors)
					try:
						t = f.read()
					except Exception as err:
						f.close()
						raise(err)
			f.close()

			# todo: how much slower is replacing linebreaks on huge files?
			return (t.replace(u'\r\n', u'\n')
				    .replace(u'\r\x85', u'\n')
				    .replace(u'\r', u'\n')
				    .replace(u'\x85', u'\n')
				    .replace(u'\u2028', u'\n'))
	text = read

	def write_text(self, text, encoding=None, errors='strict', linesep=os.linesep, append=False):
		r"""
		Write the given text to this file.

		The default behavior is to overwrite any existing file; to append instead,
		call with ``append=True``.

		There are two differences between ``{0}.write_text()`` and
		``{0}._write_bytes()``: newline handling and Unicode handling. See below.

		:param str text:
		  The text to be written (``str`` or ``unicode``).
		:param str encoding:
		  The Unicode encoding that will be used.
		  This is ignored if ``text`` isn't a Unicode string.
		:param str errors:
		  How to handle Unicode encoding errors. Default is ``'strict'``. See
		  help(unicode.encode) for the options. This is ignored if ``text`` isn't a
		  Unicode string.
		:param str linesep:
		  The sequence of characters to be used to mark end-of-line. The default is
		  ``os.linesep``. You can also specify None; this leaves all newlines as they
		  are in ``text`` .
		:param bool append:
		  What to do if the file already exists. If ``True``, append to the end of
		  it; if ``False``: overwrite it.) Default ``False``.


		**Newline handling**

		``write_text`` converts all standard end-of-line sequences
		('\n', '\r', and '\r\n') to your platform's default end-of-line
		sequence (see os.linesep; on Windows, for example, the
		end-of-line marker is '\r\n').

		If you don't like your platform's default, you can override it
		using the 'linesep=' keyword argument.  If you specifically want
		``write_text`` to preserve the newlines as-is, use 'linesep=None'.

		This applies to Unicode text the same as to 8-bit text, except
		there are three additional standard Unicode end-of-line sequences:
		u'\x85', u'\r\x85', and u'\u2028'.

		(This is slightly different from when you open a file for
		writing with fopen(filename, "w") in C or file(filename, 'w')
		in Python.)


		**Unicode**

		If 'text' isn't Unicode, then apart from newline handling, the
		bytes are written verbatim to the file.  The 'encoding' and
		'errors' arguments are not used and must be omitted.

		If 'text' is Unicode, it is first converted to bytes using the
		specified 'encoding' (or the default encoding if 'encoding'
		isn't specified).  The 'errors' argument applies only to this
		conversion.
		""".format(NAME)
		# deleted line ending mess from here (926fd690e86cdc965e175541a09ac8b48e5567cc)

		bytes = None
		if isinstance(text, unicode):
			if linesep is not None:
				# Convert all standard end-of-line sequences to
				# ordinary newline characters.
				text = (text.replace(u'\r\n', u'\n')
					    .replace(u'\r\x85', u'\n')
					    .replace(u'\r', u'\n')
					    .replace(u'\x85', u'\n')
					    .replace(u'\u2028', u'\n'))
				text = text.replace(u'\n', linesep)
			if encoding is None:
				# Let's just shut up and use utf-8, rather than the system default
				encoding = self.__class__._options.default_encoding
			bytes = text.encode(encoding, errors)
		else:
			# It is an error to specify an encoding if 'text' is an 8-bit string.
			if encoding:
				raise TypeError('Encoding can only be used with unicode, not strings')
##			text = _base(text)

			if linesep is not None:
				text = (text.replace('\r\n', '\n')
					    .replace('\r', '\n'))
				bytes = text.replace('\n', linesep)

		self.write_bytes(bytes, append)
		return self

	def lines(self, encoding='utf-8', errors='strict', retain=False):
		r""" Open this file, read all lines, return them in a list.

		:param encoding: ``str``
			The Unicode encoding (or character set) of the file. Default ``utf-8``.
			If ``None``, the file is read as 8-bit characters and returned as a
			list of (non-Unicode) str objects.
		:param errors: ``str``
			How to handle Unicode errors; see help(str.decode)
			for the options.  Default is 'strict'
		:param retain: ``bool``
			If true, retain newline characters; but all newline
			character combinations ('\r', '\n', '\r\n') are
			translated to '\n'.  If false, newline characters are
			stripped off.  Default is False.

		This uses 'U' mode in Python 2.3 and later.
		"""
		if encoding is None and retain:
			f = self.open(_TEXT_MODE)
			try:
				return f.readlines()
			finally:
				f.close()
		else:
			return self.read(encoding, errors).splitlines(retain)

	def write_lines(self, lines, encoding=None, errors='strict',
		                linesep=os.linesep, append=False):
		r""" Write the given lines of text to this file.

		By default this overwrites any existing file at this path.

		This puts a platform-specific newline sequence on every line.
		See 'linesep' below.

		:param list lines:
		   A list of strings.

		:param str encoding:
		   A Unicode encoding to use.  This applies only if
		   'lines' contains any Unicode strings.

		:param str errors:
		   How to handle errors in Unicode encoding. This also applies only to Unicode strings.

		:param str linesep:
		   The desired line-ending. This line-ending is applied
		   to every line. If a line already has any standard line ending ('\r',
		   '\n', '\r\n', u'\x85', u'\r\x85', u'\u2028'), that will be stripped
		   off and this will be used instead. The default is ``os.linesep``, which is
		   platform-dependent ('\r\n' on Windows, '\n' on Unix, etc.) Specify
		   None to write the lines as-is, like file.writelines().

		:param bool append:
		   True to append lines to the file. The default is to overwrite the file.
		   Warning: When you use this with Unicode data, if the encoding of the
		   existing data in the file is different from the encoding you specify
		   with the encoding= parameter, the result is mixed-encoding data,
		   which can really confuse someone trying to read the file later.
		"""
		import sys
		if append:
			mode = 'ab'
		else:
			mode = 'wb'
		f = self.open(mode)
		try:
			for line in lines:
				is_unicode = isinstance(line, unicode)
				if linesep is not None:
					# Strip off any existing line-end and add the
					# specified linesep string.
					if is_unicode:
						if line[-2:] in (u'\r\n', u'\x0d\x85'):
							line = line[:-2]
						elif line[-1:] in (u'\r', u'\n',
							               u'\x85', u'\u2028'):
							line = line[:-1]
					else:
						if line[-2:] == '\r\n':
							line = line[:-2]
						elif line[-1:] in ('\r', '\n'):
							line = line[:-1]
					line += linesep
				if is_unicode:
					if encoding is None:
						encoding = sys.getdefaultencoding()
					line = line.encode(encoding, errors)
				f.write(line)
		finally:
			f.close()
		return self


	###########################################################################
	if _NAV:
		def _WALK_LIST_DIRS___________(self): pass

	def dirs(self, pattern=None):
		"""List of this directory's subdirectories.

		The elements of the list are path objects.
		This does not walk recursively into subdirectories
		(but see path.walkdirs).

		With the optional 'pattern' argument, this only lists
		directories whose names match the given pattern.  For
		example, d.dirs('build-*').
		"""
		if not self.exists():
			raise OSError("The system cannot find the file specified: '%s'" % self)

		return [p for p in self.listdir(pattern) if os.path.isdir(p)]

	def files(self, pattern=None, types=None, fast=False, guess=False, **kwargs):
		"""List of the files in this directory.

		:param str/list pattern:
		  Only list items whose names match the given pattern string OR
		  list of patterns. Matching is done using ``fnmatch.filter``, so use
		  standard ``fmatch`` wildcards.
		:param str/list types:
		  Limit result to fields matching given file extension(s).
		:param bool fast:
		  Return unicode path strings, not path objects.
		:param bool guess:
		  Return files that have a suffix longer than one character, instead of
		  checking each item on disk to see if it is a file.

		Returns list of ``unicode`` or |{0}| objects. Returns empty list if result is None.

		Note that this is significantly slower than |{0}.listdir|, as we have to access
		each child item in the file system to see if it is a file or folder. To speed
		things up, call with ``guess=True``, to only return files whose last two or
		three characters are a suffix - ie *myFile.jpg* versus *myFolder*. For folders
		containing thousands of files, the difference can be several seconds.

		Additionally, call with ``fast=True`` to return result as text strings, not
		{0} objects. This makes a big difference on large collections of files.

		By default, listing 20 000 files may take 11 seconds. With ``fast``, it may
		take 9 seconds; with ``guess``, 3.4 seconds; and with ``fast`` and
		``guess``, 2.25 seconds.

		This does not list contents of subdirectories. Use |path.walkfiles| for that.
		""".format(NAME)
		# type: (unicode, list, bool, bool) -> list[Path | str]

		"""
		2014 Benchmark on 19 000 files:

		os.listdir: 2.437 seconds        default
		Path.files: 13.391 seconds       old version
		files full: 12.937 seconds       return Path, check isfile
		files fast: 11.61 seconds        return unicode, check isfile
		files guess: 4.625 seconds       return Path, don't check
		files fast guess: 2.969 seconds  return unicode, don't check.
		"""

		# do not start dir if file exists
		if not fast and not os.path.exists(self):
			raise OSError("The system cannot find the file specified: '%s'" % self)

		filelist = self.listdir(pattern, types, fast)
		if guess:
			return [p for p in filelist if len(os.path.splitext(p)[1])>2]

		if len(filelist) >200 and pattern and '.' in pattern:
			print(
				"Warning: {0}.files('{1}') is a lot slower than {0}.listdir"
				.format(NAME, pattern)
			)
		return [p for p in filelist if os.path.isfile(p)]

	def images(self, pattern=None, types=None, fast=False, guess=True, **kwargs):
		'''List of images in this directory.

		Looks for files of type *jpg, jpeg, png, psd, gif, tif, tiff, tga, dpx, exr, iff*'''
		types = types or FILETYPES_IMAGE # make this a global config
		return self.files(pattern, types, fast, guess, **kwargs)

	def movies(self, pattern=None, types=None, fast=False, guess=True, **kwargs):
		'''List of movies in this directory.

		Looks for files of type *mov, mpg, mpeg, mp4, m4v, avi, mkv.*'''
		types = types or FILETYPES_MOVIE # make this a global config
		return self.files(pattern, types, fast, guess, **kwargs)

	def listdir(self, pattern=None, types=None, fast=False, **kwargs):
		'''List of items in this directory.

		Use |files| or |dirs| if you want a listing of just files or
		just subdirectories.

		:param str/list pattern:
		  Only list items whose names match the given pattern string OR
		  list of patterns. Matching is done using ``fnmatch.filter``, so use
		  standard ``fmatch`` wildcards.
		:param str/list types:
		  Limit result to fields matching given file extension(s).

		Returns |FileList| of |{}| objects. Returns empty list if result is None.
		'''.format(NAME)
		#if fast and not self.exists():
		#	raise PathMissing(self, locals())

		# call os.listdir OR just return passed list of files if this is a unittest
		# todo: mock that
		names = kwargs.get('unittest', os.listdir(self))

		# do pattern matching and type check if any
		if pattern:
			if not isinstance(pattern, (list, tuple)):
				if '*' not in pattern:
					raise ValueError('No wildcards specified in pattern string: '+pattern)
				pattern = pattern,

			if not all(['*' in p for p in pattern]):
				raise ValueError('No wildcards specified in pattern strings: %s' % str(pattern))

		if pattern or types:
			if pattern and types:
				raise ValueError('Cannot use pattern and type arguments at the same time')

			if isinstance(pattern, basestring):
				pattern = pattern,
			if isinstance(types, basestring):
				types = [types]

			if types:
				pattern = []
				for t in types:
					if '*.' in t:
						pattern.append(t)
					elif '.' in t:
						pattern.append('*'+t)
					else:
						pattern.append('*.'+t)

			import fnmatch

			matched = []
			for pat in pattern:
				matched.extend(fnmatch.filter(names, pat))
			names = sorted(set(matched), key=lambda x: x.lower())

		if not names:
			return []

		sep = '/'
		filelist = [_base(self) + sep + name for name in names]
		if fast:
			return filelist
		else:
			return [self.__class__(f, backslash=self._backslash) for f in filelist]

	def walk(self,
	         pattern = '',
	         fast = False,
	         guess = False,
	         yield_type = False,
	         errors = 'strict',
	         regex = '',
	         dir_pattern = '',
	         dir_regex = '',
	         ignore = None,
	         ignore_dirs = None,
	         ignore_git = True,
	         ignore_mayaSwatches = True,
	         ignore_dot_dirs = True,
	         files = True,
	         dirs = True,
	         prnt = False,
	         FILES_RIGHT_AWAY = False, # stupid
	         CALLBACK = None):# stupid
		"""
		Recursive walking of files and folders.

		The iterator yields path objects naming each child item of this
		directory and its descendants. This requires that D.isdir().

		This performs a depth-first traversal of the directory tree. Each
		directory is returned just before all its children.


		:param str pattern:
		   fnmatch whether filename matches pattern (``*, ?, [abc], [!abc]``).
		   Pass list to match on multiple patterns.
		:param str errors:
		   How to handle errors.
		   *``strict`` (default) - Raise Exception.
		   * ``warn`` - Print warning.
		   * ``ignore`` - Continue silently.
		:param str regex:
		   Match path with regular expression.
		:param str dir_pattern:
		   Use fnmatch on folder name.
		:param str dir_regex:
		   Match folder name with regular expression.
		:param str/list ignore: ``str/list``
		   fnmatch pattern for dirs/files to ignore.
		:param list ignore_dirs:
		   Folder names to ignore. Regardless of passed value, ``walk`` always ignores
		   '.svn', '.git' and '.hg'
		:param bool ignore_dot_dirs:
		   Ignore any folder whose name begins with "." (.cache, .dump, etc). Default False
		:param bool files:
		   Yield files (default True)
		:param dirs:
		   Yield directories (default True)

		The errors= keyword argument controls behavior when an error occurs.
		The default is 'strict', which causes an exception. The other allowed
		values are 'warn', which reports the error via warnings.warn(), and
		'ignore'.

		TODO: pass Exception to raise

		To do wildcard matching and regular expressions, use ``pattern`` and
		``regex`` for doing matching on files, and ``dir_pattern`` and ``dir_regex``
		for directories. These have been separated so that we can search for files
		matching ``pattern`` inside subdirectories that do not match the pattern
		string.

		If you want to use the same match string on
		both files and directories, just pass the ``pattern`` string, and pass
		``dir_pattern`` as True. The same goes for ``regex`` and ``dir_regex``.
		Todo: Maybe thats too much magic?

		Note that ``walk`` is an iterator, so you can perform operations on each
		file as the directories are being scanned. For example: ::

		   for f in {0}('c:/').walk():
			   print(f)

		Note that walking can be quite slow, as we need to check if every item
		found is a directory, in order to know if we should walk into it. Walking
		can be optimized significantly by passing ``guess=True``, in which case the
		walker regards any item with a suffix longer than a single character as a
		file. This means that any folder containing a dot in its name may end up
		not being walked, but the speed difference is huge, so use at your own
		risk. ::

		  walk = [f in {0}(FOLDER).walk()]
		  # 6000 files, 3.8 seconds
		  walk = [f in {0}(FOLDER).walk(guess)]
		  # 6000 files, 0.6 seconds
		""".format(NAME)
		# todo: if pattern matching files, also yields dirs

		args = locals().copy()
		del(args['self'])
		del(pattern, fast, guess, errors, regex, dir_pattern,
	         dir_regex, ignore, ignore_dirs, ignore_git,
	         ignore_mayaSwatches, ignore_dot_dirs, files, dirs, prnt,
	         FILES_RIGHT_AWAY, CALLBACK)

		import re
		from fnmatch import fnmatch # only if...

		if not self.exists():
			raise OSError("The system cannot find the file specified: '%s'" % self)

		#if ignore:
		if isinstance(args['ignore'], basestring):
			args['ignore'] = args['ignore'],

		args['ignore_dirs'] = args['ignore_dirs'] or []

		if  args['ignore_git'] and '.git' not in args['ignore_dirs']:
			args['ignore_dirs'].append('.git')

		if args['ignore_mayaSwatches'] and '.mayaSwatches' not in args['ignore_dirs']:
			args['ignore_dirs'].append('.mayaSwatches')

		if args['errors'] not in ('panic', 'strict', 'warn', 'ignore'):
			raise ValueError("invalid errors argument. Expected 'panic', 'strict', 'warn', or 'ignore'")

		children = self.listdir(fast=args['fast'])

		for child in children:
			ext = os.path.splitext(child)[1][1:]
			if args['guess'] and ext in FILETYPES_COMMON.split(' '):
				isdir = False
			else:
				isdir = os.path.isdir(child)

			if isdir:
				if args['ignore_dirs']:
					if os.path.split(child)[-1] in args['ignore_dirs']:
						continue

				if args['ignore_dot_dirs']:
					if os.path.split(child)[-1].startswith('.'):
						continue

				# pattern matching on dir specifically
				# fixme: Having dir_pattern AND pattern arguments is confusing
				childname = os.path.basename(child)
				if (not args['dir_pattern'] or fnmatch(childname, args['dir_pattern'])) \
				   and (not args['dir_regex'] or re.match(regex, childname)):
					if args['ignore']:
						if any([fnmatch(childname, ptrn) for ptrn in ignore]):
							continue

					if args['dirs']: # todo: fnmatch on folders when pattern is passed
						#yield args['CALLBACK'] and args['CALLBACK'](**locals()) or item
						# FIRE CALLBACK here, then yield
						yield child

					if args['prnt']:
						print('scanning', child)
					if args['fast']: # if fast is True, its's only a string at this point, so cast to Path
						child = self.__class__(child) # nnooooo
					try:
						for item in child.walk(**args):
							#yield args['CALLBACK'] and args['CALLBACK'](**locals()) or item
							# FIRE CALLBACK here, then yield
							yield item
					except Exception as err:
						if 'Access is denied' in err.message:
							print('Access is denied')
							continue

			elif args['files']:# and not args['FILES_RIGHT_AWAY']: # item is file
				# WTF! cant get fnmatch to work with Path objects
				name = os.path.basename(child)
				if (not args['pattern'] or self.fnmatch(pth=name, pattern=args['pattern'])) \
				   and (not args['regex'] or re.match(args['regex'], name) ): # todo: passing list to regex

					if args['ignore']:
						# skip if file name matches any entries in ignore.
						if any([fnmatch(child.name, ptrn) for ptrn in ignore]):
							continue

					if args['files']:
						yield child

	###########################################################################
	if _NAV:
		def _GENERAL_CRAP_____________(self): pass

	def format(self, *args, **kwargs):
		return self.__class__(
			unicode(self).format(*args, **kwargs),
			backslash=self._backslash
		)

	def __getattr__(self, key):
		if key == 'unicode':
			return self.str
		if key=='appendDate':
			return self.append_date
		if key=='write_text':
			return self.write
		if key=='match':
			return self.fnmatch
		if key=='rmdir':
			raise DeprecationWarning("No method named 'rmdir' exists. Try 'rmtree'")
		if key=='__pyqtSignature__':
			return ''

		# avoid some kinda funky PyMel error; don't remember what
		if key=='__melobject__':
			return _base(self)
		if key=='__name__': # pydoc thingy (i think)
			return self.__class__.__name__

		raise AttributeError("%s object has no attribute '%s'" % (self.__class__.__name__, key))

	def chdir(self, secret=''): #hmmmm
		'''Set ``self`` as the current working directory.'''
		_stupid_deprecation_checker('chdir', secret)
		os.chdir(self)
	_path_chdir = lambda slf: slf.chdir('slksldk')


	def relpath(self, rel_path_to='', lowercase=True):
		if lowercase:
			p1, p2 = self.lower(), rel_path_to.lower()
		else:
			p1, p2 = self.lower(), rel_path_to.lower()
		return self.__class__(os.path.relpath(p2, p1), backslash=self._backslash)

	def set_time(self, arg):
		# I think this works on Windows, but needs more testing.
		#  Much longer functions for Windows and Linux were removed
		#  after commit 926fd690e86cdc965e175541a09ac8b48e5567cc
		if isinstance(arg, basestring):
			target_date = self.__class__(arg).modified().datetime
		elif isinstance(arg, datetime.datetime):
			target_date = arg
		elif isinstance(arg, int):
			current_date = self.modified().datetime
			target_date = current_date + datetime.timedelta(seconds=arg)
			mod_time = time.mktime(target_date.timetuple())
		os.utime(self, (mod_time, mod_time))
		return self

	###########################################################################
	if _NAV:
		def _TEMPFILES______________________(self): pass

	#@classmethod # cannot use w contextmanager
	def tempfile(self, prefix='python_temp_', suffix='.temp', delete=False):
		"""
		Creates a temporary file using ``tempfile.NamedTemporaryFile``.

		Returns an open file handle if ``close`` is False. If ``close``,
		returns a new {0} object (default). This is the opposite of
		default Python ``tempfile`` behaviour.

		When used inside a context manager (the ``with`` statement), the file is
		automatically deleted when you exit the context. ::

		  with {0}().tempfile() as tmp:
		    assert tmp.exists()
		  assert tmp.exists() is False
		""".format(NAME)
		import tempfile
		args = {
		'mode': 'w+b',
		    #bufsize=-1,
		    'suffix': suffix,
		    'prefix': prefix,
		    'delete': delete
		}
		if not _PY3:
			args['bufsize'] = -1
		tmp = tempfile.NamedTemporaryFile(**args)

		# don't leave the file open; we may want to move it around and shit.
		# 2021: Now, why would we want to do that with a tempfile.
		#       These tempfile methods need a rethink
		if delete:
			return tmp
		tmp_path = self.__class__(tmp.name)
		tmp_path.is_temp = True
		#tmp_path._TemporaryFileWrapper = tmp
		return tmp_path

	#@classmethod # cannot use w contextmanager
	def tempdir(self, suffix="", prefix='python_temp_', dir=None):
		"""Create and return a unique temporary directory.

		The directory is readable, writable, and searchable only by the
		creating user.

		Caller is responsible for deleting the directory when done with it.

		When used inside a context manager (the ``with`` statement), the folder and
		its children are automatically deleted when you exit the context. ::

		  with {}().tempdir() as tmp:
		    assert tmp.exists()
		  assert tmp.exists() is False
		""".format(NAME)
		self.is_temp = True
		import tempfile
		tempdir = tempfile.mkdtemp(suffix, prefix, dir)
		return self.__class__(tempdir, backslash=self._backslash)

	@classmethod
	def tempdelete(self):
		'''Deletes all temp files and folders created by this class.'''
		import tempfile
		tempdir = self.__class__.gettempdir()
		[f.remove() for f in tempdir.files('python_temp*')] # not this
		[f.remove() for f in tempdir.files('python_temp*.temp')] # this!
		[f.rmtree() for f in tempdir.dirs('python_temp*')]

	# overkill perhaps, and not working properly:
	'''
	@classmethod
	def _tempfiles_delete(self, prefix='', suffix='', min_age=None):
		"""
		Deletes all temp files and folders created by this class.
		If ``min_age``, only deletes files older than *n* seconds
		"""
		tempdir = Path.gettempdir()
		files, dirs = None, None
		if not prefix or suffix:
			pattern = 'python_temp_*'
		else:
			if prefix and suffix:
				pattern = '%s*%s' % (prefix, suffix)
			elif prefix:
				pattern = '%s*' % prefix
			elif suffix:
				pattern = '*%s' % suffix
		files = Path.gettempdir().files()
		dirs  = Path.gettempdir().dirs()

		if min_age:
			def delete_older_than(f):
				mod = f.modified()
				mod

			for tdir in dirs:
				[delete_older_than(f) for f in tdir.files()]
				if not tdir.files():
					tdir.rmdir()
			[delete_older_than(f) for f in files]
		else:
			for f in files:
				try:
					f.remove()
				except:
					# never mind, hopefully it's deleted on the next run
					pass
	'''

	@classmethod
	def gettempdir(cls):
		'''Returns the operating system's tempfile directory. Classmethod.'''
		import tempfile
		return cls(tempfile.gettempdir())

	###########################################################################
	if _NAV:
		def _LINKS__________________________(self): pass

	# The Linux versions of these have not been tested yet
	def link(self, target):
		"""Create `target` as a hard link to this file. Requires `win32file` on Windows"""
		if os.name=='nt':
			_windows.hardlink(self, target)
		else:
			os.link(self, newpath)
		return self.__class__(target, backslash=self._backslash)

	if hasattr(os, 'symlink'):
		def symlink(self, target):
			""" Create a symbolic link at 'target', pointing here. """
			os.symlink(self, target)
			return self.__class__(target, backslash=self._backslash)

		def unlink(self):
			os.unlink(self)
			return self

		def readlink(self):
			""" Return the path to which this symbolic link points.

			The result may be an absolute or a relative path.
			"""
			return self.__class__(os.readlink(self), backslash=self._backslash)

		def readlinkabs(self):
			""" Return the path to which this symbolic link points.

			The result is always an absolute path.
			"""
			p = self.readlink()
			if p.isabs():
				return p
			else:
				return (self.parent / p).abspath()


class TimeFloat(float):
	"""
	Usage: ::

	   >> from qshot import {0}
	   >> p = {0}('c:/Python25/python.exe')

	   >> p.created()
	   1176879088.0

	   >> p.created().datetime
	   datetime.datetime(2007, 4, 18, 8, 51, 28, 2)

	   >> p.created().time
	   (2007, 4, 18, 8, 51, 28, 2, 108, 1)

	   >> p.created().str
	   '2007-04-18 08:51:28'

	   >> p.created().filename
	   '2007-04-18_08.51.28' # strig that is safe to use in filename

	   >> p.created().format('%A, %d %B, %Y')
	   'Wednesday, 18 April, 2007'

	   >> p.created().str('A, d B, Y')
	   'Wednesday, 18 April, 2007'

	See http://docs.python.org/library/time.html#time.strftime for formatting options.
	""".format(NAME)

	def __new__(self, value):
		return float.__new__(self, value)

	def __init__(self, value):
		self._str = self.str
		self._format = format

	def __str__(self):
		return self.str

	@property
	def float(self):
		return float(self)

	@property
	def time(self):
		return time.localtime(self)

	@property
	def datetime(self):
		tm = self.time
		return dt.datetime.combine(dt.datetime(*tm[0:3]), dt.time(*tm[3:7]))

	@property
	def str(self):
		'''Returns time as string, formatted as ``'%Y-%m-%d %H:%M:%S'``.

		For alternative formatting, use :meth:`TimeFloat.format`.'''
		return self.format('%Y-%m-%d %H:%M:%S')

	@property
	def filename(self):
		'''Returns date in a format that is safe to use in file names:
		``'%Y-%m-%d_%H.%M.%S'``'''
		return self.format('%Y-%m-%d_%H.%M.%S')

	def format(self, formatting='', separator=' '):

		# ('%A, %b %d - %H:%M')
		# 'Friday, Feb 08 - 10:13'

		import time
		if not formatting:
			formatting = '%Y-%m-%d'+separator+'%H:%M:%S'
		elif '%' not in formatting:
			frm = ''
			for t in formatting:
				if str(t).isalpha():
					frm += '%'+t
				else:
					frm += t
			formatting = frm
		return time.strftime(formatting, self.time)

def path2str(data):
	"""
	Recursively cast all {0} instances in lists and dicts to unicode. ::

	   >>> data = [{0}(u'a'), [{0}(u'b'), {'x': {'y': [{0}(u'foo'), ({0}(u'bar'), 123)]}}]]
	   >>> path2str(data)
	   [u'a', [u'b', {'x': {'y': [u'foo', (u'bar', 123)]}}]]

	This modifies the original data, so run ddepcopy on it first if needed.
	""".format(NAME)
	is_tuple = False
	if isinstance(data, tuple):
		data = list(data)
		is_tuple = True
	if isinstance(data, unicode):
		return unicode(data)
	elif isinstance(data, list):
		for i, x in enumerate(data):
			data[i] = path2str(x)
	elif isinstance(data, dict):
		for k,v in data.items():
			if isinstance(k, unicode):
				data[unicode(k)] = data.pop(k)
			data[k] = path2str(v)
	if is_tuple:
		return tuple(data)
	return data

def _stupid_deprecation_checker(what, secret):
	if not secret and not os.getenv('RUNNING_UNITTEST'):
		import qshot
		qshot.RAISE_HELL('%s.%s()' % (NAME, what))
