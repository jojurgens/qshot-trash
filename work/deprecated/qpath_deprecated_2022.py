# deprecated and/or never tested

def set_time(path, offset=0, now=True,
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

	x = wf.CreateFile(path,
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
	return path.created(), path.modified(), path.accessed()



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

def touch(self):
	'''Set the access/modified times of this file to the current time.'''
	fd = os.open(self, os.O_WRONLY | os.O_CREAT, 0666) # py3 incmpatible
	os.close(fd)
	os.utime(self, None)
	return self #jj


##	# --- Links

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


##	# --- Special stuff from os
##
##	if hasattr(os, 'chroot'):
##		def chroot(self):
##			os.chroot(self)

class AbstactPath:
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
		return [self.__class__(x, self._backslash) for x in components]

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