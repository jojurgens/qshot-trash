# -*- coding: utf-8-*-
from __future__ import absolute_import
import os
import sys

if sys.version_info.major==3:
	basestring = str # yep


def is_win():
	return os.name == 'nt'


def _normpath_old(*tokens):
	r"""
	``os.path.normpath`` on steroids. Converts backslash to forward slash, and
	handles  lists of arguments where other elements than the first one start
	with a slash. ::

	  >>> normpath(r'S:\hello')
	  'S:/hello'
	  >>> normpath('/home/foo', '//bar')
	  '/home/foo/bar'
	  >>> normpath('//server\\foo', '//bar')
	  '//server/foo/bar'
	  >>> normpath('/foo//', '/bar///')
	  '/foo/bar'
	"""
	# FixMe: this overlaps with similar functionality in qtemplates.resolve
	tokens = list(tokens)
	for i, tok in enumerate(tokens):
		tok = tok.replace('\\', '/')
		if i > 0:
			if tok.startswith('/'):
				while tok.startswith('/'):
					tok = tok[1:]
				tokens[i] = tok

	path = os.path.join(*tokens)

	path = os.path.normpath(path)
	path = path.replace('\\','/')
	if path.endswith('/'):
		while path.endswith('/'):
			path = path[:-1]
	return path


def normpath(path, fslash=True): # type: (str, bool) -> str
	_orig_path = path
	path = u'{}'.format(path)
	path = os.path.normpath(path)

	if not path or path == '.':
		return ''

	if fslash or os.name!='nt':
		path = path.replace('\\', '/')
		path = path.rstrip('/')
	else:
		path = path.replace('/','\\').rstrip('\\')

	# If first part of path is a driveletter, make it upper case
	if path[1]==':':
		path = path[:1].upper() + path[1:]

	# If first part is a double slash and we're not on Windows, remove one of them
	elif path.startswith('//') and os.name!='nt':
		path = path[1:]

	# FIXME: standardize case for unc paths - \\storage vs \\STORAGE ?
	if 'dev' in __file__.lower():
		if path != _normpath_old(_orig_path):
			from qshot import RAISE_HELL
			RAISE_HELL('normpath mismatch')

	return path
_normpath = normpath # use this alias to make it easier to locate usages in the code

def relative_path(projectdir, path):
	r"""
	Remove ``projectdir`` from given ``path``. ``projectdir`` may be a string or
	a list of multiple alternatives, such as drive letter and unc paths. ::

	  >>> relative_path('X:/project', 'x:/project/asset/foo/bar.mb')
	  'asset/foo/bar.mb'

	  >>> relative_path('N:/anotherProject', 'x:/project/asset/foo/bar.mb')
	  'x:/project/asset/foo/bar.mb'

	  >>> multiple_projectdirs = ['X:/project', '//server/project', '/server/project']
	  >>> relative_path(multiple_projectdirs, 'X:/project/asset/foo/bar.mb')
	  'asset/foo/bar.mb'

	  >>> relative_path(multiple_projectdirs, r'\\server\project\asset\foo\bar.mb')
	  'asset/foo/bar.mb'
	"""
	# FixMe: pretty sure this overlaps with similar functionality in qtemplates.resolve
	# FixMe: Maybe deal with both//unc and /linux paths magically
	path = normpath(path)

	if isinstance(projectdir, basestring):
		projectdir = [projectdir]

	for prdir in projectdir:
		prdir = normpath(prdir)
		if path.lower().startswith(prdir.lower()):
			path2 = path[len(prdir)+1:]
			return path2
	return path


def expand(projectdir, path):
	"""
	Construct an absolute path by combining *projectdir* and a relative
	path. This will try to figure out if `path` is already an absolute path - in
	which case the original `path` is returned - but it's not terribly smart, so
	sanitize your input and don't expect too much. ::

	  >>> expand('N:/movie', 'asset/foo')
	  'N:/movie/asset/foo'
	  >>> expand('N:/movie', 'X:/myMovie/asset/foo')
	  'X:/myMovie/asset/foo'
	  >>> expand('N:\\movie/', 'N:/movie/asset/foo')
	  'N:/movie/asset/foo'
	"""
	# FixMe: pretty sure this overlaps with similar functionality in qtemplates.resolve
	# FixMe: Figure out which type `path`` is and return new instance of the same
	projectdir =  normpath(projectdir)
	path = normpath(path)
	if path[1]==':' or path.startswith('/'):
		pass
	elif path.lower().startswith(projectdir.lower()):
		# use the same upper/lower case as projectdir value
		##path = '%s/%s' % (projectdir, path[len(projectdir)+1:])
		pass
	else:
		path = '%s/%s' % (projectdir, path)
	return path


def contains_none(_iterable): # type: (list|tuple) -> bool
	'''Check if any element in a given iterable is NoneType'''

	for x in _iterable:
		if x is None:
			return True

	return False


if __name__=='__main__':
	import doctest
	doctest.testmod(verbose=False)