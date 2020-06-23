"""
Functions related to figuring out project name, asset type and name, sequences
and shots by parsing file paths. This is very dependent on the file structure used
at Qvisten, and will need extensive rewriting to make it work elsewhere.

We should eventually make all of this a lot more abstract, so it can work
based on some kind of filepath template system.
"""

import os
import warnings
import qshot
from qshot import Path

class ResolvePathError(Exception):
	pass

def resolve_path(what, path):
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
		raise ResolvePathError(what)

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
##		raise ResolvePathError(what)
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
##		raise ResolvePathError(what)


##def _api(entity_type, code_or_id, project=None):
##	from qshot.api.find import find
##	return find(entity_type, arg, project)
##
##def _sql(entity_type, code_or_id, project=None):
##	import qshot.api._base as api_base
##	return api_base.resolve(entity_type, code_or_id, project)

def _normpath(path):
	# todo: UNC paths
	if not path:
		return path
	path = str(os.path.normpath(path))
	if path=='.':
		path = ''
	path = path.replace('\\','/')
	if path.endswith('/'):
		path = path[:-1]
	return path


def expand_basepath(project_root, base, entity_root=''):
	# todo: Fix on Linux, and with UNC paths
	project_root = _normpath(project_root)
	base         = _normpath(base)
	entity_root  = _normpath(entity_root)

	if base and ':/' in base:
		return base
	if entity_root and ':/' in entity_root:
		return entity_root + '/' + base
	if project_root and base:
		return project_root + '/' + base
	return base

if __name__=='__main__':
	assert 'c:/prj/foo/bar' == expand_basepath('c:/prj', 'foo/bar')
	assert 'x:/prj/foo/bar' == expand_basepath('c:/prj', 'x:/prj/foo/bar')
	assert 'x:/prj/foo/bar' == expand_basepath('c:/prj', 'x:/prj/foo/bar', 'k:/prj')
	assert 'k:/prj/foo/bar' == expand_basepath('c:/prj', 'foo/bar', 'k:/prj')
	assert 'foo/bar' == expand_basepath('', 'foo/bar')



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

	# TODO: Support unc paths and qarchive/R: paths
	# TODO: Support PROJECTDIR env variable that is passed to Maya?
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
	if 'qvisten/kardemommeby/shooting' in path:
		return 'kardemommeby'

	if ':/' not in path:
		raise ResolvePathError('Windows drive letter paths only')
	if ':/qvisten/' in path.lower():
		projectname = path.split('/')[2]
	else:
		projectname = path.split('/')[1]
	return projectname


if __name__=='__main__':
	# how the hell to do this without db or folder lookup for none-standard paths
	print project('N:/knutsen/asset/char/bob/model/dev/bob_model.ma')
	print project('S:/pipeline/test_projects/qshot_test_project/asset/char/bob/model/dev/bob_model.ma')
	print project('C:/qvisten/solan2/asset/char/bob/model/dev/bob_model.ma')
	#os.environ['PROJECTDIR'] = 'S:/pipeline/test_projects/qshot_test_project'
	#print project('S:/pipeline/test_projects/qshot_test_project/asset/char/bob/model/dev/bob_model.ma')


def split_project(path, projectdir=''):
	"""Splits the path after the project root folder. ::

	This will use the projectdir argument when passed; otherwise, we will attempt to
	split according to the standard Qvisten folder structure - {drive}/{projectname} - eg N:/knutsen

	   >>> split_project('N:/knutsen/footage/q001.0/shots')
	   [Path('N:/knutsen'), 'footage/q001.0/shots']
	"""
	# TODO: Support PROJECTDIR env variable that is passed to Maya?

	if path.startswith('S:/pipeline/test_projects/'):
		return 'S:/pipeline/test_projects/qshot_test_project', path.split('qshot_test_project/')[1]

	path, projectdir = _normpath(path), _normpath(projectdir)
	if projectdir and projectdir not in path:
		if ':' in path:
			raise ResolvePathError("Could not separate project root '%s' from path '%s'" % (projectdir, path))
		# most likely this is a relative path already
		return ['', path]

	projectname = project(path, projectdir)
	splat = path.partition(projectname)
	return [Path(splat[0] + splat[1]),  splat[2][1:]]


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
		raise ResolvePathError("Could not extract asset root folder from path '%s'" % path)

	return pathx


def asset_type(path):
	xpath = split_asset_root(path)[1].split('/')
	if not xpath:
		raise ResolvePathError("Could not extract asset type from path '%s'" % path)
	return xpath[0]


def asset(path):
	"""Extracts the asset name from a path."""
	xpath = split_asset_root(path)[1].split('/')
	if len(xpath) < 2:
		raise ResolvePathError("Could not extract asset name from path '%s'" % path)
	return xpath[1]


def split_footage(path):
	"""Returns the remainder of the path after the footage root folder.::

	>>> split_footage('N:/knutsen/footage/q001.0')
	'q001.0'
	[Path('N:/knutsen/footage'), 'q001.0']
	"""
	pathx = split_project(path)
	if not pathx[1].lower().startswith('footage/'):
		raise ResolvePathError("Failed to split on footage folder in path '%s'" % path)
	return [pathx[0] / pathx[1][:7], pathx[1][8:]]
##	return '/'.join(pathx.split('/')[1:])


def split_sequence(path):
	# project/footage/seq
	pathx = split_footage(path)
	if not pathx[1].startswith('q'):
		raise ResolvePathError(path)
	split_seq = pathx[1].split('/')
	return [pathx[0] / split_seq[0], '/'.join(split_seq[1:])]


def sequence(path):
	# project/footage/seq
	pathx = split_footage(path)[1]
	if not pathx.startswith('q'):
		raise ResolvePathError("Assumed sequence name does not start with 'q'")
	return pathx.split('/')[0]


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
	   qshot.ResolvePathError: N:/prj/footage/q001_s001
	"""
	pathx = split_sequence(path)[1]
	if not pathx or pathx=='shots':
		raise ResolvePathError(path)
	if pathx.startswith('shots/'):
		shotname = pathx.split('/')[1]
	else:
		shotname = pathx.split('/')[0]

	if not shotname.startswith(('q','s')):
		raise ResolvePathError("Assumed shot name does not start with 'q' or 's'")
	return shotname

# lazy bastards who can't be bothered to type [1]
def chop_project(path):
	"""Returns the remainder of the path after the project root folder. ::

	   >>> chop_project('N:/knutsen/footage/q001.0/shots')
	   'footage/q001.0/shots'
	"""
	return split_project(path)[1]

def chop_asset_root(path):
	return split_asset_root(path)[1]


if __name__=='__main__':
	resolve_path('asset', 'C:/myProject/asset/char/bobby/')

	def assert_print(func, *args):
		expect = args[-1]
		args = args[:1]
		result = func(*args)
		assert result == expect
		args_str = "', '".join(args)
		print "%s('%s') > '%s'" % (str(func).split(' ')[1], args_str, result)

	# PROJECT
	assert_print( split_project, 'N:/knutsen/footage',            ['N:/knutsen',       'footage']     )
	assert_print( split_project, 'N:/knutsen/footage/anim/',      ['N:/knutsen',       'footage/anim'])
	assert_print( split_project, 'C:/qvisten/solan2/footage/\\/', ['C:/qvisten/solan2','footage']     )

	assert_print( chop_project, 'N:/knutsen/footage',            'footage'     )
	assert_print( chop_project, 'N:/knutsen/footage/anim/',      'footage/anim')
	assert_print( chop_project, 'C:/qvisten/solan2/footage///',  'footage'     )

	assert_print(project, 'N:/knutsen/footage', 'knutsen')
	assert_print(project, 'C:/qvisten/solan2/footage', 'solan2')
	#assert_print(project, 'R:/feature/solan2/footage', 'solan2')


	# ASSET
	split_asset_root('N:\\knutsen/assets/char/fisk/')
	assert_print( split_asset_root, 'N:/knutsen/asset/char/fisk/',   ['N:/knutsen/asset', 'char/fisk'])
	assert_print( split_asset_root, 'N:\\knutsen/AssET/char/fisk/',  ['N:/knutsen/asset', 'char/fisk'])
	assert_print( split_asset_root, 'N:\\knutsen/assets/char/fisk/', ['N:/knutsen/assets', 'char/fisk'])

	# resolve asset_type
	assert asset_type('N:/knutsen/asset/char/fisk/')                                   == 'char'
	assert asset_type('C:\\qvisten/////solan2/asset/char//fisk\\')                     == 'char'
	assert resolve_path('asset_type', 'C:\\qvisten/////solan2/asset/char//fisk\\')     == 'char'

	# get asset name
	assert asset('N:/knutsen/asset/char/fisk/')                                        == 'fisk'
	assert asset('P:\\/knutsen"@#*@/asset/char/fisk\\skksjdkjs')                       == 'fisk'
	assert asset('N:/knutsen/asset/char/fisk/model/FISK_model.mb')                     == 'fisk'
	assert asset('N:/knutsen/asset/char/FISK/model/fisk_model.mb')                     == 'FISK'
	assert resolve_path('asset', 'N:/knutsen/asset/char/FISK/model/fisk_model.mb')     == 'FISK'

	# split footage
	assert_print( split_footage, 'N:/knutsen/fOOtage/q001.0',       ['N:/knutsen/fOOtage', 'q001.0'])
	assert_print( split_footage, 'N:/knutsen/footage/q001.0/shot1', ['N:/knutsen/footage', 'q001.0/shot1'])

	# split sequence
	assert_print( split_sequence, 'N:/knutsen/footage/q001.0',
	              ['N:/knutsen/footage/q001.0', ''])
	assert_print( split_sequence, 'N:/knutsen/footage/q001.0/q001.0/stuff',
	              ['N:/knutsen/footage/q001.0', 'q001.0/stuff'])

	# get sequence name
	assert sequence('N:/knutsen/footage/q001.0')                                      == 'q001.0'
	assert sequence('N:/knutsen/footage/q001.0/shots')                                == 'q001.0'
	assert resolve_path('sequence', 'N:/knutsen/footage/q001.0/shots')                == 'q001.0'

	# get shot name
	assert shot('N:/prj/footage/q001/s001')                                            == 's001'
	assert shot('N:/prj/footage/q001/shots/s001')                                      == 's001'
	assert shot('N:/prj/footage/q001/shots/q001.0_s001.0')                             == 'q001.0_s001.0'
	assert shot('N:/prj/footage/q001/shots/q001.0_s001.0b')                            == 'q001.0_s001.0b'
	assert shot('N:/prj/footage/q001/shots/q001.0_s0001.0')                            == 'q001.0_s0001.0'

	from qshot.lib.helpers import assert_raises

	assert_raises(ResolvePathError, project, 'N:')
	assert_raises(ResolvePathError, project, 'knutsen/footage/q001.0')
	assert_raises(ResolvePathError, project, '\\qfile02\knutsen')

	assert_raises(ResolvePathError, asset_type, 'N:/knutsen/asset')
	assert_raises(ResolvePathError, asset_type, 'N:/knutsen/footage')

	assert_raises(ResolvePathError, asset, 'N:/knutsen/asset')
	assert_raises(ResolvePathError, asset, 'N:/knutsen/asset/char')
	assert_raises(ResolvePathError, asset, 'N:/knutsen/footage')

	assert_raises(ResolvePathError, sequence, 'N:/knutsen/footage')
	assert_raises(ResolvePathError, sequence, 'N:/knutsen/footage/myFilthySequence')
	assert_raises(ResolvePathError, sequence, 'N:/knutsen/asset/char/bobbyBang')

	assert_raises(ResolvePathError, shot, 'N:/knutsen/footage/q001.0/shots')
	assert_raises(ResolvePathError, shot, 'N:/knutsen/footage/q001.0/shots/myFilthyShot')
	assert_raises(ResolvePathError, shot, 'N:/knutsen/footage/q001.0/myFilthyShot')
	assert_raises(ResolvePathError, shot, 'N:/knutsen/asset/char/bobbyBang')

	assert_raises(ResolvePathError, shot, 'N:/knutsen/footage/q001.0')
	assert_raises(ResolvePathError, shot, 'N:/knutsen/footage/q001.0/shots')
	assert_raises(ResolvePathError, shot, 'N:/knutsen/footage/q001.0/shots/myFilthyShot')
	assert_raises(ResolvePathError, shot, 'N:/knutsen/footage/q001.0/myFilthyShot')
	assert_raises(ResolvePathError, shot, 'N:/knutsen/asset/char/bobbyBang')