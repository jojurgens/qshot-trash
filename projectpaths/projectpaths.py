import os, time
import datetime as dt

import qshot.config as CONFIG
import qshot.lib.helpers as hlp
from qshot.lib.dicts import odict, sdict
from qshot.lib.qpath import Path
import qshot.loggers as loggers
import qshot.lib.qpath.imseq as imseq


#PADDING = 4
FILETYPES = ('exr', 'dpx', 'jpg', 'jpeg', 'png')
LOCAL_MIRROR = os.environ.get('QVISTEN_SYNC', 'c:/qvisten_sync') + '/'

LOGGING = False
def is_version(pth):
	name = Path(pth).name
	return (name[0:3] == '201') \
	       or (name.startswith('v') and all([x.isdigit() for x in name[1:4]]))

class CompFile(Path):
	pass


class ProjectPaths(sdict):
	if LOGGING:
		__debug = loggers.register_logger('qshot.projectpaths.ProjectPaths').debug

	def __init__(self,
	             projectname='',
	             seqname = '',
	             shotname = '',
	             assetname = '',
	             step = '', #todo: move step argument up
	             version = '',
	             asset_type = '',
	             asset_category = '',
	             size = None,

	             unc = False,
	             projectdir = '',
	             project_type = '',
	             template = None,

	             classes = None,

	             cut_in = 0,

	             # template args - need to clean this up:
	             shotdir = '',
	             **kwargs):
		#self.__debug('')
		self._time_get = 0
		if not projectname:
			#raise ValueError('projectname missing')
			# TODO: FIX THIS Shotgun shot entities no projectname
			projectname = 'solan'

##		if template:
####			raise Exception('you sure about this?')
####			if not isinstance(template, (tpl.Template, dict, odict)):
####				raise TypeError("'template' must be instance of dict, odict or projectpaths_template.Template")
####			if isinstance(template, (dict, odict)):
####				self.template = self.template_class(template)
####			else:
##			self.template = template
##		else


		self.projectname =  projectname
		self.seqname =  seqname
		self.shotname = shotname
		self.assetname = assetname
		self.step = step
		self.version = version
		self.size = size
		self.asset_type = ''
		self.asset_category = ''


		self.project_type = project_type or ''
		self.local = False

		template_module = self._get_template_class(projectname)
		self.template = template_module.Template(shotdir=shotdir)

		if not projectdir:
			projectdir = template_module.get_projectdir(self.projectname, '', unc=unc)
		self._projectdir = projectdir

##
##		if CONFIG.debug['reload_projectpaths']:
##			prinxt 'reload qshot.projectpaths.projectpaths_template'
##			reload(tpl)
##			self.template = tpl.Template(shotdir=shotdir)
##		else:
##			self.template = self.template_class(shotdir=shotdir)

		self.paths = self.template.paths

		self._imseq_class = None

	def _get_template_class(self, projectname):
		if projectname == 'pelle2':
			import qshot.projectpaths.projectpaths_template_pelle2
			return qshot.projectpaths.projectpaths_template_pelle2
		else:
			import qshot.projectpaths.projectpaths_template
			return qshot.projectpaths.projectpaths_template


	def __getitem__(self, key):
		return getattr(self, key)


	def __setitem__(self, key, value):
		setattr(self, key, value)


	def get_all(self, seqname='', shotname='', assetname='', step=''):
		kuken = odict()
		for what in self.paths.keys():
			kuken[what] = self.get(what, seqname, shotname, assetname, step)
		return kuken


	def replace(self, values, return_dict=False):
		'''This needs refactoring, more methods: set_seqname, set_shotname, set_projectname'''
		paths = dict(self.__dict__.copy())
		for k, v in paths.items():
			if isinstance(v, basestring):
				if len(values)>2:
					# avoid recasting Path object too many times as we do the replace operation
					v = unicode(v)
				for from_, to in values:
					v = v.replace(from_, to) # multiple replace on Path object!
				if len(values)>2:
					# cast back to Path
					paths[k] = Path(v)
				else:
					paths[k] = v
			elif return_dict:
				# when returning dict only, we only wantthe paths, not the config
				# stuff belonging to the class itself
				del(paths[k])

		if return_dict:
			return paths
		else:
			cls = self.__class__('','')
			cls.__dict__ = paths
			return cls


	def __deepcopy__(self, memo):
		return self.__class__(**self.initial_args)


	def get_projectdir(self, local=None):
		local = (local is not None) and local or self.local
		return PROJECTPATHS.get(self.projectname, 'PROJECTNAME_MISSING/')


	def __getattr__(self, key):
		if hasattr(self.paths, key):
			return getattr(self.paths, key)
		raise AttributeError(key)



	def get_projectdir(self):
		if self.projectname:
			return PROJECTPATHS.get(self.projectname, 'PROJECTDIR_MISSING')
		return 'PROJECTDIR_MISSING'


	def get(self, what, seqname='', shotname='', assetname='', step='',
	        version='', size='', local=None, quiet=False, **kwargs):
		kwargs.update(locals())
		del(kwargs['self'], kwargs['kwargs'])

		if what=='audio_shot':
			raise Exception('self.get_audio_shot(**kwargs)')

		if what in ('comp_template_project', 'comp_template_seq'):
			return self.get_comp_template(**kwargs)

		if 'image_sequence' in what:
			if quiet:
				try:
					return self._get_image_sequence_template(**kwargs)
				except:
					return ''
			return self._get_image_sequence_template(**kwargs)

		if quiet:
			try:
				return self._get(**kwargs)
			except:
				return ''
		return self._get(**kwargs)
	GET = get


	def get_dailies(self, today=False, day=None, projectname=''):
		from datetime import datetime
		projectname = projectname or self.projectname
		dailies_dir = self.get('dailies', projectname=projectname)

		if today:
			return dailies_dir + '/' + datetime.now().strftime('%Y-%m-%d')
		if day:
			if isinstance(day, datetime):
				return dailies_dir + '/' + day.strftime('%Y-%m-%d')
			elif isinstance(day, basestring):
				return dailies_dir + '/' + day
			else:
				raise TypeError("'day' must be string or datetime instance")
		return dailies_dir


	def _get_image_sequence_template(self, **kwargs):
		pth = self._get(**kwargs)

		if 'format' in kwargs: # is this in use?
			if kwargs['format'].startswith('.'):
				kwargs['format'] = kwargs['format'][1:]
			pth = pth.replace('jpeg', kwargs['format'])

		if 'framenum' in kwargs:
			pth = pth % kwargs['framenum']
		return pth


	def _get(self, what, seqname='', shotname='', assetname='', step='',
	         version='', local=None, **discard):
		tm = time.time()
		if LOGGING:
			self.__debug2('%s, %s, %s, %s, %s, %s' \
				          % (round(self._time_get, 5), what, seqname, shotname, step, version))
		args = locals().copy()
		del(args['self'], args['discard'])

		for k in ('seqname', 'shotname', 'assetname', 'step', 'version', 'local'):
			if args[k] in ('',None):
				args[k] = getattr(self, k)
		del(seqname, shotname, assetname, step, version, local)

		if args['seqname'] in ('',None) and args['shotname'] not in ('',None):
			args['seqname'] = args['shotname'].split('_')[0]

		try:
			template_requires = self.template.paths[what].requires # blahhrggg
		except:
			template_requires = self.template.paths[what].requires # blahhrggg

		#if not template_requires

		template_path = self.paths[what]

		if any(template_requires.values()):
			errors = []
			replace_strings = self._get_replacestrings(**args)
			for attr in replace_strings.keys():#,'version', 'size'):
				if template_requires[attr] and not args[attr]:
					errors.append(attr)

			if errors:
				raise ValueError('Missing required data: '+', '.join(errors))

			path = template_path.replace('SEQ',     replace_strings['seqname']   or 'SEQ')\
				                .replace('SHOT',    replace_strings['shotname']  or 'SHOT')\
				                .replace('ASSET',   replace_strings['assetname'] or 'ASSET')\
				                .replace('STEP',    replace_strings['step']      or 'STEP')\
				                .replace('VERSION', replace_strings['version']   or 'VERSION')\
				                .replace('SIZE',    replace_strings['size']      or 'SIZE')
		else:
			path = template_path

		path = path.replace('PROJECT_DIR', self._projectdir)

		if args['local'] and 'image_sequence' in what:
			path = self.localpath(path)

		if not isinstance(path, Path):
			path = Path(path)

		if self.projectname!='pelle2':
			path = path.replace('/edit/', '/editorial/') # groan

		self._time_get += time.time()-tm
		return Path(path)


	def _get_replacestrings(self, seqname='', shotname='', assetname='', step='',
	                        version='', size='', **discard):
		'''Get stuff to insert in path string. If seqname, shotname arent't passed
		to this method, use whatever was passed to __init__'''
		values = sdict(
		    #projectdir  = PROJECTPATHS.get(self.projectname, 'PROJECTDIR_MISSING'),
		    assetname = assetname  or self.assetname,
		    seqname   = seqname    or self.seqname,
		    shotname  = shotname   or self.shotname,
		    step      = step       or self.step,
		    version   = version    or self.version,
		    size      = size       or self.size,
		    #local = (local is not None) and local or self.local)
		)
		return values


	def get_compfile(self, seqname='', shotname='', version='VERSION', check_disk=True):
		template = self._get('compfile', seqname, shotname, version=version)
		template = Path(template)

		if version in ('', None, 'VERSION') and check_disk:
			match_str = template.name.str.replace('VERSION', '*')
			parentdir = template.parent
			file_on_disk = ''
			if parentdir.exists():
				versions = template.parent.listdir(match_str)
				if versions:
					file_on_disk = versions[-1]
				else:
					match_str = match_str.replace('_comp_*.nk','_*.nk')
					versions = template.parent.listdir(match_str)
					if versions:
						file_on_disk = versions[-1]

			if file_on_disk:
				try:
					splat = str(file_on_disk.name).partition('_v')[2]
					version_name = 'v%s' % splat.split('_')[0].split('.')[0]
					if not all([x.isdigit() for x in version_name[1:]]):
						version_name = ''
				except:
					version_name = ''
				return CompFile(file_on_disk, versions = versions,
				                match_str = match_str,
				                _exists = True,
				                version_name = version_name,
				                template = template)


		return CompFile(template,
		                versions = None,
		                template = template,
		                _exists = False)


	def get_comp_template(self, seqname='', what='', **discard): # fallback_to_master=True,
		'''
		* Returns the project template if ``what`` is ``'comp_template_project'``.
		* Returns the sequence template if ``what`` is ``'comp_template_seq'``.
		* If ``what`` isnt't passed, returns the sequence template if it exists;
		  otherwise the project template.
		'''
		if self.projectname!='pelle2':
			raise ValueError('Only works with pelle2 for now')

		seqname = seqname or self.seqname

		if 'project' in what or (not seqname and 'seq' not in what):
			tpl = self._get('comp_template_project')

		elif 'seq' in what:
			tpl = self._get('comp_template_seq', seqname)

		else:
			tpl = self.get_comp_template(seqname, 'comp_template_seq')
			if not tpl.exists() and fallback_to_master:
				tpl = self.get_comp_template(seqname, 'comp_template_project')

		if '%' in tpl:
			tpl = tpl % vars(self) # just projectname replaced. refactor coming up

		return tpl


	@property
	def comp_template(self):
		return self.get_comp_template()


	def get_layer(self, seqname='', shotname='',
	              layer='master',
	              renderpass='beauty',
	              version=None,
	              framenum=None,
	              custom1='',
	              format='',
	              **discard):
		self.__debug2('')
		args = locals().copy()
		del(args['self'], args['discard'])

		if not self._imseq_class:
			self._imseq_class = GetImageSequence(
			                          projectname=self.projectname,
			                          seqname=self.seqname,
			                          shotname=self.shotname,
			                          step='light',
			                          local=False)

		imseq, info = self._imseq_class.get_image_sequence(get_info=True, **args)
		return imseq

	@property
	def image_sequence(self):
		return self.get_image_sequence()

	@property
	def movie_shot(self):
		return self.get('movie_shot')


	def __contains__(self, key):
		if key in vars(self):
			return True
		else:
			return key in self.paths



##		for k, p in paths.items():
##			if not k[-1].isdigit():
##				prinxt k.ljust(20), str(p.exists()).ljust(8), p
		return paths


class GetImageSequence(ProjectPaths):
	'''Fairly hacky way of guessing image sequences based on file structure only.

	todods;
	getters for image sequence
	take self.seqname or passed seqname etc
	'''
	__debug = loggers.register_logger('qshot.projectpaths.GetImageSequence').debug
	__debug2 = loggers.register_logger('qshot.projectpaths.GetImageSequence').warn

	def __init__(self, projectname='', seqname='', shotname='', step='',
	             cut_in=None, cut_out=None, local=False):
		self.__debug2('')
		self.__dict__ = locals()

		self.initial_args = locals().copy()
		del(self.initial_args['self'])

		self.projectname = projectname  or 'PROJECTNAME_MISSING'
		self.seqname     = seqname  or 'SEQNAME_MISSING'
		self.shotname    = shotname or 'SHOTNAME_MISSING'
		self.step        = step     or 'STEP_MISSING'
		self.cut_in      = cut_in
		self.cut_out     = cut_out

		del(self.self)
		self.pending = []

		args = dict(
	        projectname = self.projectname,
	        project_type = 'feature',
	        cut_in = '#',
	        seqname = seqname or 'SEQ',
	        shotname = shotname or 'SHOT',
	        step = step or 'STEP',
	        imseq_separator = '_',
	    )

		self.paths = ProjectPaths(**args)
		self._projectpaths = ''
		self.missing_thumbnails = []

	def get_projectdir(self, local=None):
		self.__debug2('')
		local = (local is not None) and local or self.local
		return tpl.PROJECTPATHS.get(self.projectname, 'PROJECTNAME_MISSING/')


	def get_latest_sucker(self, seqname='', shotname='', step='',
	                      cut_in=None, cut_out=None):
		#self.__debug('')
		args = dict(seqname=seqname, shotname=shotname, step=step,
		            cut_in=cut_in, cut_out=cut_out,
		            latest_only=True)
		versions = self.get_image_sequence(**args)

		if versions:
			return versions[-1] # first or last?
		return []


	def get_placeholder(self, seqname='', shotname='', step='', **discard):
		path_template = self.get_path_template(seqname, shotname, step)
		import qshot.projectpaths.projectpaths_scratch as scratch
		return scratch.Version(path_template, placeholder=True)


	def get_image_sequence(self, seqname='', shotname='', step='',
	                       cut_in=None, cut_out=None,
	                       latest_only=False, **discard):

		imseq_template = self.get_path_template(seqname, shotname, step)

		metadata = {'seqname': seqname  or self.seqname,
		            'shotname':shotname or self.shotname,
		            'step':    step     or self.step,
	                'cut_in': cut_in,
		            'cut_out':cut_out}
		del(seqname, shotname)

		if self.projectname=='solan':
			# HACK SHIT FUCK oh no no no
			# TODFO: jpg, jpeg, png proxy option
			imseq_template = imseq_template.replace('.png', '.jpeg')

		if step=='block': # pelle hack
			versions = []
		else:
			versions = self.get_versions(imseq_template, latest_only, metadata)

		return versions


	def get_path_template(self, seqname, shotname, step):
		seqname  = seqname  or self.seqname
		shotname = shotname or self.shotname
		step     = step     or self.step
		self.__debug2('')

		if step.lower() == 'take':
			#return '', {'missing':True}
			raise ValueError('take')

		imseq_template = self.get_step_specific(
		    seqname, shotname, step, version='VERSION')

		return imseq_template


	def get_versions(self, imseq_tpl, latest_only, metadata=None):
		'''Fairly brute force way of finding rendered image sequences, where the
		only thing we know for certain is the main render output folder'''

		renderdir = Path(imseq_tpl.split('/VERSION/')[0])

		# Get all subfolders of renderdir - use those that match version folder rules
		render_subdirs = []
		version_names = []
		versions = []
		found_latest = False

		if renderdir.exists():
			render_subdirs = [rd for rd in renderdir.dirs() if self.is_version(rd)]
			render_subdirs.reverse() # let's hope they're alphabetized; start with latest one
			version_names = [str(rd.name) for rd in render_subdirs]
			del(rd)

		versions = []

		for subdir in render_subdirs:
			#f, version_name = str(subdir.name)
			files = [f for f in subdir.listdir() \
			         if any([f.split('.')[-1].lower() in FILETYPES])]

			if not files:
				# report empty version dirs here
				continue

			import qshot.lib.qpath.imseq as qpath_imseq
			import qshot.projectpaths.projectpaths_scratch as scratch

			imseqs = qpath_imseq.find_sequences(files)

			versions_in_this_dir = qpath_imseq.find_versions(imseqs,
			                                    missing=False,
			                                    metadata=metadata,
			                                    template = imseq_tpl,
			                                    version_class = scratch.Version)
			if len(versions_in_this_dir)>1:
				print 'more than one version in',subdir

			if versions_in_this_dir:
				versions.append(versions_in_this_dir[0])

				if latest_only:
					return versions

		return versions


	def is_version(self, pth):
		return is_version(pth)


	def get_thumbnail(self, seqname='', shotname='', step='',
	                  cut_in=None, cut_out=None, edit_in=None, edit_out=None,
	                  check_exists=True, size=64,
	                  get_source_file=False, return_orig_and_thumb=False, local=None, **swallow):
		return self.paths.get('thumbnail', seqname=seqname,
		                       shotname=shotname, step=step)
	# decrepated a shitload


	def get_step_specific(self, seqname, shotname, step, version):
		if 'image_sequence_' + step in self.paths: # ie 'image_sequence_animatic'
			pth = self.get(('image_sequence_' + step),
			                seqname=seqname, shotname=shotname, step=step, version=version)
		else:
			pth = self.get(('image_sequence'),
			                seqname=seqname, shotname=shotname, step=step, version=version)
		return pth


	def set(self, projectname='', seqname='', shotname='', step=''):
		self.projectname = projectname or self.projectname
		self.seqname = seqname or self.seqname
		self.shotname = shotname or self.shotname
		self.step = step or self.step


def find_versions(shot, step, projectpaths=None, db_versions=None):
	def find_db_versions(self):
		from qshot.sql.model import Version
		raise Exception("s.data['_sql']")
		db_versions = Version.find(
		    shotdata = [s.data['_sql'] for s in self.shotdata],
		    step = step
		)

	projectpaths = projectpaths or GetImageSequence(shot.projectname)

	args = dict(
	    seqname = shot.seqname,
	    shotname = shot.code,
	    step = step,
	    cut_in = shot.cut_in,
	    cut_out = shot.cut_out,
	    #get_template_if_missing = True
	)

	# get_latest_sucker() finds the latest image sequence. It runs as one
	# thread, since network speed is the main issue, so multiple threads
	# probably won't make that much difference
	version = projectpaths.get_latest_sucker(**args)

	if not version:
		version = projectpaths.get_placeholder(**args)
	version._SHOT_OBJ = shot

	return version

def projectdir(project=None, project_type='', projectname='', client=''):

	if project:
		if project['root_dir']:
			return project['root_dir']
		if not project['entity_type']=='Project':
			raise ArithmeticError('entity must be Project')
		project_type = project_type or entity['project_type']
		projectname  = projectname  or entity['code']
		client  = client or entity['prokect']['client']
	else:
		if not project_type or not projectname or not client:
			raise ArithmeticError('Must pass entity or project_type, projectname and client')

	if project_type in ('commercial', 'pitch', 'promotion'):
		return Path('P:/', client, projectname)
	else:
		return Path('N:/', entity['code'])
_get_projectdir = projectdir


class AssetPath(Path):
	"""
	There are three ways of getting the path to an asset.

	1. Provide an Asset database record as the argument. That is enough for
	   ``AssetPath`` to figure out the path.
	2. Provide the full path to the asset root folder. That is enough for AssetPath
	   to figure out the path to all the step files and folders.
	3. Provide the required project data (rootfolder, or client and project type
	   and project name), and asset type and name.

	For example: ::

	    >>> from qshot.api.asset import find
		>>> asset = find(project='rulletrappen', code='ivan')
		>>> path = AssetPath(asset)
		>>> path.model
		AssetModelDir('N:/rulletrappen/asset/char/ivan/model')
		>>> path.model.master
		AssetModelFile('N:/rulletrappen/asset/char/ivan/model/dev/ivan_model.ma')

	Or, by passing the project root folder, then the required asset data: ::

		>>> path = AssetPath(project_rootdir='N:/rulletrappen', type='char', code='ivan')

	Or just the asset root dir. AssetPath will assume tha the last folder's name
	is the same as the asset's name: ::

		>>> path = AssetPath(rootdir='N:/rulletrappen/asset/char/ivan)
		>>> path.type
		'char'
		>>> path.code
		'ivan'

	Finally, we can also pass the required project data

	   >>> path = AssetPath(projectname='rulletrappen', project_type='short_film',
	                        type='char', code='ivan')
	"""
	def __new__(class_, **kwargs):
		path, loc = class_._init(**kwargs)
		return unicode.__new__(class_, unicode(path))

	def __init__(self,
	             rootdir = '',
	             asset = None,
	             project_rootdir='',
	             projectname='',
	             type='',
	             subtype='',
	             code='',
	             step='',
	             dev=False,
	             projectdir='',
	             project_type='',
	             client='',
	             DICT = None):
		loc = locals().copy()
		del(loc['self'])
		path, loc = self._init(**loc)
		self.__dict__ = loc
		self.DICT = loc

	@classmethod
	def _init(class_, **kwargs):
		data = {}
		asset = kwargs.get('asset')
		if asset:
			kwargs['project'] = kwargs.get('projectname', asset['project'])
			kwargs['type']    = kwargs.get('type', asset['type'])
			kwargs['subtype'] = kwargs.get('subtype', asset['subtype'])
			kwargs['code']    = kwargs.get('code', asset['code'])
			kwargs['projectdir'] = kwargs.get('projectdir', _get_projectdir(asset['project']))
		else:
			kwargs['projectdir'] = kwargs.get('projectdir')\
			    or _get_projectdir(project_type = kwargs.get('project_type'),
			                       projectname = kwargs['projectname'],
			                       client = kwargs['client'])

		path = '{projectdir_}/asset/'

		if kwargs.get('dev'):
			if kwargs.get('step') in ('design','output'):
				dev_dir = ''
			else:
				dev_dir = '/dev'
		else:
			dev_dir = ''

		step = kwargs.get('step')
		if step:
			if step in ('fur','hair','cloth','sim','shading'):
				step = 'look'
			elif step=='proxy':
				step = 'model'
			elif step=='skin':
				step = 'rig'
			step = '/'+step
		else:
			step = ''

		path = '{projectdir}/assets/{code}{step}{dev_dir}'\
		    .format(projectdir = kwargs['projectdir'],
		            code = kwargs['code'],
		            step = step, dev_dir = dev_dir)

		return path, kwargs

	def __repr__(self):
		return "%s(%s, code='%s', type='%s')" % (self.__class__.__name__, self,
		                                         self.code, self.type)

	def _get_data(self, step, dev=False):
		kwargs = self.__dict__.copy()
		kwargs.update({'step': 'design', 'dev': dev})
		return kwargs

	def design(self):
		return AssetDesign(**self._get_data('design'))

	def sculpt(self):
		return AssetSculpt(**self._get_data('sculpt'))

	def model(self):
		return AssetModel(**self._get_data('model'))

	def shapes(self):
		return AssetShapes(**self._get_data('shapes'))

	def texture(self):
		return AssetTexture(**self._get_data('texture'))

	def fur(self):
		return AssetLook(**self._get_data('fur'))

	def hair(self):
		return AssetLook(**self._get_data('hair'))

	def cloth(self):
		return AssetLook(**self._get_data('cloth'))

	def shading(self):
		return AssetLook(**self._get_data('shading'))

	def sim(self):
		return AssetRig(**self._get_data('sim'))

	def rig(self):
		return AssetRig(**self._get_data('rig'))

	def skin(self):
		return AssetRig(**self._get_data('skin'))
	# ('fur','hair','cloth','sim','shading')

	def texture(self):
		return AssetTexture('texture')



class AssetDesign(AssetPath): pass
class AssetModel(AssetPath): pass
class AssetSculpt(AssetPath): pass
class AssetShapes(AssetPath): pass
class AssetShapes(AssetPath): pass
class AssetTexture(AssetPath): pass
class AssetRig(AssetPath): pass

def assetdir(ass=None, projectname='', type='', subtype='', code='', step='',
             dev=False, projectdir='', project_type='', client='', check_exists=False):
	if ass:
		project = projectname or ass['project']
		type    = type or ass['type']
		subtype = subtype or ass['subtype']
		code    = ass['code']
		projectdir_ = projectdir or _get_projectdir(ass['project'])
	else:
		projectdir_ = projectdir or _get_projectdir(project_type=project_type,
		                                            projectname=projectname,
		                                            client=client)
	path = '{projectdir_}/asset/'

	if dev:
		if step in ('design','output'):
			dev = ''
		else:
			dev = '/dev'
	else:
		dev = ''


	if step:
		if step in ('fur','hair','cloth','sim','shading'):
			step = 'look'
		elif step=='proxy':
			step = 'model'
		elif step=='skin':
			step = 'rig'
		step = '/'+step
	else:
		step = ''

	path = '{projectdir_}/assets/{code}{step}{dev}'.format(**locals())

	return Path(path)

if __name__=='__main__':
	ass = AssetPath(projectname='myProject', project_type='commercial',
	                client='elkjop', type='char', code='myAsset', step='model')
	print repr(ass)
	print repr(ass.design())
	print repr(ass.model())

	print assetdir(projectname='myProject', project_type='commercial',
	               client='elkjop', type='char', code='myAsset', step='model')
	assetdir
##	if check_exists and not PATH(path).exists():
##		path = '{projectdir_}/assets/'
##		if not PATH(path).exists():
##			return ''
##	pathx = path + '{type}/{subtype}/'
##	if check_exists and not PATH(pathx).exists():
##		pathx = path + '{type}/'
##	path = pathx
##
##	path += '{code}/'
##	return path.format(**locals()) # unicode errors

##if __name__=='__main__':
##	from qshot.sql.model import Project, Asset
##	project = Project.find_one(Project.code=='pelle2')
##	asses = Asset.query().filter(Asset.project==project).all()
##	for ass in asses:
##		prinxt ass, assetdir(ass.extract(), True)
##	prinxt assetdir({'type':'char','subtype':'main','code':'pelle',
##	          'project': {'code':'pelle2',
##	                      'project_type': 'feature'}})
##
##	tm = time.time()
##	prp = ProjectPaths('pelle2', 'q002.0', 's002.0_s001.0')
##	prp = ProjectPaths('pelle2')
##	prinxt prp.get('seqdir')
##	prinxt prp.get('shotdir')
##	prinxt time.time() - tm
##	test()