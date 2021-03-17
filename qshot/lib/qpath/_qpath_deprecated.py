from __future__ import print_function

def _handleException(exc, mode, warningObject): # 2014-09
	if mode == 'ignore':
		return
	elif mode == 'warn':
		warn(warningObject.__class__(warningObject.message % dict(exc=exc)))
	else:
		raise exc

########################################################################
class PathDeprecated(object):


	##def winpath(self):
	##	'''Applies the Windows version of ``os.path.normpath`` regardless of OS. ::
	##
	##	  >>> Path('a:/\\/asaa//sas\\\\assa/').winpath()
	##	  'a:\\asaa\\sas\\assa'
	##	'''
	##	import ntpath
	##	return self.__class__(ntpath.normpath(self), backslas)

	def slash(self, backslash=None):  # 2014-09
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

	def expand(self):
		""" Clean up a filename by calling expandvars(),
		expanduser(), and normpath() on it.

		This is commonly everything needed to clean up a filename
		read from a configuration file, for example.
		"""
		return self.expandvars().expanduser().normpath()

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

	def temp(self, **kwargs):
		"""Deprecated. The ``temp()`` method has been renamed to tempfile."""
		print('Warning: The temp method has been renamed to tempfile')
		self.tempfile(**kwargs)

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