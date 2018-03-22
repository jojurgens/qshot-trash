# -*- coding: utf-8-*-

import time
import qshot
from qshot import Path
from qshot.lib.qpath.qpath import FILETYPES_IMAGE
from qshot.config import drives
from qshot._config.step import get_steps3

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

def projectdir(project=None, project_type='', **swallow):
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
			print 'Warning: %s' % message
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

	def _template_file(self):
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
	def hair(self):
		return AssetLook(**self._get_data('hair'))
	@property
	def cloth(self):
		return AssetStepDir(**self._get_data('cloth'))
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
		print 'Warning: %s' % message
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
		files = map(MayaScene, [
			'{root}/{step}/dev/{code}_{step}.ma'.format(**self.__dict__),
			#'{root}/{step}/{code}_{step}.mb'.format(**self.__dict__)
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
			assert all([x in asset for x in ('code','id','type')])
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

"""
WORKS:
{'asset_type': u'Char',
 'code': u'pelle',
 'master': u'pelle.mb',
 'project_client': u'Pelle 2',
 'project_type': u'Feature Film',
 'projectdir': u'R:/feature/pelle2',
 'projectname': u'pelle2',
 'root': u'asset/char/main/pelle'}z


DOESNT WORK

{'asset_type': u'Set',
 'assetdata': Asset(code='a-team_set', id=1368),
 'code': u'a-team_set',
 'master': None,
 'project_client': u'python testing',
 'project_type': u'Commercial',
 'projectdata': Project(name='Big Buck Bunny', code='big_buck_bunny', id=98),
 'projectdir': u'S:/pipeline/qshot_test_projects/big_buck_bunny',
 'projectname': u'big_buck_bunny',
 'root': None}

"""

def assetdir(project, asset, step='', db=True):
	"""
	assetdir('project', 'asset')
	"""
	tm = time.time()
	project, asset = _resolve(project, asset)
	##if 'qshot-dev' in __file__:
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
	import qshot.api.publish
	if not steps:
		steps = map(str, get_steps3('Asset', project['code']))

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

##		'design.dirs':   asspath.design.default_dirs(),
##		'model.dirs':    asspath.model.default_dirs(),
##		'model.files':   asspath.model.default_files(),
##		'look.dirs':     asspath.look.default_dirs(),
##		'look.files':    asspath.look.default_files(),
##		'shapes.dirs':   asspath.shapes.default_dirs(),
##		'shapes.files':  asspath.shapes.default_files(),
##		'texture.dirs':  asspath.texture.default_dirs(),
##		'texture.files': asspath.texture.default_files(),
##		'setdress.dirs':  asspath.setdress.default_dirs(),
##		'setdress.files': asspath.setdress.default_files(),
##		'rig.dirs':      asspath.rig.default_dirs(),
##		'rig.files':     asspath.rig.default_files()
##	}

	# projectsteps
##	if project['code'] == 'sabeltann':
##		paths.update({
##		    'fur.dirs':     asspath.fur.default_dirs(),
##		    'fur.files':    asspath.fur.default_files(),
##		    'cloth.dirs':   asspath.cloth.default_dirs(),
##		    'cloth.files':  asspath.cloth.default_files(),})

	if flatten:
		flat = []
		for x in paths.values():
			if isinstance(x, list):
				flat.extend(x)
			else:
				flat.append(x)
		# HACK HACK HACK - this all must be reorganized
		##if qshot_gui_hack:
		##	data = []
		##	for i, f in enumerate(flat):
		##		f_exists = f.exists()
		##		if f_exists:
		##			f_date = f.modified().str
		##		else:
		##			f_date = ''
		##		data.append({
		##		    'entity_type': 'ProjectFile',
		##		    'code':        f.str,
		##		    'name':        f.stem,
		##		    'id':          None,
		##		    'step':        f.step,
		##		    'master':      '.ma' in f, # hacketi
		##		    'public':      '.mb' in f, # hop
		##		    #'exists':      f_exists,
		##		    'category':    'Master' if f.is_master else ('Public' if f.is_public else ''),
		##		    'type':        'File' if f.isfile else ('Folder' if f.isdir else ''),
		##		    #'file_exists': f_exists,
		##		    #'date':        f_date,
		##		    #'file_type':   '',
		##		    'obj':         f})
		##		if f.isfile:
		##			# fuck me, what a hack - faen3812
		##			# set file_exists, file_created, etc for dev file
		##			#data[-1]['file_type'] = f.ext[1:]
		##			data[-1]['dev'] = qshot.api.publish.get_fucking_filedata(f)
	##
		##			# same for published file
		##			f = f.replace('/dev/','/').replace('.ma','.mb')
		##			data[-1]['pub'] = qshot.api.publish.get_fucking_filedata(f)
	##
		##	return data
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









if __name__=='__main__':
	all_asses = get_all('knutsen','knutsen', flatten=True, qshot_gui_hack=True)
	ass_pelle = assetdir('pelle2','pelle')
	ass_knutsen = assetdir('knutsen','knutsen')
	#ass_klatremus = assetdir('hakkebakke','klatremus')
	ass_solan = assetdir('solan2','solan')

	assert ass_pelle     == 'R:/feature/pelle2/asset/char/main/pelle'
	assert ass_knutsen   == 'N:/knutsen/asset/char/knutsen'
	#assert ass_klatremus == 'N:/hakkebakke/asset/char/klatremus'
	#assert ass_solan     == 'N:/solan2/asset/char/solan'

	ass = AssetPath(projectname='knutsen',
		            project_type='feature',
		            code='knutsen',
		            asset_type='char')

	model = ass.model
	model_DEV = ass.model.dev
	model_MB  = ass.model.public
	model_MA  = ass.model.master

	DEMO = {
		'asset':                 ass,
		'asset.default_files':   ass.default_files(),
		'asset.default_dirs':    ass.default_dirs(),
		#'asset.dev()':          ass.dev,
		#'asset.master,':        ass.master,
		'asset.published()':     ass.published,

		'design':                ass.design,
		'design.default_files':  ass.design.default_files(),
		'design.default_dirs':   ass.design.default_dirs(),
		'design.dev()':          ass.design.dev,
		'design.master,':        ass.design.master,
		'design.published()':    ass.design.published,

		'sculpt':                ass.sculpt,
		'sculpt.default_files':  ass.sculpt.default_files(),
		'sculpt.default_dirs':   ass.sculpt.default_dirs(),
		'sculpt.dev()':          ass.sculpt.dev,
		'sculpt.master,':        ass.sculpt.master,
		'sculpt.published()':    ass.sculpt.published,

		'proxy':                 ass.proxy,
		'proxy.default_files':   ass.proxy.default_files(),
		'proxy.default_dirs':    ass.proxy.default_dirs(),
		'proxy.dev()':           ass.proxy.dev,
		'proxy.master,':         ass.proxy.master,
		'proxy.published()':     ass.proxy.published,

		'model':                 ass.model,
		'model.default_files':   ass.model.default_files(),
		'model.default_dirs':    ass.model.default_dirs(),
		'model.dev()':           ass.model.dev,
		'model.master,':         ass.model.master,
		'model.published()':     ass.model.published,

		'shapes':                ass.shapes,
		'shapes.default_files':  ass.shapes.default_files(),
		'shapes.default_dirs':   ass.shapes.default_dirs(),
		'shapes.dev()':          ass.shapes.dev,
		'shapes.master,':        ass.shapes.master,
		'shapes.published()':    ass.shapes.published,

		'texture':               ass.texture,
		'texture.default_files': ass.texture.default_files(),
		'texture.default_dirs':  ass.texture.default_dirs(),
		'texture.dev()':         ass.texture.dev,
		'texture.master,':       ass.texture.master,
		'texture.published()':   ass.texture.published,

		'look':                  ass.look,
		'look.default_files':    ass.look.default_files(),
		'look.default_dirs':     ass.look.default_dirs(),
		'look.dev()':            ass.look.dev,
		'look.master,':          ass.look.master,
		'look.published()':      ass.look.published,

		'rig':                   ass.rig,
		'rig.default_files':     ass.rig.default_files(),
		'rig.default_dirs':      ass.rig.default_dirs(),
		'rig.dev()':             ass.rig.dev,
		'rig.master,':           ass.rig.master,
		'rig.published()':       ass.rig.published,
	}
	typ = 'asset'
	data = []
	for k in sorted(DEMO.keys()):
		if '.' not in k:
			print '\n' + ('*'*80) + '\n'
		v = DEMO[k]
		if isinstance(v, list):
			if not v:
				print k.ljust(25,'.') + '[]'
			else:
				print k.ljust(25,'.') + repr(v[0])
				if len(v) > 1:
					print (' '*25) + ('\n'+(' '*25)).join([repr(x) for x in v[1:]])
		else:
			print k.ljust(25,'.') + str(v)

	a = assetdir('knutsen','knutsen').model
	isinstance(a, _AssetPathBase)
##	FILES = a.files(subdirs=True)
##	for f in FILES:
##		print repr(f)
##	for f in a.walk():
##		print repr(f)

	#imseqs = a.image_sequences()
	a

if __name__=='__main__':
	asset = assetdir('bp_india', 'car')
	print asset, asset.exists()
	asset = assetdir('bp_india', 'hands')
	print asset