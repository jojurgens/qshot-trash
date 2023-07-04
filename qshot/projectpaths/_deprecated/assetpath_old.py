# -*- coding: utf-8-*-

from __future__ import print_function
from qshot.qsix import basestring, unicode, long, map2
qshot.RAISE_HELL('Deprecated module: assetpath_old')

import time
import qshot
from qshot import Path
from qshot.lib.qpath import FILETYPES_IMAGE
from qshot.config import drives
from qshot.config.tasks.step import get_steps

try:
	from qshot.programs.maya.scene import MayaScene as _MayaScene
except Exception as err:
	class _MayaScene(Path):
		MAYASCENE_IMPORT_ERROR = err

_TEST = False

"""
projectdir
   asset_root
       categorydir
	            assetdir
                      step
					     dev
							dev_master
					     dev_publish
					  asset_publish
"""

def projectdir(project=None, project_type=None, **swallow):
	projectname, root_dir, project_type = \
		_resolve_project_arguments(project, project_type)

	if not project_type or not projectname:
		raise ArithmeticError('Must pass entity or project_type/projectname')

	if _TEST:
		return Path('C:/assetpath', projectname)
	else:
		if project_type in ('commercial', 'pitch', 'promotion'):
			return Path(drives.commercial, client, projectname)
		else:
			return Path(drives.feature, projectname)


def _resolve_project_arguments(project, project_type):
	if isinstance(project, basestring):
		projectname = project
		project = None
		root_dir = None
	else:
		if not project['entity_type']=='Project':
			raise ArithmeticError('entity must be Project')
		projectname = project['code']
		root_dir = project.get('root_dir')
		if not project_type:
			project_type = project['project_type']

	return projectname, root_dir, project_type


class _AssetPathBase(Path):
	TYPE = 'AssetPath'
	template = '{projectdir}/asset/{asset_type}/{code}'

	def __new__(class_, *args, **kwargs):
		if not kwargs:
			return unicode.__new__(class_, unicode(args[0]))
		path, loc = class_._init(**kwargs)
		return unicode.__new__(class_, unicode(path))

	def __init__(self,
		         projectname = '',
		         project_type = '',
		         projectdir = '',
		         code = '',
		         asset_type = '',
		         root = '',
		         step = '',
		         stepdir = '',
		         master = '',
		         ASSET_ROOT = None,
		         projectdata = None,
		         assetdata = None,
		         error_level = 'warn'
		         ):
		loc = locals().copy()
		del(loc['self'], loc['master'])
		if not any([project_type, projectdir, code, asset_type,
				    root, step, stepdir, master, ASSET_ROOT, projectdata, assetdata]):
			return

		path, loc = self._init(**loc)
		self.__dict__ = loc
		self._master = master
		self.DICT = self.__dict__
		self.error_level = error_level

		if not isinstance(self.root, AssetPath):
			self.root = self
		self.ID = id(self.root)

	@classmethod
	def _init(class_, **kwargs):
##		if not kwargs:
##			return None, None
##		if not any([kwargs.get(k) for k in ('projectdir','projectname','project_type')]):
##			return None, None

		if not kwargs.get('projectdir'):
			kwargs['projectdir'] = projectdir(kwargs['projectname'],
			                                  kwargs['project_type'])

		kwargs['stepdir'] = ''
		step = kwargs.get('step')
		if step:
			if kwargs['projectname']=='knutsen': # project specific config
				if step in ('fur','hair','cloth','sim','shading'):
					kwargs['stepdir'] = '/look'
				elif step=='proxy':
					kwargs['stepdir'] = '/model'
				elif step=='skin':
					kwargs['stepdir'] = '/rig'
				else:
					kwargs['stepdir'] = '/'+step
			else:
				kwargs['stepdir'] = '/'+step

		if kwargs.get('root') not in (None,'','None'):
			path = str(kwargs['root'])
			# temp hacky: Older projects have relative asset path; knutsen and solan2 have absolute paths.
			# Once they're finished, all projects will have relative paths in db
			if ':' not in path: # only works on windows!
				path = kwargs['projectdir'] + '/' + path
			path = path.replace('\\','/').replace('//', '/') # doesnt work with unc paths
		else:
			try:
				kwargs['asset_type'] = kwargs['asset_type'].lower()
				path = class_.template.format(**kwargs)
			except KeyError as err:
				raise KeyError("Could not format path template '%s'. Missing key %s" % (class_.template, err))

		if kwargs['stepdir']:
			path += kwargs['stepdir']

		return path, kwargs

	def __getitem__(self, key):
		if isinstance(key, int):
			return unicode(self)[key]
		if key in ('is_master', 'is_public', 'is_dir', 'is_file'):
			return getattr(self, key)
		return self.__dict__[key]

	def _apply_dict(self, paths):
		if isinstance(paths, basestring):
			paths.__dict__.update(self.__dict__)
			return paths
		for p in paths:
			p.__dict__.update(self.__dict__)
		return paths

	def _make_instances(self, files):
		instances = []
		for f in files:
			ext = f.ext.lower()[1:]
			if ext in ('ma','mb'):
				instances.append(MayaScene(f))
			elif ext in FILETYPES_IMAGE:
				instances.append(Image(f))
			elif isinstance(f, Path):
				instances.append(f)
			else:
				instances.append(Path(f))
		return self._apply_dict(instances)

##	def replace(self, text):
##		path = unicode(self).replace

	def files(self, *args, **kwargs):
		files = Path(self).files(*args, **kwargs)
		files = [f for f in files if f.name.lower() not in ('thumbs.db','+4+300')]
		return self._make_instances(files)

	def walk(self, *args, **kwargs):
		for f in Path(self).walk(*args, **kwargs):
			if f.name.lower() in ('thumbs.db','+4+300'):
				continue
			f = self._make_instances([f])
			yield f[0]

	def image_sequences(self):
		if self.isfile():
			raise OSError('A file cant have image sequences, silly man')
		files = [f for f in Path(self).walk()]
		from qshot.lib.qpath import imseq
		imseqs = imseq.extract_sequences(files)
		return imseqs

	def _handle_error(self, exception_type, message, level=''):
		level = level or self.error_level
		if level == 'strict':
			raise exception_type(message)
		elif level=='warn':
			print('Warning: %s' % message)
		return self

	#def image_sequences(self):






class AssetPath(_AssetPathBase):
	is_dir, is_file = True, False
	is_master, is_public = False, False
	def __getattr__(self, key):
		if key=='dev':
			raise AttributeError('Asset root folders have no dev folder. You need to get a pipeline step folder first')
		if key=='master':
			raise AttributeError('Asset root folders have no master file. You need to get a pipeline step folder first. You may also try AssetFile.published')
		super(AssetPath, self).__getattr__(key)

	create = _AssetPathBase.mkdir

	# --------------------------------------------------------------------------
	def default_files(self):
		return []

	def default_dirs(self):
		#path = AssetStepDir(u'{root}/{step}'.format(**self.__dict__))
		#path.__dict__ = self.__dict__.copy()
		dirs = [self.design, self.sculpt, self.proxy, self.model, self.shapes,
				self.texture, self.look, self.rig, self.skin]
		return sorted(set(dirs))

	def _template_file(self): # deprecated in maya branch
		default_files_folder = Path(self.projectdir, 'asset/resources')
		if not default_files_folder.exists():
			default_files_folder = Path(__file__, 'resources')

		for f in self.default_files():
			f.parent.mkdir()
			if f.ext=='.mb':
				fisk = default_files_folder / 'asset_startfile.mb'
				fisk.copy(f)
			elif f.ext=='.ma':
				fisk = default_files_folder / 'asset_startfile.ma'
				fisk.copy(f)
	# --------------------------------------------------------------------------

	def _get_data(self, step):
		kwargs = self.__dict__.copy()
		del(kwargs['DICT'], kwargs['ID'])
		kwargs['step'] = step
		kwargs.pop('_master', None)
		return kwargs

	# --------------------------------------------------------------------------


	def get(self, step):
		if hasattr(self, step):
			return getattr(self, step)
		else:
			raise ValueError("Unknown step: '%s'" % step)
	get_step = get


	@property
	def published(self):
		pth = MayaScene(self, self.code + '.mb')
		return self._apply_dict(pth)
	public = published

	@property
	def design(self):
		return AssetDesign(**self._get_data('design'))
	@property
	def sculpt(self):
		return AssetSculpt(**self._get_data('sculpt'))
	@property
	def mockup(self):
		return AssetSculpt(**self._get_data('mockup'))
	@property
	def model(self):
		return AssetModel(**self._get_data('model'))
	@property
	def proxy(self):
		return AssetModel(**self._get_data('proxy'))
	@property
	def shapes(self):
		return AssetShapes(**self._get_data('shapes'))
	@property
	def texture(self):
		return AssetTexture(**self._get_data('texture'))
	@property
	def setdress(self):
		return AssetModel(**self._get_data('setdress'))
	@property
	def fur(self):
		return AssetStepDir(**self._get_data('fur'))
	@property
	def groom(self):
		return AssetStepDir(**self._get_data('groom'))
	@property
	def hair(self):
		return AssetLook(**self._get_data('hair'))
	@property
	def cloth(self):
		return AssetStepDir(**self._get_data('cloth'))
	@property
	def drape(self):
		return AssetStepDir(**self._get_data('drape'))
	@property
	def shading(self):
		return AssetLook(**self._get_data('shading'))
	@property
	def look(self):
		return AssetLook(**self._get_data('look'))
	@property
	def rig(self):
		return AssetRig(**self._get_data('rig'))
	@property
	def skin(self):
		return AssetRig(**self._get_data('skin'))


	@property
	def parent(self):
		return Path(str(self)).parent


class AssetFile(Path):
	is_dir, is_file = False, True
	is_master, is_public = False, False

	def create(self, error_level=''):
		if self.exists():
			return _handle_error(self, OSError, "%s already exists" % self, error_level)
		self.parent.mkdir()
		return self.write('')

	def __getitem__(self, key):
		if isinstance(key, int):
			return unicode(self)[key]
		if key in ('is_master', 'is_public', 'is_dir', 'is_file'):
			return getattr(self, key)
		return self.__dict__[key]


class Folder(Path):
	is_dir, is_file = True, False
	is_master, is_public = False, False
	def create(self):
		return self.mkdir()

	@property
	def parent(self):
		return self._parent

	def __getitem__(self, key):
		if isinstance(key, int):
			return unicode(self)[key]
		if key in ('is_master', 'is_public', 'is_dir', 'is_file'):
			return getattr(self, key)
		return self.__dict__[key]

class Image(Path):
	is_dir, is_file = False, True
	is_master, is_public = False, False


	def __getitem__(self, key):
		if isinstance(key, int):
			return unicode(self)[key]
		if key in ('is_master', 'is_public', 'is_dir', 'is_file'):
			return getattr(self, key)
		return self.__dict__[key]

class MayaScene(_MayaScene):
	is_dir, is_file = False, True
	def __init__(self, *args, **kwargs):
		super(MayaScene, self).__init__(*args, **kwargs)
		self.is_dir = False
		self.is_file = True
		if self.ext=='.mb':
			self.is_public = True
			self.is_master = False
		else:
			self.is_public = False
			self.is_master = True

	def __getitem__(self, key):
		if isinstance(key, int):
			return unicode(self)[key]
		if key in ('is_master', 'is_public', 'is_dir', 'is_file'):
			return getattr(self, key)
		return self.__dict__[key]

	def create(self, errors='warn'):
		if self.exists():
			return _handle_error(self, OSError, "%s already exists" % self, errors)
		#default_files_folder = Path(self.projectdir, 'asset/resources')
		startfile = Path(self.projectdir, 'asset/resources',
				         'asset_startfile' + self.ext.lower())

##		if self.ext.lower()=='.ma':
##			startfile = default_files_folder / 'asset_startfile.ma'
##		else:
##			startfile = default_files_folder / 'asset_startfile.mb'

		if not startfile.exists():
			startfile = Path(Path(__file__).parent,
						     'resources/asset_startfile' + self.ext.lower())

		startfile.copy(self)
		try:
			startfile.touch()
		except:
			pass
		return self

def _handle_error(self, exception_type, message, level=''):
	level = level or self.error_level
	if level == 'strict':
		raise exception_type(message)
	elif level=='warn':
		print('Warning: %s' % message)
	return self


class AssetStepDir(_AssetPathBase):
	is_dir, is_file = True, False
	is_master, is_public = False, False

	def __getattr__(self, key):
		if hasattr(AssetPath, key):
			raise AttributeError("The attribute '%s' is only available on the AssetPath class (the asset root folder)"%key)
		# todo: check if there's actually a decorated property and raise a more sensible error
		#raise AttributeError("class %s has no attribute '%s'" % (self.__class__.__name__, key))

	def __getitem__(self, key):
		if isinstance(key, int):
			return unicode(self)[key]
		if key in ('is_master', 'is_public', 'is_dir', 'is_file'):
			return getattr(self, key)
		return self.__dict__[key]

	def create(self):
		self.mkdir()

	@property
	def dev(self):
		path = Folder(str(self) + '/dev')
		path.__dict__ = self.__dict__.copy()
		path._parent = self
		return path

	@property
	def master(self):
		path =  AssetFile(self.dev,  ('%s_%s.ma' % (self.code, self.step)))
		if path.ext in ('.ma','.mb'):
			path = MayaScene(path)
		return self._apply_dict(path)

	@property
	def published(self):
		path = AssetFile(str(self), '%s_%s.mb' % (self.code, self.step))
		return self._apply_dict(path)
	public = published

	def ancestor(self):
		return 'model'

	def descendants(self):
		return self.root.rig, 'skin'

	def default_dirs(self):
		files = [
			self,
			Folder(u'{root}/{step}/dev'.format(**self.__dict__))]

		if '_master' in self.__dict__:
			KeyError('_master #9790')

		return self._apply_dict(files)

	def default_files(self):
		files = map2(MayaScene, [
			'{root}/{step}/dev/{code}_{step}.ma'.format(**self.__dict__),
			'{root}/{step}/{code}_{step}.mb'.format(**self.__dict__) # Jesus
		])
		return self._apply_dict(files)


class AssetDesign(AssetStepDir):
	TYPE = 'AssetDesign'

	def default_files(self):
		return []

	def default_dirs(self):
		ref = Folder(str(self)+'/reference')
		ref.__dict__ = self.__dict__.copy()
		ref._parent = self
		return [self, ref]

class AssetModel(AssetStepDir):
	TYPE = 'AssetModel'

class AssetProxy(AssetStepDir):
	TYPE = 'AssetProxy'

class AssetSculpt(AssetStepDir):
	TYPE = 'AssetSculpt'
	def default_files(self):
		return []

class AssetShapes(AssetStepDir):
	TYPE = 'AssetShapes'

class AssetShapes(AssetStepDir):
	TYPE = 'AssetShapes'

class AssetTexture(AssetStepDir):
	TYPE = 'AssetTexture'
	def default_files(self):
		return []

class AssetCloth(AssetStepDir):
	TYPE = 'AssetCloth'
	def default_files(self):
		return []


class AssetLook(AssetStepDir):
	TYPE = 'AssetLook'

	def default_files(self):
		#return self.master, + self.published()
		if self.projectname == 'knutsen':
			# Totally outdated folder structure!
			files = [
				AssetFile('{root}/look/dev/{code}_look__{code}.xgen'.format(**self.__dict__)),
				MayaScene('{root}/look/dev/{code}_look.ma'.format(**self.__dict__)),
				AssetFile('{root}/look/{code}_assignment.yaml'.format(**self.__dict__)),
				AssetFile('{root}/look/{code}_{code}.xgen'.format(**self.__dict__)),
				MayaScene('{root}/look/{code}_materials.mb'.format(**self.__dict__)),
				AssetFile('{root}/look/{code}_pref.py'.format(**self.__dict__))]
		else:
			return [MayaScene('{root}/look/dev/{code}_look.ma'.format(**self.__dict__))]
		return self._apply_dict(files)

	def default_dirs(self):
		files = [
			self,
			Folder(u'{root}/look/dev'.format(**self.__dict__))]
		if '_master' in self.__dict__:
			KeyError('_master #3738')
		return self._apply_dict(files)

	@property
	def master(self):
		f = MayaScene(u'{root}/look/dev/{code}_look.ma'.format(**self.__dict__))
		return self._apply_dict(f)

	@property
	def published(self):
		f = MayaScene(u'{root}/look/{code}_materials.ma'.format(**self.__dict__))
		return self._apply_dict(f)


class AssetShading(AssetLook):
	TYPE = 'AssetShading'

class AssetRig(AssetStepDir):
	TYPE = 'AssetRig'

def _resolve(project, asset, connection=None):
	# Cheap hack - `project` and `asset` may be string, int, sql record, Entity,
	# CachedEntity or dict, so first just see if certain columns that we need
	# are present. If so , simply use that and hope for the best
	resolved_project, resolved_asset = None, None
	try:
		if not isinstance(project, (basestring, int))\
		   and all([x in project
				    for x in ('code','id','path_root','project_type','technique')]):
			resolved_project = project
	except:
		resolved_project = None

	if isinstance(asset, (int,long,basestring)):
		resolved_asset = None
	else:
		try:
			assert all([x in asset for x in ('code','id')])
			resolved_asset = asset
		except:
			resolved_asset = None

	if resolved_project and resolved_asset:
		return resolved_project, resolved_asset

	import time
	from qshot.api._base import resolve
	tm =  time.time()
	import qshot.api.db as db

	if not connection:
		connection = db.ConnectionWrapper()
		close_connection=True
	else:
		close_connection=False

	if not resolved_project:
		resolved_project = resolve('Project', project, declarative=False, connection=connection)
		#print 'Fetch project', round(time.time()-tm, 3), project['code']

	if not resolved_asset:
		resolved_asset =  resolve('Asset', asset, project=project, declarative=False, connection=connection)
		#print 'Fetch asset', round(time.time()-tm, 3), asset['code']

	if close_connection:
		connection.close()
	#print 'close', round(time.time()-tm, 3), asset['code']

	return resolved_project, resolved_asset

def assetdir(project, asset, step='', db=True):
	"""
	assetdir('project', 'asset')
	"""
	tm = time.time()
	project, asset = _resolve(project, asset)
	##if qshot.DEV:
	##	qshot.PRINT((u'Resolved in %s sec: %s, %s/%i'
	##	             % (round(time.time()-tm, 3), project['code'], asset['code'], asset['id'])),
	##              'Resolved in %s sec' % % (round(time.time()-tm, 3))

	ARGS = dict(projectname = project['code'],
		        project_type = project['project_type'],
		        projectdir = project['path_root'],
		        code = asset['code'],
		        asset_type = asset['type'],
		        root = asset['path_root'],
		        master = asset['path_ref'])
	#           projectdata = project,
	#           assetdata = asset)
	path = AssetPath(**ARGS)
	if step:
		path = path.get_step(step)
	return path

def get_all(project, asset, steps=None, flatten=True, qshot_gui_hack=False):
	# Very hacky.
	#``flatten`` arg will be removed; page.load() is using it

	if not steps:
		steps = map2(str, get_steps('Asset', project['code']))

	asspath = assetdir(project, asset)
	paths = {
		'root':          [asspath],
		'public':        [asspath.public]}
	for step in steps:
		if step not in ('design','sculpt'):
			func = getattr(asspath, step, None)
			if func:
				paths[step+'.dirs'] = func.default_dirs()
				paths[step+'.files'] = func.default_files()
			else:
				assdir = AssetStepDir(**asspath._get_data(step))
				paths[step+'.dirs'] = assdir.default_dirs()
				paths[step+'.files'] = assdir.default_files()
			for f in paths[step+'.dirs'] + paths[step+'.files']:
				if not hasattr(f, 'step'):
					f.step = step

	if flatten:
		flat = []
		for x in paths.values():
			if isinstance(x, list):
				flat.extend(x)
			else:
				flat.append(x)
		return flat
	else:
		# haaaaaack
		paths.update({
			'design': paths['design.dirs'],
			'model': paths['model.dirs'] + paths['model.files'],
			'look':  paths['look.dirs'] + paths['look.files'],
			'texture':  paths['texture.dirs'] + paths['texture.files'],
			'rig':  paths['rig.dirs'] + paths['rig.files']
		})
	return paths


def create_default_files(project, entities, steps, create_dirs='NA',
                         create_master_files='NA', create_public_files='NA'):
	result = {'exists': [],
		      'created': []}
	for entity in entities:
		paths = get_all(project, entity, steps, flatten=False)
		for step in steps:
			for f in paths[step]:
				if f.exists():
					result['exists'].append(f)
				else:
					f.create()
					result['created'].append(f)
	result =  {'exists': sorted(result['exists']),
		       'created': sorted(result['created'])}
	return result


def _test_all_paths():
	prj_knutsen = {'code': u'knutsen', 'type': 'Project', 'id': 408}
	ass_knutsen = {'code': u'knutsen', 'type': 'Asset', 'id': 3940, 'path_root': '', 'path_ref': ''}

	knutsen_all_paths = get_all(prj_knutsen, ass_knutsen, flatten=True, qshot_gui_hack=True)
	expect = [
	    AssetModel(u'R:/fea'+'ture/knutsen/asset/asset/knutsen/setdress'),
	    Folder(u'R:/fea'+'ture/knutsen/asset/asset/knutsen/setdress/dev'),
	    AssetModel(u'R:/fea'+'ture/knutsen/asset/asset/knutsen/model'),
	    Folder(u'R:/fea'+'ture/knutsen/asset/asset/knutsen/model/dev'),
	    MayaScene(u'R:/fea'+'ture/knutsen/asset/asset/knutsen/proxy/dev/knutsen_proxy.ma'),
	    AssetStepDir(u'R:/fea'+'ture/knutsen/asset/asset/knutsen/look'),
	    Folder(u'R:/fea'+'ture/knutsen/asset/asset/knutsen/sim/dev'),
	    MayaScene(u'R:/fea'+'ture/knutsen/asset/asset/knutsen/model/dev/knutsen_model.ma'),
	    AssetRig(u'R:/fea'+'ture/knutsen/asset/asset/knutsen/rig'),
	    Folder(u'R:/fea'+'ture/knutsen/asset/asset/knutsen/rig/dev'),
	    AssetLook(u'R:/fea'+'ture/knutsen/asset/asset/knutsen/look'),
	    Folder(u'R:/fea'+'ture/knutsen/asset/asset/knutsen/look/dev'),
	    MayaScene(u'R:/fea'+'ture/knutsen/asset/asset/knutsen/rig/dev/knutsen_rig.ma'),
	    AssetTexture(u'R:/fea'+'ture/knutsen/asset/asset/knutsen/texture'),
	    Folder(u'R:/fea'+'ture/knutsen/asset/asset/knutsen/texture/dev'),
	    AssetFile(u'R:/fea'+'ture/knutsen/asset/asset/knutsen/look/dev/knutsen_look__knutsen.xgen'),
	    MayaScene(u'R:/fea'+'ture/knutsen/asset/asset/knutsen/look/dev/knutsen_look.ma'),
	    AssetFile(u'R:/fea'+'ture/knutsen/asset/asset/knutsen/look/knutsen_assignment.yaml'),
	    AssetFile(u'R:/fea'+'ture/knutsen/asset/asset/knutsen/look/knutsen_knutsen.xgen'),
	    MayaScene(u'R:/fea'+'ture/knutsen/asset/asset/knutsen/look/knutsen_materials.mb'),
	    AssetFile(u'R:/fea'+'ture/knutsen/asset/asset/knutsen/look/knutsen_pref.py'),
	    AssetModel(u'R:/fea'+'ture/knutsen/asset/asset/knutsen/model'),
	    Folder(u'R:/fea'+'ture/knutsen/asset/asset/knutsen/proxy/dev'),
	    MayaScene(u'R:/fea'+'ture/knutsen/asset/asset/knutsen/setdress/dev/knutsen_setdress.ma'),
	    AssetPath(u'R:/fea'+'ture/knutsen/asset/asset/knutsen'),
	    MayaScene(u'R:/fea'+'ture/knutsen/asset/asset/knutsen/knutsen.mb'),
	    MayaScene(u'R:/fea'+'ture/knutsen/asset/asset/knutsen/sim/dev/knutsen_sim.ma')]

	fails = []
	for i, exp in enumerate(knutsen_all_paths):
		if knutsen_all_paths[i] != expect[i]:
			print('\nError: %i' % i)
			print('Expected: %s' % expect[i])
			print('     Got: %s' % knutsen_all_paths[i])
			fails.append(i)
	if fails:
		raise Exception('%i of %i had wrongness' % (len(fails), len(expect)))


def _test_assetdir():
	prj_knutsen = {'code': u'knutsen', 'type': 'Project', 'id': 408}
	ass_knutsen = {'code': u'knutsen', 'type': 'Asset', 'id': 3940, 'path_root': '', 'path_ref': ''}
	ass_knutsen2 = {'code': u'knutsen', 'type': 'Asset', 'id': 3940,
	                'path_root': 'DIFFERENT_FOLDER', 'path_ref': 'DIFFERENT_REF'}

	assert assetdir(prj_knutsen, ass_knutsen) \
	       == AssetPath(u'R:/feature/knutsen/asset/asset/knutsen')

	assert assetdir(prj_knutsen, ass_knutsen2) \
	       == 'R:/feature/knutsen/DIFFERENT_FOLDER'

def _test_assetpath(print_=False):
	prj_knutsen = {'code': u'knutsen', 'type': 'Project', 'id': 408}
	ass_knutsen = {'code': u'knutsen', 'type': 'Asset', 'id': 3940, 'path_root': '', 'path_ref': ''}

	assert assetdir(prj_knutsen, ass_knutsen) \
	       == AssetPath(u'R:/feature/knutsen/asset/asset/knutsen')

	# Damnit:
	assert assetdir(prj_knutsen, ass_knutsen) \
	       == MayaScene(u'R:/feature/knutsen/asset/asset/knutsen')

	ass = AssetPath(projectname='knutsen',
		            project_type='feature',
		            code='knutsen',
		            asset_type='char')

	model = ass.model
	model_DEV = ass.model.dev
	model_MB  = ass.model.public
	model_MA  = ass.model.master
	MayaScene('anus', 'anus.mb')
	DEMO = {
		'asset':                 ass,
		'asset.default_files':   ass.default_files(),
		'asset.default_dirs':    ass.default_dirs(),
		#'asset.dev':            ass.dev,
		#'asset.master,':        ass.master,
		'asset.published':       ass.published,

		'design':                ass.design,
		'design.default_files':  ass.design.default_files(),
		'design.default_dirs':   ass.design.default_dirs(),
		'design.dev':            ass.design.dev,
		'design.master,':        ass.design.master,
		'design.published':      ass.design.published,

		'sculpt':                ass.sculpt,
		'sculpt.default_files':  ass.sculpt.default_files(),
		'sculpt.default_dirs':   ass.sculpt.default_dirs(),
		'sculpt.dev':            ass.sculpt.dev,
		'sculpt.master,':        ass.sculpt.master,
		'sculpt.published':      ass.sculpt.published,

		'proxy':                 ass.proxy,
		'proxy.default_files':   ass.proxy.default_files(),
		'proxy.default_dirs':    ass.proxy.default_dirs(),
		'proxy.dev':             ass.proxy.dev,
		'proxy.master,':         ass.proxy.master,
		'proxy.published':       ass.proxy.published,

		'model':                 ass.model,
		'model.default_files':   ass.model.default_files(),
		'model.default_dirs':    ass.model.default_dirs(),
		'model.dev':             ass.model.dev,
		'model.master,':         ass.model.master,
		'model.published':       ass.model.published,

		'shapes':                ass.shapes,
		'shapes.default_files':  ass.shapes.default_files(),
		'shapes.default_dirs':   ass.shapes.default_dirs(),
		'shapes.dev':            ass.shapes.dev,
		'shapes.master,':        ass.shapes.master,
		'shapes.published':      ass.shapes.published,

		'texture':               ass.texture,
		'texture.default_files': ass.texture.default_files(),
		'texture.default_dirs':  ass.texture.default_dirs(),
		'texture.dev':           ass.texture.dev,
		'texture.master,':       ass.texture.master,
		'texture.published':     ass.texture.published,

		'look':                  ass.look,
		'look.default_files':    ass.look.default_files(),
		'look.default_dirs':     ass.look.default_dirs(),
		'look.dev':              ass.look.dev,
		'look.master,':          ass.look.master,
		'look.published':        ass.look.published,

		'rig':                   ass.rig,
		'rig.default_files':     ass.rig.default_files(),
		'rig.default_dirs':      ass.rig.default_dirs(),
		'rig.dev':               ass.rig.dev,
		'rig.master,':           ass.rig.master,
		'rig.published':         ass.rig.published,
	}
	typ = 'asset'
	data = []
	if print_:
		for k in sorted(DEMO.keys()):
			if '.' not in k:
				print('\n' + ('*'*80) + '\n')
			v = DEMO[k]
			if isinstance(v, list):
				if not v:
					print(k.ljust(25,'.') + '[]')
				else:
					print(k.ljust(25,'.') + repr(v[0]))
					if len(v) > 1:
						print((' '*25) + ('\n'+(' '*25)).join([repr(x) for x in v[1:]]))
			else:
				print(k.ljust(25,'.') + str(v))

	expect = {
	    'asset': AssetPath(u'N:/knutsen/asset/char/knutsen'),
	    'asset.default_dirs':  [AssetDesign(u'N:/knutsen/asset/char/knutsen/design'),
	                            AssetLook(u'N:/knutsen/asset/char/knutsen/look'),
	                            AssetModel(u'N:/knutsen/asset/char/knutsen/model'),
	                            AssetRig(u'N:/knutsen/asset/char/knutsen/rig'),
	                            AssetSculpt(u'N:/knutsen/asset/char/knutsen/sculpt'),
	                            AssetShapes(u'N:/knutsen/asset/char/knutsen/shapes'),
	                            AssetTexture(u'N:/knutsen/asset/char/knutsen/texture')],
	    'asset.default_files':  [],
	    'asset.published':      MayaScene(u'N:/knutsen/asset/char/knutsen/knutsen.mb'),
	    'design':               AssetDesign(u'N:/knutsen/asset/char/knutsen/design'),
	    'design.default_dirs':  [AssetDesign(u'N:/knutsen/asset/char/knutsen/design'),
	                             Folder(u'N:/knutsen/asset/char/knutsen/design/reference')],
	    'design.default_files' : [],
	    'design.dev':           Folder(u'N:/knutsen/asset/char/knutsen/design/dev'),
	    'design.master,':       MayaScene(u'N:/knutsen/asset/char/knutsen/design/dev/knutsen_design.ma'),
	    'design.published':     AssetFile(u'N:/knutsen/asset/char/knutsen/design/knutsen_design.mb'),
	    'look':                 AssetLook(u'N:/knutsen/asset/char/knutsen/look'),
	    'look.default_dirs':   [AssetLook(u'N:/knutsen/asset/char/knutsen/look'),
	                            Folder(u'N:/knutsen/asset/char/knutsen/look/dev')],
	    'look.default_files':  [AssetFile(u'N:/knutsen/asset/char/knutsen/look/dev/knutsen_look__knutsen.xgen'),
	                            MayaScene(u'N:/knutsen/asset/char/knutsen/look/dev/knutsen_look.ma'),
	                            AssetFile(u'N:/knutsen/asset/char/knutsen/look/knutsen_assignment.yaml'),
	                            AssetFile(u'N:/knutsen/asset/char/knutsen/look/knutsen_knutsen.xgen'),
	                            MayaScene(u'N:/knutsen/asset/char/knutsen/look/knutsen_materials.mb'),
	                            AssetFile(u'N:/knutsen/asset/char/knutsen/look/knutsen_pref.py')],
	    'look.dev':             Folder(u'N:/knutsen/asset/char/knutsen/look/dev'),
	    'look.master,':         MayaScene(u'N:/knutsen/asset/char/knutsen/look/dev/knutsen_look.ma'),
	    'look.published':       MayaScene(u'N:/knutsen/asset/char/knutsen/look/knutsen_materials.ma'),
	    'model':                AssetModel(u'N:/knutsen/asset/char/knutsen/model'),
	    'model.default_dirs':  [AssetModel(u'N:/knutsen/asset/char/knutsen/model'),
	                            Folder(u'N:/knutsen/asset/char/knutsen/model/dev')],
	    'model.default_files': [MayaScene(u'N:/knutsen/asset/char/knutsen/model/dev/knutsen_model.ma')],
	    'model.dev':           Folder(u'N:/knutsen/asset/char/knutsen/model/dev'),
	    'model.master,':       MayaScene(u'N:/knutsen/asset/char/knutsen/model/dev/knutsen_model.ma'),
	    'model.published':     AssetFile(u'N:/knutsen/asset/char/knutsen/model/knutsen_model.mb'),
	    'proxy':               AssetModel(u'N:/knutsen/asset/char/knutsen/model'),
	    'proxy.default_dirs':  [AssetModel(u'N:/knutsen/asset/char/knutsen/model'),
	                            Folder(u'N:/knutsen/asset/char/knutsen/proxy/dev')],
	    'proxy.default_files': [MayaScene(u'N:/knutsen/asset/char/knutsen/proxy/dev/knutsen_proxy.ma')],
	    'proxy.dev':            Folder(u'N:/knutsen/asset/char/knutsen/model/dev'),
	    'proxy.master,':       MayaScene(u'N:/knutsen/asset/char/knutsen/model/dev/knutsen_proxy.ma'),
	    'proxy.published':     AssetFile(u'N:/knutsen/asset/char/knutsen/model/knutsen_proxy.mb'),
	    'rig':                 AssetRig(u'N:/knutsen/asset/char/knutsen/rig'),
	    'rig.default_dirs':    [AssetRig(u'N:/knutsen/asset/char/knutsen/rig'),
	                            Folder(u'N:/knutsen/asset/char/knutsen/rig/dev')],
	    'rig.default_files':   [MayaScene(u'N:/knutsen/asset/char/knutsen/rig/dev/knutsen_rig.ma')],
	    'rig.dev':             Folder(u'N:/knutsen/asset/char/knutsen/rig/dev'),
	    'rig.master,':         MayaScene(u'N:/knutsen/asset/char/knutsen/rig/dev/knutsen_rig.ma'),
	    'rig.published':       AssetFile(u'N:/knutsen/asset/char/knutsen/rig/knutsen_rig.mb'),
	    'sculpt':              AssetSculpt(u'N:/knutsen/asset/char/knutsen/sculpt'),
	    'sculpt.default_dirs': [AssetSculpt(u'N:/knutsen/asset/char/knutsen/sculpt'),
	                            Folder(u'N:/knutsen/asset/char/knutsen/sculpt/dev')],
	    'sculpt.default_files': [],
	    'sculpt.dev':          Folder(u'N:/knutsen/asset/char/knutsen/sculpt/dev'),
	    'sculpt.master,':      MayaScene(u'N:/knutsen/asset/char/knutsen/sculpt/dev/knutsen_sculpt.ma'),
	    'sculpt.published':    AssetFile(u'N:/knutsen/asset/char/knutsen/sculpt/knutsen_sculpt.mb'),
	    'shapes':              AssetShapes(u'N:/knutsen/asset/char/knutsen/shapes'),
	    'shapes.default_dirs': [AssetShapes(u'N:/knutsen/asset/char/knutsen/shapes'),
	                            Folder(u'N:/knutsen/asset/char/knutsen/shapes/dev')],
	    'shapes.default_files': [MayaScene(u'N:/knutsen/asset/char/knutsen/shapes/dev/knutsen_shapes.ma')],
	    'shapes.dev':           Folder(u'N:/knutsen/asset/char/knutsen/shapes/dev'),
	    'shapes.master,':       MayaScene(u'N:/knutsen/asset/char/knutsen/shapes/dev/knutsen_shapes.ma'),
	    'shapes.published':     AssetFile(u'N:/knutsen/asset/char/knutsen/shapes/knutsen_shapes.mb'),
	    'texture':              AssetTexture(u'N:/knutsen/asset/char/knutsen/texture'),
	    'texture.default_dirs': [AssetTexture(u'N:/knutsen/asset/char/knutsen/texture'),
	                             Folder(u'N:/knutsen/asset/char/knutsen/texture/dev')],
	    'texture.default_files': [],
	    'texture.dev':           Folder(u'N:/knutsen/asset/char/knutsen/texture/dev'),
	    'texture.master,':       MayaScene(u'N:/knutsen/asset/char/knutsen/texture/dev/knutsen_texture.ma'),
	    'texture.published':     AssetFile(u'N:/knutsen/asset/char/knutsen/texture/knutsen_texture.mb')
	}
	fails = []
	for k in sorted(expect.keys()):
		if expect[k] != DEMO[k]:
			print('\nError:%s' % k)
			print('Expected: %s' % expect[k])
			print('     Got: %s' % DEMO[k])
			fails.append(k)
	if fails:
		raise Exception('%i of %i had wrongness' % (len(fails), len(expect)))

if __name__=='__main__':
	_test_all_paths()
	_test_assetdir()
	_test_assetpath()