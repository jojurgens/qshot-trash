"""
This module will be deprecated. Try to use qshot.projectpaths.resolve
"""
from __future__ import print_function
from __future__ import division
import os
import warnings
import qshot
from qshot import Path
from qshot.projectpaths import resolve as resolve2022

class ResolveError(Exception):
	pass
ERROR_LEVEL = 'strict'

def resolve_path(what, path=''):
	"""Helper function that can extract the names of project, asset, sequence
	and shot from a path.
	::

	   >>> resolve_path('project', 'x:\\knutsen\\assets')
	   'knutsen'
	   >>> resolve_path('asset_type', 'C:\\qvisten//\\solan2/asset/char//fisk\\')
	   'char'
	   >>> resolve_path('asset', 'N:/knutsen/asset/char/FISK/model/fisk_model.mb')
	   'FISK'
	   >>> resolve_path('sequence', 'N:/knutsen/footage/q001.0/shots')
	   'q001.0'
	   >>> resolve_path('shot', 'N:/knutsen/footage/q001.0/shots/s001.0')
	   's001.0'

	The ``qshot.projectpaths.resolve_path`` module has individual functions with
	the same functionality. Please see the documentation for these fucntions for
	more details.
	"""
	if not path and qshot.core._IS_MAYA:
		import pymel.core as pc
		path = pc.sceneName()

	what = what.lower()
	if what == 'project':
		qshot.RAISE_HELL('resolve_project')
		return resolve2022.resolve_project(path)
	elif what in ('assettype', 'asset_type'):
		return asset_type(path)
	elif what == 'asset':
		return _res2_asset(path)
	elif what == 'sequence':
		return _resolve_sequence(path)
	elif what == 'shot':
		return _resolve_shot(path)
	else:
		raise ResolveError(what)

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

def project(path, projectdir='', secret=''):
	"""Extracts the projectname from a path. Note that this will maintain the
	case of the folder name, which may not match the project code in Qshot (the
	root folder name should always be lower case)

	This is very basic, and only accepts the default Qvisten patterns: ::

	  * P:/projectname
	  * N:/projectname
	  * C:/qvisten/projectname
	::

	  >>> project('N:/knutsen/footage')
	  'knutsen'
	  >>> project('N:/knuTSen/footage')
	  'knuTSen'
	  >>> project('C:/qvisten/solan2')
	  'solan2'
	"""
	# TODO: This uses waaaay too magic. When passed C:/Users/jo/Desktop, it
	# thinks the project name is 'Users'. MUST use some kind of environment
	# variables or config files in the project root folder.

	# TODO: Support unc paths and qarchive/R: paths
	# As a last resort, maybe analyze the contents of each folder to figure
	# out which one is the project folder
	if not secret and not os.getenv('RUNNING_UNITTEST'):
		qshot.RAISE_HELL('resolve_path2.project')
	if 'test_projects/qshot_test_project' in path.replace('\\','/'):
		return 'qshot_test_project'
	projectname = ''
	path = _normpath(path)

	if projectdir:
		projectdir = _normpath(projectdir)
		return projectdir.split('/')[-1]

	# Temp Solan3 local shoot hack
	if 'qvisten/solan3/shooting' in path:
		return 'solan3'
	if ':/' not in path:
		raise ResolveError('Windows drive letter paths only')
	if ':/qvisten/' in path.lower():
		projectname = path.split('/')[2]
	else:
		projectname = path.split('/')[1]
	return projectname
# ugly name for internal use, so that spesific usages of this function is easier to find:
_r2_project = lambda *x, **xx: project(secret='gagaga', *x, **xx)

def split_project(path, projectdir=''):
	"""Splits the path after the project root folder. ::

	This will use the PROJECTDIR environment variable if it has been set;
	otherwise, we will attempt to split acording to the standard Qvisten folder
	structure - {drive}/{projectname} - eg N:/knutsen

	   >>> split_project('N:/knutsen/footage/q001.0/shots')
	   [Path('N:/knutsen'), 'footage/q001.0/shots']
	"""
	# What? This is such shit. What if we dont know the projectdir. This should
	# be refactored to work with the project method, and that one should be
	# better at guessing
	qshot.RAISE_HELL('split_project')
	if path.startswith('S:/pipeline/test_projects/pipepath'):
		# ugly temp hack
		return 'S:/pipeline/test_projects/pipepath', path.split('pipepath/')[1]
	elif path.startswith('S:/pipeline/test_projects/'):
		# ugly temp hack
		return 'S:/pipeline/test_projects/qshot_test_project', path.split('qshot_test_project/')[1]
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

	projectname = _r2_project(path, projectdir)
	splat = list(path.partition(projectname))
	if len(splat)==3 and splat[2].startswith('/feature/'):
		splat[1] += '/feature/'
		splat[2] = splat[2][len('/feature'):]
	return [Path(splat[0] + splat[1]),  splat[2][1:]]


def __asset(): pass

def split_asset_root(path):
	"""Returns the remainder of the path after the asset root folder. ::

	  >>> split_asset_root('N:/knutsen/asset/char/fisk/')
	  'char/fisk'
	  ['N:/knutsen/asset', 'char/fisk']
	  """

	pathx = resolve2022.split_projectdir(path)
	if pathx[1].lower().startswith('asset/'):
		return [Path(pathx[0], 'asset'), pathx[1][6:]]
	elif pathx[1].lower().startswith('assets/'):
		return [Path(pathx[0], 'assets'), pathx[1][7:]]
	else:
		raise ResolveError("Could not extract asset root folder from path '%s'" % path)

	return pathx

def asset_type(path):
	xpath = split_asset_root(path)[1].split('/')
	if not xpath:
		raise ResolveError("Could not extract asset type from path '%s'" % path)
	return xpath[0]
_res2_asset_type = asset_type

def asset(path):
	"""Extracts the asset name from a path."""
	xpath = split_asset_root(path)[1].split('/')
	if len(xpath) < 2:
		raise ResolveError("Could not extract asset name from path '%s'" % path)
	return xpath[1]
_res2_asset = asset

def asset_step(path, projectname='', errors=ERROR_LEVEL):#, project_steps_only=False):
	"""Extracts the pipeline step from an asset path. Returns a ``qshot.Step`` object,
	which can be used as a string. ::

	   >>> step = asset_step('C:/elis/asset/char/bobby/model')
	   >>> print step
	   model
	   >>> step.code, step.name, step.weight
	   ('model', 'Model', 2)
	   >>> step.icon
	   Icon(u'c:\\qvisten_pipeline\\qshot-dev\\icons\\qshot\\step\\model.png')
	"""
	from qshot.config.tasks import get_steps, get_steps_all
	projectname = projectname or _r2_project(path)

##	steps = [get_steps('Asset', projectname) if project_steps_only\
##	         else get_steps_all()]
	steps = get_steps('Asset', projectname)
	xpath = split_asset_root(path)[1]
	for x in reversed(xpath.split('/')):
		if x.lower() in steps:
			return [st for st in steps if st==x.lower()][0]

	_handle_error(errors, "Could not extract asset step[from path '%s'" % path)
	return ''
_res2_asset_step = asset_step

def _handle_error(level, message):
	if level=='strict':
		raise ResolveError(message)
	elif level in ('warn','warning'):
		warnings.warn(message)

def is_asset(path):
	try:
		_res2_asset(path)
		return True
	except ResolveError:
		return False

def __seq_shot(): pass
'''
def __split_footage(path):
	"""Returns the remainder of the path after the footage OR output root folder.::

	>>> split_footage('N:/knutsen/footage/q001.0')
	'q001.0'
	[Path('N:/knutsen/footage'), 'q001.0']
	"""
	pathx = split_project(path)
	chunk = pathx[1].lower()
	if chunk.startswith('footage/'):
		root_path = pathx[0] / pathx[1][:7]
		remainder = pathx[1][8:]
	elif chunk.startswith('output/'):
		root_path = pathx[0] / pathx[1][:6]
		remainder = pathx[1][7:]
	else:
		raise ResolveError("Failed to split on footage/output folder in path '%s'" % path)
	return [root_path, remainder]
'''
def split_sequence_root(path):
	"""Returns the remainder of the path after the footage or output folder.::

	>>> split_sequence_root('N:/sabeltann/footage/q001.0')
	[Path(u'N:/sabeltann/footage'), 'q001.0']
	...
	>>> split_sequence_root('N:/sabeltann/output/q001.0/shots/q001.0_s001.0')
	[Path(u'N:/sabeltann/output'), 'q001.0/shots/q001.0_s001.0']
	"""
	# Alternative approach:
	##pathx = split_project(path)
	##chunk = pathx[1].lower()
	##if chunk.startswith('footage/'):
	##	root_path = pathx[0] / pathx[1][:7]
	##	remainder = pathx[1][8:]
	##elif chunk.startswith('output/'):
	##	root_path = pathx[0] / pathx[1][:6]
	##	remainder = pathx[1][7:]
	##else:
	##	raise ResolveError("Failed to split on footage/output folder in path '%s'" % path)
	##return [root_path, remainder]

	path = _normpath(path)
	tokens = None
	for x in ('footage', 'output'):
		y = '/%s/' % x
		if y in path:
			tokens = path.split(y)
			tokens[0] += '/'+x
			break
	if tokens:
		return [Path(tokens[0]).fslash, tokens[1]]
	return [None, None]
'''
def __split_sequence(path):
	# project/footage/seq
	pathx = split_footage(path)
	chunks = pathx[1].split('/')

	if pathx[0].endswith('footage'):
		root_dir = pathx[0] / chunks[0]
		remainder = '/'.join(chunks[1:])
		if not pathx[1].startswith('q'):
			raise ResolveError(path)
	elif pathx[0].endswith('output'):
		root_dir = pathx[0] / chunks[0]+'/'+chunks[1]
		remainder = '/'.join(chunks[2:])
	if not root_dir.split('/')[-1].startswith('q'):
		raise ResolveError('Unable to split on seqdir: %s' % path)
	return [root_dir, remainder]
'''
def split_sequence(path):
	# project/footage/seq
	root, remain = split_sequence_root(path)
	if root is None and remain is None:
		return [None, None]
	chunks = remain.split('/') #if remain else []
	if root.endswith('footage'):#
		if not remain.startswith('q'):
			raise ResolveError(path)
		return [Path(root, chunks[0]).fslash,
		        '/'.join(chunks[1:])]
	elif root.endswith('output'):
		if not chunks[1].startswith('q'):
			raise ResolveError(path)
		return [Path(root, *chunks[:2]).fslash,
		        '/'.join(chunks[2:])]
if __name__=='__main__':
	split_sequence('S:/pipeline/qshot_test_projects/big_buck_bunny/asset/char/bird')

def sequence(path):
	# project/footage/seq
	pathx = split_sequence_root(path)[1]
	if pathx is None:
		return None
	if not pathx.startswith('q'):
		raise ResolveError("Assumed sequence name does not start with 'q'")
	return pathx.split('/')[0]
_resolve_sequence = sequence

def is_sequence(path):
	try:
		_resolve_shot(path)
		return False
	except ResolveError:
		try:
			return sequence(path) is not None
		except ResolveError:
			return False
	raise ResolveError('shouldnt have made it this far!')

def scene(path):
	"""Get the scene name from a file name. Given path must be an scene file"""
	import qshot.config.tasks as config_tasks
	steps = config_tasks.get_steps('Shot', '', False)
	steps = [st['code'] for st in steps]
	name = Path(path).stem
	for step in steps:
		name = name.replace('_'+step, '')
	return name

def seqname(path):
	return shotname(path).split('_')[0]

def shot(path):
	"""Extracts the shot name from a path.

	This splits the path and looks for the shotname in certain places.
	`shotname` will find it anywhere in path. Stupid mess,. Should probably
	use regex. DAMNIT

	This understand both seq/shot and seq/shots/shot, but will fail if
	the shot folder is directly under the footage folder. ::

	   >>> shot('N:/prj/footage/q001/s001')
	   's001'
	   >>> shot('N:/prj/footage/q001/shots/s001')
	   's001'
	   >>> shot('N:/prj/footage/q001_s001')
	   Traceback (most recent call last):
		 ...
	   qshot.ResolveError: N:/prj/footage/q001_s001
	"""
	pathx = split_sequence(path)[1]
	if not pathx or pathx=='shots':
		raise ResolveError(path)
	if pathx.startswith('shots/'):
		shotname = pathx.split('/')[1]
	else:
		shotname = pathx.split('/')[0]

	if not shotname.startswith(('q','s')):
		raise ResolveError("Assumed shot name does not start with 'q' or 's'")
	return shotname
_resolve_shot = shot # lambda *x, **xx: shot(*x, **xx)

def shotname(path):
	"""Man this sucks - just use a regex"""
	tokens = Path(path).splitall()
	from fnmatch import fnmatch
	for t in tokens:
		if fnmatch(t, 'q*.*_s*.*'):
			return '_'.join(t.split('_')[:2])
	raise ResolveError("Failed to extract shot name from path '%s'" % path)

_resolve_shotname = shotname # lambda *x, **xx: shotname(*x, **xx)


def is_shot(path):
	try:
		s = _resolve_shot(path)
		return s != ''
	except ResolveError:
		return False

if __name__=='__main__':

	print(shot(r'N:\sabeltann\footage\q005.0\shots\q005.0_s001.0\comp'))
	print(shot(r'N:\sabeltann\output\render\q005.0\shots\q005.0_s001.0\main-v009\q005.0_s001.0-main-v009-beauty.1050.png'))