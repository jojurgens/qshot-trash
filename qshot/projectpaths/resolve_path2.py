import os
import warnings
import qshot
from qshot import Path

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
	if not path and qshot.EXECUTABLE=='maya':
		import pymel.core as pc
		path = pc.sceneName()

	what = what.lower()
	if what == 'project':
		return project(path)
	elif what in ('assettype', 'asset_type'):
		return asset_type(path)
	elif what == 'asset':
		return asset(path)
	elif what == 'sequence':
		return sequence(path)
	elif what == 'shot':
		return shot(path)
	else:
		raise ResolveError(what)

##def split_path(what, path):
##	what = what.lower()
##	if what == 'project':
##		return split_project(path)
##	elif what == 'asset_root':
##		return split_asset_root(path)
##	elif what == 'footage':
##		return split_footage(path)
##	elif what == 'sequence':
##		return split_sequence(path)
##	else:
##		raise ResolveError(what)
##
##def chop_path(what, path):
##	what = what.lower()
##	if what == 'project':
##		return chop_project(path)
##	elif what == 'asset_root':
##		return chop_asset_root(path)
##	elif what == 'footage':
##		return chop_footage(path)
##	elif what == 'sequence':
##		return chop_sequence(path)
##	else:
##		raise ResolveError(what)


##def _api(entity_type, code_or_id, project=None):
##	from qshot.api.find import find
##	return find(entity_type, arg, project)
##
##def _sql(entity_type, code_or_id, project=None):
##	import qshot.api._base as api_base
##	return api_base.resolve(entity_type, code_or_id, project)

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

def project(path, projectdir=''):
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
	# thinks the proect name is 'Users'. MUST use some kind of environment
	# variables or config files in the project root folder.

	# TODO: Support unc paths and qarchive/R: paths
	# As a last resort, maybe analyze the contents of each folder to figure
	# out which one is the project folder
	if 'test_projects/qshot_test_project' in path.replace('\\','/'):
		return 'qshot_test_project'
	projectname = ''
	path = _normpath(path)

	if projectdir:
		projectdir = _normpath(projectdir)
		return projectdir.split('/')[-1]

	# Temp goddamn Solan3 local shoot hack
	if 'qvisten/solan3/shooting' in path:
		return 'solan3'
	if ':/' not in path:
		raise ResolveError('Windows drive letter paths only')
	if ':/qvisten/' in path.lower():
		projectname = path.split('/')[2]
	else:
		projectname = path.split('/')[1]
	return projectname

##def guess_project(path):
##	path = Path(_normpath(path))
##	# walk up in hierarchy and look for the banana
##	#possible_dirs = [(('asset','assets'), True), ('dailies', False),
##	#               ('documents','e
##	"""
##	asset/assets
##	dailies
##	documents
##	footage
##	edit/editorial
##	footage
##	promotion_presentation
##	preproduction
##	"""
##	matches = 0
##	if matches > 5:
##		return True

if __name__=='__main__':
	# how the hell to do this without db or folder lookup for none-standard paths
	print project('N:/knutsen/asset/char/bob/model/dev/bob_model.ma')
	print project('S:/pipeline/test_projects/qshot_test_project/asset/char/bob/model/dev/bob_model.ma')
	print project('C:/qvisten/solan2/asset/char/bob/model/dev/bob_model.ma')
	#os.environ['PROJECTDIR'] = 'S:/pipeline/test_projects/qshot_test_project'
	#print project('S:/pipeline/test_projects/qshot_test_project/asset/char/bob/model/dev/bob_model.ma')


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
	if path.startswith('S:/pipeline/test_projects/'):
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

	projectname = project(path, projectdir)
	splat = path.partition(projectname)
	return [Path(splat[0] + splat[1]),  splat[2][1:]]


def __asset(): pass

def split_asset_root(path):
	"""Returns the remainder of the path after the asset root folder. ::

	  >>> split_asset_root('N:/knutsen/asset/char/fisk/')
	  'char/fisk'
	  ['N:/knutsen/asset', 'char/fisk']
	  """
	pathx = split_project(path)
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

def asset(path):
	"""Extracts the asset name from a path."""
	xpath = split_asset_root(path)[1].split('/')
	if len(xpath) < 2:
		raise ResolveError("Could not extract asset name from path '%s'" % path)
	return xpath[1]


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
	from qshot.config.tasks import get_steps3, get_steps_all
	projectname = projectname or project(path)

##	steps = [get_steps3('Asset', projectname) if project_steps_only\
##	         else get_steps_all()]
	steps = get_steps3('Asset', projectname)
	xpath = split_asset_root(path)[1]
	for x in reversed(xpath.split('/')):
		if x.lower() in steps:
			return [st for st in steps if st==x.lower()][0]

	_handle_error(errors, "Could not extract asset step[from path '%s'" % path)
	return ''

def _handle_error(level, message):
	if level=='strict':
		raise ResolveError(message)
	elif level in ('warn','warning'):
		warnings.warn(message)


def is_asset(path):
	try:
		asset(path)
		return True
	except ResolveError:
		return False


if __name__=='__main__':
	step = asset_step('C:/elis/asset/char/bobby/model')
	step


if __name__=='__main__':
	assert asset('C:/myProject/asset/char/bobby/') == 'bobby'


def __seq_shot(): pass

def split_sequence_root(path):
	"""Returns the remainder of the path after the footage or output folder.::

	>>> split_sequence_root('N:/sabeltann/footage/q001.0')
	[Path(u'N:/sabeltann/footage'), 'q001.0']
	...
	>>> split_sequence_root('N:/sabeltann/output/q001.0/shots/q001.0_s001.0')
	[Path(u'N:/sabeltann/output'), 'q001.0/shots/q001.0_s001.0']
	"""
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

def split_sequence(path):
	# project/footage/seq
	root, remain = split_sequence_root(path)
	if root is None and remain is None:
		return [None, None]
	if not remain.startswith('q'):
		raise ResolveError(path)
	split_seq = remain.split('/')
	return [Path(root, split_seq[0]).fslash, '/'.join(split_seq[1:])]

def sequence(path):
	# project/footage/seq
	pathx = split_sequence_root(path)[1]
	if pathx is None:
		return None
	if not pathx.startswith('q'):
		raise ResolveError("Assumed sequence name does not start with 'q'")
	return pathx.split('/')[0]


def is_sequence(path):
	try:
		shot(path)
		return False
	except ResolveError:
		try:
			sequence(path)
			return True
		except ResolveError:
			return False
	raise ResolveError('shouldnt have made it this far!')

def scene(path):
	"""Get the scene name from a file name. Given path must be an scene file"""
	import qshot.config.tasks as config_tasks
	steps = config_tasks.get_steps3('Shot', '', False)
	steps = [st['code'] for st in steps]
	name = Path(path).stem
	for step in steps:
		name = name.replace('_'+step, '')
	return name

def shotname(path):
	"""Lordie Lord, I'm pretty sure I've written this already, but forgot where"""
	tokens = Path(path).splitall()
	from fnmatch import fnmatch
	for t in tokens:
		if fnmatch(t, 'q*.*_s*.*'):
			return '_'.join(t.split('_')[:2])
	raise ResolveError("Failed to extract shot name from path '%s'" % path)

def seqname(path):
	return shotname(path).split('_')[0]

#path = ('N:/kutoppen/editorial/sequences/q001.0/shots/anim/q001.0_s001.0_anim.mov')

def shot(path):
	"""Extracts the shot name from a path.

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

def is_shot(path):
	try:
		shot(path)
		return True
	except ResolveError:
		return False
### lazy bastards who can't be bothered to type [1]
##def chop_project(path, projectdir=''):
##	"""Returns the remainder of the path after the project root folder. ::
##
##       >>> chop_project('N:/knutsen/footage/q001.0/shots')
##       'footage/q001.0/shots'
##       ...
##       >>> chop_project('s:/folder/something/test_projects/myTestProject/asset/char/bob/',
##       ... 	             r'S:\folder\something\test_projects/myTestProject')
##       'asset/char/bob/'
##	"""
##	return split_project(path, projectdir)[1]
##
##if __name__=='__main__':
##	print chop_project('s:/folder/something/test_projects/qshot_test_project/asset/char/bob/',
##	                   r'S:\folder\something\test_projects/qshot_test_project')
##	print chop_project('asset/char/bob/model/dev/bob_model.ma',
##	                   u'S:/pipeline/test_projects/qshot_test_project')
##def chop_asset_root(path):
##	return split_asset_root(path)[1]