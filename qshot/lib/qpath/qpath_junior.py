
import time
import os, sys
import qshot.lib.qpath.qpath as qpath
try:
	import qshot.lib.qpath.pathstr as _pathstr
except:
	import pathstr as _pathstr

from qshot.lib.qpath.qpath import (FILETYPES_IMAGE, FILETYPES_MOVIE, FILETYPES_DOCUMENT,
                                   PathWalkWarning, PathWalkWarning, _handleException)

import socket as _socket
_os = os
os_path = os.path
_base = os.path.supports_unicode_filenames and unicode or str
_getcwd = os.getcwd
_isfile = os.path.isfile
_isdir = os.path.isdir
_split = os.path.split
_splitext = os.path.splitext
NT = os.name == 'nt'
DEFAULT_ENCODING = 'utf-8'

import qshot

_textmode = 'r'
if sys.version_info[0] == 2 and hasattr(file, 'newlines'):
	_textmode = 'U'

class PathJunior(_base):
	BACKSLASH = False

	def __new__(class_, *args, **kwargs):
		backslash = kwargs.pop("backslash", None)
		initial_args = args
		#if kwargs and RAISE_ON_UNKOWN_ARGS:
		#	raise TypeError("PathStr() got an unexpected keyword argument '%s'" % kwargs.keys()[0])

		if args==('.',):
			return _base.__new__(class_, '.')

		# 2014: If no args, return an empty PathStr(), NOT PathStr('.')
		if args in [(), ('',), (None,), ([],)]:
			return _base.__new__(class_, '')

		args = list(args)

		for i, arg in enumerate(args):
			if arg is None:
				# normally raises an error, but converting this to '' has no side
				# effects and is less annoying
				args[i] = ''
			elif isinstance(arg, class_):
				args[i] = _base(arg)
			elif not isinstance(arg, (basestring, int, long, float)):
				m = "Arguments must be str, unicode, int, long, float or %s"
				raise TypeError(m % class_.__name__)
			elif isinstance(arg, (int, long, float)):
				args[i] = _base(arg)
			elif isinstance(arg, list):
				args[i] = os_path.join(*arg)

		# normalize path
		newpath = os_path.join(*args)

		# backslashes - one of the worst ideas in computing history
		if backslash is None and class_.BACKSLASH is False:
			# if any part of the original path contains backslashes
			if any(['\\' in x for x in args]):
				backslash = True
			# force backslashes on unc paths
			if newpath.startswith('//') and os.name=='nt':
				backslash = True

		if backslash or class_.BACKSLASH:
			newpath = newpath.replace('/','\\')
			separator = '\\'
		else:
			separator ='/'
			newpath = newpath.replace('\\','/')

		# Restore trailing slash after normpath if the original path had one
		try:
			if initial_args[-1][-1] in ('\\','/')\
		       and newpath[-1] not in ('\\','/'):
				if backslash:
					newpath += '\\'
				else:
					newpath += '/'
		except:
			# maybe last arg isnt string
			pass

		return _base.__new__(class_, newpath)

	def __init__(self, *args, **kwargs):
		#_base.__init__(self, newpath)
		if kwargs:
			self.__dict__.update(kwargs)

	def __repr__(self):
		return '%s(%r)' % (self.__class__.__name__, _base(self))


	def __add__(self, more): # orendorff
		return self.__class__(qpath.Path(unicode(self)).__add__(more))

	def __radd__(self, other): # orendorff
		return self.__class__(qpath.Path(unicode(self)).__radd__(other))


	def __div__(self, rel): # orendorff
		return self.__class__(qpath.Path(unicode(self)).__div__(rel))

	def __eq__(self, other):
		return self.__class__(qpath.Path(unicode(self)).__eq__(other))

	str = qpath.Path.str
	parent = qpath.Path.parent
	name = qpath.Path.name
	stem = qpath.Path.stem
	ext = qpath.Path.ext
	lower = qpath.Path.lower
	exists = os_path.exists

	def splitstr(self, splat):
		return map(self.__class__, _base(self).split(splat))

	def lower(self):
		return self.__class__(unicode(self)).lower()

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
		return self.__class__(self.str.replace(str1, unicode(str2)))

	def splitdrive(self):
		""" p.splitdrive() -> Return (p.drive, <the rest of p>).

        Split the drive specifier from this path.  If there is
        no drive specifier, p.drive is empty, so the return value
        is simply (path(''), p).  This is always the case on Unix.
        """
		drive, rel = os_path.splitdrive(self)
		return self.__class__(drive), rel

	def splitnum(self, numstring='', join=False):
		if self=='':
			raise ValueError('empty path')
		splat = _pathstr.splitnum(self, numstring, join)
		if splat==['','','']:
			return (splat,'')[join]
		if join:
			return self.__class__(splat)
		return [self.__class__(splat[0]), splat[1], splat[2]]

	filetype = qpath.Path.filetype

	def move_to(self, destination_folder, mkdir=True):
		if mkdir:
			destination_folder = self.__class__(destination_folder) # make path
			destination_folder.mkdir()
		rename = self.__class__('%s/%s' % (destination_folder, os_path.basename(self)))
		# tododo? Handle The process cannot access the file because it is being used by another process
		# tododo? Ignore Thumbs.db errors?
		os.rename(self, rename)
		return rename

	rmdir = qpath.Path.rmdir
	removedirs = qpath.Path.removedirs

	def rmdir(self):
		os.rmdir(self)

	def removedirs(self):
		os.removedirs(self)


	def touch(self):
		'''Set the access/modified times of this file to the current time.'''
		fd = os.open(self, os.O_WRONLY | os.O_CREAT, 0666)
		os.close(fd)
		os.utime(self, None)
		return self #jj

	if hasattr(os, 'startfile'): # windows only. todo: whats the linux equivalent
		def startfile(self):
			qpath.Path(unicode(self)).startfile()

	def selectfile(self):
		qpath.Path(unicode(self)).selectfile()


	def mkdir(self, newdir=None):
		return self.__class__(qpath.Path(unicode(self)).mkdir(newdir))


	def mkfile(self, name='', overwrite=False, errors='warn', mkdir=True, ignore_exists=False):
		return self.__class__(qpath.Path(unicode(self)).mkdir(name, overwrite, errors, mkdir, ignore_exists))


	def delete(self, errors='strict'):
		return qpath.Path(unicode(self)).delete(errors)

	def remove(self, errors='strict'):
		return qpath.Path(unicode(self)).remove(errors)


	def copy_to(self, destination_dir,  **kwargs):
		'''Same as `copy``, except it takes the target directory as argument,
		excluding the file name.'''
		destination = destination_dir + '/' + self.name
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
		args = locals(); del(args['self'])
		return self.__class__(qpath.Path(unicode(self)).copy(**args))

	def created(self):
		return TimeFloat(os.path.getctime(self))

	def accessed(self):
		return TimeFloat(os.path.getatime(self))

	def modified(self):
		return TimeFloat(os.path.getmtime(self))


	def size_kb(self):
		size = os_path.getsize(self)
		return round(size/float((2**20)/(2**10)),2)

	def size_pretty(self, size=None):
		return _pathstr.size_pretty(self, size)


	def open(self, mode='r'):
		return qpath.Path(unicode(self)).open(mode)


	def write(self, data='', encoding=None, errors='strict', linesep=os.linesep,
	          append=False, pickle=None):
		args = locals(); del(args['self'])
		return self.__class__(qpath.Path(unicode(self)).write(**args))


	def read(self, encoding='utf-8', errors='strict', secondary_encoding='iso-8859-1',
	         pickle=False, clean_linebreaks=False):
		args = locals(); del(args['self'])
		return qpath.Path(unicode(self)).read(**args)


	def dirs(self, pattern=None, realpath=False):
		args = locals(); del(args['self'])
		return map(self.__class__, qpath.Path(unicode(self)).dirs(**args))


	def files(self, pattern=None, types=None, fast=False, guess=False, **kwargs):
		files = qpath.Path(unicode(self)).files(pattern, types, True, fast, **kwargs)
		if not fast:
			files = map(self.__class__, files)
		return files


	def images(self, pattern=None, types=None, fast=False, guess=True, **kwargs):
		types = types or FILETYPES_IMAGE # make this a global config
		return self.files(pattern, types, fast, guess, **kwargs)


	def movies(self, pattern=None, types=None, fast=False, guess=True, **kwargs):
		types = types or FILETYPES_MOVIE # make this a global config
		return self.files(pattern, types, fast, guess, **kwargs)


	def listdir(self, pattern=None, types=None, fast=False, **kwargs):
		dirs = qpath.Path(unicode(self)).listdir(pattern, types, True, **kwargs)
		if not fast:
			dirs = map(self.__class__, files)
		return dirs


if __name__=='__main__':
	p = PathJunior('c:/...whatever','sdsjdk').mkdir()
	p.startfile()
	p.exists()
	p.rmdir()
	x = [PathJunior(u'a'),
	     's',
	     [PathJunior(u'a'), 's', [PathJunior(u'k'), 'b']],
	     {'c': {PathJunior(u'd'): PathJunior(u'e'),
	            'dct': {},
	            'f': PathJunior(u'g'),
	            'h': [PathJunior(u'i'), 'j', [PathJunior(u'k'), 's', [PathJunior(u'l'), 'm']]]},
	      'n': {},
	      PathJunior(u'o'): PathJunior(u'p'),
	      'q': PathJunior(u'r'),
	      's': [PathJunior(u't'), 'u', [PathJunior(u'v'), 'x', [PathJunior(u'y'), 'z']]]}]
	x