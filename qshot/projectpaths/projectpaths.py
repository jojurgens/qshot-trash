"""
The ProjectPaths class is a template-based system for figuring out the paths to most shot-related files and folders - acording to the Qvisten file and folder structure.

``ProjectPaths`` uses path templates to figure out all paths. The user must provide the relevant data to the class, such as project name, sequence and shot.

Quick examples: ::

    >>> paths = ProjectPaths('kutoppen', 'q001.0', 'q001.0_s001.0')
    >>> paths.seqdir
    Path(u'N:/kutoppen/footage/q001.0')
    >>> paths.shotdir
    Path(u'N:/kutoppen/footage/q001.0/shots/q001.0_s001.0')
    >>> paths.animdir
    Path(u'N:/kutoppen/footage/q001.0/anim')
    >>> paths.output.rootdir
    u'N:/kutoppen/output'
    >>> paths.output.compdir
    Path(u'N:/kutoppen/output/comp/q001.0/shots/q001.0_s001.0')
    >>> paths.output.get_version('comp', version=2, renderpass='xray', filetype='gif')
    Path(u'N:/kutoppen/output/comp/q001.0/shots/q001.0_s001.0/v002/q001.0_s001.0_comp_v002-xray.gif')

A typical path template may look like this: ::

  ("{drive}:/{projectname}/{output_dir}/{step}/{seqname}/shots/{shotname}/"
   "v{version_number:03}{version_name}/"
   "{shotname}_{step}_v{version_number:03}}-{renderpass}.%0{{padding}d.{filetype}")

When the user supplies all required values to ``ProjectPaths``... ::

   drive          = 'N' # default
   projectname    = 'MyMovie'
   output_dir     = 'output' # default
   step           = 'render'
   seqname        = 'q001.0'
   shotname       = 'q001.0_s001.0'
   version_number = 6
   version_name   = 'redshift_test' # optional
   renderpass     = 'beauty'
   padding        = 4 # default
   filetype       = 'exr'

... then the path is resolved to: ::

    ("N:/MyMovie/output/comp/q001.0/shots/q001.0_s001.0/v006-redshift_test/"
     "q001.0_s001.0_render-beauty.%04d.exr")

Please note that at the moment, asset paths are primarily handled by by ``qshot.projectpaths.assetpath`` (which is radically different from `ProjectPath`, and will eventually be rewritten to follow the same template logic), while stop motion shot paths are handled by ``qshot.programs.dragon.paths``.

"""
import os, time
import datetime as dt

import qshot
import qshot.config as CONFIG
import qshot.lib.helpers as hlp
from qshot.lib.dicts import odict, sdict
import qshot.loggers as loggers

from qshot.lib.qpath import Path
from qshot.lib.qpath.qpath_junior import PathJunior
import _properties_mixin
PATH = Path

#PADDING = 4
FILETYPES = ('exr', 'dpx', 'jpg', 'jpeg', 'png')
LOCAL_MIRROR = os.environ.get('QVISTEN_SYNC', 'c:/qvisten_sync') + '/'
LOGGING = False

def is_version(pth):
	name = PATH(pth).name
	return (name[0:3] == '201') \
	       or (name.startswith('v') and all([x.isdigit() for x in name[1:4]]))

class CompFile(PATH):
	pass


class ProjectPaths(_properties_mixin.ProjectPaths_Properties_mixin):
	if LOGGING:
		__debug = loggers.register_logger('qshot.projectpaths.ProjectPaths').debug

	_cached_projectdirs = {}

	def __init__(self,
	             project = '',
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
		if not project:
			project = kwargs.get('projectname','')
		#self.__debug('')
		# Such a goddamn hack
		if assetname or asset_type or asset_category or classes or cut_in or template:
			if 'qshot-dev' in __file__:
				raise Exception('fuck a duck')

		if projectdir:
			self.projectdir = projectdir
		else:
			try:
				self.projectdir = project['path_root']
			except TypeError:
				if project in self._cached_projectdirs:
					self.projectdir = self._cached_projectdirs[project]
				else:
					from qshot.api.db import execute
					query = ("SELECT path_root FROM Project WHERE code='%s'" % project)
					self.projectdir = execute(query)[0]['path_root']
					self._cached_projectdirs[project] = self.projectdir

		self._time_get = 0

		self.projectname =  (project if isinstance(project, basestring)
		                     else project['code'])
		self.seqname =  seqname
		self.shotname = shotname
		self.step = step
		if 'qshot-dev' not in __file__:
			self.assetname = assetname
			self.size = size
			self.asset_type = ''
			self.asset_category = ''
			self.project_type = project_type or ''
			self.version = version
			self.local = False

		template_module = self._get_template_class(self.projectname)
		self.template = template_module.Template(shotdir=shotdir)

		self.paths = self.template.paths

		self._imseq_class = None

	def _get_template_class(self, projectname):
		if projectname == 'pelle2':
			import qshot.projectpaths.projectpaths_template_pelle2 as tpl
		##elif projectname == 'kutoppen':
		##	import qshot.projectpaths.projectpaths_template_kutoppen as tpl
		else:
			import qshot.projectpaths.projectpaths_template as tpl
		return tpl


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
					paths[k] = PATH(v)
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


	def get(self, what, seqname='', shotname='', assetname='', step='',
	        version='', size='', local=None, quiet=False, **kwargs):
		self.seqname = seqname or self.seqname
		self.shotname = shotname or self.shotname
		self.step = step or self.step
		kwargs.update(locals())

# remove 2016-01-09
##		if 'qshot-dev' not in __file__:
##			# huh? guess this is because these args are being deprecated
##			self.assetname = assetname
##			self.size = size
##			self.version = version

		del(kwargs['self'], kwargs['kwargs'])

		if what == 'movie_shot':
			return self.editorial.movie_shot

		if what=='audio_shot':
			raise Exception('Use self.get_audio_shot(**kwargs)')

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


	def get_dailies(self, today=False, day=None):
		from datetime import datetime
		dailies_dir = self.get('dailies')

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
		args = locals().copy()
		del(args['self'], args['discard'])
		tm = time.time()
		if LOGGING:
			msg = ('%s, %s, %s, %s, %s, %s' \
			       % (round(self._time_get, 5), what, seqname, shotname, step, version))
			self.__debug2(msg)

		for k in ('seqname', 'shotname', 'assetname', 'step', 'version', 'local'):
			if args[k] in ('',None):
				args[k] = getattr(self, k, None)
		del(seqname, shotname, assetname, step, version, local)

		if args['seqname'] in ('',None) and args['shotname'] not in ('',None): # qvisten specific - use qconfig.naming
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
				raise qshot.ArgumentError('Missing required data: '+', '.join(errors))


			if 'qshot-dev' in __file__:
				path = template_path.replace('SEQ',     replace_strings['seqname']   or 'SEQ')\
				                    .replace('SHOT',    replace_strings['shotname']  or 'SHOT')\
				                    .replace('STEP',    replace_strings['step']      or 'STEP')
			else:
				path = template_path.replace('SEQ',     replace_strings['seqname']   or 'SEQ')\
				                    .replace('SHOT',    replace_strings['shotname']  or 'SHOT')\
				                    .replace('ASSET',   replace_strings['assetname'] or 'ASSET')\
				                    .replace('STEP',    replace_strings['step']      or 'STEP')\
				                    .replace('VERSION', replace_strings['version']   or 'VERSION')\
				                    .replace('SIZE',    replace_strings['size']      or 'SIZE')
		else:
			path = template_path

		path = path.replace('PROJECT_DIR', self.projectdir)

		if args['local'] and 'image_sequence' in what:
			path = self.localpath(path)

		if not isinstance(path, PATH):
			path = PATH(path)

		if self.projectname=='solan':
			path = path.replace('/edit/', '/editorial/') # groan

		self._time_get += time.time()-tm
		# dbconfig
		if 'Amnesty_international/footage/q001.0/shots' in path:
			path = path.replace('q001.0/shots','q001.0')
		return PATH(path)


	def _get_replacestrings(self, seqname='', shotname='', assetname='', step='',
	                        version='', size='', **discard):
		'''Get stuff to insert in path string. If seqname, shotname arent't passed
		to this method, use whatever was passed to __init__'''
		if 'qshot-dev' in __file__:
			values = sdict(
				seqname   = seqname    or self.seqname,
				shotname  = shotname   or self.shotname,
				step      = step       or self.step
			)
		else:
			values = sdict(
				assetname = assetname  or self.assetname,
				seqname   = seqname    or self.seqname,
				shotname  = shotname   or self.shotname,
				step      = step       or self.step,
				version   = version    or self.version,
				size      = size       or self.size,
			)
		return values


	def get_compfile(self, seqname='', shotname='', version='VERSION', check_disk=True):
		template = self._get('compfile', seqname, shotname, version=version)
		template = PATH(template)

		if version in ('', None, 'VERSION') and check_disk:
			match_str = str(template.name).replace('VERSION', '*')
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

		Used by nuke.load_shot
		'''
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
			import qshot.projectpaths._deprecated as prpdepr
			self._imseq_class = prpdepr.GetImageSequence(
			                                   projectname = self.projectname,
			                                   seqname = self.seqname,
			                                   shotname = self.shotname,
			                                   step = 'light',
			                                   local = False)

		imseq, info = self._imseq_class.get_image_sequence(get_info=True, **args)
		return imseq

##	@property
##	def image_sequence(self):
##		return self.get_image_sequence()

##	@property
##	def movie_shot(self):
##		return self.get('movie_shot')


	def __contains__(self, key):
		if key in vars(self):
			return True
		else:
			return key in self.paths
##		for k, p in paths.items():
##			if not k[-1].isdigit():
##				prinxt k.ljust(20), str(p.exists()).ljust(8), p
		return paths

	@property
	def editorial(self):
		return Editorial(self.projectname, self.projectdir, self.seqname,
		                 self.shotname, self.step)

	@property
	def output(self):
		return Output(self.projectname, self.projectdir, self.seqname, self.shotname)


##	@property
##	def footage(self): return self.get('footage')
##	@property
##	def seqdir(self): return self.get('seqdir')
##	@property
##	def shot_root(self): return self.get('shot_root')
##	@property
##	def shotdir(self): return self.get('shotdir')
##	@property
##	def lightdir(self): return self.get('lightdir')
##	@property
##	def compdir(self): return self.get('compdir')
####	@property
####	def compfile(self): return self.get('compfile')
##	@property
##	def platedir(self): return self.get('platedir')
##	@property
##	def output_layout(self): return self.get('output_layout')
##	@property
##	def output_block(self): return self.get('output_block')
##	@property
##	def output_anim(self): return self.get('output_anim')
##	@property
##	def output_light(self): return self.get('output_light')
##	@property
##	def output_comp(self): return self.get('output_light')

	@property
	def movie_shot(self):
		return self.editorial.movie_shot


from socket import gethostname
HOSTNAME = gethostname().lower()
del(gethostname)


class Editorial(PATH):
	def __new__(class_, projectname, projectdir, seqname, shotname='', step=''):
		if HOSTNAME =='joju':
			return unicode.__new__(class_, u'E:/sync/odd_editorial')
		elif HOSTNAME == 'virtuell01' and projectname=='odd':
			return unicode.__new__(class_, u'C:/qvisten_pipeline/sync/odd_editorial')
		else:
			return unicode.__new__(class_, unicode(projectdir + '/editorial'))

	def __init__(self, projectname, projectdir, seqname, shotname='', step=''):
		self.root = projectdir + '/editorial'
		self.projectname = projectname
		self.projectdir = projectdir
		self.seqname = seqname
		self.shotname = shotname
		self.step = step

	def get_movie_shot(self, seqname='', shotname='', step='', filetype='mov'):
		tpl = ('sequences/{seqname}/shots/{step}/{shotname}_{step}.{filetype}')

		return PATH(self, tpl.format(seqname = seqname or self.seqname,
		                             shotname = shotname or self.shotname,
		                             step = step or self.step,
		                             filetype = filetype))
	@property
	def seqdir(self):
		return PATH(self, 'sequences', self.seqname)

	@property
	def shotdir(self):
		return PATH(self.seqdir, 'shots')

	@property
	def movie_shot(self):
		if '' in (self.seqname, self.shotname, self.step):
			print 'ERROR: seqname, shotname, step not set'
			return 'ERROR: seqname, shotname, step not set'
		return self.get_movie_shot(self.seqname, self.shotname, self.step)


class OutputPath(Path):
	#def __new__(class_, path, **kwargs):
	#	return unicode.__new__(class_, unicode(projectdir + '/editorial'))

	def __init__(self, path, output, template='', projectname='', projectdir='',
	             root='', step='', seqname='', shotname='',
	             version='', renderpass='', filetype='', **swallow):
		self.output = output
		self.projectname = projectname
		self.projectdir = projectdir
		self.root = root
		self.step = step
		self.seqname = seqname
		self.shotname = shotname
		self.version = version
		self.renderpass = renderpass
		# Cannot set `filetype` on Path instance, as that is already a property
		# method on qpath.Path - and obviously `ext` is in use
		self._filetype = filetype
		self.template = template
		Path.filetype

"""
paths = ProjectPaths('kutoppen', 'q001.0', 'q001.0_s001.0', projectdir='X:/kufloppen')
paths.seqdir
Path(u'X:/kufloppen/footage/q001.0')
paths.shotdir
Path(u'X:/kufloppen/footage/q001.0/shots/q001.0_s001.0')
paths.animdir
Path(u'X:/kufloppen/footage/q001.0/anim')
paths.output
<qshot.projectpaths.projectpaths.Output object at 0x0000000003486C50>
paths.output.render
OutputPath(u'X:/kufloppen/output/render/q001.0/shots/q001.0_s001.0')
paths.output.render_version
"""


class Output(_properties_mixin.Output_PropertiesMixin):
	def __init__(self, projectname, projectdir, seqname, shotname,
	             version=None, renderpass='', filetype=''):
		if version is not None and not isinstance(version, (int,long)):
			raise TypeError('version must be int')

		self.projectname = projectname
		self.projectdir = projectdir

		self.template_dir = '{root}/{step}/{seqname}/shots/{shotname}'
		self.template_version = '/v{version:03}/{shotname}_{step}_v{version:03}}-{renderpass}.{filetype}'

		self.seqname = seqname
		self.shotname = shotname
		self.version = version
		self.renderpass = renderpass
		self.filetype = filetype

	def _replace(self, path, root='', seqname='', shotname='',
	             step='', version='', renderpass='', filetype='', **swallow):
		if root or self.root:
			path = path.replace('{root}', root or self.root)
		if seqname or self.seqname:
			path = path.replace('{seqname}', seqname or self.seqname)
		if shotname or self.shotname:
			path = path.replace('{shotname}', shotname or self.shotname)
		if step:
			path = path.replace('{step}', step)
		if version or self.version:
			path = path.replace('{version:03}', '%03d' % (version or self.version))
		if renderpass or self.renderpass:
			path = path.replace('{renderpass}', renderpass or self.renderpass)
		if filetype or self.filetype:
			path = path.replace('{filetype}', filetype or self.filetype)
		return path

	def _args_from_locals(self, locals_):
		args = self.__dict__.copy()
		for k, v in locals_.items():
			if k not in ('self','args','path') and v not in ('', None):
				args[k] = v
		return args

	def get_dir(self, step='', seqname='', shotname=''):
		if step.startswith('q'):
			raise qshot.QvistenError('step appears to be a seqname')

		args = self._args_from_locals(locals())
		path = self._replace(self.template_dir, **args)
		return OutputPath(path, output=self, template=self.template_dir, **args)

	#@property
	def get_version(self, step='', seqname='', shotname='',
	                version=None, renderpass='', filetype=''):
		path = self.get_dir(step, seqname, shotname)
		path = str(path) + '/v{version:03}/{shotname}_{step}_v{version:03}-{renderpass}.{filetype}'

		args = self._args_from_locals(locals())
		path = self._replace(path, **args)

		return OutputPath(path, output=self, **args)

	@property
	def root(self):
		if self.projectname=='kutoppen':
			return self.projectdir + '/output'
		else:
			return self.projectdir + '/footage'




##if __name__=='__main__':
##	ppaths = ProjectPaths('odd', 'q001.0', 'q001.0_s001.0', step='layout')
##	print ppaths.shotdir
##	print ppaths.get('shotdir')
##
##	editorial = ppaths.editorial
##	print editorial
##	print editorial.seqdir
##	print editorial.shotdir
##	print editorial.movie_shot
##
##
##	output = ppaths.output
##	print 'root  ', output.root
##	print 'render', output.render
##	print 'water ', output.water
##	print 'comp  ', output.comp




if __name__=='__main__':
##	tm = time.time()
##	ppaths = ProjectPaths('odd', 'q001.0', 'q001.0_s001.0', step='layout')
##	print 'init', round(time.time()-tm, 3)
##
##	tm = time.time()
##	ppaths = ProjectPaths('odd', 'q001.0', 'q001.0_s001.0', step='layout')
##	print 'init2', round(time.time()-tm, 3)
##
##	print ppaths.shotdir
##	print ppaths.get('shotdir')
##
##	editorial = ppaths.editorial
##	print editorial
##	print editorial.seqdir
##	print editorial.shotdir
##	print editorial.movie_shot
##	print '-'*30
##
##	output = ppaths.output
##	print 'root  ', output.root
##	print 'render', output.render
##	print 'water ', output.water
##	print 'comp  ', output.comp
##	print '-'*30

	tm = time.time()
	paths = ProjectPaths('kutoppen', 'q001.0', 'q001.0_s001.0')
	print 'init3', round(time.time()-tm, 3)

	output = ppaths.output
	isinstance(output, Output)
	print 'root  ', output.root
	print 'cache_anim', output.cache_anim
	print 'render', output.render
	print 'water ', output.water
	print 'water ', output.water
	print output.get_version('comp', version=2)
	output.get_version('comp', version=1)
	print ppaths.output.get_version('comp', version=2)
	print ppaths.output.get_version('comp', version=2, renderpass='KUK', filetype='esxr')
	ppaths.output.get_version('comp', version=2)
##from qshot.projectpaths import ProjectPaths
##
##
##
##if __name__=='__main__':
##	prp = ProjectPaths('kutoppen', 'q001.0', 'q001.0_s001.0')
##	print prp.output_render
##	print prp.output_comp
##	print prp.outputdir('kazooba')