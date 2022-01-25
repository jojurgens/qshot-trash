"""
Final attempt at cleaning up and refactoring resolve_path before we begin
extracting it to a standalone package
"""
from __future__ import print_function
import os
import warnings
import qshot
from qshot import Path
import ntpath
import posixpath

class ResolveError(Exception):
	pass
ERROR_LEVEL = 'strict'

def _normpath(path, fslash=True):
	# todo: Handle unc paths
	path = str(os.path.normpath(path))
	if path=='.':
		path = ''
	if not path:
		return ''

	if fslash:
		path = path.replace('\\','/')
		if path.endswith('/'):
			path = path[:-1]
	else:
		path = path.replace('/','\\')
		if path.endswith('\\'):
			path = path[:-1]

	#if first part of path is a driveletter, make it upper case
	if path[1]==':':
		path = path[0].upper()+path[1:]
	return path

def _handle_error(message, error_level='strict'):
	if error_level.startswith('warn'):
		warnings.warn(message)
	elif error_level=='print':
		print(message)
	elif error_level=='strict':
		raise ResolveError(message)

def projectname(path, projectdir='', strip_year=True):
	"""
	Extracts the projectname from a path. ::

        >>> projectname('N:/heltsuper/feature/asset')
        'heltsuper'
        >>> projectname('//qfile02/heltsuper/feature/asset')
        'heltsuper'
        >>> projectname(r'N:\2020_knutsen2\asset')
        'knutsen2'
        >>> projectname(r'Q:\hunderfossen\2021_dragonride')
        'dragonride'
        >>> projectname(r'K:\aukrust\2020_accellerator')
        'accellerator'
        >>> projectname('C:/Users/jo/Desktop') # ha ha ha!
        'Users'

	Note that this will keep the case of the folder name, which may not match
	the project code in Qshot (the root folder name should always be lower case).

	This function is quite hacky and relies on several hard coded rules about
	Qvisten's servers and drive letters. But so be it. Currently, UNC paths
	can only be parsed on Windows - and Posix paths starting with ``/`` are not
	supported
	"""

	projectname = ''
	path = _normpath(path)

	if projectdir:
		projectdir = _normpath(projectdir)
		return projectdir.split('/')[-1]

	if any([path.startswith(x) for x in ['qfile01', 'storage01']]):
		raise NotImplementedError('Only Qfile02 paths supported at the moment')

	pathlow = path.lower()
	if pathlow.startswith('//qfile02') or pathlow.startswith('/qfile02'):
		if os.name != 'nt':
			# Deal with Linux/Mac later
			raise NotImplementedError('Paths starting with slash can only be resolved on Windows at the moment')
		drive, rest = ntpath.splitdrive(path)
		projectname = drive.split('/')[-1]

	elif pathlow.startswith('p:/'):
		# Too much variation ere, and this drive is no longer used or production, as of 2022
		raise NotImplementedError('P drive is a no no, sorry')

	elif any([pathlow.startswith(x) for x in ('q:/', 'k:/')]):
		projectname = path.split('/')[2]
	else:
		projectname = path.split('/')[1]

	# Commercials and archived features are prefixed with year - for example
	# N:/2015_knutsen_01/feature. `split_project()` wants the whole thing,
	# but otherwise, auto-stripping the year is necessary if we want to get
	# the actual projectname
	if strip_year and all([x.isdigit() for x in projectname[:4]]) and projectname[4]=='_':
		projectname = projectname[5:]
	return projectname
_resolve_projectname = projectname

if __name__=='__main__':
	_resolve_projectname('N:/heltsuper/feature/asset')
	_resolve_projectname('//qfile02/heltsuper/feature/asset')
	_resolve_projectname(r'N:\2020_knutsen2\asset')
	_resolve_projectname(r'Q:\hunderfossen\2021_dragonride')
	_resolve_projectname(r'K:\aukrust\2020_accellerator')

def split_projectdir(path, projectdir=''):
	"""
	Splits the path into two parts - the project root folder and remainder. ::

        >>> split_projectdir('N:/heltsuper/feature/asset')
        [Path(u'N:/heltsuper/feature/'), 'asset']
        >>> split_projectdir('//qfile02/heltsuper/feature/asset')
        [Path(u'//qfile02/heltsuper/feature/'), 'asset']
        >>> split_projectdir(r'N:\2020_knutsen2\asset')
        [Path(u'N:/2020_knutsen2'), 'asset']
        >>> split_projectdir(r'Q:\hunderfossen\2021_dragonride//asset')
        [Path(u'Q:/hunderfossen/2021_dragonride'), 'asset']
        >>> split_projectdir(r'K:\aukrust\2020_accellerator/asset')
        [Path(u'K:/aukrust/2020_accellerator'), 'asset']

	This function tries to make an educated guess based on some hard coded
	rules for what Qvisten projectdir paths look like. Currently, UNC paths
	can only be parsed on Windows - and Posix paths starting with ``/`` are
	not supported

	"""
	path, projectdir = _normpath(path), _normpath(projectdir)

	if os.name=='nt':
		if projectdir and projectdir.lower() not in path.lower(): # nt only lower
			if ':' in path:
				raise ResolveError(("Could not separate project root '%s' "
				                   "from path '%s'") % (projectdir, path))
			# most likely this is a relative path already
			#raise ResolveError("Could not find project root '%s' in path '%s'" % (projectdir, path))
			return ['', path]
	else:
		if projectdir and projectdir not in path:
			# most likely this is a relative path already
			#raise ResolveError("Could not find project root '%s' in path '%s'" % (projectdir, path))
			return ['', path]

	projectname = _resolve_projectname(path, projectdir, strip_year=False)
	splat = list(path.partition(projectname))
	if len(splat)==3 and splat[2].startswith('/feature'):
		splat[1] += '/feature/'
		splat[2] = splat[2][len('/feature'):]
	return [Path(splat[0] + splat[1]),  splat[2][1:]]

if __name__=='__main__':
	split_projectdir('N:/heltsuper/feature/asset')
	split_projectdir('//qfile02/heltsuper/feature/asset')
	split_projectdir(r'N:\2020_knutsen2\asset')
	split_projectdir(r'Q:\hunderfossen\2021_dragonride//asset')
	split_projectdir(r'K:\aukrust\2020_accellerator/asset')


import re
REGEX_SHOTNAME = r'^q\d{3}\.\d\_s\d{3,4}\.\d\w{0,1}$'
re.match(REGEX_SHOTNAME, 'q901.1_s005.0')

def shotname(path, error_level='strict'):
	"""
	This is pretty rough. Will be improved. ::

        _resolve_shotname('q901.1_s005.0b')
        'q901.1_s005.0b'
        _resolve_shotname('q901.1_s005.0_ballebolle')
        'q901.1_s005.0'
        _resolve_shotname('N:/movies/q901.1_s005.0_ballebolle.mov')
        'q901.1_s005.0'

	"""
	path = _normpath(path)
	tokens = path.split('/')
	tokens.reverse()
	for token in tokens:
		# Only accept folders that contain a shot name and nothing more
		# uckit, deal with the rest later
		if token.startswith('q'):
			token = '_'.join(token.replace(' ', '_').replace('-', '_').split('_')[:2])
			if re.match(REGEX_SHOTNAME, token):
				return token
	_handle_error("Failed to extract shot name from path '%s'" % path, error_level)
	return ''
_resolve_shotname = shotname

if __name__=='__main__':
	_resolve_shotname('q901.1_s005.0b')
	_resolve_shotname('q901.1_s005.0_ballebolle')
	_resolve_shotname('N:/movies/q901.1_s005.0_ballebolle.mov')

QSHOT_STEPS = None
def step(path):
	"""
	This is pretty rough. Will be improved. ::

        >>> _resolve_step(r"N:\kardemommeby\feature\output\shoot\q066-0_s001-0.dgn\...\q066-0_s001-0_DummyRef-t1_X1_0003.jpg")
        'shoot'
        >>> _resolve_step('N:/heltsuper/feature/footage/q901.1/shots/q901.1_s005.0/comp/q901.1_s005.0_jj_v002.nk')
        'comp'
	"""
	from qshot.config.tasks import get_steps

	path = _normpath(path)
	projectname = _resolve_projectname(path)
	steps = get_steps('Shot', projectname)

	for token in path.split('/'):
		if token in steps:
			return token
_resolve_step = step

if __name__=='__main__':
	_resolve_step(r"N:\kardemommeby\feature\output\shoot\q066-0_s001-0.dgn\q066-0_s001-0_Take_DummyRef-t1\q066-0_s001-0_DummyRef-t1_feed\hq\q066-0_s001-0_DummyRef-t1_X1_0003.jpg")
	_resolve_step('N:/heltsuper/feature/footage/q901.1/shots/q901.1_s005.0/comp/q901.1_s005.0_jj_v002.nk')
	_resolve_step

def resolve_all(path):
	return {
		'projectname': _resolve_projectname(path),
		'split_projectdir': split_projectdir(path),
		'shotname': _resolve_shotname(path),
		'step': _resolve_step(path)
	}

if __name__=='__main__':
	foo = resolve_all('N:/heltsuper/feature/footage/q901.1/shots/q901.1_s005.0/comp/q901.1_s005.0_jj_v002.nk')
	bar = resolve_all(r'N:\kardemommeby\feature\output\comp\q073.0\shots\q073.0_s001.0\v009')
	foo