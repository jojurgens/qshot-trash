import os
import qshot

class ResolveError(Exception):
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
		raise ResolveError(what)

def split_path(what, path):
	if what == 'project':
		return split_project(path)
	elif what == 'asset_root':
		return split_asset_root(path)
	elif what == 'footage':
		return split_footage(path)
	elif what == 'sequence':
		return split_sequence(path)
	else:
		raise ResolveError(what)


##def _api(entity_type, code_or_id, project=None):
##	from qshot.api.find import find
##	return find(entity_type, arg, project)
##
##def _sql(entity_type, code_or_id, project=None):
##	import qshot.api._base as api_base
##	return api_base.resolve(entity_type, code_or_id, project)

def _normpath(path):
	path = str(os.path.normpath(path))
	return path.replace('\\','/')

def project(path):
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
	projectname = ''
	path = _normpath(path)
	if ':/' not in path:
		raise ResolveError('Windows drive letter paths only')
	if ':/qvisten/' in path.lower():
		projectname = path.split('/')[2]
	else:
		projectname = path.split('/')[1]
	return projectname


def split_project(path):
	"""Returns the remainder of the path after the project root folder. ::

	   >>> split_project('N:/knutsen/footage/q001.0/shots')
	   'footage/q001.0/shots'
	"""
	path = _normpath(path)
	splat = path.partition(project(path))[-1][1:]
	return splat


def split_asset_root(path):
	"""Returns the remainder of the path after the asset root folder. ::

	  >>> split_asset_root('N:/knutsen/asset/char/fisk/')
	  'char/fisk'
	  """
	pathx = split_project(path)
	if not pathx.lower().startswith(('asset/', 'assets/')):
		raise ResolveError("Could not extract asset root folder from path '%s'" % path)
	return '/'.join(pathx.split('/')[1:])

def asset_type(path):
	xpath = split_asset_root(path).split('/')
	if not xpath:
		raise ResolveError("Could not extract asset type from path '%s'" % path)
	return xpath[0]


def asset(path):
	"""Extracts the asset name from a path."""
	xpath = split_asset_root(path).split('/')
	if len(xpath) < 2:
		raise ResolveError("Could not extract asset name from path '%s'" % path)
	return xpath[1]


def split_footage(path):
	"""Returns the remainder of the path after the footage root folder"""
	pathx = split_project(path)
	if not pathx.lower().startswith('footage/'):
		raise ResolveError("Failed to split on footage folder in path '%s'" % path)
	return '/'.join(pathx.split('/')[1:])


def split_sequence(path):
	pathx = split_footage(path)
	if not pathx.startswith('q'):
		raise ResolveError(path)
	return '/'.join(pathx.split('/')[1:])


def sequence(path):
	pathx = split_footage(path)
	if not pathx.startswith('q'):
		raise ResolveError("Assumed sequence name does not start with 'q'")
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
	   qshot.ResolveError: N:/prj/footage/q001_s001
	"""
	pathx = split_sequence(path)
	if not pathx or pathx=='shots':
		raise ResolveError(path)
	if pathx.startswith('shots/'):
		shotname = pathx.split('/')[1]
	else:
		shotname = pathx.split('/')[0]

	if not shotname.startswith(('q','s')):
		raise ResolveError("Assumed shot name does not start with 'q' or 's'")
	return shotname


if __name__=='__main__':
	resolve_path('asset', 'C:/myProject/asset/char/bobby/')

	def assert_print(func, expect, *args):
		result = func(*args)
		assert result == expect
		args_str = "', '".join(args)
		print "%s('%s') > '%s'" % (str(func).split(' ')[1], args_str, result)

	# split_project
	assert_print(split_project, 'footage',      'N:/knutsen/footage')                                              
	assert_print(split_project, 'footage/anim', 'N:/knutsen/footage/anim/')                                
	assert_print(split_project, 'footage',      'C:/qvisten/solan2/footage///')                                
	assert_print(split_path,    'footage',      'project', 'C:/qvisten/solan2/footage')   


	# get project 
	assert project('N:/knutsen/footage')                                               == 'knutsen'      
	assert project('C:/qvisten/solan2/footage')                                        == 'solan2'       
	assert resolve_path('project', 'x:\\knutsen\\assets')                              == 'knutsen'      
   
	# split asset root
	assert split_asset_root('N:/knutsen/asset/char/fisk/')                             == 'char/fisk'    
	assert split_asset_root('N:/knutsen/asset/char/fisk/')                             == 'char/fisk'    
	assert split_path('asset_root', 'C:/qvisten/solan2/asset/char/fisk')               == 'char/fisk'    
    
	# resolve asset_type 
	assert asset_type('N:/knutsen/asset/char/fisk/')                                   == 'char'         
	assert asset_type('C:\\qvisten/////solan2/asset/char//fisk\\')                     == 'char'         
	assert resolve_path('asset_type', 'C:\\qvisten/////solan2/asset/char//fisk\\')     == 'char'         
    
	# get asset name
	assert asset('N:/knutsen/asset/char/fisk/')                                        == 'fisk'         
	assert asset('P:\\/knutsen"@#*@/asset/char/fisk\\skksjdkjs')                       == 'fisk'         
	assert asset('N:/knutsen/asset/char/fisk/model/fisk_model.mb')                     == 'fisk'         
	assert asset('N:/knutsen/asset/char/FISK/model/fisk_model.mb')                     == 'FISK'         
	assert resolve_path('asset', 'N:/knutsen/asset/char/FISK/model/fisk_model.mb')     == 'FISK'         
    
	# split footage
	assert split_footage('N:/knutsen/footage/q001.0')                                  == 'q001.0'       
	assert split_footage('N:/knutsen/footage/q001.0/shot1')                            == 'q001.0/shot1' 
	assert split_path('footage', 'N:/knutsen/footage/q001.0')                          == 'q001.0'       
    
	# split sequence
	assert split_sequence('N:/knutsen/footage/q001.0')                                 == ''             
	assert split_sequence('N:/knutsen/footage/q001.0/shots/shot1')                     == 'shots/shot1'  
	assert split_path('sequence', 'N:/knutsen/footage/q001.0/shots/shot1')             == 'shots/shot1'  
    
	# get sequence name
	assert sequence('N:/knutsen/footage/q001.0')                                      == 'q001.0'       
	assert sequence('N:/knutsen/footage/q001.0/shots')                                == 'q001.0'       
	assert resolve_path('sequence', 'N:/knutsen/footage/q001.0/shots')                == 'q001.0'       
    
	# get shot name
	assert shot('N:/prj/footage/q001/s001')                                            == 's001'         
	assert shot('N:/prj/footage/q001/shots/s001')                                      == 's001'         

	from qshot.lib.helpers import assert_raises

	assert_raises(ResolveError, project, 'N:')
	assert_raises(ResolveError, project, 'knutsen/footage/q001.0')
	assert_raises(ResolveError, project, '\\qfile01\feature\knutsen')

	assert_raises(ResolveError, asset_type, 'N:/knutsen/asset')
	assert_raises(ResolveError, asset_type, 'N:/knutsen/footage')

	assert_raises(ResolveError, asset, 'N:/knutsen/asset')
	assert_raises(ResolveError, asset, 'N:/knutsen/asset/char')
	assert_raises(ResolveError, asset, 'N:/knutsen/footage')

	assert_raises(ResolveError, sequence, 'N:/knutsen/footage')
	assert_raises(ResolveError, sequence, 'N:/knutsen/footage/myFilthySequence')
	assert_raises(ResolveError, sequence, 'N:/knutsen/asset/char/bobbyBang')

	assert_raises(ResolveError, shot, 'N:/knutsen/footage/q001.0/shots')
	assert_raises(ResolveError, shot, 'N:/knutsen/footage/q001.0/shots/myFilthyShot')
	assert_raises(ResolveError, shot, 'N:/knutsen/footage/q001.0/myFilthyShot')
	assert_raises(ResolveError, shot, 'N:/knutsen/asset/char/bobbyBang')

	assert_raises(ResolveError, shot, 'N:/knutsen/footage/q001.0')
	assert_raises(ResolveError, shot, 'N:/knutsen/footage/q001.0/shots')
	assert_raises(ResolveError, shot, 'N:/knutsen/footage/q001.0/shots/myFilthyShot')
	assert_raises(ResolveError, shot, 'N:/knutsen/footage/q001.0/myFilthyShot')
	assert_raises(ResolveError, shot, 'N:/knutsen/asset/char/bobbyBang')