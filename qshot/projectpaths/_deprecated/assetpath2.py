"""
Much simplified version of ``assetpath``, which just has way too much magic
"""

from __future__ import print_function, division
from qshot.qsix import basestring, long

qshot.RAISE_HELL('Deprecated module: assetpath2')
# IMPORTANT! This is used elsewere:
"""
qscripts/qscripts-dev/qscripts/apps/maya/events.py
#38:                import qshot.projectpaths.assetpath2 as asp2
62:                             import qshot.projectpaths.assetpath2 as asp2
	def first_load(self):
		if self.entity_type == 'Asset':
			if self.step=='model':
				p.sphere()
			elif self.step=='look':
				# get the path to the asset/model/asset_model.mb file and
				# reference it withou a namespace
				import qshot.projectpaths.assetpath2 as asp2
				model_mb = asp2.assetpath_from_entity(self.entity_id, 'model', default_pubfile=True)
				p.createReference(str(model_mb), defaultNamespace=True)
assetpath_from_entity = assetpath_from_entity
-------------------------------------------------------------------------------

195:                            import qshot.projectpaths.assetpath2 as asp2
"""
import os, time
import qshot
from qshot import Path, constants
import qshot.lib.helpers as h
from qshot.projectpaths.resolve import ResolvePathError

BUNNY_ROOT = '//storage01/pipeline/pipeline/test_projects/qshot_test_projects2/big_buck_bunny'
_TEST_DATA = {
    'project': {'code': 'big_buck_bunny', 'entity_type': 'Project', 'id': 98},
	'asset': {'code': u'rabbit', 'entity_type': 'Asset', 'id': 1367},
	'project_root': BUNNY_ROOT
    }

def normpath(*tokens):
	# todo: UNC paths
	if not tokens:
		return tokens
	for tok in tokens[1:]:
		if tok.startswith('/'):
			raise ResolvePathError("Only first part of path can start with /")
	if isinstance(tokens, (list, tuple)):
		path = os.path.join(*tokens)
	path = os.path.normpath(path)
	if path=='.':
		path = ''
	path = path.replace('\\','/')
	if path.endswith('/'):
		path = path[:-1]
	return path

def relative_path(projectdir, path):
	projectdir =  normpath(projectdir)
	path = normpath(path)
	if path.lower().startswith(projectdir.lower()):
		path2 = path[len(projectdir)+1:]
		return path2
	return path

def expand(projectdir, path):
	projectdir =  normpath(projectdir)
	path = normpath(path)
	if projectdir.lower() not in path.lower():
		path = normpath('%s/%s' % (projectdir, path))
	else:
		# use the same upper/lower case as projectdir value
		path = '%s/%s' % (projectdir, path[len(projectdir)+1:])
	return path

def _test_relative_path():
	assert 'asset/balle/boll.mb' == relative_path('c:/myProject', 'asset/balle/boll.mb')
	assert 'asset/balle/boll.mb' == relative_path('c:/myProject', 'c:/myProject/asset/balle/boll.mb')
	assert 'asset/balle/boll.mb' == relative_path('c:\\myProject', 'c:/myProject/asset/balle/boll.mb')
	assert 'asset/balle/boll.mb' == relative_path('c:\\myProject', 'C:/MYPROJECT/asset/balle/boll.mb')
	assert 'asset/balle/boll.mb' == relative_path('c:\\myProject\\', 'C:/MYPROJECT\\asset/balle\\boll.mb')

def _test_expand():
	assert 'c:/myProject/asset/balle/boll.mb' == expand('c:/myProject', 'asset/balle/boll.mb')
	assert 'c:/myProject/asset/balle/boll.mb' == expand('c:/myProject', 'c:/myProject/asset/balle/boll.mb')
	assert 'c:/myProject/asset/balle/boll.mb' == expand('c:\\myProject', 'c:/myProject/asset/balle/boll.mb')
	assert 'c:/myProject/asset/balle/boll.mb' == expand('c:\\myProject', 'C:/MYPROJECT/asset/balle/boll.mb')
	assert 'c:/myProject/asset/balle/boll.mb' == expand('c:\\myProject\\', 'C:/MYPROJECT\\asset/balle\\boll.mb')
	assert 'c:/mYpRoJeCt/asset/balle/boll.mb' == expand('c:\\mYpRoJeCt\\', 'C:/MYPROJECT\\asset/balle\\boll.mb')

def _resolve(entity):
	import time
	from qshot.api._base import resolve

	if isinstance(entity, (int, long)):
		return resolve('Asset', entity)
	elif (isinstance(entity, dict)
	    and entity.get('project',{}).get('path_root')
	    and entity.get('path_root')):
		return entity

	if entity['entity_type']=='Task':
		asset = resolve('Asset', entity['asset_id'])
	else:
		asset = resolve('Asset', entity)
	return asset

def assetpath_from_entity(asset, step='', default_devfile=False,
                          default_pubfile=False, db=True):
	# This is used by `qscripts/apps/maya/events.py`!!!
	tm = time.time()
	if db:
		asset_arg = asset # debug
		asset = _resolve(asset)
	##if qshot.DEV:
	##	qshot.PRINT((u'    Resolved db in %s sec: %s, %s/%i'
	##                 % (round(time.time()-tm, 3), project['code'], asset['code'], asset['id'])))

	projectdir = normpath(asset['project']['path_root'] or '').replace('\\','/')
	asset_root = (asset.get('path_root') or '').replace('\\','/')

	ARGS = {'projectdir':projectdir,
	        'type': asset['type'].lower(), # enabled in Maya branch
	        'code': asset['code'],
	        'step': step,
	        'sep': constants.STEP_SEPARATOR}
	if asset_root:
		# If `path_root` is set on asset, check if it is a relative path
		# and join it with project root if it is
		if projectdir and projectdir not in asset_root:
			if asset_root.startswith('/'):
				asset_root = asset_root[1:]
			asset_root2 = normpath(projectdir, asset_root)
		else:
			asset_root2 = asset_root
	else:
		if not projectdir:
			raise ResolvePathError('need projectdir')
		asset_root2 = ('{projectdir}/asset/{type}/{code}'.format(**ARGS))

	if step:
		# Return the step folder - usually <asset_dir>/<step> -
		# for example /bbb/asset/char/bunny/model
		stepdir = Path(asset_root2, step)
		if default_pubfile:
			return Path('{0}/{code}{sep}{step}.mb'.format(stepdir, **ARGS))
		elif default_devfile:
			return Path('{0}/dev/{code}{sep}{step}.ma'.format(stepdir, **ARGS))
		else:
			return Path(asset_root2, step)
	else:
		if default_pubfile or default_devfile:
			raise qshot.exc.ArgumentError("default_pubfile/default_pubfile cannot be used when step isn't passed")
		return Path(asset_root2)
ap2_assetdir_from_entity = assetpath_from_entity

def _test_assetdir_from_entity():
	# prj = m.Project.find_by(code='big_buck_bunny')
	# PROJECT = qshot._entity_hash(prj)
	# ASSETS = chars = qshot._entity_hash([x for x in prj[0].assets if x.type.lower()=='char'])
	asset = _TEST_DATA['asset']
	project_root = _TEST_DATA['project_root']

	assert assetpath_from_entity(asset, 'model') \
	       == project_root + '/asset/char/rabbit/model'

	basic_asset = {'entity_type': 'Asset',
	               'id': 9854,
	               'project': {'id': 1008}}
	assetpath_from_entity(basic_asset, 'model') \
		== 'N:/kardemommeby/fea'+'ture/asset/char/jesper/model'

	# assetpath_from_entity will fetch asset and project from db, UNLESS when
	# path_root is passed with the asset data. Not very intuitive at all
	p1 = assetpath_from_entity({'id': 9854,
								'code': 'jesper',
	                            'entity_type': 'Asset',
	                            'type': 'Char',
								#'path_root': '/gagaga/boing/jasper.blend',
								'project': {
									'id': 1008,
									'path_root': 'X:/MyMovie'}
								},
							   step = 'model')
	assert p1 == 'N:/kardemommeby/fea'+'ture/asset/char/jesper/model'

	p2 = assetpath_from_entity({'id': 9854,
								   'code': 'jesper',
	                               'entity_type': 'Asset',
	                               'type': 'Char',
								   'path_root': '/gagaga/boing/jasper/3dFiles',
								   'project': {
									   'id': 1008,
									   'path_root': 'X:/MyMovie'}},
								  step = 'model')
	assert p2 == 'X:/MyMovie/gagaga/boing/jasper/3dFiles/model'


def ap2_default_folders(parent_dir, step, assetname,
                        safe=True, default_create=True):
	"""
	Design
	N:/sabeltann/asset/char/ballefar/design
	N:/sabeltann/asset/char/ballefar/reference
	--------------------------------------------------
	Model
	N:/sabeltann/asset/char/ballefar/model/dev
	N:/sabeltann/asset/char/ballefar/output/model
	N:/sabeltann/asset/char/ballefar/texture/__default/v001
	N:/sabeltann/asset/char/ballefar/texture/dev
	N:/sabeltann/asset/char/ballefar/texture/fbx
	--------------------------------------------------
	Look
	N:/sabeltann/asset/char/ballefar/look/dev
	N:/sabeltann/asset/char/ballefar/output/look
	N:/sabeltann/asset/char/ballefar/texture/__default/v001
	N:/sabeltann/asset/char/ballefar/texture/dev
	N:/sabeltann/asset/char/ballefar/texture/fbx
	--------------------------------------------------
	Fur
	N:/sabeltann/asset/char/ballefar/fur/dev
	N:/sabeltann/asset/char/ballefar/output/fur
	--------------------------------------------------
	Shapes
	N:/sabeltann/asset/char/ballefar/shapes/dev
	--------------------------------------------------
	Setdress
	N:/sabeltann/asset/char/ballefar/setdress/dev
	--------------------------------------------------
	Rig
	N:/sabeltann/asset/char/ballefar/rig/dev
	--------------------------------------------------
	Cloth
	N:/sabeltann/asset/char/ballefar/cloth/dev
	--------------------------------------------------
	Assfx
	N:/sabeltann/asset/char/ballefar/assfx/dev

	"""
	parent_dir = Path(parent_dir).normpath().fslash
	if not parent_dir.splitall()[-1].lower() == step.lower():
		asset_root = parent_dir
		parent_dir = parent_dir+'/'+step
	else:
		asset_root = parent_dir.parent

	if safe:
		assetname = h.str_safe(assetname)
	parent_dir = Path(parent_dir)

	if step=='design':
		folders = [parent_dir, parent_dir.parent / 'reference']
	elif step in ('look', 'texture', 'model'):
		# Texture is not an actual pipeline step at the moment, but the modellers
		# will need to export an fbx manually to the texture folder, so create the
		# texture folders when creating the model folders.
		folders = [
		    parent_dir / 'dev',
		    asset_root  /'texture/dev',
		    asset_root  /'texture/fbx',
		    asset_root  /'texture/__default/v001'
		]
		#if step=='look':
		#	folders.extend([
		#	    parent_dir  / 'fbx',
		#	    parent_dir  / '__default/v001'
		#	])
	else:
		folders = [parent_dir / 'dev']


##	if step=='model':
##		texture_folders = ap2_default_folders(parent_dir.replace('/model','/look'),
##		                                      'texture', assetname,
##		                                      safe=safe, default_create=default_create)
##		folders.extend(texture_folders)
	if step in ('model', 'fur', 'look'):
		folders.append(Path(asset_root, 'output', step))

	return sorted(folders) # type: list[Path]

def default_files_so_fucking_deprecated(asset, steps=None,
                                        flatten=False, serializable=False):
	# FiMe> Do we actually need to pass whole asset here? Wouldnt root dir be enough?
	# This function needs a rethink. How data is retirned is pretty unintuitive.
	# I think it's only QLoad that uses this anyway
	from qshot.config.tasks import get_steps
	ordered_dict = dict if serializable else qshot.odict
	sorted_dict  = dict if serializable else qshot.sdict
	return_list = True
	if isinstance(steps, basestring):
		steps = [steps]
		return_list = False
	elif not steps:
		steps = get_steps('Asset', asset['project']['code'])
	##if safe:
	##	assetname = util.str_safe(assetname)
	paths = {} if serializable else qshot.odict()
	for step in steps:
		if step in ('design', 'texture', 'sculpt'):
			files = sorted_dict(dev=[], publish={})
		else:
			# def assetpath_from_entity(asset, step='', default_devfile=False,
            #                default_pubfile=False, db=True):

			dev, pub = (assetpath_from_entity(asset, step, default_devfile=True),
						assetpath_from_entity(asset, step, default_pubfile=True))
			if serializable:
				files = {
				    'dev': str(dev), #[str(x) for x in dev],
				    'pub': str(pub), #[str(x) for x in pub]
				}
			else:
				for f in (dev, pub):
					f.step = str(step)
					f._is_file = True
					f._isdir = False
				dev.is_master = True
				dev.is_public = False
				pub.is_master = False
				pub.is_public = True

				files = qshot.sdict(dev = [dev], publish = [pub])
		paths[str(step)] = files

	if flatten:
		filelist = []
		for step, entries in paths.items():
			for k in entries.keys():
				if entries[k]:
					# very ugly backwards compatibility hack, to make this work with QLoad
					filelist.extend(entries[k])
		return filelist

	if return_list:
		return paths
	else:
		return paths[steps[0]]

def ap2_default_files(parent_dir, step, assetname,
                      safe=True, default_create=True):
	"""
	Takes the asset type folder as argument. Does not hit the database
	"""
	parent_dir = Path(parent_dir).normpath().fslash
	if not parent_dir.lower().endswith('/'+step.lower()):
		parent_dir = parent_dir / step
	if safe:
		assetname = h.str_safe(assetname)
	if step in ('design', 'texture', 'sculpt'):
		return []
	else:
		format_args = {'ass': assetname, 'step': step, 'sep': constants.STEP_SEPARATOR}
		paths = [Path(parent_dir, 'dev/{ass}{sep}{step}.ma'.format(**format_args))]
		if not default_create:
			paths.append(Path(parent_dir, '{ass}{sep}{step}.mb'.format(**format_args)))
		return sorted(paths)


def ap2_default_files2(asset, steps): # , safe=True
	"""
	Yet another attempt - trying to figure out what's the best interface for
	this. Takes the entity as it's argument - not the parent dir.
	Always does a database lookup of given asset.
	"""
	paths = {'dev': [], 'publish': {}}
	if isinstance(steps, (list, tuple)):
		# FixMe: This probably entails multiple db lookups. Need to optimize
		for step in steps:
			files = ap2_default_files2(asset, step)
			paths['dev'].extend(files['dev'])
			paths['publish'].extend(files['publish'])
	else:
		step = steps
		del steps
		parent_dir = assetpath_from_entity(asset, step)
		##if safe:
		##	assetname = h.str_safe(assetname)
		if step not in ('design', 'texture', 'sculpt'):
			format_args = {'ass': asset['code'],
				           'step': step,
				           'sep': constants.STEP_SEPARATOR}
			paths['dev']     = [Path(parent_dir, 'dev/{ass}{sep}{step}.ma'.format(**format_args))]
			paths['publish'] = [Path(parent_dir, '{ass}{sep}{step}.mb'.format(**format_args))]
	return paths


def _test_default_files():
	project_root = _TEST_DATA['project_root']

	assert ap2_default_files(project_root + '/asset',
	                         'model', 'rabbit', default_create=True) \
	       == [project_root + '/asset/model/dev/rabbit_model.ma']

	assert ap2_default_files(project_root + '/asset',
	                         'model', 'rabbit', default_create=True) \
	       == [project_root + '/asset/model/dev/rabbit_model.ma']

	assert ap2_default_files(project_root + '/asset',
	                         'model', 'rabbit', default_create=False) \
	       == [BUNNY_ROOT+'/asset/model/dev/rabbit_model.ma',
	           BUNNY_ROOT+'/asset/model/rabbit_model.mb']



def _test_default_files2():
	project_root = _TEST_DATA['project_root']
	asset = _TEST_DATA['asset']

	assert ap2_default_files2(asset, 'model') == {
	    'dev':     [BUNNY_ROOT+'/asset/char/rabbit/model/dev/rabbit_model.ma'],
	    'publish': [BUNNY_ROOT+'/asset/char/rabbit/model/rabbit_model.mb']}

	# TODO: Testing how to handle path overrides in db

def _demo():
	import qshot.config.tasks as cnf
	steps = cnf.get_steps('Asset', 'sabeltann')
	for st in steps:
		print('-'*50)
		print(st.name)
		print('\n'.join(ap2_default_folders('N:/sabeltann/asset/char/ballefar',
		                                    st.code, 'ballefar')))

	PROJECT = {'code': 'MyMovie', 'path_root': 'X:/MyMovie'}
	ASSET = {'code': 'bunny', 'type': 'Char'}
	ID = 8219
	print('ass root     %s' % assetpath_from_entity(ID))
	print('model        %s' % assetpath_from_entity(ID, 'model'))
	print('model mb     %s' % assetpath_from_entity(ID, 'model', default_pubfile=True))
	print('model/dev/ma %s' % assetpath_from_entity(ID, 'model', default_devfile=True))


if __name__=='__main__':
	_test_expand()
	_test_relative_path()
	_test_default_files2()
	_test_default_files()
	_test_assetdir_from_entity()
