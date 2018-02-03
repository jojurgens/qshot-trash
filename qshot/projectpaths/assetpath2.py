"""
Much simplified version of ``assetpath``, which just has way too much magic
"""

import os
from resolve_path import ResolvePathError
from qshot import Path, constants, ArgumentError
import qshot.lib.helpers as h

def _normpath(*tokens):
	# todo: UNC paths
	if not tokens:
		return tokens
	path = os.path.join(*tokens)
	path = os.path.normpath(path)
	if path=='.':
		path = ''
	path = path.replace('\\','/')
	if path.endswith('/'):
		path = path[:-1]
	return path

def _resolve(project, asset):
	import time
	from qshot.api._base import resolve
	tm =  time.time()
	import qshot.api.db as db
	connection = db.ConnectionWrapper()

	if qshot.__version__.startswith('2'):
		project = resolve('Project', project)
		print 'Fetch project', round(time.time()-tm, 3), project['code']
		asset =  resolve('Asset', asset, project=project)
		print 'Fetch asset', round(time.time()-tm, 3), asset['code']
	else:
		project = resolve('Project', project, declarative=False, connection=connection)
		print 'Fetch project', round(time.time()-tm, 3), project['code']
		asset =  resolve('Asset', asset, project=project, declarative=False, connection=connection)
		print 'Fetch asset', round(time.time()-tm, 3), asset['code']

	connection.close()
	print '_resolved -', round(time.time()-tm, 3), asset['code']

	return project, asset


def assetdir_from_entity(project, asset, step='', db=True):

	# If project and/or asset are passed as int (presumably database id)
	# or string (entity code), fetch data for both from the database
	if (isinstance(project, (basestring, int, long))
	    or isinstance(asset, (basestring, int, long))):
		tm = time.time()
		project, asset = _resolve(project, asset)
		if 'qshot-dev' in __file__:
			qshot.PRINT((u'Resolved in %s sec: %s, %s/%i'
				         % (round(time.time()-tm, 3), project['code'], asset['code'], asset['id'])))

	projectdir = _normpath(project['path_root'] or '').replace('\\','/')
	asset_root = (asset.get('path_root') or '').replace('\\','/')

	if asset_root:
		# If `path_root` is set on asset, check if it is a relative path
		# and join it with project root if it is
		if projectdir and projectdir not in asset_root:
			asset_root = _normpath(projectdir, asset_root)
	else:
		if not projectdir:
			raise ResolvePathError('need projectdir')
		asset_root = ('{projectdir}/{type}/{code}'
		              .format(projectdir=projectdir, type=asset['type'], code=asset['code']))

	if step:
		# Return the step folder - usually <asset_dir>/<step> -
		# for example /bbb/asset/char/bunny/model
		return Path(asset_root, step)
	else:
		return Path(asset_root)


def default_folders(parent_dir, step, assetname, safe=True):
	parent_dir = _normpath(parent_dir)
	if not parent_dir.endswith('/'+step):
		parent_dir = parent_dir+'/'+step
	if safe:
		parent_dir = h.str_safe(parent_dir)
		assetname = h.str_safe(assetname)
	if step=='design':
		return [Path(parent_dir), Path(parent_dir, 'references')]
	else:
		return [Path(parent_dir, 'dev')]


STEP_SEPARATOR = '_'
def default_files(parent_dir, step, assetname, default_create=True, safe=True):
	parent_dir = _normpath(parent_dir)
	if not parent_dir.endswith('/'+step):
		parent_dir = parent_dir+'/'+step
	if safe:
		parent_dir = h.str_safe(parent_dir)
		assetname = h.str_safe(assetname)
	if step=='design':
		return []
	else:
		format_args = {'ass': assetname, 'step': step, 'sep': constants.STEP_SEPARATOR}
		paths = [Path(parent_dir, 'dev/{ass}{sep}{step}.ma'.format(**format_args))]
		if not default_create:
			paths.append(Path(parent_dir, '{ass}{sep}{step}.mb'.format(**format_args)))
		return paths


if __name__=='__main__':
	PROJECT = {'code': 'MyMovie', 'path_root': 'X:/MyMovie'}
	ASSET = {'code': 'bunny', 'type': 'Char'}
	assdir = assetdir_from_entity(PROJECT, ASSET)
	assdir