#!/usr/bin/python
# -*- coding: utf-8-*-

"""
Qpath is an object-oriented front end to the file/directory functions
scattered throughout several Python library modules. It's based on Jason
Orendorff's *path.py* and *UniPath* by Mike Orr.

Qpath take a more 'Everything AND the kitchen sink' approach - even more than
Orendorff and Orr, and has stronger support for Windows. It retains the
naming conventions used by the os.path module, but changes the behaviour of
several standard os.path functions, so that they behave in a more logical way
on Windows. Qpath also implements a number of functions that rely on Windows
APIs, mostly taken from Tim Webber's thing.

The API has been streamlined to focus on what the user wants
to do rather than on the lowest-level operations; e.g., ``.mkdir()`` succeeds
silently if the directory already exists, and ``.rmtree()`` doesn't barf if the
target is a file or doesn't exist.  This allows the developer to write simple
calls that "just work" rather than entire if-stanzas to handle low-level
details he or she doesn't care about.  This makes applications more self-documenting
and less cluttered.
"""
from __future__ import print_function

__all__ = ['FILELIST', '_FileOperations', 'Path', 'PathMissing', 'PathStr',
           'PathWalkWarning', '_ReadWrite', '_Stat', 'TimeFloat', '_WalkList',
           'path2str', 'FILETYPES_IMAGE',
           'FILETYPES_MOVIE', 'FILETYPES_DOCUMENT', '_handleException']


import time
import os
import posixpath
import ntpath
from warnings import warn
import pathstr as _pathstr

_base = unicode # linux?

FILELIST = list
_getcwd = os.getcwd
_os = os
os_path = os.path
_isfile = os.path.isfile
_isdir = os.path.isdir
_split = os.path.split
_splitext = os.path.splitext


DEFAULT_ENCODING = 'utf-8'
_textmode = 'r'
##if qshot._PY2:
##	# no idea what this is for
##	if hasattr(file, 'newlines'):
##		_textmode = 'U'
##
##	# Universal newline support
##	_textmode = 'r'
##	if hasattr(file, 'newlines'):
##		_textmode = 'U'

FILETYPES_IMAGE = ['jpg','jpeg','png','psd','gif','tif','tiff','tga',
                   'dpx','exr','iff','bmp','dib','cr2','nef','dng',
                   'jp2', 'jpx', 'tx'] # Should only be formats supported by ImageMagick? - tx
FILETYPES_MOVIE = ['mov','mpg','mpeg','mp4','m4v','avi','mkv','wmv']
FILETYPES_DOCUMENT = ('calc csv doc odf pdf rtf txt xls').split(' ')
FILETYPES_3D = ('mb ma xgen spp sbs sbsar ztl abc vdb osl hip geo bgeo bgeo.sc'
                ' blend sim sim.gz sim.sc rat ifd ifd.sc obj dfx fbx').split(' ')

_AUTO_ADD_SLASH_TO_DRIVELETTER_PATH = False
_IGNORE_SLASH_IN_COMPARISIONS = False

class PathWalkWarning(Warning):
	pass

class PathMissing(OSError):
	def __init__(self, path, locals_=None, **kwargs):
		self.message = "The system cannot find the file specified: '%s'" % unicode(path)
		self.locals = locals_.copy()
		self.__dict__.update(kwargs)
	def __str__(self):
		return repr(self.message)


def _handleException(exc, mode, warningObject):
	if mode == 'ignore':
		return
	elif mode == 'warn':
		warn(warningObject.__class__(warningObject.message % dict(exc=exc)))
	else:
		raise exc


class _backslash_option(str):
	def __new__(cls, text):
		return str.__new__(cls, text)

class Backslash:
	#_keys =
	preserve = _backslash_option('preserve')
	convert  = _backslash_option('convert')
	force    = _backslash_option('force')
	smart    = _backslash_option('smart')
	default  = convert
	_values = {
	    preserve: preserve,
	    convert:  convert,
	    force:    force,
	    smart:    smart,
	    default:  default
	}


class PathStr(_base):
	"""
	Base class for constructing paths as unicode or string objects. Uses
	``unicode`` for Windows; ``str`` for Posix. (HUH?)

	Incorporates code from ``AbstractPath`` by Mike Orr, ``path`` by Jason
	Orendorff and ``path`` by Jurgen Uerner.

	http://sluggo.scrapping.cc/python/unipath/

	The ``PathStr`` class only contains methods that handle paths as strings.
	Any method that requires accessing the file system is kept outside this class
	(with the exception of a few border line cases, like ``abspath`` and ``cwd``.)


	On Windows, a lot of path operations are made by `ntpath.py`, while the
	equivalent functions are done by `posixpath.py` on Linux/Mac. These yield
	different results as far as slash/backslash goes - as should be expected -
	but they ALSO act differently in a few other ways. This means that apart from
	the usual hassle with backslashes, there are rseveral cases where the same
	code running on two different OS'es will not act the same. ::

		>>> import posixpath, ntpath
		>>> posixpath.join('a:', 'b')
		'a:/b'
		>>> ntpath.join('a:', 'b')
		'a:b'

		>>> posixpath.join('a:', 'b')
		'a:/b'
		>>> ntpath.join('a:', 'b')
		'a:b'

		>>> ntpath.join('a:', '/b')
		'a:/b'
		>>> ntpath.join('a:', 'b', '/c')
		'a:/c'


	`Path` takes care of this by joining all elements with slashes placed where
	one would expect to find them: ::

		>>> Path('a', 'b')
		Path('a/b/c')
		...
		>>> Path('a:', 'b')
		Path('a:/b')
		...
		>>> Path('a:', 'b/', 'c', '/d')
		Path('a:/b/c/d')

	The default behaviour is to *always* use forward slashes - whether on Linux
	or Window. This can be overridden by setting some variable somewhere, or by
	specifying the backslash conversion policy.

	    >>> Path('C:/foo', backslash='force')
	    Path(u'C:\\foo')
		...
		>>> Path('C:/foo', backslash='smart')
		Path(u'C:/foo')
		...
		>>> Path('C:/foo\\bar', backslash='smart')
		Path(u'C:\\foo\\bar')

	More on this later

	Equals and not equals operations flat out ignore differences in slashes,
	because while Path('C:/foo') is different from Path('C:\\foo'), they are the
	same filesystem-wise.

	"""

	BACKSLASH_REFACTOR = 'qshot-dev' in __file__
	BACKSLASH_POLICY = Backslash.default

	# trying out different ways here...
	PRESERVE_BACKSLASH = _backslash_option('preserve')
	CONVERT_BACKSLASH  = _backslash_option('convert')
	FORCE_BACKSLASH    = _backslash_option('force')
	SMART_BACKSLASH    = _backslash_option('smart')

	BACKSLASH_PRESERVE = _backslash_option('preserve')
	BACKSLASH_CONVERT = _backslash_option('convert')
	BACKSLASH_FORCE   = _backslash_option('force')
	BACKSLASH_SMART   = _backslash_option('smart')

	bs_preserve = _backslash_option('preserve')
	bs_convert = _backslash_option('convert')
	bs_force   = _backslash_option('force')
	bs_smart   = _backslash_option('smart')

	_shitboing_balooba = (PRESERVE_BACKSLASH, CONVERT_BACKSLASH, FORCE_BACKSLASH, SMART_BACKSLASH,
	                      BACKSLASH_PRESERVE, BACKSLASH_CONVERT, BACKSLASH_FORCE, BACKSLASH_SMART,
	                      bs_preserve, bs_convert, bs_force, bs_smart)


	class backslash_policy:
		preserve = _backslash_option('preserve')
		convert  = _backslash_option('convert')
		force    = _backslash_option('force')
		smart    = _backslash_option('smart')
		default  = convert
		_values = {
			preserve: preserve,
			convert:  convert,
			force:    force,
			smart:    smart,
			default:  default
		}

	def __new__(cls, *args, **kwargs):
		# Figure out backslash policy. This may be passed when instancing Path;
		# otherwise, we'll use the default
		if not args:
			backslash = kwargs.pop('backslash',
			                       kwargs.pop('_backslash', cls.BACKSLASH_POLICY))
		elif (any([args[-1] is x for x in Backslash._values])
		      or any([args[-1] is x for x in cls.backslash_policy._values])
		      or any([args[-1] is x for x in cls._shitboing_balooba])):
			backslash = args[-1]
			args = list(args[:-1])
		else:
			backslash = kwargs.pop('backslash',
			                       kwargs.pop('_backslash', cls.BACKSLASH_POLICY))
			if backslash is True:
				backslash = cls.bs_force
			elif backslash is False:
				backslash = cls.bs_convert
			elif backslash not in ['preserve', 'convert', 'force', 'smart']:
				raise Exception('Invalid backslash policy')
		initial_args = args[:]
		#-----------------------------------------------------------------------

		# Validate and convert arguments
		args = [x for x in args if x]
		for i, arg in enumerate(args):
			if (i > 0 and isinstance(arg, basestring)
			    and (arg.startswith('\\') or arg.startswith('/'))):
				##msg = ("Argument to Path '%s' starts with slash. "
				##       "This is interpreted incorrectly on Windows") % arg
				### os.path behaviour on Windows is stupid
				##if cls.BACKSLASH_REFACTOR:
				##	raise Exception(msg)
				##else:
				##	warn(msg)
				args[i] = args[i][1:]

			if arg is None:
				# normally raises an error, but converting this to '' has no side
				# effects and is less annoying
				args[i] = ''
			elif isinstance(arg, cls):
				args[i] = _base(arg)
			elif not isinstance(arg, (basestring, int, long, float)):
				if str(type(arg)) == "<type 'scandir.DirEntry'>":
					args[i] = arg.path
				else:
					m = "Arguments must be str, unicode, int, long, float or %s"
					raise TypeError(m % cls.__name__)
			elif isinstance(arg, (int, long, float)):
				args[i] = _base(arg)
			elif isinstance(arg, list):
				args[i] = os_path.join(*arg)

		# ----------------------------------------------------------------------

		# If no args, return an empty PathStr(), NOT PathStr('.') - BUT WHY?
		# We only return PathStr('.') if user explicitely called with '.'
		if args==('.',):
			return _base.__new__(cls, '.')
		elif args in [(), ('',), (None,), ([],), []]:
			return _base.__new__(cls, '')
		#-----------------------------------------------------------------------

		if cls.BACKSLASH_REFACTOR:
			"""
			# Todo: Speedtest this
			if len(args)==1:
				newpath = args[0]
			else:
				newpath = os_path.join(*args)
			"""
			#joined_path = ntpath.join(*args)
			## If paths is something like C:foo/bar, without the first slash,
			## auto add it.
			#if joined_path[1]==':' and joined_path[2] not in ['/', '\\']:
			#	joined_path = joined_path[0] + ':/' + joined_path[2:]

			if backslash==cls.bs_smart:
				if any(['\\' in x for x in initial_args]):
					joined_path = ntpath.join(*args)
					normed_path = ntpath.normpath(joined_path)
				else:
					joined_path = '/'.join(args).replace('\\', '/')  # posixpath.join() is lame
					normed_path = posixpath.normpath(joined_path)

			elif backslash==cls.bs_preserve:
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

			elif backslash==cls.bs_convert:
				# Force forward slashes. posixpath.normpath() does NOT actually
				# convert backslashes to forward - because people always use
				# backslashes in their Linux file names
				joined_path = '/'.join(args).replace('\\', '/')
				normed_path = posixpath.normpath(joined_path)

			elif backslash==cls.bs_force:
				# Force backslashes
				if len(args[0])==2 and args[0][1]==':':
					args[0] += '/' # Python can go to Hell
				joined_path = ntpath.join(*args)
				normed_path = ntpath.normpath(joined_path)

			else:
				raise Exception('I hate backslashes')

			# Restore trailing slash after normpath if the original path had one
			try:
				if initial_args[-1][-1] in ('\\','/')\
					   and normed_path[-1] not in ('\\','/'):
					if backslash:
						normed_path += '\\'
					else:
						normed_path += '/'
			except:
				# maybe last arg isn't a string
				pass

			return _base.__new__(cls, normed_path)
		# ----------------------------------------------------------------------

		# Old, dirty version

		# backslashes - the worst idea in computer history (next to case sensitivity, but that's just my opinion)
		if backslash is None and cls.BACKSLASH is False:
			# if any part of the original path contains backslashes
			if any(['\\' in x for x in args]):
				backslash = True
			# force backslashes on unc paths
			if newpath.startswith('//') and os.name=='nt':
				backslash = True

		if backslash or cls.BACKSLASH:
			newpath = newpath.replace('/','\\')
			separator = '\\'
		else:
			separator ='/'
			newpath = newpath.replace('\\','/')
		"""
		# simple normalize: Just get rid of double slashes
		# skip first two slashes in case of unc paths
		# this won;t work w THREE slashes
		if newpath[:2] in ('//','\\\\'):
			first, second = newpath[:2], newpath[2:]
			if backslash:
				while '\\\\'in second:
					second

		if backslash and newpath[:2] == '\\\\':
			newpath = newpath[:2] + newpath[2:].replace('\\\\','\\')
		elif not backslash and newpath[:2] == '//':
			newpath = newpath[:2] + newpath[2:].replace('//','/')
		else:
		"""
		# Restore trailing slash after normpath if the original path had one
		try:
			if initial_args[-1][-1] in ('\\','/')\
		           and newpath[-1] not in ('\\','/'):
				if backslash:
					newpath += '\\'
				else:
					newpath += '/'
		except:
			# maybe last arg isn't a string
			pass

		return _base.__new__(cls, newpath)

	##@classmethod
	##def _backslash_2019_refactor(class_, args, backslash, initial_args):
	##	# normalize path - Todo: Speedtest this
	##	newpath = os_path.normpath(os_path.join(*args))
    ##
	##	# oh fuck this, if backslash is True, then we'll use backslash. End of story
    ##
	##	if backslash and '\\' in newpath:
	##		newpath = newpath.replace('/','\\')
	##		# If backslash is true, we will use if any part of the original path contains backslashes
	##		if any(['\\' in x for x in args]):
	##			backslash = True
	##		# force backslashes on unc paths
	##		if newpath.startswith('//') and os.name=='nt':
	##			backslash = True
    ##
	##	if backslash:
	##		newpath = newpath.replace('/','\\')
	##		separator = '\\'
	##	else:
	##		newpath = newpath.replace('\\','/')
	##		separator ='/'
    ##
	##	# Restore trailing slash after normpath if the original path had one
	##	if initial_args[-1][-1] in ('\\','/')\
	##           and newpath[-1] not in ('\\','/'):
	##		newpath += separator
	##	return newpath

	def __init__(self, *args, **kwargs):
		#if any([args[-1] is x for x in Backslash._values]):
		#	self._backslash = args[-1]
		#	args = list(args[:-1])
		#else:
		bs = kwargs.pop('backslash', kwargs.pop('_backslash', self.BACKSLASH_POLICY))
		if bs is True:
			bs = 'force'
		elif bs is False:
			bs = 'convert'
		elif bs is None:
			bs = self.BACKSLASH_POLICY

		self._backslash = Backslash._values[bs]

		if args and str(type(args[0])) == "<type 'scandir.DirEntry'>":
			self._scandir = args[0]
		if kwargs:
			self.__dict__.update(kwargs)

	def __repr__(self):
		return '%s(%r)' % (self.__class__.__name__, _base(self))

	@classmethod
	def _join(class_, a, *p):
		"""Slightly modified os.path.join. Force slash if element is driveletter
		We do not use os.path.join because it's bad at joining Windows drive
		letter paths - ie os.path.join(c, 'asds', 'sda') > 'c:asds\\sda'"""
		def isabs(s):
			"""Test whether a path is absolute"""
			s = os.path.splitdrive(s)[1]
			return s != '' and s[:1] in '/\\'

		p = map(_base, p)

		#Auto-add : in drive letter paths. Too much magic, maybe...
		if _AUTO_ADD_SLASH_TO_DRIVELETTER_PATH:
			if (':' in a and ('/' not in a and '\\' not in a)
			    and not p[0][0] in '/\\'):# drivletter:/
				a  = a + '\\'

		path = a

		for b in p:
			if isabs(b):
				if not a=='.':
					raise ValueError('Cannot join path with an absolute path')
				path = b
			elif path == '' or path[-1:] in '/\\:':
				path = path + b
			else:
				path = path + '/' + b
		return path

	def join(self, *args):
		'''Slightly modified version of ``os.path.join``. Unlike the original method,
		this will add slash if first element is driveletter (second character is colon).::

		   >>> os.path.join('s:', '1', '2', '3')
		   's:1\\2\\3'
		   >>> Path('s:').join(1,2,3)
		   Path(u's:/1/2/3')
		'''
		join = self._join(_base(self), *args)
		return self.__class__(join, self._backslash)


	# Adding a path and a string yields a path.
	def __add__(self, more): # orendorff
		"""
		Adding a Path and a string yields a path. Adding a string and *then* a
		Path yields a string."""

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
		return self.__class__(resultStr, self._backslash)


	def __radd__(self, other):
		return other + unicode(self)


	def __div__(self, rel): # orendorff
		""" The / operator joins paths. ::

		  fp.__div__(rel) == fp / rel == fp.joinpath(rel)

		Join two path components, adding a separator character if
		needed.
		"""
		return self.__class__(unicode(self), rel, self._backslash)

	# Make the / operator work even when true division is enabled.
	__truediv__ = __div__

	def __eq__(self, other):
		if other in [(), ('',), (None,), ([],), [''], '']:
			return str(self) == ''

		if _IGNORE_SLASH_IN_COMPARISIONS:
			if other in [(), ('',), (None,), ([],), [''], '']:
				return str(self) == ''

			self2 = unicode(self).replace('\\','/').split('/')
			other2 = unicode(other).replace('\\','/').split('/')

			#if 'qshot-dev' in __file__:
			#	assert posixpath.normpath('/'.join(self2))=='/'.join(self2)
			#	assert posixpath.normpath('/'.join(other2))=='/'.join(other2)
			return self2 == other2
		else:
			if 'qshot-dev' in __file__ and not os.getenv('RUNNING_UNITTEST'):
				import qshot
				qshot.RAISE_HELL('Path==x')
			return unicode(self) == unicode(other)

	def not_equal(self, other):
		return not self.equal(other)

	def __deepcopy__(self, memo): # > PathStr
		return self.__class__(self, self._backslash)

	def __getstate__(self):
		return self.__dict__

	def __setstate__(self, memo):
		self.__dict__.update(memo)

	def __enter__(self):
		'''Used by context managers, eg with Path().temdir() as temp:'''
		return self

	def __exit__(self, exc_type, exc_val, exc_tb): # > PathStr
		'''Used by context managers.

		  with Path().temdir() as temp:
		    # do stuff

		Whn used with tempfiles, the temp dir/file is deleted.'''

		if self.parent == self.gettempdir(): # hngh; os access, but okay
			if self.isdir():
				self.rmtree()
			else:
				self.remove()

	@property
	def str(self):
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
		   Example: Path('/usr/lib/libpython.so').parent => Path('/usr/lib')
		"""
		# bug: must cast to str first in case path contains ip number
		pth = self.__class__(os_path.dirname(unicode(self)), self._backslash)
		isinstance(pth, Path) # WingIde completion helper
		return pth

	def _parent(self):
		pth = self.parent
		isinstance(pth, Path) # WingIde completion helper
		return pth

	@property
	def name(self):
		"""The final component of the path.
		   Example: path('/usr/lib/libpython.so').name => Path('libpython.so')
		"""
		return os_path.basename(self)

	@property
	def stem(self):
		"""Same as path.name but with one file extension stripped off.
		   Example: Path('/home/guido/python.tar.gz').stem => 'python.tar'
		"""
		return os_path.splitext(os_path.basename(self))[0]

	@property
	def ext(self):
		"""The file extension, for example `.py`."""
		return os_path.splitext(self)[1]

	@property
	def ext2(self):
		"""The file extension, always lowercase and without the initial dot - for example `py`."""
		return os_path.splitext(self)[1][1:].lower()

	def up(self, levels):
		what = self
		for i in range(levels):
			what = what.parent
		return what

#-------------------------------------------------------------------------------
	# os.path functions that only do string manipulation

	def ___string(self): pass # IDE navigation helper

	def normcase(self):
		'''``os.path.normcase``: Makes all characters lowercase and turns all
		slashes into backslashes on Windows. Probably deprecate, even if it's in
		os.path.'''
		return self.__class__(os_path.normcase(self), self._backslash)

	def normpath(self, backslash=None):
		'''``os.path.normpath``: Normalize path, eliminating double slashes, etc.'''
		##p = os_path.normpath(self)
		##p = p[:2] + p[2:].replace('//', '/').replace('\\\\', '\\')
		#return self.__class__(p, self._backslash)
		# should be enough to just return a new path, no?
		return self.__class__(self, self._backslash)

	##def winpath(self):
	##	'''Applies the Windows version of ``os.path.normpath`` regardless of OS. ::
    ##
	##	  >>> Path('a:/\\/asaa//sas\\\\assa/').winpath()
	##	  'a:\\asaa\\sas\\assa'
	##	'''
	##	import ntpath
	##	return self.__class__(ntpath.normpath(self), backslas)

	#---------------------------------------------------------------------------

	# str like methods - these are equivalent to standard str/unicode methods,
	# only they return PathStr objects here. Haven't imeplented all here -
	# only those that we're likely to use

	def lower(self):
		return self.__class__(self.str.lower(), self._backslash)

	def split(self, *args):
		'''Same as str.split, but returns a Path instance. Use Path.splitstr to get a string back.'''

		# Note: ``str.split`` and ``os.path.split`` do different things, so it's a
		# little unintuitive what this method actually does. However, the user may
		# try to split a Path object thinking that it's a string, so making this
		# the equivalent of ``str.split`` is probably the safest.

		return _base(self).split(*args)

	def splitstr(self, splat):
		return [self.__class__(p, self._backslash)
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
		return self.__class__(pth, self._backslash)

	@property
	def url(self, backslash=False):
		'''Property: returns Path as a ``file://`` string, for display in web browsers. ::

		  >>> Path('c:/dir/dir2/file.txt').url
		  u'file:///c:/dir/dir2/file.txt'
		'''
		url = 'file:///' + self.str.replace('\\','/').replace('//','/')
		return url.replace('////','///')

	##@property
	##def trail(self, backslash=False):
	##	'''Make sure there's a trailing slash at the end of the path.'''
	##	# todo: maintain backslash
	##	if self[-1] not in ('/','\\'):
	##		return self.__class__(self+'/', backslash='\\' in self)
	##	else:
	##		return self.__class__(self)

	############################################################################

	# splitting paths
	def ___splitting_paths(self): pass

	def splitall(self, stripFirstSlash=(os.name=='nt')): # AbstractPath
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
		"""
		parts = []
		loc = self
		while loc != os.curdir and loc != os.pardir:
			prev = loc
			loc, child = os_path.split(prev)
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
			##			splat = self.splitall()
##			[type(p) for p in splat]
##			root, rest = splat[1], '/'.join(splat[2:])
##			root, type(root), rest, type(rest)

		return parts

	def splitpath(self):
		"""``os.path.split``: Returns (p.parent, p.name). ::

		  >>> Path('c:/dir1/dir2/file.txt').split()
		  (Path(u'c:/dir1/dir2'), u'file.txt')
		"""
		# TODO 2015-04-12 - This is the same as os.path.split, confusing - but better if Path.split act like str.split
		parent, child = os_path.split(self)
		return self.__class__(parent, self._backslash), child

	if hasattr(os_path, 'splitunc'):
		def splitunc(self):
			unc, rest = os_path.splitunc(self)
			return self.__class__(unc, self._backslash), rest

		def _get_uncshare(self):
			unc, r = os_path.splitunc(self)
			return self.__class__(unc, self._backslash)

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
		filename, ext = os_path.splitext(self)
		return self.__class__(filename, self._backslash), ext

	# --------------------------------------------------------------------------
	# ABSTRACTPATH
	def __split_root(self):
		"""Split a path into root and remainder.  The root is always "/" for
		   posixpath, or a backslash-root, drive-root, or UNC-root for ntpath.
		   If the path begins with none of these, the root is returned as ""
		   and the remainder is the entire path.
		"""
		P = self.__class__
		kw = {'backslash': self._backslash}
		if hasattr(self.pathlib, "splitunc"):
			root, rest = self.pathlib.splitunc(self)
			if root:
				if rest.startswith(self.pathlib.sep):
					root += self.pathlib.sep
					rest = rest[len(self.pathlib.sep):]
				return P(root, **kw), P(rest, **kw)
				# @@MO: Should test altsep too.
		root, rest = self.pathlib.splitdrive(self)
		if root:
			if rest.startswith(self.pathlib.sep):
				root += self.pathlib.sep
				rest = rest[len(self.pathlib.sep):]
			return P(root, **kw), P(rest, **kw)
			# @@MO: Should test altsep too.
		if self.startswith(self.pathlib.sep):
			return P(self.pathlib.sep, **kw), P(rest[len(self.pathlib.sep):], **kw)
		if self.pathlib.altsep and self.startswith(self.pathlib.altsep):
			return P(self.pathlib.altsep, **kw), P(rest[len(self.pathlib.altsep, **kw):])
		return P("", **kw), self

	def __components(self):
		# @@MO: Had to prevent "" components from being appended.  I don't
		# understand why Lindqvist didn't have this problem.
		# Also, doesn't this fail to get the beginning components if there's
		# a "." or ".." in the middle of the path?
		root, loc = self.split_root()
		components = []
		while loc != self.pathlib.curdir and loc != self.pathlib.pardir:
			prev = loc
			loc, child = self.pathlib.split(prev)
			#print "prev=%r, loc=%r, child=%r" % (prev, loc, child)
			if loc == prev:
				break
			if child != "":
				components.append(child)
			if loc == "":
				break
		if loc != "":
			components.append(loc)
		components.reverse()
		components.insert(0, root)
		return [self.__class__(x, ) for x in components]

	def __ancestor(self, n):
		p = self
		for i in range(n):
			p = p.parent
		return p

	def __child(self, *children):
		# @@MO: Compare against Glyph's method.
		for child in children:
			if self.pathlib.sep in child:
				msg = "arg '%s' contains path separator '%s'"
				tup = child, self.pathlib.sep
				raise UnsafePathError(msg % tup)
			if self.pathlib.altsep and self.pathlib.altsep in child:
				msg = "arg '%s' contains alternate path separator '%s'"
				tup = child, self.pathlib.altsep
				raise UnsafePathError(msg % tup)
			if child == self.pathlib.pardir:
				msg = "arg '%s' is parent directory specifier '%s'"
				tup = child, self.pathlib.pardir
				raise UnsafePathError(msg % tup)
			if child == self.pathlib.curdir:
				msg = "arg '%s' is current directory specifier '%s'"
				tup = child, self.pathlib.curdir
				raise UnsafePathError(msg % tup)
		newpath = self.pathlib.join(self, *children)
		return self.__class__(newpath)

	def splitroot(self): # AbstractPath
		'''Split a path into root and remainder.::

		  >>> Path(r'c:\projects\myProject\file').splitdrive()
		  (Path(u'c:'), u'/projects/myProject/file')
		  (Path(''), Path('c:\\projects\\myProject\\file')) # linux

		This is almost identical to ``Path.splitdrive`` (which is the exact
		equivalent to ``os.path.splitdrive``), except it's a bit more Windows
		friendly in places, and works the same for Windows paths on Windows and
		Linux.

		Windows UNC paths are split into UNC mount point and relative path, even on
		Linux.: ::

		  >>> Path(r'\\server\projects\myProject\file').splitdrive() # same as os.splitdrive
		  (Path(u'.'), Path(u'\\\\server\\projects\\myProject\\file'))
		  (Path(''), Path('\\\\server\\projects\\myProject\\file')) # linux
		  ...
		  >>> Path(r'\\server\projects\myProject\file').splitroot()
		  (Path(u'\\\\server\\projects'), u'\\myProject\\file')
		  [Path('\\\\server\\projects'), Path('\\myProject\\file')]

		A Windows drive letter path is split the same way on Windows and Linux: ::

		  >>> Path(r'\\server\projects\myProject\file').splitdrive()
		  (Path(''), Path('\\\\server\\projects\\myProject\\file')) # linux
		  ...
		  >>> Path(r'\\server\projects\myProject\file').splitroot()
		  (Path(u'\\\\server\\projects'), u'\\myProject\\file')
		  [Path('\\\\server\\projects'), Path('\\myProject\\file')]
		  ...
		  >>> Path('a/b/c').splitdrive()
		  (Path(u''), Path(u'a/b/c'))
		  (Path(''), Path('a/b/c')) # linux
		  ...
		  >>> Path('a/b/c').splitroot()
		  (Path(u'a'), u'/b/c') # windows noooo  /////////
		  [Path(''), Path('a/b/c')] # linux

		We've kept the standard splitdrive command as ``Path.splitdrive`, to
		avoid changing the behaviour of the standard function, even though
		they overlap.
		'''
		# Maybe> Raises ``ValueError`` if path cannot be split, unlike
		#``os.path.splitdrive`` which just returns '' as the first element.

		root = ''
		# if path starts with TWO slashes, this is a UNC path (or a misspelled
		# Posix path, but screw that)
		if self.startswith('//') or self.startswith('\\\\'):
			import ntpath
			root, rest = ntpath.splitunc(self)
		elif self[0].isalpha() and self[1]==':' and self[2] in '\\/':
			root, rest = self[:3], self[3:]
		else:
			root, rest = os_path.splitdrive(self)

		# REALLY NOT SURE ABOUT THIS>
		# FOKKIT FOR NOW, too buggy, or...
		if root == '':
			#prinxt 'root is ""'
			splat = self.splitall()
			sep = '\\' in self and '\\' or '/'
			#[type(p) for p in splat]
			if splat[0] in ['', '.'] and os.name=='nt':
				raise Exception('hnggh')

			if splat[0] in ['', '.']:
				root, rest = splat[1], sep + sep.join(splat[2:])
			else:
				root, rest = splat[0], sep + sep.join(splat[1:])
			if rest.startswith(sep):
				root += sep
				rest = rest[1:]

		return (self.__class__(root, self._backslash), rest)

##		# If path starts with slash and this is Windows, we don't want root to
##		# just be the slash.
##		# Actually, does this ever happen? And aren't we moving too far into the
##		# magic forest now
		#return self.__class__(root), rest
##
##		if root:
##			if rest[0] == '\\':
##				# Here we may remove sno trailing slash on drive part
##				rest = rest[1:]
##			return P(root), rest
##			# @@MO: Should test altsep too.
##		if self.startswith(os_path.sep):
##			return P(os_path.sep), P(rest[len(os_path.sep):])
##		if os_path.altsep and self.startswith(os_path.altsep):
##			return P(os_path.altsep), P(rest[len(os_path.altsep):])
##		return P(""), self


	# replaced by AbstractPath.split_root ??
	# TODO: rename to splitdrive, if that
	def splitdrive(self):
		""" p.splitdrive() -> Return (p.drive, <the rest of p>).

        Split the drive specifier from this path.  If there is
        no drive specifier, p.drive is empty, so the return value
        is simply (path(''), p).  This is always the case on Unix.
        """
		drive, rel = os_path.splitdrive(self)
		return self.__class__(drive, self._backslash), rel

	def splitnum(self, numstring='', join=False):
		# todo 2015-05-20: Deal with tar.gz, ass.gz
		if self=='':
			raise ValueError('empty path')
		splat = _pathstr.splitnum(self, numstring, join)
		if splat==['','','']:
			return (splat,'')[join]
		if join:
			return self.__class__(splat, self._backslash)
		return [self.__class__(splat[0], self._backslash),
		        splat[1], splat[2]]

	splitnum.__doc__ = _pathstr.splitnum.__doc__

##		'''
##		Splits a path by path, file number, extension.
##
##		This assumes that the frame number comes last before the file extension, and
##		is preceeded by a non-digit character.
##
##		The number may be replaced by a string. Pass the replacement string through
##		``numstring``. By default, each digit is replaced by the numstring, but you
##		can also specify the number of replacements by passing a digit *after* the
##		replacement string. For example, ``splitnum(p, '#1')`` to return a path with
##		a single # replacing the frame number.
##
##		When passing ``'%'``, a numerical place holder - ``%04d``, for example -  is used.::
##
##		  >>> p = Path('P:/1881/plate/borre_hand/hand001_0000199.png')
##		  >>> p.splitnum()
##		  [Path(u'P:/1881/plate/borre_hand/hand001_'), u'0000199', u'.png']
##		  >>> p.splitnum('#')
##		  [Path(u'P:/1881/plate/borre_hand/hand001_'), u'#######', u'.png']
##		  >>> p.splitnum('#', join=True)
##		  Path(u'P:/1881/plate/borre_hand/hand001_#######.png')
##		  >>> p.splitnum('#1', join=True)
##		  Path(u'P:/1881/plate/borre_hand/hand001_#.png')
##		  >>> p.splitnum('#2', join=True)
##		  Path(u'P:/1881/plate/borre_hand/hand001_##.png')
##		  >>> p.splitnum('%', join=True)
##		  Path(u'P:/1881/plate/borre_hand/hand001_%07d.png')
##
##		Note that when passing ``'%'``, a numerical place holder that can be read by
##		ffmpeg and other programs is used.
##
##		Whenever numstring is passed, the result is a *new* ``Path`` object, unless
##		``join`` is False.
##
##		If ``numstring`` is None, result is a list of three elements, [path, number,
##		extension], where the path chunk is a ``Path`` object.
##
##		TODO: Refactor '#'
##
##		TODO: REplace number with same padding (like in cutList)
##		'''
##		path = self
##		# Split out the frame number by reading the file name backwards,
##		# up to the first non digit character
##		path, ext = os.path.splitext(path)
##		reverse = path[::-1]
##		num = ''
##		for i, t in enumerate(reverse):
##			if t.isdigit():
##				num += t
##			else:
##				break
##		path = path[0:(i*-1)] #i? not defined
##		num = num[::-1]
##
##		# Figure out what to return
##		if numstring:
##			padding = len(num)
##			if numstring=='%':
##				# %04d
##				num = '%0'+'%sd'%padding
##			elif len(numstring)==2 and numstring[1].isdigit():
##				# Specific number of hashes
##				num = numstring[0] * int(numstring[1])
##			elif numstring=='##':
##				# Same number of hashes as number of digits
##				num = '#' * padding
##			else:
##				num = str(numstring)
##		if join:
##			return self.__class__(path + num + ext)
##		return [self.__class__(path), num, ext]
##
####	DEPRECATED
####	def stripext(self):
####		Remove one file extension from the path. ::
####
####          >>>path('/home/guido/python.tar.gz').stripext()
####		  path('/home/guido/python.tar').
####		return self.splitext()[0]

	############################################################################

	# misc
	def ___misc(self):
		'''Just a helper for easier IDE navigation, sorry/'''
		pass

	_equal_ignore_case = True
	_equal_ignore_slash = True
	def equal(self, other, ignore_slash=None, ignore_case=None):
		'''Compares two path strings and returns True if they point to the same file/dir.

		* Disregards differences in slashes.
		* Case insensitive on Windows, unless case is True.
		* Case sensitive on Posix, unless case is ``False``.
		* TODO: compare unc and drive letters
		'''
		first = unicode(self)
		second = unicode(other)

		if ignore_case or (ignore_case is None and self._equal_ignore_case):
			first, second = first.lower(), second.lower()

		if ignore_slash or (ignore_slash is None and self._equal_ignore_slash):
			first = os.path.normpath(first).replace('\\','/')
			second = os.path.normpath(second).replace('\\','/')
			first = [f for f in first.split('/') if f]
			second = [s for s in second.split('/') if s]

		return first == second

	def exactly(self, other):
		return unicode(self) == unicode(other)

	def contains(self, other):
		"""Checks if ``other`` is part of ``self``, Disregards back/forward slash and case: ::

		   >>> 'c:/program' in 'C:\\Program Files'
		   False
		   >>> Path('C:\\Program Files').contains('c:/program')
		   True
		"""
		first = unicode(self).replace('\\', '/')
		second = unicode(other).replace('\\', '/')

		if (os.name=='nt' and not case) or case is False:
			first, second = first.lower(), second.lower()

		return second in first

	def insert(self, string, first=False):
		'''Inserts given text at beginning or end (default) of file name.
		Returns new path object.
		'''
		if first:
			return self.__class__(self.parent / string + self.name)
		name, ext = self.splitext()
		return self.__class__(name + string + ext, self._backslash)

	def slash(self, backslash=None): # > PathStr
		'''Return new path object with forward or backward slashes only.
		This will use the OS default, unless backslash is True or False.'''
		# todo: maintain backslash
		if backslash is None:
			backslash = os.name=='nt'
		return self.__class__(_base(self), backslash=backslash)
##		if backslash:
##			self = self.__class__(self.replace('/', '\\'), backslash=True)
##		else:
##			self = self.__class__(self.str.replace('\\', '/'))
##		return self

	#@classmethod
	def fnmatch(self, pattern, case=None, img=False, vid=False, pth=''):
		'''
		Return True if name matches the given pattern. ::

		  *       matches everything
		  ?       matches any single character
		  [seq]   matches any character in seq
		  [!seq]  matches any char not in seq

		Performs match on ``self``. To  pass a filename
		to match on, like with the default fnmatch command, use ``pth``. ::

		  >>> Path('hello.py').fnmatch('*.py')
		  True
		  >>> Path().fnmatch('*.py', pth='hello.py')
		  True
		  >>> import fnmatch
		  >>> fnmatch('hello.py', '*.py')
		  False

		TODO: Follow Path or fnmatch

		Pattern may be passed as ``str`` or as ``list`` of several patterns to match
		against: ::

		  >>> Path('hello.txt').fnmatch(('*.py', '*.txt'))
		  True

		Use ``case`` if match *must* be (or not be) case sensitive. Default is same
		as os default; case insensitive on Windows, case sensitive on Linux.

		If ``img``, matches against default list of image file extensions:
		*png jpg exr dpx psd png tif tga gif iff*

		If ``vid``, matches against default list of movie file extensions:
		*mov avi mp4 mpg mpeg mkv*
		'''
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


#-------------------------------------------------------------------------------
#-------------------------------------------------------------------------------
#-------------------------------------------------------------------------------
#-------------------------------------------------------------------------------



class _OrendorffPath(PathStr):
	"""Mixin for the Path class. This can NOT be used on their own. The only
	reason this is kept in a mixin class, is to make navigating the code a
	tiny bit easier. We should probably combine everything into one class,
	but then we'll loose most of the Git Blame history"""

	def __getattr__(self, key, value=None):
		if key=='realpath':
			return self.__class__(os_path.realpath(self), self._backslash)

		# Lets just be nice and allow usage of some standard os_path functions.
		if key=='dirname':
			return self.parent
		if key=='basename':
			return self.name

		raise TypeError("Path has no attribute or method named '%s'" % key)

	@classmethod
	def cwd(cls):
		""" Return the current working directory as a path object. """
		return cls(_getcwd())
	#cwd = getcwd


	# --- Operations on path strings.

	isabs = os_path.isabs
	def abspath(self):
		'''``os.path.abspath`` - Return the absolute version of a path.'''
		return self.__class__(os_path.abspath(self), self._backslash)
	absolute = abspath

	''' DEPRECATED
	def realpath(self):      return self.__class__(os_path.realpath(self))
	'''
	def expanduser(self):
		'''``os.path.expanduser``
		Expand ~ and ~user constructs, eg $HOME.'''
		return self.__class__(os_path.expanduser(self), self._backslash)

	def expandvars(self):
		return self.__class__(os_path.expandvars(self), self._backslash)

	def expand(self):
		""" Clean up a filename by calling expandvars(),
		expanduser(), and normpath() on it.

		This is commonly everything needed to clean up a filename
		read from a configuration file, for example.
		"""
		return self.expandvars().expanduser().normpath()


	def glob(self, pattern):
		""" Return a list of path objects that match the pattern.

		pattern - a path relative to this directory, with wildcards.

		For example, path('/users').glob('*/bin/*') returns a list
		of all the files users have in their bin directories.
		"""
		import glob
		cls = self.__class__
		return [cls(s, self._backslash)
		        for s in glob.glob(_base(self / pattern))]


	# --- Reading or writing an entire file at once.
	# MOVED TO SEPARATE MODULE
	# --- Methods for querying the filesystem.

	def exists(self):
		return os_path.exists(self)

	def isdir(self):
		'''``os.path.isdir``. True if path is a directory.'''
		return os_path.isdir(self)

	isfile = os_path.isfile
	islink = os_path.islink
	ismount = os_path.ismount

	def isunc(self):
		return (self.startswith('\\\\') or self.startswith('//')) and ':' not in self

	if hasattr(os_path, 'samefile'):
		samefile = os_path.samefile

	if hasattr(os, 'access'): # todo: linux only?
		def access(self, mode):
			"""``os.access`` - Return true if current user has access to this path.

			mode - One of the constants ``os.F_OK``, ``os.R_OK``, ``os.W_OK``, ``os.X_OK``
			"""
			return os.access(self, mode)

	def stat(self):
		"""``os.stat`` - Perform a stat() system call on this path. """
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
		if os.name == 'nt':
			try:
				import win32security
			except:
				raise Exception("Path.owner requires win32all to be installed")
			desc = win32security.GetFileSecurity(
				self, win32security.OWNER_SECURITY_INFORMATION)
			sid = desc.GetSecurityDescriptorOwner()
			account, domain, typecode = win32security.LookupAccountSid(None, sid)
			return domain + u'\\' + account
		else:
			try:
				import pwd
			except:
				raise Exception("Path.owner is not implemented on this platform.")
			st = self.stat()
			return pwd.getpwuid(st.st_uid).pw_name

	owner = property(
		get_owner, None, None,
		""" Name of the owner of this file or directory. """)

	# --- Modifying operations on files and directories
	#set_time = utime # linux only?

	def chmod(self, mode):
		'''Change the access permissions of a file. Unix only.'''
		os.chmod(self, mode)

	### chown  # linux only?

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
		if remove_existing and os_path.exists(new):
			# Raise if renaming to a path that is already a folder - to prevent accidental folder deletion
			if os_path.isdir(new):
				raise  OSError('A folder with the same name already exists')
			os.remove(new)
		if os_path.dirname(new): # not if new is in current working dir
			self.mkdir(os_path.dirname(new))
		os.rename(self, new) # todo: OS.error doesnt include dir name
		return self.__class__(new, self._backslash) #jj

	def renamefile(self, new, remove_existing=False):
		return self.rename(self.parent/new, remove_existing)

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
		return self.__class__(new, self._backslash)

	def move_to(self, destination_dir, mkdir=True):
		'''Move self to given folder.

		This is *not* the same as the standard ``os.rename`` command in that we
		`*only* pass the target directory, not the file name as well. Use
		``Path.rename`` for that.

		TODO: working dir
		'''
		# TODO: maybe option to skip mkdir and test. Or just use rename
		destination = destination_dir + '/' + self.name
		if qshot.DEV:
			destination = self.__class__(destination, self._backslash)
			if destination.name == self.name and destination.isdir():
				raise Exception("Cannot copy a file into a folder with the same name as the file itself. Use 'Path.copy()' to do this.")

		if mkdir:
			destination_dir = self.__class__(destination_dir, self._backslash) # make path
			destination_dir.mkdir()
		rename = self.__class__('%s/%s' % (destination_dir, os_path.basename(self)),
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

	def touch(self):
		'''Set the access/modified times of this file to the current time.'''
		fd = os.open(self, os.O_WRONLY | os.O_CREAT, 0666) # py3 incmpatible
		os.close(fd)
		os.utime(self, None)
		return self #jj

	#def remove(self): ?
	#	os.remove(self)


##	# --- Links
##	# jj: moved unix only stuff
##	def unlink(self):
##		os.unlink(self)
##		return self
##
##	if hasattr(os, 'chown'):
##		def chown(self, uid, gid):
##			os.chown(self, uid, gid)
##
##	if hasattr(os, 'statvfs'):
##		def statvfs(self):
##			""" Perform a statvfs() system call on this path. """
##			return os.statvfs(self)
##
##	if hasattr(os, 'pathconf'):
##		def pathconf(self, name):
##			return os.pathconf(self, name)
##
##	try:
##		import grp
##		def get_groupname(self):
##			"""get the group name for this file"""
##			return grp.getgrgid(self.stat().st_gid).gr_name
##		groupname = property( get_groupname )
##
##		def chgrp(self, group):
##			if isinstance(group, basestring):
##				group = grp.getgrnam(group).gr_gid
##			os.chown( self, -1, group )
##	except:
##		pass
##
##	if hasattr(os, 'link'):
##		def link(self, newpath):
##			""" Create a hard link at 'newpath', pointing to this file. """
##			os.link(self, newpath)
##
##	if hasattr(os, 'symlink'):
##		def symlink(self, newlink):
##			""" Create a symbolic link at 'newlink', pointing here. """
##			os.symlink(self, newlink)
##
##	if hasattr(os, 'readlink'):
##		def readlink(self):
##			""" Return the path to which this symbolic link points.
##
##            The result may be an absolute or a relative path.
##            """
##			return self.__class__(os.readlink(self), self._backslash)
##
##		def readlinkabs(self):
##			""" Return the path to which this symbolic link points.
##
##            The result is always an absolute path.
##            """
##			p = self.readlink()
##			if p.isabs():
##				return p
##			else:
##				return (self.parent / p).abspath()
##
##
##	# --- Special stuff from os
##
##	if hasattr(os, 'chroot'):
##		def chroot(self):
##			os.chroot(self)

	if hasattr(os, 'startfile'): # windows only. todo: whats the linux equivalent
		def startfile(self):
			try:
				os.startfile(self)
			except WindowsError as err:
				# See if this is an UNC path with forward slashes.
				# If so, switch to backslashes and try again
				if self.startswith('//'):
					os.startfile(self.slash(True))
				else:
					raise err
			return self

		load = startfile

	def selectfile(self):
		if self.exists():
			import subprocess
			subprocess.Popen(r'explorer /select, "%s"' % self.bslash)
		else:
			raise OSError(self.bslash+' not found')
		return self


#-------------------------------------------------------------------------------
#-------------------------------------------------------------------------------
#-------------------------------------------------------------------------------
#-------------------------------------------------------------------------------

class _FileOperations(object):
	"""Mixin for the Path class. This can NOT be used on their own. The only
	reason this is kept in a mixin class, is to make navigating the code a
	tiny bit easier. We should probably combine everything into one class,
	but then we'll loose most of the Git Blame history"""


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
		folderCreated=0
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
				folderCreated=1
			if tail:
				os.mkdir(newdir)
				folderCreated=2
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
			if file_.isdir():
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
				if file_.isdir(): # duplication
					raise OSError('A directory named %s already exists' % file_.name)
				#else:
				#	raise(err)
		except:
			return None
		return file_
	#createFile = mkfile

	def delete(self, errors='strict'):
		'''Combines ``remove`` (delete file) and rmtree (delete folder, including subfolders).
		TODO: Recursive delete if error
		'''
		try:
			if self.isdir():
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




	#def delete_children(


	def remove(self, errors='strict'):
		'''Remove file.

		Returns True if successful (or file didn't exist in the first place),
		Raise if failed, unless ``errors`` is 'warn' or 'ignore'.

		:TODO: Error handling'''
		if self.isdir():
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
		if self.isfile():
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
	#rmtree = rmdir

	def copy_to(self, destination_dir, **kwargs):
		'''Same as `copy``, except it takes the target directory as argument;
		excluding the file name.'''
		destination = destination_dir + '/' + self.name
		if qshot.DEV:
			if destination_dir.name == self.name and '.' in self.name and self.isfile():
				raise Exception("Cannot copy a file into a folder with the same name as the file itself. Use 'Path.copy()' to do this.")

		return self.copy(destination, **kwargs)

	def copy(self,
	         destination = '',
	         copy2 = True,
	         errors = 'strict',
	         prnt = False, verbosity = 0,
	         skip_existing = False,
	         overwrite = False,
	         overwrite_older = False,
	         rename = False,
	         rename_existing = False):
		'''Copy a file. Same as shutil.copy2, but has different options when target exists.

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
		:Return: ``Path(destination)``
		  Destination path object if all went well. None if copy failed.
		:todo:
		   Use win32
		:todo: fix for ``self.__cls__.copy()``

		'''
##		:param Path backupdir:
##		  If file with the same name exists in the target location, move it to this
##		  dir; and rename it if ``rename_existing``.
##		:param str rename_pattern:
##		  How to rename rename on name clash. *'_date_time', '_num', ' (num)', etc.
##		:param function handle_clashes_func:
##		  Pass a custom function to handle filename clashes. The function must take
##		  source and target paths as arguments.

		if prnt and not verbosity:
			print('Path.copy(): prnt argument is deprecated') # breakpoint 2015-09-02
			verbosity = 1
		if verbosity:
			print(self, '>\n', destination, '\n')

		if not destination:
			raise ValueError("'Must pass 'destination'")

		if not isinstance(destination, self.__class__):
			destination = self.__class__(destination, self._backslash) # probably don't need this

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
			# 2015-03-18 - moved rename/rename_existing evaluation first when file exists
			if rename_existing:
				# Schedule the existing target file to be renamed (we do this once the copying is done)
				if verbosity==2:
					print('    destination exists; rename old')
				target_rename_old = True

			elif rename:
				# Automatically rename the new item we're copying
				destination = self.__class__(self._copy_autoRename(destination),
				                             self._backslash)

			else:
				compare_age = self._copy_compare(destination)

				if compare_age=='destination same':
					# source and dest are identical; nothing more to do.
					if verbosity==2:
						print('    destination exists / is same age; abort')
					#if errors=='strict'
					# 2014-07-22 return destination even if it exists
					return destination

				if not overwrite and not overwrite_older:
					raise OSError('Target exists')

				if compare_age=='destination newer' and not overwrite:
					raise OSError('A newer file with the same name exists in the target destination')

				elif overwrite or (overwrite_older and compare_age=='destination older'):
					# Schedule old file to be deleted
					target_delete_old = True

				else:
					#return self._copy_handleErrors('exists')
					raise OSError('Target exists')
		#del(compare_age, rename_existing)

		if not os.path.exists(os.path.dirname(destination)):#os.path.exists(os.path.dirname(destination)):if verbosity==2:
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
			dest_renamed = self.__class__(destination, self._backslash).append_date()
			i = 1
			while dest_renamed.exists():
				splat = dest_renamed.splitext()
				dest_renamed = self.__class__('%s (%s)%s' % (splat[0], i, splat[1]),
				                              self._backslash)

			try:
				destination.rename(dest_renamed)
			except Exception as err:
				print('Copy operation failed:\nSource: %s\nTarget: %s' % (self, destination))
				raise err

		copy_result = self._do_copy_shutil(copy2, shutil, destination)

		if isinstance(copy_result, Exception) and (target_rename_old or target_delete_old):
			# Copy failed. The target file existed and has been temporarly renamed
			# Rename it back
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
			## okay, we managed to rename it back. Now raise the original exception
			raise(rename_error)

		delete_old_result = None
		if target_delete_old:
			# The original file in the target location was renamed before the copy; now delete it
			try:
				dest_renamed.remove()
				delete_old_result = True
			except Exception as err:
				# Deleting the original file. This is annoying but not critical
				print('\n'.join(('Copy succeeded. A file already existed in the target location. '
			           "This was renamed to '%s', but " % dest_renamed.name,
			           "deleting it after the copy operation failed."
			           "Please remove this file manually")))

		if isinstance(copy_result, Exception):
			#prinxt ('\nFailed to copy\n%s\nto\n%s\n'  % (self, destination)+\
			#      copy_result.__class__.__name__ + ': ' + str(copy_result) )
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
			self.__class__(destination + '-COPY_TEMP',
			               self._backslash).rename(destination)
			"""if os.path.exists(destination):
				# todoL this exists check is redundant most of the time
				os.remove(destination)
			os.rename((destination + '-COPY_TEMP'), destination)
			# Rename the copied file to its proper name
			#p = self.__class__(destination + '-COPY_TEMP')
			#p.rename(destination)
			"""
		except Exception as err:
			copy_result = err
		return copy_result

	def _copy_handleErrors(self, err):
		#prinxt err, self, destination
		return err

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
			return self._copy_handleErrors('destination newer')
		elif self.newer(destination):
	##		prinxt '\nDestination file is older\n\t%s\n\t%s\n\t%s\n\t%s'\
	##			   % (self.slash(), self.date().modified,
	##				  destination.slash(), destination.date().modified)
			return 'destination older'
		else:
			if os.path.getsize(self) == os.path.getsize(destination):
				return self._copy_handleErrors('destination same')
			else:
				raise NotImplementedError
		return False

##	def _copy_remove_existing_target_file(self, destination):
##		# TODO: error handling
##		# TODO: Maybe temp rename until copy succeeds
##		try:
##			os.remove(destination)
##		except OSError, err:
##			prinxt err.message
##			prinxt 'Failed to remove existing file. Try again some other time.' % destination

########################################################################
class _Stat(object):
	"""Mixin for the Path class. This can NOT be used on their own. The only
	reason this is kept in a mixin class, is to make navigating the code a
	tiny bit easier. We should probably combine everything into one class,
	but then we'll loose most of the Git Blame history"""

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

		if prnt:
			self.name, self.modified().datetime
			other, Path(other).modified().datetime
			[False, True][older]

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
		if content and self._bytes() != Path(other)._bytes():
			return False

		return True

	def created(self):
		'''``os.path.getctime`` - Return creation time of the file as a TimeFloat object.

		Call with ``p.created().datetime``, ``p.created().str`` etc for different
		date formatting. See :class:`~qshot.lib.helpers.TimeFloat` for details.
		'''
		return TimeFloat(os.path.getctime(self))


	#getatime = os.path.getatime
	def accessed(self):
		"""``os.path.getatime`` - Return last access time of the file as a
		:class:`~qshot.lib.helpers.TimeFloat` object. """
		return TimeFloat(os.path.getatime(self))


	def modified(self):
		"""``os.path.getmtime`` - Return creation time of the file as a
		:class:`~qshot.lib.helpers.TimeFloat` object. """
		return TimeFloat(os.path.getmtime(self))

	def set_time_linux(self, arg=None, which='ma'):
		"""
		Set the access and modified times of this file. ::

		  # Set access/modified time to now:
		  self.set_time()

		  # Set  access/modified time to 1 second ago:
		  self.set_time(-1)

		# The rest hasn't been implemented yet. Sorry.
		"""

		if not arg:
			os.utime(self, None)
		elif isinstance(arg, int):
			os.utime(self, None) # hahahaha
			os.utime(self, (arg, os_path.getmtime(self)))
		if os_path.getmtime(self) == mtime:
			raise Exception('Setting time failed')
		return self.modified()

	def size_bytes(self):
		return os_path.getsize(self)

	def size_kb(self):
		size = os_path.getsize(self)
		return round(size/float((2**20)/(2**10)),2)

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
		if now:# or not os_path.exists(self):
			import datetime
			datestr = datetime.datetime.now().strftime(format)
		else:
			modified = (Path(date_of).modified().datetime
			            if date_of else self.modified().datetime)

			datestr = modified.strftime(format)
		new_name =  self.splitext()[0] + separator + datestr + self.ext
		return self.__class__(self.parent, new_name, self._backslash)


class _ReadWrite(object):
	"""Mixin for the Path class. This can NOT be used on their own. The only
	reason this is kept in a mixin class, is to make navigating the code a
	tiny bit easier. We should probably combine everything into one class,
	but then we'll loose most of the Git Blame history"""

	def write(self, data='', encoding=None, errors='strict', linesep=os.linesep,
	          append=False, pickle=None):
		'''Writes data to file.

		If ``pickle`` is ``True``, writes file with cPickle.
		'''
		if pickle:
			import cPickle

			# Make parent dir and open file.
			if self.parent:
				self.mkdir(self.parent)
				FILE = open(self, 'w')
			else: # self is just the file name
				FILE = open(self.cwd()/self, 'w')

			cPickle.dump(data, FILE)
			FILE.close()

		elif isinstance(data, list) or isinstance(data, tuple):
			self.write_lines(data, encoding, errors, linesep, append)
		else:
			self.write_text(data, encoding, errors, linesep, append)

		return self


	def open(self, mode='r'):
		""" Open this file. Creates the file if it doesnt exist. Returns a file object. """
		if self.isdir():
			raise Exception("'%s' is a directory. Cannot write." % self)
		if not os.path.exists(self):
			self.mkfile()
		return file(self, mode)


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
			import cPickle
			FILE = open(self, 'r')
			try:
				data = cPickle.load(FILE)
			except Exception as err:
				FILE.close()
				raise err

			FILE.close()
			return data

		if encoding is None:
			# 8-bit
			f = self.open(_textmode)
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
		r""" Write the given text to this file.

		The default behavior is to overwrite any existing file; to append instead,
		call with ``append=True``.

		There are two differences between ``Path.write_text()`` and
		``Path._write_bytes()``: newline handling and Unicode handling. See below.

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
		"""
		# FixMe: Line ending mess

		##if isinstance(text, unicode):
		##	if linesep:
		##		# Convert all standard end-of-line sequences to
		##		# ordinary newline characters.
		##		for end in ('\r\n', u'\r\x85', '\r', u'\x85', u'\u2028', '\n'):
		##			if end != linesep:
		##				text = text.replace(end, linesep)
		##	if encoding is None:
		##		# Let's just shut up and use utf-8, rather than the system default
		##		encoding = DEFAULT_ENCODING
		##		#encoding = sys.getdefaultencoding()
		##	bytes = text.encode(encoding, errors)
		##	self.write_bytes(bytes, append)
		##else:
		##	# It is an error to specify an encoding if 'text' is an 8-bit string.
		##	if encoding:
		##		raise TypeError('Encoding can only be used with unicode, not strings')
		##
		##	if linesep:
		##		for end in ('\r\n', '\r', '\n'):
		##			if end != linesep:
		##				text = text.replace(end, linesep)
		##
		##	with open(self, 'a' if append else 'w') as f:
		##		f.write(text)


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
				encoding = DEFAULT_ENCODING
				#encoding = sys.getdefaultencoding()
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
		return self #jj
	#write = write_text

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
			f = self.open(_textmode)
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
				isUnicode = isinstance(line, basestring) # what?
				if linesep is not None:
					# Strip off any existing line-end and add the
					# specified linesep string.
					if isUnicode:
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
				if isUnicode:
					if encoding is None:
						encoding = sys.getdefaultencoding()
					line = line.encode(encoding, errors)
				f.write(line)
		finally:
			f.close()
		return self


class _WalkList(object):
	"""Mixin for the Path class. This can NOT be used on their own. The only
	reason this is kept in a mixin class, is to make navigating the code a
	tiny bit easier. We should probably combine everything into one class,
	but then we'll loose most of the Git Blame history"""

	def dirs(self, pattern=None, realpath=False):
		"""List of this directory's subdirectories.

		The elements of the list are path objects.
		This does not walk recursively into subdirectories
		(but see path.walkdirs).

		With the optional 'pattern' argument, this only lists
		directories whose names match the given pattern.  For
		example, d.dirs('build-*').

		Returns |FileList| object.
		"""
		if not self.exists():
			raise PathMissing(self, locals())

		if realpath:
			###return [p.realpath() for p in self.listdir(pattern) if p.isdir()]
			return FILELIST([p.realpath() for p in self.listdir(pattern) if _isdir(p)]) # listdir type
		else:
			###return [p for p in self.listdir(pattern) if p.isdir()]
			return FILELIST([p for p in self.listdir(pattern) if _isdir(p)])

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

		Returns |FileList| of ``unicode`` or |Path| objects. Returns empty list if result is None.

		Note that this is significantly slower than |Path.listdir|, as we have to access
		each child item in the file system to see if it is a file or folder. To speed
		things up, call with ``guess=True``, to only return files whose last two or
		three characters are a suffix - ie *myFile.jpg* versus *myFolder*. For folders
		containing thousands of files, the difference can be several seconds.

		Additionally, call with ``fast=True`` to return result as text strings, not
		Path objects. This makes a big difference on large collections of files.

		By default, listing 20 000 files may take 11 seconds. With ``fast``, it may
		take 9 seconds; with ``guess``, 3.4 seconds; and with ``fast`` and
		``guess``, 2.25 seconds.

		This does not list contents of subdirectories. Use |path.walkfiles| for that.

		"""
		"""
		Benchmark on 19 000 files:

		os.listdir: 2.437 seconds        default
		Path.files: 13.391 seconds       old version
		files full: 12.937 seconds       return Path, check isfile
		files fast: 11.61 seconds        return unicode, check isfile
		files guess: 4.625 seconds       return Path, don't check
		files fast guess: 2.969 seconds  return unicode, don't check.

		##	tm = time.time()
		##	filelist = win_listdir()
		##	prinxt "win32: %s seconds" % round(time.time()-tm, 4)

		import time
		tm = time.time()
		filelist = os.listdir(FOLDER)
		print("os.listdir: %s seconds" % round(time.time()-tm, 4))

		tm = time.time()
		filelist = Path(FOLDER).files()
		print("Path.files: %s seconds" % round(time.time()-tm, 4))

		tm = time.time()
		filelist_full = files(FOLDER)
		print("files full: %s seconds" % round(time.time()-tm, 4))

		tm = time.time()
		filelist_fast = files(FOLDER, fast=True)
		print("files fast: %s seconds" % round(time.time()-tm, 4))

		tm = time.time()
		filelist_guess = files(FOLDER, guess=True)
		print("files guess: %s seconds" % round(time.time()-tm, 4))

		tm = time.time()
		filelist_fast_guess = files(FOLDER, fast=True, guess=True)
		print("files fast guess: %s seconds" % round(time.time()-tm, 4))

		expect = [(filelist_full[0], Path), (filelist_fast[0], unicode),
				 (filelist_guess[0], Path), (filelist_fast_guess[0], unicode)]
		assert all([isinstance(e[0],e[1]) for e in expect])

		"""
		# do not start dir if file exists
		if not fast and not os.path.exists(self):
			raise PathMissing(unicode(self), locals())

		filelist = self.listdir(pattern, types, fast)
		if guess:
			return [p for p in filelist if len(_splitext(p)[1])>2]

		if len(filelist) >200 and pattern and '.' in pattern:
			print("Warning: Path.files('%s') is a lot slower than Path.listdir" % pattern)

		return [p for p in filelist if _isfile(p)]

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

		Returns |FileList| of |Path| objects. Returns empty list if result is None.
		'''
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
			#try:
			names = sorted(set(matched), key=lambda x: x.lower())

		if not names:
			return []

		sep = '/'
		filelist = [_base(self) + sep + name for name in names]
		if fast:
			return filelist
		else:
			return [self.__class__(f, self._backslash) for f in filelist]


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
	         ignore_svn = True,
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

		   for f in Path('c:/').walk():
			   print(f)

		Note that walking can be quite slow, as we need to check if every item
		found is a directory, in order to know if we should walk into it. Walking
		can be optimized significantly by passing ``guess=True``, in which case the
		walker regards any item with a suffix longer than a single character as a
		file. This means that any folder containing a dot in its name may end up
		not being walked, but the speed difference is huge, so use at your own
		risk. ::

		  walk = [f in Path(FOLDER).walk()]
		  # 6000 files, 3.8 seconds
		  walk = [f in Path(FOLDER).walk(guess)]
		  # 6000 files, 0.6 seconds
		"""

		'''
		##					# if no .suffix of 3 letters or more, assume this is a dir
		##					#  this is very very primitive
		##					isdir = len(_splitext(child)[1]) >= 5 # jkjkkk.jpg > .jpg
		##					name = os.path.basename(child)
		##					if not isdir and (name[0],name[4])==(name[0],name[4])\
		##					   and all([x.isdigit() for x in (name[1],name[2],name[3],name[5])]):
		##						isdir = True
		##					if isdir and _splitext(child)[1] in ('.jpeg','.tiff'):
		##						isdir = False
		#ext = _splitext(child)[1][1:]
		#if ext in ('png jpg tif jpeg tiff exr dpx tga mov avi mpg mpeg'):
		#else '''

		# todo: if pattern matching files, also yields dirs

		args = locals().copy()
		del(args['self'])
		del(pattern, fast, guess, errors, regex, dir_pattern,
	         dir_regex, ignore, ignore_dirs, ignore_svn, ignore_git,
	         ignore_mayaSwatches, ignore_dot_dirs, files, dirs, prnt,
	         FILES_RIGHT_AWAY, CALLBACK)

		import re
		from fnmatch import fnmatch # only if...

		if not self.exists():
			raise PathMissing(self, locals())

		#if ignore:
		if isinstance(args['ignore'], basestring):
			args['ignore'] = args['ignore'],

		args['ignore_dirs'] = args['ignore_dirs'] or []

		if  args['ignore_git'] and '.git' not in args['ignore_dirs']:
			args['ignore_dirs'].append('.git')

		if args['ignore_svn'] and '.svn' not in args['ignore_dirs']:
			args['ignore_dirs'].append('.svn')

		if args['ignore_mayaSwatches'] and '.mayaSwatches' not in args['ignore_dirs']:
			args['ignore_dirs'].append('.mayaSwatches')

		if args['errors'] not in ('panic', 'strict', 'warn', 'ignore'):
			raise ValueError("invalid errors argument. Expected 'panic', 'strict', 'warn', or 'ignore'")

		#try:
		children = self.listdir(fast=args['fast'])
		#except Exception, exc:
		#	_handleException(exc,errors,
		#					 PathWalkWarning("Unable to list directory '%s': %%(exc)s" % self ))

		for child in children:
			ext = _splitext(child)[1][1:]
			if args['guess'] and ext in ('png jpg tif jpeg tiff exr dpx tga '
			                             'mov avi mpg mpeg ma mb obj ztl dat bin'
			                             'xml py pyc htm html csv txt doc').split(' '):
				isdir = False
			else:
				isdir = _isdir(child)
				##					try:
				##						isdir = _isdir(child)
				##					except Exception as exc:
				##						if guess:
				##							continue
				##						_handleException(exc,errors,PathWalkWarning("Unable to access '%s': %%(exc)s" % self))

			if isdir:
				if args['ignore_dirs']:
					if _split(child)[-1] in args['ignore_dirs']:
						continue

				if args['ignore_dot_dirs']:
					if _split(child)[-1].startswith('.'):
						continue

				# pattern matching on dir specifically
				childname = os.path.basename(child)
				if (not args['dir_pattern'] or fnmatch(childname, dir_pattern)) \
				   and (not args['dir_regex'] or re.match(regex, childname)):
					if args['ignore']:
						if any([fnmatch(childname, ptrn) for ptrn in ignore]):
							continue


##					if args['FILES_RIGHT_AWAY']:
##						parentdir = child
##						files = self.__class__(child).files()
##						yield args['CALLBACK'] and args['CALLBACK'](**locals()) or files
##
##						for item in child.walk(**args):
##							yield args['CALLBACK'] and args['CALLBACK'](**locals())
##
##							#, (child, 'dir')][yield_type]
##					else:

					if args['dirs']: # todo: fnmatch on folders when pattern is passed
						#yield args['CALLBACK'] and args['CALLBACK'](**locals()) or item
						# FIRE CALLBACK here, then yield
						yield child

					if args['prnt']:
						print('scanning', child)
					if args['fast']: # if fast is True, its's only a string at this point, so cast to Path
						child = Path(child) # nnooooo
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
						#yield args['CALLBACK'] and args['CALLBACK'](**locals()) or child
						# FIRE CALLBACK here, then yield
						yield child


	def walkdirs(self, **kwargs):
		""" D.walkdirs() -> iterator over subdirs, recursively.

		Takes (mostly) the same arguments as ``Path.walk()``.
		"""
		if not self.exists():
			raise PathMissing(self, locals())

		return self.walk(files=False, **kwargs)

	def emptydirs(self):
		"""
		Recursively yield names of *empty* directories.

		These are the only paths omitted when using ``walkfiles``.
		"""
		if not self.exists():
			raise PathMissing(self, locals())

		if not os.listdir(thisdir):
			# if the directory is empty.. then yield it
			yield thisdir
		for child in os.listdir(thisdir):
			thischild = join(thisdir, child)
			if isdir(thischild):
				for emptydir in emptydirs(thischild):
					yield emptydir

	def walkfiles(self, **kwargs):
		""" D.walkfiles() -> iterator over files, recursively.

		Takes (mostly) the same arguments as ``Path.walk()``.
		"""
		if not self.exists():
			raise PathMissing(self, locals())

		return self.walk(dirs=False, **kwargs)
		##		import fnmatch, re
	##		if errors not in ('strict', 'warn', 'ignore'):
	##			raise ValueError("invalid errors parameter")
	##
	##		try:
	##			dirs = self.dirs(realpath=realpath)
	##		except Exception, exc:
	##			_handleException(exc,errors,PathWalkWarning("Unable to list directory '%s': %%(exc)s" % self))
	##		else:
	##			parent_realpath = None
	##			for child in dirs:
	##				if '.svn' in child:
	##					continue
	##				if prnt:
	##					prinxt 'scanning', child
	##				if ( pattern is None or child.fnmatch(pattern) ) and ( regex is None or re.match( regex, child.name ) ):
	##					if child.islink():
	##						if parent_realpath is None:
	##							parent_realpath = self.realpath()
	##						if realpath:
	##							child_realpath = child
	##						else:
	##							child_realpath = child.realpath()
	##						# check for infinite recursion
	##						if child_realpath == parent_realpath or parent_realpath.startswith( child_realpath + os.path.sep ):
	##							#prinxt "skipping %s to prevent infinite recursion" % child
	##							continue
	##						else:
	##							yield child
	##					else:
	##						yield child
	##
	##					for subsubdir in child.walkdirs(pattern, errors=errors, realpath=realpath, regex=regex):
	##						yield subsubdir

	def walkfiles2(self, pattern=None, errors='warn', regex=None, prnt=False):
		""" **DEPRECATED**. iterator over files in D, recursively.

		The optional argument, pattern, limits the results to files
		with names that match the pattern.  For example,
		mydir.walkfiles('*.tmp') yields only files with the .tmp
		extension.
		"""
		import datetime
		import fnmatch, re
		if errors not in ('strict', 'warn', 'ignore'):
			raise ValueError("invalid errors parameter")

		try:
			childList = self.listdir()
		except Exception as exc:
			_handleException(exc,errors,PathWalkWarning("Unable to list directory '%s': %%(exc)s" % self))
		else:
			for child in childList:
				try:
					isfile = child.isfile()
					isdir = not isfile and child.isdir()
				except Exception as exc:
					_handleException(exc,errors,PathWalkWarning("Unable to access '%s': %%(exc)s" % self) )
				else:
					if isfile:
						if ( pattern is None or pattern in child ) \
						   and ( regex is None or re.match( regex, child.name ) ):#child.fnmatch(pattern)
							yield child
					elif isdir:
						if '.svn' in child:
							continue
						if prnt:
							print('scanning', child)
						for f in child.walkfiles(pattern=pattern, errors=errors, regex=regex):
							yield f


class Path(_OrendorffPath, _FileOperations, _ReadWrite, _WalkList, _Stat):
	#__doc__ = qpath_lib._doc.DOC
	ISDIR = None
	ISFILE = None

	def format(self, *args, **kwargs):
		return self.__class__(unicode(self).format(*args,**kwargs),
		                      self._backslash)

	PathMissing = PathMissing
	'''Missing path exception'''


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

		raise AttributeError("class %s has no attribute '%s'" % (self.__class__.__name__, key))

	@classmethod
	def chdir(self, pth=''):#hmmmm
		'''Set ``self`` as the current working directory.'''
		os.chdir(pth or self)

	def relpath(self, rel_path_to='', lowercase=True):
		if lowercase:
			p1, p2 = self.lower(), rel_path_to.lower()
		else:
			p1, p2 = self.lower(), rel_path_to.lower()
		return self.__class__(os.path.relpath(p2, p1))


	def ___util(self):
		'''Just a helper for easier IDE navigation, sorry/'''
		pass

	def set_time(self, offset=0, now=True,
	              cr=False, md=True, ac=False,
	              d=False, h=False, m=False, s=False):
		'''
		Sets file's creation, modified and/or accessed dates.

		**TODO: NOT SURE IF THIS WORKS.**

		:param int offset: The amount of time to offset.
		:param bool now:
		  Offset relative to the current time. If False, offsets
		  relative to original file creation date.
		:param bool cr: Change creation date (default False).
		:param bool md: Change modified date (default ``True``).
		:param bool ac: Change accessed date (default False).
		:param bool d: Value of ``offset`` should be applied in days.
		:param bool h: Value of ``offset`` should be applied in hours (default True).
		:param bool m: Value of ``offset`` should be applied in minutes.
		:param bool s: Value of ``offset`` should be applied in seconds.

		.. note::
		   This works only on Windows and requires the ``pywin32`` package. ::

		  >>> p = Path().tempfile()
		  >>> time1 = p.modified().datetime
		  >>> p.set_time(1) # add 1 hour
		  ...
		  >>> time2 = p.modified().datetime
		  >>> (time2 - time1).seconds / 60
		  60
		'''
		if not os.name=='nt':
			return False
		import datetime
		import win32file as wf
		from pywintypes import Time

		if d+h+s+m == 0:
			#raise TypeError('h, m or s must be True')
			h = True
		if d+h+s+m > 1:
			raise ValueError('Only one argument out of d, h, m and s can be True')

		if m: mult = 60
		if h: mult = 3600
		if d: mult = 86400

		x = wf.CreateFile(self,
			         wf.GENERIC_READ+wf.GENERIC_WRITE,
			wf.FILE_SHARE_WRITE,None,wf.OPEN_EXISTING,wf.FILE_FLAG_BACKUP_SEMANTICS,0)

		# Returns a file's creation, last access, and modification times.
		c,a,m = wf.GetFileTime(x)

		def t(orig):
			return (orig, int(Time(datetime.datetime.now())))[now]

		C =  cr and Time(t(c) + (offset*mult)) or None
		A =  ac and Time(t(a) + (offset*mult)) or None
		M =  md and Time(t(m) + (offset*mult)) or None

		wf.SetFileTime(x, C, A, M)
		return self.created(), self.modified(), self.accessed()


	def zipfiles(self, files='', prnt=False):
		'''Zip given list of files to zip archive using ``self`` as zip file path.::

		   p = Path('/happyfile.zip')
		   p.zipfiles([Path().temp(), Path.temp()])
		'''
		if '.zip' not in self:
			raise ValueError('Path object must have zip extension')
		if self.exists():
			raise Exception('A file named %s already exists in %s' % (self.name, self.parent))

		import zipfile
		a = zipfile.ZipFile(self, 'w', zipfile.ZIP_DEFLATED)
		for f in files:
			if prnt:
				print("archiving file %s" % f)
			a.write(f)
		a.close()
		return self

	#@classmethod # cannot use w contextmanager
	def tempfile(class_, prefix='python_temp_', suffix='.temp', delete=False):
		'''Creates a temporary file using ``tempfile.NamedTemporaryFile``.

		Returns an open file handle if ``close`` is False. If ``close``,
		returns a new Path object (default). This is the opposite of
		default Python ``tempfile`` behaviour.

		When used inside a context manager (the ``with`` statement), the file is
		automatically deleted when you exit the context. ::

		  with Path().tempfile() as tmp:
		    assert tmp.exists()
		  assert tmp.exists() is False
		'''
		import tempfile
		tmp = tempfile.NamedTemporaryFile(mode='w+b', bufsize=-1,
		                              suffix=suffix, prefix=prefix, delete=delete)

		# don't leave the file open; we may want to move it around and shit.
		if delete:
			return tmp
		tmp_path = Path(tmp.name)
		tmp_path.is_temp = True
		#tmp_path._TemporaryFileWrapper = tmp
		return tmp_path

	def temp(self, **kwargs):
		"""Deprecated. The ``temp()`` method has been renamed to tempfile."""
		print('Warning: The temp method has been renamed to tempfile')
		self.tempfile(**kwargs)

	#@classmethod # cannot use w contextmanager
	def tempdir(self, suffix="", prefix='python_temp_', dir=None):
		"""Create and return a unique temporary directory.

		The directory is readable, writable, and searchable only by the
		creating user.

		Caller is responsible for deleting the directory when done with it.

		When used inside a context manager (the ``with`` statement), the folder and
		its children are automatically deleted when you exit the context. ::

		  with Path().tempdir() as tmp:
		    assert tmp.exists()
		  assert tmp.exists() is False
		"""
		self.is_temp = True
		import tempfile
		tempdir = tempfile.mkdtemp(suffix, prefix, dir)
		return self.__class__(tempdir, self._backslash)

	@classmethod
	def tempdelete(self):
		'''Deletes all temp files and folders created by this class.'''
		import tempfile
		tempdir = Path.gettempdir()
		[f.remove() for f in tempdir.files('python_temp*')] # not this
		[f.remove() for f in tempdir.files('python_temp*.temp')] # this!
		[f.rmtree() for f in tempdir.dirs('python_temp*')]

	@classmethod
	def gettempdir(self):
		'''Returns the operating system's tempfile directory. Classmethod.'''
		import tempfile
		return Path(tempfile.gettempdir())

	def _raise_hell(self):
		'''Purposely raise an exception. Used for debugging.'''
		raise PathMissing('Oh dear')

	def __synlinks(self): pass

	def hard_link_to(self, other):
		"""Create `other` as a hard link to this file."""
		import win32file
		win32file.CreateHardLink(other, self)
		return self.__class__(other, self._backslash)

	def hard_link_from(self, other):
		"""Create this file as a hard link from other"""
		other = file(other)
		wrapped(
			win32file.CreateHardLink,
			self._normpath,
			other._normpath
		)
		return self


class TimeFloat(float):
	'''
	Usage: ::

	   >> from qshot.lib.qpath import Path
	   >> p = Path('c:/Python25/python.exe')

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
	'''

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
		import time
		return time.localtime(self)

	@property
	def datetime(self):
		import datetime as dt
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
	Recursively cast all Path instances in lists and dicts to unicode. ::

	   >>> data = [Path(u'a'), [Path(u'b'), {'x': {'y': [Path(u'foo'), (Path(u'bar'), 123)]}}]]
	   >>> path2str(data)
	   [u'a', [u'b', {'x': {'y': [u'foo', (u'bar', 123)]}}]]

	This modifies the original data, so run ddepcopy on it first if needed.
	"""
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


if __name__=='__main__':
	_posix_join = posixpath.join
	_nt_join = ntpath.join


	assert Path('C:\\FOO/BAR', backslash=cls.bs_convert) == 'C:/FOO/BAR'
	assert Path('C:\\FOO/BAR', cls.bs_convert) == 'C:/FOO/BAR'
	assert Path('C:\\FOO', 'BAR', cls.bs_convert) == 'C:/FOO/BAR'
	assert Path('C:\\FOO', 'BAR', 'convert') == 'C:/FOO/BAR/convert'

	for p in (
		    ['C:foo', 'bar'],
		    ['C:/foo', 'bar'],
		    ['C:\\foo', 'bar'],
		    ['C:\\foo', '/bar'],
		    ['C:\\foo', '\\bar'],
		    ['C:\\foo', 'D:/bar'],
		    ['\\foo', 'bar'],
		    ['\\foo', 'bar'],
		    ['//foo', '//bar']):
		print('\n%s\n%s\n%s' % (p, _posix_join(*p), _nt_join(*p)))
	bs = Backslash
	a, b = Path('C:', 'foo', 'bar'), Path(u'C:\\foo\\bar')
	a, b = Path('C:/foo/bar'), Path(u'C:\\foo\\bar')
	assert a == b

	Path(r'C:\foo/bar', backslash='convert')
	Path(r'C:\foo/bar', backslash='preserve')
	Path(r'C:\foo/bar', backslash='force')
	Path(r'C:\foo/bar', backslash='smart')

	def assert_paths(arglist):
		results = []
		for args, expect, policy in arglist:
			if isinstance(args, (list, tuple)):
				pth = Path(backslash=policy, *args)
			else:
				pth = Path(args, backslash=policy)
			assert pth==expect, AssertionError("Expected '%s', got '%s'" % (expect, pth))
			results.append([args, expect, pth])
		return results

	args_convert = [
	    ['a:/foo',       'a:/foo',      bs.convert],
	    ['a:/foo/',      'a:/foo',      bs.convert],
	    ['b:\\foo',      'b:/foo',      bs.convert],
	    ['c:foo/bar',    'c:/foo/bar',  bs.convert],
	    ['d:\\foo/bar',  'd:/foo/bar',  bs.convert],
	    [r'\\foo\bar',   '//foo/bar',   bs.convert],
	    [r'/foo\bar',    '/foo/bar',    bs.convert],

	    [['k:',     'foo/bar'],    'k:/foo/bar', bs.convert],
	    [['l:',     'foo/bar'],    'l:/foo/bar', bs.convert],
	    [['l',      'foo/bar'],    'l/foo/bar',  bs.convert],
	    [['m:\\foo', 'bar'],       'm:/foo/bar', bs.convert],
	    [[r'\\foo',  'bar'],       '//foo/bar',  bs.convert],
	    ]
	assert_paths(args_convert)

	import copy
	args_force = copy.deepcopy(args_convert)
	for entry in args_force:
		entry[1] = entry[1].replace('/', '\\')
		entry[2] = bs.force
	assert_paths(args_force)

	args_preserve = copy.deepcopy(args_convert)
	for entry in args_force:
		entry[1] = entry[0]
		entry[2] = bs.preserve
	assert_paths(args_preserve)

	import doctest
	doctest.testmod(verbose=True)
	print('tests passed')

	p = Path('c:\\myProject')#, 'c:/DILDOBANANA/asset/balle/boll.mb')



	p = Path(r'c:\program files')
	print(p.contains('C:/PRO'))
	print(p.contains('C://PRO'))
	p.contains('C:/PRO')
	print(1, Path(__file__).append_date())
	print(2, Path('/foo/bar.txt').append_date(date_of=__file__))
	try:
		print(3, Path('C:/foo/bar.txt').append_date())
	except WindowsError, OSError:
		pass
	print(4, Path('C:/foo/bar.txt').append_date(date_of=__file__))
"""
http://www.python-blog.com/2010/01/02/efficient-reading-a-huge-file-in-python/
def read_large_file(filename, mode = 'rs', size = '1024'):
    '''
    A lazy generator functions that reads a file with a given chunk of data
    USAGE:
    for data_chunk in read_large_file('/tmp/huge.file','rb',10240):
        print(data_chunk)
    @param filename: a filename
    @param mode: read mode
    @param size: size to read at one iteration
    '''
    with open(filename, mode) as f:
        while 1:
            data = f.read(size)
            if not data:
                break
            yield data
"""

if __name__ == '__main__':
	print(sorted([x for x in globals().copy()\
				  if not x.startswith('_')
				  and callable(globals()[x])]))
