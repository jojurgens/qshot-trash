# -*- coding: utf-8-*-
from __future__ import absolute_import

import os
import sys

if __name__=='__main__':
	from qshot.lib.qtemplates.util import join_rootdir
	assert join_rootdir('N:/knutsen2', 'asset/char/knutsen')                               == 'N:/knutsen2/asset/char/knutsen'
	assert join_rootdir('N:/knutsen2', r'asset\char\knutsen')                              == 'N:/knutsen2/asset/char/knutsen'
	assert join_rootdir('N:/knutsen2/', r'asset\char\knutsen')                             == 'N:/knutsen2/asset/char/knutsen'
	assert join_rootdir('N:/knutsen2//', r'asset\char\knutsen')                            == 'N:/knutsen2/asset/char/knutsen'
	assert join_rootdir('N:/knutsen2', r'asset\char\knutsen')                              == 'N:/knutsen2/asset/char/knutsen'
	assert join_rootdir('N:/knutsen2', 'N:/knutsen2//asset\char\knutsen', debug=False)     == 'N:/knutsen2//asset\\char\\knutsen'
	assert join_rootdir('N:/knutsen2', '//qfile02/knutsen2//asset\char\knutsen')           == 'N:/knutsen2/asset/char/knutsen'
	assert join_rootdir('N:/knutsen2', '//QFILE02/knutsen2//asset\char\knutsen')           == 'N:/knutsen2/asset/char/knutsen'
	assert join_rootdir('N:/knutsen2', '/QFILE02.qvisten.no/knutsen2//asset\char\knutsen') == 'N:/knutsen2/asset/char/knutsen'
	join_rootdir(
		'N:/sabeltann2/feature',
		'//storage.qvisten.no/film/sabeltann2/feature/asset/char/richWoman'
	)
	join_rootdir(
		'//storage.qvisten.no/film/',
		'/sabeltann2/feature/asset/char/richWoman',
		debug = False
	)
	sys.exit(0)

from . import config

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

	# If first part of path is a driveletter, make it upper case
	if path[1]==':':
		path = path[:1].upper() + path[1:]

	return path


def normpath(path, fslash=True): # type: (str, bool) -> str
	"""
	Similar to os.path.normpath, but with additional handling of forward  vs backward slashes.
	If `fslash` is True (default) or the OS is not Windows, forward slashes are enforced.
	"""
	if not path:
		return path
	_orig_path = path # Store the original path argument for debugging
	path = u'{}'.format(path)
	path = os.path.normpath(path)

	if path=='.':
		# fixme: Not entirely sure about how to handle this
		raise Exception('path must be expanded first')

	if fslash or os.name!='nt':
		path = path.replace('\\', '/')
		path = path.rstrip('/')
	else:
		path = path.replace('/','\\').rstrip('\\')

	# If first part of path is a driveletter, make it upper case
	if path[1]==':':
		path = path[:1].upper() + path[1:]

	# If first part is a double slash and we're not on Windows, remove one of them
	elif path.startswith('//') and os.name != 'nt':
		# this will yield different results on diegfferent os'es. Do we want that?
		path = path[1:]

	# FIXME: standardize case for unc paths - \\storage vs \\STORAGE ?
	if 'dev' in __file__.lower() and not os.getenv('RUNNING_UNITTEST'):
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


def join_rootdir(rootdir, path, replace_unc=True, debug=True):
	"""
	Construct an absolute path by combining `rootdir` (usually the project root folder)
	and a relative path. This will try to figure out if `path` is already an absolute path
	- in which case the original `path` is returned - but it's not terribly smart, so
	sanitize your input and don't expect too much. ::

	  >>> expand('N:/movie', 'asset/foo')
	  'N:/movie/asset/foo'
	  >>> expand('N:/movie', 'X:/myMovie/asset/foo')
	  'X:/myMovie/asset/foo'
	  >>> expand('N:\\movie/', 'N:/movie/asset/foo')
	  'N:/movie/asset/foo'
	"""
	_orig_rootdir, _orig_path = rootdir, path
	rootdir =  normpath(rootdir)
	path = normpath(path)

	if rootdir.endswith('feature') and path.startswith('feature'):
		# Ugly Qshot hack - `Version.path_base` starts with 'feature/'
		# in some cases (Kardemomme animatic, for example)
		path = path[8:]

	if replace_unc:
		# Convert any unc paths to driveletter paths (Qvisten Hack)
		# Fixme: What if rootdir is an unc path?
		for unc, driveletter in config.UNC_MAPPING.items():
			if unc in path.lower():
				path2 = _normpath(
					config._UNC_MAPPING_REGEX[unc].sub(
						driveletter, path.replace('//', '/')
					)
				)
				#if path2.startswith('/'):
				#	path2 = path2[1:]
				if path2 != path:
					assert path2.startswith(rootdir+'/')
					path = path2.replace(rootdir+'/', '')
					replaced_unc = True # type ignore

	if path[1]==':' or path.startswith('/'):
		# Second path argument is an absolute path already, so we'll return that
		result = _orig_path
		_heyho = 1 # type: ignore
	elif path.lower().startswith(rootdir.lower()):
		result =_orig_path
		_heyho = 2 # type: ignore
	else:
		# Make sure returned path has same object type as original rootdir argument
		result =_orig_rootdir.__class__('%s/%s' % (rootdir, path))
		_heyho = 3 # type: ignore

	if 'dev' in __file__.lower() and debug:
		old_result = _join_rootdir_old(rootdir, path)
		if result != old_result:
			print('%s\n%s' % (result, old_result))
	return result



def _join_rootdir_old(projectdir, path):
	if not isinstance(projectdir, basestring):
		# Let's
		projectdir = projectdir['path_root']
	projectdir = os.path.normpath(projectdir).replace('\\','/')
	path = os.path.normpath(path).replace('\\','/')

	if path[1]==':':
		# make sure driveletters are upper case
		path = path[0].upper() + path[1:]

	if projectdir.endswith('feature') and path.startswith('feature'):
		# Seen this on kardemomme animatic Version.path_base includes 'feature'
		projectdir = projectdir[:-7]

	# Convert any unc paths to driveletter (Qvisten Hack)
	for unc, driveletter in config.UNC_MAPPING.items():
		if unc in path.lower():
			path = config._UNC_MAPPING_REGEX[unc].sub(driveletter, path)
			if path.startswith('/'):
				path = path[1:]

	if not path.startswith(projectdir):
		path = os.path.normpath(projectdir + '/' + path).replace('\\','/')

	#if return_exists:
	#	return Path(path), os.path.exists(path)
	return path



def expand(projectdir, path):
	# Sorry, but this is a stupid function name - not clear at all what it does.
	# os.path.expanduser, os.path.expandvars are used for expanding env vars; this one isnt
	if 'dev' in __file__:
		import warnings
		warnings.warn('expand() is deprecated, use join_rootdir() instead')
	return join_rootdir(projectdir, path)

def contains_none(_iterable): # type: (list|tuple) -> bool
	'''Check if any element in a given iterable is NoneType'''
	for x in _iterable:
		if x is None:
			return True

	return False


if __name__=='__main__':
	import doctest
	doctest.testmod(verbose=False)
